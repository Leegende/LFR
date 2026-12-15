# LFR Germany Focus Tree – Designstudien (BFFU-/OAK-DNA)

**Status:** Konzeptstudie, Stand 15.12.2026  
**Grundlage:** aktueller LFR-Arbeitsstand (231 Fokusblöcke = 203 Hauptbaum-Fokusse + 28 OKW-Karten) sowie die lokalen Fassungen von BFFU 2, BFFU-DEV und Hearts of Oak 2 (OAK).  
**Wichtig:** In dieser Studie wurden **keine aktiven Spieledateien** geändert. Der Germany-Baum wird parallel bearbeitet; die Varianten sind Entscheidungsgrundlagen für die anschließende Umsetzung.

**Visuelle Boards:** [index.html](index.html) · Einzel-SVGs: [Ist-Zustand](ist_zustand.svg), [Variante A](variante_a_triptychon.svg), [Variante B](variante_b_doppelkern.svg), [Variante C](variante_c_tiefenachse.svg)

---

## 0. Kurzfassung

Der bestehende LFR-Germany-Baum ist inhaltlich bereits sehr reich: 203 Hauptbaum-Fokusse, 67 Mehrfach-Voraussetzungen, 46 mutually-exclusive-Paare, 24 Country-Event- und 7 News-Event-Aufrufe. Visuell und strukturell fehlt ihm aber genau das, was die Referenzbäume so lebendig macht:

- **Kein klarer Einstieg:** vier lose Startpunkte, drei davon auf y=7.
- **Ein dominanter OKW-Beraterfächer:** sieben parallele Zweige über 40 Spalten, dazwischen 28 OKW-Karten mit 90–180 Tagen Laufzeit.
- **Keine asynchronen Werkzeuge:** 0 dynamische Fokusse, 0 Bypässe, 0 Suchfilter, nur 38 Custom-Tooltips und ein Inlay.
- **Zu wenige Bypässe und Tooltips:** Spieler kommen an historischen Fokussen hängen, wenn die Welt ihnen zuvorkommt; Zusammenhänge erschließen sich erst durch Anklicken.

Die drei Varianten beheben das auf unterschiedliche Weise:

| | **A · Drei-Flügel-Triptychon** | **B · Doppelkern & Kriegskabinett-Hub** | **C · OAK-Tiefenachse** |
|---|---|---|---|
| Leitbild | BFFU-Hybrid, ein neuer Root, vier Flügel | maximale BFFU-DNA, zwei Startkerne, ein Hub, vier Theaterschienen | OAK-Tiefe, ein Root, kompakte Achse |
| Neue Fokusse (Ziel) | +25–33 | +52–65 | +12–22 |
| Asynchrone Inseln | Reichsreform, MEFO-Krise, Kriegswende, optionale Alternativpfade | zusätzlich Kriegskabinett/Theaterstäbe, Heimatfront | Reichsreform, MEFO-Krise, Kriegswende |
| Aufwand | mittel | hoch | niedrig–mittel |
| Empfehlung | **★ erste Wahl** | für maximale BFFU-Optik | für schnellen, sauberen Umbau |

**Empfehlung:** Variante A umsetzen; die Theaterstäbe aus B können später als optionale Erweiterung nachgezogen werden.

---

## 1. Referenzanalyse: BFFU 2, BFFU-DEV und Hearts of Oak 2

### 1.1 Kennzahlen

| Messgröße | BFFU 2 GER | BFFU 2 ENG | OAK 2 GER | OAK 2 ENG | LFR GER · Ist |
|---|---:|---:|---:|---:|---:|
| Fokusblöcke | 260 | 186 | 157 | 97 | 231 = 203 + 28 |
| Startpunkte | 6 | 4 | 6 | 1 | 4 |
| Ausdehnung x / y | −55…69 / 0…15 | −18…80 / 0…13 | −24…36 / 0…16 | 1…42 / 0…15 | −6…42 / 0…19 |
| `relative_position_id` | 253 | 184 | 155 | 96 | 187 (159 Hauptbaum) |
| Mehrfach-Voraussetzungen | 63 | 34 | 41 | 22 | 67 |
| Mutually Exclusive | 50 | 21 | 20 | 8 | 46 |
| Bypässe | 14 | 29 | 16 | 5 | **0** |
| dynamische Fokusse | 1 | 2 | 1 | 0 | **0** |
| `allow_branch` | 0 | 3 | 0 | 0 | **0** |
| Suchfilter | 229 | 28 | 0 | 0 | **0** |
| Custom-Tooltips | 496 | 216 | 150 | 61 | 38 |
| Country-Event-Aufrufe | 41 | 18 | 10 | 5 | 24 (+7 News) |
| Inlay-Fenster | 2 | 0 | 0 | 0 | 1 |

