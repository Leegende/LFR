#!/usr/bin/env python3
"""Baut aus einer kompakten Spec-Datei einen LFR-Fokusbaum inklusive Lokalisierung.

  python build.py spec.focus --preview skizze.png    # nur Zeichnen + Layout-Check (auch ohne Rewards)
  python build.py spec.focus --stage <ordner>        # Dateien in einen Staging-Ordner schreiben
  python build.py spec.focus --install [--force]     # in den Mod schreiben

Spec-Format: siehe references/spec-format.md (Grundriss-Kurzform: %skizze)
"""

from __future__ import annotations

import argparse
import dataclasses
import pathlib
import re
import sys
import tempfile

SCRIPTS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from hoi4parse import MOD_ROOT, VANILLA, load_loc, load_trees  # noqa: E402
import kurz  # noqa: E402
from sprites import sprite_outputs  # noqa: E402
from layout import check_layout, shape_metrics  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BLOCK_KEYS = {
    "tree": {"header", "extra", "startup"},
    "focus": {"reward", "available", "bypass", "allow", "extra", "ai", "select", "icon"},
    "idea": {"modifier", "extra", "allowed"},
    "event": {"extra", "desc"},
    "spirit": {"vars"},
    "unit": set(),
}
LINE_KEYS = {
    "tree": {"id", "tag", "prefix", "continuous", "name", "bop", "compact"},
    "focus": {"pos", "days", "icon", "style", "filters", "req", "mutex", "ai"},
    "idea": {"picture", "category"},
    "event": {"picture", "namespace", "type", "desc"},
    "spirit": {"icon", "start", "change"},
    "unit": {"prio", "reg", "sup", "xp", "equip"},
}
KEY_RE = re.compile(r"^([a-z_]+):[ \t]*(.*)$")
TILDE_RE = re.compile(r"~([A-Za-z0-9_]+)")
INLINE_COMMENT = re.compile(r"\s{2,}#.*$")  # "wert   # Hinweis" in Kopf- und Wertzeilen


@dataclasses.dataclass
class Section:
    kind: str
    name: str
    title: str
    line: int
    fields: dict = dataclasses.field(default_factory=dict)
    blocks: dict = dataclasses.field(default_factory=dict)
    options: list = dataclasses.field(default_factory=list)  # (text, lines)
    raw: list = dataclasses.field(default_factory=list)  # %file-Inhalt bzw. Skizzenzeilen
    sketch_only: bool = False


def parse_spec(path: pathlib.Path) -> list:
    sections: list = []
    cur: Section | None = None
    block: list | None = None
    for no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if line.startswith("%"):
            head = INLINE_COMMENT.sub("", line[1:].strip())
            kind, _, rest = head.partition(" ")
            name, _, title = rest.partition("|")
            if kind not in ("tree", "focus", "skizze", "idea", "event", "file", "loc", "icons", "styles", "spirit", "unit"):
                sys.exit(f"{path.name}:{no}: unbekannte Sektion %{kind}")
            cur = Section(kind, name.strip(), title.strip(), no)
            sections.append(cur)
            block = None
            continue
        if cur is None:
            continue
        if cur.kind == "file":
            cur.raw.append(line)
            continue
        if cur.kind == "loc":
            continue
        if cur.kind in ("skizze", "icons", "styles"):
            if line.strip() and not line.strip().startswith("#"):
                cur.raw.append((no, line.strip()))
            continue
        if line[:1] in (" ", "\t") or not line.strip():
            if block is not None:
                block.append(line)
            elif line.strip():
                sys.exit(f"{path.name}:{no}: eingerückte Zeile ohne Block-Schlüssel: {line.strip()[:60]}")
            continue
        if line.startswith("#"):
            continue
        if cur.kind == "event" and line.startswith("option:"):
            block = []
            cur.options.append((line[len("option:"):].strip(), block))
            continue
        m = KEY_RE.match(line)
        if not m:
            sys.exit(f"{path.name}:{no}: unverständliche Zeile: {line[:60]}")
        key, val = m.group(1), INLINE_COMMENT.sub("", m.group(2).strip())
        if val.startswith("#"):
            val = ""
        kind_keys = cur.kind
        if not val and key in BLOCK_KEYS.get(kind_keys, set()):
            block = cur.blocks.setdefault(key, [])
        elif key in LINE_KEYS.get(kind_keys, set()):
            cur.fields[key] = val
            block = None
        else:
            sys.exit(f"{path.name}:{no}: unbekannter Schlüssel '{key}' in %{cur.kind}")
    return merge_sketch(sections)


