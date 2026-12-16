---
name: lfr-focus-generator
description: >-
  Generiert neue, variantenreiche HOI4-Fokusbäume (oder große Äste) für LFR: Konzept-Würfel,
  Architektur-Grundrisse, Länderdossiers, Spec-Compiler, Linter und Renderer. Studiert an
  BFFU, FFU, Hearts of Oak und Horstorical. Immer laden, wenn ein neuer Fokusbaum, ein großer
  Fokus-Ast oder „/focus-tree“ verlangt wird; für kleine Korrekturen reicht lfr-focus-and-country.
---

# LFR Focus-Generator

**Ziel:** ein Baum, den man gern spielt, der zu genau diesem Land passt und **nicht wie der vorige aussieht**. Der Durchschnitt ist der Feind: Wenn man Land und Titel austauschen könnte, ohne dass es auffällt, ist der Entwurf falsch.

## Kaliber (Mindeststandard, kein Wunschziel)
Maßstab sind `common/national_focus/LFR_focus_GER.txt` und `LFR_focus_POL.txt`. Ein dünner, gleichförmiger Baum wird vom Nutzer abgelehnt.
- **200–260 Fokusse** in 5–7 Ästen, die verschieden gebaut sind (Weichen-Ast, Säulen, Kommandeursleisten, Exil-/Kriegsphase). Kleiner nur auf ausdrücklichen Wunsch.
- **3–6 wachsende Nationalgeister** (`%spirit`, starten mit Nachteilen), Machtbalance, eigene Decision-Kategorien, Events mit Szene.
- **15+ Berater/Generäle** mit eigenen Traits, **Truppen** aus Fokussen (`%unit`), echte Orte mit echten Bauplätzen (`*arms 40 2`).
- **Jeder Ast eigene Farbe** (`%styles`), Schlüsselfokusse golden; **jeder Fokus ein eigenes Icon**, von Hand geprüft.
- **Dicht**: `compact: 3`; der Linter warnt unter 10 % Rasterbelegung.
- Kurzbefehle und Sektionen: [spec-format.md](references/spec-format.md).

`S` = `.agents/skills/lfr-focus-generator/scripts`. Vor Python in PowerShell: `$env:PYTHONIOENCODING='utf-8'`.

## Aufruf
`/focus-tree <TAG> [Wünsche]` — z. B. `/focus-tree POL`, `/focus-tree ROM Äste Luftwaffe`, `/focus-tree POL BFFU-Balance groß`, `/focus-tree GRE nur Konzept`, `/focus-tree POL wild`, `/focus-tree POL Auswahl`.

Standards, wenn nichts gesagt wird: Profil `lfr`, Umfang laut Würfel, Entscheidung trifft Claude selbst (nicht nachfragen), Einbau + Commit + Push. „Auswahl“ = die 3 Konzepte zeigen und den Nutzer wählen lassen.

## Pflichtlektüre (in dieser Reihenfolge)
1. [references/design-handbuch.md](references/design-handbuch.md) — Regeln, Durchschnittstest, Pitch, Bewertung (Abschnitt 12: fertiges Beispiel)
2. [references/laender/TAG.md](references/laender/) — Lage, Bestand, Aufhänger, ungenutzte Ideen
3. Bei Bedarf: [architekturen.md](references/architekturen.md) · [mechaniken.md](references/mechaniken.md) · [belohnungen.md](references/belohnungen.md) · [balance.md](references/balance.md) · [benennung-und-stil.md](references/benennung-und-stil.md) · [spec-format.md](references/spec-format.md) · [referenz-studie.md](references/referenz-studie.md)

## Ablauf

### 0. Preflight
- `git status` / `git log -n 5 --oneline`; fremde Änderungen nie anfassen oder committen.
- Gibt es schon einen Baum für TAG (`common/national_focus/`, Feld `country`)? Dann ist der Normalfall **erweitern** (neue Äste in die bestehende Datei). Ersetzen nur auf ausdrücklichen Wunsch.
- SWE: siehe Dossier (nicht sinnvoll).

### 1. Land studieren
```
python S/study.py states TAG --core
python S/study.py country TAG        # was machen die Vorbilder?
python S/study.py original TAG       # was ist dort eigenständig?
```
Dazu `history/countries/TAG*.txt`, Startideen, Charaktere (`common/characters/LFR_TAG.txt`), vorhandene Decisions/BoP.

### 2. Würfeln
```
python S/roll.py TAG --n 3
```
Jedes Konzept = Architektur, Mechanik, Konfliktachse, Wahltyp, Rhythmus, Stil, Twist, Pflichten, Umfang. Das Gedächtnis (`assets/ledger.json`) vermeidet Wiederholungen. Würfel nicht „wegoptimieren“; höchstens ein Feld tauschen, wenn es historisch unsinnig ist (mit Begründung).

### 3. Drei Pitches, dann eine harte Wahl
Je Konzept ein Pitch nach Vorlage im Design-Handbuch (Titel, Kernfrage, 3–5 Säulen mit Haken → Aufbau → Weiche → Gipfel, die 2 Dinge, die noch kein Baum hat). Bewerten mit der 10-Punkte-Rubrik. Den mutigsten **stimmigen** wählen — **nicht mischen** (Mischen ergibt Durchschnitt).

### 4. Anti-Durchschnitt-Runde
Fünf Dinge aufschreiben, die der Durchschnittsbaum hier täte (z. B. Industrie-Spalte mit „Expand“-Titeln, +10 % Forschung, drei Ideologie-Wege). Mindestens drei davon ersetzen.