*Quellen: lokale Workshop-Dateien 3765324616 (BFFU 2) und 2566601386 (Hearts of Oak 2), BFFU-DEV unter `E:\Paradox Interactive\Hearts of Iron IV\mod\BFFU-DEV`, aktueller LFR-Arbeitsstand. BFFU-DEV und BFFU 2 sind beim Germany-Baum nahezu identisch (257 vs. 260 Blöcke).*

### 1.2 Was BFFU besonders macht

- **Masse mit Rhythmus:** 260 Blöcke, aber 253 relative Positionierungen. Die vielen kleinen Fokusse (Kosten 2,0 / 2,9 / 3,6 / 4,3 / 4,4) wirken als Taktgeber zwischen großen Fokussen.
- **Echte Mehrfachwurzeln:** sechs Startpunkte, die nicht künstlich verbunden werden. Der Baum liest sich wie ein Netz aus mehreren Kriegsschauplätzen und Machtzentren.
- **UI als Teil des Baums:** zwei Inlay-Fenster, 21 Text-Icon-Karten, 229 Suchfilter, 496 Custom-Tooltips. Der Spieler wird nicht nur belohnt, sondern geführt.
- **Dynamik und Abkürzungen:** 14 Bypässe, ein leadersensitiver dynamischer Fokus mit wechselndem Icon, 41 Country-Event-Aufrufe. Fokusse sind Startpunkte für Events und Decisions, nicht nur Modifier-Pakete.
- **Beispiel:** `GER_fuhrerprinzip` ist ein dynamischer Fokus; `GER_goring_plan` arbeitet mit `show_ideas_tooltip`, `custom_effect_tooltip` und Variablen (z. B. `GER_days_till_plunder`), statt nur Boni zu stapeln.

### 1.3 Was OAK besonders macht

- **Tiefe statt Breite:** OAK Germany hat 157 Blöcke, OAK UK 97 Blöcke. Das ist deutlich weniger Material, aber jedes Element sitzt; die y-Spannen reichen bis 16 bzw. 15.
- **Ein Erzählstrang:** OAK UK kommt mit einem einzigen Root aus. 22 Mehrfach-Voraussetzungen erzeugen trotzdem Verzweigungen und Wiedereinstiege.
- **Entscheidungsgetriebene Schienen:** Fokusse mit `available = always no` und `custom_effect_tooltip = GER_decision_focus_tt` dienen als Platzhalter für Entscheidungen; die eigentliche Mechanik läuft über Decisions.
- **Bypässe und Tooltips:** 16 Bypässe (GER) bzw. 5 (UK), 150 bzw. 61 Custom-Tooltips. Auch ein kleiner Baum bleibt so robust gegen eine abweichende Weltlage.
- **Shared Focuses:** OAK UK nutzt 7 `shared_focus`-Verweise für Commonwealth-/Raj-Inhalte.

### 1.4 Übertragbare Techniken

| Technik | Vorbild | Konkrete Anwendung in den LFR-Varianten |
|---|---|---|
| Mehrere Startachsen | BFFU (6/4 Roots), OAK (6/1 Roots) | A: ein neuer Root mit 4 Flügeln; B: 2 neue Kerne; C: 1 Root mit tiefer Achse |
| Asymmetrische Seitenarme | BFFU, OAK | Fokusse beginnen nicht alle auf derselben y-Ebene; Beraterfächer werden in 2 Staffelreihen geteilt |
| Kleine Brücken-Fokusse | BFFU (Kosten 2–4) | Neue 3–5-Wochen-Fokusse an Reform-, MEFO- und Theater-Gates |
| OR-Konvergenz | BFFU (mehrere Fokusse in einem `prerequisite`-Block) | `GER_fuehrerstaat_konsolidiert` führt die drei Reformpfade zusammen |
| Bypässe | BFFU 29/14, OAK 16/5 | 8–12 historische Fokusse (Rheinland, Anschluss, München, Memel, Polen, Frankreich, Skandinavien, Balkan) |
| Dynamische Fokusse | BFFU `GER_fuhrerprinzip` | „Führerstaat“ und „Kriegskabinett“ mit BOP-/Leader-abhängigem Icon und Ziel |
| Inlay-Fenster | BFFU (2 Inlays) | Neues Führungsstab-Inlay für die 28 OKW-Karten; Alt-Inlay bleibt |
| Suchfilter & Tooltips | BFFU (229/496) | `search_filters` für alle neuen Fokusse; Erklär-Tooltips für Wahlfolgen |
| Events & Decisions | BFFU 41 Events, OAK Decision-Fokusse | Neue Eventkette ab `lfr_ger.43`; Reform-, MEFO- und Theater-Entscheidungen |
| Balance of Power / Dynamic Modifier | LFR-Kernsystem | Jede Reformweiche verschiebt `GER_power_balance`; neue Dynamic-Modifier für Führerstaat/Kriegskabinett |

