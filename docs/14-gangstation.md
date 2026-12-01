# 14 – Gangstation: Tor mit Türspule, Gang, Napf (Planung 30.11.2026)

Ein Teststand für die eigenen Katzen: ein **kleiner Eingang mit einem Tor, in dem die Antenne sitzt**, dahinter ein **Gang von gut 40 cm** mit einer **Ablage für den Futternapf** am Ende. Die Katze läuft durch die Spule zum Napf und wieder hinaus. So lässt sich das Prinzip der Türspule ([08](08-erkennung-und-chippruefung.md#antenne-an-der-türöffnung)) an echten Katzen prüfen, ohne Falle und ohne Metall.

**Anlass:** Die selbst gewickelte Türspule (222 × 244 mm, 578,9 µH) liest laut Entwickler sehr gut (30.11.2026). Zuerst war ein Brett mit einer neuen Spule 35 × 35 cm in der Türführung der Vereinsfalle geplant ([05](05-antenne.md#brett-mit-spule-in-der-türführung-test-ab-30112026)). **Planänderung 30.11.2026:** stattdessen diese Station, mit der vorhandenen Türspule.

**Stand 01.12.2026:** Fusion-Skript `cad/Gangstation/Gangstation.py` (Rev. 2: Spule gemessen, außen 225 × 245 mm, Nut 5 mm breit). Ohne Fusion geprüft (Maße, Druckbett, Überschneidungen aller Teile, Öffnung und Gang frei) und gegen eine Nachbildung der Fusion-API durchgespielt. **Noch nicht in Fusion gelaufen, noch nicht gedruckt.** Schnittbilder: [`cad/Gangstation/schnitte.png`](../cad/Gangstation/schnitte.png).

## Vorgaben (30.11.2026)

| Punkt | Vorgabe |
|---|---|
| Eingang | kleiner Eingang, **Tor mit der Antenne**, gedruckt |
| Antenne | die vorhandene **Türspule 222 × 244 mm** (Drahtmitte), Öffnung 190 × 220 wie bei der Kastenfalle |
| Gang | ca. 40 cm, **innen 25 cm hoch** wie die Kastenfalle |
| Dach | die zwei vorhandenen **Polycarbonatplatten 214 × 236 × 4 mm**, hintereinander, 236 quer. (Die Angabe „ca. 45 cm breit und 40 cm tief“ ließ sich mit zwei Platten nicht decken, nachgefragt.) |
| Seitenwände | gedruckt |
| Boden | **gedruckt** |
| Ende | Ablage für einen Futternapf (Napf des Entwicklers: unten Ø 75, oben Ø 105, 45 mm hoch) |

## Aufbau

```
  Seitenansicht (Katze läuft nach rechts)

   Tor_oben  ┌──┐═════ Dach_vorn ══════╤═════ Dach_hinten ═════╗   ═ Polycarbonat in der Dachnut
             ├──┤ Wand_vorn    ┆ Wand_hinten                 ║║  ┆ Fuge der Seitenwände (180 mm)
   Tor_unten │▓ │              ┆                    ┌──────┐ ║║  ▓ Spule im Tor
             │▓ │              ┆                    │Ablage│ ║║
             └▓─┘▁▁▁ Boden_vorn ▁▁▁▁▁▁│▁▁ Boden_hinten ▁▁▁└──────┘▁║║  Rueckwand
             ◄30►◄─────────────── Gang 428 mm ──────────────────►
```

| | Maß |
|---|---|
| Außen | 464 × 249 × 262 mm (lang × breit × hoch) |
| Gang innen | 428 mm lang, 250 mm hoch, 235 mm breit zwischen den Wänden (227 an den Dachschienen oben, 229 an den Randleisten unten) |
| Öffnung im Tor | 190 × 220 mm, Schwelle 12 mm über dem Boden des Gangs (16 mm über dem Untergrund), untere Ecken R 10 |
| Spule | **gemessen 01.12.2026: außen 225 × 245 mm** (22,5 × 24,5 cm, nach der Schablone wären es 223,4 × 245,4). Drahtmitte 223,6 × 243,6 mm: Seiten 16,8 mm neben der Öffnung, unten 8 mm darunter, oben 15,6 mm darüber |
| Napfablage | 150 × 140 × 30 mm vor der Rückwand, Napfmulde Ø 78, 3 mm tief |

**Tor** (zwei Teile, weil es mit 262 mm nicht auf den A1 passt): `Tor_unten` (zwei Pfosten und Schwelle) und `Tor_oben` (Querbalken), verbunden mit **zwei Holzdübeln 6 × 30**. Kein Metall am Tor.

- In der Vorderseite eine **Nut 5 mm breit, 4,5 mm tief** für das Spulenbündel (ca. 1,4 × 3 mm), darüber eine **Vertiefung 10 × 1,5 mm** für die Deckel. Die Nut folgt dem gemessenen Außenmaß (`SPULE_AUSSEN`), das Bündel darf 1,8 mm je Seite davon abweichen: **Außenmaß 221,4–228,6 × 241,4–248,6 mm**. Mit 5 statt 4 mm Breite ist es auch egal, ob die 225 × 245 außen oder an der Drahtmitte gemessen sind.
- `Deckel_unten` und `Deckel_oben` halten die Spule und werden bündig eingedrückt, **Klemmrippen** wie beim Antennendeckel der Napfstation (Spalt 0,15, Rippen drücken 0,15).
- Die **Zuleitung** läuft in einem Kanal oben rechts (von vorn gesehen) aus dem Tor, `Deckel_oben` deckt den Kanal ab.
- Hinten je Seite ein **Schlitz** für die Seitenwand.

**Gang:**

- `Boden_vorn` und `Boden_hinten`: Platte 4 mm mit **Randleisten** (30 mm hoch), in deren Schlitzen die Seitenwände 20 mm tief stehen.
- Vier Seitenwände, 4 mm stark, oben eine **Dachschiene** (8 mm) mit der **Dachnut**. Die Dachplatten stecken je Seite 4,5 mm in der Nut. Die Fugen liegen versetzt: Boden und Dach bei 214 mm, Seitenwände bei 180 mm.
- `Rueckwand`: Platte mit zwei Pfosten, deren Schlitze die Wandenden halten. Sie reicht bis knapp unter das Dach.
- **Napf füllen:** die hintere Dachplatte nach hinten herausziehen (sie gleitet über die Rückwand).

## Was das Modell sagt

Gleiche Spule und Öffnung wie die Türspule der Kastenfalle, aber ohne Metall daneben (`python3 sim/vergleich.py --tuer`, Variante „Stirnbrett 222x244“). Auf dem Weg durch das Tor (Nacken 10–20 cm hoch, Chip längs) bleibt auf jeder Laufbahn mindestens Feldreserve **5,9**, wenn die 97er im Freifeld 15 cm schafft, und **2,7** bei 11 cm. Dass der untere Schenkel hier 4 mm über statt 12 mm unter dem Boden liegt, ändert daran nichts. Am Napf liest die Spule nichts, sie ist 30–40 cm entfernt. Gelesen wird beim Hinein- und beim Hinausgehen.

## Drucken

PETG, Schicht 0,2 mm, ohne Stützen. Alle Teile passen auf den A1 (Rückwand 249,5 × 248,6 mm, knapp).

| Teil | Größe (mm) | Lage beim Druck |
|---|---|---|
| `Tor_unten` | 249 × 236 × 30 | auf der Rückseite, Nut oben |
| `Tor_oben` | 249 × 30 × 26 | auf der Rückseite, Nut oben |
| `Deckel_unten`, `Deckel_oben` | 233 × 232 × 1,5 bzw. 232 × 26 × 1,5 | flach |
| `Boden_vorn`, `Boden_hinten` | 249 × 214 × 34 bzw. 249 × 220 × 34 | Platte unten |
| `Wand_links_vorn`, `Wand_rechts_vorn` | 248 × 188 × 8 | Außenseite unten |
| `Wand_links_hinten`, `Wand_rechts_hinten` | 248 × 248 × 8 | Außenseite unten |
| `Rueckwand` | 250 × 249 × 14 | auf der Rückseite, Schlitze oben |
| `Napfablage` | 150 × 140 × 30 | aufrecht |

Die Schlitze auf der Rückseite der Torteile liegen auf dem Bett (Brücke 4,4 mm). **Zuerst `Tor_oben` drucken** (klein) und Bündel und `Deckel_oben` darin probieren.

## Zusammenbau

1. **Spule gemessen** (01.12.2026: 225 × 245 mm außen, steht in `SPULE_AUSSEN`). Wird sie neu gewickelt oder anders abgebunden, neu messen und eintragen.
2. `Boden_vorn` und `Boden_hinten` hintereinander legen, `Tor_unten` mit der Rückseite an `Boden_vorn`.
3. Seitenwände von oben in die Randleisten und vorn in die Schlitze von `Tor_unten` stecken (vorn die kurzen, hinten die langen).
4. Dübel in `Tor_unten`, `Tor_oben` aufsetzen.
5. `Rueckwand` von oben über die Wandenden schieben, Napfablage hinein.
6. Dachplatten von hinten in die Dachnuten schieben.
7. **Spule** von vorn in die Nut drücken, Ecken zuerst, Zuleitung verdrillt im Kanal nach oben. Deckel eindrücken.
8. Lesemodul (ZC-134) an die Zuleitung, nicht neben Metall. Die Katze darf die Leitung nicht erreichen.

## Testen

Schritte 26–28 in [06](06-testplan.md#gangstation-14):

1. **Eingebaut nachmessen:** L und Rs der Spule im Tor bei 100 kHz und 1 kHz. Ohne Metall sollte sich gegenüber der freien Spule kaum etwas ändern.
2. **Lesestrecke mit dem Testchip** am Stab, längs, durch die Öffnung: mittig und 6 cm links und rechts, 6, 12 und 18 cm über dem Boden des Gangs, von 25 cm vor dem Tor bis 30 cm dahinter. Zum Vergleich dieselbe Messung mit der 97er am selben Modul.
3. **Katzen:** je Katze Durchgänge und Lesungen zählen (hinein und hinaus), Chiplage aus der Tabelle [Katzen: Chiplage und Lesung](06-testplan.md#katzen-chiplage-und-lesung) dazu. Besonders die Katzen, die an der Napfstation schlecht gelesen wurden.

## Offen

- Wo Lesemodul und Akku sitzen (z. B. oben auf dem Tor in einem kleinen Gehäuse) und ob ESP32 und App der Napfstation die Lesungen aufzeichnen sollen.
- Ob die Katzen durch den 23 cm breiten Gang bis zum Napf gehen und wieder hinaus. Die Rückwand ist geschlossen, die Katze muss sich umdrehen oder rückwärts gehen.