SKETCH_RE = re.compile(r'^(?P<name>\S+)\s+(?P<x>-?\d+)\s+(?P<y>-?\d+)(?P<rest>.*)$')


def merge_sketch(sections: list) -> list:
    """%skizze-Zeilen: 'name x y [@ref] [req=a,b|c] [mutex=d] [days=28] ["Titel"]'.

    Eine gleichnamige %focus-Sektion erbt pos/req/mutex/days/Titel, soweit dort nicht gesetzt.
    """
    by_name = {s.name: s for s in sections if s.kind == "focus"}
    extra = []
    for sk in (s for s in sections if s.kind == "skizze"):
        for no, line in sk.raw:
            title = ""
            tm = re.search(r'"([^"]*)"\s*$', line)
            if tm:
                title, line = tm.group(1), line[: tm.start()].strip()
            m = SKETCH_RE.match(line)
            if not m:
                sys.exit(f"Zeile {no}: Skizzenzeile muss 'name x y [...]' sein: {line[:60]}")
            fields = {"pos": f"{m['x']} {m['y']}"}
            for tok in m["rest"].split():
                if tok.startswith("@"):
                    fields["pos"] += f" {tok}"
                elif "=" in tok:
                    key, val = tok.split("=", 1)
                    if key not in ("req", "mutex", "days"):
                        sys.exit(f"Zeile {no}: unbekanntes Skizzen-Feld '{key}'")
                    fields[key] = val  # req: a|b = ODER, a,b = UND; mutex: a,b
                else:
                    sys.exit(f"Zeile {no}: unverständlich: {tok}")
            target = by_name.get(m["name"])
            if target is None:
                target = Section("focus", m["name"], title, no)
                target.sketch_only = True
                by_name[m["name"]] = target
                extra.append(target)
            for k, v in fields.items():
                target.fields.setdefault(k, v)
            if title and not target.title:
                target.title = title
    for block in (s for s in sections if s.kind == "icons"):
        for no, line in block.raw:
            name, sep, sprite = (x.strip() for x in line.partition("="))
            target = by_name.get(name)
            if not sep or target is None:
                sys.exit(f"Zeile {no}: %icons erwartet 'fokus = GFX_…' für einen vorhandenen Fokus: {line[:60]}")
            if "icon" not in target.blocks:
                target.fields.setdefault("icon", sprite)
    apply_styles([s for s in sections if s.kind == "styles"], by_name)
    return [s for s in sections if s.kind not in ("skizze", "icons", "styles")] + extra


