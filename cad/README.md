# CAD – Fusion-Skripte

Python-Skripte für Autodesk Fusion. Jedes Skript liegt mit seiner `.manifest`-Datei in einem eigenen Ordner und legt beim Ausführen ein neues Dokument an.

Installation auf dem Mac: Ordner nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, dann *Dienstprogramme → Skripte und Zusatzmodule → Ausführen*.

## ChipLeser_Pruefstand

Tischaufbau für das bestellte FDX-B-Lesemodul (Testplan Schritt 1 und 2, [`docs/06`](../docs/06-testplan.md)).

```
   ESP32 (Display oben)   Modul    Antenne steht      Schlitten mit Transponder
  ┌──────────┐          ┌──────┐      ║ ◄── d ──►  ┌─┐
  │ ▢      ▢ │          │      │      ║            │+│  Kreuznut: längs / quer
  │          │          └──────┘      ║            └─┘
  │ ▢      ▢ │                        ║  ════ Skala 15–145 mm ════
  └──────────┘
```

| Körper | Druck | Hinweis |
|---|---|---|
| `Pruefstand` (250 × 90 mm) | flach, PLA | passt auf den A1, Skala ist eingraviert |
| `Schlitten` | **auf der Stirnseite** (Seite zur Antenne) liegend | so braucht der Zeiger keine Stützen |
| `Bohrlehre_ESP32` (ausgeblendet) | zuerst drucken, ca. 5 min | ESP32 auflegen und das Lochbild prüfen, bevor die große Platte gedruckt wird |

**Annahmen, vor dem Druck am Teil prüfen** (alle als Parameter unter *Ändern → Parameter*):

- ESP32-Lochbild Mitte zu Mitte: `esp_abst_b` × `esp_abst_l` = **26,8 × 53,8 mm**, mit der Bohrlehre (Rev. 2) am echten Board bestätigt. Rev. 1 hatte 27,0 × 54,0 mm, das war ca. 0,2 mm zu groß.
- `esp_hoehe` = 20 mm: Platz unter dem ESP32 für Stiftleisten mit aufgesteckten Dupont-Buchsen. Ohne Stiftleisten nach unten reichen etwa 5 mm.
- `esp_kernloch` = 2,2 mm für M2,5 selbstschneidend (4 Schrauben, ca. 6 mm lang). Für M3 auf 2,6 mm stellen.
- `ant_d` = 1,5 mm (Händler). Wenn die Spule mit Klebeband dicker ist, nachmessen und anpassen.
- `mod_dicke` = 1,6 mm (Leiterplatte, Annahme). Ist die Platine dicker, sitzt sie unter den Rastnasen zu stramm. Dann den Wert erhöhen.

**Lesemodul einsetzen (ab Rev. 3):** Die Platine liegt mit den Stiftleisten **nach oben** und der Bauteilseite (großer Chip) nach unten auf vier kleinen Eckauflagen. Darunter bleiben 12 mm frei. Die 6-polige Leiste J1 und die 2-polige J3 kommen an die beiden Kanten **ohne** Rastarm, am besten J3 (Antenne) zur Antenne und J1 (GND, VCC, TXD) zum ESP32. So bleiben beide Zuleitungen kurz. Die Platine von oben hineindrücken, bis sie unter den Nasen einrastet. Zum Herausnehmen einen Arm mit dem Fingernagel nach außen drücken.

**Messen:**

1. Antenne von oben in die Nut stecken, die Lötstelle der Zuleitung nach oben (die Pfosten halten nur die untere Hälfte). Zuleitung kurz und verdrillt zum Modul führen.
2. Transponder in die Kreuznut legen: **längs** (in Achsrichtung, wie der Chip im Katzennacken) oder **quer**.
3. Schlitten von weit weg langsam heranschieben, bis die Nummer kommt. Der Wert an der **Hinterkante des Zeigers** ist der Abstand Chipmitte bis Antennenebene.
4. Ergebnis in `docs/06-testplan.md` eintragen. Metall (Schraubendreher, Handy, Messleitungen) beim Messen von der Antenne fernhalten.
