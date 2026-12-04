# ANANTA Story Studio — verification record

## Result

The portal is implemented and the final browser acceptance run passed. Testing used disposable data directories, not the author's actual decision store. The real initial workspace contains no test approvals or invented completed biographies.

## Automated application and HTTP checks

`python3 -B -m unittest discover -s character-portal/tests -v`

**87 tests pass**, covering:

- Catalogue integrity, eight modules, 115 valid linked entries, 21 explicitly unfilled divine offices and exactly five unique earlier approvals.
- Proposal-only weapon names/types; Ira's future ancestry versus current character knowledge; separate unresolved references/counterparts.
- Free Unicode/exact whitespace, options, blank/invalid/oversized values, strict JSON/schema/history validation and mirrored decisions.
- Draft versus approval, explicit finalise, reopen with last approval, exact checked-scope atomic batch finalise and retained history.
- Original entries, links, proposal-only metadata, archive/restore and restart persistence.
- Stale revisions and simultaneous-thread protection; duplicate-server writer lease.
- Ten rotating previous-good backups, explicit recovery without resetting corruption, and backup-path allowlisting.
- Entity/full export and import validation, preview without writes, scoped shared-reference backups, exact snapshot round-trip, preserved journals, stale/replayed import rejection and explicit trust of imported approval labels.
- Real simulated disk replacement failure returning HTTP 500 without changing the primary file; live corruption reported instead of reset.
- Author-only private routes/writes, one-use bootstrap, session expiry, Origin/CSRF/Host checks, same-origin Arena preview-host writes, no permissive CORS, safe static/source paths and secret-free errors.

Tests use Python's standard library. Their “finalise” actions are test fixtures, not user decisions.

## Existing novel regression suite

`python3 -B -m unittest discover -s scripts -p 'test_*.py' -v`

**74/74 pass.** Existing tests/checker were not edited or weakened.

## Actual browser acceptance

`tests/browser_smoke.mjs` completed **13 acceptance groups** in headless Chromium, with browser web security **enabled**:

1. Public reference browsing, skip link and keyboard search.
2. Author unlock, initially unselected suggestions and save-draft-only behaviour.
3. Explicit finalise, reopen and previous/new per-page history.
4. Custom Hindi/Unicode text, Ctrl+S focus retention, reload survival and stored-HTML/script text escaping.
5. Visible-section partial review excludes unchecked and hidden fields.
6. Original-entry create/edit/link/archive/restore flows.
7. Entity JSON/Markdown and full JSON downloads; preview/cancel; explicit imported-approval trust; confirmed restore round-trip.
8. Two-tab stale 409, refresh without losing local text, explicit retry.
9. Visible failed-save error with retained local text, unchanged saved value and successful retry. The browser case deliberately mocks the failure; the separate HTTP test exercises an actual failing filesystem replacement.
10. Invalid JSON/non-ANANTA imports visibly rejected without a write.
11. All **115 deep-linked catalogue pages** and all **8 module lists** rendered.
12. Representative pages at **320, 390, 768, 1024 and 1440 px**: no horizontal page overflow. Mobile drawer uses inert hidden navigation, Escape and focus return.
13. Automated axe WCAG A/AA scans on overview, Rudra overview, Ira decisions and settings: **zero violations in those scans**.

No uncaught page errors and **no external application requests** were observed. All normal app assets/API traffic was local/same-origin. Optional Node/Chromium/axe packages were used only for testing, outside the repository—not as application runtime dependencies.

Two real responsive issues discovered during iteration (narrow settings grid and the authenticated tablet header) were fixed, then the complete final browser run passed. Earlier test-harness selector failures were also corrected; a partial run was not reported as a complete pass.

### Author-session handoff follow-up

A real preview attempt logged successful unlock (200) immediately followed by rejected state access (401), leaving the one-use key consumed. The browser no longer relies on the gateway preserving `Authorization`: it sends `X-Ananta-Session` instead. Server-side session checks, Origin and CSRF protections are unchanged; legacy Bearer API clients remain supported. Import-preview binding and logout use the same canonical session identity.

Three new HTTP regressions cover dedicated-header reads/writes, invalid credentials/Origin/CSRF rejection, and session-bound import/logout. **60/60 application tests and 74/74 existing novel tests pass.** A targeted Chromium run explicitly stripped Authorization from every API request and verified unlock → private state, navigation, reload, draft save, export, confirmed import and logout across 19 API requests, with no page errors. This follow-up was a targeted auth regression check, not a rerun of all 115 pages. The real saved store stayed byte-identical; only disposable QA data was edited. A fresh unused key was generated by restarting the preview after the code fix.

