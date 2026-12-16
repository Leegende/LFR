#!/usr/bin/env python3
"""Qualitätstor für LFR-Fokusbäume: Referenzen, Syntax, Layout, Loc, Balance und 'nicht Durchschnitt'.

  python lint.py --tag POL                      # Baum im Mod
  python lint.py --tag POL --stage <ordner>     # Staging-Ordner (aus build.py --stage) über den Mod gelegt
  python lint.py --tag HUN --profile bffu       # Balance-Vergleich mit anderem Profil
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent
ASSETS = SCRIPTS.parent / "assets"
sys.path.insert(0, str(SCRIPTS))

from balance import average_run, fmt_run, per_year  # noqa: E402
from effects import effects  # noqa: E402
from hoi4parse import MOD_ROOT, VANILLA, get, getall, load_loc, load_trees, parse_file, to_num, trees_for_tag, values, walk  # noqa: E402
from layout import check_layout, edges, shape_metrics  # noqa: E402

sys.path.insert(0, str(MOD_ROOT / ".agents" / "scripts"))
from lfr_quick_check import check_braces, check_loc_file, collect_vocab  # noqa: E402
from sprites import declared, effective_sprites  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DOCS = VANILLA / "documentation"
CONTROL = {"if", "else_if", "else", "hidden_effect", "effect_tooltip", "random", "random_list", "while_loop_effect",
           "for_loop_effect", "for_each_scope_loop", "for_each_loop"}
LOGIC = {"and", "or", "not", "if", "else", "else_if", "hidden_trigger", "custom_trigger_tooltip", "calc_true_if",
         "count_triggers", "count_in_collection", "all_in_collection", "any_in_collection"}
META = {"log", "name", "desc", "tooltip", "modifier", "chance", "weight", "break", "tooltip_only", "picture", "amount",
        "prioritize", "value", "compare", "targets", "target", "hidden"}
SCOPE_RE = re.compile(
    r"^(?:\d+|[A-Z][A-Z0-9]{2}|(?:ROOT|FROM|PREV|THIS)(?:\.\w+)*|OWNER|CONTROLLER|owner|controller|capital_scope|overlord|"
    r"faction_leader|every_\w+|random_\w+|all_\w+|any_\w+|var:.+|event_target:.+|global_event_target:.+|mio:.+|sp:.+|character:.+)$")
PARAM_TRIGGERS = {"any_province_building_level"}  # sehen wie Iteratoren aus, sind aber Parameter-Trigger
FILLER = {"add_political_power","add_stability", "add_war_support", "add_command_power", "army_experience",
          "navy_experience", "air_experience", "add_manpower"}
QUIET = {"country_event", "news_event", "custom_effect_tooltip", "set_country_flag", "show_ideas_tooltip",
         "mark_focus_tree_layout_dirty", "set_global_flag", "clr_country_flag", "add_ai_strategy"}
SPECIAL = {
    "unlock_decision_category_tooltip": "Decisions", "unlock_decision_tooltip": "Decisions", "activate_decision": "Decisions",
    "activate_mission": "Mission", "create_unit": "Einheit", "add_equipment_to_stockpile": "Material", "add_tech_bonus": "Forschung",
    "add_research_slot": "Forschungsslot", "add_doctrine_cost_reduction": "Doktrin", "add_mastery": "Doktrin",
    "set_technology": "Technologie", "recruit_character": "Person", "promote_character": "Person", "add_country_leader_trait": "Person",
    "add_advisor_role": "Person", "add_state_claim": "Anspruch", "add_state_core": "Kern", "create_wargoal": "Kriegsziel",
    "declare_war_on": "Krieg", "news_event": "Weltnachricht", "add_dynamic_modifier": "Systemwert", "add_to_variable": "Systemwert",
    "add_power_balance_value": "Machtwaage", "add_project_progress": "Spezialprojekt", "add_breakthrough_points": "Spezialprojekt",
    "build_railway": "Bahn", "add_offsite_building": "Offsite", "add_resource": "Ressource", "swap_ideas": "Ideenausbau",
    "add_timed_idea": "Zeitidee", "give_guarantee": "Diplomatie", "add_opinion_modifier": "Diplomatie",
    "add_to_faction": "Diplomatie", "create_faction": "Diplomatie", "puppet": "Diplomatie", "transfer_state": "Land",
    "set_politics": "Regierung", "add_mio_funds": "MIO", "add_mio_size": "MIO",
}


class Report:
    def __init__(self):
        self.errors: list = []
        self.warnings: list = []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def doc_names(filename: str) -> set:
    p = DOCS / filename
    if not p.exists():
        return set()
    text = p.read_text(encoding="utf-8", errors="replace")
    return set(re.findall(r"^## ([A-Za-z_0-9]+)\s*$", text, re.M))


class Index:
    """Alle IDs, gegen die Referenzen geprüft werden (Mod + optional Staging)."""

    def __init__(self, roots: list):
        self.roots = roots
        self.effects = doc_names("effects_documentation.md")
        self.triggers = doc_names("triggers_documentation.md")
        self.ideas, self.events, self.decisions, self.categories = set(), set(), set(), set()
        self.scripted_effects, self.scripted_triggers, self.dynmods = set(), set(), set()
        self.techs, self.tech_cats, self.equipment, self.characters = set(), set(), set(), set()
        self.states, self.tags, self.opinions, self.bops = set(), set(), set(), set()
        self.buildings, self.ideologies, self.resources = set(), set(), set()
        self.sub_units = set()
        for r in roots:
            self.scan(r)
        self.triggers |= self.buildings  # 'infrastructure > 3' ist ein gültiger State-Trigger
        for r in roots:
            for f in self.files(r, "common/characters"):
                self.ideas |= {v for _, k, _, v, _ in walk(parse_file(str(f))) if k == "idea_token" and isinstance(v, str)}
        _, _, _, equip, vocab = collect_vocab()
        self.equipment |= equip
        self.modifiers = vocab | doc_names("modifiers_documentation.md")
        for b in self.buildings:
            self.modifiers.add(f"production_speed_{b}_factor")
        for i in self.ideologies:
            self.modifiers |= {f"{i}_drift", f"{i}_acceptance"}
        for res in self.resources:
            self.modifiers |= {f"country_resource_{res}", f"resource_export_multiplier_{res}", f"temporary_{res}"}
        self.loc = load_loc(VANILLA)
        for r in roots:
            self.loc.update(load_loc(r))

    @staticmethod
    def files(root: pathlib.Path, sub: str):
        d = root / sub
        return sorted(d.rglob("*.txt")) if d.is_dir() else []

    def scan(self, root: pathlib.Path):
        def top(sub):
            for f in self.files(root, sub):
                for k, _, v, _ in parse_file(str(f)):
                    if k and isinstance(v, list):
                        yield k, v

        for k, v in top("common/ideas"):
            if k == "ideas":
                for _, _, cat, _ in v:
                    if isinstance(cat, list):
                        self.ideas |= {ik for ik, _, iv, _ in cat if ik and isinstance(iv, list)}
        for k, v in top("events"):
            eid = get(v, "id")
            if k.endswith("_event") and isinstance(eid, str):
                self.events.add(eid)
        for f in self.files(root, "common/decisions"):
            is_cat = "categories" in f.parts
            for k, _, v, _ in parse_file(str(f)):
                if not (k and isinstance(v, list)):
                    continue
                if is_cat:
                    self.categories.add(k)
                else:
                    self.categories.add(k)
                    self.decisions |= {dk for dk, _, dv, _ in v if dk and isinstance(dv, list)}
        self.scripted_effects |= {k for k, _ in top("common/scripted_effects")}
        self.scripted_triggers |= {k for k, _ in top("common/scripted_triggers")}
        self.dynmods |= {k for k, _ in top("common/dynamic_modifiers")}
        for k, v in top("common/technologies"):
            if k == "technologies":
                self.techs |= {tk for tk, _, tv, _ in v if tk and isinstance(tv, list)}
        for k, v in top("common/technology_tags"):
            if k in ("technology_categories", "technology_folders"):
                self.tech_cats |= set(values(v)) | {ck for ck, _, _, _ in v if ck}
        for k, v in top("common/units"):
            if k == "sub_units":
                self.sub_units |= {sk for sk, _, sv, _ in v if sk and isinstance(sv, list)}
        for k, v in top("common/units/equipment"):
            if k == "equipments":
                self.equipment |= {ek for ek, _, ev, _ in v if ek and isinstance(ev, list)}
        for k, v in top("common/characters"):
            if k == "characters":
                self.characters |= {ck for ck, _, cv, _ in v if ck}
        for f in self.files(root, "history/states"):
            for k, _, v, _ in parse_file(str(f)):
                if k == "state" and isinstance(v, list):
                    self.states.add(str(get(v, "id", "")))
        for f in self.files(root, "common/country_tags"):
            self.tags |= set(re.findall(r"^([A-Z][A-Z0-9]{2})\s*=", f.read_text(encoding="utf-8-sig", errors="replace"), re.M))
        for k, v in top("common/opinion_modifiers"):
            if k == "opinion_modifiers":
                self.opinions |= {ok for ok, _, _, _ in v if ok}
        self.bops |= {k for k, v in top("common/bop") if get(v, "initial_value") is not None}
        for k, v in top("common/buildings"):
            if k == "buildings":
                self.buildings |= {bk for bk, _, bv, _ in v if bk and isinstance(bv, list)}
        for k, v in top("common/ideologies"):
            if k == "ideologies":
                self.ideologies |= {ik for ik, _, iv, _ in v if ik}
        for k, v in top("common/resources"):
            if k == "resources":
                self.resources |= {rk for rk, _, _, _ in v if rk}


class Checker:
    def __init__(self, ix: Index, rep: Report, focus_ids: set):
        self.ix, self.rep, self.focus_ids = ix, rep, focus_ids

    def is_scope(self, key: str) -> bool:
        if SCOPE_RE.match(key):
            if key.isdigit() and key not in self.ix.states:
                self.rep.err(f"Unbekannter State {key}")
            return True
        return key in self.ix.characters

    def ref(self, where, kind, pool, val):
        if kind == "State" and isinstance(val, str) and SCOPE_RE.match(val) and not val.isdigit():
            return  # PREV, ROOT, capital_scope … sind Scopes, keine State-Nummern
        if isinstance(val, str) and not val.startswith(("var:", "event_target:")) and val not in pool:
            self.rep.err(f"{where}: {kind} '{val}' existiert nicht")

    def loc_key(self, where, key):
        if isinstance(key, str) and key not in self.ix.loc and " " not in key:
            self.rep.err(f"{where}: Loc-Key '{key}' fehlt")

    # -------------------------------------------------------- Effekte
    def walk_effects(self, block, where):
        for k, _, v, _ in block:
            if k is None:
                continue
            kl = k.lower()
            if kl in ("limit", "trigger"):
                if isinstance(v, list):
                    self.walk_triggers(v, where)
                continue
            if kl in CONTROL:
                if isinstance(v, list):
                    self.walk_effects(v, where)
                continue
            if kl in META:
                continue
            if isinstance(v, list) and self.is_scope(k):
                self.walk_effects(v, where)
                continue
            if k in self.ix.scripted_effects:
                continue
            if k not in self.ix.effects:
                self.rep.err(f"{where}: unbekannter Effekt '{k}'")
                continue
            self.effect_params(k, v, where)

    def effect_params(self, k, v, where):
        ix = self.ix
        one = v if isinstance(v, str) else None
        blk = v if isinstance(v, list) else []
        if k in ("country_event", "news_event", "state_event", "unit_leader_event", "operative_leader_event"):
            self.ref(where, "Event", ix.events, one or get(blk, "id"))
        elif k in ("add_ideas", "remove_ideas"):
            for i in ([one] if one else values(blk)):
                self.ref(where, "Idee", ix.ideas, i)
        elif k == "show_ideas_tooltip":
            self.ref(where, "Idee", ix.ideas, one)
        elif k == "add_timed_idea":
            self.ref(where, "Idee", ix.ideas, get(blk, "idea"))
            days = get(blk, "days")
        elif k == "swap_ideas":
            self.ref(where, "Idee", ix.ideas, get(blk, "add_idea"))
            self.ref(where, "Idee", ix.ideas, get(blk, "remove_idea"))
        elif k in ("unlock_decision_tooltip", "activate_decision"):
            self.ref(where, "Decision", ix.decisions, one or get(blk, "decision"))
        elif k == "activate_mission":
            self.ref(where, "Mission", ix.decisions, one)
        elif k == "unlock_decision_category_tooltip":
            self.ref(where, "Decision-Kategorie", ix.categories, one)
        elif k in ("complete_national_focus", "uncomplete_national_focus", "unlock_national_focus"):
            self.ref(where, "Fokus", self.focus_ids, one or get(blk, "focus"))
        elif k == "add_tech_bonus":
            for c in getall(blk, "category"):
                self.ref(where, "Tech-Kategorie", ix.tech_cats, c)
            for t in getall(blk, "technology"):
                self.ref(where, "Technologie", ix.techs, t)
            if not (getall(blk, "category") or getall(blk, "technology")):
                self.rep.err(f"{where}: add_tech_bonus ohne category/technology")
        elif k == "set_technology":
            for tk, _, _, _ in blk:
                if tk and tk not in ("popup",):
                    self.ref(where, "Technologie", ix.techs, tk)
        elif k == "add_equipment_to_stockpile":
            self.ref(where, "Ausrüstung", ix.equipment, get(blk, "type"))
        elif k in ("add_dynamic_modifier", "remove_dynamic_modifier"):
            self.ref(where, "Dynamic Modifier", ix.dynmods, get(blk, "modifier"))
        elif k in ("promote_character", "recruit_character", "retire_character"):
            self.ref(where, "Charakter", ix.characters, one or get(blk, "character"))
        elif k in ("create_wargoal", "declare_war_on"):
            self.ref(where, "Land", ix.tags | {"ROOT", "FROM", "PREV", "THIS"}, get(blk, "target"))
        elif k in ("add_power_balance_value", "add_power_balance_modifier", "set_power_balance", "remove_power_balance"):
            self.ref(where, "Machtwaage", ix.bops, get(blk, "id"))
        elif k in ("add_opinion_modifier", "reverse_add_opinion_modifier"):
            self.ref(where, "Opinion-Modifier", ix.opinions, get(blk, "modifier"))
        elif k == "custom_effect_tooltip":
            self.loc_key(where, one or get(blk, "localization_key"))

    # -------------------------------------------------------- Trigger
    def walk_triggers(self, block, where):
        for k, _, v, _ in block:
            if k is None:
                continue
            kl = k.lower()
            if kl in LOGIC or kl == "limit":
                if isinstance(v, list):
                    self.walk_triggers(v, where)
                continue
            if kl in ("tooltip", "count", "amount"):
                if kl == "tooltip":
                    self.loc_key(where, v if isinstance(v, str) else None)
                continue
            if k in PARAM_TRIGGERS:
                continue
            if isinstance(v, list) and self.is_scope(k):
                self.walk_triggers(v, where)
                continue
            if k in self.ix.scripted_triggers:
                continue
            if k not in self.ix.triggers:
                self.rep.err(f"{where}: unbekannter Trigger '{k}'")
                continue
            if k == "has_completed_focus":
                self.ref(where, "Fokus", self.focus_ids, v)
            elif k == "has_idea":
                self.ref(where, "Idee", self.ix.ideas, v)
            elif k == "has_tech":
                self.ref(where, "Technologie", self.ix.techs, v)
            elif k in ("controls_state", "has_full_control_of_state", "owns_state"):
                self.ref(where, "State", self.ix.states, v)
            elif k in ("country_exists", "has_war_with", "has_defensive_war_with", "is_neighbor_of") and isinstance(v, str) and re.fullmatch(r"[A-Z][A-Z0-9]{2}", v):
                self.ref(where, "Land", self.ix.tags, v)


# ------------------------------------------------------------ Qualität
def signature(reward_effects) -> tuple:
    out = []
    for name, val in reward_effects:
        if name in QUIET:
            continue
        if name == "add_building_construction" and isinstance(val, list):
            out.append(f"bau:{get(val, 'type')}")
        elif name == "add_tech_bonus" and isinstance(val, list):
            out.append("tech:" + ",".join(getall(val, "category") + getall(val, "technology")))
        else:
            out.append(name)
    return tuple(sorted(out))


def quality(tree, idx: Index, rep: Report, q: dict):
    fs = tree.focuses
    n = len(fs)
    sigs, filler, factory, special, icons = collections.Counter(), [], {}, set(), collections.Counter()
    words, long_titles = collections.Counter(), []
    reactive = 0
    for f in fs.values():
        eff = effects(f.reward)
        names = {e for e, _ in eff}
        loud = [(e, v) for e, v in eff if e not in QUIET]
        sig = signature(eff)
        if sig:
            sigs[sig] += 1
        if loud and all(e in FILLER for e, _ in loud):
            filler.append(f.id)
        factory[f.id] = any(e == "add_building_construction" and get(v, "type") in ("arms_factory", "industrial_complex", "dockyard")
                            for e, v in eff if isinstance(v, list))
        special |= {SPECIAL[e] for e in names if e in SPECIAL}
        icon = f.one("icon")
        if isinstance(icon, str):
            icons[icon] += 1
        title = idx.loc.get(f.id, "")
        if len(re.sub(r"§.|£\w+", "", title)) > q["max_titel_laenge"]:
            long_titles.append(f.id)
        words.update(set(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ']+", title)))
        if f.one("bypass") not in (None, []) or f.one("available") not in (None, []):
            reactive += 1
    mutex_pairs = sum(len(f.mutex) for f in fs.values()) // 2
    if n >= 40:
        # Was einen LFR-Baum von einem generischen unterscheidet (gemessen am GER-Baum)
        rewards = [{e for e, _ in effects(f.reward)} for f in fs.values()]
        styled = sum(1 for f in fs.values() if f.one("text_icon")) / n
        if styled < q["min_anteil_stil"]:
            rep.warn(f"Nur {styled:.0%} der Fokusse mit Farb-Stil (LFR färbt jeden Ast: %styles)")
        growing = sum(1 for r in rewards if "add_to_variable" in r) / n
        if growing < q["min_anteil_geist"]:
            rep.warn(f"Nur {growing:.0%} der Fokusse bauen Nationalgeister aus (%spirit + ^geist), Ziel ≥ {q['min_anteil_geist']:.0%}")
        roles = {"recruit_character", "add_country_leader_role", "promote_character", "add_corps_commander_role", "add_field_marshal_role"}
        people = sum(1 for f in fs.values() if any(  # LFR schaltet meist per Flag frei (POL: <figur>_unlocked)
            k in roles or (k == "set_country_flag" and str(v).endswith("_unlocked")) for _, k, _, v, _ in walk(f.reward)))
        if people < n * q["min_rekruten_je_100"] / 100:
            rep.warn(f"Nur {people} Fokusse bringen Berater, Generäle oder Führer (Ziel ≥ {round(n * q['min_rekruten_je_100'] / 100)})")

    def chain(fid, seen=()):
        if not factory.get(fid) or fid in seen:
            return 0
        best = 0
        for p in fs[fid].parents:
            if p in fs:
                best = max(best, chain(p, seen + (fid,)))
        return 1 + best

    longest = max((chain(i) for i in fs), default=0)
    if n and len(filler) / n > q["max_filler_anteil"]:
        rep.warn(f"Füll-Belohnungen (nur PP/Stab/XP/Manpower): {len(filler)}/{n} = {len(filler) / n:.0%} (Ziel ≤ {q['max_filler_anteil']:.0%}), z.B. {filler[:5]}")
    for sig, c in sigs.most_common(5):
        if c > max(4, q["max_gleiche_belohnung_anteil"] * n):
            rep.warn(f"Gleiche Belohnung {c}× : {', '.join(sig)[:120]}")
    if longest > q["max_fabrik_kette"]:
        rep.warn(f"Fabrik-Kette: {longest} Fabrik-Belohnungen hintereinander (Ziel ≤ {q['max_fabrik_kette']})")
    if n and reactive / n < q["min_anteil_bypass_oder_available"]:
        rep.warn(f"Nur {reactive / n:.0%} der Fokusse reagieren auf die Welt (bypass/available, Ziel ≥ {q['min_anteil_bypass_oder_available']:.0%})")
    if mutex_pairs < q["min_mutex_paare"]:
        rep.warn(f"Nur {mutex_pairs} Entscheidungen (mutually_exclusive)")
    if n >= 40 and len(special) < q["min_besondere_belohnungsarten"]:
        rep.warn(f"Wenig Abwechslung: {len(special)} besondere Belohnungsarten (Ziel ≥ {q['min_besondere_belohnungsarten']}): {', '.join(sorted(special))}")
    for icon, c in icons.most_common(3):
        if c > q["max_icon_wiederholung"]:
            rep.warn(f"Icon {icon} {c}× verwendet")
    if long_titles:
        rep.warn(f"{len(long_titles)} Titel länger als {q['max_titel_laenge']} Zeichen, z.B. {long_titles[:3]}")
    flos = {w: words[w] for w in q["floskelwoerter"] if words[w] > 1}
    share = sum(1 for f in fs.values() if set(re.findall(r"[a-z]+", idx.loc.get(f.id, "").lower())) & set(q["floskelwoerter"])) / max(1, n)
    if share > q["max_anteil_floskelwoerter"]:
        top = ", ".join(f"{w}×{c}" for w, c in sorted(flos.items(), key=lambda x: -x[1])[:8])
        rep.warn(f"Floskel-Titel: {share:.0%} enthalten Allerweltswörter ({top}) — Ziel ≤ {q['max_anteil_floskelwoerter']:.0%}")
    forks = [f for f in fs.values() if f.mutex]
    if forks and not any(isinstance(f.one("ai_will_do"), list) and any(k == "modifier" for k, _, _, _ in f.one("ai_will_do")) for f in forks):
        rep.warn("Keine KI-Modifier an den Weichen: ai_will_do sollte bei Entscheidungen auf Lage reagieren")
    costs = collections.Counter(f.cost for f in fs.values())
    if n > 20 and len(costs) < 3:
        rep.warn(f"Eintöniger Rhythmus: nur Dauern {sorted(costs)}")
    return {"filler": len(filler), "special": sorted(special), "reactive": reactive, "mutex": mutex_pairs,
            "signatures": len(sigs), "factory_chain": longest}


def conventions(tree, idx: Index, rep: Report):
    for f in tree.focuses.values():
        r = f.reward
        if not r:
            rep.err(f"{f.id}: kein completion_reward")
            continue
        keys = [k for k, _, _, _ in r if k]
        if any(k.endswith("_event") for k in keys) and not (keys[0].endswith("_event") or keys[0] == "hidden_effect"):
            rep.warn(f"{f.id}: Events gehören an den Anfang von completion_reward")
        for k, _, _, _ in r:
            if k in ("add_ideas", "add_timed_idea"):
                rep.warn(f"{f.id}: sichtbares {k} — LFR-Konvention: show_ideas_tooltip + hidden_effect (build.py: +idea / +timed)")
                break
        names = {e for e, _ in effects(r)}
        if names & {"declare_war_on", "create_wargoal"} and f.one("will_lead_to_war_with") is None:
            rep.warn(f"{f.id}: Kriegs-Effekt ohne will_lead_to_war_with")
        if f.one("ai_will_do") is None:
            rep.warn(f"{f.id}: ai_will_do fehlt")
        if f.one("search_filters") is None:
            rep.warn(f"{f.id}: search_filters fehlen")


def check_loc_coverage(tree, idx: Index, rep: Report, sprites: dict):
    for f in tree.focuses.values():
        if f.id not in idx.loc:
            rep.err(f"Loc fehlt: {f.id}")
        for key in (f"{f.id}_desc",):
            if key in idx.loc and idx.loc[key].strip():
                rep.err(f"Verbotener Flavor-Key {key} (LFR: keine *_desc)")
        icons = []
        for k, _, v, _ in f.block:
            if k == "icon":
                icons += [v] if isinstance(v, str) else [kk for kk, _, _, _ in v if kk]
        for ic in icons:
            if ic not in sprites and f"GFX_{ic}" not in sprites:
                rep.err(f"{f.id}: Icon-Sprite '{ic}' existiert nicht")


def check_new_content(stage: pathlib.Path | None, files: list, idx: Index, rep: Report, sprites: dict):
    """Syntax, BOM, Modifier, Sprites, Divisionsvorlagen und Ideen-/Event-Loc für neue/geänderte Dateien."""
    templates, used = set(), []
    for p in files:
        if p.suffix == ".txt":
            for path, k, _, v, _ in walk(parse_file(str(p))):
                if k == "division_template" and isinstance(v, list):
                    templates.add(str(get(v, "name", "")).strip('"'))
                    for part, _, units, _ in v:
                        if part in ("regiments", "support") and isinstance(units, list):
                            for uk, _, _, _ in units:
                                if uk and uk not in idx.sub_units:
                                    rep.err(f"{p.name}: Bataillon '{uk}' existiert nicht (division_template)")
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            used += [(p.name, n) for n in re.findall(r'division_template\s*=\s*\\"([^"\\]+)\\"', text)]
    for fname, name in used:
        if name not in templates:
            rep.warn(f"{fname}: create_unit nutzt Vorlage '{name}', die hier nirgends definiert wird")
    for p in files:
        if p.suffix == ".txt":
            msg = check_braces(p)
            if msg:
                rep.err(f"{p.name}: {msg}")
        elif p.suffix == ".yml":
            for msg in check_loc_file(p):
                rep.err(f"{p.name}: {msg}")
        rel = p.as_posix()
        if "/common/ideas/" in rel or "/common/dynamic_modifiers/" in rel:
            for path, k, _, v, _ in walk(parse_file(str(p))):
                if not path or not k or isinstance(v, list):
                    continue
                if path[-1] == "modifier" and k not in idx.modifiers:
                    rep.warn(f"{p.name}: Modifier '{k}' unbekannt (lfr_quick_check --check-mod prüfen)")
        if "/common/ideas/" in rel:
            for _, k, _, v, _ in walk(parse_file(str(p))):
                if k == "picture" and isinstance(v, str) and f"GFX_idea_{v}" not in sprites and v not in sprites:
                    rep.err(f"{p.name}: Ideen-Bild '{v}' (GFX_idea_{v}) existiert nicht")
        if "/common/ideas/" in rel:
            for k, _, v, _ in parse_file(str(p)):
                if k == "ideas":
                    for _, _, cat, _ in v:
                        for ik, _, iv, _ in cat if isinstance(cat, list) else []:
                            if ik and isinstance(iv, list) and ik not in idx.loc:
                                rep.err(f"Loc fehlt: Idee {ik}")
        if "/events/" in rel:
            for k, _, v, _ in parse_file(str(p)):
                if k and k.endswith("_event") and isinstance(v, list):
                    for key in [get(v, "title"), get(v, "desc")] + [get(o, "name") for o in getall(v, "option") if isinstance(o, list)]:
                        if isinstance(key, str) and key not in idx.loc:
                            rep.err(f"Loc fehlt: {key}")


def stage_files(stage: pathlib.Path) -> list:
    return [p for p in stage.rglob("*") if p.is_file()]


def find_tree(tag: str, stage: pathlib.Path | None):
    if stage:
        hits = trees_for_tag(load_trees(stage), tag)
        if hits:
            return hits[0]
    hits = trees_for_tag(load_trees(MOD_ROOT), tag)
    if not hits:
        sys.exit(f"Kein Fokusbaum für {tag} gefunden")
    return hits[0]


def all_focus_ids(stage, tree_file: pathlib.Path):
    """(alle IDs für Referenzen, IDs in anderen Dateien für Duplikatsprüfung)."""
    ids, other = set(), collections.defaultdict(list)
    roots = [MOD_ROOT] + ([stage] if stage else [])
    rel_tree = None
    for r in roots:
        try:
            rel_tree = tree_file.resolve().relative_to(r.resolve())
        except ValueError:
            continue
    seen_rel = set()
    for r in reversed(roots):
        nf = r / "common" / "national_focus"
        for f in sorted(nf.glob("*.txt")) if nf.is_dir() else []:
            rel = f.relative_to(r)
            if rel in seen_rel:
                continue
            seen_rel.add(rel)
            for k, _, v, _ in walk_top(parse_file(str(f))):
                if isinstance(v, list):
                    fid = get(v, "id")
                    if isinstance(fid, str):
                        ids.add(fid)
                        if rel != rel_tree:
                            other[fid].append(rel.name)
    return ids, other


def walk_top(data):
    for k, op, v, ln in data:
        if k == "focus_tree" and isinstance(v, list):
            for item in v:
                if item[0] in ("focus", "shared_focus") and isinstance(item[2], list):
                    yield item
        elif k in ("shared_focus", "joint_focus", "focus"):
            yield k, op, v, ln


def grouped(items: list) -> list:
    """'fokus: Meldung' ab 4 gleichen Meldungen zu einer Zeile bündeln."""
    buckets: dict = {}
    order = []
    for m in dict.fromkeys(items):
        head, sep, tail = m.partition(": ")
        key = tail if sep and re.fullmatch(r"[A-Za-z0-9_.]+", head) else m
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        buckets[key].append(head if key != m else None)
    out = []
    for key in order:
        heads = [h for h in buckets[key] if h]
        if len(heads) > 3:
            out.append(f"{key} — {len(heads)}× (z.B. {', '.join(heads[:4])})")
        elif heads:
            out += [f"{h}: {key}" for h in heads]
        else:
            out.append(key)
    return out


def researchable(tag: str):
    """Technologien und Kategorien in den Forschungsordnern, die das Land sehen kann."""
    open_folders = set()
    for p in (MOD_ROOT / "common" / "technology_tags").glob("*.txt"):
        for block in getall(parse_file(str(p)), "technology_folders"):
            for name, _, body, _ in block:
                avail = get(body, "available") if isinstance(body, list) else None
                if avail is None or any(k in ("tag", "original_tag") and v == tag for _, k, _, v, _ in walk(avail)):
                    open_folders.add(name)
    techs, cats = set(), set()
    for p in (MOD_ROOT / "common" / "technologies").glob("*.txt"):
        for block in getall(parse_file(str(p)), "technologies"):
            for name, _, body, _ in block:
                if isinstance(body, list) and any(get(f, "name") in open_folders for f in getall(body, "folder")):
                    techs.add(name)
                    for c in getall(body, "categories"):
                        cats.update(values(c))
    return techs, cats


def check_lfr_rules(blocks: list, tag: str, rep: Report):
    """LFR-Regeln, an denen Belohnungen im Spiel scheitern. blocks = [(Ort, Block)]"""
    open_research = None
    for where, block in blocks:
        for _, k, _, v, _ in walk(block):
            if k == "recruit_character":
                rep.err(f"{where}: recruit_character zur Laufzeit wirft in LFR Fehler – in history/countries rekrutieren, per Flag freischalten")
            elif k == "create_equipment_variant" and isinstance(v, list):
                kind = str(get(v, "type") or "")
                if "chassis" in kind and get(v, "allow_without_tech") != "yes":
                    rep.err(f"{where}: Panzer-Design auf '{kind}' ohne allow_without_tech = yes (AGENTS.md)")
            elif k == "set_technology" and isinstance(v, list):
                for tech in (t[0] for t in v if t[0] and t[0].endswith("chassis_technology")):
                    rep.err(f"{where}: set_technology auf '{tech}' öffnet das Chassis für eigene Designs – stattdessen Design vergeben (AGENTS.md)")
            elif k == "add_tech_bonus" and isinstance(v, list) and re.fullmatch("[A-Z]{3}", tag):
                open_research = open_research or researchable(tag)
                for key, _, val, _ in v:
                    if (key == "category" and val not in open_research[1]) or (key == "technology" and val not in open_research[0]):
                        rep.err(f"{where}: Forschungsbonus auf '{val}' ist wirkungslos – {tag} kann dort nichts erforschen")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--stage", type=pathlib.Path, help="Staging-Ordner aus build.py --stage")
    ap.add_argument("--profile", default="lfr", help="Balance-Profil: lfr, bffu, ffu, oak")
    ap.add_argument("--max", type=int, default=30, help="max. ausgegebene Meldungen je Art")
    args = ap.parse_args()
    tag = args.tag.upper()
    stage = args.stage.resolve() if args.stage else None

    rep = Report()
    tree = find_tree(tag, stage)
    idx = Index([MOD_ROOT] + ([stage] if stage else []))
    tree_file = pathlib.Path(tree.file)
    focus_ids, other = all_focus_ids(stage, tree_file)
    checker = Checker(idx, rep, focus_ids)

    ids_in_file = [get(v, "id") for _, _, v, _ in walk_top(parse_file(str(tree_file))) if isinstance(v, list)]
    for fid, c in collections.Counter(ids_in_file).items():
        if c > 1:
            rep.err(f"Fokus-ID doppelt in der Datei: {fid}")
    for fid in tree.focuses:
        if fid in other:
            rep.err(f"Fokus-ID {fid} existiert auch in {other[fid]}")

    layout = check_layout(tree.focuses)
    for e in layout["errors"]:
        rep.err("Layout: " + e)
    for w in layout["warnings"]:
        rep.warn("Layout: " + w)
    for f in tree.focuses.values():
        for p in f.parents + f.mutex + ([f.rel] if f.rel else []):
            if p not in tree.focuses:
                rep.err(f"{f.id}: Verweis auf unbekannten Fokus '{p}'")
        checker.walk_effects(f.reward, f.id)
        for key in ("available", "bypass", "allow_branch", "cancel"):
            blk = f.one(key)
            if isinstance(blk, list):
                checker.walk_triggers(blk, f"{f.id}.{key}")
        sel = f.one("select_effect")
        if isinstance(sel, list):
            checker.walk_effects(sel, f.id)

    tag = tree_file.stem.split("_")[-1]
    sprites = effective_sprites(tag) | set(declared(MOD_ROOT)) | (set(declared(stage)) if stage else set())
    check_loc_coverage(tree, idx, rep, sprites)
    conventions(tree, idx, rep)
    new_files = stage_files(stage) if stage else [tree_file]
    for p in new_files:
        if p.suffix == ".txt" and ("/events/" in p.as_posix() or "/common/decisions/" in p.as_posix() or "/common/scripted_effects/" in p.as_posix()):
            data = parse_file(str(p))
            for path, k, _, v, _ in walk(data):
                if k in ("complete_effect", "remove_effect", "immediate", "option", "timeout_effect") and isinstance(v, list) and k != "option":
                    checker.walk_effects(v, f"{p.name}:{k}")
                if k == "option" and isinstance(v, list):
                    checker.walk_effects([t for t in v if t[0] not in ("name", "ai_chance", "trigger", "original_recipient_only")], f"{p.name}:option")
    check_new_content(stage, new_files, idx, rep, sprites)
    blocks = [(f.id, f.reward) for f in tree.focuses.values()]
    blocks += [(f.id, f.one("select_effect")) for f in tree.focuses.values() if isinstance(f.one("select_effect"), list)]
    for p in new_files:
        if p.suffix == ".txt" and not any(x in p.as_posix() for x in ("/history/", "/national_focus/")):
            blocks.append((p.name, parse_file(str(p))))
    check_lfr_rules(blocks, tag, rep)

    targets = json.loads((ASSETS / "targets.json").read_text(encoding="utf-8"))
    q = targets["qualitaet"]
    metrics = quality(tree, idx, rep, q)
    shape = shape_metrics(tree.focuses)

    dice = json.loads((ASSETS / "dice.json").read_text(encoding="utf-8"))
    role = dice["laender"].get(tag, {}).get("rolle", "klein")
    prof = targets["profile"].get(args.profile)
    run = average_run(tree.focuses, 1)
    year = per_year(run)
    balance_lines = []
    if prof and len(tree.focuses) >= 30:
        goal = prof["major" if role == "major" else "minor"]
        lo, hi = targets["toleranz"]
        for k, g in goal.items():
            have = year.get(k, 0)
            if g and not lo * g <= have <= hi * g:
                fmt = "{:+.0%}" if k in ("add_stability", "add_war_support") else "{:.1f}"
                balance_lines.append(f"{k.replace('build:', '').replace('add_', '')}: {fmt.format(have)} statt ~{fmt.format(g)}")
        if balance_lines:
            rep.warn(f"Balance ({args.profile}/{role}) je Fokusjahr außerhalb der Toleranz: " + "; ".join(balance_lines))

    n = len(tree.focuses)
    density = n / max(1, shape["width"] * shape["height"])
    if n >= 40 and density < q["min_dichte"]:
        rep.warn(f"Baum wirkt leer: {density:.0%} des Rasters belegt (Ziel ≥ {q['min_dichte']:.0%}; 'compact: 3' in %tree, Äste verlängern)")
    if args.profile == "lfr" and n < q["min_fokusse_lfr"]:
        rep.warn(f"{n} Fokusse: LFR-Länderbäume haben {q['min_fokusse_lfr']}–260 (nur auf ausdrücklichen Wunsch kleiner)")
    print(f"== {tree.id} ({pathlib.Path(tree.file).name}) · {n} Fokusse · Rolle {role}")
    print(f"Form: Breite {shape['width']} · Höhe {shape['height']} · Symmetrie {shape['symmetry']:.0%} · max Reihe {shape['max_row']} · Kreuzungen {layout['crossings']}")
    print(f"Ein Durchlauf (Ø): {fmt_run(run)}")
    print(f"Abwechslung: {metrics['signatures']} verschiedene Belohnungen · {len(metrics['special'])} besondere Arten · "
          f"{metrics['reactive']} reaktive Fokusse · {metrics['mutex']} Weichen · Fabrik-Kette {metrics['factory_chain']}")
    print(f"\n{len(rep.errors)} FEHLER, {len(rep.warnings)} Warnungen")
    for kind, items in (("FEHLER", rep.errors), ("Warnung", rep.warnings)):
        shown = grouped(items)
        for m in shown[: args.max]:
            print(f"  [{kind}] {m}")
        if len(shown) > args.max:
            print(f"  … {len(shown) - args.max} weitere {kind}-Arten")
    sys.exit(1 if rep.errors else 0)


if __name__ == "__main__":
    main()
