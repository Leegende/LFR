# Architekturen (Grundrisse)

Jeder Grundriss steht in der Kurzform `%skizze` (siehe [spec-format.md](spec-format.md)) und wird mit `build.py <datei> --preview bild.png` geprüft. Er zeigt nur die **Form** (8–25 Knoten). Beim echten Baum wird jede Stelle zu einem Ast mit 3–12 Fokussen ausgebaut. Grundrisse kombinieren ist erwünscht (z.B. Sanduhr, deren untere Hälfte ein Fächer ist).

Allgemein: gleiche Reihe `dx >= 2`; Kinder immer tiefer als Eltern; Mutex nebeneinander; Linien nicht durch Knoten führen.

---

## sanduhr — Kronen-Sanduhr
Breite Wahl → enge gemeinsame Taille → zweite breite Wahl → Gipfel. Ideal, wenn zwei große Fragen nacheinander entschieden werden.

```
%skizze
w   8 0
a1 -4 1 @w req=w mutex=b1,c1
b1  0 1 @w req=w mutex=c1
c1  4 1 @w req=w
a2  0 1 @a1 req=a1
b2  0 1 @b1 req=b1
c2  0 1 @c1 req=c1
t1 -1 1 @b2 req=a2|b2|c2
t2  1 1 @b2 req=a2|b2|c2
hals 1 1 @t1 req=t1,t2
d1 -3 1 @hals req=hals mutex=e1
e1  3 1 @hals req=hals
d2  0 1 @d1 req=d1
e2  0 1 @e1 req=e1
gipfel 3 1 @d2 req=d2|e2
```
Fallen: Die Taille darf nicht fade sein (sie ist der gemeinsame Höhepunkt, z.B. Krise oder Kriegsbeginn). Die zweite Wahl soll auf der ersten aufbauen (Flags, `if` in Belohnungen).

## triptychon — Triptychon
Eine Wurzel, drei Flügel, Brücken auf halber Höhe.

```
%skizze
w 10 0
l1 -6 1 @w req=w
m1  0 1 @w req=w
r1  6 1 @w req=w
l2 -1 1 @l1 req=l1
l3  1 1 @l1 req=l1
m2  0 1 @m1 req=m1
r2 -1 1 @r1 req=r1
r3  1 1 @r1 req=r1
br1 -3 1 @m2 req=l3,m2
br2  3 1 @m2 req=m2,r2
lg -1 2 @l2 req=l2|l3
mg  0 1 @m2 req=m2
rg  1 2 @r3 req=r2|r3
```
Fallen: Drei gleich aufgebaute Flügel wirken wie Formular. Jeder Flügel braucht eine eigene innere Form (Raute, Kette, Gabel).

## doppelkern — Doppelkern mit Kommandozentrale
Zwei Start-Kerne laufen in einer Schaltstelle zusammen; von dort strahlen Schienen aus.

```
%skizze
a 4 0
b 14 0
a2 0 1 @a req=a
b2 0 1 @b req=b
a3 0 1 @a2 req=a2
b3 0 1 @b2 req=b2
hub 9 3 req=a3,b3
s1 -6 1 @hub req=hub
s2 -2 1 @hub req=hub
s3  2 1 @hub req=hub
s4  6 1 @hub req=hub
s1b 0 1 @s1 req=s1
s2b 0 1 @s2 req=s2
s3b 0 1 @s3 req=s3
s4b 0 1 @s4 req=s4
```
Fallen: Die Zentrale muss etwas **können** (Decision-Kategorie, Mechanik, Nationalgeist-Ausbau), sonst ist sie nur ein Umweg.

## tiefenachse — Tiefenachse mit Seitenkapellen
Langer Hauptstrang, optionale Seitenäste.

```
%skizze
s0 8 0
s1 0 1 @s0 req=s0
k1 -4 1 @s1 req=s1
k1b 0 1 @k1 req=k1
s2 0 1 @s1 req=s1
s3 0 1 @s2 req=s2
k2  4 1 @s3 req=s3
k2b 0 1 @k2 req=k2
s4 0 1 @s3 req=s3
s5 0 1 @s4 req=s4
k3 -4 1 @s5 req=s5
s6 0 1 @s5 req=s5
gipfel 0 1 @s6 req=s6
```
Fallen: Der Strang darf nicht zur reinen Warteschlange werden: auf dem Strang Bedingungen, Events und Wendungen; in den Kapellen Spezialitäten.

