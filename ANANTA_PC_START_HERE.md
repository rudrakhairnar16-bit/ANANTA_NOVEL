# ANANTA — complete repository + PC studio

## Ek ZIP, ab tak ka committed kaam

Use **`ANANTA-ALL-IN-ONE.zip`**, then extract its **`ANANTA-Studio`** folder. This is the complete committed repository snapshot—not just the studio's selected reference files. It includes the existing manuscripts, books/publication files, Bible, continuity notes, scripts/tests, discussion, approved portal plan, app, catalogue and saved decisions/history.

**`PACKAGE_MANIFEST.json`** records the exact Git commit/branch, saved decision revision and SHA256 of each included file. The original repository `README.md` is preserved unchanged. Git history/metadata, private author keys/sessions, temporary QA files and redundant rotating recovery copies are not in this download. The authoritative decision journal itself includes its full saved history.

Source branch: **`arena/1c5d22c9-ananta-novel`**. Uploading this branch is not a merge into `main`, a book publication or approval of unselected story proposals.

## PC par start

- Python **3.10+** and a modern browser are required. No npm/pip/cloud/database/API key for normal use.
- **Windows:** double-click **`Start Studio.bat`** and keep its terminal open.
- **macOS/Linux:** open a terminal in `ANANTA-Studio`, run **`sh start-studio.sh`**, and keep it open.
- Open **`http://127.0.0.1:8080/`** on that same PC.
- First start creates **1500 fresh local one-use keys** in `character-portal/.runtime/author-launch.json`. The next unused key is its `key` field. Paste it into **Unlock author**.
- Successful unlock atomically removes that key from the active file; saved story data is never deleted. Subsequent starts reuse remaining keys without resurrecting spent ones.
- Unused keys expire **24 hours after generation**. Sessions last up to seven days or server restart. Expired/exhausted pools require explicit rotation, not routine automatic regeneration.
- **Ctrl+C** stops the server. Run the same normal launcher to resume. Do not add `--rotate-author-keys` to the normal launcher.

If 8080 is owned by another application, do not kill it. The Antigravity prompt explains selecting another local port safely.

## Antigravity

Open the extracted **`ANANTA-Studio`** folder in Antigravity, open **`character-portal/ANTIGRAVITY_PC_PROMPT.md`**, and paste its **Copy-paste prompt** section into the agent. It contains process inspection, safe startup, temporary-data tests, key-consumption/restart checks and data-preservation requirements.

If using a repository checkout instead of the ZIP, make sure it is the source branch above with the new `character-portal/` app. Do not pull an older `main` over newer local decisions or silently switch/reset branches.

## Saved work and safety

- Actual saved drafts, approvals, original entries, archive state, revision and history live in **`character-portal/data/decisions.json`**. They are included in this committed snapshot; do not replace them with demo data.
- Auth keys are generated on the PC so this one ZIP needs no separate secret download. Existing Arena keys are deliberately not embedded or published to Git.
- This is a snapshot, **not live PC/Arena/Git sync**. Later PC edits need explicit story backups and separately authorised Git updates.
- Keep the ZIP private if it contains unpublished author plans. Use **Backups & settings → Download JSON backup** after editing.
- Auto-deletion applies only to the active key file, not old downloads, clipboard, screenshots or OS/cloud backups. Never run copied key pools on two independent machines and assume global one-use enforcement.
- Manuscripts/Bible/publications remain read-only references. **STOP140**. Software setup and Git storage do not finalise creative proposals or authorise Chapter141/Book8.

## Rebuild this complete ZIP

From a **clean committed Git checkout** with Git installed:

```sh
python3 -B character-portal/tools/package_app.py --all-in-one
```

Output: `character-portal/.runtime/ANANTA-ALL-IN-ONE.zip`. It archives the exact current committed tree and refuses uncommitted source/data changes instead of silently omitting them. The smaller `--include-decisions` app-only export remains available; see `character-portal/README.md`.
