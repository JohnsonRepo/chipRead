# 03 – Grundlagen: Haustier-Mikrochips

## Standard

- **ISO 11784** (Code-Struktur) und **ISO 11785** (Übertragung). In der EU sind Haustierchips praktisch immer danach aufgebaut.
- **134,2 kHz**, Protokoll **FDX-B** (Vollduplex). HDX kommt vor allem bei Ohrmarken von Nutztieren vor und wird hier nicht gebraucht.
- Nummer **15-stellig:** 3 Stellen Länder- oder Herstellercode (z. B. 276 = Deutschland, 900–998 = Herstellercodes) und 12 Stellen Tiernummer.
- **Telegramm:** 128 Bit mit ca. 4,2 kbit/s (134,2 kHz / 32), also **ca. 30 ms**. Ein Leser braucht inklusive Prüfung und Wiederholung typischerweise **< 100 ms**. Ein kurzer Moment im Feld reicht also, entscheidend ist die Reichweite.
- Ein Chip enthält nur die Nummer. Halterdaten liegen in Registern wie TASSO oder FINDEFIX, die Nummer muss dort abgefragt werden.

## Lage und Größe bei Katzen

- Implantiert wird **links im Nacken**. Von dort wandert der Chip oft ein Stück Richtung **linke Schulter**.
- Der Chip liegt meist ungefähr **längs zur Wirbelsäule**, also beim Laufen waagerecht in Laufrichtung. Das ist wichtig für die Antennenausrichtung, siehe [05](05-antenne.md).
- Übliche Größen: **2 × 12 mm** (Standard) und **1,4 × 8 mm** (Mini). Kleine Chips reichen deutlich weniger weit.

## Warum 134,2 kHz und nicht etwas anderes

| Technik | Brauchbar? | Grund |
|---|---|---|
| **134,2 kHz FDX-B** | **Ja** | Diese Chips tragen die Katzen, LF geht gut durch Gewebe |
| 125 kHz (z. B. RDM6300, EM4100) | Nein | Andere Frequenz und anderes Protokoll, liest keine Tierchips |
| 13,56 MHz (z. B. RC522, NFC) | Nein | Andere Frequenz |
| **UHF** | **Nein** | Keine fremde Katze trägt einen UHF-Chip. Wasser und Gewebe absorbieren UHF stark, laut ICAR „nicht geeignet für Implantate“. Das Stahlgitter würde zusätzlich mit Reflexionen stören. Höchstens denkbar für eigene Halsband-Tags des Vereins, nicht zum Erkennen fremder Katzen. |

## Physik der Reichweite

- Im Nahfeld einer Spulenantenne fällt das Feld ungefähr mit **1/r³**. Doppelte Reichweite braucht also ca. das 8-Fache an Feld, grob das **64-Fache an Leistung**. Ein „stärkerer“ Leser bringt deshalb nur wenige Zentimeter. **Die Antennenform und -position ist der größte Hebel.**
- Ein Chip wird am besten gelesen, wenn das Feld **längs durch den Chip** läuft, also parallel zu seiner Längsachse.
- **Metall** (Stahlgitter) nahe der Antenne verstimmt den Schwingkreis und schwächt das Feld. Ein Metallrahmen, der eine Antenne eng umschließt, wirkt als **Kurzschlusswindung**.
- **Mehrere Leser** auf 134 kHz stören sich gegenseitig, sie dürfen nur **abwechselnd** senden (z. B. alle 300 ms umschalten).
