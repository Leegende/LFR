"""Kurzschreibweisen für Belohnungen in build.py: ausbaubare Nationalgeister, Gebäude, Tech-Boni,
Ausrüstung, Truppen und die Machtbalance.

  ^army org=0.03 planning=0.05     Geist %spirit army: Variablen erhöhen (mit Tooltips)
  *arms 40 2                       Staat 40: +2 Slots, +2 Rüstungsfabriken (nur wenn eigen); *slots 40 2: nur Bauplätze
  !artillery "Starachowice 75s"    Tech-Bonus (Kategorie "Name" [bonus=1.0] [uses=1])
  $infantry_weapon_1_equipment 500 ins Lager
  &cav 2            &cav 2 exile   Einheit %unit cav (Vorlage + Aufstellung; exile: beim Gastland)
  /L 0.1   /R 0.1                  Machtbalance nach links / rechts
"""

from __future__ import annotations

import functools
import re
import shlex

from hoi4parse import VANILLA, load_loc

BUILDS = {  # kurz: (Gebäude, teilt Slots)
    "civ": ("industrial_complex", True), "arms": ("arms_factory", True), "refinery": ("synthetic_refinery", False), "steel": ("steel_refinery", False),
    "fuel": ("fuel_silo", True), "infra": ("infrastructure", False), "air": ("air_base", False),
    "aa": ("anti_air_building", False), "radar": ("radar_station", False), "fort": ("bunker", False),
    "coast": ("coastal_bunker", False),
}
PREFIXES = ("^", "*", "!", "$", "&", "/")


@functools.lru_cache(maxsize=1)
def vanilla_loc() -> dict:
    return load_loc(VANILLA)


def is_shorthand(s: str) -> bool:
    if not s.startswith(PREFIXES):
        return False
    return bool(re.match(r"^(\^[a-z]|\*[a-z]|![a-z]|\$[a-z]|&[a-z]|/[LR] )", s))


def mod_tooltip(b, modifier: str) -> str:
    """Tooltip-Key für add_to_variable; fehlt er, wird er aus dem Vanilla-Namen erzeugt."""
    key = f"{modifier}_tt"
    if key in b.existing_loc:
        return key
    key = f"{b.tag}_{modifier}_tt"
    for name in (f"MODIFIER_{modifier.upper()}", f"modifier_{modifier}", f"MODIFIER_{modifier.upper()}_FACTOR"):
        if name in vanilla_loc() or name in b.existing_loc:
            sign = "-" if any(x in modifier for x in ("consumption", "accident", "consumer_goods", "_time", "weather_penalty")) else "+"
            b.add_loc(key, f"${name}$: $RIGHT|{sign}=%1$")
            return key
    raise SystemExit(f"Modifier '{modifier}': weder Tooltip-Key noch Vanilla-Loc gefunden")


def spirit_ids(b, key: str):
    if key not in b.spirits:
        raise SystemExit(f"^{key}: keine %spirit-Sektion")
    return b.spirits[key]


def parse_vars(b, s) -> dict:
    """{alias: (variable, modifier, start)}"""
    out = {}
    for ln in s.blocks.get("vars", []):
        if not ln.strip() or ln.strip().startswith("#"):
            continue
        m = re.fullmatch(r"\s*(\w+)\s*=\s*(\w+)(?:\s+(-?\d*\.?\d+))?\s*", ln)
        if not m:
            raise SystemExit(f"%spirit {s.name}: Zeile muss 'alias = modifier startwert' sein: {ln.strip()}")
        alias, mod, start = m.group(1), m.group(2), float(m.group(3) or 0)
        out[alias] = (f"{b.tag}_{s.name}_{alias}", mod, start)
    return out


def spirit_change(b, s: str, ind: str) -> list:
    parts = s[1:].split()
    spirit = spirit_ids(b, parts[0])
    variables = parse_vars(b, spirit)
    modname = f"{b.tag}_{spirit.name}_dynamic_modifier"
    out = []
    if spirit.fields.get("start", "yes") != "yes":
        out += [f"{ind}hidden_effect = {{",
                f"{ind}\tif = {{",
                f"{ind}\t\tlimit = {{ NOT = {{ has_dynamic_modifier = {{ modifier = {modname} }} }} }}",
                f"{ind}\t\tadd_dynamic_modifier = {{ modifier = {modname} }}",
                f"{ind}\t}}", f"{ind}}}"]
    out.append(f"{ind}custom_effect_tooltip = {b.tag}_{spirit.name}_change_tt")
    for item in parts[1:]:
        alias, sep, val = item.partition("=")
        if not sep or alias not in variables:
            raise SystemExit(f"^{spirit.name}: unbekannte Variable '{alias}' (bekannt: {', '.join(variables)})")
        var, mod, _ = variables[alias]
        out.append(f"{ind}add_to_variable = {{ var = {var} value = {float(val):g} tooltip = {mod_tooltip(b, mod)} }}")
    out.append(f"{ind}force_update_dynamic_modifier = yes")
    return out


