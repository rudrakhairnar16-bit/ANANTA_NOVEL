"""All credentials and story fixtures in this module are disposable temporary files."""
import copy
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

PORTAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PORTAL))
from author_keys import AuthorKeyPool
from server import PortalApplication, PortalHTTPServer, WorkspaceLease
from storage import PortalError


class PersistentAuthorKeysTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.path = self.root / ".runtime/author-launch.json"

    def tearDown(self):
        self.tmp.cleanup()

    def app(self, count=7, **kwargs):
        return PortalApplication(self.root / "data", author_key_count=count,
                                 author_key_file=self.path, **kwargs)

    def test_1500_unique_keys_and_used_plaintext_removed_from_every_alias(self):
        pool = AuthorKeyPool(1500, path=self.path)
        self.assertEqual(len(pool.keys), 1500)
        self.assertEqual(len(set(pool.keys)), 1500)
        original_expiry = pool.expires_at
        used = (pool.keys[0], pool.keys[-1])
        for key in used:
            pool.consume(key)
            self.assertNotIn(key, self.path.read_text())
            self.assertNotIn(key, pool.keys)
            with self.assertRaises(PortalError) as error:
                pool.consume(key)
            self.assertEqual(error.exception.status, 401)
        document = json.loads(self.path.read_text())
        self.assertEqual(len(document["keys"]), 1498)
        self.assertEqual(document["key"], document["keys"][0])
        self.assertEqual(len(document["urls"]), 1498)
        self.assertEqual(pool.consumed_count, 2)
        restarted = AuthorKeyPool(1500, path=self.path)
        self.assertEqual(restarted.keys, pool.keys)
        self.assertEqual(restarted.expires_at, original_expiry)
        self.assertEqual(restarted.consumed_count, 2)
        for key in used:
            with self.assertRaises(PortalError):
                restarted.consume(key)

    def test_exhausted_pool_stays_empty_after_restart(self):
        pool = AuthorKeyPool(3, path=self.path)
        old_keys = pool.keys
        for key in old_keys:
            pool.consume(key)
        document = json.loads(self.path.read_text())
        self.assertEqual(document["keys"], [])
        self.assertEqual(document["urls"], [])
        self.assertIsNone(document["key"])
        self.assertIsNone(document["url"])
        before = self.path.read_bytes()
        restarted = AuthorKeyPool(1500, path=self.path)
        self.assertEqual(restarted.keys, ())
        self.assertEqual(self.path.read_bytes(), before)
        for key in old_keys:
            with self.assertRaises(PortalError):
                restarted.consume(key)

    def test_atomic_replace_failure_never_spends_key_or_starts_session(self):
        app = self.app()
        key = app.author_key
        keys_before = self.path.read_bytes()
        story_before = app.store.path.read_bytes()
        with patch("storage.os.replace", side_effect=OSError("simulated replacement failure")):
            with self.assertRaises(PortalError) as error:
                app.unlock(key, "local")
        self.assertEqual(error.exception.status, 503)
        self.assertFalse(app.sessions)
        self.assertIn(key, app.author_keys)
        self.assertEqual(self.path.read_bytes(), keys_before)
        self.assertEqual(app.store.path.read_bytes(), story_before)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])
        app.unlock(key, "local")
        self.assertNotIn(key, self.path.read_text())

    def test_no_keys_or_auth_history_in_story_or_exports(self):
        app = self.app()
        keys = app.author_keys
        before = app.store.path.read_bytes()
        app.unlock(keys[0], "local")
        self.assertEqual(app.store.path.read_bytes(), before)
        exported = json.dumps(app.store.export())
        for key in keys:
            self.assertNotIn(key, exported)
            self.assertNotIn(key.encode(), before)
        self.assertFalse((self.path.parent / "backups").exists())

    def test_corrupt_deleted_or_manually_changed_active_file_fails_closed(self):
        for replacement in (b"{broken", None, b"{}"):
            with self.subTest(replacement=replacement):
                if self.path.exists():
                    self.path.unlink()
                app = self.app()
                key = app.author_key
                if replacement is None:
                    self.path.unlink()
                else:
                    self.path.write_bytes(replacement)
                with self.assertRaises(PortalError) as error:
                    app.unlock(key, "local")
                self.assertEqual(error.exception.status, 503)
                self.assertFalse(app.sessions)
                self.assertIn(key, app.author_keys)
                if replacement is not None:
                    self.assertEqual(self.path.read_bytes(), replacement)

    def test_expiry_is_not_extended_by_restart_and_expired_key_is_not_spent(self):
        pool = AuthorKeyPool(3, path=self.path)
        original = self.path.read_bytes()
        expiry = pool.expires_at
        with patch("author_keys.time.time", return_value=expiry + 1):
            restarted = AuthorKeyPool(1500, path=self.path)
            with self.assertRaises(PortalError) as error:
                restarted.consume(restarted.keys[0])
        self.assertEqual(error.exception.status, 401)
        self.assertEqual(restarted.expires_at, expiry)
        self.assertEqual(self.path.read_bytes(), original)

    def test_only_explicit_rotation_replaces_existing_pool(self):
        pool = AuthorKeyPool(7, path=self.path)
        old_keys = set(pool.keys)
        before = self.path.read_bytes()
        same = AuthorKeyPool(1500, path=self.path)
        self.assertEqual(same.keys, pool.keys)
        self.assertEqual(self.path.read_bytes(), before)
        rotated = AuthorKeyPool(1500, path=self.path, rotate=True)
        self.assertEqual(len(rotated.keys), 1500)
        self.assertFalse(old_keys.intersection(rotated.keys))
        for key in old_keys:
            self.assertNotIn(key, self.path.read_text())

    def test_legacy_key_snapshot_is_never_reloaded_as_fresh_credentials(self):
        self.path.parent.mkdir(parents=True)
        key = secrets.token_urlsafe(32)
        self.path.write_text(json.dumps({"key": key, "keys": [key], "port": 8080}))
        original = self.path.read_bytes()
        with self.assertRaises(PortalError):
            AuthorKeyPool(7, path=self.path)
        self.assertEqual(self.path.read_bytes(), original)
        pool = AuthorKeyPool(7, path=self.path, rotate=True)
        self.assertNotIn(key, pool.keys)

    def test_strict_schema_rejects_duplicates_bad_counts_expiry_and_stale_aliases(self):
        pool = AuthorKeyPool(3, path=self.path)
        document = json.loads(self.path.read_text())
        bad_documents = []
        for field, value in (("keys", [document["keys"][0]] * 2), ("keys", ["bad"]),
                             ("issued_count", True), ("issued_count", 1501), ("port", False),
                             ("key", "stale"), ("urls", []), ("expires_at", float("nan")),
                             ("expires_at", document["created_at"] + 86402), ("version", True)):
            bad = copy.deepcopy(document)
            bad[field] = value
            bad_documents.append(json.dumps(bad).encode())
        bad_documents.extend([b'{"version":1,"version":1}', b"[1,2]", b"x" * (2 * 1024 * 1024 + 1)])
        for raw in bad_documents:
            with self.subTest(prefix=raw[:40]):
                self.path.write_bytes(raw)
                with self.assertRaises(PortalError):
                    AuthorKeyPool(3, path=self.path)
                self.assertEqual(self.path.read_bytes(), raw)

    def test_key_file_is_private_and_has_a_separate_single_writer_lease(self):
        AuthorKeyPool(7, path=self.path)
        if os.name != "nt":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        lease = WorkspaceLease(self.path.parent, lock_name="." + self.path.name + ".lock")
        try:
            with self.assertRaises(PortalError):
                WorkspaceLease(self.path.parent, lock_name="." + self.path.name + ".lock")
        finally:
            lease.close()

    def test_key_file_cannot_replace_the_story_catalog_or_public_static_file(self):
        app = self.app()
        for path in (app.store.path, PORTAL / "data/catalog.json", PORTAL / "static/app.js"):
            before = path.read_bytes()
            with self.assertRaises(PortalError):
                PortalApplication(self.root / "data", author_key_file=path, rotate_author_keys=True)
            self.assertEqual(path.read_bytes(), before)

    def test_port_change_rewrites_only_urls_not_keys_or_expiry(self):
        pool = AuthorKeyPool(3, path=self.path, port=8080)
        pool.consume(pool.keys[0])
        restarted = AuthorKeyPool(1500, path=self.path, port=8090)
        self.assertEqual(restarted.keys, pool.keys)
        self.assertEqual(restarted.expires_at, pool.expires_at)
        document = json.loads(self.path.read_text())
        self.assertEqual(document["port"], 8090)
        self.assertTrue(document["url"].startswith("http://127.0.0.1:8090/"))

    def test_persistent_consumption_is_thread_safe(self):
        from concurrent.futures import ThreadPoolExecutor
        app = self.app()
        key = app.author_key
        def unlock(_):
            try:
                app.unlock(key, "local")
                return 200
            except PortalError as error:
                return error.status
        with ThreadPoolExecutor(max_workers=6) as pool:
            outcomes = list(pool.map(unlock, range(6)))
        self.assertEqual(outcomes.count(200), 1)
        self.assertEqual(outcomes.count(401), 5)
        self.assertEqual(len(app.sessions), 1)
        self.assertNotIn(key, self.path.read_text())
        self.assertEqual(len(json.loads(self.path.read_text())["keys"]), 6)

    def test_http_success_removes_key_before_response_failure_does_not(self):
        app = self.app(count=1500)
        server = PortalHTTPServer(("127.0.0.1", 0), app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        key = app.author_key
        def request(headers=None):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=8)
            h = {"Origin": f"http://127.0.0.1:{server.server_port}", "Content-Type": "application/json"}
            h.update(headers or {})
            try:
                connection.request("POST", "/api/session/unlock", json.dumps({"key": key}), h)
                response = connection.getresponse()
                return response.status, response.read()
            finally:
                connection.close()
        try:
            original = self.path.read_bytes()
            self.assertEqual(request({"Origin": "https://evil.example"})[0], 403)
            self.assertEqual(self.path.read_bytes(), original)
            with patch("storage.os.replace", side_effect=OSError("simulated disk failure")):
                self.assertEqual(request()[0], 503)
            self.assertEqual(self.path.read_bytes(), original)
            self.assertFalse(app.sessions)
            self.assertEqual(request()[0], 200)
            self.assertNotIn(key, self.path.read_text())
            self.assertEqual(len(json.loads(self.path.read_text())["keys"]), 1499)
            self.assertEqual(request()[0], 401)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