---

## 2. Ist-Zustand des LFR-Germany-Baums

### 2.1 Bestand und Topologie

- **231 Fokusblöcke:** 203 Hauptbaum-Fokusse + 28 OKW-Karten (Kosten 90/120/150/180, `text_icon = GER_inner_circle_focus_style`).
- **Vier Wurzeln:** `GER_appoint_the_okw` (18,0), `GER_four_year_plan` (2,7), `GER_rhineland` (18,7), `GER_totaler_krieg` (34,7).
- **Vier Inhaltswelten:**
  - **OKW/Inner Circle:** 60 Fokusse inkl. sieben Beraterzweige.
  - **Wirtschaft:** 51 Fokusse um Vierjahresplan, MEFO, Autarkie, Ruhr.
  - **Außenpolitik/Expansion:** 46 Fokusse von Rheinland bis Osteuropa.
  - **Totaler Krieg:** 42 Fokusse um Rüstung, Wunderwaffen, Volkssturm.
  - **4 Mehrfach-Wurzel-Fokusse** verbinden Totaler Krieg und Expansion.
- **Ausdehnung:** x = −6…42, y = 0…19. 187 `relative_position_id`-Verwendungen.
- **Events/Entscheidungen:** 24 Country-Event-Aufrufe, 7 News-Event-Aufrufe, 2 Missions-Aktivierungen, 1 Inlay-Fenster, 36 gesetzte Country-Flags.

### 2.2 Stärken

- Der Baum ist inhaltlich schon jetzt einer der größten der Referenzfamilie.
- 67 Mehrfach-Voraussetzungen und 46 MX-Paare zeigen, dass die inhaltliche Verwobenheit bereits angelegt ist.
- Die BOP (`GER_power_balance`), der MEFO-Dynamic-Modifier und die OKW-/Inner-Circle-Mechanik sind vorhanden und können von neuen Modulen direkt mitgenutzt werden.
- Alle 38 Custom-Tooltips und 31 Event-Aufrufe belegen, dass LARP-Erzählung gewollt ist.

### 2.3 Schwächen

1. **Der Baum beginnt nicht oben.** Drei von vier Wurzeln liegen auf y=7 und sind mit dem oberen OKW-Baum nicht verbunden. Das wirkt wie vier nebeneinandergelegte Bäume.
2. **Der OKW-Fächer ist zu breit und zu flach.** Sieben parallele Beraterzweige auf y=1, jeweils mit vier OKW-Karten darunter, erzeugen eine 40-Spalten-Wand.
3. **Die OKW-Karten sind eine zweite, konkurrierende Ebene.** Sie liegen als graue 90–180-Tage-Karten zwischen dem Hauptbaum, obwohl sie inhaltlich in ein Inlay gehören.
4. **Keine asynchronen Werkzeuge.** 0 dynamische Zweige, 0 Bypässe, 0 Suchfilter. Bei einer abweichenden Weltlage bleiben Fokusse hängen; die historische Kette ist nicht gegen ein „zu spät“ abgesichert.
5. **Die Tooltip-Erzählung ist dünn.** 38 Custom-Tooltips gegenüber 496 bei BFFU Germany. Vor allem neue Entscheidungen brauchen Erklärung, sonst wirken sie wie zufällige Boni.
6. **Historische Bypässe fehlen.** Rheinland, Anschluss, München, Memel, Polen, Weserübung, Fall Gelb usw. können in einem LARP-Spiel bereits erledigt sein, bevor der Fokus kommt.
7. **Inhalte sind nicht in asynchrone Inseln gegliedert.** Alles hängt in denselben langen Ketten; es gibt keine optionalen Nebenwege mit eigenem Startpunkt.

---

## 3. Gemeinsame neue Bausteine

Alle Bausteine sind additiv. Keine bestehende Fokus-ID wird gelöscht oder umbenannt. Die neuen IDs sind Arbeits-IDs; sie wurden gegen die 231 vorhandenen GER-Fokus-IDs geprüft und sind frei.

