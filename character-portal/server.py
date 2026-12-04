#!/usr/bin/env python3
"""ANANTA Story Studio — dependency-free, local-first, single-author server."""
from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import secrets
import sys
import threading
import time
from urllib.parse import parse_qs, unquote, urlsplit

from storage import DecisionStore, PortalError, load_catalog, strict_json_loads
from author_keys import AuthorKeyPool, MAX_AUTHOR_KEYS, validate_key_count

PORTAL_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PORTAL_ROOT.parent
MAX_BODY = 40 * 1024 * 1024


class WorkspaceLease:
    """Prevent two CLI servers from writing the same directory on POSIX/Windows."""
    def __init__(self, directory, lock_name=".writer.lock"):
        directory = Path(directory).resolve()
        directory.mkdir(parents=True, exist_ok=True)
        self.stream = open(directory / lock_name, "a+b")
        try:
            if os.name == "nt":
                import msvcrt
                self.stream.seek(0)
                if not self.stream.read(1):
                    self.stream.write(b" ")
                    self.stream.flush()
                self.stream.seek(0)
                msvcrt.locking(self.stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.stream.close()
            raise PortalError("This workspace is already open in another server. Stop that server or choose a different --data-dir.", 409) from exc

    def close(self):
        # OS releases the advisory lock even after an unexpected process exit.
        self.stream.close()


class PortalApplication:
    def __init__(self, data_dir=None, author_key=None, catalog_path=None, restore_backup=None, author_key_count=1, author_key_file=None, rotate_author_keys=False, key_port=8080):
        validate_key_count(author_key_count)
        self.catalog = load_catalog(catalog_path or PORTAL_ROOT / "data" / "catalog.json", REPO_ROOT)
        self.store = DecisionStore(data_dir or PORTAL_ROOT / "data", self.catalog, restore_backup)
        self.source_paths = {s["path"] for s in self.catalog["sources"]}
        if author_key_file is not None:
            key_path = Path(author_key_file).resolve()
            protected = {self.store.path.resolve(), Path(catalog_path or PORTAL_ROOT / "data/catalog.json").resolve()}
            protected.update((REPO_ROOT / source).resolve() for source in self.source_paths)
            if key_path in protected or key_path.is_relative_to((PORTAL_ROOT / "static").resolve()):
                raise PortalError("Choose a separate private runtime file for author keys, never a story/source/static file.")
        self.key_pool = AuthorKeyPool(author_key_count, author_key, author_key_file, key_port, rotate_author_keys)
        self.sessions = {}
        self.previews = {}
        self.failures = {}
        self.lock = threading.RLock()

    @property
    def author_keys(self):
        return self.key_pool.keys

    @property
    def author_key(self):
        return self.author_keys[0] if self.author_keys else None

    @property
    def key_expires(self):
        return self.key_pool.expires_at

    def unlock(self, key, address):
        with self.lock:
            stamp = time.time()
            try:
                self.key_pool.consume(key, stamp)
            except PortalError as exc:
                if exc.status != 401:
                    raise
                attempts = [t for t in self.failures.get(address, []) if stamp - t < 60]
                self.failures = {k: v for k, v in self.failures.items() if v and stamp - v[-1] < 60}
                if len(attempts) >= 8 or len(self.failures) > 2048:
                    raise PortalError("Too many unlock attempts. Wait one minute.", 429) from None
                self.failures[address] = attempts + [stamp]
                raise
            token, csrf = secrets.token_urlsafe(40), secrets.token_urlsafe(32)
            self.sessions[token] = {"csrf": csrf, "expires": stamp + 7 * 86400}
            self.failures.pop(address, None)
            return {"token": token, "csrf": csrf, "expires_at": self.sessions[token]["expires"]}

    def session(self, auth):
        if not auth or not auth.startswith("Bearer "):
            raise PortalError("Unlock author mode to access saved work or make changes.", 401)
        with self.lock:
            token = auth[7:]
            session = self.sessions.get(token)
            if not session or session["expires"] < time.time():
                self.sessions.pop(token, None)
                raise PortalError("Author session expired. Saved files are safe; unlock a new local session.", 401)
            return session


class PortalHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, app, extra_hosts=()):
        self.app = app
        self.extra_hosts = set(extra_hosts)
        super().__init__(address, PortalHandler)


