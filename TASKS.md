# Arbeits-Checkliste: LFR GER Total Overhaul & Total-War Infantry

## Phase 0: Bestandsaufnahme & Validator
- [x] Bestehenden Mod-Ordner vollständig inventarisieren (alle GER-, Infanterie-, UI- und Cross-Reference-Dateien erfassen)
- [x] `scripts/validate_hoi4.py` erstellen und gegen Vanilla-HOI4-Ordner sowie LFR-Dateien testen
- [x] Erste Bestandsanalyse aller aktuellen Fehler (UI, Techs, Fokusse, Modifikatoren, `error.log`, fehlende DE-Keys) dokumentieren

## Phase 1: UI- & Screenshot-Bugfixes (ohne neue Grafiken)
- [x] Event-/Alert-/Decision-UI-Bugs (`Reform the OKW` in `interface/LFR_GER_okw_scripted_gui.gui` und Inner Circle in `interface/LFR_GER_inner_circle_scripted_gui.gui`) restlos beheben (keine Überlappung, kein abgeschnittener Tooltip, eindeutige Widget-Namen)
- [x] Alle Grafik-Referenzen prüfen: null fehlende Sprites, null neue `.dds`/`.png`/`.tga`-Dateien

## Phase 2: Total-War-Infanterie-Tree & Tech-UI-Reparatur
- [x] `interface/countrytechtreeview.gui` (`infantry_folder`) und `common/technologies/LFR_tech_infantry.txt` koordinatentechnisch entzerren (0 Überlappung zwischen Kacheln und mit 1936–1944-Labels)
- [x] Alle 4 Total-War-Infanterie-Pfade inkl. `street_fighting_kit_technology` mit funktionierenden, LFR-/Vanilla-verifizierten Modifikatoren (`infantry_battalion`, `motorised`, `urban_terrain`/`town`/`metropolis` etc.) und korrektem `start_year` komplett neu implementieren
- [x] Vollständige englische und deutsche Lokalisierung (`l_english` & `l_german`, UTF-8 mit BOM) für alle Infanterie-Techs anlegen

## Phase 3: Deutschland-Architektur, Wirtschaft, BoP & Charaktere
- [x] Alle verbleibenden fehlerhaften/halbfertigen GER-Reste bereinigen und Externe Cross-References sichern
- [x] `common/bop/LFR_GER_bop.txt`, `common/dynamic_modifiers/0_dynamic_modifiers.txt` (GER-Blöcke), `common/ideas/LFR_ideas_GER.txt` und MIO-Integration prüfen/konsolidieren
- [x] Politische Berater, Theoretiker und vordefinierte Generäle (`common/characters/LFR_GER.txt`) sowie `history/countries/GER.txt` überarbeiten

## Phase 4: Deutschland-Fokusbaum, Decisions & LARP-Events
- [x] Vollständigen, übersichtlichen, aber kniffligen 5-Säulen-Fokusbaum (`common/national_focus/LFR_focus_GER.txt`) von Grund auf neu und ohne Koordinaten-Kollisionen schreiben
- [x] Zeitkritische Operations-Missionen, MEFO-/Autarkie-Decisions und Besatzungsentscheidungen (`common/decisions/LFR_decisions_GER.txt`, `common/scripted_effects/LFR_scripted_effects_GER.txt`, `common/scripted_triggers/LFR_scripted_triggers_GER.txt`, `common/on_actions/LFR_on_actions.txt`) abstimmen
- [x] Mehrstufige historische LARP-Events (`events/LFR_events_GER.txt`) mit echten Konsequenzen erstellen/abstimmen
- [x] Komplette `l_english`- und `l_german`-Lokalisierung für alle GER-Fokusse, Decisions, Missionen, BoP, Dynamic Modifiers, Ideas, Charaktere und Events vervollständigen

## Phase 5: End-to-End-Verifikation & Finalisierung
- [x] `python scripts/validate_hoi4.py --check-log` läuft mit Exit-Code `0` (0 Fehler, 0 Warnungen im GER/Inf/UI-Umfang) durch
- [x] `error.log`-Prüfung dokumentiert und alle GER-/Infanterie-/UI-Fehler beseitigt; keine unberührten Nutzer-Dateien (`LFR_SOV*`, `history/states/*`, `gfx/*`) verändert
- [x] Selektiver Git-Commit + Push nach `origin main` (ausschließlich eigene Dateien) und Abschlussbericht erstellen