### 3.1 Neue Fokus-Module

| Baustein | Neue Fokusse (Arbeitstitel) | Inhalt / Aufgabe | A | B | C |
|---|---|---|---|---|---|
| Neuer Einstieg | `GER_auftrag_des_fuehrers` (A), `GER_aufruestung_1936` + `GER_revision_1936` (B), `GER_machtuebernahme` (C) | Klarer Einstieg, initial_show_position | ✅ | ✅ | ✅ |
| Parteistaat & Reichsreform | `GER_parteistaat_grundstein`, `GER_reichsreform_konferenz`, `GER_reichsreform_parteistaat`, `GER_reichsreform_wehrstaat`, `GER_reichsreform_verwaltungsstaat`, `GER_fuehrerstaat_konsolidiert` | 3 MX-Weichen, OR-Konvergenz, BOP-Schub, Event + Decisions | ✅ | ✅ | ✅ |
| OKW-Führungsstab | `GER_heeresinspektion`, `GER_luftwaffe_und_ruestung` + neues `ger_fuehrungsstab_inlay_window` | Beraterfächer in 2 Staffelreihen; 28 OKW-Karten in ein Inlay | ✅ | ✅ | ✅ |
| MEFO-Krise | Events/Decisions-Modul, verankert an `GER_expand_mefo_bills` | Laufender Druck, Optionen, Nutzung der vorhandenen MEFO-Variablen; die bestehenden Fokusse `GER_redeem_mefo_bills` / `GER_roll_over_mefo_bills` bleiben die Ausgänge | ✅ | ✅ | ✅ |
| Kriegskabinett & Theaterstäbe | `GER_kriegskabinett`, `GER_theaterstab_west`, `GER_theaterstab_ost`, `GER_theaterstab_sued`, `GER_theaterstab_heimat` | Zentraler Hub; vier Schienen mit eigenen Decisions/Missionen | — | ✅ | ⚠️ (nur Achsen-Gate) |
| Kriegswende-Gate | `GER_kriegswende` | Bündelt die Spätkriegs-Schienen (Totaler Krieg, Tiefenpfade), optional/available-gesteuert | ✅ | ✅ | ✅ |
| Optionale Alternativ-Inseln | `GER_operation_seeloewe`, `GER_seeloewe_vorbereitung`, `GER_seeloewe_landung`; `GER_mittelmeer_offensive` (+ `GER_mittelmeer_strategie`) | Seelöwe als Alternativpfad zu Barbarossa; Südraum/Mediterranean | ✅ | ✅ | — |
| Heimatfront | `GER_kriegshilfsdienst` (+ Heimatfront-Erweiterung) | Frauen-/Kriegshilfsdienst, Heimatfront-Spätphase | — | ✅ | ✅ (klein) |

> **Hinweis zu doppelten Inhalten:** Die neue MEFO-Krise dupliziert nicht die bestehenden Ausgänge `GER_redeem_mefo_bills` / `GER_roll_over_mefo_bills`. Sie liefert Vorlauf, Druck, Events und Entscheidungen; die bestehenden Fokusse bleiben die konkreten Ausgänge.
> **Hinweis zu den Zielspannen:** Die genannten Zahlen sind Zielkorridore. Sie umfassen neben den hier namentlich genannten Modulen auch kleinere Brücken-, Entscheidungs- und Ausbaufokusse, die bei der Umsetzung an den konkreten Koordinaten entstehen.

### 3.2 Asynchrone Pfade: konkrete Mechanik

- **OR-Konvergenz:** `GER_fuehrerstaat_konsolidiert` hat einen `prerequisite`-Block mit den drei Reform-Fokussen. Welcher der drei Wege gewählt wurde, ist egal; das Gate schließt alle drei zusammen.
- **Gestaffelte Startpunkte:** Die neuen Fokusse liegen nicht alle auf einer y-Ebene. Beispiel A: Der linke Reformflügel beginnt bei y=2, der OKW-Führungsstab bei y=3, die MEFO-Krise erst bei y=8 und die optionale Seelöwe-Insel bei y=10.
- **Bypass:** Historische Fokusse erhalten `bypass`-Trigger. Beispiele:
  - `GER_rhineland`, wenn die entmilitarisierte Zone bereits weg ist.
  - `GER_anschluss`, wenn Österreich bereits Teil Deutschlands ist.
  - `GER_demand_sudetenland` / `GER_end_of_czechoslovakia`, wenn die Tschechoslowakei nicht mehr existiert oder die Zielstaaten bereits deutsch sind.
  - `GER_demand_memel`, wenn Memel bereits kontrolliert wird.
  - `GER_fall_weiss`, `GER_fall_gelb`, `GER_operation_weseruebung`, `GER_italian_savoy` bei bereits erledigter Eroberung.
  - `GER_unternehmen_barbarossa`, wenn die Sowjetunion bereits kapituliert hat oder der Krieg anders endete.
