# Balance

Gemessen als **Summe einer Partie je Fokusjahr** (365 Fokustage): Weichen werden zufällig entschieden, alles Erreichbare wird abgeschlossen (`balance.py`). Events und Decisions sind nicht enthalten, ebenso wenig Exil-Fokusse (`available` mit `has_capitulated = yes`).

## Referenzwerte (Median)

| Profil / Rolle | Zivil | Waffen | Werft | Bauplätze | PP | Stab | WS | Manpower | Army XP | Techboni |
|---|---|---|---|---|---|---|---|---|---|---|
| LFR Großmacht | 5,9 | 10,6 | 0 | 17,5 | 72 | +4 % | +6 % | 125k | 69 | 2,2 |
| LFR Kleinstaat | 4,4 | 6,6 | 0 | 12,7 | 43 | +7 % | +8 % | 29k | 50 | 2,6 |
| BFFU Großmacht | 2,7 | 3,4 | 1,7 | 10,2 | 43 | +2 % | +2 % | 0 | 5 | 2,2 |
| BFFU Kleinstaat | 1,6 | 2,2 | 0,6 | 5,0 | 38 | +1 % | +1 % | 3k | 12 | 1,4 |
| FFU Großmacht | 5,0 | 3,5 | 2,5 | 12,7 | 32 | +3 % | 0 | 0 | 8 | 1,8 |
| FFU Kleinstaat | 2,5 | 2,4 | 0 | 6,1 | 46 | +5 % | +5 % | 5k | 12 | 1,6 |
| OAK Großmacht | 1,7 | 6,7 | 2,9 | 16,0 | 76 | +2 % | +3 % | 20k | 56 | 3,0 |
| OAK Kleinstaat | 1,5 | 1,9 | 1,9 | 7,3 | 61 | +1 % | +2 % | 0 | 30 | 2,0 |

**Befund:** LFR vergibt je Fokusjahr zwei- bis dreimal so viele Waffenfabriken wie BFFU/FFU (GER-Ausnahme: ~2). Das ist eine Designentscheidung des Mods, kein Fehler. Standard für neue Bäume ist das Profil `lfr`, damit neue Länder neben den bestehenden mithalten können. Sagt der Nutzer „BFFU-Balance“ oder „FFU-Balance“, das Profil wechseln und die Werte unskaliert übernehmen.

## Arbeitsweise
1. Vor dem Schreiben ein Budget festlegen: erwartete Spielzeit (Fokustage eines Durchlaufs), daraus Summen.
   Beispiel Kleinstaat, 2600 Tage ≈ 7 Fokusjahre → ~46 Waffen, ~31 Zivil, ~90 Bauplätze.
2. Budget auf Säulen verteilen (Industrie bekommt viel, Politik wenig Fabriken).
3. `lint.py --tag TAG [--profile bffu]` zeigt Abweichungen außerhalb 0,4–1,7× (`assets/targets.json`).
4. Boni, die in **jeder** Partie kommen, zählen voll; Boni hinter Weichen zählen nur halb so stark.

## Ressourcen
Keine außereuropäischen Ressourcen-Regionen: Gummi nur aus Kolonien/Raffinerien. Wer keine eigenen Ressourcen hat (z.B. Öl), braucht dafür eine Säule, Decision oder Abkommen — sonst steht die Industrie.
