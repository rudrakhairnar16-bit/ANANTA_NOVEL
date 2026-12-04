"""Local regression tests. All mutable data lives in TemporaryDirectory, never the real workspace."""
import copy
import http.client
import json
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import unittest
from urllib.parse import quote

PORTAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PORTAL))
from storage import DecisionStore, PortalError, load_catalog, strict_json_loads, custom_fields
from server import PortalApplication, PortalHTTPServer, WorkspaceLease

CATALOG = load_catalog(PORTAL / "data/catalog.json", PORTAL.parent)


class CatalogTests(unittest.TestCase):
    def test_all_modules_and_links(self):
        self.assertEqual(set(CATALOG["kind_ids"]), {"characters", "themes", "artifacts", "factions", "worlds", "kuls", "battles", "companions"})
        self.assertGreaterEqual(len(CATALOG["entities"]), 100)
        ids = {e["id"] for e in CATALOG["entities"]}
        for entity in CATALOG["entities"]:
            self.assertTrue(set(entity["links"]).issubset(ids))
            self.assertTrue(entity["fields"])

    def test_only_five_unique_earlier_decisions(self):
        approved = [(e["id"], f["id"]) for e in CATALOG["entities"] for f in e["fields"]
                    if (f.get("baseline") or {}).get("status") == "approved_plan" and not f.get("mirror_of")]
        self.assertEqual(len(approved), 5)
        self.assertEqual({e for e, _ in approved}, {"rudra-vashisht"})

    def test_candidates_are_not_canon(self):
        for eid in ("lakshya", "vidaar", "arka", "yugm", "ekagra"):
            entity = next(e for e in CATALOG["entities"] if e["id"] == eid)
            self.assertEqual(entity["status"], "proposal")
            for fid in ("name", "weapon-type", "cost", "counter"):
                self.assertIsNone(next(f for f in entity["fields"] if f["id"] == fid)["baseline"])

    def test_unresolved_roles_and_timelines_not_merged(self):
        by_id = {e["id"]: e for e in CATALOG["entities"]}
        for eid in ("prologue-lord-reference", "city-officer-reference", "right-hand-reference"):
            self.assertEqual(by_id[eid]["status"], "unresolved")
        self.assertNotEqual(by_id["alternate-aadhya"]["id"], by_id["aadhya-sharma"]["id"])
        rudra = by_id["rudra-vashisht"]
        self.assertEqual([f["status"] for f in rudra["forms"]], ["established", "established", "future", "future", "future"])

    def test_ira_ancestry_is_future_not_current_character_knowledge(self):
        ira = next(e for e in CATALOG["entities"] if e["id"] == "ira-mishra")
        birth = next(f for f in ira["facts"] if f["label"] == "Author-only birth lineage")
        self.assertEqual(birth["status"], "future")
        self.assertIn("187–188", birth["value"])
        self.assertEqual(ira["forms"][0]["state"].split(";")[0], "Attained · Ch54")

    def test_roster_has_twenty_one_unfilled_divine_offices(self):
        offices = [e for e in CATALOG["entities"] if e["category"] == "Divine office slots"]
        self.assertEqual(len(offices), 21)
        self.assertTrue(all(e["status"] == "unresolved" for e in offices))


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DecisionStore(Path(self.tmp.name) / "data", CATALOG)

    def tearDown(self):
        self.tmp.cleanup()

    def payload(self, action="draft", value="My own decision", fid="notes", eid="rudra-vashisht", **extra):
        return dict(entity_id=eid, field_id=fid, action=action, value=value, input_mode="custom", expected_revision=self.store.read()["revision"], **extra)

    def test_first_start_is_empty_no_demo_actions(self):
        state = self.store.read()
        self.assertEqual(state["revision"], 0)
        self.assertEqual(state["decisions"], {})
        self.assertEqual(state["history"], [])

    def test_draft_is_not_approval(self):
        state = self.store.update_decision(self.payload())
        decision = state["decisions"]["rudra-vashisht::notes"]
        self.assertEqual(decision["draft"], "My own decision")
        self.assertIsNone(decision["approved"])
        self.assertEqual(decision["status"], "draft")
        self.assertEqual(state["history"][0]["action"], "draft")

    def test_finalise_needs_confirmation_and_nonempty(self):
        for payload in (self.payload(action="finalise"), self.payload(action="finalise", value="  ", confirm=True)):
            with self.assertRaises(PortalError):
                self.store.update_decision(payload)
        self.assertEqual(self.store.read()["revision"], 0)

    def test_finalise_reopen_retains_previous_approval(self):
        state = self.store.update_decision(self.payload(action="finalise", confirm=True))
        state = self.store.update_decision(self.payload(action="reopen"))
        decision = state["decisions"]["rudra-vashisht::notes"]
        self.assertEqual(decision["approved"], "My own decision")
        self.assertEqual(decision["draft"], "My own decision")
        self.assertEqual(decision["status"], "draft")
        self.assertEqual(len(state["history"]), 2)

    def test_reopen_seed_approval_retains_original(self):
        state = self.store.update_decision(self.payload(action="reopen", fid="goal"))
        self.assertIn("power", state["decisions"]["rudra-vashisht::goal"]["approved"])

    def test_saving_new_draft_does_not_remove_approved(self):
        self.store.update_decision(self.payload(action="finalise", confirm=True))
        state = self.store.update_decision(self.payload(value="Next draft"))
        self.assertEqual(state["decisions"]["rudra-vashisht::notes"]["approved"], "My own decision")
        self.assertEqual(state["decisions"]["rudra-vashisht::notes"]["draft"], "Next draft")

    def test_unicode_and_exact_spacing_preserved(self):
        value = "  Rudra ka apna फैसला\nनमस्ते — <script>alert(1)</script>  "
        state = self.store.update_decision(self.payload(value=value))
        self.assertEqual(state["decisions"]["rudra-vashisht::notes"]["draft"], value)
        self.assertEqual(self.store.read()["decisions"], state["decisions"])

    def test_stale_revision_rejected_without_overwrite(self):
        payload = self.payload()
        self.store.update_decision(payload)
        with self.assertRaises(PortalError) as cm:
            self.store.update_decision(payload)
        self.assertEqual(cm.exception.status, 409)
        self.assertEqual(self.store.read()["revision"], 1)

    def test_bool_revision_is_not_valid(self):
        payload = self.payload()
        payload["expected_revision"] = False
        with self.assertRaises(PortalError):
            self.store.update_decision(payload)

    def test_invalid_field_option_and_mirror_rejected(self):
        for payload in (self.payload(fid="not-a-field"), self.payload(eid="../../outside"), self.payload(eid="lakshya", fid="role"), {**self.payload(), "input_mode":"option"}):
            with self.assertRaises(PortalError):
                self.store.update_decision(payload)
        self.assertEqual(self.store.read()["revision"], 0)

    def test_real_option_can_be_saved_not_approved(self):
        e = next(e for e in CATALOG["entities"] if e["id"] == "lakshya")
        f = next(f for f in e["fields"] if f["id"] == "name")
        payload = self.payload(eid="lakshya", fid="name", value=f["recommendation"]["value"])
        payload["input_mode"] = "option"
        state = self.store.update_decision(payload)
        self.assertIsNone(state["decisions"]["lakshya::name"]["approved"])

    def test_save_survives_store_restart(self):
        self.store.update_decision(self.payload())
        restarted = DecisionStore(self.store.directory, CATALOG)
        self.assertEqual(restarted.read()["decisions"]["rudra-vashisht::notes"]["draft"], "My own decision")

    def test_bulk_only_checked_saved_drafts_atomic(self):
        self.store.update_decision(self.payload(fid="notes"))
        self.store.update_decision(self.payload(fid="turning-choice", value="A costly choice"))
        state = self.store.finalise_drafts({"entity_id":"rudra-vashisht", "fields":["notes"], "expected_revision":2, "confirm":True})
        self.assertEqual(state["decisions"]["rudra-vashisht::notes"]["status"], "approved")
        self.assertEqual(state["decisions"]["rudra-vashisht::turning-choice"]["status"], "draft")

    def test_bulk_rejects_unanswered_and_blank_without_partial_write(self):
        self.store.update_decision(self.payload())
        for fields in (["notes", "fear"], [], ["notes", "notes"]):
            with self.assertRaises(PortalError):
                self.store.finalise_drafts({"entity_id":"rudra-vashisht", "fields":fields, "expected_revision":1, "confirm":True})
        self.assertEqual(self.store.read()["revision"], 1)
        self.assertEqual(self.store.read()["decisions"]["rudra-vashisht::notes"]["status"], "draft")

    def test_custom_entity_creation_edit_and_archive_restore(self):
        state, eid = self.store.update_entity({"kind":"characters", "name":"My नया character", "summary":"My idea", "expected_revision":0})
        self.assertTrue(eid.startswith("user-"))
        state, eid2 = self.store.update_entity({"id":eid,"kind":"characters", "name":"Edited name", "expected_revision":1})
        self.assertEqual(eid2, eid)
        self.assertEqual(state["custom_entities"][0]["status"], "proposal")
        state = self.store.archive({"entity_id":eid,"archived":True,"expected_revision":2})
        self.assertIn(eid,state["archived"])
        state = self.store.archive({"entity_id":eid,"archived":False,"expected_revision":3})
        self.assertNotIn(eid,state["archived"])
        self.assertEqual(len(state["history"]),4)

    def test_custom_entry_cannot_claim_canon_metadata(self):
        state, eid = self.store.update_entity({"kind":"themes","name":"A dilemma","expected_revision":0})
        for edit in ({"status":"established"}, {"sources":["bible"]}, {"fields":[]}):
            data = copy.deepcopy(state)
            data["custom_entities"][0].update(edit)
            with self.assertRaises(PortalError):
                self.store.validate_state(data)
        with self.assertRaises(PortalError):
            self.store.update_entity({"id":"rudra-vashisht","kind":"characters","name":"Wrong","expected_revision":1})

    def test_corrupt_store_is_not_reset(self):
        self.store.path.write_text("{broken")
        with self.assertRaises(PortalError):
            DecisionStore(self.store.directory,CATALOG)
        self.assertEqual(self.store.path.read_text(),"{broken")

    def test_backups_rotated_and_explicit_recovery(self):
        for i in range(12):
            self.store.update_decision(self.payload(value=f"Draft {i}"))
        self.assertEqual(len(self.store.list_backups()),10)
        self.store.path.write_text("corrupt")
        recovered = DecisionStore(self.store.directory,CATALOG,restore_backup="latest")
        self.assertGreater(recovered.read()["revision"],0)
        self.assertTrue(list(self.store.backups.glob("preserved-before-recovery-*.txt")))

    def test_backup_path_traversal_rejected(self):
        for name in ("../../ANANTA_MASTER_BIBLE.md", "../decisions.json", "decisions.json"):
            with self.assertRaises(PortalError):
                self.store.backup_path(name)

    def test_export_import_preview_does_not_write(self):
        self.store.update_decision(self.payload(action="finalise",confirm=True))
        backup = self.store.export()
        other = DecisionStore(Path(self.tmp.name)/"other",CATALOG)
        candidate, summary = other.preview_import(backup)
        self.assertEqual(other.read()["revision"],0)
        self.assertEqual(summary["approved_in_backup"],1)
        state = other.commit_import(candidate,0)
        self.assertEqual(state["decisions"]["rudra-vashisht::notes"]["approved"],"My own decision")
        self.assertGreaterEqual(len(state["history"]),2)

    def test_import_validation_no_unknown_fields_or_versions(self):
        backup = self.store.export()
        bad = copy.deepcopy(backup);bad["version"]=999
        with self.assertRaises(PortalError):self.store.preview_import(bad)
        bad = copy.deepcopy(backup);bad["catalog_version"]="other"
        with self.assertRaises(PortalError):self.store.preview_import(bad)
        bad = copy.deepcopy(backup);bad["state"]["archived"]=[{}]
        with self.assertRaises(PortalError):self.store.preview_import(bad)
        bad = copy.deepcopy(backup);bad["state"]["decisions"]={"unknown::field":{}}
        with self.assertRaises(PortalError):self.store.preview_import(bad)
        self.assertEqual(self.store.read()["revision"],0)

    def test_entity_backup_can_only_merge_and_custom_relations_portable(self):
        state, b = self.store.update_entity({"kind":"themes","name":"Related theme","expected_revision":0})
        state, a = self.store.update_entity({"kind":"characters","name":"Person","links":[b],"expected_revision":1})
        self.store.update_decision(self.payload(eid=a,fid="goal"))
        backup = self.store.export(a)
        other = DecisionStore(Path(self.tmp.name)/"other",CATALOG)
        candidate, _ = other.preview_import(backup)
        self.assertEqual(len(candidate["custom_entities"]),2)
        with self.assertRaises(PortalError):other.preview_import(backup,"restore")

    def test_history_retained_across_restore(self):
        old = self.store.export()
        self.store.update_decision(self.payload())
        candidate, _ = self.store.preview_import(old,"restore")
        restored = self.store.commit_import(candidate,1)
        self.assertEqual(restored["decisions"],{})
        self.assertEqual([e["action"] for e in restored["history"]],["draft","import"])

    def test_markdown_keeps_draft_approval_reference_distinct(self):
        self.store.update_decision(self.payload(value="Draft text"))
        content = self.store.markdown_export("rudra-vashisht")
        self.assertIn("DRAFT — not approved: Draft text",content)
        self.assertIn("Previously approved in discussion",content)
        self.assertIn("Author decisions are not manuscript implementation",content)

    def test_failed_replace_retains_previous_store(self):
        from unittest.mock import patch
        before=self.store.path.read_bytes()
        with patch("storage.os.replace",side_effect=OSError("disk full")):
            with self.assertRaises(OSError):self.store.update_decision(self.payload())
        self.assertEqual(self.store.path.read_bytes(),before)


    def test_history_snapshots_and_nonempty_prior_approvals_validated(self):
        self.store.update_decision(self.payload())
        for change in ({"status":"approved", "approved":" "}, {"status":"draft", "approved":" "}):
            bad = self.store.read()
            bad["decisions"]["rudra-vashisht::notes"].update(change)
            with self.assertRaises(PortalError):self.store.validate_state(bad)
        bad = self.store.read();bad["history"][0]["after"]={"arbitrary":{"nested":"data"}}
        with self.assertRaises(PortalError):self.store.validate_state(bad)
        bad = self.store.read();bad["history"][0]["action"]=[]
        with self.assertRaises(PortalError):self.store.validate_state(bad)

    def test_oversize_null_and_lone_surrogate_rejected_without_write(self):
        before = self.store.path.read_bytes()
        for value in ("x"*20001, None, "a\x00b", "\ud800"):
            with self.assertRaises(PortalError):self.store.update_decision(self.payload(value=value))
        self.assertEqual(before,self.store.path.read_bytes())

    def test_strict_json_and_schema_reject_ambiguity(self):
        for raw in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}'):
            with self.assertRaises(ValueError):strict_json_loads(raw)
        bad = self.store.read();bad["schema_version"]=True
        with self.assertRaises(PortalError):self.store.validate_state(bad)
        backup=self.store.export();backup["version"]=True
        with self.assertRaises(PortalError):self.store.preview_import(backup)

    def test_runtime_corruption_fails_closed_without_reset(self):
        self.store.update_decision(self.payload())
        self.store.path.write_text("not json")
        with self.assertRaises(PortalError):self.store.update_decision(self.payload())
        self.assertEqual(self.store.path.read_text(),"not json")

    def test_concurrent_threads_do_not_overwrite(self):
        from concurrent.futures import ThreadPoolExecutor
        payload = self.payload()
        def update(_):
            try:return self.store.update_decision(payload)["revision"]
            except PortalError as exc:return exc.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(update,range(2)))
        self.assertEqual(sorted(results),[1,409])
        self.assertEqual(len(self.store.read()["history"]),1)

    def test_stale_import_cannot_override_intervening_save(self):
        backup=self.store.export()
        candidate,_=self.store.preview_import(backup)
        self.store.update_decision(self.payload())
        with self.assertRaises(PortalError) as cm:self.store.commit_import(candidate,0)
        self.assertEqual(cm.exception.status,409)
        self.assertEqual(self.store.read()["revision"],1)

    def test_entity_shared_reference_roundtrip_and_scope_guard(self):
        self.store.update_decision(self.payload(eid="rudra-vashisht",fid="jaagrut-role",action="finalise",confirm=True))
        backup=self.store.export("lakshya")
        self.assertEqual(set(backup["state"]["decisions"]),{"rudra-vashisht::jaagrut-role"})
        other=DecisionStore(Path(self.tmp.name)/"other",CATALOG)
        candidate,_=other.preview_import(backup)
        self.assertIn("rudra-vashisht::jaagrut-role",candidate["decisions"])
        bad=self.store.export();bad.update(scope="entity",entity_id="shankh")
        with self.assertRaises(PortalError):other.preview_import(bad)

    def test_complete_snapshot_roundtrip_ids_status_history_and_archives(self):
        state,eid=self.store.update_entity({"kind":"themes","name":"A question","expected_revision":0})
        self.store.update_decision(self.payload(eid=eid,fid="dilemma",action="finalise",confirm=True))
        self.store.update_decision(self.payload(eid=eid,fid="dilemma",value="A revised draft"))
        self.store.archive({"entity_id":eid,"archived":True,"expected_revision":3})
        snapshot=self.store.read();backup=self.store.export()
        other=DecisionStore(Path(self.tmp.name)/"other",CATALOG)
        candidate,summary=other.preview_import(backup)
        self.assertEqual(summary["approved_in_backup"],1)  # Includes retained approval in a draft.
        self.assertEqual(summary["decision_changes"][0]["after"],snapshot["decisions"][f"{eid}::dilemma"])
        self.assertEqual(len(summary["entity_changes"]),1)
        self.assertEqual(len(summary["archive_changes"]),1)
        result=other.commit_import(candidate,0)
        for key in ("decisions","custom_entities","archived"):
            self.assertEqual(result[key],snapshot[key])
        self.assertEqual(result["history"][:-1],snapshot["history"])

    def test_journal_event_conflict_and_custom_type_change_rejected(self):
        state,eid=self.store.update_entity({"kind":"themes","name":"Theme","expected_revision":0})
        bad=self.store.export();bad["state"]["history"][0]["label"]="Tampered old event"
        with self.assertRaises(PortalError):self.store.preview_import(bad)
        bad=self.store.export();bad["state"]["custom_entities"][0]["kind"]="worlds"
        bad["state"]["custom_entities"][0]["fields"]=custom_fields("worlds")
        with self.assertRaises(PortalError):self.store.preview_import(bad)

    def test_writer_lease_rejects_duplicate_cli_server_and_releases(self):
        lease=WorkspaceLease(self.store.directory)
        try:
            with self.assertRaises(PortalError):WorkspaceLease(self.store.directory)
        finally:lease.close()
        second=WorkspaceLease(self.store.directory);second.close()


class AuthorKeyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = PortalApplication(Path(self.tmp.name) / "data", author_key_count=7)
        self.before = self.app.store.path.read_bytes()

    def tearDown(self):
        self.assertEqual(self.app.store.path.read_bytes(), self.before)
        self.tmp.cleanup()

    def test_seven_unique_independent_one_use_keys(self):
        self.assertEqual(len(set(self.app.author_keys)), 7)
        sessions = []
        for key in self.app.author_keys:
            self.assertTrue(key.isascii())
            self.assertGreaterEqual(len(key), 24)
            sessions.append(self.app.unlock(key, "local"))
            with self.assertRaises(PortalError) as error:
                self.app.unlock(key, "local")
            self.assertEqual(error.exception.status, 401)
        self.assertEqual(len({s["token"] for s in sessions}), 7)
        self.assertEqual(len({s["csrf"] for s in sessions}), 7)
        for session in sessions:
            self.assertEqual(self.app.session("Bearer " + session["token"])["csrf"], session["csrf"])
        self.assertEqual(self.app.key_pool.consumed_count, 7)
        self.assertEqual(self.app.author_keys, ())

    def test_bad_keys_never_consume_unused_keys_or_leak_them(self):
        for key in (None, 1, [], {}, "गलत key", "short", "x" * 257, "unknown" * 8):
            with self.assertRaises(PortalError) as error:
                self.app.unlock(key, "local")
            self.assertEqual(error.exception.status, 401)
            for secret in self.app.author_keys:
                self.assertNotIn(secret, str(error.exception))
        with self.assertRaises(PortalError) as error:
            self.app.unlock("wrong", "local")
        self.assertEqual(error.exception.status, 429)
        self.assertEqual(self.app.key_pool.consumed_count, 0)
        # Correct unspent credentials still work, even behind a shared preview IP.
        self.app.unlock(self.app.author_keys[-1], "local")
        self.assertEqual(self.app.key_pool.consumed_count, 1)

    def test_expired_keys_do_not_start_sessions(self):
        from unittest.mock import patch
        with patch("server.time.time", return_value=self.app.key_expires + 1):
            for key in self.app.author_keys:
                with self.assertRaises(PortalError) as error:
                    self.app.unlock(key, "local")
                self.assertEqual(error.exception.status, 401)
        self.assertFalse(self.app.sessions)
        self.assertEqual(self.app.key_pool.consumed_count, 0)

    def test_simultaneous_use_consumes_only_one_key_once(self):
        from concurrent.futures import ThreadPoolExecutor
        shared_key = self.app.author_keys[0]
        def use_key(_):
            try:
                self.app.unlock(shared_key, "local")
                return 200
            except PortalError as error:
                return error.status
        with ThreadPoolExecutor(max_workers=6) as pool:
            outcomes = list(pool.map(use_key, range(6)))
        self.assertEqual(outcomes.count(200), 1)
        self.assertEqual(outcomes.count(401), 5)
        self.assertEqual(len(self.app.sessions), 1)
        for key in self.app.author_keys:
            self.app.unlock(key, "local")
        self.assertEqual(len(self.app.sessions), 7)

    def test_key_count_is_bounded_and_default_remains_one(self):
        for count in (0, -1, 1501, True, 1.5, "7", None):
            with self.assertRaises(PortalError):
                PortalApplication(Path(self.tmp.name) / "invalid", author_key_count=count)
        self.assertFalse((Path(self.tmp.name) / "invalid").exists())
        app = PortalApplication(Path(self.tmp.name) / "default")
        self.assertEqual(app.author_keys, (app.author_key,))

    def test_seven_keys_unlock_over_http_without_authorization_header(self):
        server = PortalHTTPServer(("127.0.0.1", 0), self.app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def request(method, path, payload=None, session=None, origin=None):
            headers = {"Origin": origin or f"http://127.0.0.1:{server.server_port}"}
            if session:
                headers["X-Ananta-Session"] = session["token"]
                headers["X-Ananta-CSRF"] = session["csrf"]
            body = None
            if payload is not None:
                headers["Content-Type"] = "application/json"
                body = json.dumps(payload).encode()
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=8)
            try:
                connection.request(method, path, body=body, headers=headers)
                response = connection.getresponse()
                return response.status, json.loads(response.read())
            finally:
                connection.close()
        try:
            # Cross-origin attempts must not spend any key.
            self.assertEqual(request("POST", "/api/session/unlock", {"key": self.app.author_keys[0]}, origin="https://evil.example")[0], 403)
            self.assertEqual(self.app.key_pool.consumed_count, 0)
            sessions = []
            for key in self.app.author_keys:
                status, session = request("POST", "/api/session/unlock", {"key": key})
                self.assertEqual(status, 200)
                sessions.append(session)
                self.assertEqual(request("GET", "/api/state", session=session)[0], 200)
                self.assertEqual(request("POST", "/api/session/unlock", {"key": key})[0], 401)
            for session in sessions:
                self.assertEqual(request("GET", "/api/state", session=session)[0], 200)
            self.assertEqual(request("POST", "/api/session/logout", {}, sessions[0])[0], 200)
            self.assertEqual(request("GET", "/api/state", session=sessions[0])[0], 401)
            self.assertEqual(request("GET", "/api/state", session=sessions[1])[0], 200)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.key=secrets.token_urlsafe(32)
        cls.app=PortalApplication(Path(cls.tmp.name)/"data",author_key=cls.key)
        cls.server=PortalHTTPServer(("127.0.0.1",0),cls.app)
        cls.port=cls.server.server_port
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.token=None;cls.csrf=None
        status,data,headers=cls.request("POST","/api/session/unlock",{"key":cls.key},auth=False)
        assert status==200,data
        cls.token=data["token"];cls.csrf=data["csrf"]

    def setUp(self):
        self.app.previews.clear()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=3);cls.tmp.cleanup()

    @classmethod
    def request(cls,method,path,payload=None,auth=True,headers=None):
        h={"Origin":f"http://127.0.0.1:{cls.port}"}
        if auth and cls.token:h.update(Authorization="Bearer "+cls.token,**{"X-Ananta-CSRF":cls.csrf})
        if payload is not None:h["Content-Type"]="application/json"
        if headers:h.update(headers)
        body=json.dumps(payload).encode() if payload is not None else None
        conn=http.client.HTTPConnection("127.0.0.1",cls.port,timeout=8)
        conn.request(method,path,body=body,headers=h);response=conn.getresponse();raw=response.read();result_headers=dict(response.getheaders())
        data=json.loads(raw) if "application/json" in result_headers.get("Content-Type","") and raw else raw
        status=response.status;conn.close();return status,data,result_headers

    def test_reference_browsing_and_deep_routes(self):
        for path in ("/","/characters/rudra-vashisht","/themes/balance-justice","/artifacts/shankh","/static/app.js","/static/style.css"):
            status,_,headers=self.request("GET",path,auth=False)
            self.assertEqual(status,200,path)
            self.assertNotIn("X-Frame-Options",headers)
            self.assertIn("script-src 'self'",headers["Content-Security-Policy"])

    def test_private_routes_need_real_author_session(self):
        for path in ("/api/state","/api/export","/api/backups"):
            self.assertEqual(self.request("GET",path,auth=False)[0],401)
        self.assertEqual(self.request("GET","/api/state")[0],200)

    def test_unicode_wrong_bootstrap_is_rejected_not_server_error(self):
        self.assertEqual(self.request("POST","/api/session/unlock",{"key":"गलत key"},auth=False)[0],401)

    def test_bootstrap_is_one_use(self):
        self.assertEqual(self.request("POST","/api/session/unlock",{"key":self.key},auth=False)[0],401)

    def test_writes_need_origin_and_csrf(self):
        payload={"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"test"}
        for headers in ({"Origin":"https://evil.example"},{"X-Ananta-CSRF":"bad"},{"Origin":"null"}):
            self.assertEqual(self.request("POST","/api/decisions",payload,headers=headers)[0],403)

    def test_host_policy_supports_preview_not_arbitrary_hosts(self):
        self.assertEqual(self.request("GET","/api/health",headers={"Host":"8080-example.e2b.app"})[0],200)
        self.assertEqual(self.request("GET","/api/health",headers={"Host":"evil.example"})[0],403)

    def test_source_allowlist_and_static_traversal(self):
        for path in ("/api/source?path=../../etc/passwd","/api/source?path=.git/config","/static/../../ANANTA_MASTER_BIBLE.md","/.git/config","/data/decisions.json"):
            self.assertIn(self.request("GET",path)[0],(403,404))
        self.assertEqual(self.request("GET","/api/source?path="+quote("ANANTA_MASTER_BIBLE.md"))[0],200)

    def test_api_finalise_and_import_preview_require_confirmation(self):
        revision=self.app.store.read()["revision"]
        payload={"expected_revision":revision,"entity_id":"rudra-vashisht","field_id":"notes","action":"finalise","value":"HTTP test"}
        self.assertEqual(self.request("POST","/api/decisions",payload)[0],422)
        payload["confirm"]=True
        status,data,_=self.request("POST","/api/decisions",payload);self.assertEqual(status,200)
        backup=self.app.store.export()
        status,preview,_=self.request("POST","/api/import/preview",{"backup":backup})
        self.assertEqual(status,200)
        self.assertEqual(self.request("POST","/api/import/commit",{"preview_id":preview["preview_id"],"expected_revision":data["state"]["revision"]})[0],422)

    def test_api_errors_do_not_expose_secrets(self):
        _,data,_=self.request("GET","/api/not-here",auth=False)
        text=json.dumps(data)
        self.assertNotIn(self.key,text);self.assertNotIn(self.token,text)

    def test_same_origin_preview_author_write(self):
        payload={"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"Preview host fixture"}
        status,data,_=self.request("POST","/api/decisions",payload,headers={"Host":"8080-fixture.e2b.app","Origin":"https://8080-fixture.e2b.app","Sec-Fetch-Site":"same-origin"})
        self.assertEqual(status,200)
        self.assertEqual(data["state"]["decisions"]["rudra-vashisht::notes"]["draft"],"Preview host fixture")

    def test_preview_session_header_works_when_authorization_is_absent(self):
        h={"X-Ananta-Session":self.token,"X-Ananta-CSRF":self.csrf}
        self.assertEqual(self.request("GET","/api/state",auth=False,headers=h)[0],200)
        payload={"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"Dedicated-header fixture"}
        status,data,_=self.request("POST","/api/decisions",payload,auth=False,headers=h)
        self.assertEqual(status,200)
        self.assertEqual(data["state"]["decisions"]["rudra-vashisht::notes"]["draft"],"Dedicated-header fixture")

    def test_preview_session_header_does_not_bypass_session_origin_or_csrf(self):
        for token in ("wrong", "x"*129):
            self.assertEqual(self.request("GET","/api/state",headers={"X-Ananta-Session":token})[0],401)
        payload={"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"Must not save"}
        h={"X-Ananta-Session":self.token}
        self.assertEqual(self.request("POST","/api/decisions",payload,auth=False,headers=h)[0],403)
        h.update({"X-Ananta-CSRF":self.csrf,"Origin":"https://evil.example"})
        self.assertEqual(self.request("POST","/api/decisions",payload,auth=False,headers=h)[0],403)

    def test_preview_session_header_binds_import_and_logout(self):
        import time
        token,csrf=secrets.token_urlsafe(40),secrets.token_urlsafe(32)
        self.app.sessions[token]={"csrf":csrf,"expires":time.time()+60}
        h={"X-Ananta-Session":token,"X-Ananta-CSRF":csrf}
        try:
            revision=self.app.store.read()["revision"]
            status,preview,_=self.request("POST","/api/import/preview",{"backup":self.app.store.export()},auth=False,headers=h)
            self.assertEqual(status,200)
            payload={"preview_id":preview["preview_id"],"expected_revision":revision,"confirm":True,"accept_approvals":True}
            self.assertEqual(self.request("POST","/api/import/commit",payload,auth=False,headers=h)[0],200)
            self.assertEqual(self.request("POST","/api/session/logout",{},auth=False,headers=h)[0],200)
            self.assertEqual(self.request("GET","/api/state",auth=False,headers=h)[0],401)
        finally:self.app.sessions.pop(token,None)

    def test_real_disk_failure_is_visible_and_retains_primary(self):
        from unittest.mock import patch
        before=self.app.store.path.read_bytes()
        payload={"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"Should not be saved"}
        with patch("storage.os.replace",side_effect=OSError("test disk full")):
            status,data,headers=self.request("POST","/api/decisions",payload)
        self.assertEqual(status,500)
        self.assertIn("could not be saved",data["error"])
        self.assertEqual(headers["Connection"],"close")
        self.assertEqual(self.app.store.path.read_bytes(),before)

    def test_import_approval_trust_explicit_commit_and_replay_guard(self):
        self.app.store.update_decision({"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"finalise","value":"Test approval","confirm":True})
        backup=self.app.store.export();revision=self.app.store.read()["revision"]
        status,data,_=self.request("POST","/api/import/preview",{"backup":backup})
        self.assertEqual(status,200)
        payload={"preview_id":data["preview_id"],"expected_revision":revision,"confirm":True}
        self.assertEqual(self.request("POST","/api/import/commit",payload)[0],422)
        self.assertEqual(self.app.store.read()["revision"],revision)
        payload["accept_approvals"]=True
        self.assertEqual(self.request("POST","/api/import/commit",payload)[0],200)
        self.assertEqual(self.request("POST","/api/import/commit",payload)[0],422)

    def test_session_expiry_does_not_delete_work(self):
        before=self.app.store.path.read_bytes()
        session=copy.deepcopy(self.app.sessions[self.token])
        self.app.sessions[self.token]["expires"]=0
        try:self.assertEqual(self.request("GET","/api/state")[0],401)
        finally:self.app.sessions[self.token]=session
        self.assertEqual(self.app.store.path.read_bytes(),before)

    def test_corruption_during_running_server_is_reported(self):
        before=self.app.store.path.read_bytes()
        self.app.store.path.write_text("{broken")
        try:
            status,data,_=self.request("GET","/api/state")
            self.assertEqual(status,503)
            self.assertIn("Nothing was reset",data["error"])
            self.assertEqual(self.app.store.path.read_text(),"{broken")
        finally:self.app.store.path.write_bytes(before)

    def test_recovery_download_is_validated_ananta_backup(self):
        self.app.store.update_decision({"expected_revision":self.app.store.read()["revision"],"entity_id":"rudra-vashisht","field_id":"notes","action":"draft","value":"Recovery download test"})
        _,data,_=self.request("GET","/api/backups")
        status,backup,_=self.request("GET","/api/backups/"+data["backups"][0]["name"])
        self.assertEqual(status,200)
        self.assertEqual(backup["format"],"ananta-backup")
        self.app.store.validate_state(backup["state"])

    def test_no_cross_origin_api(self):
        status,_,headers=self.request("OPTIONS","/api/state",auth=False)
        self.assertEqual(status,405)
        self.assertNotIn("Access-Control-Allow-Origin",headers)


if __name__=="__main__":
    unittest.main()
