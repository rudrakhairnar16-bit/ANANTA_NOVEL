"""Private, consumable author credentials. Never stored in story data or exports."""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import threading
import time
from urllib.parse import quote

from storage import PortalError, atomic_json, strict_json_loads

MAX_AUTHOR_KEYS = 1500
MAX_KEY_FILE_BYTES = 2 * 1024 * 1024


def validate_key_count(count):
    if type(count) is not int or not 1 <= count <= MAX_AUTHOR_KEYS:
        raise PortalError(f"Choose between 1 and {MAX_AUTHOR_KEYS} one-use author keys.")


def valid_key(key):
    return isinstance(key, str) and key.isascii() and key.isprintable() and 24 <= len(key) <= 256


class AuthorKeyPool:
    """Only unused keys are retained; a durable removal precedes session creation.

    The CLI holds an OS lease for this file in addition to the workspace lease.
    A pool file is not a backup: restoring an older copy can restore spent keys.
    """
    def __init__(self, count=1, first_key=None, path=None, port=8080, rotate=False):
        validate_key_count(count)
        if first_key is not None and not valid_key(first_key):
            raise PortalError("Author bootstrap key must contain 24–256 printable ASCII characters.")
        self.path = Path(path).resolve() if path is not None else None
        self.port = port
        self.lock = threading.RLock()
        self.fingerprint = None
        if self.path is not None and self.path.exists() and not rotate:
            self._load()
            # URLs may need a different local port; this never refreshes expiry.
            if self.port != port:
                self.set_port(port)
        else:
            keys = [first_key or secrets.token_urlsafe(32)]
            seen = set(keys)
            while len(keys) < count:
                key = secrets.token_urlsafe(32)
                if key not in seen:
                    keys.append(key)
                    seen.add(key)
            self.keys = tuple(keys)
            self.issued_count = count
            self.created_at = time.time()
            self.expires_at = self.created_at + 86400
            self._save(self.keys)

    def _read_bytes(self):
        try:
            with self.path.open("rb") as stream:
                raw = stream.read(MAX_KEY_FILE_BYTES + 1)
            if len(raw) > MAX_KEY_FILE_BYTES:
                raise ValueError("oversized key file")
            return raw
        except (OSError, ValueError) as exc:
            raise PortalError("Cannot read the private author key file. Nothing was reset; check its permissions or explicitly rotate keys.", 503) from exc

    def _load(self):
        raw = self._read_bytes()
        try:
            data = strict_json_loads(raw.decode("utf-8"))
            if not isinstance(data, dict) or data.get("format") != "ananta-author-keys" or type(data.get("version")) is not int or data["version"] != 1:
                raise ValueError("not a durable key file")
            keys = data.get("keys")
            if not isinstance(keys, list) or len(keys) > MAX_AUTHOR_KEYS or any(not valid_key(key) for key in keys) or len(set(keys)) != len(keys):
                raise ValueError("invalid keys")
            issued = data.get("issued_count")
            if type(issued) is not int or not len(keys) <= issued <= MAX_AUTHOR_KEYS or issued < 1:
                raise ValueError("invalid issued count")
            created, expires = data.get("created_at"), data.get("expires_at")
            if any(type(value) not in (int, float) or not math.isfinite(value) for value in (created, expires)) or created < 0 or expires <= created or expires - created > 86401:
                raise ValueError("invalid expiry")
            port = data.get("port")
            if type(port) is not int or not 1 <= port <= 65535:
                raise ValueError("invalid port")
            # Validate aliases too: stale plaintext copies must never survive a save.
            expected = self._document(tuple(keys), issued, created, expires, port)
            if data != expected:
                raise ValueError("inconsistent key aliases or unexpected fields")
            os.chmod(self.path, 0o600)
        except (OSError, ValueError, UnicodeError, TypeError, KeyError, RecursionError, OverflowError) as exc:
            raise PortalError("Private author key file is invalid or from the old non-persistent format. Nothing was reset. Preserve it privately, then use --rotate-author-keys only if you want a new pool.", 503) from exc
        self.keys = tuple(keys)
        self.issued_count = issued
        self.created_at = created
        self.expires_at = expires
        self.port = port
        self.fingerprint = hashlib.sha256(raw).digest()

    @staticmethod
    def _document(keys, issued, created, expires, port):
        urls = [f"http://127.0.0.1:{port}/#author={quote(key, safe='')}" for key in keys]
        return {"format": "ananta-author-keys", "version": 1, "issued_count": issued,
                "created_at": created, "expires_at": expires, "port": port,
                "keys": list(keys), "key": keys[0] if keys else None,
                "url": urls[0] if urls else None, "urls": urls}

    def _check_unchanged(self):
        if self.path is not None and self.fingerprint is not None:
            if not secrets.compare_digest(hashlib.sha256(self._read_bytes()).digest(), self.fingerprint):
                raise PortalError("Private author key file changed or is corrupt. No session was created; restart to read a valid pool. Nothing was reset.", 503)

    def _save(self, keys):
        if self.path is None:
            return
        document = self._document(keys, self.issued_count, self.created_at, self.expires_at, self.port)
        raw = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        try:
            # atomic_json uses a private mkstemp file, flush/fsync, then replacement.
            # There are deliberately no credential recovery copies or used-key log.
            atomic_json(self.path, document)
        except (OSError, ValueError) as exc:
            raise PortalError("Could not remove the key from its private file. No session was created and the key was not consumed; check local disk permissions and retry.", 503) from exc
        self.fingerprint = hashlib.sha256(raw).digest()

    def set_port(self, port):
        if type(port) is not int or not 1 <= port <= 65535:
            raise PortalError("Invalid author-link port.")
        with self.lock:
            self._check_unchanged()
            old_port = self.port
            self.port = port
            try:
                self._save(self.keys)
            except PortalError:
                self.port = old_port
                raise

    def consume(self, key, stamp=None):
        with self.lock:
            self._check_unchanged()
            stamp = time.time() if stamp is None else stamp
            matched = None
            if valid_key(key):
                for candidate in self.keys:
                    if secrets.compare_digest(key, candidate):
                        matched = candidate
            if matched is None or stamp > self.expires_at:
                raise PortalError("Author key is invalid, expired or already used. Use an unused key or your existing author tab.", 401)
            remaining = tuple(candidate for candidate in self.keys if candidate != matched)
            self._save(remaining)  # Fail closed: never issue a session before this succeeds.
            self.keys = remaining

    @property
    def consumed_count(self):
        return self.issued_count - len(self.keys)