## tuerme — Rautentürme (Standard, sparsam)
Die Form, die der Durchschnitt nimmt. Nur, wenn die Türme sichtbar verschieden sind.

```
%skizze
a 4 0
b 12 0
a1 -2 1 @a req=a mutex=a2
a2  2 1 @a req=a
a3  0 2 @a req=a1|a2
b1  0 1 @b req=b
b2 -2 1 @b1 req=b1
b3  2 1 @b1 req=b1
b4  0 2 @b1 req=b2,b3
```

## zeitstrahl — Kriegs-Zeitstrahl
Rückgrat aus Phasen (mit Datum- oder Kriegsbedingung), Seitenzweige je Phase.

```
%skizze
p36 8 0
s1 -3 1 @p36 req=p36
s2  3 1 @p36 req=p36
s3  0 1 @s1 req=s1
p38 0 3 @p36 req=p36
s4 -3 1 @p38 req=p38 mutex=s5
s5  3 1 @p38 req=p38
s6  0 1 @s4 req=s4
p40 0 3 @p38 req=p38
s7 -3 1 @p40 req=p40
s8  3 1 @p40 req=p40
p42 0 3 @p40 req=p40
```
Fallen: Ohne `available`/`bypass` klickt man 1937 die Ostfront ab. Phasen an Weltlage binden.

## leiter — Entscheidungsleiter
Folge von Zweiergabeln; die Kombination ergibt den Bautyp.

```
%skizze
w 8 0
a1 -2 1 @w req=w mutex=b1
b1  2 1 @w req=w
m1  0 2 @w req=a1|b1
a2 -2 1 @m1 req=m1 mutex=b2
b2  2 1 @m1 req=m1
m2  0 2 @m1 req=a2|b2
a3 -2 1 @m2 req=m2 mutex=b3
b3  2 1 @m2 req=m2
top 0 2 @m2 req=a3|b3
```
Fallen: Jede Sprosse muss zur vorigen passen oder ihr widersprechen (mit Folgen), sonst sind es drei Münzwürfe. Der Gipfel wertet die Kombination aus.

## stern — Nabe und Speichen
Ein Schlüsselfokus oben, Speichen nach unten, unten ein Ring aus Synergien.

```
%skizze
hub 12 0
s1 -8 1 @hub req=hub
s2 -4 1 @hub req=hub
s3  0 1 @hub req=hub
s4  4 1 @hub req=hub
s5  8 1 @hub req=hub
s1b 0 1 @s1 req=s1
s2b 0 1 @s2 req=s2
s3b 0 1 @s3 req=s3
s4b 0 1 @s4 req=s4
s5b 0 1 @s5 req=s5
r1 2 1 @s1b req=s1b,s2b
r2 2 1 @s2b req=s2b,s3b
r3 2 1 @s3b req=s3b,s4b
r4 2 1 @s4b req=s4b,s5b
```
Fallen: Speichen dürfen unterschiedlich lang sein, das bricht die Symmetrie. Jeder Ring-Knoten erzählt die Verbindung zweier Bereiche.

## archipel — Archipel
Viele kleine Inseln mit eigenen Auslösern, bewusst asynchron.

```
%skizze
a0 2 0
a1 -1 1 @a0 req=a0
a2  1 1 @a0 req=a0
b0 9 1
b1 0 1 @b0 req=b0
b2 0 1 @b1 req=b1
c0 15 0
c1 -1 1 @c0 req=c0 mutex=c2
c2  1 1 @c0 req=c0
d0 4 5
d1 0 1 @d0 req=d0
e0 13 4
e1 -1 1 @e0 req=e0
e2  1 1 @e0 req=e0
```
Fallen: Inseln brauchen sichtbare Auslöser (`available` mit Tooltip), sonst wirkt der Baum unfertig. Eine Leitinsel als Einstieg deutlich platzieren.

## trichter — Trichter zum Gipfel
Breite Basis, die sich zum einen Entscheidenden verengt.

