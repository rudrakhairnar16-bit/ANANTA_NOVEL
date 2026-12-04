#!/usr/bin/env python3
"""Build a portable app or complete committed-repository ZIP, without private runtime files."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import zipfile

PORTAL = Path(__file__).resolve().parents[1]
ROOT = PORTAL.parent
sys.path.insert(0, str(PORTAL))
from storage import DecisionStore, PortalError, load_catalog, strict_json_loads


PRIVATE_PARTS = {".git", ".runtime", "backups", "__pycache__", "node_modules", ".venv"}
PRIVATE_NAMES = {"author-launch.json", ".writer.lock", ".env", ".netrc", ".git-credentials", "id_rsa", "id_ed25519", ".DS_Store"}


def safe_repository_path(name):
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or "\\" in name or ":" in name or any(ord(char) < 32 for char in name)
            or any(part in ("", ".", "..") for part in name.split("/"))
            or any(part in PRIVATE_PARTS for part in path.parts)
            or path.name in PRIVATE_NAMES or path.name.endswith((".pyc", ".pyo", ".tmp", ".lock"))):
        raise PortalError(f"Refusing a private, generated or unsafe repository archive path: {name}")
    return name


def archive_contents(raw):
    content, modes = {}, {}
    try:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
            for member in archive.getmembers():
                if member.isdir():
                    continue
                name = safe_repository_path(member.name)
                if not member.isfile() or name in content:
                    raise PortalError(f"Unsupported or duplicate archive entry: {name}")
                stream = archive.extractfile(member)
                if stream is None:
                    raise PortalError(f"Unable to read committed archive entry: {name}")
                content[name] = stream.read()
                # Git stores only the executable bit; tar.umask may add group
                # write permission. Emit the canonical safe Git file modes.
                modes[name] = 0o755 if member.mode & 0o111 else 0o644
    except tarfile.TarError as exc:
        raise PortalError("Cannot read the committed repository archive.") from exc
    return content, modes


def git_output(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PortalError("All-in-one packaging requires Git and a committed repository checkout. Normal app-only packaging does not require Git.") from exc


def repository_snapshot():
    # A clean tree is required: never call a partial committed tree 'all current data'.
    if git_output("status", "--porcelain", "--untracked-files=normal").strip():
        raise PortalError("Commit the intended source and saved data first. All-in-one packaging refuses uncommitted changes instead of silently omitting them.")
    commit = git_output("rev-parse", "HEAD").decode().strip()
    branch = git_output("branch", "--show-current").decode().strip()
    content, modes = archive_contents(git_output("archive", "--format=tar", commit))
    if git_output("rev-parse", "HEAD").decode().strip() != commit or git_output("status", "--porcelain", "--untracked-files=normal").strip():
        raise PortalError("The repository changed during packaging. Save/commit intentionally and rebuild.")
    return content, modes, commit, branch


def write_zip(output, content, modes=None):
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, raw in sorted(content.items()):
            info = zipfile.ZipInfo("ANANTA-Studio/" + name)
            info.create_system = 3
            mode = (modes or {}).get(name, 0o644)
            info.external_attr = (0o100000 | mode) << 16
            archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    return output, len(content)


def create_repository_package(output):
    content, modes, commit, branch = repository_snapshot()
    required = {"README.md", "ANANTA_PC_START_HERE.md", "Start Studio.bat", "start-studio.sh",
                "character-portal/server.py", "character-portal/author_keys.py",
                "character-portal/ANTIGRAVITY_PC_PROMPT.md", "character-portal/data/catalog.json",
                "character-portal/data/decisions.json"}
    missing = required - set(content)
    if missing:
        raise PortalError("The committed repository is missing required PC files: " + ", ".join(sorted(missing)))
    if "PACKAGE_MANIFEST.json" in content:
        raise PortalError("PACKAGE_MANIFEST.json is generated inside the ZIP and must not shadow a committed source file.")
    # Revalidate all returned paths even when the snapshot source is substituted.
    for name in content:
        safe_repository_path(name)
    try:
        state = strict_json_loads(content["character-portal/data/decisions.json"].decode("utf-8"))
        catalog = strict_json_loads(content["character-portal/data/catalog.json"].decode("utf-8"))
        if state.get("schema_version") != 1 or type(state.get("revision")) is not int or state["revision"] < 0:
            raise ValueError("invalid committed decision snapshot")
        catalog_version = catalog["version"]
    except (ValueError, UnicodeError, TypeError, KeyError, AttributeError) as exc:
        raise PortalError("The committed decision/catalog snapshot is invalid; nothing was packaged.") from exc
    manifest = {"app": "ANANTA Story Studio", "version": "1.0", "scope": "complete-committed-repository",
                "git_commit": commit, "git_branch": branch, "catalog_version": catalog_version,
                "includes_current_decisions": True, "revision": state["revision"],
                "includes_private_credentials": False, "repository_file_count": len(content),
                "sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in sorted(content.items())}}
    content["PACKAGE_MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    return write_zip(output, content, modes)


def create_package(output, include_decisions=False, all_in_one=False):
    if all_in_one:
        return create_repository_package(output)
    catalog = load_catalog(PORTAL / "data/catalog.json", ROOT)
    files = ["server.py", "storage.py", "author_keys.py", "README.md", "CHECKS.md", "ANTIGRAVITY_PC_PROMPT.md", ".gitignore",
             "static/index.html", "static/style.css", "static/app.js", "static/mark.svg",
             "data/catalog.json", "tools/build_catalog.py", "tools/package_app.py",
             "tests/test_portal.py", "tests/test_author_keys.py", "tests/test_package.py", "tests/browser_smoke.mjs"]
    content = {}
    for name in files:
        target = (PORTAL / name).resolve()
        if not target.is_relative_to(PORTAL) or not target.is_file():
            raise PortalError(f"Package file missing or unsafe: {name}")
        content[f"character-portal/{name}"] = target.read_bytes()
    for source in catalog["sources"]:
        # load_catalog already verified all source paths inside ROOT.
        content[source["path"]] = (ROOT / source["path"]).read_bytes()
    state = DecisionStore.empty_state()
    if include_decisions and (PORTAL / "data/decisions.json").exists():
        state = DecisionStore(PORTAL / "data", catalog).read()
    content["character-portal/data/decisions.json"] = (json.dumps(state, ensure_ascii=False, indent=2) + "\n").encode()
    content["README.md"] = (
        "# ANANTA — Portable Story Studio\n\n"
        "Open a terminal in this ANANTA-Studio folder and run:\n\n"
        "    python3 -B character-portal/server.py --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json\n\n"
        "Windows: double-click Start Studio.bat, or use `py -3` instead of `python3` in the command above.\n\n"
        "Open http://127.0.0.1:8080/. The next unused author key/link is in the private active JSON file. Keep the terminal running.\n"
        "Python 3.10+ and a modern browser; no npm/pip/API key required.\n\n"
        "PC setup prompt: character-portal/ANTIGRAVITY_PC_PROMPT.md. Full guide: character-portal/README.md. This ZIP is a snapshot, not live sync.\n"
        "First local start creates 1500 private one-use keys; successful unlock removes the key from that active file. Normal restart reuses remaining keys. Keys expire after 24 hours; do not routinely rotate or restore a key snapshot. No credentials are included in this ZIP.\n"
        f"Saved workspace revision in this package: {state['revision']}. "
        + ("It includes your explicit current decisions snapshot.\n" if include_decisions else "It starts with an empty decision journal; the five earlier approvals remain in the reference catalogue. Import a separate JSON backup to carry later work.\n")
        + "\nManuscripts are read-only references. Suggestions are not approvals. STOP140.\n"
    ).encode()
    content["Start Studio.bat"] = (
        '@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\n'
        'where py >nul 2>nul\r\nif errorlevel 1 (\r\n'
        '  python -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json\r\n'
        ') else (\r\n'
        '  py -3 -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json\r\n'
        ')\r\npause\r\n'
    ).encode()
    content["manifest.json"] = (json.dumps({"app":"ANANTA Story Studio", "version":"1.0", "catalog_version":catalog["version"],
        "includes_current_decisions":include_decisions, "revision":state["revision"],
        "sha256":{name:hashlib.sha256(raw).hexdigest() for name,raw in sorted(content.items())}}, indent=2)+"\n").encode()
    return write_zip(output, content)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="Destination ZIP (default: private runtime folder)")
    parser.add_argument("--all-in-one",action="store_true",help="Include the complete clean committed repository, saved decisions, PC launchers and commit/hash manifest")
    parser.add_argument("--include-decisions",action="store_true",help="Explicitly include current authored decisions; default is a clean initial journal")
    args=parser.parse_args()
    try:
        destination = args.output or PORTAL / ".runtime" / ("ANANTA-ALL-IN-ONE.zip" if args.all_in_one else "ananta-story-studio.zip")
        output,count=create_package(destination,args.include_decisions,args.all_in_one)
        label = "All-in-one committed repository" if args.all_in_one else "Portable app"
        print(f"{label}: {output} ({count} files; no Git/session/runtime/backup files)")
    except (OSError,PortalError) as exc:
        print(f"Package not created: {exc}",file=sys.stderr)
        raise SystemExit(1)