def apply_styles(blocks: list, by_name: dict):
    """%styles: 'fokus = industry' färbt den Fokus samt Nachfahren, 'keystone: a b' nur die genannten."""
    direct, keystones = {}, []
    for block in blocks:
        for no, line in block.raw:
            if line.startswith("keystone:"):
                keystones += line.split(":", 1)[1].split()
                continue
            name, sep, style = (x.strip() for x in line.partition("="))
            if not sep or name not in by_name:
                sys.exit(f"Zeile {no}: %styles erwartet 'fokus = stil' oder 'keystone: fokus …': {line[:60]}")
            direct[name] = style
    if not (direct or keystones):
        return
    unknown = [k for k in keystones if k not in by_name]
    if unknown:
        sys.exit(f"%styles keystone: unbekannte Fokusse {unknown}")
    known = set(re.findall(r"name\s*=\s*(\w+)", (MOD_ROOT / "common" / "national_focus" / "00_titlebar_styles.txt").read_text(encoding="utf-8-sig")))
    memo: dict = {}

    def inherit(name, seen=()):
        if name in direct:
            return direct[name]
        if name not in memo:
            found = None
            for parent in re.split(r"[,|\s]+", by_name[name].fields.get("req", "")):
                if parent in by_name and parent not in seen:
                    found = inherit(parent, seen + (name,))
                    if found:
                        break
            memo[name] = found
        return memo[name]

    for name, section in by_name.items():
        style = "keystone" if name in keystones else inherit(name)
        if style:
            style = style if style.endswith("_focus_style") else f"LFR_{style}_focus_style"
            if style not in known:
                sys.exit(f"%styles: Stil '{style}' gibt es nicht (common/national_focus/00_titlebar_styles.txt)")
            section.fields.setdefault("style", style)