- **`dynamic = yes`:** Der Führerstaat-Fokus und das Kriegskabinett können je nach BOP-Seite oder Regierungsform ein anderes Icon und einen anderen Zieltext erhalten (BFFU-Muster `GER_fuhrerprinzip`).
- **`allow_branch`:** Optional für DLC- oder Systemvoraussetzungen; in den Varianten nur, wo es fachlich nötig ist (z. B. bestehende OKW-/Inner-Circle-Systeme). Keine künstliche DLC-Abhängigkeit für Kerninhalt.
- **Entscheidungsgetriebene Schienen (OAK-Muster):** MEFO-Krise und einzelne Theater-Missionen laufen als Decisions, die über Fokus-Flags freigeschaltet werden. So bleibt der Baum schlank, ohne auf Erzählung zu verzichten.
- **Missionen:** `activate_mission` für zeitkritische Theaterziele (z. B. „Westoffensive vorbereiten“, „Ostkriegsraum sichern“), mit `complete_effect` und `timeout_effect` wie in den Referenzen.
- **Suchfilter:** Jeder neue Fokus erhält `search_filters = { FOCUS_FILTER_… }`; die Filter machen die neuen Inseln auffindbar, ohne den Baum optisch zu vergrößern.

### 3.3 Events, Decisions, Dynamic Modifiers

Neue Events (fortlaufend ab der aktuell höchsten ID `lfr_ger.42`; vor Umsetzung erneut gegen parallele Änderungen prüfen):

| ID (Vorschlag) | Arbeitstitel | Auslöser | Inhalt |
|---|---|---|---|
| `lfr_ger.43` | Die Reichsreform-Konferenz | `GER_reichsreform_konferenz` | Drei Optionen (Parteistaat / Wehrstaat / Verwaltungsstaat), BOP-Verschiebung, Flags für Decisions |
| `lfr_ger.44` | Der Führerstaat | `GER_fuehrerstaat_konsolidiert` | Bestätigung der gewählten Linie; Idee/Dynamic-Modifier, Stability/War Support |
| `lfr_ger.45` | Das Ultimatum der Reichsbank | MEFO-Krisen-Trigger | Austerität vs. Verlängerung; MEFO-Variablen, Consumer Goods, Political Power |
| `lfr_ger.46` | Die Kriegswende | `GER_kriegswende` | Aktiviert Theater-Missionen und Decisions, je nach Kriegslage |
| `lfr_ger.47` | Die Theaterstäbe | `GER_kriegskabinett` (B) | Vier Optionen für die erste Priorität (West/Ost/Süd/Heimat) |
| `lfr_ger.48` | Der Heimatkrieg | `GER_kriegshilfsdienst` (B) | Frauen-/Kriegshilfsdienst, Volkssturm-Basis, Heimatschutz |

Neue/erweiterte Decision-Kategorien:

- **`GER_reichsreform_category`** (neu): „Reichsstatthalter-Gesetz“, „Parteigericht stärken“, „Wehrmachtsehrenhof“ – jeweils mit BOP-/Stability-/PP-Folgen und Flags.
- **`GER_kriegskabinett_category`** (neu, B): Theater-Directives, Missionen und Personalfragen (z. B. „Theaterstab West priorisieren“).
- **`GER_mefo_bills_category`** (erweitert): „MEFO-Sonderkommission“, „Reichsbank-Gespräche“, „Kreditkontrolle“.
- **`GER_balance_of_power_category`** (optional erweitert): Reform-Entscheidungen, die die BOP direkt verschieben.

Dynamic Modifiers / Effekte:

- **`GER_fuehrerstaat_modifier`** (neu, optional): Bündel aus Stability, War Support und BOP-Folgen, gefüttert über Variablen; Name und Tooltip in EN/DE.
- **`GER_kriegskabinett_modifier`** (neu, B): Command Power, Planungs- und Theaterboni; nur aktiv, solange das Kriegskabinett besteht.
- **Bestehende Systeme weiterverwenden:** `GER_wehrmacht`, `GER_mefo_bills`, `GER_power_balance`, die `GER_bop_shift_*`-Helfer und die vorhandenen Event-/Decision-Muster. Keine parallelen Ersatzsysteme.

