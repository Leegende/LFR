"""Effekt-Extraktion aus completion_reward-Blöcken und grobe Klassifizierung."""

from __future__ import annotations

import re

from hoi4parse import get, getall, to_num

CONTROL = {"if", "else_if", "else", "hidden_effect", "effect_tooltip", "random_list", "random", "while_loop_effect", "for_loop_effect", "for_each_scope_loop"}
SKIP = {"limit", "trigger", "modifier", "tooltip_only", "desc", "name", "break", "amount", "chance", "log", "prioritize"}
SCOPE_RE = re.compile(
    r"^(?:\d+|[A-Z][A-Z0-9]{2}|ROOT|FROM|PREV|THIS|OWNER|CONTROLLER|owner|controller|capital|capital_scope|overlord|faction_leader|"
    r"every_\w+|random_\w+|all_\w+|any_\w+|var:.+|event_target:.+|global_event_target:.+|mio:.+|sp:.+|[A-Z]{3}_[a-z0-9_]+)$"
)


def effects(block):
    """Liste (effektname, wert_oder_block). Steigt nur in Kontroll- und Scope-Blöcke ab."""
    out = []
    for k, _, v, _ in block:
        if k is None or k.lower() in SKIP:
            continue
        if k.lower() in ("else", "else_if"):  # Alternativzweig: sonst würde doppelt gezählt
            continue
        if isinstance(v, list) and (k.lower() in CONTROL or SCOPE_RE.match(k) or k.isdigit()):
            out += effects(v)
            continue
        out.append((k, v))
    return out


CATEGORY = {
    "politik": {"add_political_power", "add_stability", "add_war_support", "add_popularity", "set_politics", "set_party_name",
                "add_country_leader_trait", "swap_country_leader_trait", "promote_character", "recruit_character", "retire_character",
                "add_timed_idea", "add_ideas", "swap_ideas", "remove_ideas", "show_ideas_tooltip", "add_advisor_role", "set_leader",
                "kill_country_leader", "add_trait", "add_manpower", "set_cosmetic_tag"},
    "wirtschaft": {"add_building_construction", "add_extra_state_shared_building_slots", "add_offsite_building", "add_resource",
                   "set_building_level", "damage_building", "remove_building", "add_cic", "transfer_units_fraction",
                   "send_equipment", "set_demilitarized_zone"},
    "forschung": {"add_tech_bonus", "add_research_slot", "add_doctrine_cost_reduction", "set_technology", "add_breakthrough_points",
                  "add_project_progress", "add_mastery_bonus", "add_scientist_level"},
    "militaer": {"army_experience", "navy_experience", "air_experience", "add_command_power", "add_equipment_to_stockpile",
                 "load_oob", "add_namespace", "create_unit", "add_equipment_production", "add_mastery", "add_air_wing",
                 "create_ship", "add_nuclear_bombs", "add_field_marshal_role", "add_corps_commander_role"},
    "diplomatie": {"create_wargoal", "declare_war_on", "add_state_claim", "add_state_core", "remove_state_core", "add_to_faction",
                   "create_faction", "leave_faction", "give_guarantee", "diplomatic_relation", "add_opinion_modifier",
                   "reverse_add_opinion_modifier", "puppet", "annex_country", "transfer_state", "give_military_access",
                   "add_autonomy_ratio", "set_autonomy", "white_peace", "news_event", "add_named_threat", "add_ai_strategy"},
    "system": {"add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "add_to_variable", "set_variable",
               "subtract_from_variable", "multiply_variable", "activate_mission", "unlock_decision_category_tooltip",
               "unlock_decision_tooltip", "activate_decision", "add_power_balance_value", "add_power_balance_modifier",
               "set_power_balance", "remove_power_balance", "set_country_flag", "set_global_flag", "clr_country_flag",
               "country_event", "custom_effect_tooltip", "mark_focus_tree_layout_dirty", "complete_national_focus",
               "uncomplete_national_focus", "unlock_national_focus", "load_focus_tree", "add_mio_funds", "add_mio_size",
               "unlock_military_industrial_organization_tooltip", "add_resistance_target", "add_compliance",
               "create_country_leader", "set_state_flag", "set_character_flag"},
}
_CAT_OF = {e: c for c, s in CATEGORY.items() for e in s}


def category(effect: str) -> str:
    return _CAT_OF.get(effect, "sonstiges")


def focus_category(reward_effects) -> str:
    """Dominante Kategorie eines Fokus (für Farbgebung/Statistik)."""
    weights = {}
    for name, val in reward_effects:
        c = category(name)
        w = 1.0
        if name in ("add_building_construction", "add_tech_bonus", "add_research_slot", "create_wargoal", "annex_country"):
            w = 2.0
        if name in ("custom_effect_tooltip", "set_country_flag", "country_event", "news_event"):
            w = 0.3
        weights[c] = weights.get(c, 0) + w
    weights.pop("sonstiges", None)
    if not weights:
        return "sonstiges"
    return max(weights, key=weights.get)


NUMERIC = ("add_political_power", "add_stability", "add_war_support", "add_manpower", "army_experience",
           "navy_experience", "air_experience", "add_command_power", "add_research_slot",
           "add_extra_state_shared_building_slots")


def amounts(reward_effects):
    """{effektname: summe} für einfache Zahlen-Effekte + Gebäude je Typ."""
    out = {}
    for name, val in reward_effects:
        if name in NUMERIC and isinstance(val, str):
            n = to_num(val)
            if n is not None:
                out[name] = out.get(name, 0) + n
        elif name == "add_building_construction" and isinstance(val, list):
            btype = get(val, "type", "?")
            lvl = to_num(get(val, "level"), 1) or 1
            out[f"build:{btype}"] = out.get(f"build:{btype}", 0) + lvl
        elif name == "add_tech_bonus" and isinstance(val, list):
            bonus = to_num(get(val, "bonus"), None)
            ahead = to_num(get(val, "ahead_reduction"), None)
            uses = to_num(get(val, "uses"), 1) or 1
            if bonus is not None:
                out["tech_bonus"] = bonus
            if ahead is not None:
                out["tech_ahead"] = ahead
            out["tech_uses"] = uses
    return out
