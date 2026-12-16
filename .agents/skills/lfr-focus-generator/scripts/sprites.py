"""Sorgt dafür, dass jedes benutzte Sprite im Spiel geladen ist.

LFR ersetzt u. a. goals.gfx, ideas.gfx, ideas_characters.gfx, eventpictures.gfx und die Portrait-Dateien.
Vanilla-Sprites aus diesen Dateien existieren im Spiel NICHT, solange der Mod sie nicht selbst deklariert.
Fehlende werden in interface/LFR_<TAG>_vanilla_sprites.gfx (+ _shine.gfx für Fokus-Icons) deklariert.
"""

from __future__ import annotations

import pathlib
import re

from hoi4parse import MOD_ROOT, VANILLA, parse_file, walk
from shot import sprite_index

SHINE = """	SpriteType = {{
		name = "{name}_shine"
		texturefile = "{tex}"
		effectFile = "gfx/FX/buttonstate.lua"
		animation = {{
			animationmaskfile = "{tex}"
			animationtexturefile = "gfx/interface/goals/shine_overlay.dds"
			animationrotation = -90.0
			animationlooping = no
			animationtime = 0.75
			animationdelay = 0
			animationblendmode = "add"
			animationtype = "scrolling"
			animationrotationoffset = {{ x = 0.0 y = 0.0 }}
			animationtexturescale = {{ x = 2.0 y = 1.0 }}
		}}
		animation = {{
			animationmaskfile = "{tex}"
			animationtexturefile = "gfx/interface/goals/shine_overlay.dds"
			animationrotation = 90.0
			animationlooping = no
			animationtime = 0.75
			animationdelay = 0
			animationblendmode = "add"
			animationtype = "scrolling"
			animationrotationoffset = {{ x = 0.0 y = 0.0 }}
			animationtexturescale = {{ x = 1.0 y = 1.0 }}
		}}
		legacy_lazy_load = no
	}}"""


def own_files(tag: str) -> set:
    return {f"LFR_{tag}_vanilla_sprites.gfx".lower(), f"LFR_{tag}_vanilla_shine.gfx".lower()}


def declared(root: pathlib.Path, skip: set = frozenset()) -> dict:
    """Name → {texturefile, noofframes} aller Sprite-Deklarationen unter root/interface."""
    out = {}
    base = root / "interface"
    for f in sorted(base.rglob("*.gfx")) if base.is_dir() else []:
        if f.name.lower() in skip:
            continue
        for _, key, _, value, _ in walk(parse_file(str(f))):
            if key and key.lower().endswith("spritetype") and isinstance(value, list):
                fields = {k.lower(): v.strip('"') for k, _, v, _ in value if k and isinstance(v, str)}
                if fields.get("name") and fields.get("texturefile"):
                    out[fields["name"]] = fields
    return out


def effective_sprites(tag: str) -> set:
    """Was das Spiel ohne die eigenen Deklarationen lädt (Dateien mit gleichem Namen ersetzen Vanilla)."""
    van_files = {f.relative_to(VANILLA / "interface").as_posix().lower(): f for f in (VANILLA / "interface").rglob("*.gfx")}
    mod_files = {f.relative_to(MOD_ROOT / "interface").as_posix().lower(): f for f in (MOD_ROOT / "interface").rglob("*.gfx")
                 if f.name.lower() not in own_files(tag)}
    names = set()
    for f in {**van_files, **mod_files}.values():
        for _, key, _, value, _ in walk(parse_file(str(f))):
            if key and key.lower().endswith("spritetype") and isinstance(value, list):
                for k, _, v, _ in value:
                    if k and k.lower() == "name" and isinstance(v, str):
                        names.add(v.strip('"'))
    return names


def references(outputs: dict) -> dict:
    """Sprite-Name → Art ('focus' braucht zusätzlich Shine)."""
    refs: dict = {}
    for rel, (body, _) in outputs.items():
        if rel.endswith(".yml"):
            continue
        if "national_focus" in rel:
            for m in re.finditer(r"(?m)^\s*icon\s*=\s*(GFX_[\w\-]+)", body):
                refs[m.group(1)] = "focus"
            for m in re.finditer(r"(?s)\bicon\s*=\s*\{(.*?)\}", body):
                for n in re.findall(r"GFX_[\w\-]+", m.group(1)):
                    refs[n] = "focus"
        elif "decisions/categories" in rel:
            for m in re.finditer(r"(?m)^\s*icon\s*=\s*(\w+)", body):
                v = m.group(1)
                refs[v if v.startswith("GFX_") else f"GFX_decision_category_{v}"] = "other"
        elif "/decisions/" in rel:
            for m in re.finditer(r"(?m)^\s*icon\s*=\s*(\w+)", body):
                v = m.group(1)
                refs[v if v.startswith("GFX_") else f"GFX_decision_{v}"] = "other"
        elif "/ideas/" in rel:
            for m in re.finditer(r"(?m)^\s*picture\s*=\s*(\w+)", body):
                v = m.group(1)
                refs[v if v.startswith("GFX_") else f"GFX_idea_{v}"] = "other"
        else:
            for m in re.finditer(r"\b(?:icon|picture|small|large)\s*=\s*\"?(GFX_[\w\-]+)", body):
                refs[m.group(1)] = "other"
    return refs


def sprite_outputs(tag: str, outputs: dict) -> dict:
    """Zusätzliche .gfx-Dateien für alle referenzierten, sonst nicht geladenen Vanilla-Sprites."""
    loaded = effective_sprites(tag)
    refs = references(outputs)
    missing = sorted(n for n in refs if n not in loaded)
    if not missing:
        return {}
    vanilla = declared(VANILLA)
    low = {k.lower(): k for k in vanilla}
    lines, shine, unknown = [], [], []
    textures = sprite_index([VANILLA])
    for name in missing:
        key = name if name in vanilla else low.get(name.lower())
        if not key or key not in textures:
            unknown.append(name)
            continue
        tex = vanilla[key]["texturefile"].replace("//", "/")
        frames = vanilla[key].get("noofframes")
        lines.append("\tSpriteType = {\n\t\tname = \"%s\"\n\t\ttexturefile = \"%s\"%s\n\t}" % (
            name, tex, f"\n\t\tnoOfFrames = {frames}" if frames else ""))
        if refs[name] == "focus":
            shine.append(SHINE.format(name=name, tex=tex))
    if unknown:
        raise SystemExit("Sprites, die weder der Mod noch Vanilla (Grundspiel) kennt: " + ", ".join(unknown))
    head = f"# Vom Fokus-Generator: Vanilla-Grafiken, die der {tag}-Baum braucht (LFR ersetzt die Vanilla-Dateien)\n"
    out = {f"interface/LFR_{tag}_vanilla_sprites.gfx": (head + "spriteTypes = {\n" + "\n".join(lines) + "\n}\n", False)}
    if shine:
        out[f"interface/LFR_{tag}_vanilla_shine.gfx"] = (head + "spriteTypes = {\n" + "\n".join(shine) + "\n}\n", False)
    return out
