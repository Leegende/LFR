# Design-Handbuch: Fokusbäume mit Charakter

Lies dieses Handbuch vor jedem neuen Baum. Zahlen: [referenz-studie.md](referenz-studie.md) · Strukturen: [architekturen.md](architekturen.md) · Belohnungen: [belohnungen.md](belohnungen.md) · Technik: [mechaniken.md](mechaniken.md) · Werkzeuge: [spec-format.md](spec-format.md) · Land: `laender/<TAG>.md`.

## 0. Die zehn Gesetze

1. **Ein Baum beantwortet eine Frage.** Nicht „Polen rüstet auf“, sondern „Wie überlebt Polen zwischen zwei Riesen, wenn keiner rechtzeitig hilft?“
2. **Jede Säule erzählt eine Geschichte** mit Anfang, Wendung und Ende, nicht eine Kategorie.
3. **Jede Entscheidung kostet etwas.** Eine Gabel ohne Verzicht ist nur eine Reihenfolge.
4. **Kein Fokus ohne Grund.** Streichprobe: Würde jemand den Fokus vermissen? Sonst raus oder neu.
5. **Nie zweimal dasselbe Geschenk hintereinander.**
6. **Die Welt redet mit:** `bypass`, `available`, Events an Nachbarn, Reaktion auf Kriegsbeginn.
7. **Mindestens drei Momente zum Staunen** pro Baum (etwas, das man so noch nicht gesehen hat).
8. **Die Karte ist Teil des Baums:** konkrete States, Städte, Bahnlinien, Werke (`study.py states <TAG>`).
9. **Namen sind Literatur,** keine Kategorien.
10. **Das Layout erzählt:** Wer draufschaut, sieht den Konflikt, bevor er ein Wort liest.

## 1. Die zentrale Frage

Format: **„<Land> muss zwischen X und Y wählen, bevor Z geschieht.“**

- Irland: Neutral bleiben und gespalten überleben, oder für die Einheit den britischen Krieg mitkämpfen, bevor die Alliierten die Häfen erzwingen?
- Schweiz-artiger Neutraler: Wem verkaufe ich Stahl, bevor der Käufer selbst vor der Tür steht?
- Ungarn: Revision um jeden Preis, oder unabhängig bleiben, bevor die Helfer zu Herren werden?

Jede Säule muss etwas zur Frage beitragen: Sie verschärft sie, bietet einen Ausweg oder bezahlt für eine Antwort. Eine Säule, die nichts mit der Frage zu tun hat („Luftwaffe, weil jeder Baum eine hat“), wird umgebaut oder verknüpft.

## 2. Der Durchschnittsbaum (bewusst vermeiden)

So sieht ein generierter Standardbaum aus, und so sehen viele bestehende LFR-Bäume aus:

- Fünf gleiche Säulen: Politik, Industrie, Heer, Luft, Diplomatie.
- Jede Säule: Wurzel → Gabel „Doktrin A oder B“ → Rauten aus Fabriken → „Geist“ am Ende.
- Belohnungen: +2 Zivil, +2 Waffen, 100 % Techbonus, PP. Am Schluss noch eine Fabrik.
- `ai_will_do` als feste Zahl, kaum `bypass`/`available`.
- Namen: „National Industry Program“, „Modernize the Army“, „Heavy Arms Works“, „Synthetic Fuel Directorate“.

Messung im LFR-Bestand (2026-12): Die Wörter *Corps, Works, Heavy, Arms* stehen in mindestens 15 von 16 Bäumen; von 2592 Länder-Fokussen haben nur 5 einen KI-Modifier; `bypass` kommt 3,4× je 100 Fokusse vor (BFFU 35,7×).

### Anti-Durchschnitt-Werkzeuge (in jedem Lauf anwenden)

| Probe | Frage | Wenn „ja“ |
|---|---|---|
| Tauschprobe | Könnte der Fokus unverändert in einem anderen Länderbaum stehen? | Konkretisieren: Person, Ort, Objekt, Datum |
| Streichprobe | Merkt jemand, wenn er fehlt? | Falls nein: streichen |
| Gegenprobe | Ist das die erste Idee, die einem Generator einfällt? | Zweite oder dritte Idee nehmen |
| Kennerprobe | Hat jede Säule ein Detail, das nur ein Kenner weiß? | Falls nein: Dossier/Recherche |
| Verzichtsprobe | Kostet die Gabel etwas? | Falls nein: Nachteil ergänzen |