---

## 4. Variante A – Drei-Flügel-Triptychon

**Idee:** Ein neuer Root `GER_auftrag_des_fuehrers` oben in der Mitte verbindet vier Flügel: Parteistaat/Reichsreform, Vierjahresplan, OKW und Außenpolitik. Die drei alten unteren Roots werden zu Kindern des neuen Roots; der OKW-Beraterfächer wird in zwei Staffelreihen geteilt, die 28 OKW-Karten wandern in ein neues Inlay.

```text
                         [ NEU: GER_auftrag_des_fuehrers ]
          ┌──────────────────────┬──────────────────────┬──────────────────────┐
  [Parteistaat/Reichsreform] [Vierjahresplan]     [Appoint the OKW]    [Rhineland/Expansion]
   Reform-Konferenz            MEFO/Autarkie/Ruhr   Heeresinspektion      Anschluss → München → Polen
   drei Weichen                MEFO-Krise (async)   Luftwaffe & Rüstung   Kriegswende-Gate
   Führerstaat (OR-Gate)                            7 Berater + Inlay    Totaler Krieg / Barbarossa
                                                                            Seelöwe / Mittelmeer (optional)
```

- **Alte Wurzeln:** `GER_four_year_plan`, `GER_appoint_the_okw`, `GER_rhineland` erhalten den neuen Root als Voraussetzung; `GER_totaler_krieg` hängt unter dem neuen `GER_kriegswende`-Gate.
- **Layout:** x etwa −22…48, y 0…20; vier Flügel mit Luft zwischen den Gruppen.
- **Asynchrone Inseln:**
  1. Reichsreform: `GER_parteistaat_grundstein → GER_reichsreform_konferenz → drei MX-Weichen → GER_fuehrerstaat_konsolidiert`.
  2. MEFO-Krise: Events/Decisions ab `GER_expand_mefo_bills`; keine Dopplung der bestehenden „Redeem / Roll Over“-Fokusse.
  3. Kriegswende: `GER_kriegswende` als Spätkriegs-Gate; optionale Inseln `GER_operation_seeloewe` und `GER_mittelmeer_offensive`.
- **Neue Inhalte:** Reformkette (6 Fokusse), zwei OKW-Gates, Kriegswende, optionale Seelöwe-/Mittelmeer-Inseln; 3–4 Events, ~8–10 Decisions, ein neues Inlay.
- **Zielkorridor:** 228–236 reale Fokusse (+25–33).
- **Stärken:** mittlerer Aufwand; klarer Einstieg; alle bestehenden IDs bleiben; visuell sofort als „ein Baum“ lesbar; nutzt BFFU- und OAK-Techniken.
- **Schwächen:** weniger radikal als B; der OKW-Fächer bleibt als größter Block sichtbar, nur besser sortiert.

---

## 5. Variante B – Doppelkern & Kriegskabinett-Hub

**Idee:** Zwei ehrliche Startachsen statt eines künstlichen Common Root: `GER_aufruestung_1936` (Wehrwirtschaft + OKW) und `GER_revision_1936` (Außenpolitik + Partei). Beide speisen ein neues `GER_kriegskabinett`, das vier Theaterschienen aufspannt.

```text
 [ NEU: Aufrüstung 1936 ] ───── [ NEU: Kriegskabinett ] ───── [ NEU: Revision 1936 ]
     │            │                      │                    │              │
 [Vierjahresplan] [OKW]             ┌───┴───┬────────┬───────┐        [Rhineland]   [Parteistaat]
     │              │             West     Ost      Süd     Heimat         │             │
 MEFO-Krise      Inlay        Fall Gelb  Barbarossa Balkan  Totaler Krieg  Reichsreform  Führerstaat
                             Seelöwe    Generalplan  Mittelmeer Heimatfront
```

