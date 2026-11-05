# 09 – Testbox: Reichweite messen

Die Testbox ist eine **Messschiene in einer offenen Holzkiste**. Die Antenne steht fest, der Chip fährt auf einem Schlitten in fester Ausrichtung auf der Antennenachse, der Abstand wird an einem Lineal abgelesen. So lässt sich die Reichweite auf **±1 mm reproduzierbar** messen. Die Box deckt die Schritte 1 und 2 aus [06](06-testplan.md) ab (Tischtest, Freifeld-Reichweite) und liefert den Messwert, mit dem das Modell kalibriert wird. Später passen die WL-134-Antenne und der Ring auf dieselbe Schiene.

## Das Testmodul

Bestellt am 21.10.2026 zum Testen. **Alle Werte sind Händlerangaben oder stammen aus Listings baugleich wirkender Module, sie sind ungeprüft.**

| | |
|---|---|
| Bezeichnung | DONGKER „Lesemodul 134,2 kHz RFID-Kartenleser-Sensormodul“, ISO 11784/85 FDX-B |
| Maße | Modul 26 × 26 × 11 mm, Antenne 74 × 54 × 1,5 mm, Induktivität unbekannt |
| Versorgung | 5 V, < 50 mA (andere Listings: ca. 25 mA) |
| Ausgabe | UART mit TTL-Pegel, 9600 Baud, nur Senden. Datenformat unbekannt |
| Pinbelegung | laut Listings ähnlicher Module: 1 GND, 2 VCC, 3 NC, 4 TXD, 5 NC, 6 NC, 7 und 8 Antenne. **Vor dem Anschließen am Modul prüfen** |
| Reichweite | Ohrmarke 6 cm, Fußring 4 cm. Listing eines ähnlichen Moduls: Glaschip 2 × 12 mm 4 cm, 1,5 × 8,5 mm 3 cm |
| Temperaturbereich | keine Angabe |

Folgen für die Planung:

- **Nur 5 V statt 5–9 V:** Ob das Modul mehr verträgt, ist unbekannt, also nicht direkt an den 2S-Akku (bis 8,4 V) anschließen. Falls es eingesetzt wird, braucht es einen **5-V-Linearregler (LDO)**, weiterhin keinen Schaltregler.
- **TX vermutlich mit 5 V:** Am ESP32 (3,3 V) nur über einen Spannungsteiler anschließen.

### Was die Händlerangabe für den Ring bedeutet

[`sim/kalibrierung.py`](../sim/kalibrierung.py) rechnet die gemessene Freifeld-Reichweite in die Feldreserve des Rings um. Angenommen wird wie in [05](05-antenne.md), dass der Ring auf dieselbe Induktivität gewickelt wird wie die Originalantenne und deshalb derselbe Strom fließt (Gitterwirkung k = 1):

| Reichweite 2 × 12 mm mit Originalantenne 74 × 54 | Ring Ø 16 cm beim Fressen, Median | Minimum |
|---|---|---|
| 3 cm | 0,6 | 0,25 |
| **4 cm** (Händlerangabe ähnliches Modul) | **0,9** | **0,39** |
| 6 cm | 2,0 | 0,85 |
| 8 cm | 4,0 | 1,7 |
| 10 cm | 7,1 | 3,0 |

Das **Ziel ≥ 2** erreicht der Ring im Median ab ca. **6 cm** Freifeld-Reichweite, an allen Nackenpositionen ab ca. **8,6 cm**. Stimmen die ca. 4 cm, ist das Modul **für den Ring zu schwach**. Zum Vergleich: Die WL-134-Angabe (18 cm mit 97 × 97 mm) entspräche mit dieser Antenne 14,9 cm.

Nützlich ist das Modul trotzdem: Datenformat, Test-Transponder und Messverfahren lassen sich damit klären, und die Testbox misst später jedes andere Modul genauso. Die Modulwahl bleibt offen, bis gemessen ist.

## Anforderungen