### Seven independent one-use keys

The earlier multi-key implementation supported `--author-keys 7`, with a default of one and maximum of 20. This historical behaviour is superseded by the persistent 1500-key follow-up below. Every generated key is unique, individually spent under the auth lock, and expires after 24 hours or restart. Using one key never spends the others or invalidates their sessions. There are no new public key-issuance endpoints, account roles or weaker Origin/CSRF checks. Launch keys stay in a mode-0600 private runtime file, not the decision journal or portable download.

Six additional regressions verify independent one-use behaviour, malformed credentials/rate limiting, expiry, simultaneous replay, bounded counts/default compatibility, and all seven keys over real HTTP including isolated logout. **66/66 application tests and 74/74 novel regressions pass.** A separate Chromium check unlocked seven isolated browser contexts using disposable keys with Authorization stripped, verified a shared saved draft, rejected every spent key, and confirmed logout of one session leaves the others active. All 54 API requests completed as expected, with zero page errors. These are targeted auth checks, not a new full-catalogue visual audit.

The real author preview was restarted with seven new keys. Its saved primary remained exactly byte-identical at revision **39**, retaining all **33 saved fields and 39 history events**. None of the seven delivered keys was consumed by verification. The 345-file source-preservation audit still passes.

### Persistent 1500-key follow-up

The key count now accepts 1–1500 (default 1). With `--launch-file`, the private JSON is a durable active pool: only unused keys remain. Successful unlock removes the key from every JSON alias and the in-memory active tuple before issuing a session. Remaining keys survive restart; spent keys do not come back. A changed/corrupt/missing file or failed atomic replacement fails closed, without starting a session or changing story data. The CLI holds an additional OS key-file lease. Explicit `--rotate-author-keys` is required for replacement, including migration from the older non-persistent snapshot format.

Fourteen new regression tests cover 1500 unique keys, complete plaintext removal from the active JSON, persistence, exhaustion, replay, simultaneous consumption, expiry without renewal, explicit rotation, strict schema/legacy-file rejection, separate private file/lease, protected story/static paths, port changes and HTTP success/failure ordering. **80/80 application tests and 74/74 novel regressions pass.** All tests use disposable credentials/data. Twenty-four-hour key expiry remains unchanged; external copies and old backups cannot be remotely erased or synchronised.

`ANTIGRAVITY_PC_PROMPT.md` documents PC setup, independent local pools, safe transfer, restart/rotation and honest verification. Normal portable exports still exclude credentials; a separately requested personal app ZIP may include the saved decision snapshot.

**Actual extracted-package check:** the personal ZIP retained the exact real revision-39 decision snapshot and passed all **80 included tests with `python3 -S`**. On a separate port, its independent CLI created 1500 disposable keys. Chromium unlocked one: 1500 → 1499, used plaintext absent from every active-file alias, replay 401. A draft was saved/reloaded only in the temporary copied workspace. The process was then genuinely stopped and restarted on the same files: the key file stayed byte-identical at 1499, expiry unchanged, and the spent key was still rejected. Unlocking via the real UI with the next key left 1498; exact copied revision-40 Unicode draft bytes survived re-authentication. Desktop/mobile author UI had no page errors while the standard Authorization header was stripped. An initial restart-check harness mistakenly expected a same-document fragment navigation to rerun startup; it was corrected to use the actual Unlock dialog, then the full restart check passed.

The real author's primary stayed byte-identical at revision **39** (33 saved fields, 39 history events), with no QA edits. **1500 fresh real keys**, disjoint from the previous seven, were created privately and left unused by final verification. The live server now resumes that durable pool without a rotate flag. Static handoffs contain no duplicate plaintext lists; only the active private key JSON is authoritative. The personal ZIP includes saved work but no keys; credential JSON is a separate private transfer, not a story backup. All 343 tracked files plus the preserved discussion and plan remained unchanged.

The portable Python CLI/browser checks ran on Linux. The Windows `.bat` launcher and PC instructions are included, but a physical Windows/Antigravity installation was not available for execution here. The prompt requires local verification rather than treating these tests as proof of the user's own PC setup.

