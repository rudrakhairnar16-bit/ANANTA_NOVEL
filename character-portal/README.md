# ANANTA — Story Studio

**Ek local-first author workspace. Har entity ka apna page. Final authority tumhari.**

This is the implemented software approved after `ANANTA_PORTAL_PLAN.md`. That source document's old “coding pending” heading is a preserved historical planning marker, not a new approval gate. Software approval does **not** approve the suggested story designs, change the Bible, or authorise another chapter.

## Complete repository handoff

**`ANANTA-ALL-IN-ONE.zip`** contains the complete committed repository, not only the app's selected references: existing manuscripts/publications/Bible/continuity/scripts plus the portal, its actual saved decision journal, launchers and PC prompt. Root guide: `ANANTA_PC_START_HERE.md`; prompt: `character-portal/ANTIGRAVITY_PC_PROMPT.md`. The original novel README is preserved. `PACKAGE_MANIFEST.json` inside the ZIP records the exact branch/commit, saved revision and every source-file hash.

The snapshot is published on `arena/1c5d22c9-ananta-novel`, not automatically merged to `main`. Neither a Git upload nor this download approves story suggestions or authorises new chapters. Private keys/sessions/Git metadata/QA scratch and redundant rotating backups are excluded; the primary saved journal contains all its saved history. First PC start generates its own independent 1500-key pool, so no separate secret download is needed.

## Start on your own computer

You need **Python 3.10 or newer** and a modern browser. Tested with Python 3.11 and Chromium. No npm, pip, paid service, database or API key is needed for normal use.

1. Extract the complete `ANANTA-ALL-IN-ONE.zip` (recommended), the smaller portable app ZIP, or download this complete workspace. Keep its folder structure: the listed source Markdown files must remain alongside `character-portal/` at their original relative paths.
2. Open a terminal in the extracted **ANANTA-Studio** folder / repository root.
3. Start:

   ```sh
   python3 -B character-portal/server.py
   ```

   Windows, if `python3` is not recognised:

   ```powershell
   py -3 character-portal/server.py
   ```

4. Open the **private AUTHOR LINK** printed in that terminal. It unlocks one author session, then removes the key from the browser address bar.
5. Keep the terminal running. **Ctrl+C** stops the app. Start the same command again to continue; saved files survive. Sessions are intentionally temporary. Without `--launch-file`, each restart prints a fresh author link; with a private key file, remaining unused keys are reused without extending their expiry.

Default reference address: `http://127.0.0.1:8080/`. Opening this without the private author link is reference mode. Never share your author key. “Lock this session” ends it; use another unused key. See the persistent 1500-key PC setup below.

If port 8080 is busy, use `--port 8090`. Always use the address for the selected port. Do not run two servers against the same data folder; a writer lock prevents it. The `.writer.lock` file can remain after stopping—do **not** delete it to bypass a running server.

### Arena preview

The running Arena preview uses:

```sh
python3 -B character-portal/server.py --host 0.0.0.0 --port 8080 --launch-file character-portal/.runtime/author-launch.json
```

The preview opens in reference mode; the private handoff file contains your one-use author link. Keys are not in Git, JSON backups or the portable ZIP. Browser API calls are relative same-origin URLs; they never call the sandbox's localhost from your computer. Localhost addresses in this guide apply **only when the Python server runs on your own computer**.

### Persistent 1500-key PC setup

Use `--author-keys 1500 --launch-file character-portal/.runtime/author-launch.json` (1–1500 allowed; default count 1). On Windows the portable `Start Studio.bat` already uses those options. See **`ANTIGRAVITY_PC_PROMPT.md`** for the ready-to-paste PC setup prompt.

The private JSON is the **active key store**, not a static export. `keys` lists only unused keys; `key` and `url` identify the next unused one. **Successful unlock atomically removes the used key from the file, all URL aliases and the active in-memory pool before issuing a session.** No plaintext used-key log or credential backup is created. A failed file write creates no session and leaves the key unspent. Story decisions/history are separate and never deleted by authentication.

Restarting with the same `--launch-file` preserves the exact remaining pool; it does not recreate spent keys, top up an empty pool or extend expiry. `--author-keys` controls creation, not replenishment. Every key grants full access to the same workspace, not a separate account. Unused keys still expire **24 hours after generation**; sessions last up to seven days or a server restart. A restart ends sessions, not the unused durable pool. Keep all keys private.