- **Zwei Kerne:** linker Kern trägt Industrie und OKW, rechter Kern trägt Expansion und Parteistaat. Die Kerne sind nicht alternativ, sondern sollen gleichzeitig laufen; sie werden über den Hub verzahnt.
- **Hub:** `GER_kriegskabinett` (Voraussetzung: beide Kerne oder alternativ ein Kern + OKW-Fokus) öffnet die Theaterstäbe und die neuen Missionen.
- **Theaterstäbe:** `GER_theaterstab_west`, `_ost`, `_sued`, `_heimat`; jeweils mit Anbindung an vorhandene Fokusse (`GER_fall_gelb`, `GER_unternehmen_barbarossa`, `GER_balkan_directive`, `GER_totaler_krieg`) und neuen Inseln (Seelöwe, Mittelmeer-Offensive, Heimatfront/Kriegshilfsdienst).
- **Neue Inhalte:** zwei Roots, ein Hub, vier Theaterstäbe, Reichsreform, MEFO-Krise, OKW-Inlay, Kriegswende, optionale Inseln, Heimatfront; 5–6 Events, ~14–16 Decisions, 1 neues Inlay, 4 Theater-Missionen.
- **Zielkorridor:** 255–268 reale Fokusse (+52–65).
- **Stärken:** maximale BFFU-DNA; echte Mehrfachwurzeln; Theaterschienen sind ein neues, starkes Organisationsprinzip; sehr gut für LARP mit mehreren Kriegsschauplätzen.
- **Schwächen:** höchster Aufwand; größte Lokalisierungs- und Balancing-Last; mehr Risiko für Koordinatenkollisionen und Event-Verzweigungen. Der Hub darf nicht zur Pflicht-Maut für alle Pfade werden.

---

## 6. Variante C – OAK-Tiefenachse

**Idee:** Ein neuer Root `GER_machtuebernahme`, dann eine klare Tiefenachse aus fünf Gates. Bestehende Cluster werden wie Seitenarme an die Achse gehängt.

```text
                 [ NEU: Machtübernahme ]
                 /          │            \
 [Parteistaat/BOP]  [Aufrüstungs-Gate]  [Rhineland/Revision]
                     /              \
         [Vierjahresplan/MEFO]  [OKW-Berater]
                     \              /
                [ NEU: Reichsreform ] ── [MEFO-Krise async]
                          │
                [ NEU: Kriegskabinett ]
                 /                    \
        [Totaler Krieg]          [Ostkrieg/Barbarossa]
                          │
                [ NEU: Kriegswende ] ── [Wunderwaffen / Heimatfront]
                          │
                [ bestehende Endsieg-Pfade ]
```

- **Tiefenachse:** `GER_machtuebernahme → GER_aufruestungsprogramm → GER_reichsreform_konferenz → GER_kriegskabinett → GER_kriegswende → bestehende Endsieg-Pfade`.
- **Seitenarme:** Parteistaat/BOP, Rhineland/Revision, Vierjahresplan/MEFO, OKW-Berater, Reichsreform-Pfade, Totaler Krieg/Ostkrieg, Wunderwaffen/Heimatfront.
- **Neue Inhalte:** schlanke Achsen-Gates, gekürzte Reformkette, MEFO-Krisen-Modul, kleine Heimatfront-Erweiterung (`GER_kriegshilfsdienst`); 2–3 Events, 4–6 Decisions, 6 Bypässe, ein Inlay.
- **Zielkorridor:** 215–225 reale Fokusse (+12–22).
- **Stärken:** schnellste und risikoärmste Umsetzung; sehr gute Lesbarkeit; der OKW-Kartenstapel verschwindet in einem Inlay; die Tiefe erzeugt ein klares Rhythmusgefühl (OAK-Stil).
- **Schwächen:** weniger BFFU-Optik; weniger neue Nebeninhalte; die Strenge der Achse kann Spieler einschränken, die gerne breit verzweigen.

---

## 7. Vergleich

| Kriterium | A · Triptychon | B · Doppelkern & Hub | C · Tiefenachse |
|---|---|---|---|
| Startpunkte | 1 neuer Root, 4 Flügel | 2 neue Kerne + Hub | 1 Root, 1 Achse |
| Neue Fokusse (Ziel) | +25–33 | +52–65 | +12–22 |
| Neue Gesamtzahl (real) | 228–236 | 255–268 | 215–225 |
| Layout | breit, 4 Flügel | sehr breit, 2 Kerne, 4 Theater | schmal, tief, 5 Ebenen |
| Asynchrone Module | Reichsreform, MEFO, Kriegswende, optionale Inseln | zusätzlich Kriegskabinett, 4 Theaterstäbe, Heimatfront | Reichsreform, MEFO, Kriegswende |
| Neue Events | 3–4 | 5–6 | 2–3 |
| Neue Decisions | ~8–10 | ~14–16 | 4–6 |
| Neue Inlays | 1 | 1 | 1 |
| Aufwand | mittel | hoch | niedrig–mittel |
| Risiko | überschaubar | hoch | gering |
| Empfehlung | **★ erste Wahl** | für „mehr ist mehr“ | für schnellen, sauberen Umbau |

