"""Archive tests use in-memory fixtures/mocked Git; they never create/switch branches."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

PORTAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PORTAL))
from storage import PortalError

spec = importlib.util.spec_from_file_location("ananta_package_app", PORTAL / "tools/package_app.py")
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class CompletePackageTests(unittest.TestCase):
    def fixture(self):
        return {
            "README.md": b"Original repository readme stays unchanged.\n",
            "ANANTA_PC_START_HERE.md": b"Complete PC guide\n",
            "Start Studio.bat": b"@echo off\r\n",
            "start-studio.sh": b"#!/bin/sh\n",
            "character-portal/server.py": b"# existing app\n",
            "character-portal/author_keys.py": b"# durable one-use keys\n",
            "character-portal/ANTIGRAVITY_PC_PROMPT.md": "PC prompt — safe startup".encode(),
            "character-portal/data/catalog.json": b'{"version":"1.0"}\n',
            "character-portal/data/decisions.json": b'{"schema_version":1,"revision":39,"decisions":{},"history":[]}\n',
            "book-01/chapter.md": b"Original manuscript bytes.\n",
            "publications/book.md": b"Frozen publication bytes.\n",
        }

    def tar(self, entries):
        result = io.BytesIO()
        with tarfile.open(fileobj=result, mode="w:") as archive:
            for name, raw, kind in entries:
                entry = tarfile.TarInfo(name)
                entry.mode = 0o775 if name.endswith(".sh") else 0o664  # Git tar.umask-style modes
                if kind == "symlink":
                    entry.type = tarfile.SYMTYPE
                    entry.linkname = "../../outside"
                    archive.addfile(entry)
                else:
                    entry.size = len(raw)
                    archive.addfile(entry, io.BytesIO(raw))
        return result.getvalue()

    def test_archive_preserves_raw_bytes_and_executable_mode(self):
        raw = self.tar([("README.md", b"Original\r\n", "file"), ("start-studio.sh", b"#!/bin/sh\n", "file")])
        content, modes = package.archive_contents(raw)
        self.assertEqual(content["README.md"], b"Original\r\n")
        self.assertEqual(modes["start-studio.sh"], 0o755)

    def test_private_generated_and_unsafe_paths_are_rejected(self):
        for name in ("/absolute", "../outside", "a/../outside", "a//b", "C:/outside", "a\\b", "a\x00b",
                     ".git/config", "character-portal/.runtime/author-launch.json", "author-launch.json",
                     "character-portal/backups/old.json", "data/.writer.lock", ".env", "x.pyc", "x.tmp"):
            with self.subTest(name=name):
                with self.assertRaises(PortalError):
                    package.safe_repository_path(name)

    def test_links_duplicates_and_invalid_tar_are_rejected(self):
        cases = [self.tar([("link", b"", "symlink")]),
                 self.tar([("same", b"one", "file"), ("same", b"two", "file")]),
                 b"not a tar file"]
        for raw in cases:
            with self.assertRaises(PortalError):
                package.archive_contents(raw)

    def test_complete_zip_includes_every_committed_file_and_commit_manifest(self):
        content = self.fixture()
        original = dict(content)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "complete.zip"
            with patch.object(package, "repository_snapshot", return_value=(content, {"start-studio.sh": 0o755}, "a" * 40, "fixture-branch")):
                result, count = package.create_package(output, all_in_one=True)
            self.assertEqual(result, output)
            self.assertEqual(count, len(original) + 1)
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(set(archive.namelist()), {"ANANTA-Studio/" + name for name in (*original, "PACKAGE_MANIFEST.json")})
                for name, raw in original.items():
                    self.assertEqual(archive.read("ANANTA-Studio/" + name), raw)
                manifest = json.loads(archive.read("ANANTA-Studio/PACKAGE_MANIFEST.json"))
                self.assertEqual(manifest["git_commit"], "a" * 40)
                self.assertEqual(manifest["git_branch"], "fixture-branch")
                self.assertEqual(manifest["revision"], 39)
                self.assertTrue(manifest["includes_current_decisions"])
                self.assertFalse(manifest["includes_private_credentials"])
                self.assertEqual(manifest["repository_file_count"], len(original))
                for name, raw in original.items():
                    self.assertEqual(manifest["sha256"][name], hashlib.sha256(raw).hexdigest())
                self.assertEqual(archive.getinfo("ANANTA-Studio/start-studio.sh").external_attr >> 16 & 0o777, 0o755)

    def test_dirty_tree_is_refused_without_silently_omitting_saved_data(self):
        with patch.object(package, "git_output", return_value=b" M character-portal/data/decisions.json\n") as git:
            with self.assertRaises(PortalError):
                package.repository_snapshot()
            self.assertEqual(git.call_count, 1)

    def test_missing_files_private_files_and_manifest_shadow_fail_before_writing(self):
        fixtures = []
        missing = self.fixture()
        del missing["character-portal/data/decisions.json"]
        fixtures.append(missing)
        private = self.fixture()
        private[".runtime/author-launch.json"] = b"do not export credentials"
        fixtures.append(private)
        collision = self.fixture()
        collision["PACKAGE_MANIFEST.json"] = b"shadow"
        fixtures.append(collision)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "refused.zip"
            for content in fixtures:
                with patch.object(package, "repository_snapshot", return_value=(content, {}, "b" * 40, "fixture-branch")):
                    with self.assertRaises(PortalError):
                        package.create_repository_package(output)
                self.assertFalse(output.exists())

    def test_invalid_committed_state_or_catalog_is_not_packaged(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "bad.zip"
            for name, raw in (("character-portal/data/decisions.json", b'{"schema_version":1,"revision":true}'),
                              ("character-portal/data/decisions.json", b"{broken"),
                              ("character-portal/data/catalog.json", b"[]")):
                content = self.fixture()
                content[name] = raw
                with patch.object(package, "repository_snapshot", return_value=(content, {}, "c" * 40, "fixture-branch")):
                    with self.assertRaises(PortalError):
                        package.create_repository_package(output)
                self.assertFalse(output.exists())