### Kreativ-Operatoren (wenn eine Säule fade ist)

- **Umkehren:** Die Stärke wird zur Falle (Ölreichtum lockt Invasoren).
- **Verschieben:** Ein Problem eines Bereichs wird in einem anderen gelöst (Heeresreform über die Schulpolitik).
- **Verbinden:** Zwei fremde Dinge ergeben eine Säule (Radioindustrie → Funkaufklärung → Untergrundsender).
- **Verkleinern:** Eine ganze Säule dreht sich um einen Staudamm, eine Fabrik, eine Brücke.
- **Vermenschlichen:** Die Säule folgt einer Person mit Aufstieg und Fall.
- **Befristen:** Etwas muss bis zu einem Datum fertig sein, sonst verfällt es.
- **Perspektive wechseln:** Bauern, Eisenbahner, Kirche, Gewerkschaften, Minderheiten, Jugend, Exil, Grenzdörfer statt „der Staat“.

## 3. Konzept vor Struktur

Würfeln (`roll.py <TAG>`) liefert drei Vorgaben. Zu **jedem** Wurf zuerst ein Pitch:

```
TITEL:          (Arbeitstitel des Baums)
FRAGE:          (Abschnitt 1)
HAKEN:          was passiert in den ersten 100 Spieltagen, das sofort Spaß macht
SÄULEN:         3–6 Namen mit je einem Satz Geschichte
MECHANIK:       was verwaltet der Spieler außer Fabriken? (oder: bewusst nichts)
ÜBERRASCHUNGEN: drei konkrete
NICHT:          drei Durchschnittselemente, die es hier NICHT gibt
RISIKO:         was könnte langweilig oder kaputt werden
```

Dann jedes Konzept mit der Rubrik (Abschnitt 11) bewerten und das mutigste **kohärente** nehmen. Die anderen beiden im Abschlussbericht kurz nennen.

## 4. Aufbau

### 4.1 Umfang
LFR-Länderbäume haben **200–260 Fokusse** (auch Mittelmächte; siehe SKILL „Kaliber“). `roll.py` steuert Form und Mechanik; seine Größenangabe gilt nur, wenn der Nutzer kleiner wünscht. Jeder Fokus braucht trotzdem einen eigenen Grund — 250 starke, keine 250 Füller.

### 4.2 Wurzeln
1–5. Eine Wurzel wirkt wie eine Erzählung, fünf wie ein Werkzeugkasten. Bei einer Wurzel muss sie innerhalb weniger Tage in mehrere Richtungen öffnen.

### 4.3 Säulen: Haken → Aufbau → Gabel → Gipfel
1. **Haken** (1–2 Fokusse, kurz): sofort spürbar (ein Event, ein Einheiten-Spawn, ein Bauprojekt in der Hauptstadt).
2. **Aufbau** (3–6): konkrete Schritte, abwechslungsreich, einmal mit Bedingung.
3. **Gabel** (0–1 je Säule): echte Alternativen mit unterschiedlichem Charakter.
4. **Gipfel** (1): etwas Einzigartiges, das nur diese Säule gibt: Sondereinheit, Fahrzeugvariante, Decision-Kategorie, Spezialprojekt, dauerhafter Nationalgeist mit Eigenheit, neue Diplomatie-Option, Weltereignis.

### 4.4 Querverbindungen
Fokusse mit Voraussetzungen aus **zwei** Säulen („Synergie“): z.B. „Panzerzüge“ aus Eisenbahn **und** Heer. 3–8 pro großem Baum. Sie machen den Baum zu einem System statt zu fünf Listen.

### 4.5 Zeitachse
- 1936–1938: Aufbau, Innenpolitik, erste Weichen.
- 1938–1939: Krise (Anschluss, München, Danzig …), Fristen, Bündnisse.
- 1939–1941: Krieg: Rationierung, Umbau der Wirtschaft, Fronten.
- 1942+: Endspiel: Gegenoffensive, Exil, Befreiung, neue Ordnung.

