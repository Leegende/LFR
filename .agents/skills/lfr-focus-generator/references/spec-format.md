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
compact: 3              # Äste zusammenschieben (Mindestabstand in Rasterschritten); spätere Blöcke (Exil) mittig darunter
bop: POL_sanation_bop POL_castle_side POL_marshal_side   # id linke rechte Seite für /L /R (BoP selbst als %file)
startup:                # läuft bei Spielstart für das Land
	set_power_balance = { id = POL_sanation_bop left_side = POL_castle_side right_side = POL_marshal_side set_value = 0 }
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

### %icons
```
%icons
w = GFX_focus_POL_the_castle
a1 = GFX_goal_generic_army_artillery
```
Icon je Fokus an einer Stelle (Zeile `icon:` im `%focus` hat Vorrang). Am schnellsten über `iconpick.py`: Liste `id | stichworte` → jedem Fokus ein **anderes** passendes Sprite (Suche auch über die Titel fremder Fokusse, die es benutzen), `--sheet` zum Ansehen.

### %styles (Farb-Stil je Ast — Pflicht bei großen Bäumen)
```
%styles
after_marshal = council        # gilt auch für alle Nachfahren (LFR_council_focus_style)
beck = diplomacy
plan = industry
army = army
wings = air
second = intel_specops
lost = commonwealth
keystone: after_marshal plan army castle heir unity   # nur diese Fokusse (goldene Schlüsselfokusse)
```
Stile: `common/national_focus/00_titlebar_styles.txt` (council, diplomacy, industry, army, air, intel_specops, keystone, commonwealth, crown_royal, soviet …).

### %spirit (Nationalgeist, der durch Fokusse wächst)
```
%spirit army | The Army of the Republic
icon: GFX_idea_POL_marshal_edward_rydz_smigly
start: yes              # yes = ab Spielstart mit den Startwerten; no = erst beim ersten ^army
vars:
	org = army_org_factor -0.05      # alias = modifier startwert
	planning = planning_speed -0.10
```
Belohnung `^army org=0.03 planning=0.05` → Änderungs-Tooltip + `add_to_variable` + Update. Erzeugt Dynamic Modifier und `on_startup`.
Ein großer Baum braucht 3–6 Geister, die mit Nachteilen beginnen und über den Baum zu Stärken werden.

### %unit (Truppen aus Fokussen)
```
%unit cav | Brygada Kawalerii
reg: cavalry_battalion:5          # bataillon:anzahl
sup: engineers_support recon_support
prio: 215 89 45                   # bevorzugte Start-States
xp: 0.35
equip: 1.0
```
`&cav 2` legt Vorlage + 2 Divisionen an; `&cav 1 exile` stellt sie im Exil beim Gastland auf.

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
| `^army org=0.03` | Nationalgeist `%spirit army` ausbauen |
| `*civ 215` / `*arms 40 2` | State (nur wenn eigen): Bauplätze + Fabrik(en); auch `refinery steel fuel infra air aa radar fort coast` |
| `*slots 40 2` | nur Bauplätze |
| `!artillery "Starachowice 75s" 0.5 1` | Forschungsbonus (Kategorie, Name, [bonus=1.0], [uses=1]) |
| `$support_equipment_1_equipment 200` | Ausrüstung ins Lager |
| `&cav 2` / `&cav 1 exile` | Einheit aus `%unit` aufstellen |
| `/L 0.1` / `/R 0.1` | Machtbalance verschieben (`bop:` in %tree) |
| `+idea name` | `show_ideas_tooltip` + `hidden_effect = { add_ideas }` |
| `+timed name 180` | Tooltip, `LFR_idea_duration_180_tt` (Loc wird ergänzt, falls sie fehlt), `add_timed_idea` |
| `~name` | wird überall zur vollen ID (`has_completed_focus = ~cop`) |

## Grafiken, die LFR nicht lädt
LFR ersetzt u. a. `goals.gfx`, `ideas.gfx`, `eventpictures.gfx` und die Porträt-Dateien — Vanilla-Sprites daraus existieren im Spiel nicht von selbst. `build.py` deklariert jedes benutzte Vanilla-Sprite automatisch in `interface/LFR_<TAG>_vanilla_sprites.gfx` (+ `_shine.gfx`); unbekannte Namen brechen ab.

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
| `iconpick.py liste.txt --country TAG --out icons.json` | jedem Fokus ein **anderes** Icon; Vorschlag, **immer ansehen** |
| `iconpick.py --cands "id=stichworte" … --used 01_icons.focus --sheet k.jpg` / `--apply k.json id=3 --into 01_icons.focus` | Kandidaten-Bögen und Auswahl von Hand |
| `iconpick.py --check 01_icons.focus` | doppelte und optisch gleiche Icons |
| `shot.py --file <stage>/…/LFR_focus_TAG.txt --stage <stage> --out x.jpg [--state available] [--crop x0,y0,x1,y1]` | Bild mit echten Spielgrafiken; `--mod lfr --tag GER` zum Vergleich |
| `icons.py stichworte [--country TAG]` | Icons suchen (wenig benutzte zuerst); `--check NAME` |
| `render.py --file F --out bild.png` / `--mod bffu --tag GER` | schnelle Strichzeichnung für den Grundriss |
| `study.py states TAG [--core]` | States, Städte, Gebäude, Ressourcen |
| `study.py country TAG` / `tree MOD TAG` / `focus MOD ID` / `stats` / `original TAG` | Vorbilder studieren |
| `python .agents/scripts/lfr_quick_check.py --files <pfade> --sprites` | Repo-Schnellcheck vor dem Commit |