- **Metallfrei im Umkreis von 30 cm** um die Antenne (ca. 4 × Antennengröße), auch nach unten. Keine Schrauben, Nägel, Stahlmaßband, Zollstock mit Metallgelenken, Werkzeug, Handy, Laptop oder Multimeter. Erlaubt sind Holz, Kunststoff, Leim und Kunststoffschrauben. Bei Tischen mit Stahlgestell die Box auf einen umgedrehten Karton (≥ 20 cm hoch) stellen.
- **Reproduzierbar:** Abstand ±1 mm, Chipausrichtung fest vorgegeben, Seitenversatz in festen Stufen.
- **Antenne eben und fixiert.** Verbiegen ändert die Induktivität und damit die Abstimmung. Die Zuleitung gehört zum Schwingkreis: Länge wie geliefert lassen und festlegen.
- **Störquellen fern:** Laptop im Akkubetrieb und ≥ 50 cm entfernt (1-m-USB-Kabel). Keine Ladegeräte, LED-Netzteile, Monitore oder Induktionsherde in der Nähe. Das Modul wird über einen Linearregler versorgt.
- **Wiederverwendbar** für die WL-134-Antenne (97 × 97 mm) und den Ring (Ø bis 24 cm).

## Aufbau

Die Antenne steht senkrecht am hinteren Ende, ihre Achse verläuft längs der Schiene. Der Schlitten trägt den Chip auf Achshöhe und wird für jeden Versuch gegen einen verstellbaren Anschlag geschoben.

Seitenansicht (Schnitt, vordere Seitenleiste weggelassen):

```
               Spulenebene = Nullpunkt
               │
               │                      ┌────┐  Chipkopf, Chipmitte auf 80 mm
 ─ ─ ─ ─ ─ ─ ─ │ ─ ─ Antennenachse ─ ─┤ ══ ├─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─
               │ Antenne              └─┬──┘
  Gitter       │ 74 × 54                │  Mast Ø 8 mm (Holz)
  (optional)   │        Anschlag┌────┐┌─┴───────┐
  ┃ ┃ ┃   ┃    │                │    ││Schlitten│ ──► zur Parkposition
═══════════════╧════════════════╧════╧╧═════════╧═══════════ Grundbrett ════
◄── 100 mm ───►◄──────────────── Messstrecke 0 … 450 mm ────────────────────►
```

Draufsicht (der Modulträger sitzt außen an der Seitenleiste, auf Höhe der Antenne):

```
 Rückseite                                                   Elektronik-Ende
 ┌─────────────────────────────────────────────────────────────────┐
 │ Seitenleiste mit Lineal: 0 ── 5 ── 10 ── 15 ── 20 ── … ── 45 cm │
 ├──────────╥──────────────────────────────────────────────────────┤
 │ Gitter-  ║           ┌────┐   ┌───────────┐                     │
 │ schlitze ║ Antenne   │    │   │ Schlitten │                     │ ─► USB-UART,
 │ (opt.)   ║           └────┘   └───────────┘                     │    Regler, S1
 │          ║          Anschlag                                    │
 ├──────────╨──────────────────────────────────────────────────────┤
 │ Seitenleiste                                                    │
 └─────────────────────────────────────────────────────────────────┘
  ◄─100 mm─►◄─────────────────────── 500 mm ──────────────────────►
```

### Teile

