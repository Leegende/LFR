# LFR HOI4 – Projekt- & KI-Leitregeln

## 1. Projekt-Kontext & Feste Pfade (nicht neu suchen)
- **Projekt**: HOI4 `1.20.*` TFB-/BFFU-like Total-Conversion-Map-Mod **LFR** (`replace_path`-Isolation, reine Europa-Karte).
- **19 Spiel-Tags**: `BUL`, `CAN`, `DMZ`, `ENG`, `FIN`, `FRA`, `GER`, `GRE`, `HUN`, `IRE`, `ITA`, `POL`, `ROM`, `SOV`, `SPD`, `SPR`, `SWE`, `UAC`, `YUG` (+ dynamische Tags `D01`–`D20`).
- **Kartenumfang**: `17.122+` Provinzen, `578+` States, `112` Strategic Regions (`4096×3072`).
- **Feste Pfade**:
  - Mod-Root: `C:/Users/leegende/Documents/Paradox Interactive/Hearts of Iron IV/mod/LFR`
  - Vanilla HOI4: `C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV`
  - Error-Log: `C:/Users/leegende/Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log`
  - Steam Workshop (`C:/Program Files (x86)/Steam/steamapps/workshop/content/394360/`): `3765324616` (BFFU 2), `3819328016` (Total War Mod Patch), `2559317737` (TFB), `3703391598` (Italian TFB Addon), `3851402598` (Map Immersion Overhaul)
  - Lokale Referenz-Mods (`E:/Paradox Interactive/Hearts of Iron IV/mod/`): `BFFU-DEV`, `Florian-Friends-United-FFU`, `Leegende-Micro-Mod`
  - Repo-Tools: `.agents/scripts/lfr_quick_check.py`, `.agents/scripts/lfr_audit_all_tags.py`, `.agents/scripts/install_git_hooks.py`, `.agents/mcp/lfr_mcp_server.py`, `justfile` (`just changed`, `just audit`, `just loc`, `just map-quick`, `just errors`, `just cwtools`), `scripts/validate_hoi4.py`, `tools/sync_terrain_bmp.py` (`Terrain_Sync_Tool.bat`)
  - Lokale CLI-Tools: `rg`, `fd`, `gh`, `uv`, `jq`, `just`, `delta`, `difft`, `magick`, `ffmpeg`, `pwsh`, `texconv`, `cwtools_cli` (`~/.lfr-tools/bin/`)

