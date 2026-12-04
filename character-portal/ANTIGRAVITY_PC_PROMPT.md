# ANANTA ko apne PC par chalana — Antigravity prompt

## Pehle yeh karo

1. Arena se **`ANANTA-ALL-IN-ONE.zip`** download karo. Ismein complete committed repository, existing story/books/sources, app, saved decisions/history, PC launchers aur yeh prompt sab hain. Ise private rakho.
2. ZIP ko extract karo. **Extracted `ANANTA-Studio` folder** Antigravity mein open karo—not the ZIP itself.
3. Neeche ka poora prompt paste karo. App ko cloud/Arena link ki zaroorat nahi; PC par Python server chalega.
4. Windows par **`Start Studio.bat`** double-click; macOS/Linux par extracted folder se **`sh start-studio.sh`**. Terminal khula rakho. Pehli baar PC par 1500 fresh keys banti hain; next start remaining keys reuse karta hai. Full guide: root **`ANANTA_PC_START_HERE.md`**.

**Ek ZIP hi kaafi hai:** author keys/session secrets repo aur ZIP mein publish nahi kiye jaate. PC ka launcher apna independent 1500-key active file banayega; alag key download required nahi. Arena aur PC automatically sync nahi karte. Current source branch **`arena/1c5d22c9-ananta-novel`** hai; exact source commit aur har file ka SHA256 ZIP ke **`PACKAGE_MANIFEST.json`** mein hai. ZIP full source snapshot hai, Git history/`.git` folder nahi; app ko Git ke bina chala sakte ho.

## Copy-paste prompt