To intentionally replace an expired/exhausted pool, stop the server and add `--rotate-author-keys --author-keys 1500` **once** to the usual command. Then remove the rotate flag for subsequent starts. This invalidates the old pool but never edits story data. Old, non-persistent launch snapshots are refused rather than silently reviving possibly consumed keys; explicit rotation is required for that one-time migration.

The CLI takes a separate OS lease on the active key file, as well as the decision workspace. Do not hand-edit/revert the key JSON while running; changes/corruption cause a visible failure, not a reset. Do not restore an older key-file backup: doing so can resurrect spent keys. Auto-removal applies only to this active file—not a downloaded copy, clipboard, screenshot, OS/cloud backup or a second offline machine. This is logical deletion, not certified forensic erasure. Generate separate pools on separate PCs, or stop the old server and move one authoritative current file. No PC/Arena sync is implied.

The normal portable ZIP excludes all credential files. A separately shared private key JSON can be moved into the PC `.runtime` folder while stopped, but is never included in story JSON/Markdown exports. The personal `--include-decisions` ZIP carries saved story work, not keys.

**Arena workspace persistence is not automatic sync to your PC.** Download the portable app / JSON backup explicitly. After making new decisions, use **Backups & settings → Download JSON backup** and keep your own copy. A ZIP is a snapshot at its creation, not live sync.

## A simple workflow

1. Open **Characters**, **Themes**, **Artifacts**, **Teams**, **Worlds**, **Kuls**, **Battles**, or **Companions**.
2. Read the short overview. Read-only facts, time-state and knowledge boundaries have labels and source links.
3. In **Your decisions**, choose a topic. Select a suggestion/alternative **or type freely**, including Hindi/Hinglish. Suggestions start unselected.
4. **Save draft** saves exactly your text to the server; it is **not approval**. Ctrl/Cmd+S works while editing an answer.
5. **Finalise decision** shows the exact value and requires explicit confirmation. It records an author plan, **not a manuscript edit**.
6. **Reopen** creates a new draft while retaining the previous approval. History contains both old and new values. Finalising a replacement does not erase the earlier journal.
7. **Review visible drafts** operates only on non-empty saved drafts in the visible topic. Review the text and uncheck anything you do not want to finalise. Hidden, blank, untouched and unsaved answers cannot enter the batch.

Your unsaved text survives in-app navigation and failed saves in the **same tab**. It is not saved to disk until the server confirms. Reload/closing warns if there is unsaved text; do not rely on browser memory as a backup. **Undo unsaved text** returns a field to its saved value.

The top refresh button reloads saved data **without discarding unsaved text**. If another tab saved first, the server returns a revision conflict rather than overwriting it. Refresh, compare, then explicitly save again. Duplicate an existing author tab if you need two tabs; a brand-new tab may open in reference mode because author credentials live in tab-scoped session storage.

### What is in the catalogue?

115 curated entries across eight modules, including 63 character **profiles/reference/office slots**, nine themes, ten artifact/weapon/ability concepts and linked worldbuilding boards. A slot is not a newly invented confirmed person. Some sources and biographies remain deliberately incomplete.

- **Story established**, **author-locked future**, **author-approved plan**, **suggestion/requested**, and **undefined/unresolved** are separate labels.
- Draft status is separate from reference authority. A future form is not currently attained; narrator/author knowledge is not automatically character knowledge.
- Exactly **five unique earlier Rudra approvals** are preserved. Jaagrut's role is mirrored on its artifact page, not counted or edited as a sixth independent decision.
- New weapon names/types, costs, animals, Watcher assignment, villain/divine rosters and tournament mechanics remain proposals/open unless you explicitly choose them.
- The catalogue is a manually curated, bounded reference—not exhaustive automatic extraction and **not an offline LLM**. Later amendments override older source shorthand. Unclear identities and old source garble are not silently repaired.
- **STOP140.** No Chapter 141/Book 8, Bible edits, reveals, reconciliations, publication, Git commits or pushes are triggered by this app.

For a canon-based entry, source facts/name remain read-only. Proposed identity, voice, history, power or knowledge revisions live in its planning fields. Themes have a proposed-title field. New original entries can be created, linked and edited as proposals. Archive hides an entry; it does not delete its decisions/history. The **Archived** filter restores access.

Search names, categories, reference facts and saved decision text. `/` focuses search. All controls are keyboard-accessible; dialogs close with Escape; mobile navigation supports focus return and hidden-drawer isolation.

## Your files