## 2. Verbindliche Regeln (ohne Ausnahme)
- **TFB-/BFFU-Design- & Balance-Standard**: LFR ist ein **TFB-/BFFU-like Mod** (`BFFU-DEV` / `BFFU 2` [`3765324616`] / `TFB` [`2559317737`]). Für Einheiten-Stats (`combat_width`, `max_organisation`, `max_strength`, `need`, `manpower`, `supply_consumption`, `supply_consumption_factor`, Terrain-Modifikatoren, `group = artillery`), Equipment-Werte, Doktrinen und Balance gelten **unskalierte BFFU-/TFB-Werte** — niemals Vanilla-HOI4-Standardwerte verwenden oder eigenmächtig runterskalieren. Bei Übernahmen aus BFFU/TFB ausschließlich IDs/Archetypes/Categories sowie `dense_urban` → `metropolis` auf LFR-Vokabular mappen.
- **Aktive Dateien direkt bearbeiten**: Niemals `*_fixed`, `*_backup` oder `*_new` im Repo belassen.
- **Keine neuen Grafiken ohne Auftrag**: Keine neuen `.dds`/`.png`/`.tga` erstellen, sofern nicht explizit verlangt; Sprites vorab per `lfr_quick_check.py --find-sprite` prüfen.
- **Verifiziertes Vokabular**: Modifikatoren, Subunits (`common/units/*.txt`), Categories (`common/unit_tags/00_categories.txt`) und Terrains (`common/terrain/00_terrain.txt`) vor Verwendung per `lfr_quick_check.py --check-mod` verifizieren — niemals raten (ungültige Keys verwirft HOI4 lautlos).
- **Lokalisierung (UTF-8 mit BOM)**: Keine rohen Keys; `localisation/english/` immer vollständig pflegen (`localisation/german/` optional, sofern angelegt/angefordert). Keine Vanilla-Key-Kollisionen (sonst `replace/`).
- **Keine Flavor-Descriptions (`*_desc`)**: Niemals Flavor-/Fließtext-Beschreibungen (`*_desc`) für Decisions, Decision-Categories, Fokusse, Ideas/National Spirits/Concerns/Laws, Technologien, Dynamic/Static Modifiers, Subunits, Equipment, Raids, Special Projects, Faction Goals/Manifests/Rules, Ressourcen oder Traits erstellen. Eigene `*_desc`-Keys weglassen; bei Vanilla-Fallbacks oder explizit per `desc =` / `description =` im Skript referenzierten Keys auf `""` setzen (Vanilla-Keys in `localisation/english/replace/`). Nur Event-Texte (`.d`), Game-Rule-Optionen (`RULE_*_DESC`) und funktionale Effekt-/Steuerungs-Tooltips (`*_tt`, `EFFECT_*`, `TRIGGER_*`) bleiben gepflegt.
- **Tooltip-Formatierung (LFR Vanilla+)**: Niemals `\t`-Tabs verwenden (`cg_16b` rendert `\t` mit `0 px`). Alle Modifier-Display-Keys in `replace/LFR_override_*.yml` beginnen bereits mit `§g   -§! ` (Leerzeichen **innerhalb** von `§g`, da HOI4 C++ führende ASCII-Leerzeichen auf Zeile 1 von `$DESC$` trimmt) — bei `$MODIFIER_*$`-Referenzen daher **niemals** ein zweites `§g-§! ` voranstellen (Ebene 1: `"$MODIFIER_...$: ..."`, Ebene 2: `"    $MODIFIER_...$: ..."`). Eigene Bullets nutzen `§g   -§! ` (Ebene 1) bzw. `§g       -§! ` (Ebene 2); 1 Leerzeichen nach Standard-27px-Icons (`£icon Text`), 2 Leerzeichen nur nach `£trigger_no  `, `£trigger_yes  `, `£*_inline  `, den 4 schmalen Research-Icons und `£ctrl  `/`£b  `; führendes `\n` vor `Modify §Y...§! by:` und `§GAvailable§! as`. Sichtbare `add_ideas` / `add_timed_idea` in Spieler-Effekten stets als `show_ideas_tooltip = <id>` (+ `custom_effect_tooltip = LFR_idea_duration_<N>_tt` bei zeitlich begrenzten Ideas) vor `hidden_effect = { ... }` kapseln. Vollständige Templates stehen im Skill `lfr-localisation`.
- **Events bei Foci immer als erstes**: In Fokus-`completion_reward`-Blöcken stehen sichtbare Event-Aufrufe (`country_event` / `news_event` samt direkt zugehörigem `custom_effect_tooltip = *_event_tt` bzw. Event-`if`/`else`-Block) immer an erster Stelle.
- **Tank-Design-Spawn-Ins ohne reguläre Tech-Freischaltung**: Fokus-, Event- und Scripted-Effect-Panzer-Spawn-Ins per `create_equipment_variant = { type = <chassis> allow_without_tech = yes modules = { ... } }` spawnen — **niemals** `set_technology` für das reguläre Basis-Chassis oder unerforschte Module im Spawn-Effekt mitvergeben, damit unerforschte Chassis/Module nicht regulär für neue Designs freigeschaltet werden. (Ausnahme: reguläre 1936-Start-Varianten in `history/countries/*.txt`.)
- **Keine Platzhalter**: Niemals `...`, `# TODO` oder Auslassungen in HOI4-Skripten.
- **Fehler dauerhaft festhalten (Lessons Learned)**: Sobald der Nutzer einen Fehler ankreidet oder korrigiert, die konkrete Ursache + verbindliche Gegenregel sofort dauerhaft notieren — projektweite Regeln in `AGENTS.md`, domänenspezifische Fallen in `.agents/rules/hoi4-validation.md` oder dem passenden Skill unter `.agents/skills/*/SKILL.md` — und den Eintrag kurz bestätigen, damit derselbe Fehler in zukünftigen Sessions nicht erneut passiert.
- **Git- & Parallel-Session-Sicherheit**: Der Nutzer editiert teils parallel (`LFR_SOV*`, `history/states/*`, `map/*`, `gfx/*`, `LFR_3d_world_events*`). Niemals fremde Änderungen überschreiben, stagen oder zurücksetzen. Niemals `git add .`/`-A` oder `git push --force`. Nach verifizierten eigenen Änderungen explizit nur eigene Dateien committen und nach `origin main` pushen.
- **Windows PowerShell 5.1**: Kein `&&`/`||` (nutze `;`), keine POSIX-Flags (`grep`, `head -n`, `rm -rf`).