Späte Fokusse mit Bedingungen absichern (`date > 1939.1.1`, `has_war = yes`, `any_enemy_country = {...}`), damit sie nicht 1937 abgeräumt werden.

### 4.6 Die ersten 100 Tage
Die ersten 3–4 erreichbaren Fokusse entscheiden den Eindruck. Mindestens einer davon ist kurz (14–21 Tage), mindestens einer hat ein sichtbares Ergebnis auf der Karte oder im Heer.

### 4.7 Ende
Ein Baum endet nicht mit „+2 Fabriken“. Gute Enden: Abrechnungsfokus, der frühere Entscheidungen auswertet (`if` über `has_completed_focus`), neue Decision-Phase, Nachkriegsordnung.

## 5. Entscheidungen

Sorten:
- **Identität:** Wer sind wir? (Monarchie/Militär/Parlament)
- **Ressourcen:** Kanonen oder Butter, jetzt oder später.
- **Zeit:** früh billig und schwach oder spät teuer und stark.
- **Bündnis:** wessen Hilfe, mit welchem Preis.
- **Risiko:** sicherer mittlerer Weg oder gefährlicher großer.

Regeln:
- Jede Option hat einen Vorteil, den die anderen **nicht** haben, und mindestens eine spürbare Einbuße (Zahl nennen).
- Mutex-Fokusse liegen nebeneinander in derselben Reihe, ohne Fokus dazwischen.
- Kaskade: Eine späte Wahl hängt von einer frühen ab (`available`/`allow_branch`); ein „flexibler“ Mittelweg bleibt immer offen, ist aber schwächer.
- KI: an jeder Gabel `ai_will_do` mit Lage-Modifikatoren (Krieg, Stärke, historischer Kurs).

## 6. Belohnungen

Vollständig in [belohnungen.md](belohnungen.md). Grundrhythmus einer Säule: klein & sofort → konkret & verschieden → Überraschung oder Preis → einzigartiger Gipfel.

Kein Fokus nur mit PP/Stabilität/XP, außer er ist eine Weiche mit Folgen.

## 7. Weltbezug

- `bypass`: Hat die Realität den Fokus überholt (Gebiet schon erobert, Bündnis schon da)? Dann ein kleinerer Ersatz statt blockierter Kette.
- `available`: Datum, Kriegszustand, Besitz eines States, Ideologie eines Nachbarn.
- Events an andere: Anfrage → Antwort → verschiedene Folgen (`mechaniken.md` § Bündnis-Schach).
- Weltnachrichten sparsam: nur für Momente, die die Welt wirklich bemerken würde.
- Nach Kapitulation spielbar: `available_if_capitulated = yes` für Exil-Fokusse.

## 8. Tempo

In LFR ist `FOCUS_POINT_DAYS = 1`, also `cost` = Tage (die Spec nimmt `days:`). Richtwert: ein Durchlauf 2000–3500 Fokustage (Spielzeit 1936–1945 ≈ 3300 Tage). `lint.py` zeigt „Ein Durchlauf (Ø)“.

Rhythmen (Würfel): Presto, Taktschlag, Crescendo, Synkope, Blitz-Ouvertüre. Nie alle Fokusse gleich lang.

## 9. Layout

- Spalten: gleiche Reihe braucht `dx >= 2`. Zeilenhöhe 1.
- Säulenbreite 5–9 Spalten, zwischen Säulen mindestens 3 Spalten Luft.
- Jede Säule an einem eigenen Säulenkopf absolut platzieren, alle weiteren relativ (`pos: dx dy @vorfahr`).
- Linien laufen senkrecht-waagerecht-senkrecht: keine Linie durch einen fremden Fokus, möglichst keine Kreuzungen.
- Symmetrie über 80 % wirkt wie Formular; kleine Seitenäste brechen sie.
- Schmale Taillen und breite Fächer erzeugen Dramaturgie, gleich breite Spalten nicht.

## 10. Namen und Stil

Siehe [benennung-und-stil.md](benennung-und-stil.md). Kurz: konkret, historisch, unter 40 Zeichen, pro Baum **ein** Stilregister, keine Floskelwörter in Serie.

## 11. Bewertungsrubrik (Selbstkritik-Durchgang, Pflicht)

Jeden Punkt 1–5. Alles unter 4 wird nachgebessert, dann neu bewerten.