def build_line(b, s: str, ind: str) -> list:
    parts = s[1:].split()
    kind, state = parts[0], parts[1]
    n = int(parts[2]) if len(parts) > 2 else 1
    if kind == "slots":
        return [f"{ind}{state} = {{", f"{ind}\tif = {{", f"{ind}\t\tlimit = {{ is_owned_and_controlled_by = ROOT }}",
                f"{ind}\t\tadd_extra_state_shared_building_slots = {n}", f"{ind}\t}}", f"{ind}}}"]
    if kind not in BUILDS:
        raise SystemExit(f"*{kind}: unbekannt ({', '.join(BUILDS)})")
    building, slots = BUILDS[kind]
    province = ""
    if kind == "fort":
        province = " province = { all_provinces = yes limit_to_border = yes }"
    elif kind == "coast":
        province = " province = { all_provinces = yes limit_to_coastal = yes }"
    out = [f"{ind}{state} = {{", f"{ind}\tif = {{", f"{ind}\t\tlimit = {{ is_owned_and_controlled_by = ROOT }}"]
    if slots:
        out.append(f"{ind}\t\tadd_extra_state_shared_building_slots = {n}")
    out.append(f"{ind}\t\tadd_building_construction = {{ type = {building} level = {n} instant_build = yes{province} }}")
    return out + [f"{ind}\t}}", f"{ind}}}"]


def tech_bonus(b, s: str, ind: str) -> list:
    parts = shlex.split(s[1:])
    category, name = parts[0], parts[1]
    bonus = parts[2] if len(parts) > 2 else "1.0"
    uses = parts[3] if len(parts) > 3 else "1"
    base = f"{b.tag}_bonus_{b.current}"
    key, i = base, 2
    while key in b.loc and b.loc[key] != name:
        key, i = f"{base}_{i}", i + 1
    b.add_loc(key, name)
    return [f"{ind}add_tech_bonus = {{", f"{ind}\tname = {key}", f"{ind}\tbonus = {bonus}",
            f"{ind}\tuses = {uses}", f"{ind}\tcategory = {category}", f"{ind}}}"]


def equipment(b, s: str, ind: str) -> list:
    name, amount = s[1:].split()
    return [f"{ind}add_equipment_to_stockpile = {{ type = {name} amount = {amount} producer = {b.tag} }}"]


def template_lines(u, ind: str) -> list:
    out = [f"{ind}division_template = {{", f"{ind}\tname = \"{u.title}\"", f"{ind}\tregiments = {{"]
    x = 0
    for item in u.fields.get("reg", "").split():
        bat, _, count = item.partition(":")
        for i in range(int(count or 1)):
            if i and i % 5 == 0:
                x += 1
            out.append(f"{ind}\t\t{bat} = {{ x = {x} y = {i % 5} }}")
        x += 1
    out.append(f"{ind}\t}}")
    sup = u.fields.get("sup", "").split()
    if sup:
        out.append(f"{ind}\tsupport = {{")
        out += [f"{ind}\t\t{n} = {{ x = 0 y = {i} }}" for i, n in enumerate(sup)]
        out.append(f"{ind}\t}}")
    return out + [f"{ind}}}"]


def create_lines(b, u, count: int, ind: str, owner: str) -> list:
    name = u.title
    spec = (f"name = \\\"{name}\\\" division_template = \\\"{name}\\\" start_experience_factor = {u.fields.get('xp', '0.3')} "
            f"start_equipment_factor = {u.fields.get('equip', '1.0')}")
    return [f"{ind}create_unit = {{", f"{ind}\tdivision = \"{spec}\"", f"{ind}\towner = {owner}",
            f"{ind}\tcount = {count}", f"{ind}}}"]


