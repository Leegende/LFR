# Benennung und Stil

## Fokus-Titel
Gemessen (Median): Referenzen 20–22 Zeichen, ~3 Wörter; LFR-Bestand 24 Zeichen. Ziel: **2–4 Wörter, höchstens 40 Zeichen**, ohne Zeilenumbruch lesbar.

**Jeder Titel nennt etwas Konkretes.** Ort, Person, Programm, Gesetz, Waffe, Ereignis, Schlagwort der Zeit.

| Durchschnitt | Besser |
|---|---|
| Expand the Industry | Stalowa Wola Furnaces |
| Improve the Army | Twelve Divisions by Harvest |
| Develop Aircraft Production | The Okęcie Night Shift |
| Modernize Infrastructure | Rails to Gdynia |
| Political Reform | Silence the Sejm |

Werkzeuge gegen Einerlei:
- **Formen mischen:** Nomenphrase, Befehl („Arm the Carpathians“), Zitat („No, No, Never!“), Frage („Whose Ukraine?“), Zahl/Datum („The Seventeenth of September“), Operation (Codename).
- **Lokale Wörter sparsam** (Sanacja, Honvéd, Päämaja) — höchstens jeder fünfte Titel, verständlich aus dem Kontext.
- **Serien** mit Muster sind gut, wenn sie selten sind (z.B. drei „Year of …“ für Planjahre).
- **Floskel-Alarm** (`lint.py`): expand, develop, improve, modernize, effort, support, national, focus als Titelanfang. In LFR tauchen „Corps“, „Works“, „Heavy“, „Arms“ in fast jedem Baum auf — nur mit gutem Grund.
- Keine Anachronismen, keine Jahre in Klammern, kein „I/II/III“, wenn ein echter Name möglich ist.

## Fokus-Sprache
Englisch (LFR-Loc ist `l_english`). Deutsche Begriffe nur als historische Eigennamen in deutschen Bäumen (Reichswerke, Heereswaffenamt), passend zum Bestand.

## Keine Fokus-Beschreibungen
CLAUDE.md: keine `*_desc` für Fokusse. Der Titel muss alles tragen; Erklärungen gehören in Tooltips (`*_tt`) oder Events.

## Events
- Titel wie eine Schlagzeile oder ein Ort („The Colonels Take the Chair“, „Night at Belweder“).
- Text: 2–4 Sätze, **eine Szene**: wer, wo, was steht auf dem Spiel. Nichts wiederholen, was der Fokus schon sagt.
- Optionen klingen wie Sätze einer Person („Order and continuity.“), nicht „OK“. Jede Option hat einen eigenen Preis oder Gewinn.
- `ai_chance` an jeder Option.

## Tooltips
- Kurz, mit Zahlen: `§g   -§! +1 Forschungsslot` bzw. englisch.
- Bedingungen als Satz: „Sandomierz is under our control“.
- Variablen-Werte: `$RIGHT|+=0$` bzw. `[?var|0]`.

## Icons
- `icons.py <stichworte>` sucht und zeigt, wie oft LFR ein Icon schon nutzt. Bevorzugt unbenutzte, inhaltlich passende.
- Ein Icon höchstens 3× je Baum; verschiedene Säulen bekommen verschiedene Bildsprache.
- Keine neuen Grafiken ohne Auftrag.
- Marine-Icons nicht vorhanden/sinnlos (keine Marine).

## Titelleisten (`style:`)
Funktional einsetzen, nicht zufällig: `LFR_keystone_focus_style` (Gipfel/Schlüssel), `LFR_industry_focus_style`, `LFR_army_focus_style`, `LFR_air_focus_style`, `LFR_intel_specops_focus_style`, `LFR_diplomacy_focus_style`, `LFR_council_focus_style` (Politik/Rat). Länderfarben: `LFR_crown_royal_focus_style`, `LFR_commonwealth_focus_style`, `LFR_axis_iron_focus_style`, `LFR_soviet_focus_style`, `LFR_imperial_roman_focus_style`, `LFR_emerald_republic_focus_style`, `LFR_crescent_coalition_focus_style`, `LFR_ger_*` (nur Deutschland). Alle: `common/national_focus/00_titlebar_styles.txt`.

## KI-Gewichte
`ai_will_do` ist nicht Dekoration: historischer Weg 10+, Alternativen klein, Kriegsfokusse mit `modifier = { factor = 0 has_war = no }` o.ä. LFR setzt fast nie Modifier — ein leichter Vorteil, wenn der neue Baum das tut.
