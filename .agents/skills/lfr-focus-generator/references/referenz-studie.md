# Referenz-Studie: BFFU, FFU, Hearts of Oak, Horstorical

Stand 2026-12-16. Neu rechnen: `study.py stats`, je Land `study.py country TAG`, je Baum `study.py tree <mod> TAG [--rows 6]`, Einzelfokus `study.py focus <mod> <id>`, Überschneidung `study.py original TAG`. Pfade der Mods stehen in `scripts/hoi4parse.py` (FFU und BFFU-DEV lagen am 16.12.2026 auf dem Desktop statt unter `E:`).

## Kennzahlen (Median je Baum, Bäume ab 30/40 Fokussen)

| | BFFU | FFU | OAK | Horstorical | Vanilla | LFR-Bestand |
|---|---|---|---|---|---|---|
| Fokusse | 118 | 70 | 117 | 98 | 168 | 92–259 |
| Breite × Höhe | 54×14 | 43×11 | 47×13 | 43×11 | 64×14 | |
| Wurzeln | 5 | 5 | 6 | 5 | 6 | |
| Mutex-Paare | 14 | 5 | 12 | 9 | 22 | |
| Fokustage gesamt | 4724 | 3316 | 3858 | 3788 | 9877 | |
| Mutex je 100 Fokusse | 11 | 7 | 10 | 9 | | |
| Bypass je 100 | 36 | 33 | 49 | 7 | 56 | 3 |
| `available` je 100 | 71 | 68 | 71 | 42 | 94 | 12 |

**Dauern (Tage):** BFFU 35 (47 %), 70 (14 %); FFU 35 (63 %); OAK 35 (55 %); Horstorical 35 (85 %). LFR: 21 (56 %), 28 (21 %), 35 (17 %) — LFR-Kosten = Tage (`FOCUS_POINT_DAYS = 1`).

**Eigenständigkeit** (`study.py original`): GER-Fokusse, die nicht aus Vanilla stammen: BFFU 135/259, FFU 170/179, OAK 150/157, Horstorical 25/142.

## Was jede Vorlage lehrt

### BFFU — Größe und Systeme
- Breite Bäume mit 5 Wurzeln, viel Bypass und `available`: Der Baum passt sich der Weltlage an.
- Belohnungen sind oft **Variablen/Tooltips** (Mechaniken im Hintergrund), je 100 Fokusse ~50 Variablen-Änderungen, ~41 Gebäude, ~20 Bauplätze.
- Kleine, häufige Beträge; Techboni 0,5–1,0; Forschungsslot genau einmal.
- Entscheidungen innen: innere Kreise (Parteikanzlei, Göring vs Speer vs Schacht vs Todt), IG Farben (Öl vs Gummi), MEFO, U-Boot vs Plan Z, Udet/Wever.
- **Übernehmen:** Machtkämpfe als Weichen, Reaktion auf Weltlage, Größe durch Schichten statt durch Zahlenketten.

### FFU — kompakte Dichte
- Kleinere Bäume (~70), wenige Mutex-Paare, dafür dichte Belohnungen: je 100 Fokusse ~51 Gebäude, ~26 Bauplätze, ~11 Einheiten-Spawns, Eisenbahnen, State-Cores, Operations-Token.
- Große Beträge (Manpower 50–150k, 3–8 Fabriken).
- **Übernehmen:** Karte spürbar ändern (Truppen, Schienen, Schäden), starke Einzelbelohnungen, Tempo.

### Hearts of Oak — Armee- und Commonwealth-Detail
- Hohe Bypass-Quote: nichts blockiert, weil die Welt sich anders entwickelt.
- Ausrüstung in Stockpile, Einheiten, Ressourcen, Doktrin-Rabatte und tägliche Mastery als Belohnungsarten.
- Gemeinsame Bäume (Kanada/Irak), Heimatverteidigung vs Bomber, Inskip vs Churchill, Shadow Factories.
- **Übernehmen:** Ausrüstung/Doktrin/Truppen statt „+X %“, Bypass großzügig.

### Horstorical — Multiplayer-Klarheit
- Fast immer 35 Tage, wenig Bedingungen, sehr lesbare Spalten, starke Manpower-/Auslandsbau-Boni (`add_offsite_building`).
- Große Weichen mit Schlagkraft (King's Party vs Edward Abdicates; „Inheritor of Lenin“ vs „Faithful Servant“; Fianna Fáil vs Fine Gael).
- **Übernehmen:** Entscheidungen, die man in einem Satz versteht; ein klarer Start und ein starkes Ende.

### Vanilla (nur zum Vergleich)
Sehr viele 70-Tage-Fokusse, 94 % mit `available`, viele Events und Kriegsziele. Für LFR zu lang und zu zäh — nur die Idee der Weltreaktion übernehmen.

## Muster, die überall wiederkehren (nicht einfach abschreiben)
Industrie-Spalte, Heeres-Spalte, Luftwaffen-Spalte, Politik mit 2–3 Wegen, „Sonderbau“ (Forschung), Gipfel mit Forschungsslot. Wer genau das baut, bekommt den Durchschnitt. Ein neuer Baum braucht **mindestens zwei** Dinge, die keine Vorlage hat (siehe design-handbuch.md).

## Land-Themen der Vorbilder
Stehen in den Länderdossiers ([laender/](laender/)) mit eigenen Ideen. Nichts wörtlich übernehmen: Ideen und Mechaniken als Anregung, Struktur und Texte neu.