| Teil | Material | Maße und Hinweise |
|---|---|---|
| Grundbrett | Sperrholz oder Multiplex, 12–18 mm | 600 × 140 mm, im Baumarkt zuschneiden lassen |
| 2 Seitenleisten | Holzleiste, gehobelt | 600 × 20 × 30 mm, nur **aufgeleimt**. Kanal innen 100 mm: beim Verleimen den Schlitten als Lehre einlegen, je Seite mit einem Streifen Pappe (ca. 1 mm) als Spiel |
| Lineal | Kunststofflineal 50 cm | auf eine Seitenleiste geklebt, 0 auf der Spulenebene |
| Antennenrahmen | Druckteil | Tasche für die Spule (gemessene Spulenmaße + 0,5 mm, Tiefe 1,6 mm), Fenster ca. 10 mm kleiner als die Spule, **Spulenmitte 80 mm über dem Grundbrett**, lange Kante waagerecht, Schlitz für die Anschlussdrähte. Spule mit Klebeband sichern |
| Modulträger | Druckteil | außen an der Seitenleiste, ≥ 3 cm vom Spulendraht. Platinenmaße am gelieferten Modul nehmen, Steckerleiste frei lassen |
| Schlitten | Druckteil | 98 mm breit (1 mm Spiel je Seite), ca. 80 mm lang. **Zeigerarm** über die Seitenleiste, der Zeigerstrich liegt in Schienenrichtung genau auf der Chipmitte. **Mastlöcher Ø 8,2 mm bei 0, ±15, ±30 und ±45 mm** quer zur Schiene |
| Mast | Rundholz Ø 8 mm | Länge so, dass die Chipmitte auf 80 mm Höhe liegt |
| 2 Chipköpfe | Druckteil | je Chipgröße einer, mit drei Sacklöchern: **längs** (zeigt zur Antenne), **quer waagerecht**, **quer senkrecht**. Die Chipmitte liegt in allen drei Lagen am selben Punkt über der Mastachse. Bohrung Ø 2,4 mm für 2 × 12 mm, Ø 1,7 mm für 1,4 × 8 mm, falls zu eng aufbohren. Ein Streifen Klebeband hält den Chip, ein Loch Ø 1 mm am Boden dient zum Ausdrücken |
| Anschlag | Druckteil | Klotz im Kanal, mit U-Bügel und Kunststoff-Rändelschraube an der Seitenleiste festgeklemmt, auf der Antennenseite des Schlittens |
| Gitterhalter (optional) | Druckteil oder Holz | Schlitze 1, 2, 3, 5 und 8 cm hinter der Spulenebene für ein Stück Stahlgitter 20 × 20 cm |

Druckteile in PLA oder PETG (Innenraum, PLA reicht). Kleine waagerechte Bohrungen werden beim Drucken eng, dann mit einem Bohrer gleichen Durchmessers nacharbeiten.

**Nullpunkt prüfen:** Einmal mit dem Messschieber den Abstand von der Spulenebene zur Chipmitte bei einer Linealstellung messen und den Versatz notieren. Danach den Messschieber aus dem 30-cm-Bereich entfernen.

## Elektrik

```
                  S1              L7805
 9-V-Block + ───o/ o───┬──────── IN     OUT ───┬──[mA]─── VCC (Pin 2)
                       │            GND        │
                   0,33 µF           │        10 µF                 Modul
                       │             │         │
 9-V-Block − ──────────┴─────────────┴─────────┴───┬────── GND (Pin 1)
                                                   │       ANT (Pin 7, 8) ─── Antenne
                                                   │  ┌─── TXD (Pin 4)
                                                   │  │
 USB-UART-Adapter (5-V-Pegel)   GND ───────────────┘  │
                                RXD ──────────────────┘
                                5 V   nicht anschließen (Ausnahme: Messreihe M3)
```

- **Referenzversorgung:** 9-V-Block und L7805, beides linear und störungsarm. Der 7805 braucht ca. 7 V am Eingang. Sparsamer ist ein LDO wie LP2950-5.0 oder MCP1703A-5002 (dann auch am 2S-Akku), Kondensatoren laut Datenblatt. **Keine Powerbank, kein Step-down-Modul.**
- **S1** ist ein Kippschalter für Versuche durch Aus- und Einschalten.
- **[mA]** ist das Multimeter im mA-Bereich, nur für die Strommessung, sonst überbrückt. Messgerät mit langen Leitungen ≥ 30 cm von der Antenne entfernt.
- **USB-UART-Adapter** (FT232RL, CP2102 oder CH340 mit 5-V-Jumper): Nur GND und RXD anschließen, den 5-V-Pin nicht, wenn das Modul am Regler hängt. Bei einem reinen 3,3-V-Adapter einen Spannungsteiler einsetzen: TXD über 1 kΩ an RXD, RXD über 1,8 kΩ an GND (ca. 3,2 V).
- **Kabel** zum Modul dreiadrig (VCC, GND, TXD), ca. 50 cm, außen an der Seitenleiste entlang. Die Elektronik liegt am anderen Ende der Box.

## Inbetriebnahme (Tischtest)

Geht schon ohne fertige Testbox: Antenne flach auf einen Karton legen, nicht auf einen Metalltisch.