```text
Mujhe isi existing ANANTA Story Studio ko mere PC par safely run karna hai. Naya app/rewrite nahi banana. Pehle current extracted folder aur running processes inspect karo, phir setup/run/verify complete karo. Routine steps ke liye baar-baar approval mat maango; ambiguous data conflicts ya destructive changes par rukna.

SCOPE AND DATA SAFETY
- Yeh Python 3 standard library + vanilla HTML/CSS/JS + JSON app hai. Normal use ke liye npm, pip, database, cloud, paid API ya API key required nahi.
- Locate ANANTA_PC_START_HERE.md, Start Studio.bat, start-studio.sh, character-portal/server.py, author_keys.py, storage.py, data/catalog.json, data/decisions.json, README.md and CHECKS.md. Read their current instructions. If the updated app files are missing, tell me exactly what I need to download; do not invent an empty replacement app/store.
- For a fresh ZIP extraction, validate PACKAGE_MANIFEST.json file hashes and note git_commit/git_branch and the saved revision before making any edits. Preserve the original root novel README. If the folder was already used, legitimate later author edits must not be overwritten just to match an old manifest.
- The ZIP includes the whole committed repo, including manuscripts, books/publication records, continuity notes, discussion/plan, app and saved journal; it is not merely an 11-source reference subset. Private runtime keys, QA files, redundant rotating backups and Git metadata are excluded intentionally. Full saved journal history remains in decisions.json.
- Source branch is arena/1c5d22c9-ananta-novel. If using a Git checkout, inspect its branch first; do not switch/reset branches, pull an older main over my data, create a replacement repo or re-clone over this folder. A ZIP extraction needs no git init/clone to run.
- Existing saved decisions, drafts, approvals, exact Unicode text, revisions and history preserve karo. Record the primary decisions.json SHA256/revision before changes. Never replace an existing non-empty PC store with an empty demo or silently overwrite a different local workspace.
- Manuscripts, Bible, discussion, publication records and source references read-only hain. STOP140: no Chapter141/Book8, creative approval, story rename, rewrite, commit or push.

LOCAL STARTUP
1. Detect OS and an available Python 3.10+ executable: Windows usually `py -3`, otherwise `python3` or a verified `python`. If Python is missing, give the exact prerequisite instead of pretending it ran.
2. Inspect port 8080 and this app's process first. If healthy, reuse it. Never kill an unrelated app. If another app owns 8080, explain it and use 8090 without changing my data; show the actual selected URL.
3. Start from the ANANTA-Studio/repository root, binding only to 127.0.0.1 on my PC. Use a persistent private key file:

   Windows:
   py -3 -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json

   macOS/Linux:
   python3 -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json

4. `--author-keys 1500` creates 1500 cryptographically random unique keys only when no active pool exists. An existing valid pool must be reused as-is, even if partly used or empty. Never put `--rotate-author-keys` in the normal startup command, delete the key file to bypass consumption, refresh its expiry on restart, or reload old consumed keys from a snapshot.
5. The first unused key is JSON field `key`; all remaining keys are in `keys`. `url` points to the next local author link. Keep this file private and out of Git, exports, cloud sync and routine credential backups. Do not paste all 1500 keys into chat or hard-code a key into a script.

ONE-USE KEY BEHAVIOUR
- Successful unlock must remove that exact key from the active JSON file, its `key`/`url`/`urls` aliases and the in-memory active pool. This must happen atomically before a session is returned. The next unused key becomes `key`.
- 1500 becomes 1499 after the first successful unlock; replay must fail, including after server restart. Invalid input, wrong Origin during unlock, failed file replacement or denied disk writes must not create a session or falsely spend the key. Preserve the existing session/Origin/CSRF checks for subsequent story writes; bootstrap unlock does not yet have a session CSRF token.
- The active key file is separate from decisions.json. Never delete story decisions/history when a key is used. Never create a used-key plaintext log or credential recovery copies.
- The server already implements this in author_keys.py; do not replace it with a static list or a frontend-only counter.
- Default unused-key expiry is 24 hours from generation; restarting does not extend it. Sessions last up to seven days or a restart. After expiry/exhaustion, explain the explicit `--rotate-author-keys --author-keys 1500` option; do not silently rotate a still-active pool. Legacy non-persistent key snapshots must not be resurrected as fresh keys.
- Deletion applies only to the active server file. Downloaded copies, old ZIPs, screenshots, clipboard contents and cloud/OS backups cannot be remotely erased. Do not claim forensic disk/RAM erasure or cross-machine synchronisation.

VERIFICATION BEFORE SAYING DONE
- Run the included Python tests against their temporary fixtures:
  python3 -B -m unittest discover -s character-portal/tests -q
  python3 -B -m unittest discover -s scripts -p 'test_*.py' -q
  (Use the verified Windows Python command there if applicable.)
- Test a separate temporary data directory and key file—not my real author store/pool. Confirm 1500 unique keys; one unlock leaves 1499; used plaintext is absent from the active key JSON; reuse fails; actual restart retains 1499 and still rejects the spent key. Test a simulated save failure and confirm no session/data loss. Do not spend my real keys just for QA.
- Verify /api/health, /, /static/app.js, /static/style.css and a character page on the selected localhost port. Open the actual UI if browser tools are available and check for loading/JavaScript/network errors. If only HTTP was tested, say that explicitly—do not call it a full browser verification.
- Compare my saved decisions.json SHA256/revision afterwards. Tests must never import/finalise QA proposals into my actual data.
- Keep the server running. Give me the working localhost URL, where to find the next unused key, the remaining key count and exact start/stop/resume instructions. Open reference mode first; I will use a real key when I want author access.
- Keep the terminal open. Ctrl+C stops this server. Restart the same normal command to resume the remaining pool; it must not generate replacement keys or restore spent ones.
- Arena workspace persistence is NOT automatic sync to this PC. Keep explicit story JSON backups after saving; importing story backups must never restore authentication keys.
```

## Key kaise use karna hai

App open karo → **Unlock author** → active JSON ka `key` paste karo. Successful unlock ke turant baad woh key file se hat jayegi aur next key `key` ban jayegi. Author mode ON hone ke baad same key dobara mat paste karo. Story data delete nahi hota.

Windows PowerShell mein next key dekhne ke liye, extracted folder se:

```powershell
(Get-Content -Raw .\character-portal\.runtime\author-launch.json | ConvertFrom-Json).key
```

Is command ka output private hai. Chat/screenshots mein share mat karo.
