"""Local, revisioned author decisions. Never writes to the novel or reference catalog."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import re
import tempfile
import threading
from datetime import datetime, timezone
from uuid import uuid4

SCHEMA_VERSION = 1
MAX_TEXT = 20_000
MAX_STORE_BYTES = 32 * 1024 * 1024
KINDS = ("characters", "themes", "artifacts", "factions", "worlds", "kuls", "battles", "companions")
ID_RE = re.compile(r"^[a-z][a-z0-9-]{0,119}$")
ACTIONS = {"draft", "finalise", "reopen", "entity_created", "entity_updated", "archive", "restore", "import"}


class PortalError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def text(value, label="Text", limit=MAX_TEXT, empty=True):
    if not isinstance(value, str) or len(value) > limit or "\x00" in value or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise PortalError(f"{label} must be text of at most {limit:,} characters.")
    if not empty and not value.strip():
        raise PortalError(f"{label} cannot be empty.", 422)
    return value


def valid_id(value):
    return isinstance(value, str) and bool(ID_RE.fullmatch(value))


def strict_json_loads(raw):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Non-finite JSON number")))


def read_json(path):
    try:
        raw = Path(path).read_bytes()
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError("file too large")
        return strict_json_loads(raw.decode("utf-8"))
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        raise PortalError(f"Cannot read {Path(path).name}. Nothing was reset. Restore a verified backup. ({exc})", 503) from exc


def atomic_json(path, data):
    """A saved response is sent only after the replacement has been flushed."""
    path = Path(path)
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_STORE_BYTES:
        raise PortalError("Workspace is too large. Export a backup before adding more content.", 413)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.stem}-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        try:
            dfd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        except OSError:
            pass  # Some desktop filesystems do not support directory fsync.
    finally:
        if os.path.exists(name):
            os.unlink(name)


def load_catalog(path, repo_root):
    catalog = read_json(path)
    if catalog.get("schema_version") != SCHEMA_VERSION:
        raise PortalError("Unsupported reference catalog version.", 503)
    sources = catalog.get("sources", [])
    source_ids = {s["id"] for s in sources}
    if len(source_ids) != len(sources):
        raise PortalError("Duplicate source IDs in catalog.", 503)
    root = Path(repo_root).resolve()
    for source in sources:
        path = (root / source["path"]).resolve()
        if not path.is_relative_to(root) or ".git" in path.parts or not path.is_file() or path.suffix != ".md":
            raise PortalError("Unsafe or missing catalog source.", 503)
    entity_ids = set()
    for entity in catalog.get("entities", []):
        if not valid_id(entity.get("id")) or entity["id"] in entity_ids or entity.get("kind") not in KINDS:
            raise PortalError("Invalid/duplicate catalog entity.", 503)
        entity_ids.add(entity["id"])
        fields = entity.get("fields", [])
        if len({f["id"] for f in fields}) != len(fields):
            raise PortalError("Duplicate catalog field.", 503)
        for field in fields:
            if not valid_id(field["id"]):
                raise PortalError("Invalid catalog field ID.", 503)
            if not set(field.get("sources", [])).issubset(source_ids):
                raise PortalError("Unknown field source.", 503)
        if not set(entity.get("sources", [])).issubset(source_ids):
            raise PortalError("Unknown entity source.", 503)
    for entity in catalog["entities"]:
        if not set(entity.get("links", [])).issubset(entity_ids):
            raise PortalError(f"Unknown relation in {entity['id']}.", 503)
    return catalog


def custom_fields(kind):
    labels = {
        "characters": [("goal", "Apna goal"), ("backstory", "Backstory"), ("personal-arc", "Personal / psychological arc"), ("relationships", "Relationships"), ("powers", "Powers aur training"), ("limits", "Limits aur consequences"), ("identity", "Identity / alias / age / timeline"), ("voice", "Voice, fear, flaw aur contradiction"), ("secrets", "Secrets, knowledge aur accountability")],
        "themes": [("dilemma", "Central dilemma"), ("beliefs", "Competing beliefs"), ("choices", "Choices that change the story"), ("consequences", "Emotional consequences")],
        "artifacts": [("purpose", "Purpose / ability"), ("source", "Activation aur source"), ("cost", "Cost aur counter"), ("introduction", "Acquisition / introduction")],
        "factions": [("agenda", "Agenda"), ("members", "Members aur loyalties"), ("methods", "Methods / resources"), ("backstory", "History aur internal conflict")],
        "worlds": [("culture", "Culture / politics"), ("people", "People aur factions"), ("access", "Access / timeline limits"), ("role", "Story role")],
        "kuls": [("identity", "Lineage / belonging"), ("culture", "Culture aur history"), ("powers", "Inherited powers aur limits"), ("role", "Story role")],
        "battles": [("stakes", "Stakes aur win condition"), ("participants", "Participants / battlefield"), ("strategy", "Strategy aur counters"), ("dilemma", "Turning choice"), ("aftermath", "Outcome aur lasting cost")],
        "companions": [("identity", "Species / identity"), ("bond", "Bond aur personality"), ("ability", "Ability / support role"), ("care", "Training, care aur limits")],
    }
    return [{"id": fid, "label": label, "section": "Your design", "baseline": None,
             "recommendation": None, "options": [], "sources": [],
             "placeholder": "Apna idea yahan likho. Save Draft approval nahi hai."}
            for fid, label in labels[kind]] + [{"id": "notes", "label": "Anything else", "section": "Notes", "baseline": None, "recommendation": None, "options": [], "sources": [], "placeholder": "Jo important ho, apni language mein likho."}]


class DecisionStore:
    def __init__(self, data_dir, catalog, restore_backup=None):
        self.directory = Path(data_dir).resolve()
        self.path = self.directory / "decisions.json"
        self.backups = self.directory.parent / "backups" if self.directory.name == "data" else self.directory / "backups"
        self.catalog = catalog
        self.catalog_by_id = {e["id"]: e for e in catalog["entities"]}
        self.lock = threading.RLock()
        self.directory.mkdir(parents=True, exist_ok=True)
        if restore_backup:
            candidate = self.backup_path(restore_backup)
            recovered = self.validate_state(read_json(candidate))
            if self.path.exists():
                self.backups.mkdir(parents=True, exist_ok=True)
                corrupt = self.backups / f"preserved-before-recovery-{uuid4().hex}.txt"
                with open(corrupt, "xb") as stream:
                    stream.write(self.path.read_bytes())
            recovered["revision"] += 1
            self._event(recovered, "import", label="Explicit startup recovery from verified backup")
            atomic_json(self.path, recovered)
        if not self.path.exists():
            atomic_json(self.path, self.empty_state())
        self.validate_state(read_json(self.path))  # Fail closed; never reset a corrupt store.

    @staticmethod
    def empty_state():
        return {"schema_version": 1, "revision": 0, "decisions": {}, "custom_entities": [], "archived": [], "history": []}

    def entities(self, state):
        return {**self.catalog_by_id, **{e["id"]: e for e in state["custom_entities"]}}

    def validate_state(self, incoming):
        try:
            state = copy.deepcopy(incoming)
        except (RecursionError, TypeError) as exc:
            raise PortalError("Workspace JSON is too deeply nested or invalid.", 422) from exc
        keys = {"schema_version", "revision", "decisions", "custom_entities", "archived", "history"}
        if not isinstance(state, dict) or set(state) != keys or type(state.get("schema_version")) is not int or state["schema_version"] != 1:
            raise PortalError("Unsupported or invalid workspace format.", 422)
        if type(state["revision"]) is not int or state["revision"] < 0:
            raise PortalError("Invalid workspace revision.", 422)
        if not isinstance(state["custom_entities"], list) or len(state["custom_entities"]) > 2000:
            raise PortalError("Invalid custom entries.", 422)
        seen = set(self.catalog_by_id)
        for entity in state["custom_entities"]:
            self._validate_custom(entity)
            if entity["id"] in seen:
                raise PortalError("Duplicate or conflicting custom ID.", 422)
            seen.add(entity["id"])
        entities = self.entities(state)
        for entity in state["custom_entities"]:
            if not isinstance(entity.get("links"), list) or len(entity["links"]) > 100 or not all(isinstance(e, str) and e in entities for e in entity["links"]):
                raise PortalError("A related entry does not exist.", 422)
        if not isinstance(state["decisions"], dict) or len(state["decisions"]) > 30_000:
            raise PortalError("Invalid decisions map.", 422)
        for key, decision in state["decisions"].items():
            if not isinstance(key, str) or key.count("::") != 1:
                raise PortalError("Invalid decision key.", 422)
            eid, fid = key.split("::")
            if eid not in entities or fid not in {f["id"] for f in entities[eid]["fields"]}:
                raise PortalError(f"Unknown decision field: {key}.", 422)
            if next(f for f in entities[eid]["fields"] if f["id"] == fid).get("mirror_of"):
                raise PortalError("A shared reference must be edited at its original decision.", 422)
            self._validate_decision(decision)
        if not isinstance(state["archived"], list) or not all(isinstance(e, str) and e in entities for e in state["archived"]) or len(state["archived"]) != len(set(state["archived"])):
            raise PortalError("Invalid archive list.", 422)
        if not isinstance(state["history"], list) or len(state["history"]) > 50_000:
            raise PortalError("Invalid history; export before the journal limit is reached.", 422)
        event_ids = set()
        for event in state["history"]:
            if not isinstance(event, dict) or not isinstance(event.get("action"), str) or event["action"] not in ACTIONS:
                raise PortalError("Invalid journal event.", 422)
            for key in ("id", "at", "label"):
                text(event.get(key), f"History {key}", 1000, False)
            if event["id"] in event_ids:
                raise PortalError("Duplicate journal event.", 422)
            event_ids.add(event["id"])
            if set(event) - {"id", "at", "action", "entity_id", "field_id", "label", "before", "after"}:
                raise PortalError("Unexpected journal data.", 422)
            for key in ("entity_id", "field_id"):
                if event.get(key) is not None and not valid_id(event[key]):
                    raise PortalError("Invalid journal reference.", 422)
            if event["action"] in ("draft", "finalise", "reopen"):
                if not valid_id(event.get("entity_id")) or not valid_id(event.get("field_id")):
                    raise PortalError("A decision event needs an entry and a field.", 422)
                if event.get("before") is not None:
                    self._validate_decision(event["before"])
                self._validate_decision(event.get("after"))
                expected_status = "approved" if event["action"] == "finalise" else "draft"
                if event["after"]["status"] != expected_status:
                    raise PortalError("Journal action does not match its decision snapshot.", 422)
            elif event["action"] in ("entity_created", "entity_updated"):
                self._validate_custom(event.get("after"))
                if event.get("before") is not None:
                    self._validate_custom(event["before"])
                if event["after"]["id"] != event.get("entity_id"):
                    raise PortalError("Invalid original-entry history reference.", 422)
            elif event["action"] in ("archive", "restore"):
                if not valid_id(event.get("entity_id")) or event.get("before") is not None or event.get("after") is not None:
                    raise PortalError("Invalid archive event.", 422)
            elif event["action"] == "import":
                before, after = event.get("before"), event.get("after")
                if before is not None and (not isinstance(before, dict) or set(before) != {"revision"} or type(before["revision"]) is not int or before["revision"] < 0):
                    raise PortalError("Invalid import history snapshot.", 422)
                if after is not None and (not isinstance(after, dict) or set(after) != {"decisions", "entries"} or any(type(v) is not int or v < 0 for v in after.values())):
                    raise PortalError("Invalid import history snapshot.", 422)
        try:
            if len(json.dumps(state, ensure_ascii=False, allow_nan=False).encode()) > MAX_STORE_BYTES:
                raise PortalError("Workspace exceeds the size limit.", 413)
        except (TypeError, ValueError, RecursionError) as exc:
            raise PortalError("Invalid workspace JSON.", 422) from exc
        return state

    @staticmethod
    def _validate_decision(decision):
        if not isinstance(decision, dict) or set(decision) != {"draft", "approved", "status", "input_mode", "updated_at"}:
            raise PortalError("Invalid decision record.", 422)
        if decision["status"] not in ("draft", "approved") or decision["input_mode"] not in ("custom", "option", "reopened", "imported"):
            raise PortalError("Invalid decision status.", 422)
        if decision["approved"] is not None:
            text(decision["approved"], "Approved decision", empty=False)
        if decision["status"] == "approved":
            text(decision["approved"], "Approved decision", empty=False)
            if decision["draft"] is not None:
                raise PortalError("An approved record cannot hide a draft.", 422)
        else:
            text(decision["draft"], "Saved draft")
        text(decision["updated_at"], "Timestamp", 80, False)

    @staticmethod
    def _validate_custom(entity):
        allowed = {"id", "kind", "name", "summary", "category", "status", "custom", "fields", "facts", "forms", "links", "sources", "tags", "tone", "subtitle", "time_state"}
        if not isinstance(entity, dict) or set(entity) != allowed or not valid_id(entity.get("id")) or not entity["id"].startswith("user-"):
            raise PortalError("Invalid original-entry format or ID.", 422)
        if entity.get("kind") not in KINDS or entity.get("status") != "proposal" or entity.get("custom") is not True:
            raise PortalError("Custom entries must remain labelled as proposals.", 422)
        text(entity.get("name"), "Entry name", 150, False)
        text(entity.get("summary"), "Entry summary", 4000)
        text(entity.get("category"), "Category", 120)
        if entity.get("fields") != custom_fields(entity["kind"]):
            raise PortalError("Unsupported custom field schema.", 422)
        if entity.get("sources") != [] or entity.get("facts") != [] or entity.get("forms") != [] or entity.get("tags") != [] or entity.get("tone") != "sage" or entity.get("subtitle") != "Your original idea" or entity.get("time_state") != "proposal":
            raise PortalError("Unexpected custom-entry metadata.", 422)
        if not isinstance(entity.get("links"), list) or len(entity["links"]) > 100 or not all(valid_id(e) for e in entity["links"]) or len(set(entity["links"])) != len(entity["links"]):
            raise PortalError("Invalid original-entry links.", 422)

    def read(self):
        with self.lock:
            return self.validate_state(read_json(self.path))

    def _event(self, state, action, eid=None, fid=None, label="Author update", before=None, after=None):
        state["history"].append({"id": uuid4().hex, "at": now(), "action": action, "entity_id": eid, "field_id": fid, "label": label, "before": before, "after": after})

    def _commit(self, state):
        self.validate_state(state)
        old = self.validate_state(read_json(self.path))
        if state["revision"] != old["revision"] + 1:
            raise PortalError("Workspace changed on disk. Refresh saved data before saving again.", 409)
        self.backups.mkdir(parents=True, exist_ok=True)
        backup = self.backups / f"decisions-r{old['revision']:08d}-{uuid4().hex[:10]}.json"
        atomic_json(backup, old)
        atomic_json(self.path, state)
        try:
            backups = sorted(self.backups.glob("decisions-r*.json"), key=lambda p: p.stat().st_mtime_ns)
            for path in backups[:-10]:
                path.unlink()
        except OSError:
            pass  # Rotation is best-effort AFTER the durable save; never report a false save failure.
        return copy.deepcopy(state)

    def _current(self, expected):
        state = self.read()
        if type(expected) is not int or expected != state["revision"]:
            raise PortalError("Another tab changed this workspace. Refresh saved data; your unsaved text is still here.", 409)
        return state

    def update_decision(self, payload):
        with self.lock:
            state = self._current(payload.get("expected_revision"))
            eid, fid, action = payload.get("entity_id"), payload.get("field_id"), payload.get("action")
            entities = self.entities(state)
            if not isinstance(eid, str) or eid not in entities:
                raise PortalError("Entry not found.", 404)
            fields = {f["id"]: f for f in entities[eid]["fields"]}
            if not isinstance(fid, str) or fid not in fields or action not in ("draft", "finalise", "reopen"):
                raise PortalError("Unknown field or action.", 422)
            field = fields[fid]
            if field.get("mirror_of"):
                raise PortalError("Edit this shared reference at its original decision.", 422)
            key = f"{eid}::{fid}"
            previous = copy.deepcopy(state["decisions"].get(key))
            baseline = field.get("baseline") or {}
            base_approved = baseline.get("value") if baseline.get("status") == "approved_plan" else None
            approved = previous["approved"] if previous and previous["approved"] is not None else base_approved
            if action == "reopen":
                if approved is None:
                    raise PortalError("There is no approved decision to reopen.", 422)
                if previous and previous["status"] == "draft":
                    raise PortalError("A draft already exists. Edit that draft instead.", 422)
                value, mode = approved, "reopened"
            else:
                value = text(payload.get("value"), "Your answer", empty=action != "finalise")
                mode = payload.get("input_mode", "custom")
                if mode not in ("custom", "option"):
                    raise PortalError("Invalid input mode.", 422)
                if mode == "option":
                    values = {o["value"] for o in field.get("options", [])}
                    if field.get("recommendation"):
                        values.add(field["recommendation"]["value"])
                    if value not in values:
                        raise PortalError("That option is not in this field. Use custom text instead.", 422)
            if action == "finalise" and payload.get("confirm") is not True:
                raise PortalError("Finalising needs explicit confirmation. Saving a draft is not approval.", 422)
            record = {"draft": None if action == "finalise" else value, "approved": value if action == "finalise" else approved,
                      "status": "approved" if action == "finalise" else "draft", "input_mode": mode, "updated_at": now()}
            state["decisions"][key] = record
            state["revision"] += 1
            self._event(state, action, eid, fid, f"{entities[eid]['name']} · {field['label']}", previous, record)
            return self._commit(state)

    def finalise_drafts(self, payload):
        """One atomic review of explicitly checked, already-saved drafts."""
        with self.lock:
            state = self._current(payload.get("expected_revision"))
            eid, fids = payload.get("entity_id"), payload.get("fields")
            if payload.get("confirm") is not True:
                raise PortalError("Explicit confirmation is required.", 422)
            if not isinstance(eid, str) or eid not in self.entities(state):
                raise PortalError("Entry not found.", 404)
            if not isinstance(fids, list) or not fids or len(fids) > 100 or not all(isinstance(f, str) for f in fids) or len(set(fids)) != len(fids):
                raise PortalError("Select at least one unique saved draft.", 422)
            entity = self.entities(state)[eid]
            fields = {f["id"]: f for f in entity["fields"]}
            for fid in fids:
                field = fields.get(fid)
                record = state["decisions"].get(f"{eid}::{fid}")
                if not field or field.get("mirror_of") or not record or record["status"] != "draft":
                    raise PortalError("Only explicitly selected saved drafts can be finalised.", 422)
                text(record["draft"], "Saved draft", empty=False)
            for fid in fids:
                key = f"{eid}::{fid}"
                before = copy.deepcopy(state["decisions"][key])
                after = {**before, "approved": before["draft"], "draft": None, "status": "approved", "updated_at": now()}
                state["decisions"][key] = after
                self._event(state, "finalise", eid, fid, f"{entity['name']} · {fields[fid]['label']}", before, after)
            state["revision"] += 1
            return self._commit(state)

    def update_entity(self, payload):
        with self.lock:
            state = self._current(payload.get("expected_revision"))
            name = text(payload.get("name"), "Entry name", 150, False)
            summary = text(payload.get("summary", ""), "Summary", 4000)
            category = text(payload.get("category", "Your ideas"), "Category", 120)
            kind = payload.get("kind")
            if kind not in KINDS:
                raise PortalError("Choose a valid entry type.", 422)
            links = payload.get("links", [])
            if not isinstance(links, list) or len(links) > 100 or not all(isinstance(e, str) and e in self.entities(state) for e in links):
                raise PortalError("Invalid related entries.", 422)
            eid = payload.get("id")
            previous = None
            if eid is not None:
                previous = next((e for e in state["custom_entities"] if e["id"] == eid), None)
                if previous is None or previous["kind"] != kind:
                    raise PortalError("Only your own draft entry metadata can be edited.", 422)
            else:
                slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:65] or "idea"
                eid = f"user-{slug}-{uuid4().hex[:8]}"
            entity = {"id": eid, "kind": kind, "name": name, "summary": summary, "category": category, "status": "proposal", "custom": True,
                      "fields": custom_fields(kind), "facts": [], "forms": [], "links": links, "sources": [], "tags": [], "tone": "sage", "subtitle": "Your original idea", "time_state": "proposal"}
            state["custom_entities"] = [e for e in state["custom_entities"] if e["id"] != eid] + [entity]
            state["revision"] += 1
            self._event(state, "entity_updated" if previous else "entity_created", eid, label=name, before=previous, after=entity)
            return self._commit(state), eid

    def archive(self, payload):
        with self.lock:
            state = self._current(payload.get("expected_revision"))
            eid = payload.get("entity_id")
            if not isinstance(eid, str) or eid not in self.entities(state) or type(payload.get("archived")) is not bool:
                raise PortalError("Invalid archive request.", 422)
            archived = set(state["archived"])
            if payload["archived"]:
                archived.add(eid)
            else:
                archived.discard(eid)
            state["archived"] = sorted(archived)
            state["revision"] += 1
            self._event(state, "archive" if payload["archived"] else "restore", eid, label=self.entities(state)[eid]["name"])
            return self._commit(state)

    def backup_path(self, name):
        if name == "latest":
            candidates = sorted(self.backups.glob("decisions-r*.json"), key=lambda p: p.stat().st_mtime_ns)
            if not candidates:
                raise PortalError("No recovery backups found.", 404)
            return self.backup_path(candidates[-1].name)
        if not isinstance(name, str) or not re.fullmatch(r"decisions-r\d{8,}-[a-f0-9]{10}\.json", name):
            raise PortalError("Invalid backup name.", 400)
        path = (self.backups / name).resolve()
        if path.parent != self.backups.resolve() or not path.is_file():
            raise PortalError("Backup not found.", 404)
        return path

    def list_backups(self):
        return [{"name": p.name, "bytes": p.stat().st_size, "modified": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat()}
                for p in sorted(self.backups.glob("decisions-r*.json"), key=lambda p: p.stat().st_mtime_ns, reverse=True)]

    def export(self, entity_id=None):
        state = self.read()
        if entity_id:
            if entity_id not in self.entities(state):
                raise PortalError("Entry not found.", 404)
            shared = {f["mirror_of"] for f in self.entities(state)[entity_id]["fields"] if f.get("mirror_of")}
            state["decisions"] = {k: v for k, v in state["decisions"].items() if k.startswith(entity_id + "::") or k in shared}
            state["custom_entities"] = [e for e in state["custom_entities"] if e["id"] == entity_id]
            # Include custom relation definitions needed for a portable partial backup.
            needed = {linked for e in state["custom_entities"] for linked in e["links"] if linked not in self.catalog_by_id}
            original = self.read()
            while needed:
                added = [e for e in original["custom_entities"] if e["id"] in needed and e["id"] not in {x["id"] for x in state["custom_entities"]}]
                if not added:
                    break
                state["custom_entities"].extend(added)
                needed = {linked for e in added for linked in e["links"] if linked not in self.catalog_by_id}
            state["archived"] = [e for e in state["archived"] if e == entity_id]
            state["history"] = [e for e in state["history"] if e.get("entity_id") == entity_id]
        return {"format": "ananta-backup", "version": 1, "scope": "entity" if entity_id else "workspace", "entity_id": entity_id,
                "catalog_version": self.catalog["version"], "exported_at": now(), "state": state}

    def preview_import(self, backup, mode="merge"):
        if not isinstance(backup, dict) or backup.get("format") != "ananta-backup" or type(backup.get("version")) is not int or backup["version"] != 1 or backup.get("scope") not in ("entity", "workspace"):
            raise PortalError("Choose an ANANTA JSON backup, not an arbitrary JSON file.", 422)
        if backup.get("catalog_version") != self.catalog["version"]:
            raise PortalError("This backup uses a different catalog version; review/migrate it before import.", 422)
        if mode not in ("merge", "restore") or backup["scope"] == "entity" and mode != "merge":
            raise PortalError("A single-entry backup can only be merged.", 422)
        incoming = self.validate_state(backup.get("state"))
        if backup["scope"] == "entity":
            eid = backup.get("entity_id")
            entities = self.entities(incoming)
            if not isinstance(eid, str) or eid not in entities:
                raise PortalError("Single-entry backup is missing its entry ID.", 422)
            allowed = {f"{eid}::{f['id']}" for f in entities[eid]["fields"] if not f.get("mirror_of")}
            allowed |= {f["mirror_of"] for f in entities[eid]["fields"] if f.get("mirror_of")}
            if set(incoming["decisions"]) - allowed or any(e != eid for e in incoming["archived"]):
                raise PortalError("Single-entry backup includes out-of-scope decisions or archives.", 422)
            needed, remaining = ({eid} if eid not in self.catalog_by_id else set()), {e["id"]: e for e in incoming["custom_entities"]}
            included = set()
            while needed - included:
                batch = needed - included
                included |= batch
                for linked_id in batch:
                    if linked_id in remaining:
                        needed |= {link for link in remaining[linked_id]["links"] if link not in self.catalog_by_id}
            if set(remaining) - included:
                raise PortalError("Single-entry backup includes unrelated original entries.", 422)
        current = self.read()
        old_customs = {e["id"]: e for e in current["custom_entities"]}
        if any(e["id"] in old_customs and e["kind"] != old_customs[e["id"]]["kind"] for e in incoming["custom_entities"]):
            raise PortalError("An original-entry ID cannot change type during import. Use a new ID for a different entry.", 422)
        if mode == "restore":
            result = copy.deepcopy(incoming)
        else:
            result = copy.deepcopy(current)
            customs = {e["id"]: e for e in current["custom_entities"]}
            customs.update({e["id"]: e for e in incoming["custom_entities"]})
            result["custom_entities"] = list(customs.values())
            result["decisions"].update(incoming["decisions"])
            result["archived"] = sorted(set(current["archived"]) | set(incoming["archived"]))
        # Keep both journals even for a restore; no silent loss of the current audit trail.
        history = {event["id"]: event for event in current["history"]}
        for event in incoming["history"]:
            if event["id"] in history and event != history[event["id"]]:
                raise PortalError("Conflicting journal event IDs in backup.", 422)
            history[event["id"]] = event
        result["history"] = sorted(history.values(), key=lambda e: e["at"])
        result["revision"] = current["revision"] + 1
        self.validate_state(result)
        changed = sorted(k for k in set(current["decisions"]) | set(result["decisions"]) if current["decisions"].get(k) != result["decisions"].get(k))
        entities = {**self.entities(current), **self.entities(result)}
        decision_changes = []
        for key in changed:
            eid, fid = key.split("::")
            entity = entities[eid]
            field = next(f for f in entity["fields"] if f["id"] == fid)
            decision_changes.append({"key": key, "entry": entity["name"], "field": field["label"], "before": current["decisions"].get(key), "after": result["decisions"].get(key)})
        old_custom, new_custom = ({e["id"]: e for e in s["custom_entities"]} for s in (current, result))
        entity_changes = [{"entity_id": eid, "before": old_custom.get(eid), "after": new_custom.get(eid)}
                          for eid in sorted(set(old_custom) | set(new_custom)) if old_custom.get(eid) != new_custom.get(eid)]
        archive_changes = [{"entity_id": eid, "name": entities[eid]["name"], "archived": eid in result["archived"]}
                           for eid in sorted(set(current["archived"]) ^ set(result["archived"]))]
        approvals = []
        for key, d in incoming["decisions"].items():
            if d["approved"] is not None:
                eid, fid = key.split("::")
                entity = entities[eid]
                field = next(f for f in entity["fields"] if f["id"] == fid)
                approvals.append({"key": key, "entry": entity["name"], "field": field["label"], "value": d["approved"]})
        return result, {"mode": mode, "scope": backup["scope"], "changed_decisions": changed, "decision_changes": decision_changes,
                        "entity_changes": entity_changes, "archive_changes": archive_changes, "approvals": approvals,
                        "history_added": len(result["history"]) - len(current["history"]),
                        "custom_entries_after": len(result["custom_entities"]), "approved_in_backup": len(approvals), "expected_revision": current["revision"]}

    def commit_import(self, candidate, expected_revision):
        with self.lock:
            current = self._current(expected_revision)
            candidate = copy.deepcopy(candidate)
            candidate["revision"] = current["revision"] + 1
            self._event(candidate, "import", label="Author-confirmed backup import", before={"revision": current["revision"]}, after={"decisions": len(candidate["decisions"]), "entries": len(candidate["custom_entities"])})
            return self._commit(candidate)

    def markdown_export(self, entity_id=None):
        state = self.read()
        entities = self.entities(state)
        if entity_id and entity_id not in entities:
            raise PortalError("Entry not found.", 404)
        lines = ["# ANANTA — Author planning export", "", f"Exported: {now()}", "", f"Saved revision: {state['revision']} · Reference through Chapter {self.catalog['as_of']}", "",
                 "Author decisions are not manuscript implementation. Future facts and suggestions remain labelled.", "",
                 "JSON backup retains the complete editable history. This Markdown is a readable planning reference, not an import file.", ""]
        for entity in entities.values():
            if entity_id and entity["id"] != entity_id:
                continue
            lines += [f"## {entity['name']}", "", f"ID: {entity['id']} · Type: {entity['kind']} · Reference status: {entity['status']}", "",
                      f"Time state: {entity['time_state']} · Archived: {'yes' if entity['id'] in state['archived'] else 'no'}", "", entity["summary"], ""]
            if entity["facts"]:
                lines += ["### Read-only reference", ""]
                for fact in entity["facts"]:
                    lines += [f"- {fact['label']} [{fact['status']}]: {fact['value']}"]
                lines.append("")
            if entity["forms"]:
                lines += ["### Powers / forms — attained and future are separate", ""]
                lines += [f"- {form['name']} [{form['status']}] · {form['tier']} · {form['state']}" for form in entity["forms"]]
                lines.append("")
            for field in entity["fields"]:
                decision = state["decisions"].get(field.get("mirror_of") or f"{entity['id']}::{field['id']}")
                baseline = field.get("baseline") or {}
                lines += [f"### {field['label']}", ""]
                if field.get("mirror_of"):
                    lines += [f"Shared reference to {field['mirror_of']} (not an independent decision).", ""]
                if baseline.get("value"):
                    lines += [f"Reference [{baseline.get('status', 'undefined')}]: {baseline['value']}", ""]
                if decision:
                    if decision["approved"] is not None:
                        lines += [f"Author-approved plan: {decision['approved']}", ""]
                    if decision["status"] == "draft":
                        lines += [f"DRAFT — not approved: {decision['draft']}", ""]
                elif baseline.get("status") == "approved_plan":
                    lines += ["Previously approved in discussion; not a new portal approval.", ""]
                else:
                    lines += ["Decision: open / undefined.", ""]
                if field.get("recommendation"):
                    lines += [f"Suggestion only: {field['recommendation']['value']}", f"Reason: {field['recommendation']['reason']}", ""]
                for option in field["options"]:
                    lines += [f"Available alternative (reference) — {option['label']}: {option['value']}", ""]
                if field.get("caution"):
                    lines += [f"Boundary: {field['caution']}", ""]
            if entity["links"]:
                lines += ["### Connections", ""]
                lines += [f"- {entities[eid]['name']} ({eid})" for eid in entity["links"]]
                lines.append("")
            for source in dict.fromkeys(entity.get("sources", []) + [sid for f in entity["fields"] for sid in f["sources"]]):
                match = next((s for s in self.catalog["sources"] if s["id"] == source), None)
                if match:
                    lines.append(f"Source: {match['path']} — {match.get('section', '')}")
            lines.append("")
        return "\n".join(lines)