### 5. Grundriss zeichnen
`%skizze` in der Spec (Bausteine aus architekturen.md), mehrere Dateien sind gut (`00_skizze`, `10_politik`, …, zusammen an build.py). Dann
```
python S/build.py <scratch>/tag.focus --preview <scratch>/tag.png
```
Bild ansehen (höchstens 1–2×, klein) und ändern, bis 0 Layout-Fehler und die Form erkennbar ist. Spec und Bilder liegen im Scratchpad, nicht im Repo.

### 6. Inhalt
Jede `%focus`-Sektion füllen: konkrete Titel, Belohnungen mit Geschichte, mindestens eine Mechanik, Events mit Szene (Event-Aufruf immer als erste Zeile), `ai`-Gewichte mit Lage-Modifikatoren an jeder Weiche. Geister/Truppen/Gebäude über `%spirit`/`%unit`/Kurzbefehle, Decisions/Charaktere/Traits/BoP über `%file`. Keine `*_desc` außer Event-Text.

Drei LFR-Fallen, die der Linter prüft:
- **Forschungsboni** nur auf Kategorien, die das Land erforschen kann: Panzer- und Flugzeug-Ordner haben nur wenige Länder (`common/technology_tags`). Sonst Designs, Lagerbestand oder XP geben.
- **Panzer-Designs** als Scripted Effect mit Flag und `create_equipment_variant … allow_without_tech = yes`, nie `set_technology` für Chassis (AGENTS.md; Muster `common/scripted_effects/LFR_scripted_effects_POL.txt`).
- **Figuren** in `history/countries` rekrutieren und im Fokus per Flag `<figur>_unlocked` freischalten, nie `recruit_character` zur Laufzeit.

**Icons — zweistufig, nie der Automatik trauen:**
```
python S/iconpick.py liste.txt --country TAG --out icons.json      # Vorschlag
python S/iconpick.py --cands "id=stichworte" ... --used 01_icons.focus --sheet k.jpg
python S/iconpick.py --apply k.json id=3 --into 01_icons.focus
python S/iconpick.py --check 01_icons.focus
```
Einen Bogen aller Icons mit IDs ansehen. Sofort ersetzen: fremde Flaggen, Porträts anderer Personen, Ideologie-Symbole, Marine-Motive, Schrift in fremder Sprache.

### 7. Prüfen
```
python S/build.py <scratch>/tag.focus --stage <scratch>/stage
python S/lint.py --tag TAG --stage <scratch>/stage [--profile bffu|ffu|oak]
```
Bis **0 Fehler**. Warnungen ernst nehmen (Füll-Fokusse, gleiche Belohnungen, Fabrik-Ketten, fehlende Weltreaktion, Balance) und entweder beheben oder begründen.
Danach mit echten Spielgrafiken ansehen und neben GER halten:
```
python S/shot.py --file <scratch>/stage/common/national_focus/LFR_focus_TAG.txt --stage <scratch>/stage --out <scratch>/tag.jpg --width 2400 --state available
python S/shot.py --mod lfr --tag GER --out <scratch>/ger.jpg --width 2400
```

### 8. Zweiter Blick
Mit frischen Augen: Rubrik erneut, den Baum als Spieler im Kopf durchspielen (historisch, alternativ, „alles falsch gemacht“): Gibt es Sackgassen, tote Zeiten, unerreichbare Fokusse? Alles unter 4 Punkten überarbeiten.

### 9. Einbauen
```
python S/build.py <scratch>/tag.focus --install
python S/lint.py --tag TAG
python .agents/scripts/lfr_quick_check.py --files <erzeugte dateien> --sprites
```
`--force` nur nach Blick in `git diff` und Rücksprache. Für bestehende Bäume Äste gezielt per Edit einfügen statt überschreiben.

### 10. Abschluss
```
python S/roll.py --record TAG:architektur,mechanik,achse,wahl,rhythmus,stil,twist --note "kurz"
```
Commit + Push nach `lfr-git-safe-ship` (nur eigene Dateien, inklusive `assets/ledger.json`; nie `--force`). Bericht an den Nutzer: Kernidee, Säulen, Besonderheiten, Zahlen (Fokusse, Fokustage, Weichen), bewusste Abweichungen, Test im Spiel (Neustart; Konsole `tag TAG`, `focus.nochecks`) und was **nicht** im Spiel getestet ist.

## Definition of Done
- [ ] 0 Lint-Fehler, 0 Layout-Fehler, `lfr_quick_check` ohne Fehler; Kaliber-Warnungen behoben
- [ ] Icon-Bogen angesehen, Gesamtbild neben GER verglichen
- [ ] Rubrik ≥ 4 in jedem Punkt, mindestens zwei Ideen, die keine Vorlage hat
- [ ] Jede Säule mit Weiche oder eigenem Höhepunkt; Weltbezug (`available`/`bypass`/Events)
- [ ] Loc vollständig (BOM), keine `*_desc`, keine neuen Grafiken ohne Auftrag
- [ ] Ledger aktualisiert, gepusht, Grenzen offen genannt

## Harte Grenzen
- Keine Texte aus Vorbild-Mods kopieren — Strukturen und Ideen ja, Wortlaut und Code nein.
- Keine Darstellung von Holocaust/Verfolgung als Spielinhalt; keine Belohnung für Verbrechen.
- Keine ahistorischen Kriegsziele; keine neuen Grafiken/Porträts ohne Auftrag.
- Fremde/parallel bearbeitete Dateien nicht überschreiben.