def dedent(lines: list) -> list:
    body = [ln.rstrip() for ln in lines]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    if not body:
        return []
    cut = min(len(ln) - len(ln.lstrip(" \t")) for ln in body if ln.strip())
    out = []
    for ln in body:
        s = ln[cut:] if ln.strip() else ""
        lead = len(s) - len(s.lstrip(" "))
        out.append("\t" * (lead // 4) + " " * (lead % 4) + s.lstrip(" ") if s.startswith("    ") else s)
    return out


PLACEHOLDER_ICON = "GFX_goal_generic_construct_civ_factory"  # nur in der Vorschau


class Builder:
    def __init__(self, spec: pathlib.Path, strict: bool = True):
        self.strict = strict
        self.sections = parse_spec(spec)
        trees = [s for s in self.sections if s.kind == "tree"]
        if len(trees) != 1:
            sys.exit("Genau eine %tree-Sektion nötig")
        t = trees[0].fields
        self.tree = trees[0]
        self.tag = t.get("tag", "").upper()
        if not re.fullmatch(r"[A-Z][A-Z0-9]{2}", self.tag):
            sys.exit("%tree braucht 'tag: XXX'")
        self.prefix = t.get("prefix", f"{self.tag}_")
        self.tree_id = t.get("id", f"{self.prefix}focus")
        self.namespace = f"{self.tag.lower()}_focus"
        self.focuses = [s for s in self.sections if s.kind == "focus"]
        self.ideas = [s for s in self.sections if s.kind == "idea"]
        self.events = [s for s in self.sections if s.kind == "event"]
        self.files = [s for s in self.sections if s.kind == "file"]
        self.spirits = {s.name: s for s in self.sections if s.kind == "spirit"}
        self.units = {s.name: s for s in self.sections if s.kind == "unit"}
        self.bop = self.tree.fields.get("bop", "").split()
        self.current = "tree"
        self.ids = {}
        for s in self.focuses + self.ideas:
            if s.name in self.ids:
                sys.exit(f"Doppelte ID '{s.name}' (Zeile {s.line})")
            self.ids[s.name] = self.full(s.name)
        self.days_per_cost = self.focus_point_days()
        self.loc: dict = {}
        self.existing_loc = load_loc(MOD_ROOT)

    def full(self, name: str) -> str:
        return name if re.match(r"^[A-Z]{3}_", name) else self.prefix + name

    @staticmethod
    def focus_point_days() -> float:
        for f in (MOD_ROOT / "common" / "defines").glob("*.lua"):
            m = re.search(r"FOCUS_POINT_DAYS\s*=\s*(\d+)", f.read_text(encoding="utf-8", errors="replace"))
            if m:
                return float(m.group(1))
        return 7.0

    def ref(self, name: str) -> str:
        name = name.strip().lstrip("~")
        if name in self.ids:
            return self.ids[name]
        return name

    def sub(self, line: str) -> str:
        return TILDE_RE.sub(lambda m: self.ref(m.group(1)), line)

    def add_loc(self, key: str, text: str):
        text = self.sub(text).replace('\\"', '"').replace('"', '\\"')
        if key in self.loc and self.loc[key] != text:
            sys.exit(f"Widersprüchlicher Loc-Key {key}")
        self.loc[key] = text

    # ------------------------------------------------------------ Direktiven
    def expand(self, lines: list) -> list:
        out = []
        for ln in dedent(lines):
            ind = ln[: len(ln) - len(ln.lstrip())]
            s = ln.strip()
            if s.startswith("+idea "):
                i = self.ref(s.split()[1])
                out += [f"{ind}show_ideas_tooltip = {i}", f"{ind}hidden_effect = {{ add_ideas = {i} }}"]
            elif s.startswith("+timed "):
                _, i, days = s.split()
                i = self.ref(i)
                key = f"LFR_idea_duration_{days}_tt"
                if key not in self.existing_loc:
                    self.add_loc(key, f"§g   -§! £duration_modifier_texticon Duration: §H{days} days§!\\n")
                out += [f"{ind}show_ideas_tooltip = {i}", f"{ind}custom_effect_tooltip = {key}",
                        f"{ind}hidden_effect = {{", f"{ind}\tadd_timed_idea = {{", f"{ind}\t\tidea = {i}",
                        f"{ind}\t\tdays = {days}", f"{ind}\t}}", f"{ind}}}"]
            elif s.startswith("+"):
                sys.exit(f"Unbekannte Direktive: {s}")
            elif kurz.is_shorthand(s):
                out += [self.sub(x) for x in kurz.expand(self, s, ind)]
            else:
                out.append(self.sub(ln))
        return out

    def block(self, name: str, lines: list, depth: int) -> list:
        t = "\t" * depth
        body = self.expand(lines)
        if not body:
            return [f"{t}{name} = {{ }}"]
        if len(body) == 1 and not set("{#") & set(body[0]) and len(body[0]) < 60 and name != "completion_reward":
            return [f"{t}{name} = {{ {body[0].strip()} }}"]
        return [f"{t}{name} = {{"] + [f"{t}\t{ln}" if ln else "" for ln in body] + [f"{t}}}"]

    # ------------------------------------------------------------ Fokusse
    def parse_pos(self, s: Section):
        raw = s.fields.get("pos")
        if not raw:
            sys.exit(f"%focus {s.name}: 'pos:' fehlt (Zeile {s.line})")
        m = re.fullmatch(r"(-?\d+)\s+(-?\d+)(?:\s+@(\S+))?", raw)
        if not m:
            sys.exit(f"%focus {s.name}: pos muss 'x y [@fokus]' sein, nicht '{raw}'")
        rel = self.ref(m.group(3)) if m.group(3) else None
        return int(m.group(1)), int(m.group(2)), rel

    def ordered(self) -> list:
        by_id = {self.full(s.name): s for s in self.focuses}
        done, out = set(), []

        def visit(fid, stack):
            if fid in done or fid not in by_id:
                return
            if fid in stack:
                sys.exit(f"Zyklus in pos-Bezügen bei {fid}")
            rel = self.parse_pos(by_id[fid])[2]
            if rel:
                visit(rel, stack | {fid})
            done.add(fid)
            out.append(by_id[fid])

        for s in self.focuses:
            visit(self.full(s.name), set())
        return out

    def compact(self, gap: int):
        """Äste (über req/mutex verbunden) nach links schieben, bis sie in gemeinsamen Zeilen 'gap' Schritte
        Abstand haben. Äste, die erst weiter unten beginnen (z. B. Exil), werden mittig darunter gesetzt."""
        pos = {}
        for s in self.ordered():
            x, y, rel = self.parse_pos(s)
            base = pos.get(rel, (0, 0))
            pos[self.full(s.name)] = (base[0] + x, base[1] + y)
        parent = {f: f for f in pos}

        def root(f):
            while parent[f] != f:
                parent[f] = parent[parent[f]]
                f = parent[f]
            return f

        edges = []
        for s in self.focuses:
            fid = self.full(s.name)
            for ref in re.split(r"[,|\s]+", s.fields.get("req", "")):
                if ref and self.ref(ref) in pos:
                    edges.append((self.ref(ref), fid))
        for a, b in edges + [(a, b) for a, others in self.mutex_map().items() for b in others if a in pos and b in pos]:
            parent[root(a)] = root(b)
        comps: dict = {}
        for f in pos:
            comps.setdefault(root(f), []).append(f)

        def occupied(members):
            rows: dict = {}

            def add(y, *xs):
                lo, hi = rows.get(y, (min(xs), max(xs)))
                rows[y] = (min(lo, *xs), max(hi, *xs))

            inside = set(members)
            for f in members:
                add(pos[f][1], pos[f][0])
            for a, b in edges:
                if a in inside:  # Linienzeilen zwischen Eltern und Kind
                    for y in range(pos[a][1] + 1, pos[b][1]):
                        add(y, pos[a][0], pos[b][0])
            return rows

        top = min(y for _, y in pos.values())
        ordered = sorted(comps.values(), key=lambda m: (min(pos[f][0] for f in m), min(pos[f][1] for f in m)))
        contour: dict = {}
        last_left = None
        for members in [m for m in ordered if min(pos[f][1] for f in m) <= top + 3]:
            rows = occupied(members)
            left = min(lo for lo, _ in rows.values())
            need = [contour[y] + gap - lo for y, (lo, _) in rows.items() if y in contour]
            dx = max(need) if need else -left
            if last_left is not None:
                dx = max(dx, last_left + gap - left)
            for f in members:
                pos[f] = (pos[f][0] + dx, pos[f][1])
            for y, (_, hi) in rows.items():
                contour[y] = max(contour.get(y, hi + dx), hi + dx)
            last_left = left + dx
        upper = [f for m in ordered if min(pos[f][1] for f in m) <= top + 3 for f in m]
        center = (min(pos[f][0] for f in upper) + max(pos[f][0] for f in upper)) / 2
        for members in [m for m in ordered if min(pos[f][1] for f in m) > top + 3]:
            rows = occupied(members)
            dx = round(center - (min(lo for lo, _ in rows.values()) + max(hi for _, hi in rows.values())) / 2)
            dy = 0
            while any(y + dy in contour and lo + dx < contour[y + dy] + gap for y, (lo, _) in rows.items()):
                dy += 1
            for f in members:
                pos[f] = (pos[f][0] + dx, pos[f][1] + dy)
        low = min(x for x, _ in pos.values())
        for s in self.focuses:
            x, y = pos[self.full(s.name)]
            s.fields["pos"] = f"{x - low} {y}"

    def mutex_map(self) -> dict:
        mm: dict = {}
        for s in self.focuses:
            for other in re.split(r"[,\s]+", s.fields.get("mutex", "")):
                if other:
                    a, b = self.full(s.name), self.ref(other)
                    mm.setdefault(a, [])
                    mm.setdefault(b, [])
                    if b not in mm[a]:
                        mm[a].append(b)
                    if a not in mm[b]:
                        mm[b].append(a)
        return mm

    def focus_text(self, s: Section, mutex: dict) -> list:
        fid = self.full(s.name)
        self.current = s.name
        x, y, rel = self.parse_pos(s)
        icon = s.fields.get("icon")
        icon_block = s.blocks.get("icon")
        if self.strict and s.sketch_only:
            sys.exit(f"'{s.name}' ist nur skizziert: %focus-Sektion mit Titel, Icon und reward ergänzen")
        if not icon and not icon_block:
            if self.strict:
                sys.exit(f"%focus {s.name}: 'icon:' fehlt (Icons suchen mit icons.py)")
            icon = PLACEHOLDER_ICON
        if not s.title and self.strict:
            sys.exit(f"%focus {s.name}: Titel fehlt ('%focus {s.name} | Titel')")
        self.add_loc(fid, s.title or s.name.replace("_", " "))
        days = float(s.fields.get("days", 35))
        cost = days / self.days_per_cost
        out = ["\tfocus = {", f"\t\tid = {fid}"]
        out += self.block("icon", icon_block, 2) if icon_block else [f"\t\ticon = {icon}"]
        if s.fields.get("style"):
            out.append(f"\t\ttext_icon = {s.fields['style']}")
        out += [f"\t\tx = {x}", f"\t\ty = {y}"]
        if rel:
            out.append(f"\t\trelative_position_id = {rel}")
        out.append(f"\t\tcost = {cost:g}")
        filters = [f if f.startswith("FOCUS_FILTER_") else f"FOCUS_FILTER_{f}" for f in re.split(r"[,\s]+", s.fields.get("filters", "")) if f]
        if filters:
            out.append(f"\t\tsearch_filters = {{ {' '.join(filters)} }}")
        out.append("")
        for group in re.split(r"\s*,\s*", s.fields.get("req", "")):
            if group:
                parts = " ".join(f"focus = {self.ref(p)}" for p in group.split("|") if p.strip())
                out.append(f"\t\tprerequisite = {{ {parts} }}")
        if mutex.get(fid):
            out.append(f"\t\tmutually_exclusive = {{ {' '.join(f'focus = {m}' for m in mutex[fid])} }}")
        if "ai" in s.blocks:
            out += self.block("ai_will_do", s.blocks["ai"], 2)
        else:
            out.append(f"\t\tai_will_do = {{ factor = {s.fields.get('ai', '10')} }}")
        for key, name in (("select", "select_effect"), ("available", "available"), ("bypass", "bypass"), ("allow", "allow_branch")):
            if key in s.blocks:
                out += self.block(name, s.blocks[key], 2)
        out += [f"\t\t{ln}" if ln else "" for ln in self.expand(s.blocks.get("extra", []))]
        out += self.block("completion_reward", s.blocks.get("reward", []), 2)
        out.append("\t}")
        return out

    def tree_text(self) -> str:
        t = self.tree.fields
        if t.get("name"):
            self.add_loc(self.tree_id, t["name"])
        if t.get("compact"):
            self.compact(max(2, int(t["compact"])))
        mutex = self.mutex_map()
        rows = []
        for s in self.ordered():
            rows += [""] + self.focus_text(s, mutex)
        cont = t.get("continuous")
        if cont:
            cx, cy = [p.strip() for p in cont.split(",")]
        else:
            cx, cy = "50", str(self.estimated_height() * 130 + 260)
        head = [f"# Erzeugt mit .agents/skills/lfr-focus-generator ({self.tag}, {len(self.focuses)} Fokusse)"]
        head += [ln for ln in self.expand(self.tree.blocks.get("header", []))]
        head += ["focus_tree = {", f"\tid = {self.tree_id}", "", "\tcountry = {", "\t\tfactor = 0",
                 "\t\tmodifier = {", "\t\t\tadd = 10", f"\t\t\ttag = {self.tag}", "\t\t}", "\t}", "",
                 "\tdefault = no", f"\tcontinuous_focus_position = {{ x = {cx} y = {cy} }}"]
        head += [f"\t{ln}" if ln else "" for ln in self.expand(self.tree.blocks.get("extra", []))]
        return "\n".join(head + rows + ["}", ""])

    def estimated_height(self) -> int:
        pos = {}
        for s in self.ordered():
            x, y, rel = self.parse_pos(s)
            base = pos.get(rel, (0, 0))
            pos[self.full(s.name)] = (base[0] + x, base[1] + y)
        return max((p[1] for p in pos.values()), default=10) + 1

    # ------------------------------------------------------------ Ideen/Events
    def ideas_text(self) -> str:
        cats: dict = {}
        for s in self.ideas:
            iid = self.full(s.name)
            self.add_loc(iid, s.title or s.name)
            body = [f"\t\t{iid} = {{"]
            if s.fields.get("picture"):
                body.append(f"\t\t\tpicture = {s.fields['picture']}")
            body += self.block("allowed", s.blocks.get("allowed", [f"original_tag = {self.tag}"]), 3)
            body += [f"\t\t\t{ln}" if ln else "" for ln in self.expand(s.blocks.get("extra", []))]
            body += self.block("modifier", s.blocks.get("modifier", []), 3)
            body.append("\t\t}")
            cats.setdefault(s.fields.get("category", "country"), []).append("\n".join(body))
        out = [f"# Ideen für den {self.tag}-Fokusbaum", "ideas = {"]
        for cat, items in cats.items():
            out += [f"\t{cat} = {{", "\n\n".join(items), "\t}"]
        out += ["}", ""]
        return "\n".join(out)

    def events_text(self) -> str:
        spaces = []
        chunks = []
        for s in self.events:
            self.current = "event_" + s.name.replace(".", "_")
            eid = s.name
            if "." not in eid:
                eid = f"{s.fields.get('namespace', self.namespace)}.{eid}"
            ns = eid.rsplit(".", 1)[0]
            if ns not in spaces:
                spaces.append(ns)
            kind = s.fields.get("type", "country_event")
            self.add_loc(f"{eid}.t", s.title or eid)
            desc = s.fields.get("desc") or " ".join(x.strip() for x in s.blocks.get("desc", []) if x.strip())
            if not desc:
                sys.exit(f"%event {s.name}: desc fehlt")
            self.add_loc(f"{eid}.d", desc)
            body = [f"{kind} = {{", f"\tid = {eid}", f"\ttitle = {eid}.t", f"\tdesc = {eid}.d"]
            if s.fields.get("picture"):
                body.append(f"\tpicture = {s.fields['picture']}")
            extra = self.expand(s.blocks.get("extra", []))
            if not any("is_triggered_only" in x or "mean_time_to_happen" in x for x in extra):
                body.append("\tis_triggered_only = yes")
            body += [f"\t{ln}" if ln else "" for ln in extra]
            if not s.options:
                sys.exit(f"%event {s.name}: mindestens eine 'option:' nötig")
            for i, (text, lines) in enumerate(s.options):
                key = f"{eid}.{'abcdefgh'[i]}"
                self.add_loc(key, text)
                body += ["", "\toption = {", f"\t\tname = {key}"]
                body += [f"\t\t{ln}" if ln else "" for ln in self.expand(lines)]
                body.append("\t}")
            body.append("}")
            chunks.append("\n".join(body))
        head = [f"# Events für den {self.tag}-Fokusbaum"] + [f"add_namespace = {n}" for n in spaces]
        return "\n".join(head) + "\n\n" + "\n\n".join(chunks) + "\n"

    def loc_text(self) -> str:
        lines = ["l_english:", ""]
        lines += [f' {k}:0 "{v}"' for k, v in self.loc.items()]
        return "\n".join(lines) + "\n"

    def outputs(self) -> dict:
        """{relativer Pfad: (inhalt, bom)}"""
        out = {f"common/national_focus/LFR_focus_{self.tag}.txt": (self.tree_text(), False)}
        if self.ideas:
            out[f"common/ideas/LFR_ideas_{self.tag}_focus.txt"] = (self.ideas_text(), False)
        if self.events:
            out[f"events/LFR_{self.tag}_focus_events.txt"] = (self.events_text(), False)
        for s in self.files:
            rel = s.name.replace("\\", "/")
            if rel.startswith("/") or ".." in rel:
                sys.exit(f"%file: unzulässiger Pfad {rel}")
            body = "\n".join(self.sub(x) for x in s.raw).strip("\n") + "\n"
            out[rel] = (body, rel.endswith(".yml"))
        out.update(kurz.spirit_files(self))
        for s in (x for x in self.sections if x.kind == "loc"):
            self.add_loc(self.sub(s.name), s.title)
        out.update(sprite_outputs(self.tag, out))
        vanilla = kurz.vanilla_loc()
        clash = [k for k, v in self.loc.items() if (k in vanilla and vanilla[k] != v) or f"{k}_desc" in vanilla]
        if clash and self.strict:
            sys.exit("IDs/Keys kollidieren mit Vanilla-Loc (Beschreibung oder Name würde übernommen) – umbenennen: " + ", ".join(clash))
        self.loc = {k: v for k, v in self.loc.items() if vanilla.get(k) != v}
        out[f"localisation/english/LFR_{self.tag}_focus_l_english.yml"] = (self.loc_text(), True)
        return out


def write_out(outputs: dict, root: pathlib.Path, force: bool):
    clash = [r for r in outputs if (root / r).exists()]
    if clash and not force:
        sys.exit("Ziel existiert bereits (nur mit --force überschreiben):\n  " + "\n  ".join(clash))
    for rel, (body, bom) in outputs.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8-sig" if bom else "utf-8", newline="\n")
        print(f"  geschrieben: {p}")


def preview(b: Builder, text: str, out_png: pathlib.Path | None):
    from render import render

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td) / "preview.txt"
        tmp.write_text(text, encoding="utf-8")
        trees = load_trees(MOD_ROOT, only_files=[tmp])
    tree = trees[0]
    res = check_layout(tree.focuses)
    m = shape_metrics(tree.focuses)
    roots = sum(1 for f in tree.focuses.values() if not f.prereqs)
    mutex_pairs = sum(len(f.mutex) for f in tree.focuses.values()) // 2
    print(f"{len(tree.focuses)} Fokusse · Breite {m['width']} · Höhe {m['height']} · Wurzeln {roots} · Mutex-Paare {mutex_pairs}")
    print(f"Symmetrie {m['symmetry']:.0%} · max Reihe {m['max_row']} · Ø Reihe {m['avg_row']:.1f} · Verzweigungen {m['branch_points']} · "
          f"Ketten-Anteil {m['linear_share']:.0%} · Kreuzungen {res['crossings']}")
    print(f"Layout: {len(res['errors'])} Fehler, {len(res['warnings'])} Warnungen")
    for e in res["errors"][:15]:
        print("  [FEHLER]", e)
    for w in res["warnings"][:10]:
        print("  [Warnung]", w)
    if out_png:
        names = lambda f: b.loc.get(f.id, f.id)
        size, _ = render(tree, names, out_png, title=f"{b.tree_id} · {len(tree.focuses)} Fokusse")
        print(f"gezeichnet: {out_png} ({size[0]}x{size[1]})")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=pathlib.Path)
    ap.add_argument("--preview", type=pathlib.Path, help="Bild-Vorschau (png/jpg), schreibt nichts in den Mod")
    ap.add_argument("--stage", type=pathlib.Path, help="Ausgabe in einen Staging-Ordner")
    ap.add_argument("--install", action="store_true", help="in den Mod schreiben")
    ap.add_argument("--force", action="store_true", help="vorhandene Dateien überschreiben")
    args = ap.parse_args()

    b = Builder(args.spec, strict=bool(args.stage or args.install))
    outputs = b.outputs()
    res = preview(b, outputs[f"common/national_focus/LFR_focus_{b.tag}.txt"][0], args.preview)
    if args.stage:
        write_out(outputs, args.stage.resolve(), force=True)
    elif args.install:
        if res["errors"]:
            sys.exit("Installation abgebrochen: erst die Layout-Fehler beheben.")
        write_out(outputs, MOD_ROOT, args.force)
    else:
        print("Nichts geschrieben (--stage <ordner> oder --install).")


if __name__ == "__main__":
    main()