1. **Pins prüfen:** Aufdruck und Händlerbild mit der Pinbelegung oben vergleichen. Nachsehen, ob die Platine Lötbrücken oder Trimmer zum Abstimmen hat. Gibt es keine, muss ein Ring später sehr genau auf die Induktivität der Originalantenne gewickelt werden.
2. **Antenne vermessen**, bevor sie angeschlossen wird: Gleichstromwiderstand mit dem Multimeter, Induktivität mit dem LCR-Meter. Nicht abwickeln.
3. **Erstes Einschalten** mit dem Multimeter in Reihe: Strom ohne Chip notieren. Deutlich über 60 mA sofort ausschalten und die Verdrahtung prüfen. Spannung am Modul unter Last messen.
4. **TX-Pegel messen** (TX gegen GND, im Ruhezustand ist UART-TX High): ca. 5 V heißt 5-V-TTL, ca. 3,3 V heißt 3,3-V-TTL. Ein negativer Wert bedeutet RS-232: dann **nicht** direkt anschließen.
5. **Terminal:** CoolTerm (macOS, kostenlos) mit 9600 Baud, 8N1, Hex-Ansicht. Mitschnitt als Textdatei mit Zeitstempel speichern.
6. **Erstes Lesen:** Chip mittig 1–2 cm vor die Antenne halten. Die Rohdaten (Hex) ins Protokoll kopieren.
7. **Ausgabeverhalten:** Chip 10 s ruhig halten. Kommt die Nummer einmal oder wiederholt, in welchem Takt? Kommt sie nach Entfernen und erneutem Annähern wieder, und nach Aus- und Einschalten?
8. **Format bestimmen:** Ausgabe mit der 15-stelligen Nummer vom Aufkleber des Transponders vergleichen, siehe unten.
9. **Fehllesungen:** 5 Minuten ohne Chip laufen lassen. Erwartet wird keine Ausgabe.

### Datenformat erkennen

FDX-B überträgt einen Ländercode (10 Bit, 3 Stellen) und eine Tiernummer (38 Bit, 12 Stellen). Viele Module geben beides als Hexwerte aus, manche Ziffernfolgen rückwärts. Vorgehen:

1. Beide Teile der Nummer vom Aufkleber in Hex umrechnen, z. B. Ländercode 900 = `384`, 276 = `114`.
2. In den Rohdaten vorwärts und rückwärts danach suchen.

Zwei bekannte Formate, **beide ungeprüft**, am Beispiel der Nummer 900 081000064981 (Hex `384` und `12DBFAE7D5`):

| Format | Rohdaten |
|---|---|
| Binär, aus einem Händlerlisting | Bytes `03 84` (Ländercode) und `12 DB FA E7 D5` (Tiernummer) |
| WL-134, laut Forenberichten | 30 Byte: `02`, 10 Zeichen Tiernummer als Hex-Text **rückwärts** (`5D7EAFBD21`), 4 Zeichen Ländercode rückwärts (`4830`), je 1 Zeichen Datenblock- und Tier-Flag, 4 + 6 reservierte Zeichen, Prüfsumme (XOR über die 26 Zeichen), invertierte Prüfsumme, `03` |

Das gefundene Format in [06](06-testplan.md) eintragen. Die Firmware braucht es später.

## Messung (Freifeld-Reichweite)

### Begriffe

- **Abstand d:** Spulenebene bis Chipmitte, auf der Antennenachse.
- **längs:** Chipachse parallel zur Antennenachse, der Chip zeigt zur Antenne. So liegt der Chip im Nacken einer Katze, die durch den Ring geht. **quer waagerecht / quer senkrecht:** Chip parallel zur langen bzw. kurzen Antennenkante.
- **Versuch:** Schlitten aus der Parkposition (mindestens doppelte Reichweite, bei diesem Modul z. B. 30 cm) zügig gegen den Anschlag schieben und 3 s warten. **Gelesen** heißt: die richtige Nummer kam innerhalb dieser 3 s. Alternativ bei ruhendem Chip mit S1 aus- und einschalten.
- **Lesequote:** gelesene von 10 Versuchen.
- **Reichweite d_max:** größter Abstand mit **mindestens 9 von 10** Lesungen. **Einsatzabstand d_ein:** Abstand der ersten Lesung bei langsamer Annäherung (ca. 1 cm/s).