def unit(b, s: str, ind: str) -> list:
    parts = s[1:].split()
    key, count = parts[0], int(parts[1]) if len(parts) > 1 else 1
    exile = "exile" in parts[2:]
    if key not in b.units:
        raise SystemExit(f"&{key}: keine %unit-Sektion")
    u = b.units[key]
    prio = u.fields.get("prio", "")
    tt = f"{b.tag}_unit_{key}_{count}_tt"
    b.add_loc(tt, f"Raises §Y{count}×§! §Y{u.title}§!.")
    t1, t2, t3 = ind + "\t", ind + "\t\t", ind + "\t\t\t"
    out = [f"{ind}custom_effect_tooltip = {tt}", f"{ind}hidden_effect = {{",
           f"{t1}if = {{", f"{t2}limit = {{ NOT = {{ has_template = \"{u.title}\" }} }}"]
    out += template_lines(u, t2) + [f"{t1}}}"]
    home = [f"random_owned_controlled_state = {{"]
    if prio:
        home.append(f"\tprioritize = {{ {prio} }}")
    home += create_lines(b, u, count, "\t", "ROOT") + ["}"]
    if exile:
        out += [f"{t1}if = {{", f"{t2}limit = {{ is_government_in_exile = yes }}",
                f"{t2}random_state = {{",
                f"{t3}limit = {{ OWNER = {{ is_hosting_exile = ROOT controls_state = PREV }} is_in_home_area = yes }}"]
        out += create_lines(b, u, count, t3, "ROOT") + [f"{t2}}}", f"{t1}}}", f"{t1}else = {{"]
        out += [t2 + ln for ln in home] + [f"{t1}}}"]
    else:
        out += [t1 + ln for ln in home]
    return out + [f"{ind}}}"]


def balance_shift(b, s: str, ind: str) -> list:
    if not b.bop:
        raise SystemExit("/L, /R: %tree braucht 'bop: id linke_seite rechte_seite'")
    bop_id, left, right = b.bop
    side, val = s[1:].split()
    value = float(val) * (-1 if side == "L" else 1)
    return [f"{ind}add_power_balance_value = {{ id = {bop_id} value = {value:g} tooltip_side = {left if value < 0 else right} }}"]


HANDLERS = {"^": spirit_change, "*": build_line, "!": tech_bonus, "$": equipment, "&": unit, "/": balance_shift}


def expand(b, stripped: str, ind: str) -> list:
    return HANDLERS[stripped[0]](b, stripped, ind)


def spirit_files(b) -> dict:
    """Dynamic Modifiers + on_startup für alle %spirit-Sektionen und den %tree-Block 'startup'."""
    out = {}
    lines = ["# Nationalgeister des Fokusbaums (Werte wachsen durch Fokusse)"]
    start = []
    for key, s in b.spirits.items():
        modname = f"{b.tag}_{key}_dynamic_modifier"
        b.add_loc(modname, s.title or key)
        b.add_loc(f"{b.tag}_{key}_change_tt", s.fields.get("change") or f"\\n£pol_idea_slot Modify §Y{s.title}§! by:")
        variables = parse_vars(b, s)
        lines += ["", f"{modname} = {{", f"\ticon = {s.fields.get('icon', 'GFX_idea_generic_research_bonus')}",
                  "\tenable = { always = yes }"]
        lines += [f"\t{mod} = {var}" for var, mod, _ in variables.values()]
        lines.append("}")
        if s.fields.get("start", "yes") == "yes":
            start += [f"set_variable = {{ {var} = {val:g} }}" for var, _, val in variables.values()]
            start.append(f"add_dynamic_modifier = {{ modifier = {modname} }}")
    if b.spirits:
        out[f"common/dynamic_modifiers/LFR_{b.tag}_dynamic_modifiers.txt"] = ("\n".join(lines) + "\n", False)
    start += b.expand(b.tree.blocks.get("startup", []))
    if start:
        body = [f"# Startzustand für den {b.tag}-Fokusbaum", "on_actions = {", "\ton_startup = {", "\t\teffect = {",
                f"\t\t\t{b.tag} = {{"]
        body += [f"\t\t\t\t{ln}" for ln in start]
        body += ["\t\t\t}", "\t\t}", "\t}", "}"]
        out[f"common/on_actions/LFR_{b.tag}_focus_on_actions.txt"] = ("\n".join(body) + "\n", False)
    return out
