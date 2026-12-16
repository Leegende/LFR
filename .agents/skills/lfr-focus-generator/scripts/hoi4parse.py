"""Gemeinsamer HOI4-Script-Parser und Fokusbaum-Modell für die Focus-Generator-Tools.

Kein Fremdpaket nötig. Block = Liste von (key, op, value, line); value ist str oder Block.
"""

from __future__ import annotations

import functools
import pathlib
import re
from dataclasses import dataclass, field

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
MOD_ROOT = SCRIPT_DIR.parents[3]
WORKSHOP = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360")
LOCAL_MODS = pathlib.Path(r"E:\Paradox Interactive\Hearts of Iron IV\mod")
DESKTOP = pathlib.Path.home() / "Desktop"
VANILLA = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")


def first_root(*candidates: pathlib.Path) -> pathlib.Path:
    """Erster Kandidat mit common/national_focus; lokale Mods wandern zwischen E: und Desktop."""
    for c in candidates:
        if (c / "common" / "national_focus").is_dir():
            return c
    return candidates[0]


# Referenz-Korpus. focus_days = Tage pro cost-Punkt (NDefines.NFocus.FOCUS_POINT_DAYS).
MODS = {
    "bffu": {"root": WORKSHOP / "3765324616", "name": "BFFU 2", "focus_days": 7},
    "ffu": {"root": first_root(LOCAL_MODS / "Florian-Friends-United-FFU", DESKTOP / "Florian-Friends-United-FFU",
                               WORKSHOP / "3197260989"), "name": "FFU", "focus_days": 7},
    "oak": {"root": WORKSHOP / "2566601386", "name": "Hearts of Oak 2", "focus_days": 7},
    "horst": {"root": WORKSHOP / "3516496049", "name": "Horstorical MP 2", "focus_days": 7},
    "vanilla": {"root": VANILLA, "name": "Vanilla", "focus_days": 7},
    "lfr": {"root": MOD_ROOT, "name": "LFR (eigener Stand)", "focus_days": 1},
}

TOKEN = re.compile(
    r"""(?P<nl>\n)|(?P<comment>\#[^\n]*)|(?P<string>"(?:\\.|[^"\\\n])*"?)|(?P<brace>[{}])"""
    r"""|(?P<op>>=|<=|!=|\?=|=|<|>)|(?P<word>[^\s{}=<>\#"]+)|(?P<ws>[^\S\n]+)|(?P<other>.)"""
)


def tokenize(text: str):
    line = 1
    out = []
    for m in TOKEN.finditer(text):
        kind = m.lastgroup
        if kind == "nl":
            line += 1
        elif kind in ("brace", "op", "word"):
            out.append((kind, m.group(), line))
        elif kind == "string":
            s = m.group()
            out.append(("string", s[1:-1] if len(s) > 1 and s.endswith('"') else s[1:], line))
    return out


def parse(text: str) -> list:
    toks = tokenize(text)
    root: list = []
    stack = [root]
    i, n = 0, len(toks)
    while i < n:
        kind, tok, line = toks[i]
        if kind == "brace":
            if tok == "}":
                if len(stack) > 1:
                    stack.pop()
            else:
                blk: list = []
                stack[-1].append((None, None, blk, line))
                stack.append(blk)
            i += 1
            continue
        if kind == "op":
            i += 1
            continue
        nxt = toks[i + 1] if i + 1 < n else None
        if nxt and nxt[0] == "op":
            op = nxt[1]
            if i + 2 < n:
                k2, t2, _ = toks[i + 2]
                if t2 == "{" and k2 == "brace":
                    blk = []
                    stack[-1].append((tok, op, blk, line))
                    stack.append(blk)
                    i += 3
                    continue
                if i + 3 < n and toks[i + 3][1] == "{" and t2 in ("rgb", "hsv", "list", "RGB", "HSV"):
                    blk = []
                    stack[-1].append((tok, op, blk, line))
                    stack.append(blk)
                    i += 4
                    continue
                stack[-1].append((tok, op, t2, line))
                i += 3
                continue
            i += 2
            continue
        if nxt and nxt[1] == "{" and nxt[0] == "brace":
            blk = []
            stack[-1].append((tok, "=", blk, line))
            stack.append(blk)
            i += 2
            continue
        stack[-1].append((None, None, tok, line))
        i += 1
    return root


@functools.lru_cache(maxsize=4096)
def parse_file(path: str) -> list:
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return []
    return parse(text)


# ---------------------------------------------------------------- Block-Helfer
def get(block, key, default=None):
    for k, _, v, _ in block:
        if k == key:
            return v
    return default


def getall(block, key):
    return [v for k, _, v, _ in block if k == key]


def values(block):
    """Bare Werte einer Liste wie { a b c }."""
    return [v for k, _, v, _ in block if k is None and isinstance(v, str)]


def walk(block, path=()):
    """Rekursiv (pfad, key, op, value, line)."""
    for k, op, v, ln in block:
        yield path, k, op, v, ln
        if isinstance(v, list):
            yield from walk(v, path + (k,))


def find_values(block, key):
    return [v for _, k, _, v, _ in walk(block) if k == key and isinstance(v, str)]


def is_block(v):
    return isinstance(v, list)


