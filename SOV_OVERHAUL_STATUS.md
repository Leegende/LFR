# SOV-Overhaul – Arbeitsstand & Plan

Stand: laufende Session, **noch nichts committet**. Alle SOV-Dateien liegen nur lokal im Arbeitsverzeichnis.

## 1. Ziel

Die Sowjetunion soll auf das Niveau der SOV-Bäume von BFFU (278 Fokusse) und FFU (173 Fokusse) kommen:
- breiter Fokusbaum mit echten Trade-offs
- BFFU/FFU-Wirtschaftsmaßstab
- MP-taugliches Pacing
- LARP-Mechaniken: Balance of Power, Paranoia, MIOs, Spezialprojekte, Missionen, Events

Alles läuft mit Präfix `sov_larp_`, nutzt nur vorhandene Vanilla-Grafiken und wird deutsch und englisch lokalisiert.

## 2. Was bereits fertig ist (Dateien im Mod)

| Datei | Inhalt |
| --- | --- |
| `common/scripted_effects/LFR_scripted_effects_SOV.txt` | Start-Setup und die Effekt-Gruppen aus der Liste unter der Tabelle |
| `common/scripted_triggers/LFR_scripted_triggers_SOV.txt` | Front-, Evakuierungs- und Säuberungs-Trigger |
| `common/dynamic_modifiers/LFR_SOV_dynamic_modifiers.txt` | Gosplan (Fünfjahresplan), Rote Armee, WWS, Politbüro/Paranoia, Evakuierung, Überfall-Schock, Partisanen |
| `common/bop/LFR_SOV_bop.txt` | Balance of Power „Parteiapparat & NKWD ↔ Stawka & Offizierskorps“, mit Bonapartismus- und Terror-Events |
| `common/modifiers/LFR_SOV_static_modifiers.txt` | BoP-Drifts (Terror, Krieg, Kommissare, Einheit der Führung) |
| `common/country_leader/LFR_SOV_traits.txt` | 24 Berater- und Oberkommando-Traits |
| `common/characters/LFR_SOV.txt` | ca. 40 Charaktere: Berater, Marschälle, Generäle, 7 Wissenschaftler |
| `history/countries/SOV.txt` | Rekrutierung der neuen Charaktere |
| `common/military_industrial_organization/organizations/LFR_SOV_organization.txt` | 7 MIOs (siehe unten) |
| `common/special_projects/projects/LFR_SOV_projects.txt` | 7 Spezialprojekte (siehe unten) |
| `common/national_focus/LFR_focus_SOV.txt` | Fokusbaum, **wird gerade erweitert** |
| `common/decisions/LFR_decisions_SOV.txt` + `categories/LFR_decision_categories_SOV.txt` | 7 Kategorien (siehe unten) |
| `events/LFR_events_SOV.txt` | 36 Events (siehe unten) |
| `common/on_actions/LFR_SOV_on_actions.txt` | Start-Setup, Überfall-/Präventivschlag-Erkennung, Paranoia-Denunziationen, Sorge, Kiew |
| `common/opinion_modifiers/LFR_SOV_opinion_modifiers.txt` | 5 Meinungsmodifikatoren |
| `interface/LFR_SOV.gfx`, `interface/LFR_SOV_goals_shine.gfx` | 185 Sprites, alle auf vorhandene Vanilla-Texturen geprüft |

**Effekt-Gruppen in den Scripted Effects:**
- Paranoia-System (0–100)
- Säuberungswellen und Rehabilitierung
- Industrie-Evakuierung
- Überfall-Schock
- Pakt-Vertrauen
- Kampfbereitschaft
- Molotow-Ribbentrop-Pakt

**MIOs:** KhPZ/Morosow, Kirow/Tankograd, Iljuschin, MiG, Tupolew (Scharaschka), Tula/Ischewsk, Grabin.

**Spezialprojekte:** T-34, KW/IS, Katjuscha, Il-2, BI-1, Redut, Atomprojekt.