class PortalHandler(BaseHTTPRequestHandler):
    server_version = "ANANTA/1.0"
    protocol_version = "HTTP/1.1"

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    @property
    def app(self):
        return self.server.app

    def log_message(self, fmt, *args):
        pass  # Base-class parse errors can contain a raw request body. Never log them.

    def log_request(self, code="-", size="-"):
        method = self.command if self.command in ("GET", "HEAD", "POST", "OPTIONS") else "REQUEST"
        try:
            path = urlsplit(self.path).path.encode("unicode_escape").decode("ascii")[:300]
        except (ValueError, UnicodeError):
            path = "invalid-path"
        status = str(code) if str(code).isdigit() else "-"
        sys.stderr.write(f"[{self.log_date_time_string()}] {method} {path} {status}\n")

    def allowed_host(self):
        raw = self.headers.get("Host", "")
        if not raw or any(c in raw for c in ("/", "\\", "@", " ", "\t")):
            return False
        try:
            host = urlsplit("//" + raw).hostname
            if not host:
                return False
            return host in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or host in self.server.extra_hosts or host.endswith(".e2b.app")
        except ValueError:
            return False

    def require_origin(self):
        try:
            parsed = urlsplit(self.headers.get("Origin", ""))
            valid = parsed.scheme in ("http", "https") and parsed.netloc.lower() == self.headers.get("Host", "").lower() and parsed.path in ("", "/") and not any((parsed.query, parsed.fragment, parsed.username, parsed.password))
        except ValueError:
            valid = False
        if not valid:
            raise PortalError("Only same-origin author requests are allowed.", 403)
        if self.headers.get("Sec-Fetch-Site") in ("cross-site", "none"):
            raise PortalError("Cross-site writes are not allowed.", 403)

    def author_auth(self):
        # Preview gateways may consume/rewrite Authorization for their own auth.
        # The browser uses an explicit same-origin session header instead; keep
        # Bearer support for existing local API clients. Never put tokens in URLs.
        values = self.headers.get_all("X-Ananta-Session", [])
        if values:
            token = values[0]
            if len(values) != 1 or not token or not token.isascii() or len(token) > 128:
                raise PortalError("Author session header is invalid. Unlock a fresh author session.", 401)
            return "Bearer " + token
        return self.headers.get("Authorization")

    def require_author(self, write=False):
        session = self.app.session(self.author_auth())
        if write:
            self.require_origin()
            supplied = self.headers.get("X-Ananta-CSRF", "")
            if not supplied.isascii() or not secrets.compare_digest(supplied, session["csrf"]):
                raise PortalError("Author request token missing. Refresh this author tab.", 403)
        return session

    def send_bytes(self, data, status=200, content_type="application/json; charset=utf-8", filename=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if status >= 400:
            # Auth/format failures may leave an unread body. Do not parse it as a new request.
            self.close_connection = True
            self.send_header("Connection", "close")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def json(self, data, status=200):
        self.send_bytes(json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8"), status)

    def body(self):
        if len(self.headers.get_all("Content-Length", [])) > 1:
            raise PortalError("Duplicate request length.", 400)
        if self.headers.get("Transfer-Encoding"):
            raise PortalError("Chunked author requests are not supported.", 400)
        if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
            raise PortalError("Requests must use application/json.", 415)
        try:
            length = int(self.headers.get("Content-Length", "-1"))
        except ValueError as exc:
            raise PortalError("Invalid request length.") from exc
        if length < 0 or length > MAX_BODY:
            raise PortalError("Request is missing a length or exceeds 40 MB.", 413)
        try:
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("Incomplete request")
            data = strict_json_loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Expected an object")
            return data
        except (ValueError, UnicodeError, RecursionError) as exc:
            raise PortalError("Invalid UTF-8 JSON request.", 400) from exc

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        try:
            if not self.allowed_host():
                raise PortalError("Host not allowed. Configure --allow-host for your own trusted host.", 403)
            parsed = urlsplit(self.path)
            path = unquote(parsed.path)
            query = parse_qs(parsed.query)
            if path == "/api/health":
                return self.json({"ok": True, "app": "ANANTA Story Studio", "version": "1.0", "chapter": 140, "storage": "local-json"})
            if path == "/api/catalog":
                return self.json(self.app.catalog)
            if path == "/api/session":
                self.require_author()
                return self.json({"authenticated": True})
            if path == "/api/state":
                self.require_author()
                return self.json(self.app.store.read())
            if path == "/api/source":
                source = query.get("path", [""])[0]
                if source not in self.app.source_paths:
                    raise PortalError("Only listed story references can be opened.", 404)
                target = (REPO_ROOT / source).resolve()
                if not target.is_relative_to(REPO_ROOT) or ".git" in target.parts or target.suffix != ".md" or target.stat().st_size > 1024 * 1024:
                    raise PortalError("Source is outside the reference allowlist.", 403)
                return self.json({"path": source, "content": target.read_text(encoding="utf-8"), "read_only": True})
            if path == "/api/export":
                self.require_author()
                entity = query.get("entity", [None])[0]
                if query.get("format", ["json"])[0] == "md":
                    content = self.app.store.markdown_export(entity).encode("utf-8")
                    return self.send_bytes(content, content_type="text/markdown; charset=utf-8", filename=f"ananta-{entity or 'workspace'}.md")
                data = json.dumps(self.app.store.export(entity), ensure_ascii=False, indent=2).encode("utf-8")
                return self.send_bytes(data, filename=f"ananta-{entity or 'workspace'}-backup.json")
            if path == "/api/backups":
                self.require_author()
                return self.json({"backups": self.app.store.list_backups()})
            if path.startswith("/api/backups/"):
                self.require_author()
                target = self.app.store.backup_path(path.rsplit("/", 1)[-1])
                backup = {"format": "ananta-backup", "version": 1, "scope": "workspace", "entity_id": None, "catalog_version": self.app.catalog["version"], "exported_at": "recovery-backup", "state": self.app.store.validate_state(json.loads(target.read_text()))}
                return self.send_bytes(json.dumps(backup, ensure_ascii=False, indent=2).encode(), filename=target.name)
            if path.startswith("/api/"):
                raise PortalError("API endpoint not found.", 404)
            if path.startswith("/static/"):
                static = PORTAL_ROOT / "static"
                target = (static / path[len("/static/"):]).resolve()
                if not target.is_relative_to(static) or not target.is_file():
                    raise PortalError("Asset not found.", 404)
            elif path == "/favicon.ico":
                return self.send_bytes(b"", status=204)
            elif path == "/" or path.strip("/").split("/")[0] in (*self.app.catalog["kind_ids"], "journal", "settings", "search"):
                target = PORTAL_ROOT / "static" / "index.html"
            else:
                raise PortalError("Page not found.", 404)
            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or target.suffix == ".js":
                content_type += "; charset=utf-8"
            self.send_bytes(target.read_bytes(), content_type=content_type)
        except PortalError as exc:
            self.json({"error": str(exc)}, exc.status)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (OSError, ValueError, TypeError, KeyError, RecursionError):
            self.json({"error": "Unable to read this resource. No saved data was changed."}, 500)

    def do_POST(self):
        try:
            if not self.allowed_host():
                raise PortalError("Host not allowed.", 403)
            path = urlsplit(self.path).path
            if path == "/api/session/unlock":
                self.require_origin()
                payload = self.body()
                return self.json(self.app.unlock(payload.get("key"), self.client_address[0]))
            self.require_author(write=True)
            payload = self.body()
            if path == "/api/decisions":
                return self.json({"state": self.app.store.update_decision(payload)})
            if path == "/api/decisions/bulk-finalise":
                return self.json({"state": self.app.store.finalise_drafts(payload)})
            if path == "/api/entities":
                state, eid = self.app.store.update_entity(payload)
                return self.json({"state": state, "entity_id": eid}, 201)
            if path == "/api/archive":
                return self.json({"state": self.app.store.archive(payload)})
            if path == "/api/import/preview":
                candidate, summary = self.app.store.preview_import(payload.get("backup"), payload.get("mode", "merge"))
                preview_id = secrets.token_urlsafe(24)
                auth = self.author_auth()
                with self.app.lock:
                    self.app.previews = {k: v for k, v in self.app.previews.items() if v["expires"] > time.time()}
                    if len(self.app.previews) >= 4:
                        raise PortalError("Too many import previews. Wait a few minutes.", 429)
                    self.app.previews[preview_id] = {"candidate": candidate, "summary": summary, "auth": auth, "expires": time.time() + 600}
                return self.json({"preview_id": preview_id, "summary": summary})
            if path == "/api/import/commit":
                if payload.get("confirm") is not True:
                    raise PortalError("Review and explicitly confirm the import first.", 422)
                with self.app.lock:
                    preview = self.app.previews.get(payload.get("preview_id"))
                    if not preview or preview["expires"] < time.time() or preview["auth"] != self.author_auth():
                        raise PortalError("Import preview expired. Preview the file again.", 422)
                    if preview["summary"]["approved_in_backup"] and payload.get("accept_approvals") is not True:
                        raise PortalError("Explicitly accept the reviewed approval labels before importing them.", 422)
                    if type(payload.get("expected_revision")) is not int or payload.get("expected_revision") != preview["summary"]["expected_revision"]:
                        raise PortalError("Workspace changed; preview the import again.", 409)
                    state = self.app.store.commit_import(preview["candidate"], payload["expected_revision"])
                    del self.app.previews[payload["preview_id"]]
                return self.json({"state": state})
            if path == "/api/session/logout":
                with self.app.lock:
                    self.app.sessions.pop(self.author_auth()[7:], None)
                return self.json({"ok": True})
            raise PortalError("API endpoint not found.", 404)
        except PortalError as exc:
            self.json({"error": str(exc)}, exc.status)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (OSError, ValueError, TypeError, KeyError, RecursionError):
            self.json({"error": "This request could not be saved. Previous data is retained; check local permissions or the backup format."}, 500)

    def do_OPTIONS(self):
        self.json({"error": "Cross-origin API access is not enabled."}, 405)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--data-dir", type=Path, default=PORTAL_ROOT / "data")
    parser.add_argument("--launch-file", type=Path, help="Private active key file; reused on restart and atomically shrunk after every unlock")
    parser.add_argument("--author-keys", type=int, default=1, metavar="COUNT", help=f"Generate 1–{MAX_AUTHOR_KEYS} one-use keys when creating a pool (default: 1)")
    parser.add_argument("--rotate-author-keys", action="store_true", help="Explicitly replace the old key pool with fresh keys; never alters story data")
    parser.add_argument("--allow-host", action="append", default=[])
    parser.add_argument("--restore-backup", help="Explicit recovery: 'latest' or a listed decisions-r*.json filename")
    args = parser.parse_args()
    lease = key_lease = server = None
    try:
        lease = WorkspaceLease(args.data_dir)
        if args.launch_file:
            key_lease = WorkspaceLease(args.launch_file.parent, lock_name="." + args.launch_file.name + ".lock")
        app = PortalApplication(args.data_dir, os.environ.get("ANANTA_AUTHOR_KEY"), restore_backup=args.restore_backup, author_key_count=args.author_keys, author_key_file=args.launch_file, rotate_author_keys=args.rotate_author_keys, key_port=args.port or 8080)
        server = PortalHTTPServer((args.host, args.port), app, args.allow_host)
        if app.key_pool.port != server.server_port:
            app.key_pool.set_port(server.server_port)
        host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
        urls = [f"http://{host}:{server.server_port}/#author={key}" for key in app.author_keys]
        print(f"ANANTA Story Studio listening on {args.host}:{server.server_port}", flush=True)
        print(f"Data stays in {app.store.path}", flush=True)
        if args.launch_file:
            print(f"{len(urls)} unused author key(s) in private active file {args.launch_file}.", flush=True)
            print("Successful unlock removes that key from this file. Restart reuses the remainder without extending the 24-hour expiry.", flush=True)
            if not urls or app.key_expires < time.time():
                print("The key pool is empty or expired. Use --rotate-author-keys --author-keys COUNT to explicitly replace it.", flush=True)
        else:
            for index, url in enumerate(urls, 1):
                print(f"AUTHOR LINK {index} (one use; keep private): {url}", flush=True)
        print("Reference mode needs no key. Writing and exports require the author session. Ctrl+C stops the server.", flush=True)
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    except (PortalError, OSError) as exc:
        print(f"ANANTA could not start: {exc}", file=sys.stderr)
        print("No corrupt store was reset. See README recovery instructions.", file=sys.stderr)
        return 1
    finally:
        if server:
            server.server_close()
        if key_lease:
            key_lease.close()
        if lease:
            lease.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
