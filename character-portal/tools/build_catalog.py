"""Build the explicitly curated reference catalog. Does not modify decisions or manuscripts.

This is a content-maintenance tool, NOT an automatic canon extractor. Unfilled
histories, ranks, animals and new mechanics are deliberately left undefined.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ("bible", "ANANTA_MASTER_BIBLE.md", "Master Bible", "Character sheets + later amendments; Parts 13, 14 and 44 override older shorthand."),
    ("discussion", "ANANTA_CHARACTER_ASTRA_DISCUSSION.md", "Your discussion decisions", "Five approved Rudra decisions. Other draft ideas remain proposals."),
    ("plan", "ANANTA_PORTAL_PLAN.md", "Portal & creative brief", "Requested creative directions, not automatic story canon."),
    ("book7", "continuity-notes/book-07-continuity-check.md", "Through Chapter 140", "Actual attained forms, injuries, knowledge and unresolved threads."),
    ("tournament", "continuity-notes/ch-78-notes.md", "Tournament completion", "Actual 74–78 results and consequences; not a blank insertion slot."),
    ("jaagrut", "book-03-first-swaroop/ch-56-the-breath-that-was-his.md", "Jaagrut attainment", "Existing first-form attainment; not evidence of a new named weapon."),
    ("pataal", "book-06/ch-116-what-he-chose-to-hold.md", "Pataal attainment", "Existing attainment and costs; future weapons remain proposals."),
    ("houses", "book-02-resonance/ch-26-four-houses.md", "Four Houses", "Early supporting cast. Ambiguities/old garble are not silently repaired."),
    ("tin", "book-02-resonance/ch-27-the-steel-tin.md", "The Steel Tin", "Separate family/record-keeper references; later amendments control origins."),
    ("care", "continuity-notes/ch-61-notes.md", "Care & family agency", "Independent family support, consent and continuing injury costs."),
    ("style", "STYLE_PLAYBOOK.md", "Style & permission", "Consequences persist. No story changes without permission."),
]
ENTITIES = []
KINDS = [
    ("characters", "Characters", "Character", "people", "People, not just power levels.", "Every character has a world within."),
    ("themes", "Themes", "Theme", "layers", "The questions underneath the story.", "Let the difficult questions matter."),
    ("artifacts", "Artifacts & weapons", "Artifact", "spark", "Objects with purpose, cost and consequence.", "Power needs a shape. And a price."),
    ("factions", "Teams & factions", "Faction", "flag", "Shared causes. Different intentions.", "No loyalty is a simple straight line."),
    ("worlds", "Worlds & timelines", "World", "globe", "Places, cultures and separate timelines.", "Beyond a map, a way of living."),
    ("kuls", "Kuls", "Kul", "branch", "Lineage is not destiny.", "Where people come from is not all they are."),
    ("battles", "Battles & tournaments", "Battle", "swords", "Choices under pressure, not bigger blasts.", "A fight should change more than the score."),
    ("companions", "Animal companions", "Companion", "paw", "A bond, not an inventory slot.", "A little wildness. A life of its own."),
]


def field(fid, label, section="Character arc", value=None, status="established", rec=None, why=None, alternatives=(), sources=("bible",), help="", caution=""):
    options = [{"id": f"alternative-{i+1}", "label": v[0] if isinstance(v, tuple) else v,
                "value": v[1] if isinstance(v, tuple) else v} for i, v in enumerate(alternatives)]
    return {"id": fid, "label": label, "section": section,
            "baseline": {"value": value, "status": status} if value is not None else None,
            "recommendation": {"value": rec, "reason": why or "A focused starting direction; you can change or replace it."} if rec else None,
            "options": options, "sources": list(sources), "help": help, "caution": caution,
            "placeholder": "Apna answer likho — ya suggestion select karke edit karo."}


def fact(label, value, status="established", sources=("bible",)):
    return {"label": label, "value": value, "status": status, "sources": list(sources)}


def entity(eid, kind, name, summary, category, status="established", tone="sage", subtitle="", facts=(), fields=(), links=(), forms=(), sources=("bible",), time_state="current", tags=()):
    item = {"id": eid, "kind": kind, "name": name, "summary": summary, "category": category, "status": status, "tone": tone,
            "subtitle": subtitle, "facts": list(facts), "fields": list(fields), "links": list(links), "forms": list(forms),
            "sources": list(sources), "time_state": time_state, "tags": list(tags)}
    ENTITIES.append(item)
    return item


def note_field():
    return field("notes", "Your notes", "Notes", sources=(), help="Koi extra idea? Yahan likho. Draft save karna approval nahi hai.")


def arc_fields(goal=None, fear=None, flaw=None, rec=None, villain=False):
    result = [
        field("goal", "Independent goal", value=goal, rec=rec or "Choose a personal objective that exists beyond serving the protagonist.", why="Agency makes a person matter even when Rudra is not in the scene."),
        field("fear", "Fear / private need", value=fear, rec="Let one specific fear influence a costly choice, not just a speech."),
        field("flaw", "Flaw / contradiction", value=flaw, rec="A protective habit should sometimes become a problem; growth changes behaviour, not just output."),
        field("backstory", "Backstory & formative choices", "Backstory", rec="Build from verified history. Add a specific formative choice only as a new proposal.", why="A history should explain decisions without excusing harm."),
        field("turning-choice", "A choice that changes the story", rec="Give this character a decision with a real cost and a lasting consequence, not a compulsory sacrifice."),
        field("relationships", "Relationships & boundaries", "Relationships", rec="Keep care, disagreement and individual consent visible; relationships should change both people."),
        field("training", "Learning, limits & consequences", "Powers & limits", rec="Preparation, limited attempts, stopping, setbacks and recovery. No automatic mastery."),
    ]
    if villain:
        result += [field("ideology", "Belief / lie to self", "Backstory", rec="Separate a grievance that can be understood from the cruelty the person chooses.", alternatives=[("Conscious ambition", "They know the cost and choose personal power anyway."), ("Family betrayal", "Explore family betrayal as a proposal, without making it an automatic excuse.")]),
                   field("history-reveal", "How the past reaches the reader", "Backstory", rec="Reveal history through evidence, contradiction and choices before or during conflict; no mandatory deathbed redemption.")]
    return result + [note_field()]


# Four core profiles. Baselines are sourced facts; recommendations are never selected.
rudra_fields = [
    field("goal", "His own goal", value="Apni power ko samajhna, control seekhna aur us par bharosa paana; consequences ki responsibility lena.", status="approved_plan", sources=("discussion",)),
    field("fear", "His two power-related fears", value="Power se kisi apne ko chot pahunchana AND zaroorat par power theek se use na kar paana. Dono selected; no primary/secondary ranking.", status="approved_plan", sources=("discussion",)),
    field("flaw", "The flaw he must face", value="Sab zimmedari khud le lena; pressure mein har problem akele solve karne ki koshish.", status="approved_plan", sources=("discussion",)),
    field("weapon-principle", "Own-energy weapons & training", "Powers & limits", value="Har form ka distinct weapon Rudra ki khud ki energy se banega. Story mein connection aur control training zaroori; instant mastery nahi.", status="approved_plan", sources=("discussion",)),
    field("jaagrut-role", "Jaagrut: primary weapon role", "Powers & limits", value="Selected target par precise, controlled attack.", status="approved_plan", sources=("discussion",)),
    field("turning-choice", "His growth, in a real choice", rec="Trust a teammate's informed decision with real responsibility instead of doing everything himself.", why="Directly challenges his approved flaw without making friends compulsory shields.", alternatives=[("Choose timely retreat", "Give up a possible win when continuing would unnecessarily endanger real people.")], sources=("discussion", "plan")),
    field("relationships", "How he loves without controlling", "Relationships", rec="Equal partnership with Aadhya; honest challenge from Veer; respect Ira's judgement/evidence. Ram earns trust with accountability, not compulsory forgiveness.", sources=("discussion", "bible")),
    field("fatherhood", "Later: the kind of father he becomes", "Future arc", rec="Guide Rudhransh as a person with choices, not a project to fulfil his father's fears.", sources=("bible", "plan"), caution="Existing birth, separation, reunion and age-appropriate guidance windows remain locked."),
    field("connection-rule", "Weapon connection: exact rule", "Powers & limits", rec="Only the currently active form's weapon is available; switching the source off ends the held weapon, not force already released.", why="A simple proposed limitation. This exact rule has NOT been approved.", sources=("discussion",)),
    note_field(),
]
entity("rudra-vashisht", "characters", "Rudra Vashisht", "Enormous potential. A quieter challenge: learning that responsibility does not mean carrying everything alone.", "Main cast", tone="sage", subtitle="UNBOUND · The weight of his own strength", facts=[
    fact("Age", "19 through Sagas 1–3"), fact("Kul", "Asuran + Prakriti; lineage, not transformation"), fact("Epic State", "Unbound"),
    fact("Voice", "Sarcastic on the surface; deeply loyal underneath."),
    fact("Through 140", "Jaagrut attained56; Pataal attained116, OFF since118. Injuries/care continue.", sources=("book7",)),
    fact("Knowledge", "Maternal private history is not automatically known by friends; future reveals remain gated.", sources=("book7",)),
    fact("Hard limit", "No inherited Vedic healing. Broken concealing kavach is not repaired.", sources=("book7",)),
], fields=rudra_fields, links=["aadhya-sharma", "veer-dikshit", "ira-mishra", "ram", "rukmini", "power-responsibility", "rudra-companion", "lakshya", "vidaar", "arka", "yugm", "ekagra"], forms=[
    {"name":"Unbound: Jaagrut", "state":"Attained · Ch56", "tier":"Tier 1", "status":"established"},
    {"name":"Unbound: Pataal", "state":"Attained116 · OFF since118", "tier":"Tier 2 · manifestation", "status":"established"},
    {"name":"Unbound: Swarg", "state":"Future", "tier":"Tier 2 · manifestation", "status":"future"},
    {"name":"Unbound: Dvandva", "state":"Future fusion", "tier":"Tier 2 · manifestation", "status":"future"},
    {"name":"Unbound: Anant", "state":"Future final form", "tier":"Tier 3", "status":"future"}], sources=("bible", "book7", "discussion", "jaagrut", "pataal"), tags=("protagonist", "agency", "control"))

for eid, name, epic, summary, kul, voice, forms, goal, fear, flaw, rec, tone, links in [
    ("aadhya-sharma", "Aadhya Sharma", "Shakti", "Empathy is a strength. Her own ambition, judgement and choices must matter just as much as her care for others.", "Prakriti", "Empathetic, curious, fiercely intelligent; frustrated by Rudra's dismissiveness.", ["Adi Shakti", "Prakriti", "Mahadevi"], None, "Afraid her powers will hurt someone (established early fear).", None, "Give her an independent, specific goal that is not merely protecting or healing Rudra.", "clay", ["rudra-vashisht", "ira-mishra", "sitara", "aadhya-companion", "love-control"]),
    ("veer-dikshit", "Veer Dikshit", "Velum", "The protector deserves a life beyond protection: convictions, limits and a reason to choose for himself.", "Rakshak", "Confident, protective, physically imposing; Rudra's childhood friend.", ["Skanda", "Nandi", "Maruti"], None, "Afraid of being useless (established early fear).", None, "A protector's independent objective: defend people's choices, not own the people or the road.", "ochre", ["rudra-vashisht", "ira-mishra", "dhruv", "veer-companion", "freedom-safety"]),
    ("ira-mishra", "Ira Mishra", "Drishti", "A witness is more than a pair of eyes. Seeing, understanding and proving are different responsibilities.", "Sakshi birth lineage (future reveal); Sarokaar is real chosen belonging", "Quiet, observant, analytical; independent verification matters.", ["Darpan", "Divyachakshu", "Sarvagya"], None, "Afraid her dreams will come true (established early fear).", None, "Let her choose what to verify and what action to take; never reduce her to the team's camera.", "lilac", ["veer-dikshit", "aadhya-sharma", "sitara", "ira-companion", "observation-action", "sakshi", "sarokaar"]),
]:
    extra = [fact("Age", "19 through Sagas 1–3"), fact("Kul / belonging", kul), fact("Epic State", epic), fact("Personality", voice)]
    if eid == "ira-mishra":
        extra += [fact("Darpan limit", "Live source required; inherits source weaknesses; ends immediately source-off. No stored ancestry/combat download.", sources=("bible", "book7")), fact("Future ancestry", "187–188 confirmation. Exact parents' names/fates and surname assignment remain unresolved.", "future"), fact("Current condition", "Left eye remains covered; ordinary right-eye use is limited. No restored sight/mastery.", sources=("book7",))]
    else:
        extra += [fact("Current condition", "Aadhya: altered hand sensation. Veer: shoulder, ribs and knee costs. Individual current care matters.", sources=("book7",))]
    fs = arc_fields(goal, fear, flaw, rec)
    if eid == "ira-mishra":
        fs.insert(-1, field("watcher", "Watcher direction — not assigned yet", "Future arc", rec="Explore a bounded Watcher layer through earned future Drishti: observation creates a decision, not omniscient answers.", why="Fits her witness/investigator arc, but is not an ancestry reward or a present unlock.", sources=("plan", "bible"), caution="Do not equate this proposal with the existing watcher-hand mystery. Assignment, costs and timing remain pending."))
    entity(eid, "characters", name, summary, "Main cast", tone=tone, subtitle=f"{epic.upper()} · A life beyond the battle", facts=extra, fields=fs, forms=[{"name":f"{epic}: {form}", "state":"Attained · first form" if i == 0 else "Future", "tier":f"Tier {i+1}", "status":"established" if i == 0 else "future"} for i, form in enumerate(forms)], links=links, sources=("bible", "book7", "plan"))

# Parents, mentors and core opposition: explicit existing histories only.
profiles = [
    ("rukmini", "Rukmini / Sampoorna", "Parents & mentors", "Celestial power, exile and real agency. Her story is not a restoration mission that her son gets to choose for her.", "Swarg-born Prakriti; Highest Lord's daughter; falsely framed by her unnamed sister and exiled. Retains her birth belonging.", "No Astra Resonance; celestial power only. Private disclosures have source/recipient limits.", "clay", ["rudra-vashisht", "ram", "rukmini-sister", "highest-lord", "prakriti", "swarg", "belonging-choice"]),
    ("ram", "Ram / Daavansh", "Parents & mentors", "Love and protective fear are real. So is the harm of his extreme teaching; one does not absolve the other.", "Asuran infant survivor, raised on Earth by the Vedic Kul. Defeated Adhira six years BEFORE Rudra's birth. Trained Rudra from age one, after that encounter.", "Asuran combat + learned Vedic healing. Rudra does not inherit healing; no compulsory forgiveness.", "sage", ["rudra-vashisht", "rukmini", "vedant-rao", "adhira", "aegis-leader", "vedic", "asuran", "love-control"]),
    ("vedant-rao", "Vedant Rao", "Parents & mentors", "A teacher with his own objectives, limits and consent—not an endless reserve of rescue labour.", "Ram's former student; later a mentor to the core team.", "Hydra: water-based power. No invented named three-form ladder.", "blue", ["ram", "rudra-vashisht", "pataal-battle", "power-responsibility"]),
    ("dhruv", "Dhruv", "Parents & mentors", "Experience can be imposing without becoming an effortless solution to every danger.", "Mentor to Veer and Rudra. His own injuries, choices and teaching boundaries continue.", "Tarak: cosmic-star light, fighting and blast. Further ladder not established.", "ochre", ["veer-dikshit", "rudra-vashisht", "pride-worth"]),
    ("sitara", "Sitara", "Parents & mentors", "A mentor is also a person: her judgement and capacity cannot be assigned automatically.", "Spiritual-power teaching for Aadhya and Ira; practical support with current consent and limits.", "No approved named three-form ladder; care and source limits remain.", "lilac", ["aadhya-sharma", "ira-mishra", "empathy-accountability"]),
    ("kaal", "Kaal / Dashanan", "Opposition", "A genuine grievance becomes an impossible demand: end an indifferent order, regardless of who must pay.", "Bhraman human who saw his people die under divine indifference. Consumed dying gods' blood across realms; attacked Ardhanarishwar at time's origin and accidentally caused the split/cycle he opposes.", "Ego, multi-realm consciousness and time/reality powers belong to the established core. Final fate and reveal schedule remain locked.", "ink", ["kaal-circle", "aegis-meridian", "balance-justice", "final-confrontation", "bhraman"]),
    ("daksh", "Daksh", "Opposition", "Holding an office and having a legitimate claim to it are not the same thing.", "Swarg's usurper ruler; ally of Rukmini's sister in the established past. Current public office testimony is not proof of every historical detail.", "Exact accession mechanics, new attacks and additional biography are not established.", "ochre", ["swarg", "rukmini-sister", "rukmini", "loyalty-truth"]),
    ("adhira", "Adhira", "Opposition", "A historical enemy whose defeat changed Ram—without justifying the harm that followed.", "Defeated by Ram six years before Rudra's birth, approximately 2001 against an approximate 2007 birth. Kaal's puppet in the existing account.", "Historical/flashback role only. No invented exact date, current return or Rudra eyewitness memory.", "ink", ["ram", "kaal", "empathy-accountability"]),
    ("aegis-leader", "Aegis Meridian leader", "Opposition", "A former mentor and fighting partner: a relationship with history, not a licence to fill every unresolved identity with one answer.", "Ram's former mentor and fighting partner; name remains unapproved. Existing reveal window 110–115 is distinct from permission to invent a proper name.", "Do not equate this leader with Lord/officer/Right-Hand descriptions. Exact missing biography remains open.", "ink", ["aegis-meridian", "ram", "kaal-circle", "aegis-duel", "loyalty-truth"]),
    ("rukmini-sister", "Rukmini's sister · unnamed", "Opposition", "Family betrayal with consequences beyond a title. Her own name and precise history are still open.", "Falsely framed Rukmini and opposed her becoming queen; Daksh was her ally. Detailed accusation/trial/evidence and chronology remain pending.", "No new proper name, universal conspiracy equation or automatic reconciliation.", "clay", ["rukmini", "daksh", "highest-lord", "love-control"]),
]
for eid, name, category, summary, backstory, power, tone, links in profiles:
    villain = category == "Opposition"
    fs = arc_fields(villain=villain)
    fs[3]["baseline"] = {"value": backstory, "status": "established"}
    if eid in ("aegis-leader", "rukmini-sister"):
        fs.insert(0, field("proper-name", "Name — still pending", "Identity", rec="Keep this role unnamed until you choose an original name.", sources=("bible",), caution="A draft name is not automatically introduced into existing chapters."))
    if eid == "kaal":
        fs[0]["baseline"] = {"value":"End the Divine Cycle; existing methods/final fate stay in the locked core.", "status":"established"}
        fs[2]["baseline"] = {"value":"Ahankaar / ego: his pride blinds him.", "status":"established"}
    entity(eid, "characters", name, summary, category, tone=tone, subtitle="History, choices & consequences", facts=[fact("Existing backstory", backstory), fact("Power / boundary", power), fact("Current reference", "Through140: current injuries, consent and private knowledge do not reset.", sources=("book7",))], fields=fs, links=links, time_state="historical" if eid == "adhira" else "current", sources=("bible", "book7", "plan"))

# Mentions are NOT three confirmed people, nor one confirmed identity.
for eid, name in [("prologue-lord-reference", "Prologue Lord · unresolved reference"), ("city-officer-reference", "City documentation officer · reference"), ("right-hand-reference", "Right Hand · unresolved reference")]:
    entity(eid, "characters", name, "A reference record, not confirmation of a separate person or of a merged identity. The relationship between these descriptions remains unresolved.", "Unresolved references", status="unresolved", tone="ink", subtitle="Identity resolution is deliberately open", facts=[fact("Identity status", "Do not automatically merge or separately confirm the Lord, city officer and Right-Hand descriptions.", "undefined"), fact("Source caution", "Earlier shorthand and later permission boundaries differ; preserve the unresolved question.", sources=("bible", "book7"))], fields=[field("identity", "Your identity-resolution proposal", "Identity", sources=("bible", "plan"), caution="This record is not a new confirmed character."), field("backstory", "Backstory proposal", "Backstory", sources=("plan",)), note_field()], links=["aegis-meridian"] + [x for x in ("prologue-lord-reference", "city-officer-reference", "right-hand-reference") if x != eid])

support = [
    ("dadi", "Dadi", "Recurring household/community support, present in the library and family-care scenes. Do not merge with Ira's foster grandmother.", "houses"),
    ("shastri-ji", "Shastri-ji", "The old librarian associated with the Four Houses discussion and written records. Early ambiguities are not new ancestry proof.", "houses"),
    ("birju-prasad", "Birju Prasad", "A named presence at the haveli gate; affiliation is explicitly uncertain in the early record.", "houses"),
    ("boodhi-ji", "Boodhi-ji", "Named supporting reference. Keep distinct from Dadi; detailed profile remains to be source-curated.", "plan"),
    ("faguwa-ji", "Faguwa-ji", "Named supporting reference; specific history, kinship and power claims remain undefined here.", "plan"),
    ("bhanu-uzhaar", "Bhanu-uzhaar", "Named recurring-cast reference. No invented lineage, mentor office or power ladder.", "plan"),
    ("naana-ji", "Naana-ji", "Honorific/reference does not by itself establish biological kinship.", "plan"),
    ("prakriti-elder", "Early Prakriti elder", "Visits Aadhya's household with seed/paper teaching. Name and ambiguous early descriptions remain unresolved.", "houses"),
    ("sarokaar-clerk", "Sarokaar clerk", "A municipal records contact in Ira's early investigation; do not automatically merge with the haveli recorder.", "tin"),
    ("haveli-recorder", "Haveli recorder woman", "A separate unresolved recorder reference; shared records imagery does not prove identity with the municipal clerk.", "tin"),
    ("ira-foster-grandmother", "Ira's foster grandmother", "Ira's real chosen family. Biological ancestry must not erase this belonging or merge her with Dadi.", "tin"),
    ("aadhya-mother", "Aadhya's mother", "Receives the early Prakriti elder; her own precise name and wider history remain undefined.", "houses"),
    ("veer-mother", "Veer's mother", "Supports his own clinical review and agency without making protection ownership.", "care"),
    ("veer-grandfather", "Veer's late grandfather", "His 1977 notebook/manual and baton are associated with the steel tin. Veer has never met him in the written account.", "tin"),
    ("veer-grandmother", "Veer's grandmother", "Opens the steel tin and hands on the grandfather's writing. Not automatically identical to Dadi or Ira's foster grandmother.", "tin"),
]
for eid, name, summary, source in support:
    known = source != "plan"
    entity(eid, "characters", name, summary, "Supporting cast", status="established" if known else "unresolved", tone="ochre", subtitle="Ordinary lives still change the story", facts=[fact("Verified coverage" if known else "Reference coverage", summary, "established" if known else "undefined", (source,))], fields=[field("importance", "Why this person matters", rec="Give them their own practical stake and a choice. Cosmic powers are not required.", sources=("plan",)), field("personal-goal", "Personal goal / family life", sources=(source,)), field("backstory", "Verified past / proposed history", "Backstory", sources=(source,), caution="Undefined details should stay labelled; do not repair old manuscript garble here."), field("relationships", "Relationships and exact kinship", "Relationships", sources=(source,)), note_field()], links=["belonging-choice"], sources=(source, "plan"))

future_people = [
    ("rudhransh", "Rudhransh", "Rudra and Aadhya's son; extraordinary potential is not a shortcut around childhood, training or his own choices.", "Born full-term230–232; grows naturally during five-year separation; reunion241–243 at five; direct age-appropriate guidance244–248; final potential289–292.", ["rudra-vashisht", "aadhya-sharma", "belonging-choice"], "Future family"),
    ("shivangi", "Shivangi", "Veer and Ira's future daughter. An approved inheritance is not an invented roster of transformations.", "Daughter of Veer and Ira; inherits both parents' powers. Name gate241; exact form roster is unapproved.", ["veer-dikshit", "ira-mishra"], "Future family"),
    ("ira-birth-mother", "Ira's biological mother · unnamed", "A real family history, not a royal/incarnation shortcut. Precise names and fate remain unresolved.", "Ira's Earth-born Sakshi ancestry is author-locked; parents' exact identities/fates/evidence remain pending until separately designed.", ["ira-mishra", "sakshi"], "Future family"),
    ("ira-birth-father", "Ira's biological father · unnamed", "A distinct parent record without fabricated custody, rescue or pursuit mechanics.", "No approved personal name, precise fate or individual role yet. Existing187–190 evidence/reveal contract controls.", ["ira-mishra", "sakshi"], "Future family"),
    ("highest-lord", "Swarg's Highest Lord · unnamed", "Rukmini's father in the author history. An office description does not automatically fix the divine roster.", "Rukmini is his daughter. Proper name and fuller biography are pending; do not auto-equate with a Maha Devta office.", ["rukmini", "swarg"], "Future family"),
    ("ardhanarishwar", "Ardhanarishwar", "The primordial being at the origin of the split and the locked final return.", "Kaal's attack at time's origin caused the split into Nar and Naari. Existing prologue and final resurrection/ending remain locked.", ["nar", "naari", "kaal", "final-confrontation"], "Cosmic roles"),
    ("nar", "Nar", "A primordial half of Ardhanarishwar; not interchangeable with every male Devta office.", "Nar + Naari arise from the primordial split. Do not merge their identities with per-Loka paired Devta roles.", ["naari", "ardhanarishwar"], "Cosmic roles"),
    ("naari", "Naari", "A primordial half of Ardhanarishwar; not interchangeable with every female Devta office.", "Nar + Naari arise from the primordial split; existing cosmology controls.", ["nar", "ardhanarishwar"], "Cosmic roles"),
    ("alternate-aadhya", "Aadhya · alternate counterpart", "A future alternate-timeline counterpart, NOT a replacement for living primary Aadhya.", "The alternate counterpart is dead in the locked later encounter. Primary Aadhya lives, leads resistance and raises her son.", ["aadhya-sharma", "alternate-timeline", "alternate-son"], "Alternate counterparts"),
    ("alternate-son", "Five-year-old son · alternate counterpart", "A separate future counterpart record, not the primary family's hidden earlier reunion.", "Alternate family cannot replace primary Aadhya/Rudhransh. Actual primary reunion remains241–243.", ["rudhransh", "alternate-aadhya", "alternate-timeline"], "Alternate counterparts"),
]
for eid, name, summary, history, links, category in future_people:
    entity(eid, "characters", name, summary, category, status="future", tone="lilac", subtitle="Author-locked future · not current character knowledge", facts=[fact("Author reference", history, "future")], fields=[field("personal-role", "Independent role / thematic choice", "Future arc", rec="Keep the locked chronology/ending; make the person's own choices matter within it.", sources=("bible", "plan")), field("backstory", "What remains to be designed", "Backstory", sources=("bible",)), field("relationships", "Relationships & agency", "Relationships", sources=("bible",)), note_field()], links=links, time_state="future")

# Theme titles are planning lenses, not new incidents.
themes = [
    ("balance-justice", "Balance vs justice", "When preserving an order preserves suffering, what does responsibility demand?", "Kaal's grievance versus the Divine Cycle's non-moral equilibrium.", ["kaal", "divine-hierarchy", "kaal-circle"]),
    ("freedom-safety", "Freedom vs safety", "When does protection become ownership?", "Protection needs informed choices, not automatic authority over people.", ["veer-dikshit", "ram", "local-tournament"]),
    ("belonging-choice", "Lineage vs chosen identity", "Does knowing where you came from decide who you must become?", "Birth answers must not erase earned belonging, family or accountability.", ["ira-mishra", "sarokaar", "sakshi", "rukmini"]),
    ("love-control", "Love vs control", "Can real love coexist with harm—and what must change after that truth is admitted?", "Understanding fear does not require absolution, revenge or compulsory forgiveness.", ["ram", "rudra-vashisht", "aadhya-sharma"]),
    ("loyalty-truth", "Loyalty vs truth", "What does loyalty mean when the person or institution you trusted is wrong?", "Let evidence and loyalties clash without making every doubt a secret conspiracy.", ["aegis-leader", "aegis-meridian", "daksh"]),
    ("empathy-accountability", "Empathy vs accountability", "Can someone be understood and still be stopped?", "Sympathetic histories do not erase victims; mercy and public safety can conflict.", ["kaal", "adhira", "aadhya-sharma"]),
    ("observation-action", "Observation vs intervention", "Seeing, understanding and proving are different. When must a witness act?", "A Watcher proposal should create a choice, not remove uncertainty.", ["ira-mishra", "sakshi", "watcher-direction"]),
    ("pride-worth", "Pride vs self-worth", "Who are you when winning can no longer prove your value?", "Proud rivals need beliefs, relationships and costs beyond a louder transformation.", ["kaal", "veer-dikshit", "dhruv"]),
    ("power-responsibility", "Power vs responsibility", "Does having the strength to act mean every decision should be yours?", "Rudra's control and willingness to trust others should change real outcomes.", ["rudra-vashisht", "core-team", "lakshya"]),
]
for i, (eid, name, summary, direction, links) in enumerate(themes):
    entity(eid, "themes", name, summary, "Narrative themes", status="proposal", tone=["sage", "clay", "lilac"][i % 3], subtitle="A question that should change a choice", facts=[fact("Planning lens", direction, "proposal", ("plan",))], fields=[field("central-dilemma", "Central dilemma", "Theme design", rec=summary, why="A useful theme puts two meaningful values under pressure.", sources=("plan",)), field("competing-beliefs", "Who believes what?", "Theme design", rec=direction, sources=("plan",)), field("turning-choice", "The choice that carries this theme", "Consequences", rec="Name a specific choice and who pays its cost. Keep the scene/timing as a proposal.", sources=("plan",)), field("emotional-aftermath", "What changes afterwards?", "Consequences", rec="Carry trust, guilt or changed behaviour into later decisions. No next-scene emotional reset.", sources=("plan",)), note_field()], links=links, sources=("plan", "bible"))

weapon_specs = [
    ("lakshya", "Lakshya", "Jaagrut", "chhoti talwar / short sword", "Precise close-range attacks.", "Reach, angle and aim matter; a strong guard or a miss is possible.", "Sateek, controlled attack; exact type/name not approved.", "established"),
    ("vidaar", "Vidaar", "Pataal", "heavy battle-axe", "Chosen contact-point par tough guard break karna.", "A committed miss leaves a recovery opening; no effortless mid-swing change.", "Pataal attained, but inactive since118. This weapon is a proposal.", "established"),
    ("arka", "Arka", "Swarg", "energy bow", "Distance se precise support.", "Clear actual sight and aim; no automatic target lock through obstructions.", "Future form; no golden-light healing/omniscience shortcut.", "future"),
    ("yugm", "Yugm", "Dvandva", "paired short blades", "Controlled attack-defence rhythm.", "Coordination/timing failures create an opening.", "Future fusion; does not grant early fusion or borrowed powers.", "future"),
    ("ekagra", "Ekagra", "Anant", "long spear", "Concentrate enormous available output on one target.", "Accurate direction at extreme output is demanding; no guaranteed victory.", "Future final form; locked ending and Rudhransh role unchanged.", "future"),
]
for eid, name, form, wtype, role, limitation, context, time_state in weapon_specs:
    fields = [field("name", "Weapon name", "Identity", rec=name, why="Earlier candidate only; feel free to write an entirely different name.", sources=("discussion",)), field("weapon-type", "Weapon type", "Weapon design", rec=wtype, sources=("discussion",)), field("role", "Primary role", "Weapon design", value="Selected target par precise, controlled attack." if eid == "lakshya" else None, status="approved_plan", rec=None if eid == "lakshya" else role, sources=("discussion",)), field("counter", "Counter / failure risk", "Limits & training", rec=limitation, sources=("discussion",)), field("cost", "Energy cost", "Limits & training", rec="Maintain karne mein energy/attention lage; larger output costs more. Exact model/numbers pending.", sources=("discussion",)), field("training", "How control is learned", "Limits & training", rec="Stable shape → aim → bounded stopping practice → team coordination. Current health/consent and real rest matter.", sources=("discussion", "plan")), field("introduction", "When it enters the story", "Story placement", sources=("plan",), caution="No backfill into existing chapters or automatic future-form unlock."), note_field()]
    entity(eid, "artifacts", f"{name} · name proposal", f"{form} weapon candidate: {wtype}. {role} Neither the name nor the type is selected.", "Rudra's proposed weapons", status="proposal", tone="sage" if eid == "lakshya" else "ochre" if eid == "vidaar" else "lilac", subtitle=f"UNBOUND: {form.upper()} · Own-energy manifestation", facts=[fact("Approved foundation", "Each Rudra manifestation gets its own own-energy weapon and earned control training.", "approved_plan", ("discussion",)), fact("Form context", context, time_state, ("book7", "bible")), fact("Weapon status", "Name, type, costs and counters remain unapproved candidates.", "proposal", ("discussion",))], fields=fields, links=["rudra-vashisht", "power-responsibility"], sources=("discussion", "bible", "book7"), time_state="proposal")

entity("broken-kavach", "artifacts", "Concealing kavach · broken", "A seal placed at Rudra's birth. Full concealment is lost; residual intrinsic gold is not a repaired seal.", "Established objects", facts=[fact("Current state", "Broken concealment remains broken; not restored by elapsed time or new weapon design.", sources=("book7",)), fact("Creation", "Both-parent birth-kavach account belongs to existing private family disclosures, not public universal knowledge.", sources=("book7",))], fields=[field("symbolism", "Symbolic role / consequences", "Story planning", rec="Keep loss of concealment consequential without making visibility universal recognition.", sources=("book7",)), note_field()], links=["rudra-vashisht", "rukmini", "ram"], sources=("bible", "book7"), time_state="inactive")
for eid, name, purpose in [("shankh", "Shankh · artifact concept", "Bounded local warning or coordination—not an all-realm beacon."), ("ghanti", "Ghanti · artifact concept", "Auspicious object requested for exploration; precise ability has not been chosen."), ("mudrika", "Mudrika · artifact concept", "A small carried object with a defined purpose, cost and counter; exact magic is undefined.")]:
    entity(eid, "artifacts", name, purpose, "Auspicious artifact concepts", status="proposal", tone="ochre", subtitle="A meaningful object, not a wish shortcut", facts=[fact("Creative requirement", "Original auspicious gadgets; not Dragon Balls or a collect-and-wish reskin.", "requested", ("plan",))], fields=[field("name", "Final name", "Identity", sources=("plan",)), field("purpose", "Function / activation", "Artifact design", rec=purpose if eid == "shankh" else None, sources=("plan",)), field("owner", "Owner / custody / acquisition", "Artifact design", sources=("plan",)), field("limits", "Cost, range & counter", "Artifact design", rec="Specific range, effort and failure consequences. No free travel/healing/resurrection.", sources=("plan",)), field("placement", "Introduction & story consequence", "Story placement", sources=("plan",)), note_field()], links=["power-responsibility"], sources=("plan",), time_state="proposal")

factions = [
    ("core-team", "The core team", "Author grouping, not a newly named in-world organisation. Four people with independent agency.", "established", ["rudra-vashisht", "aadhya-sharma", "veer-dikshit", "ira-mishra"], "Trust without compulsory agreement."),
    ("kaal-circle", "Kaal's team · design board", "A proper ensemble is requested. Individual new names, ranks, members and missing histories remain open.", "requested", ["kaal", "aegis-meridian"], "Different agendas, loyalties, combat styles and personal histories; not interchangeable obedient puppets."),
    ("aegis-meridian", "Aegis Meridian", "Existing artificial-Resonance organisation. Its important antagonists need individually designed histories, not one shared tragic template.", "established", ["aegis-leader", "ram", "kaal", "prologue-lord-reference", "city-officer-reference", "right-hand-reference"], "Preserve verified links while keeping unresolved identities unresolved."),
    ("divine-hierarchy", "The divine hierarchy", "Seven Maha Devtas, fourteen Devtas; cosmic balance is not moral judgement. Ruler offices and divine ranks must not be conflated.", "established", ["ardhanarishwar", "nar", "naari", "balance-justice"], "Political involvement, rivalries and tournament roles are proposals to design, not moral-police powers."),
]
for eid, name, summary, status, links, rec in factions:
    entity(eid, "factions", name, summary, "Teams & institutions", status=status, tone="ink" if eid in ("kaal-circle", "aegis-meridian") else "sage", subtitle="A shared banner does not erase personal motives", facts=[fact("Reference", summary, status, ("plan", "bible"))], fields=[field("agenda", "Agenda / ideology", "Faction design", rec=rec, sources=("plan",)), field("roster", "Members, ranks & independent goals", "Faction design", rec="Build each important member's own profile/backstory. Keep unchosen names and team size pending.", sources=("plan",)), field("backstories", "Individual histories / internal conflict", "Backstory", rec="Vary ambition, real loss, betrayal, love, obsession and chosen cruelty; explanation is not absolution.", sources=("plan",)), field("resources", "Methods / resources / limits", "Faction design", sources=("bible", "plan")), field("battle-role", "Battle & tournament role", "Story placement", sources=("plan",)), note_field()], links=links, sources=("bible", "plan"))

worlds = [
    ("satya", "Satya Loka", "Highest of the existing seven Lokas; closest to the primordial origin. Ruler/name details pending."),
    ("tapa", "Tapa Loka", "Second-highest existing Loka, associated with ascetic power. Further politics/culture require design."),
    ("swarg", "Svar Loka / Swarg", "Rukmini's birthplace. Daksh is the usurper ruler; political office is not automatically a divine rank."),
    ("prithvi", "Bhu Loka / Prithvi", "Earth, grounded in real 2026 India and Varanasi. No single ruler; no futuristic city replacement."),
    ("atala", "Atala", "One of the existing lower Lokas. Unapproved ruler/biography/route details remain open."),
    ("sutala", "Sutala", "Existing lower Loka and Prologue location. Do not invent a universal portal authority."),
    ("pataal", "Patala / Pataal", "Ruined Asuran homeland. Location is not a free energy battery; passage access/return checks stay bounded."),
]
for eid, name, summary in worlds:
    entity(eid, "worlds", name, summary, "Seven Lokas", tone="blue", subtitle="Realm ≠ alternate timeline", facts=[fact("Position in cosmology", summary), fact("Divine offices", "One Maha Devta and two Devta roles per Loka (one Nar, one Naari). Individual names/biographies unapproved.")], fields=[field("culture", "Culture / ordinary lives", "World design", sources=("bible",)), field("politics", "Politics / conflicting interests", "World design", rec="Give institutions and residents distinct stakes, not a single moral label for the whole realm.", sources=("plan",)), field("access", "Access / return / consequences", "World design", sources=("bible", "book7"), caution="No new free portal, blood key or repaired Ch58 device."), field("tournament", "Tournament / rival-Kul role", "Story placement", sources=("plan",)), note_field()], links=["divine-hierarchy"] + (["daksh", "rukmini", "prakriti"] if eid == "swarg" else ["asuran", "ram"] if eid == "pataal" else []))
    # These are office slots, NOT invented named deities or confirmed occupants.
    for role, label in [("maha", "Maha Devta"), ("devta-nar", "Devta · Nar role"), ("devta-naari", "Devta · Naari role")]:
        entity(f"{eid}-{role}-office", "characters", f"{label} · {name}", "Known cosmological office slot. Occupant name, personal biography, techniques and tournament role remain undefined.", "Divine office slots", status="unresolved", tone="lilac", subtitle="Office slot — not a newly confirmed person", facts=[fact("Office", f"{label} in {name}; not automatically identical to a political ruler."), fact("Unknown", "Name / history / personal motives / powers / participation", "undefined")], fields=[field("name", "Occupant name proposal", "Identity", sources=("bible",)), field("backstory", "Individual history", "Backstory", sources=("plan",)), field("principles", "Duty vs personal principles", rec="Balance obligations need not equal moral justice; avoid one identical personality for all gods.", sources=("plan", "bible")), field("tournament", "Battle / tournament role", "Story placement", sources=("plan",)), note_field()], links=[eid, "divine-hierarchy"], time_state="unknown")

for eid, name, summary, status, category, links in [
    ("forgotten-realm", "Forgotten Realm", "Author-locked future place/history; physical verification181–184 is separate from Ira's ancestry proof187–188. Not automatically an eighth gate/Loka.", "future", "Future places", ["ira-mishra", "sakshi"]),
    ("primary-timeline", "Primary Earth timeline", "2028 marriage/pregnancy → 2029 birth/recovery/separation → 2034 reunion. Living primary Aadhya leads and raises her son.", "future", "Timeline reference", ["aadhya-sharma", "rudhransh", "alternate-timeline"]),
    ("alternate-timeline", "Alternate family timeline", "Locked later counterpart encounter; does not replace the primary family or grant an earlier primary reunion.", "future", "Timeline reference", ["alternate-aadhya", "alternate-son", "primary-timeline"]),
    ("parallel-variants", "Parallel Kul variants · design board", "Requested expansion inspired by contrasting cosmic rivals; variant origins, access, roster and stakes have not been chosen.", "requested", "New concept", ["cosmic-tournament", "divine-hierarchy"]),
]:
    entity(eid, "worlds", name, summary, category, status=status, tone="lilac", facts=[fact("Scope", summary, status)], fields=[field("identity", "Identity / difference from existing worlds", "World design", sources=("bible", "plan")), field("access", "Access, limits & chronology", "World design", sources=("bible", "plan")), field("stakes", "Who makes a consequential choice?", "Story placement", sources=("plan",)), note_field()], links=links, sources=("bible", "plan"), time_state="future" if status == "future" else "proposal")

for eid, name, summary, people in [
    ("asuran", "Asuran Kul", "Ram's Pataal lineage; deliberate massacre and lived survival are not a hereditary revenge duty.", ["ram", "rudra-vashisht", "pataal"]),
    ("prakriti", "Prakriti Kul", "Aadhya's and Rukmini's birth lineage. Author knowledge does not lift the143–150 in-story connection gate.", ["aadhya-sharma", "rukmini", "swarg"]),
    ("rakshak", "Rakshak Kul", "Earth's protector lineage; service is not ownership of the people or roads protected.", ["veer-dikshit", "veer-grandfather", "local-tournament"]),
    ("bhraman", "Bhraman Kul", "Kaal's original human lineage. Do not turn a bloodline into a moral judgement.", ["kaal"]),
    ("vedic", "Vedic Kul", "The Earth lineage that raised Ram; his healing is learned, not inherited by Rudra.", ["ram"]),
    ("sarokaar", "Sarokaar belonging", "Real civil-records tradition and Ira's chosen vow/family; not discarded as a false identity after ancestry discovery.", ["ira-mishra", "sarokaar-clerk", "sakshi"]),
    ("sakshi", "Sakshi Kul", "Ira's author-locked birth lineage: Earth-born witness descendants displaced from the Forgotten Realm. Not royalty/incarnation/combat download.", ["ira-mishra", "forgotten-realm", "ira-birth-mother", "ira-birth-father"]),
]:
    status = "future" if eid == "sakshi" else "established"
    entity(eid, "kuls", name, summary, "Lineage & belonging", status=status, tone="sage", subtitle="Kul = lineage. Swaroop = transformation.", facts=[fact("Identity", summary, status)], fields=[field("culture", "Culture / lived belonging", "Lineage design", sources=("bible",)), field("members", "Members and exact relationships", "Relationships", sources=("bible",)), field("powers", "Power type / limits", "Powers & limits", sources=("bible",)), field("variants", "Variant proposal — if relevant", "Future arc", sources=("plan",), caution="No auto new lineage, universal recognition or alternate-world access."), note_field()], links=people, time_state="future" if eid == "sakshi" else "current")

battles = [
    ("manikarnika-battle", "Manikarnika · first-form battle", "Existing Ch56–58 battle/Jaagrut attainment. A new weapon must not be silently inserted into it.", "established", ["rudra-vashisht", "aegis-meridian", "broken-kavach"], "jaagrut"),
    ("local-tournament", "The local tournament · 74–78", "Completed event. An ordinary braided Rakshak woman wins the final5–3; altered final rules do not erase earlier risky rounds or costs.", "established", ["rakshak", "prakriti", "freedom-safety"], "tournament"),
    ("pataal-battle", "Pataal confrontation · 111–118", "Existing major confrontation with earned Pataal attainment116 and real ongoing costs. No retrospective new named enemy roster.", "established", ["rudra-vashisht", "vedant-rao", "pataal"], "pataal"),
    ("cosmic-tournament", "Cosmic / variant tournament · proposal", "Requested future competition with meaningful divine/Kul roles. Format, roster, chronology and stakes remain open.", "requested", ["parallel-variants", "divine-hierarchy", "pride-worth"], "plan"),
    ("aegis-duel", "Aegis tactical matchup · proposal", "A design board for a distinct technique/counter fight with character choices—not a new already-written encounter.", "proposal", ["aegis-meridian", "aegis-leader", "loyalty-truth"], "plan"),
    ("final-confrontation", "The final confrontation · locked future", "Existing endgame: preserve Kaal's fate, Rudra's sacrifice/return and Rudhransh's distinct role. New artifacts cannot replace the ending.", "future", ["kaal", "rudra-vashisht", "rudhransh", "ardhanarishwar"], "bible"),
]
for eid, name, summary, status, links, source in battles:
    entity(eid, "battles", name, summary, "Existing events" if status == "established" else "Future / proposed events", status=status, tone="clay", subtitle="Why fight? What changes after?", facts=[fact("Reference / scope", summary, status, (source,))], fields=[field("win-condition", "Stakes & win condition", "Battle design", rec="A concrete objective beyond being stronger; distinguish what each side wants.", sources=("plan",)), field("strategy", "Battlefield, technique & counter", "Battle design", rec="Preparation, positioning, limited sources and a counter the reader can understand.", sources=("plan",)), field("choice", "The emotional / moral turning choice", "Psychological stakes", rec="A choice should change the outcome and cost something that a power-up cannot erase.", sources=("plan",)), field("aftermath", "Lasting aftermath", "Consequences", rec="Carry injuries, trust, property/care obligations and changed beliefs into later scenes.", sources=("plan", "style")), field("placement", "Placement / revision proposal", "Story placement", sources=("bible", "plan"), caution="Existing event facts cannot be silently replaced by an author-plan edit."), note_field()], links=links, sources=(source, "plan"), time_state="historical" if status == "established" else "future" if status == "future" else "proposal")

for eid, name, owner, summary in [
    ("rudra-companion", "Rudra's companion · open", "rudra-vashisht", "A different companion is explicitly requested. Species, identity, unique bond and ability remain unchosen."),
    ("aadhya-companion", "Aadhya's companion · open", "aadhya-sharma", "A requested future design slot, not an animal retroactively present in written scenes."),
    ("veer-companion", "Veer's companion · open", "veer-dikshit", "A bond with personality, training and care; not just a protector's extra shield."),
    ("ira-companion", "Ira's companion · open", "ira-mishra", "A companion with its own agency; not a free source for stored powers or an all-seeing camera."),
]:
    entity(eid, "companions", name, summary, "Requested companions", status="requested", tone="ochre", subtitle="An animal with a life, not a power battery", facts=[fact("Request", summary, "requested", ("plan",)), fact("No choice made", "Species, name, magic, introduction and rule for every warrior still need author decisions.", "undefined", ("plan",))], fields=[field("species", "Species / name / identity", "Companion design", sources=("plan",)), field("personality", "Personality & emotional bond", "Companion design", rec="A distinctive temperament, its own needs and a relationship that changes both partners.", sources=("plan",)), field("ability", "Ability / support role", "Companion design", sources=("plan",)), field("care", "Training, care & counter", "Limits & training", rec="Finite capability, earned coordination and real care. No free healing or travel key.", sources=("plan",)), field("introduction", "How the bond enters the story", "Story placement", sources=("plan",)), note_field()], links=[owner, "companion-system"], sources=("plan",), time_state="proposal")
entity("companion-system", "companions", "Warrior companion system", "Requested direction: warriors choose animal partners; Rudra's is different. The universal rule and its mechanics are not established story canon.", "System design", status="requested", tone="ochre", facts=[fact("Open rules", "Mutual choice, exceptions, species, powers, care, training and introduction.", "undefined", ("plan",))], fields=[field("bond-rule", "How choice and bond work", "System design", sources=("plan",)), field("power-rule", "Source, cost & limitations", "System design", sources=("plan",)), field("exceptions", "Exceptions / Rudra's difference", "System design", sources=("plan",)), note_field()], links=["rudra-companion", "aadhya-companion", "veer-companion", "ira-companion"], sources=("plan",), time_state="proposal")
entity("watcher-direction", "artifacts", "Watcher · ability design board", "An ability-concept record, NOT a carried artifact or a new established power. Ira is a possible recipient; assignment is still open.", "Ability design concepts", status="requested", tone="lilac", subtitle="Seeing is not the same as proving", facts=[fact("Boundary", "No ancestry free unlock, source-free Darpan, early higher form or watcher-hand identity equation.", "undefined", ("bible", "plan"))], fields=[field("recipient", "Who receives this ability?", "Ability design", rec="Explore Ira's future Drishti progression rather than an unrelated power package.", sources=("plan",)), field("limits", "Observation, uncertainty & cost", "Ability design", rec="Bounded observation creates an ethical decision, not automatic proof or a solution to every mystery.", sources=("plan",)), field("arc", "How it changes a personal choice", "Story placement", sources=("plan",)), note_field()], links=["ira-mishra", "observation-action"], sources=("plan", "bible"), time_state="proposal")

# Per-detail knowledge/time labels. Author access is not in-story disclosure.
by_id = {e["id"]: e for e in ENTITIES}
rudra = by_id["rudra-vashisht"]
rudra["facts"] += [
    fact("Current location / home", "Rudra and friends: Mirzapur under continuing care. Parents/home: Varanasi. No forced reunion.", sources=("book7",)),
    fact("Training history", "Ram trained him from age one. Protective fear does not excuse harm or impose revenge/forgiveness.", sources=("bible", "book7")),
    fact("Private knowledge at 140", "Mother–Rudra private: maternal Kul, exile, sister, past Daksh alliance, birth-kavach and accountability. A/V/I received ONLY her chosen name + birthplace; further sharing requires actual specific consent.", sources=("book7",)),
]
by_id["ira-mishra"]["facts"] = [f for f in by_id["ira-mishra"]["facts"] if f["label"] != "Kul / belonging"]
by_id["ira-mishra"]["facts"].insert(1, fact("Chosen belonging", "Sarokaar vow and chosen family remain real. Birth history does not erase them."))
by_id["ira-mishra"]["facts"].insert(2, fact("Author-only birth lineage", "Sakshi: Earth-born witness descendant. Unknown to the characters until187–188.", "future"))
for eid in ("aadhya-sharma", "veer-dikshit", "ira-mishra"):
    e = by_id[eid]
    e["facts"].append(fact("Knowledge at 140", "Only Rukmini's chosen name + Swarg birthplace were released to A/V/I. Later private maternal disclosures are not automatically shared.", sources=("book7",)))
    e["facts"].append(fact("Current location", "Mirzapur; individual care, limits and current consent continue.", sources=("book7",)))
    if eid == "aadhya-sharma":
        next(f for f in e["facts"] if f["label"] == "Current condition")["value"] = "Right thumb/index altered sensation and current care persist. Emergency action is not clearance."
        e["facts"].append(fact("Power identity", "Life-force/nature control and energy absorption/redirection are established; not unlimited cure or present higher-form mastery."))
        e["facts"].append(fact("Future relationship", "Mutual respect/chemistry now; adult marriage217–219, pregnancy220–222, full-term birth230–232. Primary Aadhya lives/leads/raises her son.", "future"))
    elif eid == "veer-dikshit":
        next(f for f in e["facts"] if f["label"] == "Current condition")["value"] = "Shoulder, ribs and knee remain under care. Protection is not automatic clearance to carry injured friends."
        e["facts"].append(fact("Power identity", "Physical enhancement, combat instinct, barriers and weapon manifestation. Rudra's own-energy-per-form rule is not automatically Veer's."))
        e["facts"].append(fact("Future relationship", "Marries Ira; future daughter Shivangi. Family history does not erase either parent's independent agency.", "future"))
    for i, chapter in enumerate([52 if eid == "aadhya-sharma" else 53 if eid == "veer-dikshit" else 54]):
        e["forms"][0]["state"] = f"Attained · Ch{chapter}; current health/source limits still apply"
kaal = by_id["kaal"]
for f in kaal["facts"]:
    if f["label"] in ("Existing backstory", "Power / boundary"):
        f["status"] = "future"
for f in kaal["fields"]:
    if f.get("baseline"):
        f["baseline"]["status"] = "future"
kaal["facts"].append(fact("Character knowledge", "Kaal name/basic hidden-controller truth paid119–120; attributed basic-failure source124 and independent statement126. Full origin, throne, identity and later context remain reveal-gated.", sources=("book7",)))
for eid in ("ram", "rukmini", "vedant-rao", "dhruv", "sitara", "daksh", "adhira", "aegis-leader", "rukmini-sister"):
    by_id[eid]["facts"].append(fact("Source scope", "Author reference is not universal in-story knowledge. Private information needs its own source, recipient and consent; later reveals cannot be pulled earlier.", sources=("bible", "book7")))

# Readable, character-specific draft directions instead of instructions to invent
# an answer. These are proposals, not new incidents, reveal permissions or locks.
profile_directions = {
    "aadhya-sharma": {
        "goal": "Build an approach to helping people in which her own judgement, limits and ambition count—not an endless duty to repair Rudra.",
        "flaw": "She can confuse being needed with being valued; her growth includes refusing a request without withdrawing her care.",
        "turning-choice": "Decline an impressive intervention she cannot responsibly sustain, accept someone's disappointment, and help choose a less dramatic workable alternative.",
        "relationships": "Let affection include frank disagreement. Her consent and future leadership are independent of whether Rudra agrees with her.",
    },
    "veer-dikshit": {
        "goal": "Become someone people can rely on without needing every situation to prove that he is the strongest protector in the room.",
        "flaw": "Under pressure, usefulness can become self-worth: he volunteers past his limits rather than admitting another person's plan may be better.",
        "turning-choice": "Support a teammate's informed risky choice instead of deciding for them; hold a bounded role he can actually fulfil, even when he wants the decisive fight.",
        "relationships": "Friendship with Rudra permits blunt challenge; partnership with Ira respects her uncertainty and her right not to provide answers.",
    },
    "ira-mishra": {
        "goal": "Build a verifiable account of what happened without making her chosen family, companions or her own body into endlessly available evidence tools.",
        "flaw": "She may postpone a necessary choice while seeking one more piece of certainty; growth is acting responsibly without pretending doubt has vanished.",
        "turning-choice": "Let a verified truth remain incomplete when pursuing its last inaccessible piece would abandon living people. Existing189–190 evidence retention stays intact.",
        "relationships": "Accept care without owing visions or a notebook in return; chosen Sarokaar belonging remains real alongside future ancestry.",
    },
    "ram": {
        "goal": "Protect his family by sharing bounded knowledge and earning trust, rather than repeating the belief that fear entitles him to control their choices.",
        "flaw": "He mistakes preparation for permission: knowing a danger does not make his method harmless or make Rudra's forgiveness a debt.",
        "turning-choice": "When he believes he knows best, explain what he actually knows, admit a harmful choice and accept a boundary he cannot command away.",
    },
    "rukmini": {
        "goal": "Explore what she herself wants to tell or reclaim while keeping both her birth belonging and her real Earth life. No automatic yes to a public telling or crown mission.",
        "flaw": "Protective silence can also leave someone alone with fear. Any growth needs chosen, specific sharing—not a duty to expose all her grief.",
        "turning-choice": "Choose the recipient and limits of a difficult truth on her own terms, while allowing the listener feelings she cannot resolve for them.",
    },
    "vedant-rao": {
        "goal": "Be a teacher whose pupils can question his judgement and still trust his practical competence; teaching should leave them less dependent on him.",
        "flaw": "Competence can tempt him to accept one more task. A proposed growth point is stating finite capacity before a rescue becomes a promise he cannot keep.",
        "turning-choice": "Admit a limit early and help build an alternative with willing people, instead of making personal endurance the only plan.",
    },
    "dhruv": {
        "goal": "Make experience useful through timing, teaching and judgement, not through an obligation to outshine younger fighters.",
        "flaw": "Pride in steadiness can make uncertainty hard to admit; a proposed arc lets him revise a plan openly without losing authority.",
        "turning-choice": "Credit a younger person's better observation and change course, paying the personal cost of not being the unquestioned expert.",
    },
    "sitara": {
        "goal": "Teach Aadhya and Ira to distinguish possibility from current capacity, while keeping a life and limits of her own.",
        "flaw": "Being the calm person can become a habit of hiding strain. A proposed arc makes asking for relief part of responsible leadership.",
        "turning-choice": "Say that she cannot safely continue and trust others with a finite, consented part of the work rather than quietly exceeding her capacity.",
    },
    "kaal": {
        "fear": "Proposed private fear: if the order continues without acknowledging his people's suffering, everything he paid will seem meaningless. This does not excuse his chosen harm.",
        "turning-choice": "Contrast a real chance to spare particular people with his demand to defeat the whole order. Preserve the locked origin, final fate and reveal gates.",
    },
    "daksh": {
        "goal": "Explore a ruler invested in preserving his claim and public compliance, not a new cosmic master secretly responsible for every enemy.",
        "flaw": "He can mistake visible obedience for genuine loyalty; a threatened claim makes deliberate coercion tempting rather than inevitable.",
        "ideology": "Proposed self-justification: order under him is preferable to uncertainty. Show who pays for that claim; an efficient ruler is not thereby legitimate.",
    },
    "adhira": {
        "goal": "In a separately approved historical design, explore the advantage he chose to pursue while serving Kaal; keep the actual defeat six years before Rudra's birth.",
        "flaw": "A proposed contrast: apparent confidence masks dependence on another's promised advantage. Exact puppet mechanics/history remain undefined.",
    },
    "aegis-leader": {
        "goal": "Explore someone who wants influence over how power is taught and used; the betrayal of a former student should have personal as well as tactical weight.",
        "flaw": "He may call control mentorship: treating a student's independence as ingratitude reveals a contradiction without inventing a new childhood tragedy.",
        "turning-choice": "A proposed conflict between keeping influence and respecting another person's agency should cost something concrete. No new identity equation or villain POV is authorised.",
    },
    "rukmini-sister": {
        "goal": "Explore the desire to secure status denied to Rukmini through the false framing; precise office, name and missing history remain unchosen.",
        "flaw": "She can interpret another person's strength as her own erasure, then choose harm to protect status. Jealousy explains neither every act nor excuses it.",
        "ideology": "Proposed self-justification: her family's future supposedly requires her control. Contrast that claim with the specific family member she harmed.",
    },
}
for eid, directions in profile_directions.items():
    for fid, value in directions.items():
        f = next(f for f in by_id[eid]["fields"] if f["id"] == fid)
        f["recommendation"] = {"value": value, "reason": "A proposed personal direction grounded in this profile; no new scene, biography detail or reveal is approved by displaying it."}
        f["sources"] = list(dict.fromkeys(f["sources"] + ["plan"]))

# Optional deep-planning sections fill no facts by guesswork; ordinary/non-fighters
# are not assigned an arsenal. Short overviews remain the first screen.
for e in ENTITIES:
    if e["kind"] == "characters" and e["category"] in ("Main cast", "Parents & mentors", "Opposition"):
        e["fields"] += [
            field("identity-timeline", "Identity / alias / age / timeline revision", "Identity & voice", sources=("bible", "book7"), help="Existing facts stay read-only above. Record an exact proposed addition or revision here, with its time-state."),
            field("voice", "Voice & personal contradiction", "Identity & voice", sources=("bible", "plan"), help="Speech, humour, habits, strengths and the gap between public self and private need."),
            field("accountability", "Secrets, formative harm & accountability", "Backstory", sources=("bible", "plan"), help="What is known, by whom, and what is still a proposal? Explanation does not erase victims."),
            field("psychological-arc", "The psychological change over time", "Deep arc", sources=("plan",), help="Belief → pressure → costly choice → changed behaviour. Not just a bigger form or one sad flashback."),
            field("limits-injuries", "Power / technique / injury & recovery plan", "Powers & limits", sources=("bible", "book7"), caution="No automatic mastery, restored senses, Vedic healing inheritance or clearance by elapsed days."),
            field("knowledge-timing", "Who knows what, and when?", "Knowledge & reveal", sources=("bible", "book7"), help="Separate author facts, current character knowledge, private recipients and future reveal windows."),
        ]
    if e["kind"] == "themes":
        e["fields"].insert(0, field("working-title", "Your title for this theme", "Theme design", sources=("plan",), help="The current title is a proposed planning lens, not a locked story title."))
    if e["kind"] == "artifacts" and e["id"] in ("lakshya", "vidaar", "arka", "yugm", "ekagra"):
        e["fields"] += [field("provenance", "Source, origin & activation", "Weapon design", sources=("discussion",), help="Own-energy + earned training is approved. Exact connection, activation and recall mechanics remain open."),
                        field("range-duration", "Range / duration / failure consequences", "Limits & training", sources=("plan",), help="Make practical limitations usable in a real fight; do not silently inherit a future form.")]

# Strong integrity checks: seed suggestions must never become accidental approvals.
ids = {e["id"] for e in ENTITIES}
assert len(ids) == len(ENTITIES)
for e in ENTITIES:
    assert set(e["links"]).issubset(ids), (e["id"], set(e["links"]) - ids)
    assert len({f["id"] for f in e["fields"]}) == len(e["fields"]), e["id"]
# Jaagrut's role appears as a reference on its artifact page, but only five unique user decisions exist.
approvals = [(e["id"], f["id"]) for e in ENTITIES for f in e["fields"] if (f.get("baseline") or {}).get("status") == "approved_plan"]
assert len(approvals) == 6  # Five Rudra decisions + the same linked Jaagrut-role reference.
catalog = {"schema_version": 1, "version": "1.0", "as_of": 140,
           "kind_ids": [k[0] for k in KINDS],
           "kinds": [{"id": k, "label": label, "singular": singular, "icon": icon, "description": description, "headline": headline} for k, label, singular, icon, description, headline in KINDS],
           "sources": [{"id": sid, "path": path, "label": label, "section": section} for sid, path, label, section in SOURCES],
           "entities": ENTITIES}
# Mark the shared Jaagrut role as a mirror so it is shown but not counted twice or independently overwritten.
next(e for e in ENTITIES if e["id"] == "lakshya")["fields"][2]["mirror_of"] = "rudra-vashisht::jaagrut-role"
output = ROOT / "data" / "catalog.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Curated {len(ENTITIES)} entries across {len(KINDS)} modules → {output}")