### Ablauf je Konfiguration

1. **Grob:** dreimal langsam annähern, d_ein jeweils notieren.
2. **Fein:** Anschlag auf d_ein + 5 mm, 10 Versuche. Dann in 2-mm-Schritten näher, je 10 Versuche, bis 10 von 10 gelesen werden. Liest es schon bei d_ein + 5 mm sicher, weiter außen beginnen. d_max ist der größte Abstand mit ≥ 9 von 10.
3. **Kontrolle:** Die Referenz (2 × 12 mm, längs, Chip Nr. 1) zu Beginn und am Ende jeder Sitzung messen. Weicht sie um mehr als 2 mm ab, die Ursache suchen (Batterie, Störquelle, Erwärmung).

### Messreihen

| Nr. | Was | Chip | Ausrichtung, Versatz | Wofür |
|---|---|---|---|---|
| **M1** | Referenz | 2 × 12 mm, 3 Stück | längs, 0 | **Kalibrierung.** Den kleinsten Wert der drei Chips verwenden |
| **M2** | kleiner Chip | 1,4 × 8 mm, 3 Stück | längs, 0 | Reserve für Mini-Chips |
| M3 | Versorgung | 2 × 12 mm, Nr. 1 | längs, 0 | Regler gegen USB-5-V, Laptop am Netzteil gegen Akku |
| M4 | Lesefeld | 2 × 12 mm, Nr. 1 | längs und quer waagerecht, 0/15/30/45 mm | Feldform gegen das Modell prüfen (d_ein genügt) |
| M5 | Strom | – | – | ohne und mit Chip, für die Akkulaufzeit (Akkugröße in [04](04-hardware-konzept.md)) |
| M6 | Gitter (optional) | 2 × 12 mm, Nr. 1 | längs, 0 | Stahlgitter 1/2/3/5 cm hinter der Antenne, Gitterwirkung k bestimmen. Maschenweite und Drahtstärke wie an der Falle, vorher dort messen |
| M7 | Kälte (optional) | 2 × 12 mm, Nr. 1 | längs, 0,8 · d_max | Nur wenn das Modul in Frage kommt: Antennenrahmen, Modul und Chip auf einem Abstandsklotz in einen Gefrierbeutel mit Trockenmittel, 1 h ins Gefrierfach, dann im Beutel anschließen und 2 Minuten lang die Lesequote per S1 messen. Im geschlossenen Beutel aufwärmen lassen (Kondenswasser) |
| M8 | Störung (optional) | 2 × 12 mm, Nr. 1 | längs, 0 | d_max, während Step-down-Wandler, Pi und Modem der Eigenbau-Falle ca. 30 cm neben der Antenne laufen, erst im Leerlauf, dann beim Senden. Zeigt, ob Lesen und Kamera-/Funksitzung gleichzeitig laufen dürfen. Bis dahin laufen sie nacheinander, siehe [10](10-schaltung.md) |

Zum Vergleich, was das Modell für M4 und M6 erwartet, wenn M1 genau 4 cm ergibt (`python3 kalibrierung.py --reichweite 4`):

| Seitenversatz | 0 mm | 15 mm | 30 mm | 45 mm |
|---|---|---|---|---|
| längs | 4,0 cm | 3,8 cm | 3,1 cm | 0,9 cm |
| quer waagerecht | – | – | 2,5 cm | 2,5 cm |

| Gitter hinter der Antenne | 1 cm | 2 cm | 3 cm | 5 cm |
|---|---|---|---|---|
| k = 0,5 | 3,4 cm | 3,7 cm | 3,8 cm | 3,9 cm |
| k = 1 | 2,7 cm | 3,4 cm | 3,7 cm | 3,9 cm |