1. **Frage:** Ist der Konflikt nach 10 Sekunden erkennbar?
2. **Eigenheit:** Könnte dieser Baum nur diesem Land gehören?
3. **Entscheidungen:** Tun sie weh und ändern sie die Partie spürbar?
4. **Abwechslung:** Belohnungen und Rhythmus?
5. **Überraschung:** Drei Momente zum Staunen?
6. **Welt:** Reagiert der Baum?
7. **Sog:** Will man den nächsten Fokus sehen?
8. **Lesbarkeit:** Layout, Namen, Tooltips.
9. **Balance:** `lint.py` ohne unbegründete Balance-Warnung.
10. **Neuheit:** Unterscheidet er sich deutlich vom LFR-Bestand und von `roll.py --history`?

Zusätzlich die drei schwächsten Fokusse benennen und ersetzen.

## 12. Beispiel: eine Säule mit Haken, Aufbau, Preis und Gipfel

Polen, „Getreide und Stahl“. Vollständiger Spec-Ausschnitt (mit `build.py` gebaut und `lint.py` geprüft), IDs und States sind echt. Nicht abschreiben: als Muster für Rhythmus, Preis und Gipfel lesen.

```
%focus kwiatkowski | Kwiatkowski's Wager
pos: 6 0
days: 14
icon: GFX_goal_generic_construct_civ_factory
filters: INDUSTRY
reward:
	add_political_power = 40

%focus triangle | The Triangle of Security
pos: 0 1 @kwiatkowski
days: 28
icon: GFX_goal_generic_construct_mil_factory
filters: INDUSTRY
req: kwiatkowski
reward:
	40 = {
		add_extra_state_shared_building_slots = 2
		add_building_construction = { type = arms_factory level = 2 instant_build = yes }
	}
	516 = {
		add_building_construction = { type = infrastructure level = 1 instant_build = yes }
	}

%focus villages | Let the Villages Pay
pos: -2 1 @triangle
days: 35
icon: GFX_goal_generic_production
filters: INDUSTRY STABILITY
req: triangle
mutex: loan
ai:
	factor = 10
	modifier = {
		factor = 0
		has_stability < 0.4
	}
reward:
	+timed peasant_grumble 365
	random_owned_controlled_state = {
		limit = { free_building_slots = { building = industrial_complex size > 1 include_locked = yes } }
		add_extra_state_shared_building_slots = 2
		add_building_construction = { type = industrial_complex level = 2 instant_build = yes }
	}

%focus loan | Take the French Loan
pos: 2 1 @triangle
days: 35
icon: GFX_goal_generic_positive_trade_relations
filters: POLITICAL INDUSTRY
req: triangle
reward:
	set_country_flag = pol_took_french_loan
	add_equipment_to_stockpile = { type = infantry_weapon_1_equipment amount = 1500 producer = POL }
	FRA = { add_opinion_modifier = { target = POL modifier = pol_french_creditor } }

%focus stahlherz | A Furnace at Stalowa Wola
pos: 0 2 @triangle
days: 42
icon: GFX_goal_generic_fortify_city
filters: INDUSTRY RESEARCH
req: villages|loan
bypass:
	has_tech = artillery_2_equipment_technology
reward:
	516 = {
		add_resource = { type = steel amount = 24 }
		add_extra_state_shared_building_slots = 1
	}
	add_tech_bonus = { name = POL_stahlherz_bonus bonus = 1.0 uses = 2 category = artillery }

%idea peasant_grumble | Villages Carry the Cost
picture: generic_political_support
modifier:
	stability_factor = -0.06
	production_speed_buildings_factor = 0.05

%loc POL_stahlherz_bonus | Stalowa Wola Gun Works

%file common/opinion_modifiers/LFR_opinion_POL.txt
opinion_modifiers = {
	pol_french_creditor = {
		value = 25
	}
}
%loc pol_french_creditor | French Creditor
```

Was das Beispiel zeigt: kurzer Haken (14 Tage), Aufbau mit benannten States, Gabel mit **zwei verschiedenen Preisen** (Stabilitätsmalus gegen Abhängigkeit mit Flag, das später eine Rückzahl-Forderung auslösen kann), KI-Modifikator, Gipfel mit Ressource und Forschung statt „noch eine Fabrik“.