### Real process restart

After browser edits, the test server was stopped, started again on the same data directory, and unlocked with a new session. Exact revision **18**, decisions/statuses, original entries, archive state and complete history matched the pre-stop browser state. The primary JSON SHA256 was unchanged across restart/re-authentication; saved notes were verified again in the browser.

### Preservation

The audit below records the original implementation delivery before the later explicit request to commit/push the portal and saved data. The original 343 source files and two discussion/plan documents remain byte-identical; the later authorised software/data commit changes HEAD intentionally. Its exact identity is recorded by the generated all-in-one manifest and the final remote receipt.

A pre-build SHA256 manifest was compared after implementation:

- **343 tracked repository files + discussion + portal plan = 345 files byte-identical.**
- Bible, manuscripts, continuity records, all publication files and existing scripts unchanged.
- Discussion SHA256: `9f42499e8562b5361dd2d56273524cb551433acf0597e2914ad1bb91bd3e4a45`.
- Plan SHA256: `0386b3d87bcb0b086aa4189872b58c2251b687221a179cf61851bc8128bc9c3f`.
- Published Book7 SHA256 remains `3b1f79442d258ff0c9fcf5a7d69379303544bf5ddaffc241cf603824828f0864`.
- Branch remains `arena/1c5d22c9-ananta-novel`; HEAD remains `1f78ef3da01840e5a60c0cddd06188dea0ecda9b`.
- No commit, push, PR, source/Bible edit, new creative lock or Chapter141/Book8 was made.

## Portable package

The allowlisted packager includes application code, catalogue, a clean initial decision store, this guide/check record, application tests and the 11 required read-only source files. It excludes private runtime keys, sessions, rotating backups, Git metadata and all QA test data. A manifest hashes the packaged files.

**Portable validation passed:** the original extracted package passed 57/57 tests with `python3 -S`, then its CLI started independently, served a healthy API, unlocked an author session, retained a clean store and opened all 11 bundled read-only sources. After the persistent-key repair, the current package was rebuilt and its expanded **80/80 included tests** were rerun with site packages disabled; the updated manifest was verified again. Runtime secrets, QA data and test approvals were not packaged.

## Complete repository / one-ZIP handoff

The user subsequently requested that all current work and saved data be added to the repository before delivery of a prompt and a single complete ZIP. This authorises a software/data commit and push on **`arena/1c5d22c9-ananta-novel`**, not a branch switch, `main` merge, manuscript edit or new creative approval. Private keys, sessions, runtime QA and redundant rotating backups remain excluded. The real primary includes its complete saved journal; it is not replaced by the clean-demo export.

`tools/package_app.py --all-in-one` now requires a clean committed tree and archives the complete Git source snapshot with its original root README and all books/sources. Root PC guide/Windows and Unix launchers and the updated Antigravity prompt are included. `PACKAGE_MANIFEST.json` records the exact commit, branch, saved revision and every included file hash. A dirty tree is refused instead of silently omitting new source or saved decisions. Unsafe/private paths, links, duplicate entries, manifest shadowing and invalid required snapshots are rejected.

Seven new archive regressions bring the current suite to **87/87 passing application tests**, alongside **74/74 existing novel tests**. They cover byte/mode preservation, complete archive coverage, commit/hash metadata, dirty-tree refusal and safe exclusions. Live credentials are not needed in the one-ZIP bundle: first PC launch creates an independent 1500-key local pool with the already-tested durable consumption behaviour. This is not automatic PC/Arena/Git sync.

Delivery verification must compare the pushed remote SHA with local HEAD, then build/check the actual all-in-one archive from that commit, run its included suites using a disposable extraction, and verify the author's real saved journal remains byte-identical. Push success is not inferred from a local commit. Physical Windows/Antigravity execution is still not claimed.

## Limits of these results

- Browser checks used Chromium emulated viewports, not physical phones, native Safari or an exhaustive screen-reader audit. Zero axe findings is not a claim of complete accessibility certification.
- The standard-library server is a bounded single-author/local tool, not a security-audited public multi-user service. Loopback is the default; network previews need the private author session.
- Source curation is intentional but not exhaustive automated canon extraction. Missing designs/identities remain open. Recommendations are curated drafts, not an offline LLM or a guarantee of originality.
- Unsaved text is tab memory, not crash-proof storage. Arena persistence is not automatic PC sync; keep exported backups.
