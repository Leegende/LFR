# Spec-Format und Werkzeuge

Alle Befehle aus dem Mod-Wurzelordner, in PowerShell oder Bash. In PowerShell vorher `$env:PYTHONIOENCODING='utf-8'`.
`S` = `.agents/skills/lfr-focus-generator/scripts`.

## Ablauf in Befehlen

```powershell
python .agents/skills/lfr-focus-generator/scripts/roll.py POL
```
```powershell
python .agents/skills/lfr-focus-generator/scripts/build.py <scratch>/pol.focus --preview <scratch>/pol.png
```
```powershell
python .agents/skills/lfr-focus-generator/scripts/build.py <scratch>/pol.focus --stage <scratch>/stage
```
```powershell
python .agents/skills/lfr-focus-generator/scripts/lint.py --tag POL --stage <scratch>/stage
```
```powershell
python .agents/skills/lfr-focus-generator/scripts/build.py <scratch>/pol.focus --install
```

Die Spec gehört in den Scratchpad-Ordner, nicht ins Repo. Nach `--install` sind die erzeugten `.txt`/`.yml` die Quelle; spätere Änderungen direkt dort.

## Sektionen

Jede Sektion beginnt mit `%art name | Titel`. Schlüssel stehen am Zeilenanfang (`schlüssel: wert`), Blöcke (`reward:` usw.) folgen eingerückt (Tab). Zeilen mit `#` am Anfang sind Kommentare.

### %tree (genau eine)
```
%tree
tag: POL
prefix: POL_            # Standard: TAG_
id: POL_focus           # Standard: <prefix>focus
name: Polish National Focus
continuous: 50, 1840    # Standard: unter dem Baum
header:
	# Kommentarzeilen oberhalb von focus_tree
extra:
	# zusätzliche Zeilen im focus_tree-Block (z.B. shared_focus = ...)
```

### %focus
```
%focus cop | Sandomierz Furnaces
pos: -3 1 @sanacja      # dx dy relativ zu Fokus; ohne @ absolut
days: 28                # LFR: Fokus dauert genau so viele Tage
icon: GFX_goal_generic_construct_civ_factory   # oder Block „icon:“ mit Bedingungen
style: LFR_industry_focus_style     # optional: text_icon
filters: INDUSTRY STABILITY         # FOCUS_FILTER_ wird ergänzt
req: a, b|c             # a UND (b ODER c)
mutex: d e              # Gegenseitigkeit wird automatisch ergänzt
ai: 14                  # oder Block:
ai:
	factor = 10
	modifier = { factor = 2 has_war = yes }
available:
	has_stability > 0.3
bypass:
	92 = { is_controlled_by = ROOT }
allow:                  # allow_branch
	has_game_rule = { rule = ... option = ... }
select:                 # select_effect
extra:
	cancel_if_invalid = yes
	will_lead_to_war_with = SOV
reward:
	country_event = { id = pol_focus.1 days = 1 }
	add_political_power = 50
```
Ohne `req` ist der Fokus eine Wurzel. Kurze Namen bekommen das Präfix; Namen, die schon mit `XXX_` beginnen, bleiben.

### %skizze (Grundriss, sehr kompakt)
```
%skizze
# name  x  y  [@bezug]  [req=a|b,c]  [mutex=d]  [days=21]  ["Titel"]
w    8 0 "Wurzel"
a1  -4 1 @w req=w mutex=b1
b1   4 1 @w req=w
```
Eine spätere `%focus`-Sektion mit gleichem Namen **erbt** `pos`, `req`, `mutex`, `days` und Titel. So wird zuerst gezeichnet und dann nur noch Inhalt ergänzt. Nur skizzierte Fokusse blockieren `--stage`/`--install`.

### %idea
```
%idea cop_drive | COP Construction Drive
picture: generic_production_bonus   # Sprite GFX_idea_<picture>
category: country       # Standard
allowed:                # Standard: original_tag = TAG
modifier:
	production_speed_buildings_factor = 0.08
extra:
	removal_cost = -1
```
Ergibt `common/ideas/LFR_ideas_<TAG>_focus.txt`.

### %event
```
%event 1 | The Colonels Take the Chair      # -> pol_focus.1
namespace: pol_focus    # optional
type: country_event     # oder news_event
picture: GFX_report_event_generic_read_write
desc: One paragraph of flavor text (events keep their descriptions).
option: Order and continuity.
	add_stability = 0.03
	ai_chance = { base = 60 }
option: Open the door.
	add_political_power = 25
	ai_chance = { base = 40 }
extra:
	major = yes         # z.B. für news_event
```
`is_triggered_only = yes` wird ergänzt. Ergibt `events/LFR_<TAG>_focus_events.txt`.

### %loc
`%loc key | Text` für Tooltips, Tech-Boni-Namen, Opinion-Modifier, Decision-Namen.

### %file
`%file common/decisions/LFR_decisions_POL.txt` – alles bis zur nächsten `%`-Zeile wird unverändert geschrieben (`~name` wird aufgelöst). `.yml`-Dateien erhalten ein BOM. Für Decisions, Kategorien, Dynamic Modifiers, Scripted Effects, Opinion-Modifier, BoP usw.

## Kurzbefehle in Belohnungen

| Zeile | Ergebnis |
|---|---|
| `+idea name` | `show_ideas_tooltip` + `hidden_effect = { add_ideas }` |
| `+timed name 180` | Tooltip, `LFR_idea_duration_180_tt` (Loc wird ergänzt, falls sie fehlt), `add_timed_idea` |
| `~name` | wird überall zur vollen ID (`has_completed_focus = ~cop`) |

## Ausgaben
- `common/national_focus/LFR_focus_<TAG>.txt` (ohne BOM, LF)
- `localisation/english/LFR_<TAG>_focus_l_english.yml` (BOM): alle Fokus-, Ideen-, Event- und `%loc`-Keys, **keine** `*_desc` (außer Event-`.d`)
- Ideen- und Event-Dateien, falls definiert; alle `%file`-Dateien

`--install` bricht bei Layout-Fehlern ab und überschreibt nichts ohne `--force`. `--force` niemals auf einen von Hand bearbeiteten Baum, ohne vorher `git diff` zu prüfen und den Nutzer zu fragen.

## Die anderen Werkzeuge

| Werkzeug | Zweck |
|---|---|
| `roll.py TAG [--n 3 --seed X --lock achse=id]` | Konzept-Würfe; `--history`, `--record` für das Gedächtnis |
| `lint.py --tag TAG [--stage DIR] [--profile lfr|bffu|ffu|oak]` | Referenzen, Syntax, Layout, Loc, Balance, Durchschnitts-Warnungen |
| `icons.py stichworte [--country TAG]` | Icons suchen (wenig benutzte zuerst); `--check NAME` |
| `render.py --file F --out bild.png` / `--mod bffu --tag GER` | Bäume zeichnen (eigene und Vorbilder) |
| `study.py states TAG [--core]` | States, Städte, Gebäude, Ressourcen |
| `study.py country TAG` / `tree MOD TAG` / `focus MOD ID` / `stats` / `original TAG` | Vorbilder studieren |
| `python .agents/scripts/lfr_quick_check.py --files <pfade> --sprites` | Repo-Schnellcheck vor dem Commit |