| Path | Purpose |
|---|---|
| `character-portal/data/catalog.json` | Curated, sourced reference and unselected proposals |
| `character-portal/data/decisions.json` | **Authoritative** drafts, approvals, original entries, archive state, revision and full journal |
| `character-portal/backups/` | Ten rotating previous-good recovery copies; ignored by Git |
| `character-portal/.runtime/` | Private launch information / generated downloads; ignored by Git |
| `character-portal/server.py`, `storage.py`, `static/` | Dependency-free application |

The decisions file is intentionally **not Git-ignored**: it is ordinary version-controllable authored data. The app never stages, commits, pushes or syncs it. Session tokens are not stored there. Keep private novel data on a trusted computer; backups and JSON exports contain your drafts and history.

An optional `--data-dir /your/chosen/folder` changes the store. For a directory named `data`, backups live in its sibling `backups`; otherwise they live inside the chosen directory's `backups/`. Keep the catalogue in the app's original `data/catalog.json`. Do not edit `decisions.json` by hand while the server is running.

### Save guarantees and limits

- IDs, types, exact field schemas, decisions/history and import scopes are validated server-side.
- Writes use a same-directory temporary file, flush/fsync and atomic replacement, with a previous-good backup before replacement.
- Optimistic revisions protect tabs; an advisory writer lease protects against duplicate CLI servers. This is a **single-author tool**, not a distributed multi-user database.
- A save is acknowledged only after durable replacement. Disk/permission errors are visible; a corrupt primary is never silently reset.
- Answer limit: **20,000 characters**. Store limit: **32 MiB**. Request/import upload ceiling: **40 MiB**, so a maximum-size exported store can be brought back. History limit: 50,000 events / 2,000 original entries. Export before reaching limits.
- Unsaved browser text is not crash-recoverable disk data. JSON backups are your portable recovery mechanism.

## Export / import

**Export page** offers entity JSON and Markdown. **Backups & settings** offers full-workspace versions. Markdown includes reference facts, forms, statuses, your saved values, unselected ideas and source paths. It is readable documentation, not an import format. JSON retains exact strings, IDs and history; it expects the matching bundled catalogue version.

To import:

1. Select a trusted ANANTA JSON backup.
2. Choose **Merge** (incoming matching decisions/entries replace those IDs; unmatched current work remains) or **Restore snapshot** (replace current decisions/original entries/archive state).
3. Click **Preview import**. Nothing changes. Expand the complete before/after decision and entry changes. Review archive changes and the imported journal count.
4. If the file contains any approval labels—including a retained approval inside a draft—review the approval list and **explicitly tick acceptance**. File labels alone never authorise writing.
5. Click the final import confirmation. A revision check and session-bound, ten-minute, one-use preview prevent stale/replayed imports. Both current and incoming journals are retained; the confirmed import gets its own event.

Entity backups can **only merge**. Required linked original-entry definitions and shared decision references are shown in the preview. Unrelated out-of-scope decisions are rejected. A restore may remove an original entry from active data, but its earlier events remain in history. Unsaved text in your tab remains unsaved; it is not silently imported or discarded.

Backups contain authored content, not proof of external authorship. Only import files you trust. Validation prevents malformed structure; it cannot certify the truth or authorship of someone's creative text. Stored text and source Markdown are rendered as text, never executable HTML.

## Recover a corrupt store

**Do not delete the file to make the error disappear.**

1. Stop the server. Keep a separate copy of the whole `data/` and `backups/` folders.
2. Inspect the recovery files named `decisions-r########-xxxxxxxxxx.json`. They are raw validated stores, not the downloadable backup envelope.
3. Explicitly restore the latest previous-good version:

   ```sh
   python3 -B character-portal/server.py --restore-backup latest
   ```

   Or select a known older file:

   ```sh
   python3 -B character-portal/server.py --restore-backup decisions-r00000003-0123456789.json
   ```

   Replace that example with an **actual listed filename**. Use the same `--data-dir` if you normally use a custom one.

The existing primary is preserved as `preserved-before-recovery-*.txt` before a verified recovery is applied. If the latest backup is also corrupt, startup refuses it; choose a verified older file instead. Nothing is silently reset or merged. After recovery, start normally next time—do not leave the restore option in your usual start command.

For an external full JSON export with a completely unusable primary: preserve/rename the broken file **while stopped**, start with a fresh empty store, then use the validated import preview/restore workflow. Keep the original preserved file until you verify the recovered decisions. Recovery cannot recreate edits that were never saved or backed up.