**Entscheidungskategorien:**
- Politbüro/BoP
- Säuberung & Rehabilitierung
- Scharaschki
- Verteidigungslinien & Kampfbereitschaft
- 11 Evakuierungen
- Winterkriegs-Mission
- Missionen des Großen Vaterländischen Kriegs plus Verbrannte Erde

**Events nach Themen:**
- Schauprozesse und Jeschow
- Denunziationen und Bonapartismus
- Kiew und Pawlow
- Finnland und Winterkrieg
- Pakt mit Deutschland und News-Event
- Bessarabien und Baltikum
- Dreiergespräche
- Sorge, Überfall und Tribunal
- Leningrad, Moskau und Stalingrad
- Koschkin

### Generator (wichtig)
Fokusbaum, Entscheidungen, Events, GFX und Lokalisierungsquellen werden per Python-Generator erzeugt:
`C:\Users\leegende\AppData\Local\Temp\claude\s\150878407044\scratchpad\sovgen\`

| Datei | Zweck |
| --- | --- |
| `fh.py` | Helfer |
| `f1`–`f4` | Fokus-Module |
| `gen_focus.py` | Fokusbaum erzeugen |
| `gen_decisions.py` | Entscheidungen erzeugen |
| `gen_events.py` | Events erzeugen |
| `gen_gfx.py` | GFX erzeugen |

⚠️ Der Ordner ist temporär und kann bei Neustart oder Bereinigung verschwinden. Vor dem Commit verschiebe ich den Generator nach `tools/sov_generator/` im Repo.

## 3. Was gerade in Arbeit ist: Fokusbaum auf BFFU/FFU-Niveau

### Ergebnis der Analyse

| | BFFU SOV | FFU SOV | LFR SOV bisher |
| --- | --- | --- | --- |
| Fokusse | 278 | 173 | 92 |
| Kosten (Wochen) | meist 3–5, oft 1–2 | meist 5/3 | nur 5/10 |
| Fabriken aus Fokussen | +100 Mil / +62 Civ | +84 Mil / +71 Civ | +10 Mil / +8 Civ |
| Forschungsslots | +3 | +2 | 0 |

Startwerte in LFR: SOV hat 125 Civ, 75 Mil und nur 2 Forschungsslots. GER hat 4 Slots.

### Umbau (teilweise geschrieben, noch nicht generiert)

**Neues Layout:** Die bisherigen Zweige werden nach rechts verschoben, damit Platz für neue Zweige entsteht. Geplant sind rund **175 Fokusse**.

**Erledigt:**
- Industrie-Belohnungen auf BFFU/FFU-Maßstab hochgesetzt. Das ergibt Pakete von +2 bis +6 Fabriken je Fokus, abhängig vom West- oder Ural-Pfad.
- `f4_politics_economy.py` mit 32 neuen Fokussen, nach Zweig:

| Zweig | Neue Fokusse |
| --- | --- |
| Politik | NKWD-Divisionen, Stawka-Vertreter, Kriegsräte, Kurzer Lehrgang, Komsomol, Osoawiachim, XVIII. Parteitag; drei sich ausschließende Stalin-Titel |
| Leichtindustrie & Gesellschaft (10 Fokusse) | Konsumgüter vs. Rationen, Handelsmonopol vs. ausländische Ingenieure, neuer Sowjetmensch, Frauen in der Industrie |
| Industrie | Geschlossene Forschungsstädte (+1 Slot), Akademie, gezielte Forschung vs. breite Forschung (+1 Slot), Traktorenwerke, Verstädterung, Stahl, Kaukasus- und Ural-Erze, Kraftzentren, Elektrifizierung, Kriegswirtschaft |

**Noch zu schreiben:**
- `f5`: Infanterie- und Ausrüstungszweig (Gewehre, Panzerabwehr, Lkw, Eisenbahntruppen, Lagerbestände). Dazu ein Kommandeurszweig mit Unit-Leader-Traits für Schukow, Rokossowski, Konew, Watutin, Goworow, Tschuikow, Merezkow und Malinowski. Außerdem Durchbruchsartillerie, 7 WWS-Fokusse und 4 Rüstungsfokusse.
- `f6`: 4 Außenpolitik-Fokusse, darunter Sowjetisierung der neuen Gebiete und Stalin-Linie vs. Gegenschlagsplan. Dazu 16 Kriegsfokusse, kurz und datumsgebunden: Verteidigung von Leningrad, Stalingrad und Wolga, Befehl 270, verkürzte Ausbildung, zweite Mobilisierungswelle, Ural-Werke, Panzer-Massenproduktion, Lend-Lease und Nordmeer-Geleitzüge, Winter-Gegenoffensive, Lehren aus 1941, Kursk.
- Neuer temporärer Dynamic Modifier „Winter-Gegenoffensive“.
- Kosten-Overrides im BFFU-Stil: Krieg 1–2 Wochen, Politik 2–3, Standard 5, Großprojekte 10.

## 4. Was ich als Nächstes machen will

1. **Fokusbaum fertigstellen:** `f5` und `f6` schreiben, `gen_focus.py` auf Verschiebung, Overrides und Icons erweitern, neu generieren.
2. **Layout rechnerisch prüfen:** Positionskollisionen, Linien durch fremde Boxen, symmetrische Mutex, Prereqs oberhalb. Die Position des Continuous-Focus-Panels anpassen.
3. **Lokalisierung DE + EN komplett** (`localisation/german|english/LFR_SOV_l_*.yml`, UTF-8 mit BOM):
   - Fokusse, Entscheidungen, Events
   - Charaktere, Traits, MIOs, Projekte
   - DMs, BoP, Tooltips, Bedrohungen, Meinungsmodifikatoren
4. **Validator** `tools/validate_hoi4.py`, prüft:
   - Klammern
   - Sprite- und Texturexistenz
   - Modifikatornamen
   - Tech-Kategorien
   - State-, Provinz- und Charakter-IDs
   - Event- und Entscheidungsreferenzen
   - Lokalisierung in beiden Sprachen
   - Fokus-Layout

   Ziel: **0 Fehler**.
5. **Infanterie-Techtree und Event-/Alert-UI** aus dem Antigravity-Paket nur prüfen und berichten. Beides wurde in früheren Commits schon überarbeitet.
6. **Committen und pushen:** nur die eigenen SOV-Dateien plus den Generator unter `tools/`. Fremde Änderungen bleiben unangetastet (Gebäude, `history/states`, Interface-Dateien der anderen Session). Keine temporären Dateien, kein Force-Push.

## 5. Offene Punkte / Hinweise für dich

- **Balance GER ↔ SOV:** Der LFR-GER-Baum gibt nur +20 Mil / +5 Civ aus Fokussen. Mit BFFU/FFU-Werten wird SOV deutlich stärker. Eventuell sollte GER nachgezogen werden.
- **Forschungsslots:** SOV hat in LFR nur 2 Basis-Slots (GER 4). Der Baum gibt bis zu +2. Den Startwert habe ich nicht geändert.
- **Pacing:** Der ursprüngliche Prompt wollte 35/70-Tage-Fokusse. Ich nutze jetzt wie BFFU/FFU gemischte 7–70 Tage. Das Grundpaket bleibt 35, Großprojekte 70.
- **Keine Rote Flotte / kein Rubin-MIO:** LFR hat keine Schiffe, nur Konvois.
- **Vorgefundene Fehler außerhalb von SOV:** Bei `GER_armament_genius` stehen doppelte Zeilen. Einige generische LFR-MIOs nutzen undefinierte Icons.
- **Testen:** HOI4 muss neu gestartet werden, Lokalisierung und GUI laden nicht per Hot-Reload.
