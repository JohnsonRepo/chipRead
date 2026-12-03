# 14 – Gangstation: Tor mit Spule, Gang 35 × 35 cm, Napf (Planung 30.11.2026)

Ein Teststand für die eigenen Katzen: ein **Eingang mit einem Tor, in dem die Antenne sitzt**, dahinter ein **Gang von gut 40 cm** mit einer **Ablage für den Futternapf** am Ende. Die Katze läuft durch die Spule zum Napf und wieder hinaus. So lässt sich das Prinzip der Spule um die Türöffnung ([08](08-erkennung-und-chippruefung.md#antenne-an-der-türöffnung)) an echten Katzen prüfen, ohne Falle und ohne Metall.

**Verlauf:**

- **30.11.2026:** Statt eines Bretts mit Spule in der Türführung der Vereinsfalle ([05](05-antenne.md#brett-mit-spule-in-der-türführung-test-ab-30112026)) diese Station. Rev. 1/2: Gang innen 25 cm hoch, die vorhandene Türspule 222 × 244 mm (28 Windungen, 578,9 µH, außen 225 × 245 mm), Dach aus zwei Polycarbonatplatten in Nuten der Wände. Steht in der Git-Geschichte (Commit `c5a4149`).
- **01.12.2026 (Rev. 3, gilt jetzt):** Die Falle für den Verein soll **innen 35 × 35 cm** groß werden. Die Station deshalb gleich in dieser Größe, damit die **spätere Antennengröße** getestet wird: Spule 35 × 35 cm. Das Dach bleibt ein Fensterstreifen aus den zwei Polycarbonatplatten, links und rechts gedruckte Dachleisten.
- **03.12.2026 (Rev. 4):** Frei gewickelte Spulen behalten ihre Form schlecht (die Türspule ist trotz Klebeband locker und lässt sich leicht stauchen). Deshalb wird die Spule 35 × 35 **direkt in die Nut des Tors gewickelt** (Entscheidung des Entwicklers), die Nut gibt die Form vor. Die inneren Ecken der Nut sind dafür mit R 2,5 gerundet. Die Wickelschablone wird für diese Spule nicht gebraucht.

**Stand 03.12.2026:** Fusion-Skript `cad/Gangstation/Gangstation.py` (Rev. 4). Ohne Fusion geprüft (Maße, Druckbett, Überschneidungen aller Teile, Öffnung und Gang frei) und gegen eine Nachbildung der Fusion-API durchgespielt. **Noch nicht in Fusion gelaufen, noch nicht gedruckt, Spule noch nicht gewickelt.** Schnittbilder: [`cad/Gangstation/schnitte.png`](../cad/Gangstation/schnitte.png).

## Vorgaben

| Punkt | Vorgabe |
|---|---|
| Größe | **Gang innen 35 × 35 cm** (Breite × Höhe, 01.12.2026), wie die geplante Falle für den Verein |
| Antenne | **Spule 35 × 35 cm** um die Öffnung im Tor, **direkt in die Nut des Tors gewickelt** (03.12.2026) |
| Dach | die zwei vorhandenen **Polycarbonatplatten 214 × 236 × 4 mm** hintereinander als **Fensterstreifen in der Mitte**, Sicht auf Gang und Napf genügt; der Rest gedruckt |
| Wände, Boden | gedruckt |
| Ende | Ablage für den Napf (Napf des Entwicklers: unten Ø 75, oben Ø 105, 45 mm hoch) |

## Aufbau

```
  Längsschnitt (Katze läuft nach rechts)

    ┌──┐▓▓▓ Dachleiste ▓▓▓═══ Dach_vorn ═══╤═══ Dach_hinten ═══┐┃   ═ Polycarbonat (Fensterstreifen)
    │To│ Wand oben          ┆ Wand oben                         ┃┃   ▓ Dachleiste links und rechts
    │r ├─ H-Leiste ─────────┼──────────────────────────── H ────┤┃   ┃ Rückwand
    │  │ Wand unten         ┆ Wand unten          ┌──────┐      ┃┃   ┆ Fuge der Wände
    └──┘▁▁▁ Boden_vorn ▁▁▁▁▁▁▁▁▁│▁▁▁ Boden_hinten ▁▁▁▁│Ablage│▁▁▁▁▁┃┃
    ◄30►◄──────────────────── Gang 428 mm ─────────────────────────►
```

| | Maß |
|---|---|
| Außen | 465 × 366 × 368 mm (lang × breit × hoch) |
| Gang innen | 428 mm lang, **350 × 350 mm**; unter den Dachleisten 346 mm hoch, an den Randleisten unten 344 mm breit |
| Öffnung im Tor | **318 × 326 mm**, Schwelle 12 mm über dem Gangboden (16 mm über dem Untergrund), untere Ecken R 10 |
| Spule | Drahtmitte 350 × 350 mm: seitlich und oben 16 mm neben der Öffnung, unten 8 mm darunter |
| Dach | Fensterstreifen 227 mm breit über die ganze Länge, Dachleisten je 70 mm |
| Napfablage | 150 × 140 × 30 mm vor der Rückwand, Napfmulde Ø 78, 3 mm tief |

**Bauweise:** Alles, was größer als das Druckbett ist, ist geteilt. Die Wände sind **4-mm-Platten, die nur in Schlitzen stecken** (Spiel 0,2 mm je Seite, wie der Schieber der Napfstation): unten in den Randleisten des Bodens, vorn im Tor, in der Mitte in H-Leisten, oben in den Dachleisten, hinten in der Eckrippe der Rückwand. Die Fugen liegen versetzt (Seitenwände bei 180 mm, Boden und H-Leisten bei 214 mm, Dachleisten bei 240 mm).

**Tor** (vier Teile, Fugen in der Mitte und bei 190 mm Höhe), verbunden mit **acht Holzdübeln 6 × 30**: je einer senkrecht in den Pfosten, je zwei quer durch die Mittelfuge in Schwelle und Balken. Kein Metall am Tor.

- In der Vorderseite eine **Nut 5 mm breit, 4,5 mm tief** für das Spulenbündel, darüber eine **Vertiefung 10 × 1,5 mm** für vier Deckel mit **Klemmrippen** wie beim Antennendeckel der Napfstation. Das Bündel darf 1,8 mm je Seite von der Sollage abweichen.
- **Zuleitung** in einem Kanal oben rechts (von vorn gesehen) aus dem Tor, `Deckel_oben_rechts` deckt ihn ab.
- Hinten je Seite ein Schlitz für die Seitenwände.

**Dach:** Die Dachleisten liegen auf den Seitenwänden (die Wand steckt 15 mm tief von unten in ihnen) und reichen bis zum Fensterstreifen. Innen haben sie die **Dachnut**, in der die Platten je Seite 4,5 mm stecken. Ihre Decke steigt nach innen 45° an, so druckt die Leiste ohne Stützen. **Napf füllen:** hintere Platte nach hinten herausziehen, sie gleitet über die Rückwand.

**Rückwand:** vier Platten (4 mm) mit einer **Eckrippe**, in deren Schlitz das Ende der Seitenwand steckt, dazwischen zwei H-Leisten. Unten steht sie in der hinteren Randleiste, oben endet sie 0,5 mm unter dem Dach.

**Seitenwände aus Platten statt gedruckt:** Die Seitenwände sind glatte Platten. Statt acht Teile zu drucken, geht auch je Seite eine **zugeschnittene 4-mm-Platte 436 × 351 mm** (Polycarbonat oder Sperrholz), dann entfallen die vier H-Leisten der Seitenwände.

## Spule

Die Spule wird **direkt in die Nut des Tors gewickelt** (Rev. 4). Eine frei gewickelte Spule behält ihre Form schlecht, hier hält die Nut sie, und der Deckel schließt sie ein. Die Nut liegt vorn im Tor, die Drahtrolle bleibt beim Wickeln außen und muss nie durch die Öffnung.

1. **Tor vorbereiten:** Die vier Torteile mit den Dübeln verbinden. Die Fugen in der Nut entgraten (Cuttermesser, Schleifpapier), damit kein Grat den Lack ankratzt. Das Tor auf die Rückseite legen, Nut nach oben, kein Metall in der Nähe.
2. **Anfang:** ca. 40 cm Draht (0,3 mm) als Zuleitung durch den **Kanal oben rechts** (von vorn gesehen) nach oben führen und dort festkleben.
3. **Wickeln:** **24 Windungen** (ca. 34 m Draht) straff in die Nut legen. Der Draht liegt dann an der Innenwand der Nut. Die inneren Ecken der Nut sind mit R 2,5 gerundet, damit er an keiner Kante scheuert. Alle 10–15 cm einen Streifen Klebeband quer über die Nut, damit nichts herausspringt. Windungen mitzählen.
4. **Ende:** wieder durch den Kanal nach oben, beide Enden verdrillen.
5. **Abgleichen:** Mit dem LCR-Meter im Tor auf die 97er (590 µH bei 1 kHz, dazu 100 kHz) abgleichen, Zuleitung so lang wie später. Windungen von oben abnehmen, eine Windung macht ca. 10 %. Startwert laut Modell 21 Windungen, nach der Erfahrung mit der Türspule eher **22** ([05](05-antenne.md#windungszahlen-für-580-µh-wl-134)). Weil der Draht an der Innenwand liegt (Drahtmitte ca. 346 statt 350 mm), wird L ca. 1 % kleiner, das gleicht der Abgleich aus.
6. **Schließen:** Klebeband abziehen, Deckel eindrücken. Wer will, setzt vorher alle paar Zentimeter einen Tropfen Heißkleber oder Lack in die Nut. Danach lässt sich das Tor nicht mehr zerlegen, ohne die Spule abzuwickeln.

Das Außenmaß muss nicht mehr gemessen werden, die Nut gibt es vor (`SPULE_AUSSEN` bleibt der Startwert 351,4).

## Was das Modell sagt

Spule 350 × 350 mm im Tor, ohne Metall, gleicher Strom wie die 97er (`python3 sim/vergleich.py --vereinstuer`, dort für die Türführung der Vereinsfalle gerechnet, hier nachgerechnet mit dem Schenkel 4 mm über dem Gangboden): Auf dem Weg durch das Tor (Nacken 10–30 cm hoch, ±12 cm seitlich, Chip längs) bleibt auf jeder Laufbahn mindestens **Feldreserve 3,0**, wenn die 97er im Freifeld 15 cm schafft, **1,4** bei 11 cm (Türspule 222 × 244: 5,8 bzw. 2,7). In der Spulenmitte ist das Feld nur etwa halb so stark wie bei der Türspule, auf der Achse reicht es aber ähnlich weit (bei 15 cm der 97er ca. 20 cm vor der Spulenebene). Gelesen wird beim Hinein- und beim Hinausgehen, am Napf nicht.

## Drucken

PETG, Schicht 0,2 mm, ohne Stützen. 35 Druckteile, alle höchstens 248 mm. Grob 2–3 kg Filament, viele Stunden Druckzeit; mit zugeschnittenen Seitenwänden etwa ein Drittel weniger.

| Teil | Anzahl | Größe (mm) | Lage beim Druck |
|---|---|---|---|
| `Tor_unten_*` | 2 | 190 × 183 × 30 | auf der Rückseite, Nut oben |
| `Tor_oben_*` | 2 | 183 × 178 × 30 | auf der Rückseite, Nut oben |
| `Deckel_unten_*`, `Deckel_oben_*` | 2 + 2 | bis 187 × 180 × 1,5 | flach |
| `Boden_vorn_*`, `Boden_hinten_*` | 2 + 2 | 214 bzw. 221 × 183 × 34 | Platte unten |
| `Wand_*_vorn_unten/oben` | 4 | 188 × 176 bzw. 171 × 4 | flach |
| `Wand_*_hinten_unten/oben` | 4 | 248 × 176 bzw. 171 × 4 | flach |
| `Verbinder_*_vorn/hinten` (H-Leisten Seite) | 4 | 214 bzw. 204 × 34 × 9,6 | stehend |
| `Verbinder_rueckwand_*` | 2 | 172 × 34 × 9,6 | stehend |
| `Rueckwand_unten/oben_*` | 4 | 183 × 176 bzw. 174 × 14 | Außenseite unten, Eckrippe oben |
| `Dachleiste_*_vorn/hinten` | 4 | 240 bzw. 178 × 70 × 18 | Schlitz nach unten |
| `Napfablage` | 1 | 150 × 140 × 30 | aufrecht |

Zuerst `Tor_oben_rechts` drucken und darin ein paar Windungen Draht und den Deckel probieren (liegt der Draht in der Ecke an, hält der Deckel), außerdem eine Wandplatte in einer H-Leiste und einer Randleiste (Passung der Schlitze).

## Zusammenbau

1. Torteile mit Dübeln verbinden: unten links + rechts (Schwelle), oben links + rechts (Balken), dann aufeinander (Pfosten).
2. Bodenteile hinter das Tor legen.
3. Untere Seitenwände in die Randleisten und vorn in die Torschlitze, H-Leisten darauf, dann die oberen Seitenwände.
4. Untere Rückwandplatten von oben über die Wandenden (Eckrippe) in die hintere Randleiste, H-Leisten der Rückwand, obere Rückwandplatten.
5. Dachleisten von oben auf die Seitenwände, Napfablage hinein, Dachplatten von hinten in die Dachnuten schieben.
6. **Spule** direkt in die Nut des Tors wickeln und abgleichen (siehe [Spule](#spule)), am besten gleich nach Schritt 1, solange das Tor allein auf dem Tisch liegt. Deckel eindrücken.
7. Lesemodul (ZC-134) an die Zuleitung, nicht neben Metall. Die Katze darf die Leitung nicht erreichen.

## Testen

Schritte 26–28 in [06](06-testplan.md#gangstation-14):

1. **Spule:** im Tor wickeln und abgleichen (L und Rs bei 1 kHz und 100 kHz), nach dem Aufbau der ganzen Station noch einmal messen.
2. **Lesestrecke** mit dem Testchip am Stab, längs, durch die Öffnung: mittig und 10 cm links und rechts, 10, 18 und 26 cm über dem Gangboden, von 25 cm vor dem Tor bis 30 cm dahinter. Zum Vergleich die 97er am selben Modul.
3. **Katzen:** je Katze Durchgänge und Lesungen zählen (hinein und hinaus), Chiplage aus [Katzen: Chiplage und Lesung](06-testplan.md#katzen-chiplage-und-lesung) dazu.

## Offen

- Wo Lesemodul und Akku sitzen (z. B. oben auf dem Tor in einem kleinen Gehäuse) und ob ESP32 und App der Napfstation die Lesungen aufzeichnen.
- Die Rückwand ist geschlossen: Die Katze dreht sich im 35 cm breiten Gang um oder geht rückwärts hinaus.