## 3. Effiziente KI-Arbeitsweise (Token- & Kontext-Disziplin)
1. **Skill-First (Progressive Disclosure)**: Vor Arbeiten in einer Domäne zwingend zuerst die passende `SKILL.md` in `.agents/skills/` lesen.
2. **Große Dateien nie komplett einlesen**: `map/buildings.txt`, `map/definition.csv`, `interface/countrytechtreeview.gui`, `common/technologies/*.txt` und `error.log` ausschließlich gezielt per `lfr-hoi4` MCP-Server (`.agents/mcp/lfr_mcp_server.py`), `rg`, Python oder `.agents/scripts/lfr_quick_check.py` auswerten.
3. **Numerisch vor Visuell**: Koordinaten, UI-Bounds und Überlappungen zuerst rechnerisch in Python prüfen. Bilder nur bei Bedarf auf max. 1024 px JPEG skaliert und maximal einmal laden.
4. **Operationen bündeln**: Analyse, Transformation und 0-Fehler-Validierung in kompakte Python-Läufe bündeln; kurze `stdout`-Zusammenfassungen ausgeben; `git log -n 5 --oneline` statt langer Logs.
5. **Gezielte Delegation**:
   - `research`-Subagent für breite Referenz-Mod- oder Codebase-Analysen über viele Dateien.
   - `run_workflow` für Multi-Nation-/Multi-Datei-Fan-Outs (z. B. über alle 18 Tags).
   - Direkte Bearbeitung für fokussierte Einzelmodule.

## 4. Skill-Routing (`.agents/skills/`)
| Aufgabe / Domäne | Skill | Wann laden |
| :--- | :--- | :--- |
| Validierung & `error.log`-Triage | `hoi4-overhaul-loop` | Nach jeder Code-, Tech-, Fokus-, UI- oder Loc-Änderung |
| Fokusse, Länder, BoP, Balance | `lfr-focus-and-country` | Fokusbaum, Decisions, Events, Ideas, Charaktere, BFFU-Balance |
| Neue Fokusbäume / große Äste („/focus-tree TAG“) | `lfr-focus-generator` | Neuer Baum, großer Ast, Variation statt Durchschnitt (Würfel, Grundrisse, Linter) |
| Tech-Trees, Subunits, Module | `lfr-tech-and-units` | `common/technologies/`, `common/units/`, Small-Techs, Modellnamen |
| Karte, Provinzen, Häfen, Flüsse | `lfr-map-and-buildings` | `map/*`, `history/states/`, `buildings.txt`, `rivers.bmp`, `terrain.bmp` |
| UI (`.gui`), `bgfx`, 3D & Sprites | `lfr-ui-3d-and-gfx` | `interface/*.gui`/`.gfx`, `ambient_object.txt`, `.mesh`, `bgfx`-Fehler |
| Lokalisierung & EN/DE-Sync | `lfr-localisation` | `localisation/**/*.yml`, UTF-8 BOM, Key-Parität, `replace/` |
| Sicherer Commit & Push | `lfr-git-safe-ship` | Abschluss jedes geprüften Arbeitspakets |
