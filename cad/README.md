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

## Kastenfalle

Erstes Mechanik-Modell der **eigenen Kastenfalle**, innen 750 × 250 × 250 mm. Konzept, Zuschnittliste und offene Punkte stehen in [`docs/07`](../docs/07-kastenfalle.md).

```
  Hubmagnet  Halter   Tür  Stirnbrett
   ┌────┐    ┌─┐       ║    ┃
   │    ├────┼─┼───────╫────┨  gespannt: Stift durch die Tür ins Sackloch
   └────┘    └─┘       ║    ┃  zu: Stift liegt 2,5 mm über der Türoberkante
```

| Körper | Material | Hinweis |
|---|---|---|
| `Boden`, `Stirnbrett`, `Rueckwand`, `Dachleiste_*` | Spanplatte 19 mm | Gerüst, selbst sägen |
| `Dach`, `Seitenwand_*`, `Tuer`, `Deckleiste_*`, `Schwelle` | Polycarbonat 4 mm | Zuschnitt, im Modell durchsichtig; Dach und Seitenwände mit Lüftungslöchern |
| `Distanzleiste_*`, `Magnethalter` | PETG | Distanzleisten 490 mm lang: je Seite 2 Stück drucken oder aus 5-mm-Platte |
| `Riegelstift` | Stahl Ø 5 | |
| `REF_Hubmagnet`, `REF_Napf`, `REF_Ring_Antenne` | | nur Platzhalter zum Prüfen der Lage |
| `Bohrlehre_Magnethalter` (ausgeblendet) | PLA | Schraublöcher und Stiftmitte zum Anzeichnen |

**Mechanik bewegen** (*Ändern → Parameter*):

- `tuer_unten` = `0 mm` schließt die Tür, `tuer_offen_unten` spannt sie wieder.
- `riegel_zug` = `riegel_hub` zieht den Stift zurück (Magnet bestromt).

Alle Maße sind Parameter und bauen das Modell live um. Die Türhöhe wird so berechnet, dass die geschlossene Tür `sperr_spalt` unter dem Stift endet. Ausnahme: Die Lüftungslöcher werden beim Skriptlauf verteilt, nach Änderungen das Skript neu ausführen.

**Lüftung:** `lueft_d` = 10 mm (Vorgabe: höchstens 30 mm, der Bericht warnt darüber). Die Löcher liegen in Reihen im Abstand `lueft_raster` (längs) und `lueft_raster_quer` (Dach, quer) und halten `lueft_rand` Abstand zu den Dachleisten. Die obere Reihe der Seitenwände rückt bei größeren Löchern automatisch nach unten.

**Annahmen, vor dem Bau prüfen:**

- `mag_l`, `mag_b`, `mag_h`, `riegel_hub`: Der Hubmagnet ist noch nicht gewählt, die Werte sind Platzhalter. Nötig sind mindestens `riegel_hub_min` = 9,5 mm Hub (steht im Validierungsbericht).
- `span_d` = 19 mm, `pg_d` = 4 mm: an die tatsächlich gekauften Platten anpassen.
- `napf_d` = 120 mm: an den echten Napf anpassen. Ring und Napf stehen nur zur Kontrolle der Lage im Modell, der Ringhalter kommt später als eigenes Skript.