**Kombinationsoption:** A umsetzen und später die vier Theaterstäbe sowie die Heimatfront aus B nachrüsten. Damit bleibt der erste Schritt übersichtlich, während die BFFU-Maximaloptik später nachwachsen kann.

---

## 8. Umsetzungsleitplanken

1. **Bestand schützen:** Alle 203 Fokus-IDs, die 28 OKW-Karten und sämtliche Referenzen aus Events, Decisions, Scripted Effects, BOP, Ideen und Lokalisierung bleiben erhalten. Keine Löschungen, keine Umbenennungen.
2. **Schrittweise Verdrahtung:**
   - Neuen Root und die neuen Gates einfügen; alte Wurzel-Fokusse erhalten neue `prerequisite`-Bezüge.
   - Bestehende Fokusse umpositionieren (relative_position_id beibehalten/ergänzen), Kollisionen und Shine-Sprites prüfen.
   - Neue Fokus-Module, Events, Decisions, Tooltips und Suchfilter ergänzen.
   - Lokalisierung EN/DE (UTF-8 mit BOM) vervollständigen.
3. **Keine neuen Grafiken:** Nur verifizierte Sprite-Namen aus Vanilla- und LFR-`interface/*.gfx`; keine neuen `.dds`/`.png`/`.tga`, keine `spriteType`-Einträge auf nicht existierende Pfade. Die SVG-Boards sind reine Dokumentation.
4. **Events und Decisions:** Neue Events beginnen bei `lfr_ger.43` (vor Umsetzung gegen die dann aktuelle Datei prüfen). Neue Decision-Kategorien `GER_reichsreform_category` und `GER_kriegskabinett_category`; bestehende MEFO-/BOP-Kategorien erweitern, nicht ersetzen.
5. **Validierung:** Fokus-Overlap-Prüfung, Sprite-/Shine-Prüfung, Lokalisierungsvollständigkeit, `error.log`-Check, Test mit neuem Spielstand (nicht nur Hot-Reload). Hot-Reload lädt Ideas/Dynamic Modifiers/Opinion Modifiers nicht zuverlässig.
6. **Pacing:** Neue Brücken-Fokusse mit 3–5 Wochen; BOP-/MEFO-Folgen mit klaren Trade-offs; jede Reformweiche soll eine andere Spielweise öffnen (Partei, Wehrmacht, Verwaltung), nicht nur andere Boni zeigen.

---

## 9. Offene Entscheidungen

- **Variante:** A, B oder C? (Empfehlung A; B für maximale BFFU-Optik; C für schnellen Umbau.)
- **OKW-Karten:** Sollen die 28 Karten im Inlay bleiben oder zusätzlich als Text-Icon-Karten im Baum sichtbar bleiben?
- **MEFO-Krise:** Reine Event-/Decision-Insel (Vorschlag) oder zusätzliche eigene Fokus-Kette mit eigenen Ausgängen?
- **Event-ID-Bereich:** Start bei `lfr_ger.43`; vor Umsetzung mit parallelen Änderungen abgleichen.
- **Theaterstäbe:** Nur in B oder als spätere A-Erweiterung?

---

## 10. Quellen & Analysehinweise

- **BFFU 2:** `C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\3765324616\common\national_focus\uk.txt` (186 Blöcke) und `\germany.txt` (260 Blöcke).
- **BFFU-DEV:** `E:\Paradox Interactive\Hearts of Iron IV\mod\BFFU-DEV\common\national_focus\germany.txt` (257 Blöcke, sehr ähnlich zu BFFU 2).
- **Hearts of Oak 2:** `C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\2566601386\common\national_focus\uk.txt` (97 Blöcke) und `\germany.txt` (157 Blöcke).
- **LFR:** `common/national_focus/LFR_focus_GER.txt` (231 Blöcke; 203 Hauptbaum + 28 OKW-Karten), `common/bop/LFR_GER_bop.txt`, `common/decisions/LFR_decisions_GER.txt`, `events/LFR_events_GER.txt`.
- **Zählweise:** Fokusblöcke über den Parser des Projekt-Validators (`focus_tree` → `focus`); „Hauptbaum“ = Fokusblöcke mit Fokus-Kosten ≤ 10; OKW-Karten = Blöcke mit Kosten 90/120/150/180. Kennzahlen sind eine Momentaufnahme des Arbeitsstands; parallele Änderungen können sie verschieben.