## Access and network scope

The default server binds only to `127.0.0.1`. Do not expose this standard-library server as a public multi-user/production service. On Arena, public reference/catalog/source browsing can include future-story spoilers; author work, writes, journal, backups and exports require the author session. The temporary key is valid for one unlock (up to 24 hours); sessions last up to seven days or a server restart.

Writes require the author session, matching origin and separate CSRF token. Host allowlisting supports loopback and Arena preview hosts; there is no permissive CORS. Source/static/backup paths are constrained. The content security policy and escaped text forbid story text becoming app code. Console logs omit request bodies, query strings, fragments and auth headers. Keys/links belong in private local runtime files, never in Git or exported data.

The browser sends its session token in `X-Ananta-Session`, so it does not depend on a preview gateway forwarding the standard `Authorization` header. Origin/CSRF validation still applies to every write. Existing local API clients may continue using `Authorization: Bearer ...`; tokens are never put in API query parameters or application logs.

For another trusted host, explicitly configure `--allow-host your.hostname`; binding to a network interface still requires a private author link and transport/security you control. This is not a promise that a shared computer or a compromised browser is secure.

## Tests and maintenance

The normal regression suite uses only the Python standard library and **temporary data**:

```sh
python3 -B -m unittest discover -s character-portal/tests -v
python3 -B -m unittest discover -s scripts -p 'test_*.py' -v
```

The second command is the repository's existing story suite; in the small portable package those unrelated repository tests may not be included. The application suite is included. No test approval is placed into the author's actual store.

`tools/build_catalog.py` explicitly rebuilds the catalogue from its curated definitions; it is a content-maintenance tool, **not automatic canon reconciliation**. It never reads/writes decisions or manuscripts. Review/version catalogue changes separately before applying them to saved work.

### Optional actual-browser checks (developer only)

Do **not** point these at real author data. They create/finalise disposable test ideas. Normal use does not require these packages. One Linux setup:

```sh
npm install --prefix /tmp/ananta-browser --no-audit --no-fund playwright-core @sparticuz/chromium axe-core
```

In a separate terminal, with a **new temporary** data directory:

```sh
python3 -B character-portal/server.py --host 0.0.0.0 --port 8081 --data-dir /tmp/ananta-portal-browser-test/data --launch-file /tmp/ananta-portal-qa-launch.json
```

Then:

```sh
ANANTA_TEST_CONFIRM=TEMPORARY_DATA_ONLY node character-portal/tests/browser_smoke.mjs
```

Set `ANANTA_TEST_STRIP_AUTHORIZATION=1` to simulate a preview gateway dropping the standard Authorization header during the browser suite.

Supported overrides: `ANANTA_TEST_URL` (loopback test server), `ANANTA_TEST_LAUNCH` (its private launch file), `ANANTA_BROWSER_MODULES` (development node_modules directory), `ANANTA_CHROMIUM_PATH` (your installed Chromium executable instead of the optional Linux binary), and `ANANTA_TEST_OUTPUT` (default `/tmp/ananta-portal-browser-results`). Stop the test server afterwards. Start with a fresh test directory / fresh author key for each full run. The script leaves screenshots/results outside the repository and never disables browser web security.

### Rebuild the all-in-one committed snapshot

After intentionally committing all current source and saved decisions, from a clean Git checkout:

```sh
python3 -B character-portal/tools/package_app.py --all-in-one
```

Output: `character-portal/.runtime/ANANTA-ALL-IN-ONE.zip`. This mode archives every committed repository file and the exact saved journal, preserves source bytes/README and executable metadata, and adds the commit/hash manifest. It refuses a dirty/uncommitted tree instead of pretending omitted changes were included. It does not commit, push, switch branches or include `.git`/runtime credentials itself. PC use of the extracted app still needs only Python, not Git.

### Rebuild a portable download

```sh
python3 -B character-portal/tools/package_app.py
```

The output is `character-portal/.runtime/ananta-story-studio.zip`, a self-contained app with its 11 read-only reference files and a clean initial journal. It excludes runtime secrets, Git and recovery copies. By default it does **not** copy later personal decisions; use a separate JSON backup to carry those. `--include-decisions` explicitly includes a current decision snapshot if you want to carry your authored work in the package. Treat that package as private. A packaged manifest hashes the allowlisted files.

See `CHECKS.md` for the build's actual verification results and limitations.