def to_num(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------- Lokalisierung
LOC_LINE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*(?:#.*)?$')


def load_loc(root: pathlib.Path, lang: str = "english") -> dict:
    out: dict = {}
    base = root / "localisation"
    if not base.is_dir():
        return out
    files = sorted(base.rglob(f"*l_{lang}.yml"), key=lambda p: ("replace" in p.parts, str(p)))
    for f in files:
        try:
            for line in f.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                m = LOC_LINE.match(line)
                if m:
                    out[m.group(1)] = m.group(2)
        except OSError:
            continue
    return out


# ---------------------------------------------------------------- Fokus-Modell
@dataclass
class Focus:
    id: str
    block: list
    file: str
    kind: str = "focus"
    x: int = 0
    y: int = 0
    rel: str | None = None
    line: int = 0
    prereqs: list = field(default_factory=list)  # Liste von OR-Gruppen (AND untereinander)
    mutex: list = field(default_factory=list)
    cost: float = 10.0
    pos: tuple | None = None

    def one(self, key, default=None):
        return get(self.block, key, default)

    @property
    def reward(self):
        r = get(self.block, "completion_reward")
        return r if isinstance(r, list) else []

    @property
    def parents(self):
        return [p for grp in self.prereqs for p in grp]


def make_focus(block: list, file: str, kind: str, line: int) -> Focus | None:
    fid = get(block, "id")
    if not isinstance(fid, str):
        return None
    f = Focus(id=fid, block=block, file=file, kind=kind, line=line)
    f.x = int(to_num(get(block, "x"), 0) or 0)
    f.y = int(to_num(get(block, "y"), 0) or 0)
    rel = get(block, "relative_position_id")
    f.rel = rel if isinstance(rel, str) else None
    f.cost = to_num(get(block, "cost"), 10.0)
    for pre in getall(block, "prerequisite"):
        if isinstance(pre, list):
            grp = [v for k, _, v, _ in pre if k == "focus" and isinstance(v, str)]
            if grp:
                f.prereqs.append(grp)
    for mx in getall(block, "mutually_exclusive"):
        if isinstance(mx, list):
            f.mutex += [v for k, _, v, _ in mx if k == "focus" and isinstance(v, str)]
    return f


@dataclass
class Tree:
    id: str
    file: str
    tags: set = field(default_factory=set)
    focuses: dict = field(default_factory=dict)
    block: list = field(default_factory=list)
    default: bool = False
    shared_refs: list = field(default_factory=list)


def country_tags(country_block) -> set:
    """Tags, für die der Baum gewählt wird (NOT-Blöcke ignoriert)."""
    tags: set = set()

    def rec(blk):
        for k, _, v, _ in blk:
            if k in ("NOT", "not"):
                continue
            if k in ("tag", "original_tag") and isinstance(v, str) and re.fullmatch(r"[A-Z][A-Z0-9]{2}", v):
                tags.add(v)
            elif isinstance(v, list):
                rec(v)

    if isinstance(country_block, list):
        rec(country_block)
    return tags


def resolve_positions(focuses: dict) -> list:
    errors = []

    def res(fid, seen):
        f = focuses[fid]
        if f.pos is not None:
            return f.pos
        if not f.rel or f.rel not in focuses:
            if f.rel:
                errors.append(f"{fid}: relative_position_id '{f.rel}' fehlt")
            f.pos = (f.x, f.y)
            return f.pos
        if f.rel in seen:
            errors.append(f"{fid}: Zyklus in relative_position_id")
            f.pos = (f.x, f.y)
            return f.pos
        px, py = res(f.rel, seen | {fid})
        f.pos = (px + f.x, py + f.y)
        return f.pos

    for fid in focuses:
        res(fid, set())
    return errors


def load_trees(root: pathlib.Path, only_files=None) -> list:
    """Alle focus_tree-Blöcke eines Mods; shared_focus-Verweise (inkl. Nachfahren) eingemischt."""
    nf = root / "common" / "national_focus"
    if not nf.is_dir():
        return []
    files = only_files or sorted(nf.glob("*.txt"))
    trees: list = []
    shared: dict = {}
    for f in files:
        data = parse_file(str(f))
        for k, _, v, ln in data:
            if not isinstance(v, list):
                continue
            if k == "focus_tree":
                t = Tree(id=str(get(v, "id", f.stem)), file=str(f), block=v)
                t.tags = country_tags(get(v, "country", []))
                t.default = get(v, "default") == "yes"
                for k2, _, v2, ln2 in v:
                    if k2 == "focus" and isinstance(v2, list):
                        fo = make_focus(v2, str(f), "focus", ln2)
                        if fo:
                            t.focuses[fo.id] = fo
                    elif k2 == "shared_focus" and isinstance(v2, str):
                        t.shared_refs.append(v2)
                trees.append(t)
            elif k in ("shared_focus", "joint_focus", "focus"):
                fo = make_focus(v, str(f), k.replace("_focus", "") if k != "focus" else "shared", ln)
                if fo:
                    shared[fo.id] = fo
    for t in trees:
        todo = [s for s in t.shared_refs if s in shared]
        added = set()
        while todo:
            sid = todo.pop()
            if sid in added:
                continue
            added.add(sid)
            src = shared[sid]
            clone = Focus(**{k: v for k, v in src.__dict__.items()})
            clone.pos = None
            t.focuses.setdefault(sid, clone)
            todo += [o.id for o in shared.values() if sid in o.parents and o.id not in added]
        resolve_positions(t.focuses)
    return trees


def trees_for_tag(trees: list, tag: str) -> list:
    hits = [t for t in trees if tag in t.tags]
    if not hits:
        hits = [t for t in trees if pathlib.Path(t.file).stem.upper().endswith(tag) or t.id.upper().startswith(tag + "_")]
    return sorted(hits, key=lambda t: -len(t.focuses))


def strip_loc(s: str) -> str:
    """Farbcodes/Icons/Variablen entfernen, damit Namen lesbar bleiben."""
    s = re.sub(r"§.", "", s)
    s = re.sub(r"£\w+\s?", "", s)
    s = re.sub(r"\[[^\]]*\]", "…", s)
    return s.replace("\\n", " ").strip()