Erwartet wird also: Längs bei 45 mm Versatz (außerhalb der Spule) liest das Modul nur ganz nah am Draht, quer auf der Achse gar nicht. Quer senkrecht liest es mit waagerechtem Versatz nirgends (Symmetrie), das ist ein einfacher Gegentest. Das Gitter macht sich bei so kleiner Reichweite erst unter ca. 3 cm Abstand bemerkbar. Nicht modelliert ist die Verstimmung durch das Gitter, sie verkürzt die Reichweite zusätzlich.

## Auswertung

1. Alle Werte ins Messprotokoll in [06](06-testplan.md) eintragen.
2. Ringreserve berechnen (Ergebnis gilt für die gemessene Chipgröße):
   ```bash
   cd sim
   python3 kalibrierung.py --reichweite 4.5        # d_max aus M1 in cm
   python3 kalibrierung.py --reichweite 3.2        # dasselbe mit d_max aus M2
   ```
   Das Skript gibt die Feldreserve des Rings beim Fressen und vor der Ringebene aus, dazu die Modellwerte für M4 und M6. Für die Eigenbau-Falle: `python3 eigenbau.py --antenne 97x97 --reichweite <cm>` (siehe [05](05-antenne.md)).
3. **Ziel: Feldreserve ≥ 2 beim Fressen** (siehe [05](05-antenne.md)), mindestens im Median, besser an allen Positionen. Liegt sie darunter, reicht das Modul für den Ring nicht. Die Modulwahl ist eine offene Entscheidung, siehe [04](04-hardware-konzept.md).
4. Weichen M4 oder M6 deutlich vom Modell ab, `sim/` anpassen und [05](05-antenne.md) aktualisieren.
5. Kommt das Modul in Frage, die Windungen für den Ring aus der gemessenen Induktivität bestimmen:
   ```bash
   python3 kalibrierung.py --induktivitaet 350     # Induktivität der Originalantenne in µH
   ```
   Der Ring hat mehr Draht als die Originalantenne. Etwas dickeren Kupferlackdraht nehmen, damit sein Gleichstromwiderstand nicht über dem der Originalantenne liegt, sonst fließt weniger Strom.

## Materialliste

| Teil | Hinweis |
|---|---|
| Sperrholz 600 × 140 × 12–18 mm, 2 Holzleisten 600 × 20 × 30 mm, Holzleim | Zuschnitt im Baumarkt |
| Kunststofflineal 50 cm | kein Stahlmaßband |
| Rundholz Ø 8 mm | Mast |
| Kunststoffschraube M5 (Polyamid) mit Rändelmutter | Anschlag |
| Druckteile: Antennenrahmen, Modulträger, Schlitten, 2 Chipköpfe, Anschlag, optional Gitterhalter | PLA oder PETG |
| L7805 (oder LP2950-5.0), 0,33 µF, 10 µF, 9-V-Clip, Kippschalter | Referenzversorgung |
| USB-UART-Adapter mit 5-V-Einstellung, Dupont-Kabel, 3-adrige Litze 50 cm | ggf. Widerstände 1 kΩ und 1,8 kΩ |
| Test-Transponder FDX-B 2 × 12 mm und 1,4 × 8 mm, je mindestens 3 | Nummernaufkleber aufbewahren, Chips nummerieren |
| optional: Stahlgitter 20 × 20 cm | ähnlich wie an der Falle |
| Messschieber, Multimeter, LCR-Meter | |

## Später auf derselben Schiene

- **WL-134 (Empfehlung, siehe [04](04-hardware-konzept.md)) oder RFIDRW:** eigener Antennenrahmen, gleicher Ablauf. Mit der 97 × 97-mm-Antenne reicht der Ring, wenn d_max ≥ 10 cm ist (`python3 kalibrierung.py --antenne 97x97 --reichweite <cm>`).
- **Ring:** Ringhalter mit eigenem Fuß am Nullpunkt, längerer Mast (Chipmitte = Ringmitte). Messen bei 0/5/10/15 cm vor der Ringebene und mit Versatz, siehe [06](06-testplan.md) Schritt 5.
- **ESP32 statt Laptop:** TX über Spannungsteiler an den ESP32, das Modul per High-Side-MOSFET zyklisch einschalten wie später in der Falle, Lesequote und Zeit bis zur ersten Lesung automatisch zählen. Das ist zugleich der erste Baustein für `firmware/`.
