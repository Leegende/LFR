# Polen (POL) — Baum vorhanden: LFR_focus_POL.txt (253 Fokusse; nur noch erweitern)

## Ausgangslage 1936
Hauptstadt 215 Warschau. Ideologie: neutral 38, demokratisch 32, kommunistisch 19, faschistisch 11. 25 Kern-States, 45 Zivil, 25 Waffen; Stahl 477, Kohle 476, Alu 65, Öl 30.
Schlüssel-States: 215 Warschau · 40 Kielce/Radom · 516 Subkarpaten (Rzeszów, Tarnów) · 32 Kraków · 249 Katowice (Stahl, Kohle) · 63 Lwów · 214 Pomerellen (Gdynia) · 46 Wilno · 60 Poznań.
Charaktere: Start Mościcki und Sikorski; der Baum bringt Berater/Generäle mit Vanilla-Porträts (common/characters/LFR_POL_focus_characters.txt).
Bestand: nur Vanilla-Decision `political_actions`.

## Vorbild-Ansätze
April-Verfassung, Vierjahresplan, Danzig-Frage, Piłsudski-Nachfolge (OZN gegen Diktatur gegen König), Luftwaffen-Streit Rayski/Zając, Untergrundstaat, Spanien-Freiwillige.

## Historische Aufhänger
- Feb 1936: Front Morges (Opposition um Paderewski, Sikorski, Haller)
- Juni 1936: Kwiatkowskis Investitionsplan; 1936/37: Zentraler Industriebezirk (COP) — Stalowa Wola, Mielec, Rzeszów
- Feb 1937: Lager der Nationalen Einigung (OZN); Aug 1937: großer Bauernstreik
- Okt 1938: Zaolzie · 31. März 1939: britische Garantie
- Juli 1939: Pyry-Treffen (Enigma-Wissen an Briten/Franzosen)
- 1.9. / 17.9.1939 · Exil unter Sikorski · Anders-Armee 1941 · Warschauer Aufstand 1944

## Ungenutzte Ideen
- **Die Uhr von Pyry** (Aufklärung als Waffe): Kryptologen-Kette, die vor Kriegsausbruch an Verbündete verkauft oder behalten werden kann → Intel, Ausrüstung, Garantien.
- **COP als Bauprogramm**: Spieler wählt per Decision, welche der COP-Städte welches Werk bekommt (Stahl/Flugzeuge/Munition).
- **Die Stadt am Meer** (`anspruchsleiter` gespiegelt): Danzig halten unter deutschem Druck — Ultimatum-Events, Festung Westerplatte, Zugeständnisse mit Preis.
- **Vier Grenzen** (`kompass`): Westen, Osten, Norden, Süden als Spalten; jede Spalte Befestigung, Diplomatie, Offensive.
- **Devisen-Kontingent** (Gold der Nationalbank): kauft französische Kredite oder eigene Werke; später Rettung des Goldes ins Ausland (historisch über Rumänien).
- **Bauern, Legionäre, Städte** (`fraktionen`): Streik 1937 als Krise; Sanacja bleibt stark oder öffnet sich.
- **Exil-Hydra**: bei Kapitulation ein zweiter Baum-Teil (Exil-Armee, Heimatarmee, Aufstand) mit `available_if_capitulated`.
- **Morze i Kolonie**: skurriler Nebenast (Kolonialliga) als Stimmungs-/PP-Spiel.
- Kleine Gags mit Herz: Bär Wojtek als Truppenmoral-Event im Exil.

## Stolpersteine
Keine Marine in LFR (Gdynia = Handels-/Konvoi-Hafen). Teschen/Zaolzie-Ansprüche nur mit passenden States. Kein Panzer- und kein Luftfahrt-Forschungsordner: Panzer nur über die drei Designs in `common/scripted_effects/LFR_scripted_effects_POL.txt` (TKS, 7TP, 10TP), Flugzeuge nur als Lagerbestand.

**LFR-Besonderheit:** Danzig (State 305) gehört 1936 Polen (kein Freistaat). Die Danzig-Frage ist hier also eine deutsche Forderung gegen polnischen Besitz: Verteidigen, verhandeln oder gegen Garantien tauschen.