```
%skizze
a 2 0
b 6 0
c 10 0
d 14 0
e 18 0
ab 4 1 req=a,b
c1 10 1 req=c
de 16 1 req=d,e
l 7 2 req=ab,c1
r 13 2 req=c1,de
g 10 3 req=l,r
```
Fallen: Der Gipfel muss gewaltig sein (einzigartige Mechanik, große Festung, Gegenoffensive), sonst enttäuscht der Aufwand.

## faecher — Fächer
Schmaler Anfang, später viele Endgame-Richtungen.

```
%skizze
w 10 0
t1 0 1 @w req=w
t2 0 1 @t1 req=t1
f1 -8 2 @t2 req=t2 mutex=f2
f2 -4 2 @t2 req=t2
f3  0 2 @t2 req=t2
f4  4 2 @t2 req=t2 mutex=f5
f5  8 2 @t2 req=t2
g1 0 1 @f1 req=f1
g2 0 1 @f2 req=f2
g3 0 1 @f3 req=f3
g4 0 1 @f4 req=f4
g5 0 1 @f5 req=f5
```
Fallen: Der schmale Anfang braucht schnelle, befriedigende Fokusse (Presto, Events). Fächer-Enden müssen sich wirklich unterscheiden.

## duell — Duell zweier Lager
Gespiegelte Rivalen, ausschließend oder an einer Krise verschmelzend.

```
%skizze
w 9 0
a1 -4 1 @w req=w mutex=b1
b1  4 1 @w req=w
a2 -1 1 @a1 req=a1
a3  1 1 @a1 req=a1
b2 -1 1 @b1 req=b1
b3  1 1 @b1 req=b1
a4  1 1 @a2 req=a2|a3
b4  1 1 @b2 req=b2|b3
krise 0 4 @w req=a4|b4
```
Fallen: Spiegeln heißt nicht kopieren. Lager A und B nutzen verschiedene Mechaniken oder Belohnungsarten.

## wabe — Waben-Geflecht
Versetzte Rauten, die sich gegenseitig speisen.

```
%skizze
a 4 0
b 8 0
c 2 1 req=a
d 6 1 req=a|b
e 10 1 req=b
f 4 2 req=c|d
g 8 2 req=d|e
h 2 3 req=f
i 6 3 req=f|g
j 10 3 req=g
k 4 4 req=h,i
l 8 4 req=i,j
```
Fallen: Bei reinem Geflecht verliert der Spieler die Orientierung. Jede Wabe braucht ein Thema, Farben über `text_icon` helfen.

## jahreszyklus — Planjahr-Zyklen
Wiederkehrende Jahresblöcke mit Quoten.

```
%skizze
p1 8 0
q1 -2 1 @p1 req=p1 mutex=r1
r1  2 1 @p1 req=p1
z1  0 2 @p1 req=q1|r1
p2  0 1 @z1 req=z1
q2 -2 1 @p2 req=p2 mutex=r2
r2  2 1 @p2 req=p2
z2  0 2 @p2 req=q2|r2
p3  0 1 @z2 req=z2
```
Fallen: Jeder Zyklus braucht eine Steigerung (höhere Quoten, neue Kosten), nicht dreimal dasselbe.

## doppelhelix — Doppelhelix
Zwei Stränge, die sich regelmäßig verzahnen.

```
%skizze
a0 6 0
b0 10 0
x1 8 1 req=a0,b0
a2 -2 1 @x1 req=x1
b2  2 1 @x1 req=x1
a3 0 1 @a2 req=a2
b3 0 1 @b2 req=b2
x4 8 4 req=a3,b3
a5 -2 1 @x4 req=x4
b5  2 1 @x4 req=x4
x6 8 6 req=a5,b5
```

## kompass — Kompassrose
Spalten folgen der Landkarte (West → Ost), Reihen der Zeit; ein Mittelbau verbindet.

```
%skizze
m 10 0 "Mitte"
w1 -8 1 @m req=m "West"
o1  8 1 @m req=m "Ost"
w2 0 1 @w1 req=w1
o2 0 1 @o1 req=o1
m2 0 2 @m req=m "Kern"
n -3 1 @m2 req=m2 mutex=s "Nord"
s  3 1 @m2 req=m2 "Süd"
w3 0 2 @w2 req=w2
o3 0 2 @o2 req=o2
end 0 2 @m2 req=n|s
```
Fallen: Ohne Geografie-Bezug (echte States, Nachbar-Events) ist es nur ein Triptychon mit Zusatzspalten.
