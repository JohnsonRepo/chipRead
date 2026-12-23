# Napfstation.py – gedruckter Teststand am Napf mit VL53L0X (docs/12)
#
# Vorgabe 23.11.2026: Die ganze Station wird gedruckt, keine Spanplatte. Rechteckige
# Antenne 100 x 100 mm (97er des ZC-134), runde Napfablage als kleine Mulde, dazu ein
# Entfernungssensor VL53L0X. Erste Fassung: Antenne flach, nicht geneigt. Napf (Angabe
# 24.11.2026): unten Ø 75, oben Ø 105, 45 mm hoch.
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Sockel_flach: flache Platte, oben die Napfmulde, unten eine Nut für die Antenne
#     (von unten eingelegt, oben bleibt die Fläche glatt) und ein Kanal für die Zuleitung.
#     Die Antenne liegt nicht mittig unter dem Napf, sondern ANTENNE_VERSATZ zur Katze
#     hin versetzt (sim/teststation.py, Teil 3: dort liest sie besser, wenn die Katze
#     von vorn frisst).
#   - Antennendeckel: Rahmen, der von unten bündig in den Sockel gedrückt wird. Er hält
#     Antenne und Zuleitung, mit Klemmrippen, ohne Schrauben und Metall.
#   - Sockel_geneigt (Rev. 15, SOCKEL = 'geneigt', statt Sockel_flach und Antennendeckel): Die
#     Antenne steht um NEIGUNG geneigt in einem Schrägschlitz, die hohe Kante vorn zur Katze,
#     die untere Kante hinten auf dem Boden. Der Napf steht NAPF_HOEHER höher. Gleiche Taschen
#     für die Laschen der Box, gleiche Lage zum Napf: Nur der Sockel wird neu gedruckt.
#   - Sockel_rund und Antennendeckel_rund (Rev. 16, SOCKEL = 'rund'): für das zweite Lesemodul
#     mit runder Antenne Ø 130. Vorn halbrund, Ringnut von unten, runder Antennendeckel mit
#     Klemmrippen, gleiche Taschen und gleiche Lage zum Napf wie der flache Sockel.
#   - Sockel_tor und Antennendeckel_tor (Rev. 25, SOCKEL = 'tor'): die runde Antenne senkrecht als Tor vor dem Napf
#     zwischen den Seitenwänden, die Katze steckt den Kopf hindurch. Tor und flacher Sockel mit Napfmulde sind ein Teil.
#   - Sockel_keil und Antennendeckel_keil (Rev. 23/24, SOCKEL = 'keil'): die runde Antenne versteckt in einem Keil,
#     hohe Kante an der Box, Winkel KEIL_NEIGUNG. Der Napf steht mitten im Ring auf einer flachen Ablage im Keil.
#   - Sockel_ring, Antennentraeger und Antennendeckel_ring (Rev. 20, SOCKEL = 'ring'): dieselbe runde
#     Antenne schräg um den Napf, vorn (Katze) tief, an der Box hoch, Winkel RING_NEIGUNG. Der Napf
#     steht flach in der Mulde in der Ringöffnung. Die Antenne liegt in einem flachen Träger mit Deckel,
#     der auf drei Stützen des Sockels sitzt.
#   - Elektronikbox hinter dem Napf: Lesemodul, ESP32, 9-V-Akku, NP-F750 auf der Akkuplatte.
#     Die Akkuplatte steht innen an der Rückwand auf zwei Stützen und ist mit einer M6-Schraube
#     von außen durch die Rückwand verschraubt (Rev. 19). In der
#     Vorderwand ein Schacht für den VL53L0X, der über den Napf zur Katze schaut.
#     Zwei Laschen am Boden greifen unter den Sockel (Zapfen in Taschen), so steht die
#     Box immer gleich zum Napf. Ein späterer geneigter Sockel bekommt dieselben Taschen.
#     Unten in der Vorderwand eine Montageöffnung: Das Lesemodul wird außerhalb der Box an
#     die Antenne gelötet und dann flach hindurchgeschoben.
#   - Elektronikbox_Schieber: verschließt die Montageöffnung von innen, gleitet von oben in
#     zwei Führungen, unten eine Kerbe für die Zuleitung
#   - Elektronikbox_Deckel (seit Rev. 22 mit vier M3-Schrauben in Einschmelzgewinden der Box),
#     Sensor_Distanz_10 und _20 (heben den Sensor im Schacht)
#   - Seitenwand_links und Seitenwand_rechts: von oben auf Schwalbenschwänze an der Box
#     gesteckt. Sie bilden einen Gang wie in der Kastenfalle, die Katze frisst von vorn.
#   - Seitenwand_links_antenne und Antennendeckel_seite (Rev. 26, SEITE_ANTENNE = '97', statt Seitenwand_links): die
#     97er-Antenne senkrecht in der linken Wand, das Lesemodul ZC-134 in einer Tasche im Füllstück.
#   - Seitenwand_links_rund und Antennendeckel_seite_rund (Rev. 27, SEITE_ANTENNE = 'rund', statt Seitenwand_links): die
#     runde Antenne Ø 130 senkrecht in einer zweiten linken Wand zum Tauschen, das FK-134H in einer Tasche im Füllstück.
#   - REF_Antenne, REF_Napf, REF_VL53L0X und Platzhalter der Elektronik: nur Ansicht
#
# Koordinaten (mm): x ab der Vorderkante des Sockels (Seite der Katze) nach hinten,
# y nach links aus Sicht der Katze (rechtshändig wie Fusion, Mitte y = 0), z nach oben,
# Boden z = 0.
#
# Außerhalb von Fusion gestartet (python3 cad/Napfstation/Napfstation.py) rechnet das
# Skript nur die Maße und prüft Abstände und Bauraum, ohne Geometrie.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Maßprüfung
    adsk = None

SKRIPT_NAME = 'Napfstation'    # = Dateiname des Skripts
REVISION = 28                  # bei jeder Änderung hochzählen
# r1: Erste Fassung (Vorgabe 23.11.2026): Antenne flach in einer Nut unter dem Sockel,
#     Napfmulde Ø 80, Box hinter dem Napf mit Schacht für den VL53L0X.
# r2: Sockellänge richtet sich auch nach Antenne, Sammelkanal und Taschen. Mit kleinem
#     ANTENNE_VERSATZ (0 = mittig unter dem Napf) war der Sockel sonst zu kurz. Prüfung
#     auch zwischen Sammelkanal und Taschen. Beim Standard (40 mm) ändert sich nichts.
# r3: Seitenwände an der Box (Vorgabe 24.11.2026), damit die Katze von vorn frisst: Gang
#     180 mm breit, 150 mm hoch, je Wand zwei Schwalbenschwänze. Antennendeckel (Vorgabe
#     24.11.2026): Rahmen mit Klemmrippen in einer flachen Vertiefung der Unterseite,
#     Sockel deshalb 8,5 statt 7 mm. Sichtfeld des VL53L0X auch gegen den vorderen
#     Napfrand geprüft (vorher nur gegen den hinteren): Box 90 statt 78 mm hoch,
#     Sensormitte 45-75 statt 35-65 mm. Napfdurchmesser oben als eigener Parameter.
# r4: Napf des Entwicklers (24.11.2026): unten Ø 100, oben Ø 160, 40 hoch. Napfmulde
#     Ø 101, Antenne 80 mm vor der Napfmitte (Modell mit Nacken vor dem oberen Rand), Box
#     112 mm hoch, Sensormitte 70-100 mm. Seitenwände kurz (Vorgabe: Gang nicht zu tief):
#     von 5 mm vor dem oberen Napfrand bis 62 mm hinter die Boxvorderkante, Leisten nur
#     vorn an der Box. Napf als Kegelstumpf (REF_Napf). Lesemodul neben den Durchlass.
# r5: VL53L0X-Platine HW-843 (Maße vom Händlerbild, vom Entwickler geprüft 24.11.2026):
#     25 x 12,6 mm mit Befestigungslaschen, Körper 15,7 mm. Der Schacht hält sie an den
#     Laschen (Griff 3 mm), Fenster 19 mm breit. Sensor 4 mm über der Unterkante statt in
#     der Mitte, Box 114 mm hoch. Antennenzuleitung 100 mm (Angabe) wird geprüft.
# r6: Kleinerer Napf (Angabe 24.11.2026): unten Ø 75, oben Ø 105, 45 mm hoch, damit die
#     100-mm-Zuleitung reicht (nötig ca. 91 mm). Antenne 40 mm vor der Napfmitte (Modell).
#     Sockel 155 mm, Seitenwände 175 mm, Sensor über dem Napf ab 80 mm.
# r7: Platinendicke 1,6 mm gemessen. Die Stiftleiste liegt lose bei: von hinten einstecken,
#     vorn löten. Das Fenster in der Vorderwand ist oben offen, damit die Lötstellen vorn
#     beim Einschieben nicht an der Wand hängen bleiben.
# r8: Montageöffnung für das Lesemodul (Vorgabe 24.11.2026: Die Antenne wird außerhalb der
#     Box angelötet, in der Box kann man nicht löten). Unten rechts in der Vorderwand,
#     38 x 19 mm, das Modul (33 x 33) passt flach mit angelöteter Antenne hindurch. Der
#     Elektronikbox_Schieber verschließt sie von innen: von oben in zwei Führungen, steht
#     auf dem Boden, unten eine Kerbe für die Zuleitung, der Kragen des Deckels hält ihn.
#     Platzhalter des Lesemoduls 4 mm weiter zur Mitte, hinter die Öffnung.
# r9: Lesemodul 12 mm hoch mit Bauteilen (gemessen 24.11.2026, vorher 16 geschätzt),
#     Montageöffnung deshalb 38 x 15 statt 38 x 19 mm.
# r10: Antenne ist schon an das Modul gelötet (24.11.2026). Die Montageöffnung reicht jetzt
#     bis 15 mm über die Oberseite des Sockels (38 x 21,5 mm): Das Modul lässt sich bei
#     angesetzter Box über den Sockel hineinschieben, nur der Napf kommt heraus. Mit
#     abgenommener Box geht es weiter auf Höhe des Bodens.
# r11: Passprobe (PASSPROBE = True, Vorgabe 24.11.2026), bevor die große Box gedruckt wird:
#     kleine Ausschnitte mit genau den Maßen der Station. Führungen mit drei Schieberstreifen
#     (1,8 / 2,0 / 2,2 mm), Sensorschacht für die echte HW-843, Schwalbenschwanz (Box und
#     Wand), Vertiefung mit Antennendeckel. Eigenes Dokument Napfstation_Passprobe_r11.
# r12: Sensormitte 4,35 mm über der Unterkante der Platine (gemessen 24.11.2026, vorher 4
#     geschätzt). Der Anschlag im Schacht sitzt 0,35 mm tiefer, die Sensorhöhen bleiben
#     70/80/90/100 mm.
# r13: Passprobe 25.11.2026: Der 2,0-mm-Schieberstreifen wackelte im 2,5-mm-Schlitz leicht.
#     SCHIEBER_SPIEL 0,4 statt 0,5 (Schlitz 2,4 mm), die Führungen rücken 0,1 mm an die Wand.
# r14: Die Antenne lag nicht ganz in der Nut, der Antennendeckel ging nicht bündig hinein
#     (25.11.2026). Nut mit deutlich mehr Spiel (Vorgabe: zu viel Spiel stört beim Test nicht,
#     in der Falle füllt später Silikon die Lücke): NUT_SPIEL 1,5 statt 0,2 mm je Seite (Nut
#     4,5 statt 1,9 mm breit), NUT_LUFT 1,0 statt 0,3 mm (2,8 statt 2,1 mm tief), Sammelkanal
#     6 statt 4 mm breit, Kanal der Zuleitung so tief wie die Nut (2,8 statt 2,5 mm). Unter
#     der Mulde bleiben 1,2 statt 1,9 mm (DECKE_MIN). Sockelhöhe, Napfhöhe und Box bleiben
#     gleich, der Sockel wird 1,3 mm länger, der Antennendeckel breiter: beide neu drucken.
#     Die Antenne liegt im Modell jetzt auf dem Deckel (so liegt sie im Betrieb) statt oben
#     in der Nut. Die Sockellänge hält jetzt auch die Vertiefung des Deckels von den Taschen
#     fern (bei kleinem Napf trafen sie sich), die Zuleitung zählt ab dem Rand der Spule.
# r15: Geneigter Sockel (Wunsch des Entwicklers 26.11.2026: dieselbe Antenne geneigt, nur den
#     Sockel neu drucken). NEIGUNG = 25 baut Sockel_geneigt statt Sockel_flach und Antennendeckel,
#     NEIGUNG = 0 wieder den flachen (Rev. 14). Die Spule steht im Schrägschlitz, hohe Kante vorn
#     zur Katze, die untere Kante hinten auf dem Boden, ihre Mitte wie beim flachen 40 mm vor der
#     Napfmitte. Steiler geht es mit der vorhandenen Box nicht: Die Spule muss unter dem Napf
#     durch, sonst reicht die 100-mm-Zuleitung nicht, der Napf steht dafür 20 mm höher
#     (NAPF_HOEHER), und über 100 mm kommt der VL53L0X im Schacht nicht. Box, Seitenwände,
#     Schieber und Distanzstücke bleiben gleich. Den Sockel auf der Seite drucken, dann steht der
#     Schlitz senkrecht und braucht keine Stützen.
# r16: Runde Antenne (26.11.2026 angekommen: Lesemodul mit runder Antenne Ø 130, AliExpress-Variante
#     "Module w D130mmAnt"). Der Entwickler will sie als Erstes testen. Schalter SOCKEL statt
#     NEIGUNG: 'rund' (Standard) baut Sockel_rund und Antennendeckel_rund, 'flach' den Sockel der
#     97er-Antenne (Rev. 14), 'geneigt' den geneigten (Rev. 15, Winkel NEIGUNG). Sockel_rund: vorn
#     halbrund um die Antenne, Ringnut von unten mit dem Spiel aus Rev. 14, runder Antennendeckel,
#     Kanal der Zuleitung bei y = KANAL_Y, Antennenmitte 40 mm vor der Napfmitte (laut Modell auch
#     für Ø 130 am besten), gleiche Hinterkante und Taschen: Box, Seitenwände und Distanzstücke
#     bleiben. Bekannt ist nur der Außendurchmesser, Ringbreite, Dicke und Zuleitung sind Annahmen
#     (RUND_INNEN, RUND_DICKE): vor dem Druck messen.
# r17: Runde Antenne gemessen (26.11.2026): außen Ø 131, innen Ø 129 (Ring nur 1 mm breit),
#     Zuleitung 110 mm. Das zweite Lesemodul misst 45 x 20 x 4 mm (MODUL_RUND, eigener Wert, weil
#     MODUL die Montageöffnung der schon gedruckten Box bestimmt). Es geht der Länge nach durch die
#     Montageöffnung und liegt in der Box quer vor dem Sensorschacht. Die Dicke des Rings ist noch
#     nicht gemessen (RUND_DICKE 2,5 mm angenommen).
# r18: Sockel_rund gedruckt (27.11.2026): Die Antenne passte nicht ganz in die Ringnut (Ø 126-134),
#     sie lag ca. 2-3 mm breiter und wurde vom Antennendeckel gestaucht. Der Ring aus Lackdraht ist
#     nicht ganz rund und federt auf. Eigenes Spiel für die runde Nut: außen 5,5 mm statt 1,5 mm je
#     Seite (RUND_SPIEL_AUSSEN), innen 2,5 mm (RUND_SPIEL_INNEN), Nut jetzt Ø 124-142. Sockel und
#     Antennendeckel werden dadurch breiter: beide neu drucken.
# r19: Akkuplatte an der Rückwand (Vorgabe 27.11.2026, für eine spätere Box): Die NP-F-Akkuplatte
#     (92 x 52 x 23 mm, mit NP-F750 71 mm dick, M6-Innengewinde mittig, gemessen 27.11.2026) wird mit
#     einer M6-Schraube von außen durch die Rückwand verschraubt. Sie steht hochkant innen an der
#     Rückwand, die lange Seite waagerecht, auf zwei Stützen, die sie tragen und gerade halten.
#     Darunter bleibt Platz für Kabel und den 9-V-Block (liegend), vorn am Boden liegen ESP32 und
#     Lesemodul. Die Box wird dafür 24 mm länger (innen 110 statt 86 mm, Vorgabe: so viel wie nötig,
#     auf 5 mm aufgerundet): Vor dem Akku braucht es Platz für Stecker und Kabel hinter dem VL53L0X
#     und zum Abnehmen des Akkus. Die Vorderseite bleibt, Sockel, Seitenwände, Schieber und
#     Distanzstücke passen weiter. Die gedruckte Box (Rev. 13) hat das nicht: Box und Deckel neu drucken.
# r20: Ring um den Napf (Wunsch des Entwicklers 27.11.2026: Die runde Antenne liest flach zu schlecht, sie soll
#     an der Seite der Elektronikbox angehoben werden, weil die Katze beim Fressen den Kopf senkt und ihre
#     Schulter dann dorthin zeigt; der Napf bleibt flach; der Winkel soll zum Ausprobieren einstellbar sein,
#     Start 30°). SOCKEL = 'ring' (neuer Standard) baut Sockel_ring, Antennentraeger und Antennendeckel_ring.
#     Unter den Napf passt der gekippte Ring nicht, deshalb liegt er um ihn herum: vorn tief, an der Box
#     hoch, der Napf steht flach in der Mulde in der Ringöffnung. Die Antenne liegt in der Ringnut eines flachen
#     Antennenträgers, der Antennendeckel hält sie von unten (wie beim runden Sockel). Der Träger steckt mit
#     zwei Stiften an seinen Ohren in zwei Stützen neben dem Napf und liegt vorn auf einer dritten Stütze,
#     durch die die Zuleitung in einen Kanal unter dem Sockel geht. ring() sucht für RING_NEIGUNG die Lage des
#     Trägers: so tief wie möglich, Luft zum Napf, vor der Box, und der VL53L0X schaut auf mindestens einer
#     Höhe frei über Napf und Träger. Für einen anderen Winkel nur den Sockel neu drucken, Träger und Deckel
#     bleiben. Die 110-mm-Zuleitung reicht nicht mehr, sie muss verlängert werden.
# r21: Rev. 20 in Fusion gelaufen (27.11.2026): Sockel_ring war 171 statt 158 mm lang. Die Rundung vorn ist ein voller
#     Zylinder um die Vorderkante der Seitenstützen, er ragte hinten 12,5 mm über die Hinterkante in die Box. Jetzt wird
#     alles hinter der Hinterkante abgeschnitten, und das Skript warnt, wenn die Länge in Fusion nicht stimmt.
#     Träger, Deckel und Antenne lagen wie berechnet.
# r22: Deckel verschraubt (Wunsch des Entwicklers 27.11.2026): vier Einschmelzgewinde M3 (ruthex RX-M3 x 5,7) oben in
#     Domen an den Seitenwänden der Box, vorn 15 mm hinter der Vorderwand (hinter Schieber und Führung), hinten in den
#     Ecken. Die Dome enden unter dem Kragen des Deckels und haben unten eine 45°-Schräge (ohne Stützen druckbar). Im
#     Deckel vier Durchgangslöcher Ø 3,4, sonst bleibt er gleich. Dazu Bohrlehre_Deckel (ausgeblendet).
# r23: Keil vor dem Napf (Wunsch des Entwicklers 27.11.2026): erst einmal ohne VL53L0X (MIT_VL53L0X = False), um sich
#     auf das Chiplesen zu konzentrieren. Statt des Rings um den Napf liegt die runde Antenne versteckt in einem Keil vor
#     dem Napf, Winkel KEIL_NEIGUNG (30°, einstellbar), hohe Kante zum Napf (zur Box). Dahinter eine kleine flache
#     Fläche mit der Napfmulde. SOCKEL = 'keil' (neuer Standard) baut Sockel_keil und Antennendeckel_keil: Ringnut von
#     oben in der Schräge, darüber der Deckel bündig mit Klemmrippen, die Zuleitung geht hinten durch einen Schacht im
#     Keil nach unten in den Kanal unter dem Sockel. Ohne VL53L0X darf der Kamm beliebig hoch sein, der Ring um den Napf
#     sucht seine Lage dann auch ohne Sensor. Der Schacht in der Box bleibt für später.
# r24: Napf im Ring (Vorgabe des Entwicklers 27.11.2026, mit Bild): Der Napf steht mitten im schrägen Ring auf einer
#     flachen Ablage im Keil, und Keil und Napf sitzen zusammen zwischen den Seitenwänden. Der Keil reicht jetzt bis an
#     die Box (Kamm an der Hinterkante), die flache Fläche hinter ihm entfällt, er wird dadurch kürzer (bei 30° 136 mm).
#     Um den Napf ist ein Napfraum ausgespart (Kegel wie der Napf, KEIL_NAPF_LUFT Luft), er lässt sich nach oben
#     herausnehmen. Die Höhe der Ablage rechnet keil() aus: so tief wie möglich, mit KEIL_WAND zur Vertiefung des Deckels
#     und zur Ringnut. KEIL_NAPF_VERSATZ: Napfmitte vor der Ringmitte (10 mm, dort liegt die Ablage am tiefsten). Die
#     Seitenwände beginnen am vorderen Ende des Keils. Die Zuleitung kommt hinten an der Box heraus und ist fast lang genug.
# r25: Tor vor dem Napf (Wunsch des Entwicklers 27.11.2026 nach zwei Fotos: Der Kater frisst von außen, nur der Kopf steckt
#     zwischen den Seitenwänden, Nacken und Schulter mit dem Chip bleiben vor den Wänden und hoch über der flachen Antenne,
#     sein Chip wurde nicht gelesen). SOCKEL = 'tor' (neuer Standard) baut Sockel_tor und Antennendeckel_tor: Die runde
#     Antenne steht senkrecht in einem Tor direkt vor dem Napf, die Achse in Laufrichtung, die Katze steckt den Kopf durch
#     die Öffnung (Ø 118). Ihr Nacken liegt dann in der Ringebene, der Chip längs im Nacken zeigt in Richtung der Achse.
#     Laut Modell bei 11 cm ca. 96 % (flach 1 %, Keil 4 %). Tor und flacher Sockel mit Napfmulde, Taschen und Zapfen sind
#     ein Teil, zwei Knotenbleche an den Seiten steifen das Tor aus, es steht zwischen den vorhandenen Seitenwänden. Ringnut
#     und Vertiefung für den Deckel von vorn, die Zuleitung geht unten rechts in einem Kanal in der Vorderseite nach unten
#     (die Zunge des Deckels deckt ihn ab) und unter dem Sockel zur Box, sie muss um ca. 8-10 cm verlängert werden. Höhe der
#     Öffnung TOR_MITTE_Z (95 mm). Box, Seitenwände, Schieber und Distanzstücke bleiben. Drucken auf der Vorderseite des
#     Tors liegend, dann braucht die Öffnung keine Stützen.
# r26: 97er-Antenne in der linken Seitenwand (Wunsch des Entwicklers 27.11.2026: testen, ob der Chip von der Seite gelesen
#     wird, auch wenn der Winkel schlecht ist). SEITE_ANTENNE = True baut Seitenwand_links_antenne und Antennendeckel_seite
#     statt Seitenwand_links, unabhängig von SOCKEL. Die Spule steht senkrecht in einer Nut, die von außen in die Wand
#     eingelassen ist, zum Gang bleiben 1,7 mm Wand. Die Wand beginnt 37 mm weiter vorn, damit die vordere Kante der Spule
#     neben dem Nacken liegt (Mitte SEITE_VERSATZ = 35 mm vor der Napfmitte, SEITE_MITTE_Z = 88 mm hoch). Das Lesemodul ZC-134
#     steckt hochkant in einer Tasche im Füllstück, die 100-mm-Zuleitung reicht durch einen Kanal unten in der Wand.
#     Versorgung und TXD gehen durch ein Loch Ø 8 im Füllstück und in der linken Seitenwand der Box (gedruckte Box: durch das
#     Loch der Wand anbohren). Ein Deckel mit Klemmrippen deckt Nut, Kanal und Tasche ab. Laut sim/teststation.py (Teil 9)
#     liest die Wand bei 15 cm Reichweite von vorn 56 % (flach 41 %), mit dem Chip links im Nacken fast immer.
# r27: Zweite linke Wand für die runde Antenne zum Tauschen (Wunsch des Entwicklers 28.11.2026: runde und rechteckige
#     Antenne in der Seitenwand vergleichen). SEITE_ANTENNE ist jetzt '97', 'rund' oder None (True gilt weiter als '97').
#     'rund' baut Seitenwand_links_rund und Antennendeckel_seite_rund: Ringnut von außen, Mitte wie bei der 97er 35 mm vor
#     der Napfmitte, die Antenne liegt unten in der Nut auf (Mitte 88 mm hoch). Die Wand ist dafür 173 statt 150 mm hoch,
#     7 statt 6 mm dick (zum Gang bleiben 2 mm) und beginnt 12,5 mm vor dem Sockel. Das FK-134H liegt flach in einer Tasche
#     im Füllstück, darunter Platz für C1, Trimmer und Elko; die 110-mm-Zuleitung reicht durch einen Kanal. Versorgung und
#     TXD durch dasselbe Loch in der Box wie bei der 97er, die Box bleibt. In der rechten Wand läse die runde Antenne laut
#     Modell nie (der Chip sitzt links), und beide Antennen zugleich koppeln über den Gang: deshalb tauschen. Laut
#     sim/teststation.py (Teil 10) mit den gemessenen 11 cm 24 / 88 % (Nacken irgendwo / Chip links), die 97er in der Wand
#     bei 11 cm 24 / 82 %. Mit einer Seitenantenne zeigt referenz_bauen keine Antenne im Sockel mehr (nur ein Lesemodul).
# r28: Neuer Materialblock (27.11.2026, gleich in allen Skripten, cad/standardbloecke.py).
#     In Fusion fand der alte Block kein Material, alle Körper blieben Stahl (Napfstation
#     Rev. 20). Jetzt Suche mit englischen und deutschen Namen, Dichte auf den Tabellenwert
#     gestellt und am Körper nachgemessen, Probleme mit "!" oben im Validierungsbericht,
#     Material und Dichte je Körper. Geometrie unverändert, nichts neu drucken.
#     Entstand parallel als r22 in einem anderen Zweig, beim Zusammenführen (29.11.2026)
#     hinter r27 gesetzt.

# True: nur die Passprobe statt der Station (eigenes Dokument). Danach die gefundenen Spiele
# unten eintragen und wieder False setzen.
PASSPROBE = False

# Welcher Sockel gebaut wird (Rev. 16): 'tor' = runde Antenne Ø 130 senkrecht als Tor vor dem Napf, Höhe TOR_MITTE_Z
# (Sockel_tor und Antennendeckel_tor, Rev. 25), 'keil' = runde Antenne Ø 130 versteckt im Keil vor dem Napf, Winkel
# KEIL_NEIGUNG (Sockel_keil und Antennendeckel_keil, Rev. 23), 'ring' = runde Antenne Ø 130 schräg um den Napf, Winkel
# RING_NEIGUNG (Sockel_ring, Antennentraeger und Antennendeckel_ring, Rev. 20), 'rund' = runde Antenne
# flach (Sockel_rund und Antennendeckel_rund, Rev. 17 gedruckt 27.11.2026), 'flach' = 97er-Antenne flach
# (Sockel_flach und Antennendeckel, Rev. 14, gedruckt 26.11.2026), 'geneigt' = 97er-Antenne um NEIGUNG
# geneigt (Sockel_geneigt, Rev. 15). Box, Seitenwände, Schieber und Distanzstücke sind bei allen gleich. Eine Antenne in
# der linken Seitenwand (Rev. 26/27) schaltet SEITE_ANTENNE, unabhängig vom Sockel. Rev. 27: Standard wieder 'flach'
# (28.11.2026: Der Keil wird nicht mehr gebraucht, der Entwickler stellt wieder einen flachen Sockel auf; für die
# Seitenwände bleibt seine Nut leer).
SOCKEL = 'flach'

# VL53L0X eingebaut? (Rev. 23: erst einmal ohne, Wunsch des Entwicklers 27.11.2026, um sich auf das Chiplesen zu
# konzentrieren.) False: Das Sichtfeld begrenzt die Sockel nicht mehr, REF_VL53L0X entfällt. Der Schacht in der Box
# bleibt. Die Firmware läuft ohne Sensor weiter ("VL53L0X nicht gefunden, weiter ohne") und sucht ihn alle 30 s.
MIT_VL53L0X = False

BAURAUM_MM = 256.0             # Bambu Lab A1

# --- Antenne (97er des ZC-134, Maße vom 20.11.2026) ----------------------------
SPULE_AUSSEN = 100.0
SPULE_INNEN = 97.0
SPULE_DICKE = 1.8              # hohe Drahtspule, liegt flach
SPULE_ECKRADIUS = 5.0          # außen, gemessen
NUT_SPIEL = 1.5                # je Seite (Rev. 14, vorher 0,2: Antenne passte nicht ganz hinein)
NUT_LUFT = 1.0                 # über der Spule (Rev. 14, vorher 0,3)

# --- Napf ---------------------------------------------------------------------
NAPF_FUSS_D = 75.0             # unten (Angabe 24.11.2026, kleinerer Napf)
NAPF_OBEN_D = 105.0            # oben (Angabe 24.11.2026), bestimmt Lage der Box und Sensorhöhe
NAPF_H = 45.0                  # Höhe (Angabe 24.11.2026)
MULDE_D = NAPF_FUSS_D + 1.0    # Napfablage, 0,5 mm Spiel je Seite (Vorgabe 23.11.2026 war Ø 80)
MULDE_T = 3.0                  # "kleine Vertiefung"
ANTENNE_VERSATZ = 40.0         # Antennenmitte so weit vor der Napfmitte (zur Katze), sim/teststation.py
NAPF_LUFT_BOX = 3.0            # Napfrand oben bis zur Box

# --- Sockel -------------------------------------------------------------------
SOCKEL_B = 130.0
SOCKEL_H = 8.5                 # Antennendeckel 1,5 + Nut 2,8 + 1,2 unter der Mulde + Mulde 3
DECKE_MIN = 1.2                # über Nut und Kanälen unter der Mulde mindestens (6 Schichten)
RAND_VORN = 10.0               # Vorderkante bis Antennennut
RAND_HINTEN = 10.0             # Napfmulde bis Hinterkante
TASCHE_STEG = 2.0              # Steg zwischen Sammelkanal und Taschen der Laschen
ECKE_R = 6.0                   # senkrechte Ecken
KANTE_R = 1.5                  # Oberkanten (Katze)
SAMMEL_B = 6.0                 # Kanal hinter der Nut, nimmt die Zuleitung an jeder Stelle auf (Rev. 14: 6 statt 4)
KANAL_B = 6.0                  # Kanal für die Zuleitung zur Box, so tief wie die Nut (Rev. 14)
KANAL_Y = -25.0
KANTE_UNTEN_R = 0.4            # Unterkanten gegen den Elefantenfuß (Passungen)

# --- Antennendeckel (Rev. 3) ---------------------------------------------------
# Rahmen in einer flachen Vertiefung der Unterseite. Er deckt Nut, Sammelkanal und Kanal
# der Zuleitung ab und hält mit Klemmrippen, die sich beim Eindrücken verformen.
ANT_DECKEL_D = 1.5             # Dicke = Tiefe der Vertiefung
ANT_DECKEL_RAND = 3.0          # so weit reicht der Rahmen über Nut und Kanäle hinaus
ANT_DECKEL_SPIEL = 0.15        # je Seite zwischen Rahmen und Vertiefung
ANT_DECKEL_PRESS = 0.15        # so weit drücken die Rippen in die Wand der Vertiefung
ANT_DECKEL_RIPPE_D = 1.0       # Durchmesser der Klemmrippen
GRIFF_B, GRIFF_L = 8.0, 4.0    # Kerbe vorn zum Heraushebeln

# --- Geneigter Sockel (Rev. 15, SOCKEL = 'geneigt') -----------------------------
# Sockel_geneigt: Die
# Spule steht um NEIGUNG geneigt in einem Schrägschlitz, hohe Kante vorn (zur Katze), ihre untere
# Kante steht hinten auf dem Boden. Sie liegt auf der unteren Schräge, darüber SCHLITZ_SPIEL Luft,
# in der Ebene der Spule NUT_SPIEL je Seite. Der Schlitz ist unten offen, die Spule wird von unten
# hineingeschoben. Ihre Mitte liegt waagerecht ANTENNE_VERSATZ vor der Napfmitte wie beim flachen
# Sockel. Box, Seitenwände und Distanzstücke bleiben, der Napf steht NAPF_HOEHER höher.
NEIGUNG = 25.0                 # Grad, mehr geht mit der vorhandenen Box nicht (docs/12)
NAPF_HOEHER = 20.0             # Napfboden 5,5 + 20 = 25,5 mm über dem Boden, VL53L0X dann bei 100 mm
SCHLITZ_SPIEL = 1.2            # Schlitz = Spulendicke + Spiel, senkrecht zur Schräge (3,0 mm)
DECKE_SCHRAEG = 2.4            # Material über dem Schlitz, senkrecht zur Schräge
RAND_SCHLITZ = 6.0             # Material vor dem oberen Ende des Schlitzes (Nase)
NASE_R = 5.0                   # Oberkante vorn
KANAL_T = 3.0                  # Sammelkanal und Kanal der Zuleitung, von unten
NAPF_LUFT_SCHRAEGE = 2.0       # Napf bis zur Schräge vor ihm mindestens

# --- Runde Antenne (Rev. 16, SOCKEL = 'rund') --------------------------------------
# Zweites Lesemodul mit runder Antenne (AliExpress, Variante "Module w D130mmAnt", angekommen
# 26.11.2026, Marke fonkan). Ring, Zuleitung und Modul vom Entwickler gemessen (26.11.2026), nur die
# Dicke des Rings fehlt noch. Nut, Luft und Antennendeckel wie beim flachen Sockel (NUT_SPIEL,
# NUT_LUFT, ANT_DECKEL_*).
RUND_AUSSEN = 131.0            # gemessen 26.11.2026 (Händler: D130)
RUND_INNEN = 129.0             # gemessen 26.11.2026, der Ring ist nur 1 mm breit
RUND_DICKE = 2.5               # noch nicht gemessen: Annahme, bei 1 mm Ringbreite reichlich
RUND_ZULEITUNG = 110.0         # gemessen 26.11.2026, bis zum Modul
# Spiel der Ringnut je Seite (Rev. 18): Mit 1,5 mm (NUT_SPIEL) lag der Ring ca. 2-3 mm breiter als
# die Nut und wurde gestaucht. Zu viel Spiel stört beim Test nicht, in der Falle füllt Silikon.
RUND_SPIEL_AUSSEN = 5.5        # Nut außen Ø 131 + 2 x 5,5 = 142
RUND_SPIEL_INNEN = 2.5         # Nut innen Ø 129 - 2 x 2,5 = 124
MODUL_RUND = (45.0, 20.0, 4.0) # zweites Lesemodul: Länge, Breite, Höhe mit Bauteilen (gemessen 26.11.2026)
RAND_RUND = 7.0                # Sockel außen um die Vertiefung des Antennendeckels (vorn die Kerbe)
RUND_RIPPEN = 8                # Klemmrippen am Außenrand des runden Antennendeckels

# --- Ring um den Napf (Rev. 20, SOCKEL = 'ring') ----------------------------------
# Dieselbe runde Antenne schräg um den Napf: vorn (Katze) tief, an der Box hoch (Wunsch des Entwicklers
# 27.11.2026). Der Napf steht flach in der Mulde in der Ringöffnung. Die Antenne liegt im Antennentraeger,
# einem flachen Ring mit Ringnut und Vertiefung von unten wie beim runden Sockel (RUND_*, NUT_LUFT,
# ANT_DECKEL_*), der Antennendeckel_ring hält sie. Der Träger hat an den Seiten zwei Ohren, mit denen er auf
# zwei Seitenstützen des Sockels steckt (Stift auf der Stütze, Sackloch von unten im Ohr). Vorn liegt er auf einer
# dritten Stütze, durch die die Zuleitung in den Kanal unter dem Sockel geht. Seine Lage rechnet ring() für jeden
# Winkel aus. Träger und Deckel hängen nicht vom Winkel ab, für einen anderen Winkel nur den Sockel neu drucken.
RING_NEIGUNG = 30.0            # Grad, hohe Kante an der Box; zum Ausprobieren einstellbar (Start 30°, 27.11.2026)
TRAEGER_DECKE = 2.0            # Material über der Ringnut, Oberseite zur Katze
TRAEGER_RAND = 2.5             # Träger innen und außen um die Vertiefung des Deckels
RING_LUFT_NAPF = 3.0           # Napf bis zum Träger mindestens
RING_LUFT_SOCKEL = 1.0         # Träger über dem Sockel mindestens
RING_LUFT_BOX = 1.0            # Träger bis zur Vorderwand der Box
RING_UEBER_NAPF = 50.0         # so weit darf der Träger hinten über die Napföffnung ragen (ab dem hinteren Rand)
RING_LUFT_RAND = 8.0           # und liegt dort mindestens so hoch über dem Napfrand (Kopf und Schnurrhaare der Katze).
                               # Beides Annahmen (27.11.2026): flacher als 30° läge der Träger 3-5 mm über dem Rand
                               # quer über drei Viertel des Napfs. An den Katzen prüfen, ob sie darunter fressen.
OHR = (18.0, 7.5)              # Ohren an den Seiten des Trägers: Breite, so weit über den Träger hinaus
OHR_R = 3.0                    # äußere Ecken der Ohren
STIFT_D, STIFT_L = 5.0, 4.5    # Stift auf jeder Seitenstütze, senkrecht zum Träger, steckt von unten im Ohr
STIFT_RAND = 2.5               # Stiftmitte so weit außerhalb des Trägerrands
STIFT_SPIEL = 0.2              # Sackloch im Ohr = Stift + Spiel (gesamt), der Stift klemmt leicht
STUETZE_SEITE = 12.0           # Länge (x) der Seitenstützen, höchstens so lang, dass sie unter dem Ohr bleiben;
                               # Breite vom Trägerrand - 3 mm bis zum Ende der Ohren
STUETZE_VORN = (11.0, 10.0)    # Stütze vorn mit dem Durchgang der Zuleitung: Länge in der Neigung, Breite (y)
STUETZE_KANTE_R = 1.5          # senkrechte Kanten der Stützen
RAND_STUETZE = 1.5             # Sockel seitlich außerhalb der Seitenstützen
LEITUNG_LOCH = (4.0, 4.0)      # Durchgang der Zuleitung in der Stütze vorn und im Sockel (x, y), ohne Lötstelle
LEITUNG_D = 5.0                # Loch der Zuleitung im Antennendeckel_ring
KANAL_T_RING = 4.0             # Kanal der Zuleitung unter dem Sockel, tief genug für die Lötstellen der Verlängerung

# --- Keil mit Napf im Ring (Rev. 23/24, SOCKEL = 'keil') -----------------------------
# Die runde Antenne liegt versteckt in einem Keil: vorn (Katze) tief, die hohe Kante (Kamm) hinten an der Box. Ringnut
# von oben in der Schräge (Maße wie beim runden Sockel, RUND_*, NUT_LUFT), darüber eine Vertiefung für den
# Antennendeckel_keil (ANT_DECKEL_*), der bündig mit Klemmrippen hält. Die Antenne liegt unten in der Nut, darüber
# NUT_LUFT. Der Napf steht mitten im Ring (Rev. 24, Bild des Entwicklers) auf einer flachen Ablage mit Mulde, um ihn ist
# ein Napfraum ausgespart. Hinten geht die Zuleitung durch einen senkrechten Schacht in den Kanal unter dem Sockel und
# zur Box. Gleiche Hinterkante und Taschen für die Laschen der Box wie die anderen Sockel.
KEIL_NEIGUNG = 30.0            # Grad, hohe Kante an der Box (Vorgabe 27.11.2026: Winkel wie beim Ring)
KEIL_NAPF_VERSATZ = None       # Napfmitte so weit vor der Ringmitte (waagerecht, mm). None: keil() wählt 0-30 mm so, dass
                               # die Ablage am tiefsten liegt (bei 30° 12 mm, steiler mehr)
KEIL_NAPF_LUFT = 2.0           # Napf bis zur Wand des Napfraums (Kegel wie der Napf)
KEIL_WAND = 2.0                # Material zwischen Napfraum und Vertiefung des Deckels bzw. Ringnut mindestens
KEIL_PODEST_RAND = 3.0         # Ablage so weit um die Mulde herum
KEIL_RAND = 4.5                # Schräge vor und hinter der Vertiefung des Deckels, ebenso seitlich
KEIL_BODEN = 1.6               # Material unter der Ringnut an ihrer tiefsten Stelle (vorn)
KEIL_VORN_MIN = 1.2            # die Schräge endet vorn höchstens so tief über dem Boden
KAMM_R = 5.0                   # Kamm (hintere Oberkante) gerundet: Dort liegt die Katze mit Brust oder Hals auf

# --- Tor vor dem Napf (Rev. 25, SOCKEL = 'tor') -------------------------------------
# Die runde Antenne steht senkrecht als Tor vor dem Napf zwischen den Seitenwänden, ihre Achse in Laufrichtung der Katze
# (Fotos des Entwicklers 27.11.2026: Der Kater frisst von außen, nur der Kopf steckt zwischen den Wänden, Nacken und
# Schulter bleiben davor und hoch). Die Katze steckt den Kopf durch die Öffnung, ihr Nacken liegt dann in der Ringebene,
# der Chip längs im Nacken zeigt in Richtung der Ringachse. Tor und flacher Sockel mit Napfmulde sind ein Teil
# (Sockel_tor), zwei Knotenbleche an den Seiten steifen das Tor aus. Ringnut und Vertiefung für den Antennendeckel_tor in
# der Vorderseite des Tors (Maße wie beim runden Sockel, RUND_*, NUT_LUFT, ANT_DECKEL_*). Die Zuleitung geht unten rechts
# in einem Kanal in der Vorderseite nach unten (die Zunge des Deckels deckt ihn ab) und unter dem Sockel zur Box.
# Laut sim/teststation.py (Teil 8) liest das Tor mit den gemessenen 11 cm ca. 96 %, flach nur 1 %.
TOR_MITTE_Z = 95.0             # Mitte der Öffnung und der Ringnut über dem Boden. Die Antenne liegt unten in der Nut auf,
                               # ihre Mitte RUND_SPIEL_AUSSEN tiefer. Höher liest im Modell besser, die Katze muss aber den
                               # Kopf durch die Öffnung in den Napf senken können (vorher mit einem Pappring testen)
TOR_LUFT_NAPF = 3.0            # oberer Napfrand bis zur Rückseite des Tors
TOR_DECKE = 2.0                # Material hinter der Ringnut (Rückseite, zum Napf)
TOR_RAND = 5.0                 # Tor oben um die Vertiefung des Deckels
TOR_LUFT_WAND = 1.0            # Tor bis zu den Seitenwänden, je Seite (das Tor steht zwischen ihnen)
TOR_ECKE_R = 30.0              # obere Ecken
TOR_KANTE_R = 2.0              # Kanten am Umriss des Tors (Katze)
TOR_STUETZE = (6.0, 40.0, 60.0)   # Knotenbleche an den Seiten: Breite (y), Länge hinter dem Tor (x), Höhe über dem Sockel
TOR_KEHLE_R = 3.0              # Kehle zwischen Tor und Sockel (Rückseite)

# --- Antenne in der linken Seitenwand (Rev. 26, SEITE_ANTENNE = '97'; Rev. 27, 'rund') ---------------------------
# Wunsch des Entwicklers (27.11.2026): die rechteckige 97er-Antenne (ZC-134) in einer Seitenwand verstecken, um zu testen,
# ob der Chip von der Seite gelesen wird, auch wenn der Winkel schlecht ist. Links, weil der Chip bei allen eigenen Katzen
# links im Nacken sitzt. Statt Seitenwand_links baut das Skript Seitenwand_links_antenne und Antennendeckel_seite, die
# rechte Wand bleibt. Die Spule steht senkrecht in einer Nut, die von außen in die Wand eingelassen ist (Maße wie beim
# flachen Sockel: NUT_SPIEL, NUT_LUFT, ANT_DECKEL_*), zum Gang bleibt die Wand geschlossen. Das Lesemodul ZC-134 steckt in
# einer Tasche im Füllstück hinter der Spule: Die Antennenleitung bleibt in der Wand und reicht fast ohne Verlängerung, nur
# Versorgung und TXD gehen durch ein Loch im Füllstück und in der Seitenwand der Box. Ein Deckel deckt Nut, Kanal und
# Tasche ab. Die Wand wird vorn länger, damit die vordere senkrechte Kante der Spule neben dem Nacken liegt: Dort läuft ihr
# Feld in Laufrichtung, also längs zum Chip. Laut sim/teststation.py (Teil 9) liest sie so besser als flach unter dem Napf.
# Nie zwei Lesemodule zugleich betreiben: Für den Test nur das ZC-134 anschließen, die runde Antenne aus dem Sockel nehmen.
# Rev. 27: Für den Vergleich gibt es eine zweite linke Wand mit der runden Antenne Ø 130 (siehe SEITE_RUND_*). Beide Wände
# werden getauscht, in der Station steckt immer nur eine Antenne.
# '97' = 97er in Seitenwand_links_antenne (Rev. 26), 'rund' = runde Antenne in Seitenwand_links_rund (Rev. 27),
# None = alte linke Wand ohne Antenne. True gilt wie in Rev. 26 als '97'.
SEITE_ANTENNE = 'rund'
SEITE_VERSATZ = 35.0           # Spulenmitte so weit vor der Napfmitte (mm). Im Modell lesen 30-50 mm fast gleich, 0 (Spule
                               # in der alten Wandlänge neben dem Napf) deutlich schlechter
SEITE_MITTE_Z = 88.0           # Mitte der Nut über dem Boden, die Spule liegt unten in der Nut auf. Höher liest etwas
                               # besser, oben begrenzt die Wand (WAND_H, Ecke WAND_ECKE_R)
SEITE_RAND = 5.0               # Wand vorn und oben um die Vertiefung des Deckels mindestens
SEITE_TASCHE_X = 3.0           # Tasche des Lesemoduls beginnt so weit hinter der Vorderkante der Box (im Füllstück)
SEITE_TASCHE_Z = 12.5          # Unterkante der Tasche über dem Boden
SEITE_TASCHE_LUFT = 1.0        # Tasche je Seite größer und so viel tiefer als das Modul (MODUL, steht hochkant)
SEITE_KABEL = (29.0, 30.0, 8.0)   # Loch für Versorgung und TXD: hinter der Vorderkante der Box (zwischen den
                               # Schwalbenschwänzen), Höhe über dem Boden, Durchmesser (einzelne Dupont-Stecker passen).
                               # Gilt für beide Wände: Die Box hat nur ein Loch.
# Runde Antenne in der linken Seitenwand (Rev. 27, SEITE_ANTENNE = 'rund'): Ringnut von außen wie beim runden Sockel
# (RUND_SPIEL_*, NUT_LUFT, ANT_DECKEL_*), die Antenne liegt unten in der Nut auf. Die Wand ist so hoch wie nötig (Deckel
# Ø 148 plus SEITE_RAND) und vorn so lang wie nötig. Das FK-134H liegt flach in der Tasche im Füllstück, Bauteile zum
# Deckel, darunter Platz für C1, Trimmer und Elko sowie das Loch zur Box (SEITE_KABEL).
SEITE_RUND_VERSATZ = 35.0      # Ringmitte so weit vor der Napfmitte (mm), wie die 97er. Im Modell lesen 25-50 mm fast gleich
SEITE_RUND_MITTE_Z = 93.5      # Mitte der Ringnut über dem Boden, die Antenne liegt RUND_SPIEL_AUSSEN tiefer (88 mm wie die
                               # 97er). Höher liest etwas besser, die Wand wird dann höher (Mitte 95: 180 mm)
SEITE_RUND_WAND_D = 7.0        # Wand dicker als WAND_D: Die Ringnut ist 3,5 mm tief, zum Gang bleiben so 2 mm (Gang bleibt)
SEITE_RUND_TASCHE_Z = (20.0, 57.0)   # Tasche des FK-134H über dem Boden: unten Kondensatoren und das Loch, oben das Modul
SEITE_RUND_TASCHE_T = 13.0     # Tiefe der Tasche (wie bei der 97er), für Elko und Folienkondensator
SEITE_RUND_KANAL_Z = 46.0      # Mitte des Kanals der Zuleitung (Höhe über dem Boden), führt auf halber Höhe in die Tasche

# --- Spiele (druckgerecht.md) -------------------------------------------------
SPIEL_LOCKER = 0.4

# --- Elektronikbox ------------------------------------------------------------
BOX_LUFT = 0.3                 # Sockel bis Box
BOX_WAND = 2.4
BOX_BODEN = 2.0
BOX_INNEN_X = 110.0            # Tiefe innen (Rev. 19, vorher 86, so gedruckt); Breite = Sockelbreite
BOX_H = 114.0                  # Sensor bis 100 mm hoch (breiter Napf), Platine reicht 8,6 mm darüber
BOX_ECKE_R = 3.0
LASCHE_L, LASCHE_B, LASCHE_D = 15.0, 20.0, 3.0   # greift so weit unter den Sockel
LASCHE_Y = 45.0
ZAPFEN_D = 5.0
DECKEL_D = 2.0
KRAGEN_H, KRAGEN_B = 3.0, 1.6

# --- Akkuplatte an der Rückwand (Rev. 19, Vorgabe 27.11.2026) ---------------------
# NP-F-Akkuplatte mit 8-V-, 12-V- und USB-Ausgang (versorgt die ganze Station, docs/12). Sie steht
# hochkant innen an der Rückwand, die lange Seite waagerecht (y), und ist mit einer M6-Schraube von
# außen durch die Rückwand in ihr Innengewinde verschraubt. Zwei Stützen am Boden tragen sie und
# halten sie gerade, sie kann sich um die Schraube nicht drehen. Sie sitzt so hoch, dass darunter
# Kabel und der 9-V-Block (liegend) Platz haben; ESP32 und Lesemodul liegen vorn am Boden, tiefer
# als der Akku. Der Akku wird bei abgenommenem Deckel aufgeschoben und nach oben herausgenommen;
# davor bleibt AKKU_ABNEHMEN frei, darüber alles bis zum Deckel.
AKKUPLATTE = (92.0, 52.0, 23.0)  # Länge (waagerecht, y), Höhe (z), Dicke (x), ohne Akku, gemessen 27.11.2026
AKKU_STAPEL = 71.0             # Platte mit NP-F750 aufgesteckt, gemessen 27.11.2026
AKKU_NPF = (70.6, 38.2)        # NP-F750 Länge, Breite (Sony-Maß), nur für den Platzhalter auf der Platte
AKKUPLATTE_Y = 0.0             # Mitte der Platte und der Schraube (y), bis zu den Seitenwänden der Box je 16,6 mm
AKKUPLATTE_UNTEN = 22.0        # Unterkante der Platte über der Unterseite der Box (Boden 2 mm, Stützen 20 mm)
M6_LOCH = 6.8                  # Durchgang für die Schraube (M6, passt auch für 1/4"-20), gedruckt eher etwas enger
M6_SCHEIBE = 12.0              # Scheibe M6 (DIN 125) außen an der Rückwand
STUETZE = (12.0, 8.0)          # Stützen unter der Platte: Tiefe ab der Rückwand (x), Breite (y)
STUETZE_RAND = 4.0             # Stützen so weit von den Enden der Platte nach innen
AKKU_ABNEHMEN = 5.0            # so weit wird der Akku beim Abnehmen von der Platte weggezogen (geschätzt)
SENSOR_KABEL = 30.0            # Stiftleiste, Dupont-Stecker und Kabelbogen hinter dem VL53L0X, ab Innenseite
                               # der Vorderwand (geschätzt). Davor darf der Akku nicht reichen.
NEUN_V = (26.5, 48.5, 17.5)    # 9-V-Block liegend unter der Akkuplatte (x, y, z), nur für Variante B oder den Vergleich

# --- Deckel verschrauben (Rev. 22, Wunsch des Entwicklers 27.11.2026) -------------------
# Vier Einschmelzgewinde oben in Domen an den Seitenwänden der Box. Die Dome enden unter dem Kragen des Deckels,
# die Schraube geht durch den Deckel und den Luftspalt darunter in den Einsatz. Unten eine 45°-Schräge zur Wand,
# damit die Dome ohne Stützen druckbar sind. Maße der Einsätze aus dem Datenblatt (ruthex), nicht nachgemessen.
EINSATZ = (4.0, 5.7)           # M3 (ruthex RX-M3 x 5,7): Einpressbohrung Ø, Länge des Einsatzes
EINSATZ_TIEFE = 7.5            # Sackloch: Länge + 1,8 (Datenblatt: mindestens 6,7)
EINSATZ_FASE = 0.4             # oben Ø + 0,8 so tief, zum Ansetzen
EINSATZ_DOM = (10.0, 9.5)      # Dom: Länge (x), Breite ab der Seitenwand (y), Einsatz in der Mitte
EINSATZ_VORN = 15.0            # Mitte der vorderen Dome ab der Innenseite der Vorderwand (hinter Schieber und Führung)
DECKEL_LOCH = 3.4              # Durchgang M3 im Deckel
SCHRAUBE_DECKEL = 'M3 x 10'    # DIN 912 oder ISO 7380: Deckel 2 + Spalt 3,5 + 4,5 im Einsatz

# --- Montageöffnung für das Lesemodul (Rev. 8) ----------------------------------
# Die Antenne wird außerhalb der Box an das Lesemodul gelötet (in der Box ist kein Platz
# zum Löten). Danach wird das Modul flach durch eine Öffnung unten in der Vorderwand in
# die Box geschoben, auf der Seite der Zuleitung (y < 0, rechts aus Sicht der Katze). Die
# Öffnung reicht vom Boden bis über den Sockel: Das Modul geht bei angesetzter Box über die
# Oberseite des Sockels hinein (Napf heraus), bei abgenommener Box auf Höhe des Bodens. Ein
# Schieber verschließt sie von innen: Er gleitet von oben in zwei Führungen, steht auf dem
# Boden und hat unten eine Kerbe für die Zuleitung. Der Kragen des Deckels hält ihn unten.
MODUL = (33.0, 33.0, 12.0)     # ZC-134: 33 x 33 (Nutzerangabe), 12 hoch mit Bauteilen (gemessen 24.11.2026)
MONTAGE_LUFT = (2.5, 3.0)      # Öffnung je Seite breiter und oben höher als das Modul
MONTAGE_STEG = 3.0             # Vorderwand zwischen Öffnung und Seitenwand
SCHIEBER_D = 2.0
SCHIEBER_SPIEL = 0.4           # Schlitz der Führungen = Schieberdicke + Spiel (Passprobe 25.11.2026: 0,5 wackelte leicht)
SCHIEBER_SPIEL_Y = 0.2         # je Seite
SCHIEBER_UEBER = 3.0           # so weit deckt der Schieber über die Öffnung hinaus
FUEHRUNG_D = 1.6               # Leisten und Steg der Führungen
FUEHRUNG_GRIFF = 2.4           # so weit greifen die Leisten über den Schieber
KERBE = (7.0, 6.0)             # Kerbe für die Zuleitung unten im Schieber: Breite, Höhe
GRIFFLOCH = (14.0, 7.0, 6.0)   # oben im Schieber zum Herausziehen: Breite, Höhe, Abstand zur Oberkante

# --- Seitenwände (Rev. 3) ------------------------------------------------------
GANG_B = 180.0                 # Abstand der Wände innen (Kastenfalle 250; Schnurrhaare ca. 150)
WAND_H = 150.0
WAND_D = 6.0
WAND_VOR = 5.0                 # Wände beginnen so weit vor dem oberen Napfrand
WAND_HINTEN = 62.0             # und enden so weit hinter der Vorderkante der Box
WAND_ECKE_R = 20.0             # obere vordere Ecke
WAND_KANTE_R = 2.5
FUELL_LUFT = 0.2               # Füllstück der Wand bis zur Boxseite
SCHWALBE = (8.0, 12.0, 5.0)    # Leiste an der Box: Breite an der Box, außen, Tiefe
SCHWALBE_SPIEL = 0.2           # je Flanke
SCHWALBE_POS = (12.0, 52.0)    # Leistenmitten ab Vorderkante der Box (nur vorn, kurze Wände)

# --- VL53L0X ------------------------------------------------------------------
# Platine HW-843 (VL53L0XV2), Maße vom Händlerbild, vom Entwickler an seiner Platine geprüft
# (24.11.2026): Körper 15,7 x 12,6 mm, mit den zwei Befestigungslaschen 25 mm breit, 6-polige
# Stiftleiste (15 mm) an der langen Kante gegenüber dem Sensor. Eingebaut: Stiftleiste oben,
# Stifte nach hinten, Sensor unten zur Katze. Der Schacht hält die Platine an den Laschen.
# Die Stiftleiste liegt lose bei: von der Rückseite einstecken (Kunststoff hinten), auf der
# Sensorseite löten, die langen Stifte zeigen nach hinten in die Box, nie zur Katze.
SENSOR_PLATINE = (25.0, 12.6, 1.6)   # Breite über die Laschen, Höhe, Dicke (Dicke gemessen 24.11.2026)
SENSOR_KOERPER_B = 15.7        # Breite ohne Laschen
SENSOR_LASCHE = (5.9, 4.8)     # Mitte der Laschen über der Unterkante, Höhe (aus dem Bild geschätzt)
SENSOR_CHIP_UNTEN = 4.35       # Sensormitte über der Unterkante der Platine (gemessen 24.11.2026)
SENSOR_STIFTLEISTE = 6 * 2.54 + 0.3  # Breite der Stiftleiste bzw. der Dupont-Stecker
SENSOR_GRIFF = 3.0             # so weit greifen Vorderwand und Schienen über die Laschen
SENSOR_FENSTER_UNTEN = 0.8     # Fenster beginnt so weit über der Unterkante der Platine
SENSOR_SPIEL = 0.25            # je Seite zwischen Platine und Schacht
SENSOR_SCHLITZ_SPIEL = 0.4     # zur Dicke
SENSOR_SCHIENE = 1.6           # Schiene hinter der Platine
SENSOR_WANGE = 2.0             # seitliche Wand des Schachts
SENSOR_MITTE_MIN = 70.0        # Sensormitte (Baustein) über dem Boden ohne Distanzstück
DISTANZEN = (10.0, 20.0)       # Distanzstücke, einzeln oder zusammen
SENSOR_FOV = 25.0              # Sichtfeld, ganzer Kegel (Datenblatt ST)
SENSOR_CHIP_H = 2.4            # Höhe des Sensorbausteins (4,4 x 2,4 mm)
SICHT_LUFT = 2.0               # unterer Rand des Sichtfelds so weit über dem Napfrand

# --- Platzhalter der Elektronik (Schätzungen, vor dem Druck mit den Teilen vergleichen)
# Name, (x ab Innenseite der Vorderwand, y, z ab Boxboden), Größe (x, y, z)
# Akkuplatte, NP-F750 und 9-V-Block stehen hinten an der Rückwand, siehe akku() (Rev. 19).
ELEKTRONIK = [
    ('REF_Lesemodul', (8.0, -57.0), MODUL),                  # ZC-134 hinter der Montageöffnung, am Durchlass
    ('REF_ESP32', (8.0, 4.0), (31.4, 58.4, 15.0)),           # ideaspark 58,4 x 31,4 (Nutzerangabe)
]

# --- Antennenzuleitung ----------------------------------------------------------
ANTENNE_ZULEITUNG = 100.0      # Länge der Zuleitung der 97er-Antenne (Angabe 24.11.2026)
ZULEITUNG_ZUGABE = 35.0        # im Modul bis zu den Anschlüssen und etwas Reserve (Schätzung)

MATERIAL_PRAEFIX = [('Sockel', 'PETG'), ('Elektronikbox', 'PETG'), ('Sensor_Distanz', 'PETG'),
                    ('Antennendeckel', 'PETG'), ('Antennentraeger', 'PETG'), ('Seitenwand', 'PETG'), ('Probe_', 'PETG'),
                    ('Bohrlehre', 'PLA'), ('REF_Antenne', 'Copper'), ('REF_Napf', 'Ceramic'), ('REF_', 'ABS Plastic')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def masse():
    nut_a = SPULE_AUSSEN + 2 * NUT_SPIEL
    nut_i = SPULE_INNEN - 2 * NUT_SPIEL
    nut_t = SPULE_DICKE + NUT_LUFT
    nut_z = (ANT_DECKEL_D, ANT_DECKEL_D + nut_t)   # Nut über der Vertiefung für den Antennendeckel
    xa = RAND_VORN + nut_a / 2                     # Antennenmitte
    xb = xa + ANTENNE_VERSATZ                      # Napfmitte
    sammel_ende = xa + nut_a / 2 + SAMMEL_B
    # Sockel reicht hinter die Napfmulde und hinter Sammelkanal, Vertiefung des Antennendeckels
    # und Taschen der Laschen (Rev. 14: auch die Vertiefung, sonst trafen sich bei kleinem Napf
    # Tasche und Vertiefung)
    L = max(xb + MULDE_D / 2 + RAND_HINTEN,
            xb + NAPF_OBEN_D / 2 + NAPF_LUFT_BOX - BOX_LUFT,
            sammel_ende + ANT_DECKEL_RAND + TASCHE_STEG + LASCHE_L + SPIEL_LOCKER - BOX_LUFT)
    m = dict(nut_a=nut_a, nut_i=nut_i, nut_t=nut_t, nut_z=nut_z, nut_r_a=SPULE_ECKRADIUS + NUT_SPIEL,
             nut_r_i=max(0.5, SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 2 - NUT_SPIEL),
             xa=xa, xb=xb, L=L, mulde_boden=SOCKEL_H - MULDE_T)
    # Antenne liegt auf dem Antennendeckel, darüber NUT_LUFT (so liegt sie im Betrieb)
    m['antenne_z'] = (nut_z[0], nut_z[0] + SPULE_DICKE)
    m['antenne_mitte_z'] = nut_z[0] + SPULE_DICKE / 2
    m['sammel_x'] = (xa + nut_a / 2 - 1.0, sammel_ende)
    m['kanal_x'] = (m['sammel_x'][0], L + 1)
    m['kanal_z'] = nut_z                           # so tief wie die Nut
    # Vertiefung für den Antennendeckel: Rahmen um Nut und Sammelkanal, Zunge über dem
    # Kanal bis zur Hinterkante, vorn eine Kerbe zum Heraushebeln. (x0, x1, y0, y1)
    r = ANT_DECKEL_RAND
    m['ad_aussen'] = (xa - nut_a / 2 - r, sammel_ende + r, -nut_a / 2 - r, nut_a / 2 + r)
    m['ad_innen'] = (xa - nut_i / 2 + r, xa + nut_i / 2 - r, -nut_i / 2 + r, nut_i / 2 - r)
    m['ad_r'] = (m['nut_r_a'] + r, max(0.5, m['nut_r_i'] - r))
    m['ad_zunge'] = (m['ad_innen'][1], L + 1, KANAL_Y - KANAL_B / 2 - r, KANAL_Y + KANAL_B / 2 + r)
    m['ad_griff'] = (m['ad_aussen'][0] - GRIFF_L, m['ad_aussen'][0] + 1, -GRIFF_B / 2, GRIFF_B / 2)
    # Box
    x0 = L + BOX_LUFT
    m['box_x'] = (x0, x0 + 2 * BOX_WAND + BOX_INNEN_X)
    m['xf'] = x0 + BOX_WAND                        # Innenseite der Vorderwand
    m['hinten'] = m['box_x'][1] - BOX_WAND         # Innenseite der Rückwand
    m['innen_y'] = SOCKEL_B / 2 - BOX_WAND
    # Laschen, Taschen, Zapfen
    m['zapfen_x'] = x0 - LASCHE_L / 2
    m['tasche_x'] = (x0 - LASCHE_L - SPIEL_LOCKER, L + 1)
    m['tasche_d'] = LASCHE_D + 0.2
    # Sensor
    w, h, d = SENSOR_PLATINE
    m['schlitz_x'] = (m['xf'], m['xf'] + d + SENSOR_SCHLITZ_SPIEL)
    m['schiene_x'] = (m['schlitz_x'][1], m['schlitz_x'][1] + SENSOR_SCHIENE)
    m['schlitz_y'] = w / 2 + SENSOR_SPIEL
    m['wange_y'] = m['schlitz_y'] + SENSOR_WANGE
    m['fenster_y'] = w / 2 - SENSOR_GRIFF
    m['z_stop'] = SENSOR_MITTE_MIN - SENSOR_CHIP_UNTEN   # Unterkante der Platine, unterste Stellung
    m['kanal_oben'] = BOX_H - KRAGEN_H - 0.5       # Schacht endet unter dem Kragen des Deckels
    m['sensor_mitten'] = sorted({SENSOR_MITTE_MIN + s for s in
                                 [0.0] + list(DISTANZEN) + [sum(DISTANZEN)]})
    m['sensor_x'] = m['schlitz_x'][0] + SENSOR_SCHLITZ_SPIEL / 2   # Vorderseite der Platine
    m['sensor_abstand'] = m['sensor_x'] - xb       # Sensor bis Napfmitte, waagerecht
    # Napfboden: auf dem flachen Sockel in der Mulde, auf dem geneigten NAPF_HOEHER höher (Rev. 15)
    if SOCKEL == 'geneigt':
        m['napf_boden'] = m['mulde_boden'] + NAPF_HOEHER
    elif SOCKEL == 'rund':
        m['napf_boden'] = rund(m)['napf_boden']
    else:                                          # flach und ring (Rev. 20): Sockel SOCKEL_H dick
        m['napf_boden'] = m['mulde_boden']
    m['napf_rand'] = m['napf_boden'] + NAPF_H
    m['napf_rand_x'] = (xb - NAPF_OBEN_D / 2, xb + NAPF_OBEN_D / 2)   # vorderer, hinterer Rand
    m['durchlass_y'] = (KANAL_Y - 5.0, KANAL_Y + 5.0)
    # Montageöffnung unten in der Vorderwand (y0, y1), (z0, z1) und Schieber mit Führungen
    oy0 = -m['innen_y'] + MONTAGE_STEG
    m['montage_y'] = (oy0, oy0 + MODUL[0] + 2 * MONTAGE_LUFT[0])
    # vom Boden bis über den Sockel, damit das Modul auch bei angesetzter Box hineingeht
    m['montage_z'] = (BOX_BODEN, max(BOX_BODEN, SOCKEL_H) + MODUL[2] + MONTAGE_LUFT[1])
    m['schieber_x'] = (m['xf'], m['xf'] + SCHIEBER_D)       # liegt an der Vorderwand an
    m['schieber_y'] = (-m['innen_y'] + SCHIEBER_SPIEL_Y, m['montage_y'][1] + SCHIEBER_UEBER)
    m['schieber_z'] = (BOX_BODEN, m['kanal_oben'] - 0.5)    # unter dem Kragen des Deckels
    m['fuehrung_x'] = (m['xf'] + SCHIEBER_D + SCHIEBER_SPIEL, m['xf'] + SCHIEBER_D + SCHIEBER_SPIEL + FUEHRUNG_D)
    m['steg_y'] = (m['schieber_y'][1] + SCHIEBER_SPIEL_Y, m['schieber_y'][1] + SCHIEBER_SPIEL_Y + FUEHRUNG_D)
    m['kerbe_y'] = (KANAL_Y - KERBE[0] / 2, KANAL_Y + KERBE[0] / 2)
    # Seitenwände
    m['gang_y'] = GANG_B / 2                       # Innenseite der Wände
    m['wand_x'] = (xb - NAPF_OBEN_D / 2 - WAND_VOR, m['box_x'][0] + WAND_HINTEN)
    m['fuell_y'] = (SOCKEL_B / 2 + FUELL_LUFT, GANG_B / 2)
    m['schwalbe_x'] = tuple(m['box_x'][0] + p for p in SCHWALBE_POS)
    if SOCKEL == 'keil':
        # Rev. 24: Der Napf steht im Ring auf der Ablage im Keil, die Seitenwände beginnen am vorderen Ende des Keils
        g = keil(m)
        if g['ablage'] is not None:
            m['xb'], m['napf_boden'] = g['napf_x'], g['napf_boden']
            m['napf_rand'] = m['napf_boden'] + NAPF_H
            m['napf_rand_x'] = (m['xb'] - NAPF_OBEN_D / 2, m['xb'] + NAPF_OBEN_D / 2)
            m['sensor_abstand'] = m['sensor_x'] - m['xb']
            m['wand_x'] = (min(m['xb'] - NAPF_OBEN_D / 2 - WAND_VOR, g['x_vorn']), m['wand_x'][1])
    return m


def schraeg(m, neigung=None, hoeher=None):
    """Geometrie des geneigten Sockels (Rev. 15) im Schnitt (x, z) in mm, gilt für jedes y im
    Schlitz. Die Spule liegt auf der unteren Schräge, ihre unterste Kante (hinten) steht auf dem
    Boden, ihre Mitte liegt waagerecht ANTENNE_VERSATZ vor der Napfmitte wie beim flachen Sockel.
    Ohne Angabe gelten NEIGUNG und NAPF_HOEHER, auch wenn SOCKEL einen anderen Sockel wählt
    (für Vergleiche in sim/teststation.py)."""
    a = math.radians(neigung if neigung is not None else NEIGUNG)
    dh = NAPF_HOEHER if hoeher is None else hoeher

    def plus(p, v, f):
        return (p[0] + f * v[0], p[1] + f * v[1])

    s = (-math.cos(a), math.sin(a))                # in der Schräge von hinten unten nach vorn oben
    n = (math.sin(a), math.cos(a))                 # senkrecht dazu, nach oben (und hinten)
    d, gross = SPULE_DICKE, SPULE_AUSSEN
    xu = m['xa'] + gross / 2 * math.cos(a) - d / 2 * math.sin(a)   # unterste Kante der Spule
    b0 = (xu, 0.0)
    g = dict(a=a, grad=math.degrees(a), s=s, n=n, xu=xu, napf_hoeher=dh)
    # Schnitt der Spule: unten hinten, oben hinten, oben vorn, unten vorn
    g['spule'] = [b0, plus(b0, n, d), plus(plus(b0, s, gross), n, d), plus(b0, s, gross)]
    g['spule_mitte'] = plus(plus(b0, s, gross / 2), n, d / 2)
    g['spule_oben'] = g['spule'][2][1]
    # Schlitz: untere Schräge durch die unterste Kante, oben SCHLITZ_SPIEL Luft, vorn NUT_SPIEL,
    # unten bis 1 mm unter den Boden (offen)
    t = d + SCHLITZ_SPIEL
    e0 = plus(b0, s, gross + NUT_SPIEL)           # oberes Ende, unten
    e1 = plus(e0, n, t)
    u0 = plus(b0, n, t)                            # Oberseite des Schlitzes an der unteren Kante
    g['schlitz'] = [plus(b0, s, -1.0 / s[1]), e0, e1, plus(u0, s, -(u0[1] + 1.0) / s[1])]
    g['schlitz_t'] = t
    g['schlitz_y'] = gross / 2 + NUT_SPIEL
    g['schlitz_boden'] = (xu, u0[0] + u0[1] / math.tan(a))   # Öffnung im Boden (x von, bis)
    # Napf und Oberseite: hinten flach mit der Mulde, davor parallel zur Schräge, vorn eine Nase
    hn = m['mulde_boden'] + dh
    ht = hn + MULDE_T
    g['napf_boden'], g['oben'] = hn, ht
    o0 = plus(u0, n, DECKE_SCHRAEG)
    g['knie'] = plus(o0, s, (ht - o0[1]) / s[1])  # Schräge trifft die Höhe der Mulde
    zg = e1[1] + DECKE_SCHRAEG                     # Nase oben: DECKE_SCHRAEG über dem Schlitzende
    g['grat'] = plus(o0, s, (zg - o0[1]) / s[1])  # dort endet die Schräge
    g['x_vorn'] = e0[0] - RAND_SCHLITZ
    L = m['L']
    g['profil'] = [(g['x_vorn'], 0.0), (L, 0.0), (L, ht), g['knie'], g['grat'], (g['x_vorn'], zg)]
    # Material zwischen Mulde und Schlitz, an der Vorderkante der Mulde (dort ist der Schlitz unter ihr
    # am höchsten), senkrecht zur Schräge gemessen
    xm = m['xb'] - MULDE_D / 2
    g['decke_mulde'] = (hn - (u0[1] + (u0[0] - xm) * math.tan(a))) * math.cos(a)
    # Zuleitung: Sammelkanal hinter der unteren Kante über die ganze Breite bis 3 mm hinter den
    # Schlitz, Kanal zur Hinterkante
    g['sammel_x'] = (xu + 1.0, g['schlitz_boden'][1] + 3.0)
    g['kanal_x'] = (g['sammel_x'][0], L + 1)
    return g


def schraeg_oberseite(g, x):
    """Höhe der Oberseite des geneigten Sockels bei x (ohne Mulde und Rundungen)."""
    (x0, _), _, _, (kx, kz), (gx, gz), _ = g['profil']
    if x >= kx:
        return kz
    if x >= gx:
        return kz + (kx - x) * (gz - kz) / (kx - gx)
    return gz


def rund(m):
    """Geometrie des Sockels für die runde Antenne (Rev. 16) in mm. Die Antennenmitte liegt wie
    beim flachen Sockel ANTENNE_VERSATZ vor der Napfmitte (laut sim/teststation.py, Teil 5, auch
    für Ø 130 am besten). Nut, Luft und Antennendeckel wie beim flachen Sockel."""
    xc, L = m['xa'], m['L']
    ra = RUND_AUSSEN / 2 + RUND_SPIEL_AUSSEN            # Nut außen (Rev. 18: eigenes Spiel)
    ri = max(1.0, RUND_INNEN / 2 - RUND_SPIEL_INNEN)     # Nut innen
    nut_z = (ANT_DECKEL_D, ANT_DECKEL_D + RUND_DICKE + NUT_LUFT)
    h = nut_z[1] + DECKE_MIN + MULDE_T                   # über der Nut DECKE_MIN unter der Mulde
    va, vi = ra + ANT_DECKEL_RAND, max(1.0, ri - ANT_DECKEL_RAND)   # Vertiefung des Antennendeckels
    rs = va + RAND_RUND                                  # Sockel vorn halbrund um die Antennenmitte
    g = dict(xc=xc, ra=ra, ri=ri, nut_z=nut_z, h=h, va=va, vi=vi, rs=rs, napf_boden=h - MULDE_T,
             x_vorn=xc - rs)
    g['antenne_z'] = (nut_z[0], nut_z[0] + RUND_DICKE)  # liegt auf dem Antennendeckel
    # Kanal der Zuleitung bei y = KANAL_Y vom Ring bis zur Hinterkante, so tief wie die Nut
    yk = abs(KANAL_Y)
    g['kanal_x'] = (xc + math.sqrt(max(0.0, (ra - 1.0) ** 2 - yk ** 2)), L + 1)
    g['ausgang_x'] = xc + math.sqrt(max(0.0, (RUND_AUSSEN / 2) ** 2 - yk ** 2))   # Zuleitung verlässt den Ring
    # Zunge des Antennendeckels über dem Kanal bis zur Hinterkante, Kerbe vorn zum Heraushebeln
    zy0, zy1 = KANAL_Y - KANAL_B / 2 - ANT_DECKEL_RAND, KANAL_Y + KANAL_B / 2 + ANT_DECKEL_RAND
    yz = max(abs(zy0), abs(zy1))
    g['zunge'] = (xc + math.sqrt(max(0.0, (va - 1.0) ** 2 - yz ** 2)), L + 1, zy0, zy1)
    g['griff'] = (xc - va - GRIFF_L, xc - va + 1.0, -GRIFF_B / 2, GRIFF_B / 2)
    return g


def rund_rippen(g):
    """Mittelpunkte (x, y) der Klemmrippen am Außenrand des runden Antennendeckels: gleichmäßig
    verteilt und so gedreht, dass keine an der Zunge oder an der Kerbe sitzt."""
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    r = g['va'] - k
    zunge = math.degrees(math.atan2(KANAL_Y, math.sqrt(max(0.0, g['va'] ** 2 - KANAL_Y ** 2))))
    schritt = 360.0 / RUND_RIPPEN
    abstand = lambda w, s: abs((w - s + 180.0) % 360.0 - 180.0)
    start = max((i * 0.5 for i in range(int(schritt * 2))),
                key=lambda p: min(abstand(p + schritt * j, s) for j in range(RUND_RIPPEN) for s in (zunge, 180.0)))
    winkel = [math.radians(start + schritt * j) for j in range(RUND_RIPPEN)]
    return [(g['xc'] + r * math.cos(w), r * math.sin(w)) for w in winkel]


_RING_LAGEN = {}               # ring() rechnet je Winkel nur einmal
_KEIL_LAGEN = {}               # keil() ebenso


def _traeger_abstand(g, T, p):
    """Abstand (mm) des Punkts p = (x, y, z) vom Antennenträger (Ring ohne Ohren) in der Lage T = (x, z) der
    Mitte seiner Unterseite, 0 im Träger."""
    ca, sa = g['s']
    qx, qy, qz = p[0] - T[0], p[1], p[2] - T[1]
    u, w = qx * ca + qz * sa, -qx * sa + qz * ca
    r = math.hypot(u, qy)
    dr = max(g['r_in'] - r, 0.0) + max(r - g['r_aus'], 0.0)
    dw = max(-w, 0.0) + max(w - g['dicke'], 0.0)
    return math.hypot(dr, dw)


def ring(m, neigung=None):
    """Geometrie für den Ring um den Napf (Rev. 20, SOCKEL = 'ring') in mm. Ohne Angabe gilt RING_NEIGUNG, auch
    wenn SOCKEL einen anderen Sockel wählt (für Vergleiche in sim/teststation.py).

    Der Antennenträger ist ein flacher Ring. Eigene Koordinaten u, v, w: u in der Neigung nach hinten oben,
    v = y, w senkrecht zum Träger nach oben (vorn zur Katze), Ursprung in der Mitte seiner Unterseite. Ein Punkt
    (u, v, w) liegt im Modell bei T + u * s + v * y + w * n. Die Lage T sucht ring() so: der Träger so tief wie
    möglich (dann so weit hinten wie möglich), mindestens RING_LUFT_NAPF vom Napf, RING_LUFT_SOCKEL über dem
    Sockel, RING_LUFT_BOX vor der Box, über der Napföffnung höchstens RING_UEBER_NAPF weit und mindestens
    RING_LUFT_RAND über dem Rand, und der VL53L0X sieht auf mindestens einer Höhe frei über Napf und Träger
    hinweg (darüber oder durch die Ringöffnung). Ohne Lage ist g['T'] None."""
    grad = RING_NEIGUNG if neigung is None else float(neigung)
    schluessel = (round(grad, 4), round(m['L'], 4), round(m['xb'], 4), round(m['sensor_x'], 4))
    if schluessel in _RING_LAGEN:
        return _RING_LAGEN[schluessel]
    a = math.radians(grad)
    ca, sa = math.cos(a), math.sin(a)
    ri = max(1.0, RUND_INNEN / 2 - RUND_SPIEL_INNEN)       # Ringnut wie beim runden Sockel (Rev. 18)
    ra = RUND_AUSSEN / 2 + RUND_SPIEL_AUSSEN
    vi, va = ri - ANT_DECKEL_RAND, ra + ANT_DECKEL_RAND    # Vertiefung des Deckels
    nut_w = (ANT_DECKEL_D, ANT_DECKEL_D + RUND_DICKE + NUT_LUFT)
    h, xb = SOCKEL_H, m['xb']
    g = dict(grad=grad, a=a, s=(ca, sa), n=(-sa, ca), ri=ri, ra=ra, vi=vi, va=va, r_in=vi - TRAEGER_RAND,
             r_aus=va + TRAEGER_RAND, nut_w=nut_w, dicke=nut_w[1] + TRAEGER_DECKE, h=h, napf_boden=h - MULDE_T,
             antenne_w=(ANT_DECKEL_D, ANT_DECKEL_D + RUND_DICKE), T=None, sensor_frei=[])
    _RING_LAGEN[schluessel] = g
    nb = g['napf_boden']
    napf = []                                            # Außenseite des Napfs (Kegelstumpf) als Punkte
    for i in range(15):
        z = nb + NAPF_H * i / 14.0
        rr = NAPF_FUSS_D / 2 + (z - nb) * (NAPF_OBEN_D - NAPF_FUSS_D) / (2 * NAPF_H)
        napf += [(xb + rr * math.cos(2 * math.pi * j / 90), rr * math.sin(2 * math.pi * j / 90), z) for j in range(90)]
    g['napf_punkte'] = napf
    # Sensorhöhen, bei denen das Sichtfeld über den Napf geht (wie sicht_frei, mit dem Napf dieses Sockels)
    tf = math.tan(math.radians(SENSOR_FOV / 2))
    sx, rand = m['sensor_x'], nb + NAPF_H
    g['sensor_ueber_napf'] = [z for z in m['sensor_mitten'] if min(
        z - SENSOR_CHIP_H / 2 - tf * (sx - xr) - rand for xr in (xb - NAPF_OBEN_D / 2, xb + NAPF_OBEN_D / 2)) >= SICHT_LUFT]
    x_ende = xb - NAPF_OBEN_D / 2                        # bis über den vorderen Napfrand
    strahlen = [(0.0, 0.0)] + [(tf * math.sin(2 * math.pi * k / 12), tf * math.cos(2 * math.pi * k / 12))
                               for k in range(12)]

    def napf_frei(T):
        return all(_traeger_abstand(g, T, p) >= RING_LUFT_NAPF for p in napf)

    ro = NAPF_OBEN_D / 2
    rand_punkte = [(r * math.cos(2 * math.pi * j / 72), r * math.sin(2 * math.pi * j / 72), w)
                   for r in (g['r_in'], (g['r_in'] + g['r_aus']) / 2, g['r_aus']) for j in range(72) for w in (0.0, g['dicke'])]

    def ueber_napf(T):
        """Wie weit der Träger über die Napföffnung ragt (ab dem hinteren Rand) und wie hoch er dort mindestens über
        dem Rand liegt. Teile unter dem Rand (vorn unter dem breiteren Napfrand) zählen nicht."""
        weit, hoch = 0.0, 1e9
        for u, v, w in rand_punkte:
            x, z = T[0] + u * ca - w * sa, T[1] + u * sa + w * ca
            if z > rand and (x - xb) ** 2 + v ** 2 < ro ** 2:
                weit, hoch = max(weit, xb + ro - x), min(hoch, z - rand)
        return weit, hoch

    def sensor_frei(z, T):
        for dz0 in (-SENSOR_CHIP_H / 2, SENSOR_CHIP_H / 2):
            for dy, dz in strahlen:
                for i in range(1, 31):
                    d = (sx - x_ende) * i / 30.0
                    if _traeger_abstand(g, T, (sx - d, dy * d, z + dz0 + dz * d)) < SICHT_LUFT:
                        return False
        return True

    beste = None
    x_max = m['L'] + BOX_LUFT - RING_LUFT_BOX            # hinterste Stelle des Trägers
    for k in range(41):
        xh = x_max - k
        Tx = xh - g['r_aus'] * ca
        napf_ok = 0
        for j in range(141):
            zu = h + RING_LUFT_SOCKEL + 0.5 * j          # unterste Stelle des Trägers (vorn)
            if beste is not None and zu > beste[0][0]:
                break
            T = (Tx, zu + g['r_aus'] * sa)
            if not napf_frei(T):
                continue
            weit, hoch = ueber_napf(T)
            if weit > RING_UEBER_NAPF or hoch < RING_LUFT_RAND:
                continue
            napf_ok += 1
            sensor = [z for z in g['sensor_ueber_napf'] if sensor_frei(z, T)] if MIT_VL53L0X else ['ohne']
            if sensor:
                if beste is None or (zu, -xh) < beste[0]:
                    beste = ((zu, -xh), T, sensor)
                break
            if napf_ok > 40:
                break
    if beste is None:
        return g
    _, T, sensor = beste
    Tx, Tz = T
    g['T'], g['T3'], g['sensor_frei'] = T, (Tx, 0.0, Tz), (sensor if MIT_VL53L0X else [])
    welt = lambda u, v, w: (Tx + u * ca - w * sa, v, Tz + u * sa + w * ca)
    g['welt'] = welt
    g['ebene'] = lambda x: Tz + (x - Tx) * sa / ca     # Unterseite des Trägers (w = 0) über x, für jedes y
    g['unten'] = Tz - g['r_aus'] * sa
    g['oben'] = Tz + g['r_aus'] * sa + g['dicke'] * ca
    g['hinten'] = Tx + g['r_aus'] * ca
    g['vorn'] = Tx - g['r_aus'] * ca - g['dicke'] * sa
    g['antenne_mitte'] = welt(0.0, 0.0, sum(g['antenne_w']) / 2)
    g['napf_luft'] = min(_traeger_abstand(g, T, p) for p in napf)
    g['ueber_napf'] = ueber_napf(T)                     # (wie weit, wie hoch über dem Rand)
    # Ohren mit Sackloch, darunter die Seitenstützen mit Stift
    g['ohr_v'] = (g['r_aus'] - 3.0, g['r_aus'] + OHR[1])
    g['stift_v'] = g['r_aus'] + STIFT_RAND
    ls = min(STUETZE_SEITE, (OHR[0] - 3.0) * ca)        # bleibt unter dem Ohr
    sx0, sx1 = Tx - ls / 2, Tx + ls / 2
    sy0, sy1 = g['ohr_v']
    stuetzen = [('Sockel_Stuetze_links', (sx0, sx1), (sy0, sy1)), ('Sockel_Stuetze_rechts', (sx0, sx1), (-sy1, -sy0))]
    # Stütze vorn: Dort verlässt die Zuleitung den Ring (bei y = KANAL_Y) und geht durch Deckel und Stütze nach unten
    rm = (RUND_AUSSEN + RUND_INNEN) / 4
    uL = -math.sqrt(max(0.0, rm ** 2 - KANAL_Y ** 2))
    xL = Tx + uL * ca
    g['leitung_uv'], g['leitung_x'] = (uL, KANAL_Y), xL
    stuetzen.append(('Sockel_Stuetze_vorn', (xL - STUETZE_VORN[0] / 2 * ca, xL + STUETZE_VORN[0] / 2 * ca),
                     (KANAL_Y - STUETZE_VORN[1] / 2, KANAL_Y + STUETZE_VORN[1] / 2)))
    g['stuetzen'] = stuetzen
    g['stuetzen_oben'] = max(g['ebene'](x) for _, xx, _ in stuetzen for x in xx)
    g['leitung_loch'] = ((xL - LEITUNG_LOCH[0] / 2, xL + LEITUNG_LOCH[0] / 2),
                         (KANAL_Y - LEITUNG_LOCH[1] / 2, KANAL_Y + LEITUNG_LOCH[1] / 2))
    g['kanal_x'] = (xL - LEITUNG_LOCH[0] / 2, m['L'] + 1)
    g['austritt_z'] = welt(uL, KANAL_Y, sum(g['antenne_w']) / 2)[2]   # Zuleitung verlässt die Wicklung
    # Sockel: vorn halbrund ab der Vorderkante der Seitenstützen, seitlich RAND_STUETZE über die Stützen hinaus
    g['rs'] = sy1 + RAND_STUETZE
    g['sockel_x'] = sx0
    g['x_vorn'] = sx0 - g['rs']
    # Kerbe vorn in der Vertiefung zum Heraushebeln des Deckels, nach außen offen
    g['griff'] = (-g['r_aus'] - 1.0, -va + 1.0, -GRIFF_B / 2, GRIFF_B / 2)
    return g


def keil(m, neigung=None, versatz=None):
    """Geometrie des Keils mit dem Napf im Ring (Rev. 24, SOCKEL = 'keil') in mm. Ohne Angabe gelten KEIL_NEIGUNG und
    KEIL_NAPF_VERSATZ, auch wenn SOCKEL einen anderen Sockel wählt (für Vergleiche in sim/teststation.py). Hängt nur
    von m['L'] ab (gleiche Hinterkante wie die anderen Sockel).

    Eigene Koordinaten der Schräge wie beim Ring: u in der Neigung nach hinten oben, v = y, w senkrecht zur Schräge
    nach oben, Ursprung T in der Mitte der Ringnut auf der Oberfläche (w = 0). Ein Punkt (u, v, w) liegt im Modell bei
    T + u * s + v * y + w * n. Die Schräge reicht von u = -halb (vorn) bis +halb (Kamm an der Hinterkante).
    Der Napf steht KEIL_NAPF_VERSATZ vor der Ringmitte auf einer Ablage, so tief, wie es der Napfraum erlaubt."""
    grad = KEIL_NEIGUNG if neigung is None else float(neigung)
    vers = KEIL_NAPF_VERSATZ if versatz is None else versatz
    if vers is None:
        # automatisch: tiefste Ablage, Ablage ganz auf dem Keil; bei Gleichstand der kleinere Versatz (Napf mittiger)
        schluessel = (round(grad, 4), None, round(m['L'], 4))
        if schluessel not in _KEIL_LAGEN:
            gut = [gv for gv in (keil(m, grad, float(v)) for v in range(31)) if gv['ablage'] is not None and
                   gv['napf_x'] - gv['podest_r'] >= gv['x_vorn'] + 2]
            _KEIL_LAGEN[schluessel] = min(gut, key=lambda gv: (round(gv['ablage'], 3), gv['versatz'])) if gut else \
                keil(m, grad, 0.0)
        return _KEIL_LAGEN[schluessel]
    vers = float(vers)
    schluessel = (round(grad, 4), round(vers, 4), round(m['L'], 4))
    if schluessel in _KEIL_LAGEN:
        return _KEIL_LAGEN[schluessel]
    a = math.radians(grad)
    ca, sa = math.cos(a), math.sin(a)
    ri = max(1.0, RUND_INNEN / 2 - RUND_SPIEL_INNEN)       # Ringnut wie beim runden Sockel (Rev. 18)
    ra = RUND_AUSSEN / 2 + RUND_SPIEL_AUSSEN
    vi, va = ri - ANT_DECKEL_RAND, ra + ANT_DECKEL_RAND    # Vertiefung des Deckels
    tief = ANT_DECKEL_D + RUND_DICKE + NUT_LUFT            # Nutboden unter der Oberfläche
    halb = va + KEIL_RAND
    L = m['L']
    x_r = L                                                # Kamm an der Hinterkante, direkt vor der Box
    Tz = KEIL_BODEN + ra * sa + tief * ca                  # Nutboden vorn außen genau KEIL_BODEN über dem Boden
    Tx = x_r - halb * ca
    g = dict(grad=grad, versatz=vers, a=a, s=(ca, sa), n=(-sa, ca), ri=ri, ra=ra, vi=vi, va=va, tief=tief, halb=halb,
             x_r=x_r, T=(Tx, Tz), T3=(Tx, 0.0, Tz), breite=va + KEIL_RAND, antenne_w=(-tief, -tief + RUND_DICKE))
    _KEIL_LAGEN[schluessel] = g
    welt = lambda u, v, w: (Tx + u * ca - w * sa, v, Tz + u * sa + w * ca)
    g['welt'] = welt
    g['schraege'] = lambda x: Tz + (x - Tx) * sa / ca   # Oberfläche der Schräge über x
    g['kamm'] = Tz + halb * sa
    # vorn endet die Schräge bei u = -halb, bei steilen Winkeln schon, wo sie KEIL_VORN_MIN über dem Boden ist
    u_vorn = -min(halb, (Tz - KEIL_VORN_MIN) / sa)
    g['x_vorn'], g['z_vorn'] = Tx + u_vorn * ca, Tz + u_vorn * sa
    g['profil'] = [(g['x_vorn'], 0.0), (L, 0.0), (L, g['kamm']), (g['x_vorn'], g['z_vorn'])]
    g['antenne_mitte'] = welt(0.0, 0.0, -tief + RUND_DICKE / 2)
    # Napf: Napfraum = Kegel wie die Außenseite des Napfs plus KEIL_NAPF_LUFT, ab der Ablage nach oben. Er darf Vertiefung
    # und Ringnut nicht näher als KEIL_WAND kommen. Die Ablage so tief wie möglich.
    xn = Tx - vers
    steig = (NAPF_OBEN_D - NAPF_FUSS_D) / (2 * NAPF_H)
    kanten = [welt(rr * math.cos(2 * math.pi * j / 120), rr * math.sin(2 * math.pi * j / 120), w)
              for rr, ws in ((vi, (-ANT_DECKEL_D, 0.0)), (ri, (-tief, -ANT_DECKEL_D))) for w in ws for j in range(120)]

    def napfraum_r(z, ablage):
        return NAPF_FUSS_D / 2 + KEIL_NAPF_LUFT + max(0.0, z - (ablage - MULDE_T)) * steig

    ablage = None
    for i in range(int(round((g['kamm'] - MULDE_T - 2.0) / 0.25))):
        H = MULDE_T + 2.0 + 0.25 * i
        if all(z < H or math.hypot(x - xn, y) >= napfraum_r(z, H) + KEIL_WAND for x, y, z in kanten):
            ablage = H
            break
    g['napf_x'], g['ablage'] = xn, ablage
    if ablage is None:
        return g
    g['napf_boden'] = ablage - MULDE_T
    g['podest_r'] = MULDE_D / 2 + KEIL_PODEST_RAND
    z_oben = g['kamm'] + 5.0
    g['napfraum'] = [(xn, ablage), (xn, z_oben), (xn + napfraum_r(z_oben, ablage), z_oben),
                     (xn + napfraum_r(ablage, ablage), ablage)]          # Halbschnitt, erste zwei Punkte auf der Achse
    g['napfraum_wand'] = min(math.hypot(x - xn, y) - napfraum_r(z, ablage) for x, y, z in kanten if z >= ablage)
    # Zuleitung: verlässt den Ring hinten bei y = KANAL_Y, geht im Nutboden durch einen senkrechten Schacht nach unten
    rm = (RUND_AUSSEN + RUND_INNEN) / 4
    uL = math.sqrt(max(0.0, rm ** 2 - KANAL_Y ** 2))
    xt, _, zt = welt(uL, KANAL_Y, -tief)
    g['leitung_uv'], g['leitung_x'] = (uL, KANAL_Y), xt
    g['leitung_loch'] = ((xt - LEITUNG_LOCH[0] / 2, xt + LEITUNG_LOCH[0] / 2),
                         (KANAL_Y - LEITUNG_LOCH[1] / 2, KANAL_Y + LEITUNG_LOCH[1] / 2))
    g['leitung_oben'] = zt + LEITUNG_LOCH[0] / 2 * sa / ca + 0.5      # bis knapp über den Nutboden
    g['austritt_z'] = welt(uL, KANAL_Y, -tief + RUND_DICKE / 2)[2]
    g['kanal_x'] = (xt - LEITUNG_LOCH[0] / 2, L + 1)
    # Kerbe vorn in der Vertiefung zum Heraushebeln des Deckels
    g['griff'] = (-va - 2.5, -va + 1.0, -GRIFF_B / 2, GRIFF_B / 2)
    return g


def tor(m, mitte_z=None):
    """Geometrie des Tors vor dem Napf (Rev. 25, SOCKEL = 'tor') in mm. Ohne Angabe gilt TOR_MITTE_Z, auch wenn SOCKEL
    einen anderen Sockel wählt (für Vergleiche in sim/teststation.py). Napf, Hinterkante und Taschen wie beim flachen
    Sockel (masse()). Das Tor steht in einer Ebene parallel zu yz: Vorderseite (Katze) bei x0, Rückseite bei x1, die
    Ringnut ist von vorn eingelassen, darüber (vorn) liegt der Antennendeckel_tor bündig."""
    zc = TOR_MITTE_Z if mitte_z is None else float(mitte_z)
    ri = max(1.0, RUND_INNEN / 2 - RUND_SPIEL_INNEN)       # Ringnut wie beim runden Sockel (Rev. 18)
    ra = RUND_AUSSEN / 2 + RUND_SPIEL_AUSSEN
    vi, va = ri - ANT_DECKEL_RAND, ra + ANT_DECKEL_RAND    # Vertiefung des Deckels, innen zugleich die Öffnung
    tief = ANT_DECKEL_D + RUND_DICKE + NUT_LUFT            # Nutboden hinter der Vorderseite
    d = tief + TOR_DECKE
    x1 = m['xb'] - NAPF_OBEN_D / 2 - TOR_LUFT_NAPF
    x0 = x1 - d
    halb = GANG_B / 2 - TOR_LUFT_WAND
    h = SOCKEL_H
    g = dict(zc=zc, ri=ri, ra=ra, vi=vi, va=va, tief=tief, d=d, x0=x0, x1=x1, halb=halb, h=h, x_vorn=x0,
             oben=zc + va + TOR_RAND, napf_boden=m['mulde_boden'], oeffnung=(zc - vi, zc + vi))
    g['nut_x'] = (x0 + ANT_DECKEL_D, x0 + tief)
    # Die Antenne liegt am Deckel und unten in der Nut auf (senkrecht hängt sie nach unten)
    g['antenne_x'] = (x0 + ANT_DECKEL_D, x0 + ANT_DECKEL_D + RUND_DICKE)
    g['antenne_zc'] = zc - (ra - RUND_AUSSEN / 2)
    g['antenne_mitte'] = (x0 + ANT_DECKEL_D + RUND_DICKE / 2, 0.0, g['antenne_zc'])
    # Zuleitung: verlässt den Ring unten rechts bei y = KANAL_Y, senkrecht nach unten im Kanal in der Vorderseite (bis zum
    # Nutboden tief), unten unter dem Sockel zur Box
    yk = abs(KANAL_Y)
    rm = (RUND_AUSSEN + RUND_INNEN) / 4
    g['austritt_z'] = g['antenne_zc'] - math.sqrt(max(0.0, rm ** 2 - yk ** 2))
    g['leitung_x'] = sum(g['nut_x']) / 2
    g['kanal_senkrecht'] = (g['nut_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2),
                            (-1.0, zc - math.sqrt(max(0.0, (ra - 1.0) ** 2 - yk ** 2))))
    g['kanal_x'] = (g['nut_x'][0], m['L'] + 1)
    # Zunge des Deckels über dem senkrechten Kanal bis zum Boden, Kerbe links zum Heraushebeln
    zy0, zy1 = KANAL_Y - KANAL_B / 2 - ANT_DECKEL_RAND, KANAL_Y + KANAL_B / 2 + ANT_DECKEL_RAND
    yz = max(abs(zy0), abs(zy1))
    g['zunge'] = ((zy0, zy1), (-1.0, zc - math.sqrt(max(0.0, (va - 1.0) ** 2 - yz ** 2))))
    g['griff'] = ((va - 1.0, va + GRIFF_L), (zc - GRIFF_B / 2, zc + GRIFF_B / 2))
    # Knotenbleche an den Seiten (y von, bis je Seite), Profil im Schnitt (x, z)
    sb, sl, sh = TOR_STUETZE
    g['stuetzen_y'] = [tuple(sorted((vz * (halb - sb), vz * halb))) for vz in (1, -1)]
    # beginnt 3 mm im Tor und 2 mm im Sockel, so füllt es die Rundungen an deren Kanten
    g['stuetze_profil'] = [(x1 - 3.0, h - 2.0), (x1 + sl, h - 2.0), (x1 + sl, h), (x1, h + sh), (x1 - 3.0, h + sh)]
    return g


def tor_rippen(g):
    """Mittelpunkte (y, z) der Klemmrippen am Außenrand des Antennendeckel_tor: gleichmäßig verteilt und so gedreht,
    dass keine an der Zunge (unten rechts) oder an der Kerbe (links) sitzt."""
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    r = g['va'] - k
    zunge = math.degrees(math.atan2(-math.sqrt(max(0.0, g['va'] ** 2 - KANAL_Y ** 2)), KANAL_Y))
    schritt = 360.0 / RUND_RIPPEN
    abstand = lambda w, s: abs((w - s + 180.0) % 360.0 - 180.0)
    start = max((i * 0.5 for i in range(int(schritt * 2))),
                key=lambda p: min(abstand(p + schritt * j, s) for j in range(RUND_RIPPEN) for s in (zunge, 0.0)))
    return [(r * math.cos(math.radians(start + schritt * j)), g['zc'] + r * math.sin(math.radians(start + schritt * j)))
            for j in range(RUND_RIPPEN)]


def _pruefen_tor(m, zeilen, fehler):
    """Sockel_tor und Antennendeckel_tor (SOCKEL = 'tor')."""
    L, xb = m['L'], m['xb']
    g = tor(m)
    zc, x0, x1, halb = g['zc'], g['x0'], g['x1'], g['halb']
    u0, u1 = g['oeffnung']
    zeilen.append('Sockel_tor: Tor {:.0f} x {:.0f} mm, {:.0f} mm dick, {:.1f} mm vor dem oberen Napfrand, mit flachem Sockel '
                  '{:.0f} x {:.0f} x {:.1f} mm (ein Teil), Napfmulde Ø {:.0f} mm, Napfboden {:.1f} mm über dem Boden'.format(
                      2 * halb, g['oben'], g['d'], TOR_LUFT_NAPF, L - x0, 2 * halb, g['h'], MULDE_D, g['napf_boden']))
    zeilen.append('Öffnung für den Kopf Ø {:.0f} mm, von {:.0f} bis {:.0f} mm über dem Boden (Napfrand {:.1f} mm). Runde '
                  'Antenne Ø {:.0f} senkrecht, liegt unten in der Nut auf: Mitte {:.1f} mm über dem Boden, {:.1f} mm vor der '
                  'Napfmitte'.format(2 * g['vi'], u0, u1, m['napf_rand'], RUND_AUSSEN, g['antenne_zc'],
                                     xb - g['antenne_mitte'][0]))
    zeilen.append('Ringnut Ø {:.0f}–{:.0f} mm von vorn, {:.1f} mm tief, dahinter {:.1f} mm. Antennendeckel_tor: Ring Ø {:.0f} / '
                  '{:.0f} x {:.1f} mm mit Zunge über dem Kanal bis zum Boden, {} Klemmrippen, Kerbe links. Knotenbleche je '
                  '{:.0f} mm breit, {:.0f} lang, {:.0f} hoch'.format(2 * g['ri'], 2 * g['ra'], g['tief'] - ANT_DECKEL_D,
                                                                  TOR_DECKE, 2 * g['va'], 2 * g['vi'], ANT_DECKEL_D,
                                                                  RUND_RIPPEN, *TOR_STUETZE))
    if g['oben'] > WAND_H:
        zeilen.append('Das Tor ragt {:.0f} mm über die Seitenwände ({:.0f} mm)'.format(g['oben'] - WAND_H, WAND_H))
    if TOR_DECKE < DECKE_MIN - 1e-6:
        fehler.append('Hinter der Ringnut zu wenig Material (TOR_DECKE)')
    if TOR_RAND < 3.0:
        fehler.append('Tor oben über der Vertiefung des Deckels zu dünn (TOR_RAND)')
    if halb - g['va'] < GRIFF_L + 3.0:
        fehler.append('Kerbe des Antennendeckels zu dicht an der Seite des Tors')
    if zc - g['va'] < 3.0:
        fehler.append('Vertiefung des Deckels zu dicht am Boden (TOR_MITTE_Z zu klein)')
    if u0 < g['h'] + 10.0:
        fehler.append('Öffnung zu tief, unten bleibt kein Tor über dem Sockel')
    if g['vi'] < 50:
        fehler.append('Öffnung für den Kopf unter Ø 100 mm')
    if TOR_LUFT_NAPF < 2.0:
        fehler.append('Tor zu dicht am Napf')
    if halb > m['gang_y'] - 0.5:
        fehler.append('Tor zu breit für den Gang zwischen den Seitenwänden')
    # Knotenbleche neben dem Napf, nicht an Mulde und Taschen
    if halb - TOR_STUETZE[0] < NAPF_OBEN_D / 2 + 10:
        fehler.append('Knotenbleche zu dicht am Napf')
    if TOR_STUETZE[1] > L - x1 - 5:
        fehler.append('Knotenbleche länger als der Sockel')
    # Sockel: Mulde, Kanal und Taschen wie beim flachen Sockel
    if xb - MULDE_D / 2 - x1 < 5:
        fehler.append('Napfmulde zu dicht am Tor')
    if g['napf_boden'] - KANAL_T_RING < DECKE_MIN - 1e-6:
        fehler.append('Über dem Kanal der Zuleitung unter der Mulde zu wenig Material')
    if g['kanal_senkrecht'][2][1] < zc - g['ra'] + 0.5:
        fehler.append('Senkrechter Kanal erreicht die Ringnut nicht')
    kanal = (g['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _rechteck_abstand(tasche, kanal) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal')
        if _kreis_rechteck_abstand(xb, 0.0, MULDE_D / 2, tasche) < 2:
            fehler.append('Tasche für die Lasche schneidet die Napfmulde')
    if m['tasche_d'] > g['h'] - 2.5:
        fehler.append('Tasche zu tief für den Sockel')
    for y, z in tor_rippen(g):
        (gy0, gy1), (gz0, gz1) = g['griff']
        (zy0, zy1), (zz0, zz1) = g['zunge']
        if _rechteck_abstand(((y, y), (z, z)), ((zy0, zy1), (zz0, zz1))) < 3 or \
                _rechteck_abstand(((y, y), (z, z)), ((gy0, gy1), (gz0, gz1))) < 3:
            fehler.append('Klemmrippe des Antennendeckels an Zunge oder Kerbe')
    # VL53L0X: schaut durch die Öffnung über den Napf zur Katze
    if MIT_VL53L0X:
        t = math.tan(math.radians(SENSOR_FOV / 2))
        r = t * (m['sensor_x'] - x0) + SENSOR_CHIP_H / 2
        durch = [z for z in m['sensor_mitten'] if u0 + r + 2 <= z <= u1 - r - 2]
        zeilen.append('VL53L0X schaut durch die Öffnung des Tors bei Sensormitte {} mm'.format(
            ' / '.join('{:.0f}'.format(z) for z in durch) if durch else '–'))
        if not any(sicht_frei(m, z) >= SICHT_LUFT for z in durch):
            fehler.append('VL53L0X sieht bei keiner Höhe frei über den Napf durch die Öffnung des Tors')


def _pruefen_keil(m, zeilen, fehler):
    """Sockel_keil und Antennendeckel_keil (SOCKEL = 'keil', Rev. 24: Napf im Ring)."""
    L = m['L']
    g = keil(m)
    if g['ablage'] is None:
        fehler.append('Keil: Für {:.0f}° und {:.0f} mm Napfversatz findet sich keine Ablage für den Napf (KEIL_NAPF_VERSATZ '
                      'ändern)'.format(g['grad'], g['versatz']))
        return
    ca, sa = g['s']
    xn, H = g['napf_x'], g['ablage']
    xa, _, za = g['antenne_mitte']
    rand = g['napf_boden'] + NAPF_H
    zeilen.append('Sockel_keil {:.0f} x {:.0f} mm, Keil {:.0f}° von vorn bis an die Box, Kamm {:.0f} mm hoch an der Hinterkante'.format(
        L - g['x_vorn'], 2 * g['breite'], g['grad'], g['kamm']))
    zeilen.append('Runde Antenne Ø {:.0f} mm versteckt im Keil, Mitte {:.0f} mm über dem Boden. Ringnut Ø {:.0f}-{:.0f} mm, {:.1f} mm '
                  'tief unter dem Deckel, darunter vorn {:.1f} mm'.format(RUND_AUSSEN, za, 2 * g['ri'], 2 * g['ra'],
                                                                          RUND_DICKE + NUT_LUFT, KEIL_BODEN))
    zeilen.append('Napf mitten im Ring, {:.0f} mm vor der Ringmitte (KEIL_NAPF_VERSATZ{}), auf einer Ablage {:.1f} mm über dem Boden '
                  '(Ø {:.0f}, Mulde Ø {:.0f} x {:.0f}): Napfboden {:.1f} mm, Napfrand {:.1f} mm. Die Ringmitte liegt {:.0f} mm über dem '
                  'Napfboden'.format(g['versatz'], ', automatisch' if KEIL_NAPF_VERSATZ is None else '', H,
                                     2 * g['podest_r'], MULDE_D, MULDE_T, g['napf_boden'], rand,
                                     za - g['napf_boden']))
    zeilen.append('Napfraum um den Napf ({:.0f} mm Luft, Kegel wie der Napf), nach oben offen: Der Napf lässt sich herausheben. '
                  'Zur Vertiefung des Deckels und zur Ringnut mindestens {:.1f} mm'.format(KEIL_NAPF_LUFT, g['napfraum_wand']))
    zeilen.append('Antennendeckel_keil: Ring Ø {:.0f} / {:.0f} x {:.1f} mm, {} Klemmrippen, bündig in der Schräge, Kerbe vorn zum '
                  'Heraushebeln'.format(2 * g['va'], 2 * g['vi'], ANT_DECKEL_D, RUND_RIPPEN))
    if g['napfraum_wand'] < KEIL_WAND - 1e-6:
        fehler.append('Napfraum zu dicht an Vertiefung oder Ringnut')
    if g['z_vorn'] < KEIL_VORN_MIN - 1e-6:
        fehler.append('Keil vorn zu dünn')
    if xn - g['podest_r'] < g['x_vorn'] + 2:
        fehler.append('Ablage des Napfs ragt vorn aus dem Keil')
    if (L + BOX_LUFT) - (xn + NAPF_OBEN_D / 2) < NAPF_LUFT_BOX - 1e-6:
        fehler.append('Napf stößt oben an die Box')
    x_rand = xn - NAPF_OBEN_D / 2
    if x_rand >= g['x_vorn']:
        zeilen.append('Unter dem vorderen Napfrand ist die Schräge {:.0f} mm hoch, der Napfrand {:.0f} mm: Die Katze frisst von '
                      'vorn über die Schräge in den Napf'.format(g['schraege'](x_rand), rand))
    else:
        zeilen.append('Der Napfrand ({:.0f} mm hoch) steht vorn {:.0f} mm über den Keil hinaus'.format(rand, g['x_vorn'] - x_rand))
    # Schacht der Zuleitung: im Keil, mit Wand zur Rückseite und zum Napfraum, unter dem Deckel
    (lx0, lx1), (ly0, ly1) = g['leitung_loch']
    if g['x_r'] - lx1 < 2.0:
        fehler.append('Schacht der Zuleitung zu dicht an der Rückseite des Keils')
    if g['schraege'](lx1) - ANT_DECKEL_D * ca - g['leitung_oben'] < 0.5:
        fehler.append('Schacht der Zuleitung reicht bis in die Vertiefung des Deckels')
    # Napfraum: Radius wächst mit der Höhe, der Schacht endet bei leitung_oben
    (_, za_), (_, zo_), (ro_, _), (ru_, _) = g['napfraum']
    r_schacht = (ru_ - xn) + (ro_ - ru_) * max(0.0, g['leitung_oben'] - za_) / (zo_ - za_)
    if _rechteck_abstand(((xn, xn), (0.0, 0.0)), ((lx0, lx1), (ly0, ly1))) < r_schacht + 2.0:
        fehler.append('Schacht der Zuleitung zu dicht am Napfraum')
    if g['napf_boden'] - KANAL_T_RING < DECKE_MIN - 1e-6 and g['kanal_x'][0] < xn + g['podest_r']:
        fehler.append('Kanal der Zuleitung zu dicht unter der Mulde')
    for x, y in ring_rippen(g):
        if _rechteck_abstand(((x, x), (y, y)), (g['griff'][:2], g['griff'][2:])) < 3:
            fehler.append('Klemmrippe des Antennendeckel_keil an der Kerbe')
    if g['breite'] - g['va'] < 3:
        fehler.append('Vertiefung des Deckels zu dicht an der Seite des Keils')
    # Taschen für die Laschen: nicht am Kanal oder am Schacht
    kanal = (g['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _rechteck_abstand(tasche, kanal) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal der Zuleitung')
    # Seitenwände: von vorn bis zur Box, der ganze Keil liegt zwischen ihnen
    luft = m['gang_y'] - g['breite']
    zeilen.append('Sockel {:.0f} mm breit (Box {:.0f} mm), zu den Seitenwänden je {:.1f} mm. Die Seitenwände reichen vom vorderen '
                  'Ende des Keils bis zur Box, Keil und Napf liegen dazwischen'.format(2 * g['breite'], SOCKEL_B, luft))
    if luft < 3:
        fehler.append('Sockel_keil zu breit für den Gang zwischen den Seitenwänden')
    if m['wand_x'][0] > g['x_vorn'] + 1e-6:
        fehler.append('Seitenwände beginnen hinter dem vorderen Ende des Keils')
    if MIT_VL53L0X:
        fehler.append('Mit dem Keil bis an die Box sieht der VL53L0X nur den Kamm: MIT_VL53L0X = False')


def seite(m, versatz=None, mitte_z=None):
    """97er-Antenne in der linken Seitenwand (Rev. 26). Maße in mm wie im Modell. Die Wand liegt zwischen y = gang_y
    (Gang) und y_aussen. Von außen eingelassen: Vertiefung des Deckels (ANT_DECKEL_D), darunter Nut, Sammelkanal und Kanal
    (so tief wie beim flachen Sockel) und die Tasche des Lesemoduls im Füllstück. Rechtecke als ((x0, x1), (z0, z1)).
    Ohne Angabe gelten SEITE_VERSATZ und SEITE_MITTE_Z."""
    v = SEITE_VERSATZ if versatz is None else versatz
    zc = SEITE_MITTE_Z if mitte_z is None else mitte_z
    xc = m['xb'] - v
    gy = m['gang_y']
    na, ni, r = m['nut_a'], m['nut_i'], ANT_DECKEL_RAND
    g = dict(art='97', versatz=v, xc=xc, zc=zc, y_aussen=gy + WAND_D, wand_d=WAND_D, wand_h=WAND_H)
    g['y_vertiefung'] = g['y_aussen'] - ANT_DECKEL_D            # Boden der Vertiefung = Innenseite des Deckels
    g['y_nut'] = g['y_vertiefung'] - m['nut_t']                 # Grund der Nut, dahinter die Wand zum Gang
    g['haut'] = g['y_nut'] - gy
    g['nut_aussen'] = ((xc - na / 2, xc + na / 2), (zc - na / 2, zc + na / 2))
    g['nut_innen'] = ((xc - ni / 2, xc + ni / 2), (zc - ni / 2, zc + ni / 2))
    # Die Spule hängt unten in der Nut und liegt am Deckel an (so liegt sie im Betrieb, wie beim flachen Sockel)
    g['antenne_xc'], g['antenne_zc'] = xc, zc - NUT_SPIEL
    g['antenne_y'] = (g['y_vertiefung'] - SPULE_DICKE, g['y_vertiefung'])
    g['antenne_mitte'] = (xc, sum(g['antenne_y']) / 2, g['antenne_zc'])
    # Sammelkanal hinter der unteren Hälfte der hinteren Kante, Kanal unten waagerecht zur Tasche
    g['sammel'] = ((xc + na / 2 - 1.0, xc + na / 2 + SAMMEL_B), (zc - na / 2, zc))
    bx0 = m['box_x'][0]
    ml, mb, md = MODUL
    lu = SEITE_TASCHE_LUFT
    g['tasche'] = ((bx0 + SEITE_TASCHE_X, bx0 + SEITE_TASCHE_X + ml + 2 * lu),
                   (SEITE_TASCHE_Z, SEITE_TASCHE_Z + mb + 2 * lu))
    g['tasche_y'] = (g['y_vertiefung'] - md - lu, g['y_vertiefung'])
    g['kanal'] = ((g['sammel'][0][0], g['tasche'][0][0] + 1.0), (zc - na / 2, zc - na / 2 + KANAL_B))
    # Vertiefung des Deckels: Rahmen um die Nut, Stücke über Sammelkanal, Kanal und Tasche, hinten eine Kerbe zum Heraushebeln
    (tx0, tx1), (tz0, tz1) = g['tasche']
    (kx0, kx1), (kz0, kz1) = g['kanal']
    (sx0, sx1), (sz0, sz1) = g['sammel']
    g['v_rahmen_aussen'] = ((xc - na / 2 - r, xc + na / 2 + r), (zc - na / 2 - r, zc + na / 2 + r))
    g['v_rahmen_innen'] = ((xc - ni / 2 + r, xc + ni / 2 - r), (zc - ni / 2 + r, zc + ni / 2 - r))
    g['v_r'] = (m['nut_r_a'] + r, max(0.5, m['nut_r_i'] - r))
    # das Stück über dem Sammelkanal beginnt in der Mitte der hinteren unteren Rundung, so bleibt keine Stufe am Rahmen
    g['v_stuecke'] = [((g['v_rahmen_aussen'][0][1] - g['v_r'][0], sx1 + r), (sz0 - r, sz1 + r)),   # über dem Sammelkanal
                      ((sx1, tx0), (kz0 - r, kz1 + r)),             # über dem Kanal
                      ((tx0 - r, tx1 + r), (tz0 - r, tz1 + r))]     # über der Tasche
    zk = (tz0 + tz1) / 2
    g['v_griff'] = ((tx1 + r - 1.0, tx1 + r + GRIFF_L), (zk - GRIFF_B / 2, zk + GRIFF_B / 2))
    g['v_x'] = (g['v_rahmen_aussen'][0][0], g['v_griff'][0][1])
    g['v_z'] = (min(g['v_rahmen_aussen'][1][0], tz0 - r), g['v_rahmen_aussen'][1][1])
    # Wand vorn so lang, dass SEITE_RAND vor der Vertiefung bleibt, hinten wie die rechte Wand
    g['wand_x'] = (min(m['wand_x'][0], g['v_x'][0] - SEITE_RAND), m['wand_x'][1])
    # Loch für Versorgung und TXD: vom Boden der Tasche durch das Füllstück und die Seitenwand der Box
    kx, kz, kd = SEITE_KABEL
    g['kabel'] = (bx0 + kx, kz, kd)
    g['modul'] = ((tx0 + lu, tx0 + lu + ml), (g['tasche_y'][0], g['tasche_y'][0] + md), (tz0 + lu, tz0 + lu + mb))
    # Zuleitung ab der hinteren unteren Ecke der Spule durch den Kanal in die Tasche bis zu den Anschlüssen im Modul
    g['zuleitung'] = (tx0 + lu) - (xc + SPULE_AUSSEN / 2) + ZULEITUNG_ZUGABE
    return g


def seite_rippen(g):
    """Mittelpunkte (x, z) der Klemmrippen am Rand des Antennendeckel_seite, k innerhalb der Vertiefung."""
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    (ax0, ax1), (az0, az1) = g['v_rahmen_aussen']
    (tx0, tx1), (tz0, tz1) = g['v_stuecke'][2]
    xc, zc = g['xc'], g['zc']
    zg0, zg1 = g['v_griff'][1]
    return ([(ax0 + k, zc - 25), (ax0 + k, zc + 25), (xc - 30, az1 - k), (xc + 30, az1 - k), (xc - 30, az0 + k),
             (xc + 30, az0 + k)] + [(x, tz1 - k) for x in (tx0 + 8, tx1 - 8)] +
            [(x, tz0 + k) for x in (tx0 + 8, tx1 - 8)] + [(tx1 - k, (tz0 + zg0) / 2), (tx1 - k, (zg1 + tz1) / 2)])


def _pruefen_seite(m, zeilen, fehler):
    """97er-Antenne in der linken Seitenwand (Rev. 26)."""
    g = seite(m)
    x0, x1 = g['wand_x']
    (vx0, vx1), (vz0, vz1) = g['v_x'], g['v_z']
    (tx0, tx1), (tz0, tz1) = g['tasche']
    kx, kz, kd = g['kabel']
    zeilen.append('97er-Antenne in der linken Seitenwand (SEITE_ANTENNE = \'97\'): Seitenwand_links_antenne {:.0f} x {:.0f} mm, beginnt {:.0f} mm '
                  'weiter vorn als die rechte Wand. 97er senkrecht, Mitte {:.0f} mm vor der Napfmitte und {:.1f} mm über dem '
                  'Boden (liegt unten in der Nut auf), vordere Kante {:.0f} mm vor dem oberen Napfrand. Nut von außen, zum Gang '
                  'bleiben {:.1f} mm Wand'.format(x1 - x0, WAND_H, m['wand_x'][0] - x0, g['versatz'], g['antenne_zc'],
                                                  m['napf_rand_x'][0] - (g['xc'] - SPULE_AUSSEN / 2), g['haut']))
    zeilen.append('Lesemodul ZC-134 hochkant in einer Tasche im Füllstück ({:.0f} x {:.0f} mm, {:.0f} mm tief, {:.0f}-{:.0f} mm über '
                  'dem Boden). Versorgung und TXD durch ein Loch Ø {:.0f} im Füllstück und in der Seitenwand der Box ({:.0f} mm '
                  'hinter ihrer Vorderkante, {:.0f} mm hoch). Antennendeckel_seite {:.0f} x {:.0f} x {:.1f} mm mit {} '
                  'Klemmrippen'.format(tx1 - tx0, tz1 - tz0, g['tasche_y'][1] - g['tasche_y'][0], tz0, tz1, kd, SEITE_KABEL[0],
                                       kz, vx1 - vx0 - GRIFF_L, vz1 - vz0, ANT_DECKEL_D, len(seite_rippen(g))))
    if g['zuleitung'] > ANTENNE_ZULEITUNG:
        zeilen.append('ACHTUNG Zuleitung der 97er: {:.0f} mm vorhanden, ab der hinteren unteren Ecke der Spule bis ins Modul nötig '
                      'ca. {:.0f} mm, dazu der Weg vom Ausgang bis zu dieser Ecke. Um ca. {:.0f} mm verlängern, verdrillt '
                      '(docs/12).'.format(ANTENNE_ZULEITUNG, g['zuleitung'],
                                          math.ceil((g['zuleitung'] - ANTENNE_ZULEITUNG) / 10) * 10))
    else:
        zeilen.append('Zuleitung der 97er: ab der hinteren unteren Ecke der Spule durch den Kanal bis ins Modul ca. {:.0f} mm, dazu '
                      'der Weg vom Ausgang der Zuleitung bis zu dieser Ecke (Spule so drehen, dass er kurz ist). Vorhanden '
                      '{:.0f} mm, es bleiben {:.0f} mm'.format(g['zuleitung'], ANTENNE_ZULEITUNG,
                                                              ANTENNE_ZULEITUNG - g['zuleitung']))
    if g['haut'] < DECKE_MIN - 1e-6:
        fehler.append('Seitenwand: zwischen Nut und Gang bleiben nur {:.1f} mm'.format(g['haut']))
    if WAND_H - vz1 < SEITE_RAND - 1e-6:
        fehler.append('Seitenwand: Vertiefung des Deckels reicht zu nah an die Oberkante (SEITE_MITTE_Z)')
    if vz0 < 3.0:
        fehler.append('Seitenwand: Vertiefung des Deckels reicht zu nah an den Boden')
    # obere vordere Ecke der Wand (Radius WAND_ECKE_R) gegen die Ecke der Vertiefung (Radius v_r)
    ra = g['v_r'][0]
    (ax0, _), (_, az1) = g['v_rahmen_aussen']
    ex, ez = x0 + WAND_ECKE_R, WAND_H - WAND_ECKE_R
    vx, vz = ax0 + ra, az1 - ra
    if vx < ex and vz > ez:
        rest = WAND_ECKE_R - (math.hypot(vx - ex, vz - ez) + ra)
        if rest < 3.0:
            fehler.append('Seitenwand: an der oberen vorderen Ecke bleiben neben der Vertiefung nur {:.1f} mm'.format(rest))
    # Tasche und Kerbe im Füllstück, nicht an den Schwalbenschwanznuten
    bx0 = m['box_x'][0]
    nut_y = SOCKEL_B / 2 + SCHWALBE[2] + SCHWALBE_SPIEL + 0.1
    if tx0 < bx0 + 2.0 or vx1 > x1 - 3.0 or tz1 > BOX_H - 5.0:
        fehler.append('Seitenwand: Tasche des Lesemoduls oder Kerbe liegt nicht ganz im Füllstück')
    if g['tasche_y'][0] - nut_y < 3.0:
        fehler.append('Seitenwand: Tasche zu tief, sie trifft die Schwalbenschwanznuten')
    if not (tz0 + 1 < g['kanal'][1][0] and g['kanal'][1][1] < tz1 - 1):
        fehler.append('Seitenwand: Kanal der Zuleitung trifft die Tasche nicht')
    if g['sammel'][0][1] + ANT_DECKEL_RAND > tx0 - ANT_DECKEL_RAND:
        fehler.append('Seitenwand: Spule zu weit hinten, Sammelkanal und Tasche treffen sich')
    _pruefen_kabelloch(m, g, fehler)


def _pruefen_kabelloch(m, g, fehler):
    """Loch für Versorgung und TXD der Seitenantenne (Rev. 26/27): in der Tasche, nicht an den Schwalbenschwänzen, in der
    Box frei von Elektronik und Domen."""
    (tx0, tx1), (tz0, tz1) = g['tasche']
    kx, kz, kd = g['kabel']
    if not (tx0 + kd / 2 + 1 < kx < tx1 - kd / 2 - 1 and tz0 + kd / 2 + 1 < kz < tz1 - kd / 2 - 1):
        fehler.append('Seitenwand: Loch für die Leitung liegt nicht in der Tasche (SEITE_KABEL)')
    for xs in m['schwalbe_x']:
        if abs(kx - xs) < SCHWALBE[1] / 2 + SCHWALBE_SPIEL + kd / 2 + 1.0:
            fehler.append('Seitenwand: Loch für die Leitung trifft einen Schwalbenschwanz der Box (SEITE_KABEL)')
    loch = ((kx - kd / 2, kx + kd / 2), (m['innen_y'] - 5.0, SOCKEL_B / 2), (kz - kd / 2, kz + kd / 2))
    for name, qx, qy, qz in elektronik_quader(m):
        if _quader_abstand(loch, (qx, qy, qz)) < 1.0:
            fehler.append('Loch für die Leitung der Seitenantenne liegt in der Box an {}'.format(name))
    for r in einsatz_dome(m)['raum']:
        if _quader_abstand(loch, r) < 1.0:
            fehler.append('Loch für die Leitung der Seitenantenne trifft einen Dom der Box')
    if kz - kd / 2 < BOX_BODEN + 2:
        fehler.append('Loch für die Leitung der Seitenantenne zu tief')


def seite_art():
    """Welche Antenne in der linken Seitenwand steckt: '97' (Rev. 26), 'rund' (Rev. 27) oder None. True gilt als '97'."""
    if SEITE_ANTENNE is True:
        return '97'
    if SEITE_ANTENNE in (None, False):
        return None
    if SEITE_ANTENNE in ('97', 'rund'):
        return SEITE_ANTENNE
    raise ValueError("SEITE_ANTENNE muss '97', 'rund' oder None sein, nicht {!r}".format(SEITE_ANTENNE))


def seite_wand(m):
    """Maße der linken Wand mit Antenne, die SEITE_ANTENNE wählt (seite() oder seite_rund()), sonst None."""
    art = seite_art()
    return seite(m) if art == '97' else seite_rund(m) if art == 'rund' else None


def seite_rund(m, versatz=None, mitte_z=None):
    """Runde Antenne Ø 130 in einer zweiten linken Seitenwand zum Tauschen (Rev. 27). Maße in mm wie seite(), dieselben
    Schlüssel, wo es sie dort gibt. Die Wand liegt zwischen y = gang_y (Gang) und y_aussen, sie ist SEITE_RUND_WAND_D dick.
    Von außen eingelassen: Vertiefung des Deckels (Ring mit Stücken über Kanal und Tasche), darunter die Ringnut wie beim
    runden Sockel, der Kanal der Zuleitung (so tief wie die Nut) und die Tasche des FK-134H im Füllstück. Rechtecke als
    ((x0, x1), (z0, z1)). Ohne Angabe gelten SEITE_RUND_VERSATZ und SEITE_RUND_MITTE_Z."""
    v = SEITE_RUND_VERSATZ if versatz is None else versatz
    zc = SEITE_RUND_MITTE_Z if mitte_z is None else mitte_z
    xc = m['xb'] - v
    gy = m['gang_y']
    r = ANT_DECKEL_RAND
    ra = RUND_AUSSEN / 2 + RUND_SPIEL_AUSSEN                 # Ringnut wie beim runden Sockel (Rev. 18)
    ri = max(1.0, RUND_INNEN / 2 - RUND_SPIEL_INNEN)
    va, vi = ra + r, max(1.0, ri - r)                        # Vertiefung des Deckels (Ring)
    g = dict(art='rund', versatz=v, xc=xc, zc=zc, ra=ra, ri=ri, va=va, vi=vi, wand_d=SEITE_RUND_WAND_D,
             y_aussen=gy + SEITE_RUND_WAND_D, nut_t=RUND_DICKE + NUT_LUFT)
    g['y_vertiefung'] = g['y_aussen'] - ANT_DECKEL_D         # Boden der Vertiefung = Innenseite des Deckels
    g['y_nut'] = g['y_vertiefung'] - g['nut_t']              # Grund der Nut, dahinter die Wand zum Gang
    g['haut'] = g['y_nut'] - gy
    # Die Antenne hängt unten in der Nut und liegt am Deckel an
    g['antenne_xc'], g['antenne_zc'] = xc, zc - (ra - RUND_AUSSEN / 2)
    g['antenne_y'] = (g['y_vertiefung'] - RUND_DICKE, g['y_vertiefung'])
    g['antenne_mitte'] = (xc, sum(g['antenne_y']) / 2, g['antenne_zc'])
    # Tasche im Füllstück: oben liegt das FK-134H flach auf dem Boden der Tasche (Bauteile zum Deckel), darunter
    # Platz für C1, Trimmer und Elko und das Loch zur Box
    bx0 = m['box_x'][0]
    ml, mb, md = MODUL_RUND
    lu = SEITE_TASCHE_LUFT
    tz0, tz1 = SEITE_RUND_TASCHE_Z
    tx0 = bx0 + SEITE_TASCHE_X
    tx1 = tx0 + ml + 2 * lu
    g['tasche'] = ((tx0, tx1), (tz0, tz1))
    g['tasche_y'] = (g['y_vertiefung'] - SEITE_RUND_TASCHE_T, g['y_vertiefung'])
    g['modul'] = ((tx0 + lu, tx0 + lu + ml), (g['tasche_y'][0], g['tasche_y'][0] + md), (tz1 - lu - mb, tz1 - lu))
    # Kanal der Zuleitung waagerecht vom Ring (hinten unten) in die Tasche. Er beginnt 1 mm innerhalb des Außenrands
    # der Nut, mit seiner ganzen Breite
    kz0, kz1 = SEITE_RUND_KANAL_Z - KANAL_B / 2, SEITE_RUND_KANAL_Z + KANAL_B / 2
    dz = max(abs(kz0 - zc), abs(kz1 - zc))
    g['kanal'] = ((xc + math.sqrt(max(0.0, (ra - 1.0) ** 2 - dz ** 2)), tx0 + 1.0), (kz0, kz1))
    rm = (RUND_AUSSEN + RUND_INNEN) / 4
    dza = SEITE_RUND_KANAL_Z - g['antenne_zc']
    g['ausgang_x'] = xc + math.sqrt(max(0.0, rm ** 2 - dza ** 2))   # dort verlässt die Zuleitung den Ring
    # Vertiefung des Deckels: Ring um die Nut, Stück über dem Kanal, Stück über der Tasche, hinten eine Kerbe
    dzv = max(abs(kz0 - r - zc), abs(kz1 + r - zc))
    g['v_kanal'] = ((xc + math.sqrt(max(0.0, (va - 1.0) ** 2 - dzv ** 2)), tx0), (kz0 - r, kz1 + r))
    g['v_tasche'] = ((tx0 - r, tx1 + r), (tz0 - r, tz1 + r))
    g['v_stuecke'] = [g['v_kanal'], g['v_tasche']]
    zk = (tz0 + tz1) / 2
    g['v_griff'] = ((tx1 + r - 1.0, tx1 + r + GRIFF_L), (zk - GRIFF_B / 2, zk + GRIFF_B / 2))
    g['v_x'] = (xc - va, g['v_griff'][0][1])
    g['v_z'] = (min(zc - va, tz0 - r), zc + va)
    # Wand so hoch und vorn so lang, dass SEITE_RAND um die Vertiefung bleibt, hinten wie die rechte Wand
    g['wand_h'] = max(WAND_H, math.ceil(zc + va + SEITE_RAND))
    g['wand_x'] = (min(m['wand_x'][0], xc - va - SEITE_RAND), m['wand_x'][1])
    kx, kz, kd = SEITE_KABEL
    g['kabel'] = (bx0 + kx, kz, kd)
    # Zuleitung ab dem Ausgang am Ring durch den Kanal in die Tasche bis zu den Anschlüssen im Modul
    g['zuleitung'] = (tx0 + lu) - g['ausgang_x'] + ZULEITUNG_ZUGABE
    return g


def _rippen_kreis(xc, zc, r, vermeiden, n):
    """n Punkte (x, z) gleichmäßig auf dem Kreis, so gedreht, dass sie möglichst weit von den Winkeln in vermeiden
    (Grad) liegen."""
    schritt = 360.0 / n
    abstand = lambda w, s: abs((w - s + 180.0) % 360.0 - 180.0)
    start = max((i * 0.5 for i in range(int(schritt * 2))),
                key=lambda p: min(abstand(p + schritt * j, s) for j in range(n) for s in vermeiden))
    return [(xc + r * math.cos(math.radians(start + schritt * j)), zc + r * math.sin(math.radians(start + schritt * j)))
            for j in range(n)]


def seite_rund_rippen(g):
    """Mittelpunkte (x, z) der Klemmrippen am Rand des Antennendeckel_seite_rund: RUND_RIPPEN am Ring (nicht am Stück über
    dem Kanal), dazu sechs am Stück über der Tasche wie bei der 97er."""
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    xc, zc, va = g['xc'], g['zc'], g['va']
    dz = SEITE_RUND_KANAL_Z - zc
    kanal = math.degrees(math.atan2(dz, math.sqrt(max(0.0, va ** 2 - dz ** 2))))
    (tx0, tx1), (tz0, tz1) = g['v_tasche']
    zg0, zg1 = g['v_griff'][1]
    return (_rippen_kreis(xc, zc, va - k, (kanal,), RUND_RIPPEN) +
            [(x, tz1 - k) for x in (tx0 + 8, tx1 - 8)] + [(x, tz0 + k) for x in (tx0 + 8, tx1 - 8)] +
            [(tx1 - k, (tz0 + zg0) / 2), (tx1 - k, (zg1 + tz1) / 2)])


def _pruefen_seite_rund(m, zeilen, fehler):
    """Runde Antenne in der zweiten linken Seitenwand (Rev. 27)."""
    g = seite_rund(m)
    x0, x1 = g['wand_x']
    h = g['wand_h']
    xc, zc, va = g['xc'], g['zc'], g['va']
    (vx0, vx1), (vz0, vz1) = g['v_x'], g['v_z']
    (tx0, tx1), (tz0, tz1) = g['tasche']
    (kx0, kx1), (kz0, kz1) = g['kanal']
    mx, my, mz = g['modul']
    kx, kz, kd = g['kabel']
    zeilen.append('Runde Antenne in der linken Seitenwand (SEITE_ANTENNE = \'rund\'): Seitenwand_links_rund {:.1f} x {:.0f} x '
                  '{:.0f} mm, beginnt {:.1f} mm weiter vorn als die rechte Wand ({:.1f} mm vor der Vorderkante von Sockel_flach), '
                  '{:.0f} mm höher. Antenne Ø {:.0f} senkrecht, Mitte {:.0f} mm vor der Napfmitte und {:.1f} mm über dem Boden '
                  '(liegt unten in der Nut auf), vordere Kante {:.0f} mm vor dem oberen Napfrand. Ringnut Ø {:.0f}–{:.0f} von '
                  'außen, zum Gang bleiben {:.1f} mm Wand'.format(
                      x1 - x0, h, g['wand_d'], m['wand_x'][0] - x0, -x0, h - WAND_H, RUND_AUSSEN, g['versatz'],
                      g['antenne_zc'], m['napf_rand_x'][0] - (xc - RUND_AUSSEN / 2), 2 * g['ri'], 2 * g['ra'], g['haut']))
    zeilen.append('FK-134H flach in einer Tasche im Füllstück ({:.0f} x {:.0f} mm, {:.0f} mm tief, {:.0f}-{:.0f} mm über dem '
                  'Boden), Modul oben ({:.1f}-{:.1f} mm), darunter {:.0f} mm für C1, Trimmer und Elko. Versorgung und TXD '
                  'durch das Loch Ø {:.0f} wie bei der 97er-Wand, die Box bleibt. Antennendeckel_seite_rund {:.0f} x {:.0f} x '
                  '{:.1f} mm mit {} Klemmrippen'.format(tx1 - tx0, tz1 - tz0, g['tasche_y'][1] - g['tasche_y'][0], tz0, tz1,
                                                       mz[0], mz[1], mz[0] - tz0, kd, vx1 - vx0 - GRIFF_L, vz1 - vz0,
                                                       ANT_DECKEL_D, len(seite_rund_rippen(g))))
    if g['zuleitung'] > RUND_ZULEITUNG:
        zeilen.append('ACHTUNG Zuleitung der runden Antenne: {:.0f} mm vorhanden, ab dem Ring bis ins Modul nötig ca. {:.0f} mm. '
                      'Um ca. {:.0f} mm verlängern, verdrillt (docs/12)'.format(
                          RUND_ZULEITUNG, g['zuleitung'], math.ceil((g['zuleitung'] - RUND_ZULEITUNG) / 10) * 10))
    else:
        zeilen.append('Zuleitung der runden Antenne: ab dem Ring (hinten unten am Kanal) bis ins Modul ca. {:.0f} mm, vorhanden '
                      '{:.0f} mm, es bleiben {:.0f} mm (liegen in der Nut neben dem Ring)'.format(
                          g['zuleitung'], RUND_ZULEITUNG, RUND_ZULEITUNG - g['zuleitung']))
    if g['haut'] < DECKE_MIN - 1e-6:
        fehler.append('Seitenwand_links_rund: zwischen Ringnut und Gang bleiben nur {:.1f} mm'.format(g['haut']))
    if vz0 < 3.0:
        fehler.append('Seitenwand_links_rund: Vertiefung des Deckels reicht zu nah an den Boden (SEITE_RUND_MITTE_Z)')
    if h > BAURAUM_MM - 6:
        fehler.append('Seitenwand_links_rund zu hoch für den A1 ({:.0f} mm)'.format(h))
    # obere vordere Ecke der Wand (Radius WAND_ECKE_R) gegen den Ring der Vertiefung
    ex, ez = x0 + WAND_ECKE_R, h - WAND_ECKE_R
    rest = min(math.hypot(ex + WAND_ECKE_R * math.cos(math.radians(w)) - xc,
                          ez + WAND_ECKE_R * math.sin(math.radians(w)) - zc) for w in range(90, 181, 2)) - va
    if rest < 3.0:
        fehler.append('Seitenwand_links_rund: an der oberen vorderen Ecke bleiben neben der Vertiefung nur {:.1f} mm'.format(rest))
    # Tasche im Füllstück, nicht an den Schwalbenschwanznuten, Platz unter dem Modul
    bx0 = m['box_x'][0]
    nut_y = SOCKEL_B / 2 + SCHWALBE[2] + SCHWALBE_SPIEL + 0.1
    if tx0 < bx0 + 2.0 or vx1 > x1 - 3.0 or g['v_tasche'][1][1] > BOX_H - 5.0:
        fehler.append('Seitenwand_links_rund: Tasche des Lesemoduls oder Kerbe liegt nicht ganz im Füllstück')
    if g['tasche_y'][0] - nut_y < 3.0:
        fehler.append('Seitenwand_links_rund: Tasche zu tief, sie trifft die Schwalbenschwanznuten')
    if mz[0] - tz0 < 12.0:
        fehler.append('Seitenwand_links_rund: unter dem Modul weniger als 12 mm für Kondensatoren und Elko')
    if kz + kd / 2 + 1.0 > mz[0]:
        fehler.append('Seitenwand_links_rund: Das Modul liegt über dem Loch für die Leitung (SEITE_RUND_TASCHE_Z)')
    # Kanal: in der Tasche, vom Außenrand der Nut, ohne den Steg innerhalb der Nut anzuschneiden
    if not (tz0 + 1 < kz0 and kz1 < tz1 - 1):
        fehler.append('Seitenwand_links_rund: Kanal der Zuleitung trifft die Tasche nicht (SEITE_RUND_KANAL_Z)')
    dz_nah = min(abs(kz0 - zc), abs(kz1 - zc))
    if dz_nah < g['ri'] and kx0 < xc + math.sqrt(g['ri'] ** 2 - dz_nah ** 2) + 1.0:
        fehler.append('Seitenwand_links_rund: Kanal schneidet in den Steg innerhalb der Ringnut (SEITE_RUND_KANAL_Z)')
    if kz0 - zc < -g['ra'] + 1.0 or kz1 - zc > g['ra'] - 1.0:
        fehler.append('Seitenwand_links_rund: Kanal erreicht die Ringnut nicht')
    if g['v_kanal'][0][1] - g['v_kanal'][0][0] < 3.0 or xc + va > tx0 - ANT_DECKEL_RAND - 3.0:
        fehler.append('Seitenwand_links_rund: Ring zu weit hinten, Vertiefung und Tasche treffen sich (SEITE_RUND_VERSATZ)')
    _pruefen_kabelloch(m, g, fehler)


def ring_zuleitung(m, g):
    """Nötige Länge der Zuleitung (mm) beim Ring um den Napf, beim Keil und beim Tor (g aus ring(), keil(), tor()): aus der
    Wicklung nach unten, durch den Kanal unter dem Sockel und den Durchlass bis in das Lesemodul (mit
    ZULEITUNG_ZUGABE)."""
    modul = [q for q in elektronik_quader(m) if q[0] == 'REF_Lesemodul'][0]
    return (g['austritt_z'] - KANAL_T_RING / 2) + (m['L'] - g['leitung_x']) + (modul[1][0] - m['L']) + ZULEITUNG_ZUGABE


def ring_rippen(g):
    """Mittelpunkte (u, v) der Klemmrippen am Außenrand des Antennendeckel_ring, gleichmäßig verteilt, keine an
    der Kerbe vorn (u < 0, v = 0)."""
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    r = g['va'] - k
    schritt = 2 * math.pi / RUND_RIPPEN
    return [(r * math.cos(math.pi + schritt * (j + 0.5)), r * math.sin(math.pi + schritt * (j + 0.5)))
            for j in range(RUND_RIPPEN)]


def sicht_frei(m, z_mitte):
    """Wie weit der untere Rand des Sichtfelds über dem Napfrand liegt (mm, kleinster Wert
    von vorderem und hinterem Rand). Negativ: der Sensor sieht den Napf."""
    t = math.tan(math.radians(SENSOR_FOV / 2))
    return min(z_mitte - SENSOR_CHIP_H / 2 - t * (m['sensor_x'] - xr) - m['napf_rand'] for xr in m['napf_rand_x'])


def schwalbe_leiste(xm, seite):
    """Schwalbenschwanz-Leiste an der Boxseite (seite +1 links, -1 rechts), Polygon in xy."""
    b1, b2, t = SCHWALBE
    y0, y1 = SOCKEL_B / 2 - 0.2, SOCKEL_B / 2 + t        # 0,2 mm in die Boxwand hinein
    hb = lambda y: b1 / 2 + (y - SOCKEL_B / 2) * (b2 - b1) / 2 / t
    return [(xm - hb(y0), seite * y0), (xm + hb(y0), seite * y0), (xm + hb(y1), seite * y1), (xm - hb(y1), seite * y1)]


def schwalbe_nut(xm, seite):
    """Nut im Füllstück der Wand: die Leiste mit SCHWALBE_SPIEL je Flanke, zur Box hin offen."""
    b1, b2, t = SCHWALBE
    steig = (b2 - b1) / 2 / t
    zu = SCHWALBE_SPIEL / math.cos(math.atan(steig))     # Spiel senkrecht zur Flanke
    hb = lambda y: b1 / 2 + (y - SOCKEL_B / 2) * steig + zu
    ya, yb = SOCKEL_B / 2 - 1.0, SOCKEL_B / 2 + t + SCHWALBE_SPIEL + 0.1
    return [(xm - hb(ya), seite * ya), (xm + hb(ya), seite * ya), (xm + hb(yb), seite * yb), (xm - hb(yb), seite * yb)]


def deckel_rippen(m):
    """Mittelpunkte der Klemmrippen am Außenrand des Antennendeckels."""
    ax0, ax1, ay0, ay1 = m['ad_aussen']
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS        # Mitte so weit innerhalb der Vertiefung
    xa = m['xa']
    zy0, zy1 = m['ad_zunge'][2], m['ad_zunge'][3]
    hinten = [y for y in (30.0, (ay0 + zy0) / 2) if not (zy0 - 2 < y < zy1 + 2)]
    return ([(ax0 + k, y) for y in (-25.0, 25.0)] + [(ax1 - k, y) for y in hinten] +
            [(x, ay1 - k) for x in (xa - 30, xa + 30)] + [(x, ay0 + k) for x in (xa - 30, xa + 30)])


def _rechteck_abstand(a, b):
    """Abstand zweier achsparalleler Rechtecke ((x0, x1), (y0, y1)), 0 bei Überlappung."""
    dx = max(0.0, max(a[0][0], b[0][0]) - min(a[0][1], b[0][1]))
    dy = max(0.0, max(a[1][0], b[1][0]) - min(a[1][1], b[1][1]))
    return math.hypot(dx, dy)


def _kreis_rechteck_abstand(cx, cy, r, rect):
    (x0, x1), (y0, y1) = rect
    dx = max(x0 - cx, 0.0, cx - x1)
    dy = max(y0 - cy, 0.0, cy - y1)
    return math.hypot(dx, dy) - r


def akku(m):
    """Akkuplatte an der Rückwand (Rev. 19): Platte, NP-F750 und 9-V-Block als ((x0, x1), (y0, y1),
    (z0, z1)), dazu Stützen, Loch der Schraube und der Raum zum Abnehmen des Akkus."""
    pl, ph, pd = AKKUPLATTE
    xh, yp, z0 = m['hinten'], AKKUPLATTE_Y, AKKUPLATTE_UNTEN
    al, ab = AKKU_NPF
    g = {'platte': ((xh - pd, xh), (yp - pl / 2, yp + pl / 2), (z0, z0 + ph))}
    zm = z0 + ph / 2
    # NP-F750 mittig auf der Platte, so dick wie gemessen (Stapel minus Platte)
    g['npf'] = ((xh - AKKU_STAPEL, xh - pd), (yp - al / 2, yp + al / 2), (zm - ab / 2, zm + ab / 2))
    g['loch'] = (yp, zm)                           # Schraube mittig in der Platte
    sy0, sy1 = g['platte'][1]
    g['stuetzen'] = [((xh - STUETZE[0], xh), (y, y + STUETZE[1]), (BOX_BODEN, z0))
                     for y in (sy0 + STUETZE_RAND, sy1 - STUETZE_RAND - STUETZE[1])]
    # Abnehmen: Akku AKKU_ABNEHMEN nach vorn von der Platte ziehen, dann nach oben heraus
    ax, ay, az = g['npf']
    g['abnehmen'] = ((ax[0] - AKKU_ABNEHMEN, ax[1]), ay, (az[0], BOX_H))
    # 9-V-Block liegend unter der Platte, an der Rückwand, zwischen den Stützen
    nx, ny, nz = NEUN_V
    g['neun_v'] = ((xh - 1.0 - nx, xh - 1.0), (yp - ny / 2, yp + ny / 2), (BOX_BODEN, BOX_BODEN + nz))
    return g


def einsatz_dome(m):
    """Dome für die Einschmelzgewinde des Deckels (Rev. 22): Liste von (x, y) der Einsatzmitte, dazu für die Prüfung
    der Raum jedes Doms als ((x0, x1), (y0, y1), (z0, z1)) mit der Schräge darunter. Vorn EINSATZ_VORN hinter der
    Vorderwand, hinten in den Ecken, je an der Seitenwand."""
    lx, by = EINSATZ_DOM
    zt = BOX_H - KRAGEN_H - 0.5                    # unter dem Kragen des Deckels
    hd = EINSATZ_TIEFE + 1.5                       # gerader Teil des Doms
    g = {'z_oben': zt, 'z_gerade': zt - hd, 'z_unten': zt - hd - by, 'punkte': [], 'raum': []}
    for xm in (m['xf'] + EINSATZ_VORN, m['hinten'] - lx / 2):
        for vz in (1, -1):
            yw = vz * m['innen_y']                 # Innenseite der Seitenwand
            g['punkte'].append((xm, yw - vz * by / 2))
            g['raum'].append(((xm - lx / 2, xm + lx / 2), tuple(sorted((yw, yw - vz * by))), (g['z_unten'], zt)))
    return g


def elektronik_quader(m):
    """Platzhalter der Elektronik als (name, (x0, x1), (y0, y1), (z0, z1)) im Modell."""
    aus = []
    for name, (dx, y), (sx, sy, sz) in ELEKTRONIK:
        if name == 'REF_Lesemodul' and SOCKEL in ('rund', 'ring', 'keil'):
            # zweites Lesemodul: der Länge nach durch die Montageöffnung, dann quer gelegt
            sx, sy, sz = MODUL_RUND[1], MODUL_RUND[0], MODUL_RUND[2]
        aus.append((name, (m['xf'] + dx, m['xf'] + dx + sx), (y, y + sy), (BOX_BODEN, BOX_BODEN + sz)))
    g = akku(m)
    for name, schluessel in (('REF_Akkuplatte', 'platte'), ('REF_NPF750', 'npf'), ('REF_9V_Akku', 'neun_v')):
        aus.append((name,) + g[schluessel])
    return aus


def _quader_abstand(a, b):
    """Abstand zweier achsparalleler Quader ((x0, x1), (y0, y1), (z0, z1)), 0 bei Überlappung."""
    return math.sqrt(sum(max(0.0, max(a[i][0], b[i][0]) - min(a[i][1], b[i][1])) ** 2 for i in range(3)))


def _pruefen_flach(m, zeilen, fehler):
    """Sockel_flach und Antennendeckel (SOCKEL = 'flach')."""
    L, xa, xb = m['L'], m['xa'], m['xb']
    zeilen.append('Sockel {:.0f} x {:.0f} x {:.1f} mm, Napfmulde Ø {:.0f} mm, {:.0f} mm tief, Mitte {:.0f} mm '
                  'hinter der Vorderkante'.format(L, SOCKEL_B, SOCKEL_H, MULDE_D, MULDE_T, xb))
    zeilen.append('Antenne flach, Mitte {:.0f} mm hinter der Vorderkante = {:.0f} mm vor der Napfmitte, '
                  '{:.1f} mm unter dem Napfboden'.format(xa, ANTENNE_VERSATZ, m['mulde_boden'] - m['antenne_mitte_z']))
    # Antennennut im Sockel
    nut = ((xa - m['nut_a'] / 2, xa + m['nut_a'] / 2), (-m['nut_a'] / 2, m['nut_a'] / 2))
    rand = min(nut[0][0], L - nut[0][1], SOCKEL_B / 2 - m['nut_a'] / 2)
    if rand < 5:
        fehler.append('Antennennut nur {:.1f} mm vom Rand'.format(rand))
    zeilen.append('Antennennut {:.1f} mm breit ({:.1f} mm Spiel je Seite), {:.1f} mm tief ({:.1f} mm Luft über '
                  'der Spule), Sammelkanal {:.0f} mm, Kanal {:.0f} x {:.1f} mm'.format(
                      (m['nut_a'] - m['nut_i']) / 2, NUT_SPIEL, m['nut_t'], NUT_LUFT, SAMMEL_B, KANAL_B,
                      m['kanal_z'][1] - m['kanal_z'][0]))
    unter_mulde = m['mulde_boden'] - m['nut_z'][1]
    if unter_mulde < DECKE_MIN - 1e-6:
        fehler.append('Über der Antenne unter der Mulde nur {:.1f} mm'.format(unter_mulde))
    zeilen.append('Über der Nut {:.1f} mm Material, unter der Mulde {:.1f} mm'.format(
        SOCKEL_H - m['nut_z'][1], unter_mulde))
    if m['mulde_boden'] - m['kanal_z'][1] < DECKE_MIN - 1e-6:
        fehler.append('Kanal der Zuleitung zu dicht unter der Mulde')
    # Antennendeckel: Vertiefung im Sockel, Abstand zu Rand und Taschen
    ax0, ax1, ay0, ay1 = m['ad_aussen']
    vertiefung = [((ax0, ax1), (ay0, ay1)), (m['ad_zunge'][:2], m['ad_zunge'][2:]), (m['ad_griff'][:2], m['ad_griff'][2:])]
    if min(m['ad_griff'][0], SOCKEL_B / 2 - ay1) < 2.5:
        fehler.append('Vertiefung für den Antennendeckel zu dicht am Rand')
    if m['ad_innen'][1] - m['ad_innen'][0] < 20 or m['ad_r'][0] > (ax1 - ax0) / 2:
        fehler.append('Antennendeckel: Rahmen unplausibel')
    zeilen.append('Antennendeckel: Rahmen {:.0f} x {:.0f} x {:.1f} mm mit Zunge bis zur Hinterkante, {} '
                  'Klemmrippen, bündig in der Unterseite'.format(ax1 - ax0, ay1 - ay0, ANT_DECKEL_D,
                                                                 len(deckel_rippen(m))))
    # Mulde im Sockel
    if min(xb - MULDE_D / 2, L - xb - MULDE_D / 2, SOCKEL_B / 2 - MULDE_D / 2) < 6:
        fehler.append('Napfmulde zu dicht am Rand')
    # Taschen für die Laschen: nicht unter der Mulde, nicht an Nut oder Kanal
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _kreis_rechteck_abstand(xb, 0, MULDE_D / 2, tasche) < 2:
            fehler.append('Tasche für die Lasche liegt unter der Napfmulde')
        if _rechteck_abstand(tasche, nut) < 2:
            fehler.append('Tasche für die Lasche schneidet die Antennennut')
        if _rechteck_abstand(tasche, (m['sammel_x'], nut[1])) < TASCHE_STEG - 1e-6:
            fehler.append('Tasche für die Lasche zu dicht am Sammelkanal')
        if _rechteck_abstand(tasche, (m['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal')
        if min(_rechteck_abstand(tasche, v) for v in vertiefung) < 2:
            fehler.append('Tasche für die Lasche schneidet die Vertiefung des Antennendeckels')
        if tasche[1][1] > SOCKEL_B / 2 - 3 or tasche[1][0] < -SOCKEL_B / 2 + 3:
            fehler.append('Tasche zu dicht an der Seitenkante')
    if m['tasche_d'] > SOCKEL_H - 2.5:
        fehler.append('Tasche zu tief für den Sockel')


def napf_radius(m, z):
    """Außenradius des Napfs (Kegelstumpf) in der Höhe z über dem Boden."""
    return NAPF_FUSS_D / 2 + max(0.0, z - m['napf_boden']) * (NAPF_OBEN_D - NAPF_FUSS_D) / (2 * NAPF_H)


def _pruefen_geneigt(m, zeilen, fehler):
    """Sockel_geneigt (SOCKEL = 'geneigt'): Schlitz, Mulde, Napf, Taschen, Sicht des Sensors."""
    L, xb = m['L'], m['xb']
    g = schraeg(m)
    (kx, kz), (gx, gz) = g['knie'], g['grat']
    zeilen.append('Sockel_geneigt {:.0f} x {:.0f} mm, vorn {:.1f} mm hoch, hinten {:.1f} mm, Napfmulde Ø {:.0f} mm, '
                  '{:.0f} mm tief, Napfboden {:.1f} mm über dem Boden ({:.0f} mm höher als auf dem flachen '
                  'Sockel)'.format(L - g['x_vorn'], SOCKEL_B, gz, g['oben'], MULDE_D, MULDE_T, g['napf_boden'],
                                   g['napf_hoeher']))
    xs, zs = g['spule_mitte']
    zeilen.append('Antenne {:.0f}° geneigt, hohe Kante vorn zur Katze ({:.1f} mm hoch), untere Kante hinten auf dem '
                  'Boden {:.1f} mm hinter der Napfmitte. Mitte waagerecht {:.0f} mm vor der Napfmitte wie beim '
                  'flachen Sockel, {:.1f} mm über dem Boden'.format(g['grad'], g['spule_oben'], g['xu'] - xb,
                                                                   xb - xs, zs))
    zeilen.append('Schrägschlitz {:.1f} mm (Spule {:.1f} + {:.1f} mm Luft), {:.0f} mm breit, {:.1f} mm Spiel vorn, '
                  'unten offen. Material darüber {:.1f} mm, unter der Mulde {:.1f} mm, vor dem Schlitz {:.0f} mm. '
                  'Sammelkanal {:.0f} mm, Kanal {:.0f} x {:.0f} mm'.format(
                      g['schlitz_t'], SPULE_DICKE, SCHLITZ_SPIEL, 2 * g['schlitz_y'], NUT_SPIEL, DECKE_SCHRAEG,
                      g['decke_mulde'], RAND_SCHLITZ, g['sammel_x'][1] - g['sammel_x'][0], KANAL_B, KANAL_T))
    if g['decke_mulde'] < DECKE_MIN - 1e-6:
        fehler.append('Schrägschlitz zu dicht unter der Mulde ({:.1f} mm): NEIGUNG kleiner oder NAPF_HOEHER '
                      'größer'.format(g['decke_mulde']))
    if kx > xb - MULDE_D / 2 - 2 or gz <= kz:
        fehler.append('Die Schräge reicht bis an die Mulde: NEIGUNG kleiner oder NAPF_HOEHER größer')
    if SOCKEL_B / 2 - g['schlitz_y'] < 5:
        fehler.append('Schrägschlitz zu dicht an der Seite des Sockels')
    if min(xb - MULDE_D / 2 - g['x_vorn'], L - xb - MULDE_D / 2, SOCKEL_B / 2 - MULDE_D / 2) < 6:
        fehler.append('Napfmulde zu dicht am Rand')
    # Der Napf wird oben breiter: Abstand zur Schräge davor
    luft = min((xb - x) - napf_radius(m, schraeg_oberseite(g, x)) for x in
               [gx + (kx - gx) * i / 40.0 for i in range(41)])
    if luft < NAPF_LUFT_SCHRAEGE:
        fehler.append('Napf stößt an die Schräge vor ihm ({:.1f} mm)'.format(luft))
    zeilen.append('Vor dem Napf steigt die Oberseite ab {:.0f} mm vor der Napfmitte mit der Antenne an, oben '
                  'eine Nase {:.0f} mm vor der Napfmitte; zum Napf mindestens {:.1f} mm Luft'.format(
                      xb - kx, xb - g['x_vorn'], luft))
    # Taschen für die Laschen: nicht an Schlitz, Sammelkanal oder Kanal
    boden = (g['schlitz_boden'], (-g['schlitz_y'], g['schlitz_y']))
    sammel = (g['sammel_x'], (-g['schlitz_y'], g['schlitz_y']))
    kanal = (g['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _rechteck_abstand(tasche, boden) < 2 or _rechteck_abstand(tasche, sammel) < TASCHE_STEG - 1e-6:
            fehler.append('Tasche für die Lasche zu dicht am Schlitz oder am Sammelkanal')
        if _rechteck_abstand(tasche, kanal) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal')
        if tasche[1][1] > SOCKEL_B / 2 - 3 or tasche[1][0] < -SOCKEL_B / 2 + 3:
            fehler.append('Tasche zu dicht an der Seitenkante')
    if m['tasche_d'] > g['oben'] - 2.5:
        fehler.append('Tasche zu tief für den Sockel')
    # Die Nase vorn darf nicht ins Sichtfeld des VL53L0X ragen (unterste Höhe, die über den Napf geht)
    t_fov = math.tan(math.radians(SENSOR_FOV / 2))
    frei = [z for z in m['sensor_mitten'] if sicht_frei(m, z) >= SICHT_LUFT]
    if frei and frei[0] - SENSOR_CHIP_H / 2 - t_fov * (m['sensor_x'] - g['x_vorn']) - gz < SICHT_LUFT:
        fehler.append('Die Nase des Sockels ragt ins Sichtfeld des VL53L0X')


def _pruefen_rund(m, zeilen, fehler):
    """Sockel_rund und Antennendeckel_rund (SOCKEL = 'rund')."""
    L, xb = m['L'], m['xb']
    g = rund(m)
    xc, (z0, z1) = g['xc'], g['nut_z']
    zeilen.append('Sockel_rund {:.0f} x {:.0f} x {:.1f} mm, vorn halbrund (R {:.1f}), Napfmulde Ø {:.0f} mm, {:.0f} mm '
                  'tief, Napfboden {:.1f} mm über dem Boden'.format(L - g['x_vorn'], 2 * g['rs'], g['h'], g['rs'],
                                                                     MULDE_D, MULDE_T, g['napf_boden']))
    zeilen.append('Runde Antenne Ø {:.0f} mm (innen Ø {:.0f}, gemessen; {:.1f} mm dick angenommen) flach, Mitte {:.0f} mm '
                  'vor der Napfmitte, {:.1f} mm unter dem Napfboden'.format(
                      RUND_AUSSEN, RUND_INNEN, RUND_DICKE, xb - xc, g['napf_boden'] - sum(g['antenne_z']) / 2))
    zeilen.append('Ringnut Ø {:.0f}–{:.0f} mm (Spiel außen {:.1f}, innen {:.1f} mm), {:.1f} mm tief ({:.1f} mm Luft über der '
                  'Antenne), Kanal {:.0f} x {:.1f} mm bei y = {:.0f} zur Box. Über der Nut {:.1f} mm, unter der Mulde {:.1f} '
                  'mm'.format(2 * g['ri'], 2 * g['ra'], RUND_SPIEL_AUSSEN, RUND_SPIEL_INNEN, z1 - z0, NUT_LUFT, KANAL_B,
                              z1 - z0, KANAL_Y, g['h'] - z1, g['napf_boden'] - z1))
    zeilen.append('Antennendeckel_rund: Ring Ø {:.0f} / {:.0f} x {:.1f} mm mit Zunge bis zur Hinterkante, {} Klemmrippen, '
                  'Kerbe vorn, bündig in der Unterseite'.format(2 * g['va'], 2 * g['vi'], ANT_DECKEL_D, RUND_RIPPEN))
    if not 0 < RUND_INNEN < RUND_AUSSEN - 1:
        fehler.append('RUND_INNEN muss zwischen 0 und RUND_AUSSEN liegen')
    if g['napf_boden'] - z1 < DECKE_MIN - 1e-6:
        fehler.append('Über der Ringnut unter der Mulde zu wenig Material')
    if min(xb - MULDE_D / 2 - g['x_vorn'], L - xb - MULDE_D / 2) < 6:
        fehler.append('Napfmulde zu dicht am Rand')
    if g['griff'][0] - g['x_vorn'] < 2.5:
        fehler.append('Kerbe des Antennendeckels zu dicht an der Vorderkante')
    if g['vi'] < 20:
        fehler.append('Antennendeckel_rund: Ring innen zu klein')
    # Taschen für die Laschen: nicht an Vertiefung, Kanal oder Zunge
    kanal = (g['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))
    zunge = (g['zunge'][:2], g['zunge'][2:])
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _kreis_rechteck_abstand(xc, 0.0, g['va'], tasche) < 2:
            fehler.append('Tasche für die Lasche schneidet die Vertiefung des Antennendeckels')
        if _rechteck_abstand(tasche, kanal) < 2 or _rechteck_abstand(tasche, zunge) < 2:
            fehler.append('Tasche für die Lasche schneidet Kanal oder Zunge')
        if tasche[1][1] > g['rs'] - 3 or tasche[1][0] < -g['rs'] + 3:
            fehler.append('Tasche zu dicht an der Seitenkante')
    if m['tasche_d'] > g['h'] - 2.5:
        fehler.append('Tasche zu tief für den Sockel')
    # Klemmrippen nicht an Zunge oder Kerbe
    for x, y in rund_rippen(g):
        if _rechteck_abstand(((x, x), (y, y)), zunge) < 3 or _rechteck_abstand(((x, x), (y, y)), (g['griff'][:2], g['griff'][2:])) < 3:
            fehler.append('Klemmrippe des Antennendeckels an Zunge oder Kerbe')
    # Der Sockel ist breiter als die Box und steht zwischen den Seitenwänden
    luft = m['gang_y'] - g['rs']
    zeilen.append('Sockel {:.0f} mm breit (Box {:.0f} mm), zu den Seitenwänden je {:.1f} mm'.format(2 * g['rs'], SOCKEL_B, luft))
    if luft < 3:
        fehler.append('Runder Sockel zu breit für den Gang zwischen den Seitenwänden')


def _pruefen_ring(m, zeilen, fehler):
    """Sockel_ring, Antennentraeger und Antennendeckel_ring (SOCKEL = 'ring')."""
    L, xb = m['L'], m['xb']
    g = ring(m)
    if g['T'] is None:
        fehler.append('Ring um den Napf: Für {:.0f}° gibt es keine Lage des Antennenträgers mit {:.0f} mm Luft zum Napf, vor der '
                      'Box, höchstens {:.0f} mm über der Napföffnung und mindestens {:.0f} mm über dem Rand und mit freiem Sichtfeld '
                      'des VL53L0X (RING_NEIGUNG ändern, 20-45° gehen)'.format(g['grad'], RING_LUFT_NAPF, RING_UEBER_NAPF,
                                                                            RING_LUFT_RAND))
        return
    ca, sa = g['s']
    Tx, Tz = g['T']
    h, ebene = g['h'], g['ebene']
    xa, _, za = g['antenne_mitte']
    zeilen.append('Sockel_ring {:.0f} x {:.0f} x {:.1f} mm, vorn halbrund (R {:.0f}), Napfmulde Ø {:.0f} mm, {:.0f} mm tief, '
                  'der Napf steht flach, Napfboden {:.1f} mm über dem Boden'.format(
                      L - g['x_vorn'], 2 * g['rs'], h, g['rs'], MULDE_D, MULDE_T, g['napf_boden']))
    zeilen.append('Runde Antenne Ø {:.0f} mm schräg um den Napf, {:.0f}° (RING_NEIGUNG), vorn tief, an der Box hoch. Mitte '
                  '{:.0f} mm vor der Napfmitte, {:.0f} mm über dem Boden'.format(RUND_AUSSEN, g['grad'], xb - xa, za))
    zeilen.append('Antennenträger Ø {:.0f} / {:.0f} x {:.1f} mm, Ohren bis {:.0f} mm neben der Mitte. Ringnut Ø {:.0f}-{:.0f} mm, '
                  '{:.1f} mm tief, darüber {:.1f} mm. Er reicht von {:.1f} bis {:.1f} mm über dem Boden, von x = {:.0f} bis {:.0f} '
                  '({:.1f} mm vor der Box)'.format(
                      2 * g['r_aus'], 2 * g['r_in'], g['dicke'], g['ohr_v'][1], 2 * g['ri'], 2 * g['ra'],
                      g['nut_w'][1] - g['nut_w'][0], TRAEGER_DECKE, g['unten'], g['oben'], g['vorn'], g['hinten'],
                      L + BOX_LUFT - g['hinten']))
    zeilen.append('Antennendeckel_ring: Ring Ø {:.0f} / {:.0f} x {:.1f} mm, {} Klemmrippen, Loch Ø {:.0f} für die Zuleitung, '
                  'Kerbe vorn im Träger zum Heraushebeln'.format(2 * g['va'], 2 * g['vi'], ANT_DECKEL_D, RUND_RIPPEN, LEITUNG_D))
    if g['napf_luft'] < RING_LUFT_NAPF - 1e-6:
        fehler.append('Antennenträger zu dicht am Napf ({:.1f} mm)'.format(g['napf_luft']))
    # Wie weit der Träger hinten über dem Napf liegt (die Katze frisst darunter)
    weit, hoch = g['ueber_napf']
    if weit > 0:
        zeilen.append('Hinten liegt der Träger über dem Napf: bis {:.0f} mm vor den hinteren Napfrand (höchstens {:.0f}), dort '
                      'mindestens {:.0f} mm über dem Rand (mindestens {:.0f})'.format(weit, RING_UEBER_NAPF, hoch, RING_LUFT_RAND))
    # Napf herausnehmen: senkrecht zum Träger (schräg nach vorn oben) muss er ganz durch die Ringöffnung passen
    r_napf = 0.0
    for p in g['napf_punkte']:
        qx, qz = p[0] - Tx, p[2] - Tz
        if -qx * sa + qz * ca < g['dicke']:
            r_napf = max(r_napf, math.hypot(qx * ca + qz * sa, p[1]))
    g['napf_heraus'] = r_napf < g['r_in'] - 0.5
    zeilen.append('Napf herausnehmen: {}'.format(
        'schräg nach vorn oben durch die Ringöffnung ({:.1f} mm Luft), oder den Träger abziehen'.format(g['r_in'] - r_napf)
        if g['napf_heraus'] else 'Träger abziehen, durch die Ringöffnung passt er nicht'))
    # Stützen: ganz unter dem Träger, hoch genug, im Sockel, nicht am Napf
    for name, (x0, x1), (y0, y1) in g['stuetzen']:
        for x in (x0, x1):
            for y in (y0, y1):
                u, v = (x - Tx) / ca, y
                r = math.hypot(u, v)
                unter = g['r_in'] - 1e-6 <= r <= g['r_aus'] + 1e-6 or (
                    abs(u) <= OHR[0] / 2 and g['ohr_v'][0] - 1e-6 <= abs(v) <= g['ohr_v'][1] + 1e-6)
                im_sockel = (math.hypot(x - g['sockel_x'], y) if x < g['sockel_x'] else abs(y)) <= g['rs'] - 1.0 and x <= L - 2
                if not unter:
                    fehler.append('{} steht nicht ganz unter dem Antennenträger'.format(name))
                if not im_sockel:
                    fehler.append('{} steht nicht ganz auf dem Sockel'.format(name))
        if min(ebene(x0), ebene(x1)) - h < 3.0:
            fehler.append('{} zu niedrig ({:.1f} mm), RING_LUFT_SOCKEL erhöhen'.format(name, min(ebene(x0), ebene(x1)) - h))
        stuetze = ((x0, x1), (y0, y1), (h, max(ebene(x0), ebene(x1))))
        luft = min(_quader_abstand(((p[0], p[0]), (p[1], p[1]), (p[2], p[2])), stuetze) for p in g['napf_punkte'])
        if luft < 2.0:
            fehler.append('{} zu dicht am Napf ({:.1f} mm)'.format(name, luft))
    (sx0, sx1), (sy0, sy1) = g['stuetzen'][0][1:]
    (vx0, vx1), (vy0, vy1) = g['stuetzen'][2][1:]
    zeilen.append('Stützen: links und rechts {:.0f} x {:.1f} mm, {:.0f}-{:.0f} mm hoch, mit Stift Ø {:.0f} x {:.1f} (senkrecht zum '
                  'Träger, steckt im Ohr); vorn {:.0f} x {:.0f} mm, {:.0f}-{:.0f} mm hoch, Durchgang {:.0f} x {:.0f} mm für die '
                  'Zuleitung'.format(sx1 - sx0, sy1 - sy0, ebene(sx0), ebene(sx1), STIFT_D, STIFT_L, vx1 - vx0, vy1 - vy0,
                                     ebene(vx0), ebene(vx1), LEITUNG_LOCH[0], LEITUNG_LOCH[1]))
    # Sackloch im Ohr: Wand nach außen, Boden darüber
    wand = g['ohr_v'][1] - g['stift_v'] - (STIFT_D + STIFT_SPIEL) / 2
    if wand < 1.5 or g['dicke'] - (STIFT_L + 0.5) < 1.2:
        fehler.append('Sackloch für den Stift zu dicht am Rand des Ohrs oder zu tief')
    # Zuleitung: Loch im Deckel über dem Durchgang, Kanal unter dem Sockel
    uL, vL = g['leitung_uv']
    if not g['vi'] + LEITUNG_D / 2 + 1 <= math.hypot(uL, vL) <= g['va'] - LEITUNG_D / 2 - 1:
        fehler.append('Loch der Zuleitung liegt nicht im Antennendeckel_ring')
    if g['napf_boden'] - KANAL_T_RING < DECKE_MIN - 1e-6:
        fehler.append('Kanal der Zuleitung zu dicht unter der Mulde')
    for x, y in ring_rippen(g):
        if _rechteck_abstand(((x, x), (y, y)), (g['griff'][:2], g['griff'][2:])) < 3:
            fehler.append('Klemmrippe des Antennendeckel_ring an der Kerbe')
    # Taschen für die Laschen: nicht am Kanal oder an den Stützen
    kanal = (g['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _rechteck_abstand(tasche, kanal) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal der Zuleitung')
        for name, xx, yy in g['stuetzen']:
            if _rechteck_abstand(tasche, (xx, yy)) < 2:
                fehler.append('Tasche für die Lasche schneidet {}'.format(name))
    if m['tasche_d'] > h - 2.5:
        fehler.append('Tasche zu tief für den Sockel')
    # Seitenwände
    luft = m['gang_y'] - max(g['rs'], g['ohr_v'][1])
    zeilen.append('Sockel {:.0f} mm breit (Box {:.0f} mm), zu den Seitenwänden je {:.1f} mm'.format(2 * g['rs'], SOCKEL_B, luft))
    if luft < 3:
        fehler.append('Sockel_ring oder Antennenträger zu breit für den Gang zwischen den Seitenwänden')
    if g['sensor_frei']:
        zeilen.append('VL53L0X: Über Napf und Träger frei bei Sensormitte {} mm ({})'.format(
            ' / '.join('{:.0f}'.format(z) for z in g['sensor_frei']),
            'schaut über den Träger' if min(g['sensor_frei']) > g['oben'] - 5 else 'schaut durch die Ringöffnung'))


def pruefen():
    """Abstände und Bauraum ohne Fusion. Gibt (zeilen, fehler) zurück."""
    m = masse()
    zeilen, fehler = [], []
    w, h, d = SENSOR_PLATINE
    L, xa, xb = m['L'], m['xa'], m['xb']
    if SOCKEL not in ('tor', 'keil', 'ring', 'rund', 'flach', 'geneigt'):
        return zeilen, ["SOCKEL muss 'tor', 'keil', 'ring', 'rund', 'flach' oder 'geneigt' sein, nicht {!r}".format(SOCKEL)]
    if SOCKEL == 'tor':
        _pruefen_tor(m, zeilen, fehler)
    elif SOCKEL == 'keil':
        _pruefen_keil(m, zeilen, fehler)
    elif SOCKEL == 'ring':
        _pruefen_ring(m, zeilen, fehler)
        if ring(m)['T'] is None:
            return zeilen, fehler
    elif SOCKEL == 'geneigt':
        _pruefen_geneigt(m, zeilen, fehler)
    elif SOCKEL == 'rund':
        _pruefen_rund(m, zeilen, fehler)
    else:
        _pruefen_flach(m, zeilen, fehler)
    # Box und Sensor
    zeilen.append('Elektronikbox {:.0f} x {:.0f} x {:.0f} mm hinter dem Napf, innen {:.0f} x {:.0f} x {:.0f} mm'.format(
        m['box_x'][1] - m['box_x'][0], SOCKEL_B, BOX_H, BOX_INNEN_X, 2 * m['innen_y'], BOX_H - BOX_BODEN))
    if w - 2 * SENSOR_GRIFF < SENSOR_STIFTLEISTE:
        fehler.append('Stiftleiste des VL53L0X passt nicht zwischen die Schienen '
                      '({:.1f} < {:.1f} mm)'.format(w - 2 * SENSOR_GRIFF, SENSOR_STIFTLEISTE))
    if SENSOR_GRIFF > (w - SENSOR_KOERPER_B) / 2 - 0.5:
        fehler.append('Vorderwand und Schienen greifen über die Laschen hinaus auf die Platine')
    t_fov = math.tan(math.radians(SENSOR_FOV / 2))
    if SENSOR_CHIP_UNTEN - SENSOR_CHIP_H / 2 - t_fov * (BOX_WAND + SENSOR_SCHLITZ_SPIEL / 2) < SENSOR_FENSTER_UNTEN + 0.5:
        fehler.append('Unterkante des Fensters ragt ins Sichtfeld des VL53L0X')
    hoechste_oberkante = m['z_stop'] + sum(DISTANZEN) + h
    if hoechste_oberkante > m['kanal_oben'] - 1:
        fehler.append('Mit beiden Distanzstücken steht der VL53L0X über dem Schacht')
    if m['z_stop'] < BOX_BODEN + 3:
        fehler.append('Sensor zu tief für den Schacht')
    if MIT_VL53L0X:
        zeilen.append('VL53L0X schaut waagerecht über den Napf zur Katze, {:.0f} mm hinter der Napfmitte. '
                      'Sensormitte {} mm über dem Boden (ohne, mit 10, 20, 10 + 20 mm Distanz)'.format(
                          m['sensor_abstand'], ' / '.join('{:.0f}'.format(z) for z in m['sensor_mitten'])))
        # Das Sichtfeld weitet sich über den Napf: Unter dem nötigen Wert sieht der Sensor
        # den vorderen Napfrand und meldet dauernd "nah".
        frei = [z for z in m['sensor_mitten'] if sicht_frei(m, z) >= SICHT_LUFT]
        zeilen.append('Napfrand bei {:.0f} mm (Napf {:.0f} mm hoch, oben Ø {:.0f} mm): Das Sichtfeld '
                      '({:.0f}°) geht über den ganzen Napf hinweg bei Sensormitte {} mm'.format(
                          m['napf_rand'], NAPF_H, NAPF_OBEN_D, SENSOR_FOV,
                          ' / '.join('{:.0f}'.format(z) for z in frei) if frei else '–'))
        if not frei:
            fehler.append('Bei keiner Sensorhöhe geht das Sichtfeld über den Napf hinweg (Napf zu hoch?)')
    else:
        zeilen.append('VL53L0X ausgebaut (MIT_VL53L0X = False): Der Schacht in der Box bleibt leer, die Firmware läuft ohne '
                      'Sensor weiter. Napfrand bei {:.0f} mm'.format(m['napf_rand']))
    # Napf oben gegen Box und Seitenwände
    if (L + BOX_LUFT) - m['napf_rand_x'][1] < NAPF_LUFT_BOX - 1e-6:
        fehler.append('Napf stößt oben an die Box')
    # Schacht gegen Durchlass der Zuleitung
    if not (m['durchlass_y'][1] < -m['wange_y'] - 2 or m['durchlass_y'][0] > m['wange_y'] + 2):
        fehler.append('Durchlass der Zuleitung trifft den Sensorschacht')
    # Montageöffnung: Das Lesemodul wird außerhalb der Box angelötet und dann hindurchgeschoben
    oy0, oy1 = m['montage_y']
    oz0, oz1 = m['montage_z']
    sy0, sy1 = m['schieber_y']
    zeilen.append('Montageöffnung unten rechts in der Vorderwand {:.0f} x {:.1f} mm, bis {:.1f} mm über dem {}Sockel: Das '
                  'Lesemodul ({:.0f} x {:.0f} x {:.0f} mm) passt flach mit angelöteter Antenne hindurch{}. '
                  'Schieber {:.1f} x {:.1f} x {:.0f} mm in zwei Führungen, Kerbe {:.0f} x {:.0f} mm '
                  'für die Zuleitung'.format(
                      oy1 - oy0, oz1 - oz0, oz1 - SOCKEL_H, 'flachen ' if SOCKEL != 'flach' else '', MODUL[0],
                      MODUL[1], MODUL[2], ', bei angesetzter Box über den Sockel' if SOCKEL == 'flach' else '', sy1 - sy0,
                      m['schieber_z'][1] - m['schieber_z'][0], SCHIEBER_D, KERBE[0], KERBE[1]))
    if oy1 - oy0 < MODUL[0] + 2 or oz1 - oz0 < MODUL[2] + 1:
        fehler.append('Lesemodul passt nicht durch die Montageöffnung')
    if SOCKEL == 'geneigt':
        zeilen.append('Der geneigte Sockel ist hinten {:.1f} mm hoch und steht vor der Montageöffnung (bis {:.1f} mm): '
                      'Lesemodul bei abgenommener Box auf Höhe des Bodens einsetzen, dann die Box ansetzen'.format(
                          schraeg(m)['oben'], oz1))
    elif SOCKEL in ('rund', 'ring', 'keil', 'tor'):
        hr = rund(m)['h'] if SOCKEL == 'rund' else (keil(m)['kamm'] if SOCKEL == 'keil' else SOCKEL_H)
        ml, mb, mh = MODUL_RUND
        if min(ml, mb) + 2 > oy1 - oy0 or mh + 1 > oz1 - oz0:
            fehler.append('Das zweite Lesemodul ({:.0f} x {:.0f} x {:.0f} mm) passt nicht durch die Montageöffnung'.format(
                ml, mb, mh))
        elif oz1 - hr < mh + 1:
            zeilen.append('Der Sockel ist {:.1f} mm hoch, über ihn passt das zweite Lesemodul ({:.0f} mm hoch) nicht '
                          'durch die Montageöffnung (bis {:.1f} mm): bei abgenommener Box einsetzen'.format(hr, mh, oz1))
        else:
            zeilen.append('Zweites Lesemodul {:.0f} x {:.0f} x {:.0f} mm: geht der Länge nach durch die Montageöffnung, auch '
                          'bei angesetzter Box über den Sockel ({:.1f} mm hoch, darüber {:.1f} mm frei), und liegt in '
                          'der Box quer vor dem Sensorschacht'.format(ml, mb, mh, hr, oz1 - hr))
    elif oz1 - SOCKEL_H < MODUL[2] + 1:
        fehler.append('Bei angesetzter Box passt das Lesemodul über dem Sockel nicht durch die Montageöffnung')
    if oy0 + m['innen_y'] < 2.5:
        fehler.append('Montageöffnung zu dicht an der Seitenwand')
    if -m['wange_y'] - m['steg_y'][1] < 1:
        fehler.append('Führung des Schiebers stößt an den Sensorschacht')
    if not (sy0 <= m['durchlass_y'][0] and m['durchlass_y'][1] <= sy1):
        fehler.append('Schieber deckt den Durchlass der Zuleitung nicht ab')
    if m['kerbe_y'][0] - sy0 < 2.5 or sy1 - m['kerbe_y'][1] < 2.5:
        fehler.append('Kerbe für die Zuleitung zu dicht am Rand des Schiebers')
    if not (m['kerbe_y'][0] <= KANAL_Y - KANAL_B / 2 + 1 and KANAL_Y + KANAL_B / 2 - 1 <= m['kerbe_y'][1]):
        fehler.append('Kerbe im Schieber liegt nicht vor dem Kanal der Zuleitung')
    if m['schieber_z'][1] > BOX_H - KRAGEN_H - 0.4:
        fehler.append('Schieber stößt an den Kragen des Deckels')
    if m['schieber_z'][1] - GRIFFLOCH[2] - GRIFFLOCH[1] < oz1 + 5:
        fehler.append('Griffloch des Schiebers zu tief, es läge über der Montageöffnung')
    if oy1 - oy0 > 25:
        zeilen.append('Die Oberkante der Montageöffnung ist eine Brücke von {:.0f} mm. Hängt sie beim Druck etwas '
                      'durch, schadet das nicht, der Schieber deckt sie ab.'.format(oy1 - oy0))
    # Antennenzuleitung: aus der Spule hinten rechts (bei y = KANAL_Y) durch den Kanal und den
    # Durchlass bis zu den Anschlüssen im Lesemodul
    modul = [q for q in elektronik_quader(m) if q[0] == 'REF_Lesemodul'][0]
    bedarf_flach = (L - (xa + SPULE_AUSSEN / 2)) + (modul[1][0] - L) + ZULEITUNG_ZUGABE
    if SOCKEL in ('ring', 'keil', 'tor'):
        # Ring um den Napf, Keil bzw. Tor: aus der Wicklung durch Stütze, Schacht bzw. Kanal nach unten, durch den Kanal
        # unter dem Sockel zur Box
        bedarf = ring_zuleitung(m, {'ring': ring, 'keil': keil, 'tor': tor}[SOCKEL](m))
        if bedarf > RUND_ZULEITUNG:
            zeilen.append('ACHTUNG Zuleitung der runden Antenne: {:.0f} mm vorhanden, bis ins Lesemodul nötig ca. {:.0f} mm '
                          '(nach unten in den Kanal unter dem Sockel). Um mindestens ca. {:.0f} mm verlängern, '
                          'verdrillt (docs/12).'.format(RUND_ZULEITUNG, bedarf,
                                                        math.ceil((bedarf - RUND_ZULEITUNG) / 10) * 10))
        else:
            zeilen.append('Zuleitung der runden Antenne reicht: {:.0f} mm, nötig ca. {:.0f} mm'.format(RUND_ZULEITUNG, bedarf))
    elif SOCKEL == 'rund':
        # runde Antenne: Ring so drehen, dass die Zuleitung am Kanal herauskommt
        bedarf = (L - rund(m)['ausgang_x']) + (modul[1][0] - L) + ZULEITUNG_ZUGABE
        if RUND_ZULEITUNG is None:
            zeilen.append('Zuleitung der runden Antenne: bis ins Lesemodul nötig ca. {:.0f} mm (Ring so gedreht, dass sie '
                          'hinten rechts am Kanal herauskommt). Länge noch nicht gemessen (RUND_ZULEITUNG)'.format(bedarf))
        elif bedarf > RUND_ZULEITUNG:
            zeilen.append('ACHTUNG Zuleitung der runden Antenne: {:.0f} mm vorhanden, nötig ca. {:.0f} mm'.format(
                RUND_ZULEITUNG, bedarf))
        else:
            zeilen.append('Zuleitung der runden Antenne reicht: {:.0f} mm, nötig ca. {:.0f} mm'.format(RUND_ZULEITUNG, bedarf))
    else:
        # 97er-Antenne, geneigt: ab der unteren Kante der Spule, die hinten auf dem Boden steht
        bedarf = (L - schraeg(m)['xu']) + (modul[1][0] - L) + ZULEITUNG_ZUGABE if SOCKEL == 'geneigt' else bedarf_flach
        if bedarf > ANTENNE_ZULEITUNG:
            zeilen.append('ACHTUNG Antennenzuleitung: {:.0f} mm vorhanden, bis ins Lesemodul in der Box sind es ca. '
                          '{:.0f} mm (Ausgang hinten rechts an der Spule). Um mindestens ca. {:.0f} mm verlängern, '
                          'verdrillt (docs/12).'.format(ANTENNE_ZULEITUNG, bedarf,
                                                        math.ceil((bedarf - ANTENNE_ZULEITUNG) / 10) * 10))
        else:
            zeilen.append('Antennenzuleitung reicht: {:.0f} mm, nötig ca. {:.0f} mm{}'.format(
                ANTENNE_ZULEITUNG, bedarf, ' (flacher Sockel: {:.0f} mm, reicht ohne Zug)'.format(bedarf_flach)
                if SOCKEL == 'geneigt' else ''))
    # Elektronik in der Box (Rev. 19: in 3D, die Akkuplatte hängt über dem Boden)
    innen = ((m['xf'], m['hinten']), (-m['innen_y'], m['innen_y']))
    schacht = ((m['xf'], m['schiene_x'][1]), (-m['wange_y'], m['wange_y']), (BOX_BODEN, m['kanal_oben']))
    durchlass = ((m['xf'], m['xf'] + 6), m['durchlass_y'], (0.0, 10.0))
    fuehrungen = ((m['xf'], m['fuehrung_x'][1]), (-m['innen_y'], m['steg_y'][1]), (BOX_BODEN, m['kanal_oben']))
    ys = SENSOR_PLATINE[0] / 2 + 5.0
    kabel = ((m['xf'], m['xf'] + SENSOR_KABEL), (-ys, ys), (m['z_stop'], m['kanal_oben']))
    ak = akku(m)
    hindernisse = [('den Sensorschacht', schacht), ('den Durchlass der Zuleitung', durchlass),
                   ('Schieber und Führungen', fuehrungen)]
    hindernisse += [('eine Stütze der Akkuplatte', st) for st in ak['stuetzen']]
    dome = einsatz_dome(m)
    hindernisse += [('einen Dom für die Gewindeeinsätze', r) for r in dome['raum']]
    quader = elektronik_quader(m)
    if SOCKEL not in ('rund', 'ring', 'keil', 'tor') and (modul[2][0] < oy0 or modul[2][1] > oy1):
        fehler.append('Platzhalter des Lesemoduls liegt nicht hinter der Montageöffnung')
    for i, (name, qx, qy, qz) in enumerate(quader):
        if qx[0] < innen[0][0] - 1e-6 or qx[1] > innen[0][1] + 1e-6 or qy[0] < innen[1][0] or qy[1] > innen[1][1]:
            fehler.append('{} passt nicht in die Box'.format(name))
        if qz[1] > m['kanal_oben']:
            fehler.append('{} ist höher als die Box'.format(name))
        for ding, r in hindernisse:
            if _quader_abstand((qx, qy, qz), r) < 1 and not (name == 'REF_Akkuplatte' and 'Stütze' in ding):
                fehler.append('{} stößt an {}'.format(name, ding))
        for name2, qx2, qy2, qz2 in quader[i + 1:]:
            if {name, name2} == {'REF_Akkuplatte', 'REF_NPF750'}:
                continue                               # der Akku steckt auf der Platte
            if _quader_abstand((qx, qy, qz), (qx2, qy2, qz2)) < 1:
                fehler.append('{} und {} überschneiden sich'.format(name, name2))
    # Akkuplatte (Rev. 19): Stützen tragen sie, Schraube durch die Rückwand, vorn Platz für die
    # Kabel des VL53L0X und zum Abnehmen des Akkus
    pl = ak['platte']
    for st in ak['stuetzen']:
        if abs(st[2][1] - pl[2][0]) > 1e-6 or st[1][0] < pl[1][0] or st[1][1] > pl[1][1]:
            fehler.append('Stütze trägt die Akkuplatte nicht')
    ly, lz = ak['loch']
    if not (pl[1][0] + 10 < ly < pl[1][1] - 10 and pl[2][0] + 10 < lz < pl[2][1] - 10):
        fehler.append('Loch der Schraube liegt nicht unter der Akkuplatte')
    if min(m['innen_y'] - abs(ly), lz - BOX_BODEN, BOX_H - lz) < M6_SCHEIBE / 2 + BOX_ECKE_R:
        fehler.append('Scheibe der Schraube zu dicht am Rand der Rückwand')
    if pl[2][1] > m['kanal_oben'] - 10:
        fehler.append('Akkuplatte zu hoch, der Akku lässt sich nicht aufschieben')
    abn = ak['abnehmen']
    for name, qx, qy, qz in quader:
        if name not in ('REF_Akkuplatte', 'REF_NPF750') and _quader_abstand((qx, qy, qz), abn) < 1:
            fehler.append('{} liegt im Weg, wenn der Akku abgenommen wird'.format(name))
    for ding, r in hindernisse[:3] + [('die Kabel hinter dem VL53L0X', kabel)] + [h for h in hindernisse if 'Dom' in h[0]]:
        if _quader_abstand(abn, r) < 1:
            fehler.append('Akku stößt beim Abnehmen an {}'.format(ding))
    # Deckel verschrauben (Rev. 22): Dome nicht am Schieber, an seiner Führung oder am Sensorschacht, Wand um den
    # Einsatz, Loch im Deckel neben dem Kragen
    schieber_weg = ((m['xf'], m['fuehrung_x'][1]), (-m['innen_y'], m['steg_y'][1]), (BOX_BODEN, BOX_H))
    for r in dome['raum']:
        if _quader_abstand(r, schieber_weg) < 1 or _quader_abstand(r, schacht) < 1 or _quader_abstand(r, kabel) < 1:
            fehler.append('Dom für die Gewindeeinsätze stößt an Schieber, Führung oder Sensorschacht')
        if r[0][1] > m['hinten'] + 1e-6:
            fehler.append('Dom für die Gewindeeinsätze ragt in die Rückwand')
    if min(EINSATZ_DOM[0], EINSATZ_DOM[1]) - EINSATZ[0] < 4.0 - 1e-6:
        fehler.append('Wand um den Gewindeeinsatz unter 2 mm (EINSATZ_DOM)')
    if EINSATZ_TIEFE < EINSATZ[1] + 1.0:
        fehler.append('Sackloch für den Gewindeeinsatz zu kurz')
    # Kragen des Deckels: ein Streifen KRAGEN_B breit, SPIEL_LOCKER / 2 innerhalb der Wände
    k = SPIEL_LOCKER / 2
    kragen_y = m['innen_y'] - k - KRAGEN_B           # Innenkante des Kragens an den Seiten
    kragen_x = (m['xf'] + k + KRAGEN_B, m['hinten'] - k - KRAGEN_B)
    for xm, ym in dome['punkte']:
        if abs(ym) + DECKEL_LOCH / 2 > kragen_y - 0.5 or not (kragen_x[0] + 0.5 < xm - DECKEL_LOCH / 2 and
                                                             xm + DECKEL_LOCH / 2 < kragen_x[1] - 0.5):
            fehler.append('Loch im Deckel trifft den Kragen')
    (xv, _), (xh, _) = dome['punkte'][0], dome['punkte'][2]
    zeilen.append('Deckel verschraubt: vier Einschmelzgewinde M3 ({:.1f} lang, Bohrung Ø {:.1f}, {:.1f} tief) oben in Domen an '
                  'den Seitenwänden, {:.0f} und {:.0f} mm hinter der Innenseite der Vorderwand, {:.2f} mm neben der Wand. Dome '
                  '{:.0f} x {:.1f} mm, oben {:.1f} mm über dem Boden (unter dem Kragen), unten 45° schräg bis {:.0f} mm. '
                  'Schrauben {} durch Löcher Ø {:.1f} im Deckel'.format(
                      EINSATZ[1], EINSATZ[0], EINSATZ_TIEFE, xv - m['xf'], xh - m['xf'], EINSATZ_DOM[1] / 2,
                      EINSATZ_DOM[0], EINSATZ_DOM[1], dome['z_oben'], dome['z_unten'], SCHRAUBE_DECKEL, DECKEL_LOCH))
    # nötige Innentiefe: alles, was vorn in Höhe und Breite des Akkus liegt, plus Abnehmen plus Stapel
    vorn = [kabel] + [r for _, r in hindernisse[:3]] + [(qx, qy, qz) for name, qx, qy, qz in quader
                                                        if name not in ('REF_Akkuplatte', 'REF_NPF750')]
    bis = max([m['xf']] + [r[0][1] for r in vorn if r[0][1] < abn[0][0] + 1 and
                           _quader_abstand(((0, 1), r[1], r[2]), ((0, 1), abn[1], abn[2])) < 1])
    noetig = bis - m['xf'] + 1.0 + AKKU_ABNEHMEN + AKKU_STAPEL
    frei_y = (pl[1][0] + m['innen_y'], m['innen_y'] - pl[1][1])
    zeilen.append('Akkuplatte {:.0f} x {:.0f} x {:.0f} mm (mit NP-F750 {:.0f} mm dick) hochkant an der Rückwand, '
                  'Unterkante {:.0f} mm über dem Boden auf zwei Stützen, M6-Schraube von außen durch die Rückwand, '
                  'Loch Ø {:.1f} bei y = {:.0f}, z = {:.0f} mm. Daneben frei: links {:.1f}, rechts {:.1f} mm '
                  '(aus Sicht der Katze)'.format(AKKUPLATTE[0], AKKUPLATTE[1], AKKUPLATTE[2],
                                                                 AKKU_STAPEL, AKKUPLATTE_UNTEN, M6_LOCH, ly, lz,
                                                                 frei_y[1], frei_y[0]))
    zeilen.append('Box innen {:.0f} mm tief, nötig mindestens {:.0f} mm: Kabel hinter dem VL53L0X bis {:.0f} mm, '
                  '{:.0f} mm zum Abnehmen, Platte mit Akku {:.0f} mm'.format(
                      BOX_INNEN_X, noetig, bis - m['xf'], AKKU_ABNEHMEN, AKKU_STAPEL))
    if BOX_INNEN_X < noetig - 1e-6:
        fehler.append('Box zu kurz für die Akkuplatte: innen {:.0f} mm, nötig {:.0f} mm (BOX_INNEN_X)'.format(
            BOX_INNEN_X, noetig))
    # Seitenwände
    wand_l = m['wand_x'][1] - m['wand_x'][0]
    zeilen.append('Seitenwände: {:.0f} mm lang, {:.0f} mm hoch. Gang {:.0f} mm breit und {:.0f} mm tief (vom '
                  'Anfang der Wände bis zur Box), je zwei Schwalbenschwänze vorn an der Box'.format(
                      wand_l, WAND_H, GANG_B, m['box_x'][0] - m['wand_x'][0]))
    if m['wand_x'][0] > xb - NAPF_OBEN_D / 2:
        fehler.append('Seitenwände decken den Napf seitlich nicht ganz ab')
    if m['wand_x'][1] > m['box_x'][1]:
        fehler.append('Seitenwände länger als die Box')
    if max(m['schwalbe_x']) + SCHWALBE[1] / 2 > m['wand_x'][1] - 4:
        fehler.append('Schwalbenschwanz zu dicht am Ende der Wand')
    if m['gang_y'] - SOCKEL_B / 2 < 5:
        fehler.append('Gang zwischen den Seitenwänden kaum breiter als der Sockel')
    if m['gang_y'] - NAPF_OBEN_D / 2 < 10:
        fehler.append('Napf zu dicht an den Seitenwänden')
    if m['gang_y'] - (SOCKEL_B / 2 + SCHWALBE[2] + SCHWALBE_SPIEL + 0.1) < 3:
        fehler.append('Füllstück hinter der Schwalbenschwanznut zu dünn')
    for xs in m['schwalbe_x']:
        if min(xs - m['box_x'][0], m['box_x'][1] - xs) - SCHWALBE[1] / 2 < BOX_ECKE_R + 1:
            fehler.append('Schwalbenschwanz zu dicht an der Boxecke')
    if m['schwalbe_x'][1] - m['schwalbe_x'][0] < 40:
        fehler.append('Schwalbenschwänze zu dicht beieinander, die Wand wackelt')
    gs = seite_wand(m)
    if seite_art() == '97':
        _pruefen_seite(m, zeilen, fehler)
    elif seite_art() == 'rund':
        _pruefen_seite_rund(m, zeilen, fehler)
    if gs and SOCKEL in ('tor', 'keil', 'ring', 'geneigt'):
        zeilen.append('Antenne in der Seitenwand: Für den Test Sockel_flach (Nut leer) oder Sockel_rund (ohne Ring) aufstellen, '
                      'beide sind gedruckt, für beide Wände denselben. Der Sockel dieses Dokuments ({}) wird dafür nicht '
                      'gebraucht, er verändert, wo die Katze den Nacken hat'.format(SOCKEL))
    elif gs:
        zeilen.append('Antenne in der Seitenwand: Sockel_{} ohne Antenne aufstellen, in der Station steckt nur eine '
                      'Antenne'.format(SOCKEL))
    wand_vorn = gs['wand_x'][0] if gs else m['wand_x'][0]
    winkel = math.degrees(math.atan2(m['gang_y'], m['sensor_x'] - wand_vorn))
    if winkel < SENSOR_FOV / 2 + 5:
        fehler.append('Seitenwände im Sichtfeld des VL53L0X')
    # Bauraum
    ax0, ax1, ay0, ay1 = m['ad_aussen']
    if SOCKEL == 'geneigt':
        g = schraeg(m)
        sockel = {'Sockel_geneigt': (m['L'] - g['x_vorn'], g['grat'][1], SOCKEL_B)}   # auf der Seite gedruckt
    elif SOCKEL == 'tor':
        g = tor(m)
        # auf der Vorderseite des Tors liegend gedruckt: Grundfläche = Tor, Höhe = Länge des Sockels
        sockel = {'Sockel_tor': (2 * g['halb'], g['oben'], m['L'] - g['x0']),
                  'Antennendeckel_tor': (2 * g['va'], g['va'] + g['zc'], ANT_DECKEL_D)}
    elif SOCKEL == 'keil':
        g = keil(m)
        sockel = {'Sockel_keil': (m['L'] - g['x_vorn'], 2 * g['breite'], g['kamm']),
                  'Antennendeckel_keil': (2 * g['va'], 2 * g['va'], ANT_DECKEL_D)}
    elif SOCKEL == 'ring':
        g = ring(m)
        sockel = {'Sockel_ring': (m['L'] - g['x_vorn'], 2 * g['rs'], g['stuetzen_oben']),
                  'Antennentraeger': (2 * g['r_aus'], 2 * g['ohr_v'][1], g['dicke']),
                  'Antennendeckel_ring': (2 * g['va'], 2 * g['va'], ANT_DECKEL_D)}
    elif SOCKEL == 'rund':
        g = rund(m)
        sockel = {'Sockel_rund': (m['L'] - g['x_vorn'], 2 * g['rs'], g['h']),
                  'Antennendeckel_rund': (g['zunge'][1] - (g['xc'] - g['va']), 2 * g['va'], ANT_DECKEL_D)}
    else:
        sockel = {'Sockel_flach': (L, SOCKEL_B, SOCKEL_H),
                  'Antennendeckel': (m['ad_zunge'][1] - ax0, ay1 - ay0, ANT_DECKEL_D)}
    x_anfang = min(wand_vorn, g['x_vorn'] if SOCKEL != 'flach' else 0.0)   # vorderstes Teil
    teile = dict(sockel, **{
        'Elektronikbox': (m['box_x'][1] - m['box_x'][0] + LASCHE_L, SOCKEL_B + 2 * SCHWALBE[2], BOX_H),
        'Elektronikbox_Schieber': (m['schieber_z'][1] - m['schieber_z'][0], sy1 - sy0, SCHIEBER_D),   # flach
        'Seitenwand': (wand_l, WAND_H, WAND_D + m['fuell_y'][1] - m['fuell_y'][0]),   # flach gedruckt
    })
    if gs:
        name = {'97': 'Seitenwand_links_antenne', 'rund': 'Seitenwand_links_rund'}[gs['art']]
        teile[name] = (gs['wand_x'][1] - gs['wand_x'][0], gs['wand_h'], gs['wand_d'] + m['fuell_y'][1] - m['fuell_y'][0])
        teile[{'97': 'Antennendeckel_seite', 'rund': 'Antennendeckel_seite_rund'}[gs['art']]] = (
            gs['v_x'][1] - gs['v_x'][0], gs['v_z'][1] - gs['v_z'][0], ANT_DECKEL_D)
    for name, g in teile.items():
        if max(g[0], g[1]) > BAURAUM_MM - 6:
            fehler.append('{} passt nicht auf den A1 ({:.0f} x {:.0f} mm)'.format(name, g[0], g[1]))
        if g[2] > BAURAUM_MM - 6:
            fehler.append('{} zu hoch für den A1 ({:.0f} mm)'.format(name, g[2]))
    zeilen.append('Gesamt {:.0f} x {:.0f} mm mit Seitenwänden, Box {:.0f} mm hoch'.format(
        m['box_x'][1] - x_anfang, GANG_B + WAND_D + (gs['wand_d'] if gs else WAND_D), BOX_H))
    return zeilen, fehler


# =============================================================================
# Passprobe (ohne Fusion): Ausschnitte der Passungen mit den Maßen der Station
# =============================================================================
# Jedes Teil ist eine Liste von Schritten in Koordinaten der Station, der erste Schritt
# ('neu') erzeugt den Körper. Druckrichtung wie bei der Station: alles wie modelliert,
# nur Probe_Schwalbe_Wand im Slicer wie die Seitenwand mit der Außenseite aufs Bett.
#   ('quader', x0, x1, y0, y1, z0, z1, wie)       wie: 'neu', 'dazu', 'weg'
#   ('rundquader', x0, x1, y0, y1, z0, z1, r, 'neu')
#   ('prisma', punkte_xy, z0, z1, wie)
#   ('zylinder', cx, cy, d, z0, z1, wie)
#   ('rahmen', aussen, innen, r_aussen, r_innen, z0, z1, wie)   aussen, innen = (x0, x1, y0, y1)
#   ('runden_unten', r)                            Unterkanten gegen den Elefantenfuß

PROBE_HOEHE = 35.0             # Führungen und Schwalbenschwanz
PROBE_SCHIEBER = ((1.8, 1), (2.0, 2), (2.2, 3))   # Dicke, Zahl der Kerben zum Erkennen
PROBE_SCHIEBER_L = 50.0
PROBE_DECKEL = (40.0, 30.0)    # Außenmaß der Vertiefung für den Antennendeckel
PROBE_ABSTAND = 8.0            # zwischen den Teilen auf dem Druckbett


def _probe_fuehrung(m):
    """Ecke vorn rechts der Box: Boden, Vorderwand, Seitenwand und die zwei Führungen."""
    x0, xf = m['box_x'][0], m['xf']
    fx0, fx1 = m['fuehrung_x']
    sy0, sy1 = m['schieber_y']
    yi, h = m['innen_y'], PROBE_HOEHE
    ya, yb = -SOCKEL_B / 2, m['steg_y'][1] + 2.0
    xt = fx1 + 3.0
    zf = BOX_BODEN - 0.01
    return [('quader', x0, xt, ya, yb, 0.0, BOX_BODEN, 'neu'),
            ('quader', x0, xf, ya, yb, 0.0, h, 'dazu'),
            ('quader', x0, xt, ya, -yi, 0.0, h, 'dazu'),
            ('quader', fx0, fx1, -yi - 0.01, sy0 + FUEHRUNG_GRIFF, zf, h, 'dazu'),
            ('quader', xf - 0.01, fx1, m['steg_y'][0], m['steg_y'][1], zf, h, 'dazu'),
            ('quader', fx0, fx1, sy1 - FUEHRUNG_GRIFF, m['steg_y'][1], zf, h, 'dazu'),
            ('runden_unten', KANTE_UNTEN_R)]


def _probe_schieber(m, dicke, kerben):
    """Streifen so breit wie der Schieber, flach gedruckt. Kerben an einem Ende zum Erkennen."""
    breite = m['schieber_y'][1] - m['schieber_y'][0]
    lang = PROBE_SCHIEBER_L
    ops = [('quader', 0.0, lang, 0.0, breite, 0.0, dicke, 'neu')]
    for i in range(kerben):
        ops.append(('quader', lang - 2.0, lang + 1.0, 5.0 + 4.0 * i, 7.0 + 4.0 * i, -1.0, dicke + 1.0, 'weg'))
    return ops


def _probe_schacht(m):
    """Mitte der Vorderwand mit dem Schacht für den VL53L0X, Anschlag kurz über dem Boden."""
    x0, xf = m['box_x'][0], m['xf']
    w, h, d = SENSOR_PLATINE
    sx0 = m['schlitz_x'][0]
    s0, s1 = m['schiene_x']
    wy, sy, fy = m['wange_y'], m['schlitz_y'], m['fenster_y']
    rand = wy + 4.0
    z_stop = BOX_BODEN + 3.0
    hoehe = z_stop + h + 8.0
    zf = BOX_BODEN - 0.01
    ops = [('quader', x0, s1 + 3.0, -rand, rand, 0.0, BOX_BODEN, 'neu'),
           ('quader', x0, xf, -rand, rand, 0.0, hoehe, 'dazu')]
    for vz in (1, -1):
        ya, yb = sorted((vz * sy, vz * wy))
        ops.append(('quader', sx0 - 0.01, s1, ya, yb, zf, hoehe, 'dazu'))
        ya, yb = sorted((vz * fy, vz * (sy + 0.01)))
        ops.append(('quader', s0, s1, ya, yb, zf, hoehe, 'dazu'))
    ops.append(('quader', sx0 - 0.01, s1, -wy, wy, zf, z_stop, 'dazu'))
    ops.append(('quader', x0 - 1.0, sx0 + 0.01, -fy, fy, z_stop + SENSOR_FENSTER_UNTEN, hoehe + 1.0, 'weg'))
    ops.append(('runden_unten', KANTE_UNTEN_R))
    return ops


def _probe_schwalbe_box(m):
    """Stück der linken Boxseite mit der vorderen Schwalbenschwanz-Leiste, innen ein Fuß."""
    xs, yi, h = m['schwalbe_x'][0], m['innen_y'], PROBE_HOEHE
    return [('quader', xs - 15.0, xs + 15.0, yi - 8.0, SOCKEL_B / 2, 0.0, BOX_BODEN, 'neu'),
            ('quader', xs - 15.0, xs + 15.0, yi, SOCKEL_B / 2, 0.0, h, 'dazu'),
            ('prisma', schwalbe_leiste(xs, 1), 0.0, h, 'dazu'),
            ('runden_unten', KANTE_UNTEN_R)]


def _probe_schwalbe_wand(m):
    """Stück der linken Seitenwand mit Füllstück und Nut (wie eingebaut, flach drucken)."""
    xs, gy, h = m['schwalbe_x'][0], m['gang_y'], PROBE_HOEHE
    return [('quader', xs - 15.0, xs + 15.0, gy, gy + WAND_D, 0.0, h, 'neu'),
            ('quader', xs - 15.0, xs + 15.0, m['fuell_y'][0], gy + 0.5, 0.0, h, 'dazu'),
            ('prisma', schwalbe_nut(xs, 1), -1.0, h + 1.0, 'weg')]


def _probe_rahmenmasse(m):
    """Vertiefung des Antennendeckels im Kleinen: gleiche Bandbreite und Radien wie am Sockel."""
    lx, ly = PROBE_DECKEL
    band = (m['nut_a'] - m['nut_i']) / 2 + 2 * ANT_DECKEL_RAND
    return (0.0, lx, 0.0, ly), (band, lx - band, band, ly - band)


def _probe_vertiefung(m):
    """Platte mit der Vertiefung auf der Unterseite (wie der Sockel: Unterseite aufs Bett)."""
    (ax0, ax1, ay0, ay1), innen = _probe_rahmenmasse(m)
    ym = (ay0 + ay1) / 2
    rand = 6.0
    return [('rundquader', ax0 - GRIFF_L - rand, ax1 + rand, ay0 - rand, ay1 + rand, 0.0, 4.0, ECKE_R, 'neu'),
            ('rahmen', (ax0, ax1, ay0, ay1), innen, m['ad_r'][0], m['ad_r'][1], -1.0, ANT_DECKEL_D, 'weg'),
            ('quader', ax0 - GRIFF_L, ax0 + 1.0, ym - GRIFF_B / 2, ym + GRIFF_B / 2, -1.0, ANT_DECKEL_D, 'weg'),
            ('runden_unten', KANTE_UNTEN_R)]


def _probe_deckel(m):
    """Rahmen mit Klemmrippen wie der Antennendeckel. Links die Kerbe der Platte, dort keine Rippe."""
    (ax0, ax1, ay0, ay1), (ix0, ix1, iy0, iy1) = _probe_rahmenmasse(m)
    sp = ANT_DECKEL_SPIEL
    k = ANT_DECKEL_RIPPE_D / 2 - ANT_DECKEL_PRESS
    hoehe = ANT_DECKEL_D - 0.05
    xm = (ax0 + ax1) / 2
    y1, y2 = ay0 + (ay1 - ay0) / 4, ay1 - (ay1 - ay0) / 4
    ops = [('rahmen', (ax0 + sp, ax1 - sp, ay0 + sp, ay1 - sp), (ix0 - sp, ix1 + sp, iy0 - sp, iy1 + sp),
            m['ad_r'][0] - sp, m['ad_r'][1] + sp, 0.0, hoehe, 'neu')]
    for x, y in ((ax0 + k, y1), (ax0 + k, y2), (ax1 - k, y1), (ax1 - k, y2), (xm, ay0 + k), (xm, ay1 - k)):
        ops.append(('zylinder', x, y, ANT_DECKEL_RIPPE_D, 0.0, hoehe, 'dazu'))
    ops.append(('runden_unten', 0.3))
    return ops


def passprobe_teile(m):
    """Alle Teile der Passprobe: (Name, Schritte)."""
    teile = [('Probe_Fuehrung', _probe_fuehrung(m))]
    for dicke, kerben in PROBE_SCHIEBER:
        teile.append(('Probe_Schieber_{:.1f}'.format(dicke).replace('.', '_'), _probe_schieber(m, dicke, kerben)))
    teile += [('Probe_Sensorschacht', _probe_schacht(m)),
              ('Probe_Schwalbe_Box', _probe_schwalbe_box(m)),
              ('Probe_Schwalbe_Wand', _probe_schwalbe_wand(m)),
              ('Probe_Vertiefung', _probe_vertiefung(m)),
              ('Probe_Antennendeckel', _probe_deckel(m))]
    return teile


def _probe_rechteck(ops):
    """Grundfläche (x0, x1, y0, y1) der Schritte, die Material ergeben."""
    xs, ys = [], []
    for op in ops:
        art, wie = op[0], op[-1]
        if wie not in ('neu', 'dazu'):
            continue
        if art in ('quader', 'rundquader'):
            xs += [op[1], op[2]]
            ys += [op[3], op[4]]
        elif art == 'prisma':
            xs += [p[0] for p in op[1]]
            ys += [p[1] for p in op[1]]
        elif art == 'zylinder':
            xs += [op[1] - op[3] / 2, op[1] + op[3] / 2]
            ys += [op[2] - op[3] / 2, op[2] + op[3] / 2]
        elif art == 'rahmen':
            xs += [op[1][0], op[1][1]]
            ys += [op[1][2], op[1][3]]
    return min(xs), max(xs), min(ys), max(ys)


def passprobe_anordnen(m, breite_max=200.0):
    """Teile in Reihen nebeneinander legen: Liste (Name, Schritte, dx, dy), Gesamtgröße."""
    aus, x, y, reihe = [], 0.0, 0.0, 0.0
    for name, ops in passprobe_teile(m):
        x0, x1, y0, y1 = _probe_rechteck(ops)
        bx, by = x1 - x0, y1 - y0
        if x > 0 and x + bx > breite_max:
            x, y, reihe = 0.0, y + reihe + PROBE_ABSTAND, 0.0
        aus.append((name, ops, x - x0, y - y0))
        x += bx + PROBE_ABSTAND
        reihe = max(reihe, by)
    gross_x = max(dx + _probe_rechteck(ops)[1] for _, ops, dx, _ in aus)
    gross_y = max(dy + _probe_rechteck(ops)[3] for _, ops, _, dy in aus)
    return aus, (gross_x, gross_y)


def passprobe_pruefen(m):
    """Übersicht der Passprobe und ob alles auf das Druckbett passt."""
    zeilen, fehler = [], []
    teile, (gx, gy) = passprobe_anordnen(m)
    dicken = ' / '.join('{:.1f}'.format(d) for d, _ in PROBE_SCHIEBER)
    zeilen.append('Passprobe: {} Teile auf {:.0f} x {:.0f} mm. Führungen mit Schlitz {:.1f} mm '
                  '(SCHIEBER_SPIEL {:.1f}), Schieberstreifen {} mm (Kerben 1 / 2 / 3), Sensorschacht, '
                  'Schwalbenschwanz (SCHWALBE_SPIEL {:.2f} je Flanke), Antennendeckel (ANT_DECKEL_PRESS {:.2f})'.format(
                      len(teile), gx, gy, SCHIEBER_D + SCHIEBER_SPIEL, SCHIEBER_SPIEL, dicken, SCHWALBE_SPIEL,
                      ANT_DECKEL_PRESS))
    if max(gx, gy) > BAURAUM_MM - 6:
        fehler.append('Passprobe passt nicht auf den A1 ({:.0f} x {:.0f} mm)'.format(gx, gy))
    rechtecke = [(n, _probe_rechteck(o), dx, dy) for n, o, dx, dy in teile]
    for i, (n1, (a0, a1, b0, b1), dx1, dy1) in enumerate(rechtecke):
        for n2, (c0, c1, d0, d1), dx2, dy2 in rechtecke[i + 1:]:
            if _rechteck_abstand(((a0 + dx1, a1 + dx1), (b0 + dy1, b1 + dy1)),
                                 ((c0 + dx2, c1 + dx2), (d0 + dy2, d1 + dy2))) < 2:
                fehler.append('Passprobe: {} und {} liegen zu dicht'.format(n1, n2))
    return zeilen, fehler


# =============================================================================
# Fusion
# =============================================================================

if adsk:
    NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
    WEG = adsk.fusion.FeatureOperations.CutFeatureOperation


def pt(x, y, z):
    """mm -> Point3D (cm)"""
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Material im Design -> (Dichte in g/cm³, Suchnamen in den Fusion-Bibliotheken).
# Fusion zeigt Material- und Eigenschaftsnamen in der Sprache der Oberfläche,
# deshalb englische und deutsche Suchnamen (Reihenfolge = Vorrang). Leere Liste:
# eigenes Material als Kopie von MATERIAL_BASIS (PLA, PETG, ...). Wird ein
# Bibliotheksmaterial nicht gefunden, entsteht es ebenso als Kopie. Die Dichte
# wird immer auf den Tabellenwert gestellt und am ersten Körper nachgemessen
# (Masse / Volumen, beides in der API in kg und cm³ dokumentiert). Damit stimmt
# die Masse auch dann, wenn die Optik nicht passt. Alles, was nicht wie geplant
# lief, steht im Validierungsbericht mit "!" ganz oben.
# Ändern nur über `python3 cad/standardbloecke.py --von <Skript>` (übernimmt den
# Block in alle Skripte und testet ihn ohne Fusion).
MATERIALIEN = {
    'PLA':           (1.24, []),
    'PETG':          (1.27, []),
    'Polycarbonat':  (1.20, []),
    'Spanplatte':    (0.65, []),
    'Birke-Multiplex': (0.70, []),
    'GFK':           (1.90, []),
    'ABS Plastic':   (1.06, ['ABS Plastic', 'ABS-Kunststoff', 'Kunststoff ABS', 'Plastic ABS', 'ABS']),
    'Copper':        (8.96, ['Copper', 'Kupfer']),
    'Ceramic':       (2.40, ['Ceramic', 'Keramik', 'Porcelain', 'Porzellan']),
    'Glass':         (2.50, ['Glass', 'Glas']),
    'Aluminum 6061': (2.70, ['Aluminum 6061', 'Aluminium 6061', 'Aluminum', 'Aluminium']),
    'Steel':         (7.85, ['Steel', 'Stahl']),
}
MATERIAL_BASIS = 'ABS Plastic'        # Vorlage für Kopien
DICHTE_ID = 'structural_Density'      # ID der Dichte (ihr Name ist übersetzt)
_MAT = {'index': None, 'bibliotheken': '', 'status': {}, 'warnungen': []}


def material_zuweisen(app, design, ziel, name):
    """Setzt das Material `name` (Schlüssel aus MATERIALIEN oder ein Name aus der
    Bibliothek) auf `ziel` (BRepBody oder Component). Gibt das Material zurück,
    None nur, wenn gar keins zugewiesen werden konnte. Bricht nie ab, Probleme
    stehen im Validierungsbericht."""
    try:
        mat = _mat_im_design(design, name)
        neu = mat is None
        if neu:
            mat = _material_anlegen(app, design, ziel, name)
            if mat is None:
                return None
        elif name not in _MAT['status']:
            _MAT['status'][name] = 'war schon im Design'
        ziel.material = mat
        if neu:
            _dichte_einstellen(mat, ziel, name)
        return mat
    except Exception as e:
        _mat_warnung('! {}: Zuweisung gescheitert ({}), Fusion-Standard bleibt'.format(name, e))
        return None


def _material_anlegen(app, design, ziel, name):
    """Kopiert das Material aus der Bibliothek ins Design, sonst eine Kopie der Vorlage."""
    dichte, suchnamen = MATERIALIEN.get(name, (None, [name]))
    if suchnamen:
        treffer = _bibliotheksmaterial(app, suchnamen)
        if treffer:
            _MAT['status'][name] = "'{}' aus {}".format(treffer[0].name, treffer[1])
            return design.materials.addByCopy(treffer[0], name)
        if dichte is None:
            _mat_warnung('! {}: weder in MATERIALIEN noch in der Bibliothek, Fusion-Standard bleibt. '
                         'Bibliotheken: {}'.format(name, _MAT['bibliotheken']))
            return None
    vorlage = _bibliotheksmaterial(app, MATERIALIEN[MATERIAL_BASIS][1])
    if vorlage:
        herkunft = "Kopie von '{}' aus {}".format(vorlage[0].name, vorlage[1])
        vorlage = vorlage[0]
    else:
        vorlage = ziel.material         # Bibliothek unbrauchbar: bisheriges Material kopieren
        herkunft = "Kopie von '{}' (Material des Körpers)".format(vorlage.name)
        _mat_warnung('! {} nicht in der Bibliothek gefunden, Kopien entstehen aus dem Fusion-Standard '
                     '(Masse stimmt, Optik nicht). Bibliotheken: {}'.format(MATERIAL_BASIS, _MAT['bibliotheken']))
    if suchnamen:
        _mat_warnung('{} nicht in der Bibliothek (gesucht: {}), stattdessen {}. Masse stimmt, Optik nicht.'.format(
            name, ', '.join(suchnamen), herkunft))
        if _MAT['index']:
            _mat_warnung('   Bibliotheken: {}. Materialnamen z. B.: {}'.format(_MAT['bibliotheken'], _mat_beispiele()))
    _MAT['status'][name] = herkunft
    return design.materials.addByCopy(vorlage, name)


def _dichte_einstellen(mat, ziel, name):
    """Stellt die Dichte auf den Tabellenwert: am Körper messen, dann im Verhältnis
    skalieren. So ist die Einheit der Eigenschaft egal."""
    soll = MATERIALIEN.get(name, (None,))[0]
    if soll is None:
        return
    try:
        prop, ist = _dichte_eigenschaft(mat), _dichte(ziel.physicalProperties)
        if prop is None or not ist:
            raise ValueError('keine Dichte-Eigenschaft' if prop is None else 'Körper ohne Masse oder Volumen')
        if abs(ist / soll - 1) > 0.005:
            prop.value = prop.value * soll / ist
            _MAT['status'][name] += ', Dichte {:.2f} -> {:.2f} g/cm³'.format(ist, soll)
    except Exception as e:
        _mat_warnung('! {}: Dichte nicht einstellbar ({}), Masse prüfen'.format(name, e))


def _dichte_eigenschaft(mat):
    props = mat.materialProperties
    try:
        p = props.itemById(DICHTE_ID)
    except Exception:
        p = None
    for i in range(0 if p else props.count):
        q = props.item(i)
        if 'density' in (q.id or '').lower() or (q.name or '').lower() in ('density', 'dichte'):
            p = q
            break
    return adsk.core.FloatProperty.cast(p) if p else None


def _dichte(pp):
    """Dichte in g/cm³ aus den physikalischen Eigenschaften (Masse kg, Volumen cm³)."""
    return pp.mass * 1000.0 / pp.volume if pp.volume > 1e-9 else None


def _mat_im_design(design, name):
    try:
        return design.materials.itemByName(name)
    except Exception:
        return None


def _mat_norm(text):
    """Kleinbuchstaben, Satzzeichen als Leerzeichen: 'ABS-Kunststoff' -> 'abs kunststoff'."""
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in str(text).lower()).split())


def _bibliotheksindex(app):
    """Alle Materialien aller geladenen Bibliotheken, einmal je Lauf gelesen."""
    if _MAT['index'] is None:
        _MAT['index'], info = [], []
        try:
            libs = app.materialLibraries
            for k in range(libs.count):
                lib = libs.item(k)
                try:
                    mats, nativ = lib.materials, bool(lib.isNative)
                    for i in range(mats.count):
                        m = mats.item(i)
                        _MAT['index'].append((_mat_norm(m.name), m, "'{}'".format(lib.name), nativ))
                    info.append("'{}' ({} Materialien{})".format(lib.name, mats.count,
                                                                ', mitgeliefert' if nativ else ''))
                except Exception as e:
                    info.append("'{}' (nicht lesbar: {})".format(lib.name, e))
        except Exception as e:
            info.append('materialLibraries nicht lesbar: {}'.format(e))
        _MAT['bibliotheken'] = ', '.join(info) or 'keine geladen'
    return _MAT['index']


def _bibliotheksmaterial(app, suchnamen):
    """(Material, Bibliothek) zum ersten passenden Suchnamen oder None. Je Suchname:
    gleicher Name (ohne Groß-/Kleinschreibung und Satzzeichen), dann alle Wörter
    enthalten, dann (ab 5 Zeichen) als Teilwort. Mitgelieferte Bibliotheken und
    kürzere Namen gehen vor ('Copper' vor 'Copper Alloy')."""
    index = _bibliotheksindex(app)
    for s in suchnamen:
        n = _mat_norm(s)
        w = set(n.split())
        for passt in (lambda m: m == n, lambda m: w <= set(m.split()), lambda m: len(n) >= 5 and n in m):
            treffer = [e for e in index if passt(e[0])]
            if treffer:
                e = min(treffer, key=lambda e: (not e[3], len(e[0]), e[0]))
                return e[1], e[2]
    return None


def _mat_beispiele(anzahl=15):
    """Einige Materialnamen der Bibliotheken, damit man Sprache und Schreibweise sieht."""
    namen = sorted(set(e[1].name for e in _MAT['index']))
    return ', '.join(namen[:anzahl]) + (', ...' if len(namen) > anzahl else '')


def _mat_warnung(text):
    if text not in _MAT['warnungen']:
        _MAT['warnungen'].append(text)


def material_pruefen(koerper, pp):
    """Für den Validierungsbericht: ('Material Dichte', Problem oder None)."""
    try:
        name, dichte = koerper.material.name, _dichte(pp)
        text = '{} {}'.format(name, '(ohne Volumen)' if dichte is None else '{:.2f} g/cm³'.format(dichte))
        soll = MATERIALIEN.get(name, (None,))[0]
        if name not in _MAT['status']:
            return text, 'kein Material zugewiesen, Fusion-Standard'
        if soll and dichte is not None and abs(dichte / soll - 1) > 0.03:
            return text, 'Dichte {:.2f} statt {:.2f} g/cm³'.format(dichte, soll)
        return text, None
    except Exception as e:
        return 'Material ?', 'Material nicht lesbar ({})'.format(e)


def material_zusammenfassung(probleme):
    """(Warnzeilen für den Kopf, Herkunft für den Schluss) des Berichts. Setzt den
    Stand danach zurück, damit ein neuer Lauf frisch beginnt."""
    warnungen = list(_MAT['warnungen'])
    if probleme:
        warnungen.append('! {} Körper mit falscher Dichte oder ohne Material:'.format(len(probleme)))
        warnungen += ['   ' + p for p in probleme[:12]] + (['   ...'] if len(probleme) > 12 else [])
    herkunft = ['Materialien: ' + '; '.join('{} = {}'.format(n, t) for n, t in sorted(_MAT['status'].items()))
                ] if _MAT['status'] else []
    _MAT.update(index=None, bibliotheken='', status={}, warnungen=[])
    return warnungen, herkunft
# -----------------------------------------------------------------------------

# --- Validierung (Standardblock, in jedem Skript identisch) -------------------
def validierungs_bericht(app, design, ui, hinweise=None):
    """Meldet am Skriptende alle Körper mit Masse, Material, Dichte und Abmessungen
    per messageBox. Materialprobleme (Zeilen mit "!") stehen ganz oben, woher die
    Materialien kommen, ganz unten. Scheitert nie – Validierung darf das Skript
    nicht abbrechen."""
    try:
        zeilen, probleme = [], []
        comps = design.allComponents
        for k in range(comps.count):
            comp = comps.item(k)
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                bb = b.boundingBox
                gr = ((bb.maxPoint.x - bb.minPoint.x) * 10,
                      (bb.maxPoint.y - bb.minPoint.y) * 10,
                      (bb.maxPoint.z - bb.minPoint.z) * 10)
                praefix = '' if comps.count == 1 else comp.name + ' > '
                status = '' if b.isLightBulbOn else '  [ausgeblendet]'
                pp = b.physicalProperties
                mat, problem = material_pruefen(b, pp)
                if problem:
                    probleme.append('{}{}: {} ({})'.format(praefix, b.name, problem, mat))
                zeilen.append('{}{}: {:.1f} g, {}, {:.0f} x {:.0f} x {:.0f} mm{}'.format(
                    praefix, b.name, pp.mass * 1000, mat, gr[0], gr[1], gr[2], status))
        warnungen, herkunft = material_zusammenfassung(probleme)
        kopf = ['{} (Rev. {})'.format(SKRIPT_NAME, REVISION), '']
        if warnungen:
            kopf += warnungen + ['']
        zeilen = kopf + zeilen
        if hinweise:
            zeilen += [''] + list(hinweise)
        if herkunft:
            zeilen += [''] + herkunft
        ui.messageBox('\n'.join(zeilen), 'Validierung')
    except:
        pass
# -----------------------------------------------------------------------------


def _senkrecht(kante, tol=0.005):
    """True für Kanten parallel zu z (beide Endpunkte mit gleichem x und y)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.x - b.x) < tol and abs(a.y - b.y) < tol and abs(a.z - b.z) > tol


def _parallel_y(kante, tol=0.005):
    """True für Kanten parallel zu y (beide Endpunkte mit gleichem x und z)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.x - b.x) < tol and abs(a.z - b.z) < tol and abs(a.y - b.y) > tol


def _kante_bei(kante, z=None, x=None, y=None, tol=0.05):
    """True, wenn beide Endpunkte der Kante auf den angegebenen Koordinaten (mm) liegen."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        for soll, ist in ((z, p.z), (x, p.x), (y, p.y)):
            if soll is not None and abs(ist * 10 - soll) > tol:
                return False
    return True


def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


class Bauer:
    def __init__(self, design, root):
        self.design, self.root = design, root
        self.feats = root.features
        self.warnungen = []

    def skizze(self, name):
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        return sk

    def quader(self, name, x0, x1, y0, y1, z0, z1, op=None, koerper=None):
        """Achsparalleler Quader (mm). op None = neuer Körper."""
        sk = self.skizze(name)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(pt(x0, y0, 0), pt(x1, y1, 0))
        return self._hoch(sk, name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, name, z0, z1, op, koerper)

    def ebene_yz(self, x_mm):
        """Konstruktionsebene parallel zu YZ bei x = x_mm (Vorzeichen geprüft, wie in Teststation.py)."""
        ebenen = self.root.constructionPlanes
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.yZConstructionPlane, VI('{} mm'.format(vz * x_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.x * 10 - x_mm) < 0.01:
                e.isLightBulbOn = False
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei x = {} mm nicht anlegbar'.format(x_mm))

    def ebene_xz(self, y_mm):
        """Konstruktionsebene parallel zu XZ bei y = y_mm (Vorzeichen geprüft wie bei ebene_yz)."""
        ebenen = self.root.constructionPlanes
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.xZConstructionPlane, VI('{} mm'.format(vz * y_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.y * 10 - y_mm) < 0.01:
                e.isLightBulbOn = False
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei y = {} mm nicht anlegbar'.format(y_mm))

    def zylinder_x(self, name, cy, cz, d, x0, x1, op=None, koerper=None):
        """Waagerechter Zylinder entlang x von x0 bis x1 (mm), Mitte bei (cy, cz)."""
        xm = (x0 + x1) / 2
        sk = self.root.sketches.add(self.ebene_yz(xm))
        sk.name = name
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(xm, cy, cz)), d / 20.0)
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(x1 - x0)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def zylinder_y(self, name, cx, cz, d, y0, y1, op=None, koerper=None):
        """Waagerechter Zylinder entlang y von y0 bis y1 (mm), Mitte bei (cx, cz)."""
        ym = (y0 + y1) / 2
        sk = self.root.sketches.add(self.ebene_xz(ym))
        sk.name = name
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(cx, ym, cz)), d / 20.0)
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(y1 - y0)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def rundquader_y(self, name, x0, x1, y0, y1, z0, z1, r):
        """Quader mit gerundeten Kanten parallel zu y (Ecken in der xz-Ebene), neuer Körper."""
        k = self.quader(name, x0, x1, y0, y1, z0, z1)
        self.kanten_runden(k, _parallel_y, r, name)
        return k

    def rahmen_y(self, name, aussen, innen, r_aussen, r_innen, y0, y1):
        """Rechteckiger Rahmen in der xz-Ebene mit gerundeten Ecken, von y0 bis y1, neuer Körper.
        aussen, innen = ((x0, x1), (z0, z1))."""
        (ax0, ax1), (az0, az1) = aussen
        (ix0, ix1), (iz0, iz1) = innen
        a = self.rundquader_y(name, ax0, ax1, y0, y1, az0, az1, r_aussen)
        i = self.rundquader_y(name + '_innen', ix0, ix1, y0 - 1, y1 + 1, iz0, iz1, r_innen)
        self.abziehen(a, i)
        return a

    def rundquader(self, name, x0, x1, y0, y1, z0, z1, r):
        """Quader mit gerundeten senkrechten Kanten, neuer Körper."""
        k = self.quader(name, x0, x1, y0, y1, z0, z1)
        self.kanten_runden(k, _senkrecht, r, name)
        return k

    def ring(self, name, cx, cy, aussen, innen, r_aussen, r_innen, z0, z1):
        """Quadratischer Rahmen mit gerundeten Ecken (Form der Antenne), neuer Körper."""
        a = self.rundquader(name, cx - aussen / 2, cx + aussen / 2, cy - aussen / 2, cy + aussen / 2, z0, z1, r_aussen)
        i = self.rundquader(name + '_innen', cx - innen / 2, cx + innen / 2, cy - innen / 2, cy + innen / 2,
                            z0 - 1, z1 + 1, r_innen)
        self.abziehen(a, i)
        return a

    def rahmen(self, name, aussen, innen, r_aussen, r_innen, z0, z1):
        """Rechteckiger Rahmen mit gerundeten Ecken, neuer Körper. aussen, innen = (x0, x1, y0, y1)."""
        a = self.rundquader(name, aussen[0], aussen[1], aussen[2], aussen[3], z0, z1, r_aussen)
        i = self.rundquader(name + '_innen', innen[0], innen[1], innen[2], innen[3], z0 - 1, z1 + 1, r_innen)
        self.abziehen(a, i)
        return a

    def prisma(self, name, punkte_xy, z0, z1, op=None, koerper=None):
        """Senkrechtes Prisma über einem Polygon in der xy-Ebene (mm)."""
        sk = self.skizze(name)
        linien = sk.sketchCurves.sketchLines
        ps = [pt(x, y, 0) for x, y in punkte_xy]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        return self._hoch(sk, name, z0, z1, op, koerper)

    def drehkoerper(self, name, punkte_xz, achse_x):
        """Rotationskörper um die senkrechte Achse x = achse_x (y = 0). punkte_xz: Halbschnitt
        in mm, die ersten zwei Punkte liegen auf der Achse (diese Linie ist die Drehachse)."""
        sk = self.root.sketches.add(self.root.xZConstructionPlane)
        sk.name = name
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(x, 0, z)) for x, z in punkte_xz]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        ri = self.feats.revolveFeatures.createInput(kleinstes_profil(sk), erste, NEU)
        ri.setAngleExtent(False, VI('360 deg'))
        f = self.feats.revolveFeatures.add(ri)
        f.bodies.item(0).name = name
        return f.bodies.item(0)

    def profil_xz(self, name, punkte_xz, breite, op=None, koerper=None, y_mitte=0.0):
        """Polygon in der xz-Ebene (mm), symmetrisch um y = y_mitte auf die ganze Breite extrudiert."""
        ebene = self.root.xZConstructionPlane if abs(y_mitte) < 1e-9 else self.ebene_xz(y_mitte)
        sk = self.root.sketches.add(ebene)
        sk.name = name
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(x, y_mitte, z)) for x, z in punkte_xz]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(breite)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def profil_yz(self, name, punkte_yz, laenge, x_mitte, op=None, koerper=None):
        """Polygon in einer Ebene parallel zu YZ bei x = x_mitte (mm), symmetrisch auf die Länge in x extrudiert."""
        sk = self.root.sketches.add(self.ebene_yz(x_mitte))
        sk.name = name
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(x_mitte, y, z)) for y, z in punkte_yz]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(laenge)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def kippen(self, koerper, winkel, ziel_xz):
        """Körper um die y-Achse durch den Ursprung drehen (+x geht nach unten) und seinen
        Ursprung nach (x, 0, z) schieben."""
        self.bewegen(koerper, winkel, (ziel_xz[0], 0.0, ziel_xz[1]))

    def bewegen(self, koerper, winkel, ziel):
        """Körper um die y-Achse durch den Ursprung drehen (positiver Winkel: +x geht nach unten, negativer:
        +x geht nach oben) und seinen Ursprung nach ziel = (x, y, z) in mm schieben."""
        mat = adsk.core.Matrix3D.create()
        mat.setToRotation(winkel, adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 0))
        mat.translation = adsk.core.Vector3D.create(ziel[0] / 10.0, ziel[1] / 10.0, ziel[2] / 10.0)
        menge = adsk.core.ObjectCollection.create()
        menge.add(koerper)
        try:
            mi = self.feats.moveFeatures.createInput2(menge)
            mi.defineAsFreeMove(mat)
        except:
            mi = self.feats.moveFeatures.createInput(menge, mat)
        self.feats.moveFeatures.add(mi)

    def vereinen(self, ziel, werkzeug):
        wz = adsk.core.ObjectCollection.create()
        wz.add(werkzeug)
        ci = self.feats.combineFeatures.createInput(ziel, wz)
        ci.operation = DAZU
        ci.isKeepToolBodies = False
        self.feats.combineFeatures.add(ci)

    def abziehen(self, ziel, werkzeug):
        wz = adsk.core.ObjectCollection.create()
        wz.add(werkzeug)
        ci = self.feats.combineFeatures.createInput(ziel, wz)
        ci.operation = WEG
        ci.isKeepToolBodies = False
        self.feats.combineFeatures.add(ci)

    def _hoch(self, sk, name, z0, z1, op, koerper):
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        if abs(z0) > 1e-9:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI('{} mm'.format(z0)))
        ei.setDistanceExtent(False, VI('{} mm'.format(z1 - z0)))
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def kanten_runden(self, koerper, auswahl, radius_mm, name):
        """Rundet die Kanten, für die auswahl(kante) True liefert."""
        try:
            kanten = adsk.core.ObjectCollection.create()
            for i in range(koerper.edges.count):
                k = koerper.edges.item(i)
                if auswahl(k):
                    kanten.add(k)
            if kanten.count == 0:
                return
            fi = self.feats.filletFeatures.createInput()
            fi.edgeSetInputs.addConstantRadiusEdgeSet(kanten, VI('{} mm'.format(radius_mm)), True)
            self.feats.filletFeatures.add(fi)
        except:
            self.warnungen.append('Verrundung "{}" nicht gelungen, Kanten von Hand brechen'.format(name))


def sockel_bauen(b, m):
    L, xa, xb = m['L'], m['xa'], m['xb']
    s = b.rundquader('Sockel_flach', 0, L, -SOCKEL_B / 2, SOCKEL_B / 2, 0, SOCKEL_H, ECKE_R)
    # Napfmulde oben
    b.zylinder('Sockel_Mulde', xb, 0, MULDE_D, m['mulde_boden'], SOCKEL_H + 1, WEG, s)
    # Antennennut unten (Form der Spule mit Spiel) über der Vertiefung für den Deckel,
    # die Antenne wird von unten eingelegt
    z0, z1 = m['nut_z']
    nut = b.ring('Sockel_Nut', xa, 0, m['nut_a'], m['nut_i'], m['nut_r_a'], m['nut_r_i'], z0 - 0.01, z1)
    b.abziehen(s, nut)
    # Zuleitung: Sammelkanal hinter der Nut über die ganze Seite, Kanal zur Hinterkante
    b.quader('Sockel_Sammelkanal', m['sammel_x'][0], m['sammel_x'][1], -m['nut_a'] / 2, m['nut_a'] / 2,
             z0 - 0.01, z1, WEG, s)
    b.quader('Sockel_Kanal', m['kanal_x'][0], m['kanal_x'][1], KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2,
             m['kanal_z'][0] - 0.01, m['kanal_z'][1], WEG, s)
    # Vertiefung für den Antennendeckel: Rahmen, Zunge über dem Kanal, Kerbe vorn
    vt = b.rahmen('Sockel_Deckelvertiefung', m['ad_aussen'], m['ad_innen'], m['ad_r'][0], m['ad_r'][1],
                  -1, ANT_DECKEL_D)
    for teil in ('ad_zunge', 'ad_griff'):
        x_0, x_1, y_0, y_1 = m[teil]
        b.quader('Sockel_Deckelvertiefung', x_0, x_1, y_0, y_1, -1, ANT_DECKEL_D, DAZU, vt)
    b.abziehen(s, vt)
    # Taschen für die Laschen der Box, darin je ein Zapfen
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    # Oberkanten und Rand der Mulde runden (Katze), Unterkanten gegen den Elefantenfuß
    b.kanten_runden(s, lambda k: _kante_bei(k, z=SOCKEL_H), KANTE_R, 'Sockel oben')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Sockel unten')
    return s


def sockel_rund_bauen(b, m):
    """Sockel_rund (Rev. 16): vorn halbrund um die runde Antenne, hinten gerade bis zur Box. Ringnut
    von unten über der Vertiefung für den Antennendeckel, Napfmulde, Kanal und Taschen wie beim
    flachen Sockel. Wie modelliert drucken (Unterseite aufs Bett)."""
    g = rund(m)
    L, xc, rs, h = m['L'], g['xc'], g['rs'], g['h']
    s = b.quader('Sockel_rund', xc, L, -rs, rs, 0, h)
    b.zylinder('Sockel_rund_vorn', xc, 0, 2 * rs, 0, h, DAZU, s)
    b.kanten_runden(s, lambda k: _senkrecht(k) and _kante_bei(k, x=L), ECKE_R, 'Sockel Ecken hinten')
    # Napfmulde oben
    b.zylinder('Sockel_Mulde', m['xb'], 0, MULDE_D, g['napf_boden'], h + 1, WEG, s)
    # Ringnut (Form der Antenne mit Spiel) über der Vertiefung für den Deckel, Antenne von unten einlegen
    z0, z1 = g['nut_z']
    nut = b.zylinder('Sockel_Nut', xc, 0, 2 * g['ra'], z0 - 0.01, z1)
    b.zylinder('Sockel_Nut_innen', xc, 0, 2 * g['ri'], z0 - 1, z1 + 1, WEG, nut)
    b.abziehen(s, nut)
    # Kanal der Zuleitung zur Hinterkante, so tief wie die Nut
    b.quader('Sockel_Kanal', g['kanal_x'][0], g['kanal_x'][1], KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2,
             z0 - 0.01, z1, WEG, s)
    # Vertiefung für den Antennendeckel: Ring, Zunge über dem Kanal, Kerbe vorn
    vt = b.zylinder('Sockel_Deckelvertiefung', xc, 0, 2 * g['va'], -1, ANT_DECKEL_D)
    b.zylinder('Sockel_Deckelvertiefung_innen', xc, 0, 2 * g['vi'], -2, ANT_DECKEL_D + 1, WEG, vt)
    for teil in ('zunge', 'griff'):
        x_0, x_1, y_0, y_1 = g[teil]
        b.quader('Sockel_Deckelvertiefung', x_0, x_1, y_0, y_1, -1, ANT_DECKEL_D, DAZU, vt)
    b.abziehen(s, vt)
    # Taschen für die Laschen der Box, darin je ein Zapfen (wie beim flachen Sockel)
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    # Oberkanten und Rand der Mulde runden (Katze), Unterkanten gegen den Elefantenfuß
    b.kanten_runden(s, lambda k: _kante_bei(k, z=h), KANTE_R, 'Sockel oben')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Sockel unten')
    return s


def _keil_oberkante(kante, g, tol=0.1):
    """True für Kanten der Oberseite des Keils, die gerundet werden: vorn, seitlich an der Schräge, der Rand des
    Napfraums und die Kanten der Ablage (Mulde, Rand). Nicht: Vertiefung des Deckels und Kerbe (Deckel sitzt bündig),
    Rand der Rundung am Kamm."""
    ca, sa = g['s']
    Tx, Tz = g['T']
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        x, y, z = p.x * 10, p.y * 10, p.z * 10
        auf_ablage = abs(z - g['ablage']) < tol and math.hypot(x - g['napf_x'], y) < g['podest_r'] + tol
        auf_schraege = abs(z - g['schraege'](x)) < tol
        if not (auf_ablage or auf_schraege):
            return False
        if auf_schraege and not auf_ablage:
            r = math.hypot((x - Tx) / ca, y)
            if g['vi'] - 1.0 < r < g['va'] + 3.0 and abs(y) < g['breite'] - 1.0:   # an der Vertiefung oder Kerbe
                return False
            if x > g['x_r'] - 2 * KAMM_R - 1.0 and abs(y) < g['breite'] - 1.0:    # Rand der Rundung am Kamm
                return False
    return True


def sockel_keil_bauen(b, m):
    """Sockel_keil (Rev. 24): Profil (Schnitt längs) über die ganze Breite, die Schräge von vorn bis an die Box mit
    Ringnut und Vertiefung für den Antennendeckel_keil von oben. Mitten im Ring die Ablage mit der Napfmulde und darüber
    der Napfraum (Kegel wie der Napf). Schacht und Kanal der Zuleitung, Taschen und Zapfen wie beim flachen Sockel. Wie
    modelliert drucken (Unterseite aufs Bett): Schräge, Nut, Vertiefung und Napfraum zeigen nach oben, keine Stützen."""
    g = keil(m)
    L = m['L']
    s = b.profil_xz('Sockel_keil', g['profil'], 2 * g['breite'])
    b.kanten_runden(s, _senkrecht, ECKE_R, 'Sockel Ecken')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=g['kamm']), KAMM_R, 'Kamm')
    # Ablage für den Napf: Podest bis zur Ablage (vorn steht es etwas über der Schräge), darüber der Napfraum, darin die Mulde
    xn, H = g['napf_x'], g['ablage']
    b.zylinder('Sockel_Ablage', xn, 0, 2 * g['podest_r'], 0, H, DAZU, s)
    try:
        raum = b.drehkoerper('Sockel_Napfraum', g['napfraum'], xn)
        b.abziehen(s, raum)
    except:
        b.warnungen.append('Napfraum ließ sich nicht ausschneiden: Sockel_keil nicht drucken, Fehler melden')
    b.zylinder('Sockel_Mulde', xn, 0, MULDE_D, g['napf_boden'], H + 1, WEG, s)
    # Ringnut und Vertiefung für den Deckel: flach um den Ursprung bauen (Oberfläche z = 0), kippen, abziehen
    nut = b.zylinder('Sockel_Nut', 0, 0, 2 * g['ra'], -g['tief'], -ANT_DECKEL_D + 0.01)
    b.zylinder('Sockel_Nut_innen', 0, 0, 2 * g['ri'], -g['tief'] - 1, 1, WEG, nut)
    vt = b.zylinder('Sockel_Deckelvertiefung', 0, 0, 2 * g['va'], -ANT_DECKEL_D, 5)
    b.zylinder('Sockel_Deckelvertiefung_innen', 0, 0, 2 * g['vi'], -ANT_DECKEL_D - 1, 6, WEG, vt)
    gx0, gx1, gy0, gy1 = g['griff']
    b.quader('Sockel_Deckelvertiefung', gx0, gx1, gy0, gy1, -ANT_DECKEL_D, 5, DAZU, vt)
    for werkzeug, name in ((nut, 'Ringnut'), (vt, 'Vertiefung des Deckels')):
        try:
            b.bewegen(werkzeug, -g['a'], g['T3'])
            b.abziehen(s, werkzeug)
        except:
            b.warnungen.append('{} ließ sich nicht kippen: Sockel_keil nicht drucken, Fehler melden'.format(name))
    # Zuleitung: Schacht vom Nutboden senkrecht nach unten in den Kanal unter dem Sockel, Kanal zur Box
    (lx0, lx1), (ly0, ly1) = g['leitung_loch']
    b.quader('Sockel_Leitung', lx0, lx1, ly0, ly1, -1, g['leitung_oben'], WEG, s)
    kx0, kx1 = g['kanal_x']
    b.quader('Sockel_Kanal', kx0, kx1, KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2, -1, KANAL_T_RING, WEG, s)
    # Taschen für die Laschen der Box, darin je ein Zapfen (wie beim flachen Sockel)
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    b.kanten_runden(s, lambda k: _keil_oberkante(k, g), KANTE_R, 'Sockel oben')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Sockel unten')
    try:
        bb = s.boundingBox
        # Höhe nur grob: Die Rundung am Kamm (KAMM_R) senkt den höchsten Punkt um einige Millimeter
        if abs(bb.minPoint.x * 10 - g['x_vorn']) > 1.0 or abs(bb.maxPoint.x * 10 - L) > 1.0 or \
                not g['kamm'] - 2 * KAMM_R < bb.maxPoint.z * 10 < g['kamm'] + 0.5:
            b.warnungen.append('Sockel_keil reicht von x = {:.1f} bis {:.1f}, {:.1f} mm hoch, statt {:.1f} bis {:.1f}, knapp unter '
                               '{:.1f} mm: nicht drucken, Fehler melden'.format(bb.minPoint.x * 10, bb.maxPoint.x * 10,
                                                                               bb.maxPoint.z * 10, g['x_vorn'], L, g['kamm']))
    except:
        pass
    return s


def antennendeckel_keil_bauen(b, m):
    """Antennendeckel_keil (Rev. 23): Ring mit Klemmrippen, bündig in der Schräge des Keils (0,05 mm zurück). Flach um
    den Ursprung gebaut, dann gekippt. Flach drucken."""
    g = keil(m)
    sp = ANT_DECKEL_SPIEL
    hd = ANT_DECKEL_D - 0.05
    ad = b.zylinder('Antennendeckel_keil', 0, 0, 2 * (g['va'] - sp), -hd, 0)
    b.zylinder('Antennendeckel_keil_innen', 0, 0, 2 * (g['vi'] + sp), -hd - 1, 1, WEG, ad)
    for u, v in ring_rippen(g):
        b.zylinder('Antennendeckel_keil_Rippe', u, v, ANT_DECKEL_RIPPE_D, -hd, 0, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, z=0), 0.3, 'Antennendeckel oben')
    try:
        b.bewegen(ad, -g['a'], g['T3'])
    except:
        b.warnungen.append('Antennendeckel_keil ließ sich nicht kippen, er liegt flach am Ursprung (zum Drucken richtig)')
    return ad


def _tor_ecke(kante, halb, oben, tol=0.05):
    """True für die zwei oberen Kanten des Tors (parallel zu x bei z = oben, |y| = halb)."""
    a, e = kante.startVertex.geometry, kante.endVertex.geometry
    return all(abs(p.z * 10 - oben) < tol and abs(abs(p.y * 10) - halb) < tol for p in (a, e)) and abs(a.x - e.x) > 0.01


def sockel_tor_bauen(b, m):
    """Sockel_tor (Rev. 25): senkrechtes Tor zwischen den Seitenwänden mit Öffnung für den Kopf, Ringnut und Vertiefung
    für den Antennendeckel_tor von vorn, dahinter der flache Sockel mit Napfmulde, Taschen und Zapfen wie beim flachen
    Sockel, zwei Knotenbleche an den Seiten. Ein Teil. Erst Tor und Sockel getrennt bauen und runden, dann vereinen, dann
    die Kanäle der Zuleitung schneiden. Drucken auf der Vorderseite des Tors liegend (Öffnung ohne Stützen)."""
    g = tor(m)
    L, x0, x1, halb, h, zc, oben = m['L'], g['x0'], g['x1'], g['halb'], g['h'], g['zc'], g['oben']
    # Tor: Platte, obere Ecken gerundet, Öffnung, Ringnut und Vertiefung des Deckels (mit Zunge und Kerbe) von vorn
    t = b.quader('Sockel_tor', x0, x1, -halb, halb, 0, oben)
    b.kanten_runden(t, lambda k: _tor_ecke(k, halb, oben), TOR_ECKE_R, 'Tor Ecken oben')
    b.zylinder_x('Sockel_tor_Oeffnung', 0, zc, 2 * g['vi'], x0 - 1, x1 + 1, WEG, t)
    nut = b.zylinder_x('Sockel_tor_Nut', 0, zc, 2 * g['ra'], g['nut_x'][0] - 0.01, g['nut_x'][1])
    b.zylinder_x('Sockel_tor_Nut_innen', 0, zc, 2 * g['ri'], g['nut_x'][0] - 1, g['nut_x'][1] + 1, WEG, nut)
    b.abziehen(t, nut)
    vt = b.zylinder_x('Sockel_tor_Deckelvertiefung', 0, zc, 2 * g['va'], x0 - 1, x0 + ANT_DECKEL_D)
    for name, ((qy0, qy1), (qz0, qz1)) in (('Zunge', g['zunge']), ('Kerbe', g['griff'])):
        b.quader('Sockel_tor_Deckelvertiefung_' + name, x0 - 1, x0 + ANT_DECKEL_D, qy0, qy1, qz0, qz1, DAZU, vt)
    b.abziehen(t, vt)
    # Kanten: Umriss vorn und hinten (Katze), Rand der Öffnung hinten, vorn die Kanten der Vertiefung gegen den
    # Elefantenfuß (das Tor liegt beim Druck mit der Vorderseite auf dem Bett). Umriss = beide Endpunkte außerhalb von
    # Vertiefung und Kerbe.
    grenze = g['va'] + GRIFF_L + 1.0
    aussen = lambda p: math.hypot(p.y * 10, p.z * 10 - zc) > grenze
    umriss = lambda k, x: (_kante_bei(k, x=x) and not _kante_bei(k, z=0) and aussen(k.startVertex.geometry) and
                           aussen(k.endVertex.geometry))
    b.kanten_runden(t, lambda k: umriss(k, x0), TOR_KANTE_R, 'Tor vorn')
    b.kanten_runden(t, lambda k: umriss(k, x1), TOR_KANTE_R, 'Tor hinten')
    b.kanten_runden(t, lambda k: _kante_bei(k, x=x1) and abs(math.hypot(k.startVertex.geometry.y * 10,
                                                                         k.startVertex.geometry.z * 10 - zc) - g['vi']) < 0.1,
                    KANTE_R, 'Tor Öffnung hinten')
    b.kanten_runden(t, lambda k: _kante_bei(k, x=x0) and not (aussen(k.startVertex.geometry) and
                                                              aussen(k.endVertex.geometry)), KANTE_UNTEN_R,
                    'Tor Vertiefung vorn')
    # Sockel hinter dem Tor (3 mm ins Tor hinein), Napfmulde, Taschen und Zapfen
    s = b.quader('Sockel_tor_Platte', x1 - 3.0, L, -halb, halb, 0, h)
    b.kanten_runden(s, lambda k: _senkrecht(k) and _kante_bei(k, x=L), ECKE_R, 'Sockel Ecken hinten')
    b.zylinder('Sockel_Mulde', m['xb'], 0, MULDE_D, g['napf_boden'], h + 1, WEG, s)
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    b.kanten_runden(s, lambda k: _kante_bei(k, z=h), KANTE_R, 'Sockel oben')
    # Knotenbleche an den Seiten, alles zu einem Körper
    for y0, y1 in g['stuetzen_y']:
        st = b.profil_xz('Sockel_tor_Knotenblech', g['stuetze_profil'], y1 - y0, y_mitte=(y0 + y1) / 2)
        b.vereinen(t, st)
    b.vereinen(t, s)
    # Zuleitung: senkrechter Kanal in der Vorderseite (unter der Zunge des Deckels), unten der Kanal unter dem Sockel
    (kx0, kx1), (ky0, ky1), (kz0, kz1) = g['kanal_senkrecht']
    b.quader('Sockel_tor_Kanal_senkrecht', kx0 - 0.01, kx1, ky0, ky1, kz0, kz1, WEG, t)
    b.quader('Sockel_Kanal', g['kanal_x'][0] - 0.01, g['kanal_x'][1], ky0, ky1, -1, KANAL_T_RING, WEG, t)
    b.kanten_runden(t, lambda k: _kante_bei(k, x=x1, z=h), TOR_KEHLE_R, 'Kehle Tor und Sockel')
    try:
        bb = t.boundingBox
        ist = [(bb.minPoint.x * 10, bb.maxPoint.x * 10), (bb.minPoint.y * 10, bb.maxPoint.y * 10), bb.maxPoint.z * 10]
        if abs(ist[0][0] - x0) > 0.5 or abs(ist[0][1] - L) > 0.5 or abs(ist[1][1] - ist[1][0] - 2 * halb) > 0.5 or \
                abs(ist[2] - oben) > 0.5:
            b.warnungen.append('Sockel_tor reicht von x = {:.1f} bis {:.1f}, {:.1f} breit, {:.1f} hoch statt {:.1f} bis {:.1f}, '
                               '{:.0f} breit, {:.1f} hoch: nicht drucken, Fehler melden'.format(
                                   ist[0][0], ist[0][1], ist[1][1] - ist[1][0], ist[2], x0, L, 2 * halb, oben))
    except:
        pass
    return t


def antennendeckel_tor_bauen(b, m):
    """Antennendeckel_tor (Rev. 25): Ring mit Klemmrippen und Zunge über dem senkrechten Kanal, bündig in der Vorderseite
    des Tors (0,05 mm zurück). Flach drucken (im Modell steht er senkrecht)."""
    g = tor(m)
    x0, zc, sp = g['x0'], g['zc'], ANT_DECKEL_SPIEL
    hd = ANT_DECKEL_D - 0.05
    ad = b.zylinder_x('Antennendeckel_tor', 0, zc, 2 * (g['va'] - sp), x0, x0 + hd)
    b.zylinder_x('Antennendeckel_tor_innen', 0, zc, 2 * (g['vi'] + sp), x0 - 1, x0 + hd + 1, WEG, ad)
    (zy0, zy1), (_, zz1) = g['zunge']
    b.quader('Antennendeckel_tor_Zunge', x0, x0 + hd, zy0 + sp, zy1 - sp, 0.1, zz1, DAZU, ad)
    for y, z in tor_rippen(g):
        b.zylinder_x('Antennendeckel_tor_Rippe', y, z, ANT_DECKEL_RIPPE_D, x0, x0 + hd, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, x=x0), 0.3, 'Antennendeckel vorn')
    return ad


def sockel_ring_bauen(b, m):
    """Sockel_ring (Rev. 20): flache Platte mit Napfmulde (der Napf steht flach), drei Stützen für den
    Antennenträger (links und rechts mit Stift, vorn mit dem Durchgang der Zuleitung), Kanal der Zuleitung unten
    zur Box, Taschen und Zapfen für die Laschen wie beim flachen Sockel. Wie modelliert drucken (Unterseite aufs
    Bett): Die Stützen stehen senkrecht, die Stifte sind um RING_NEIGUNG geneigt."""
    g = ring(m)
    L, h, rs, xs = m['L'], g['h'], g['rs'], g['sockel_x']
    s = b.quader('Sockel_ring', xs, L, -rs, rs, 0, h)
    b.zylinder('Sockel_ring_vorn', xs, 0, 2 * rs, 0, h, DAZU, s)
    # Der Zylinder ragt hinten über die Hinterkante hinaus (anders als beim runden Sockel): abschneiden (Rev. 21)
    b.quader('Sockel_ring_hinten', L, xs + rs + 1, -rs - 1, rs + 1, -1, h + 1, WEG, s)
    b.kanten_runden(s, lambda k: _senkrecht(k) and _kante_bei(k, x=L), ECKE_R, 'Sockel Ecken hinten')
    b.zylinder('Sockel_Mulde', m['xb'], 0, MULDE_D, g['napf_boden'], h + 1, WEG, s)
    # Kanal der Zuleitung unten, von der Stütze vorn bis zur Hinterkante (tief genug für die Lötstellen)
    kx0, kx1 = g['kanal_x']
    b.quader('Sockel_Kanal', kx0, kx1, KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2, -1, KANAL_T_RING, WEG, s)
    # Taschen für die Laschen der Box, darin je ein Zapfen (wie beim flachen Sockel)
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    # Stützen: oben schräg wie die Unterseite des Trägers
    ebene = g['ebene']
    for name, (x0, x1), (y0, y1) in g['stuetzen']:
        b.profil_xz(name, [(x0, h - 0.01), (x1, h - 0.01), (x1, ebene(x1)), (x0, ebene(x0))], y1 - y0, DAZU, s,
                    y_mitte=(y0 + y1) / 2)
    ecken = [(x, y) for _, xx, yy in g['stuetzen'] for x in xx for y in yy]
    b.kanten_runden(s, lambda k: _senkrecht(k) and any(_kante_bei(k, x=x, y=y) for x, y in ecken),
                    STUETZE_KANTE_R, 'Stützen Ecken')
    # Durchgang der Zuleitung durch die Stütze vorn und den Sockel bis in den Kanal
    (lx0, lx1), (ly0, ly1) = g['leitung_loch']
    b.quader('Sockel_Leitung', lx0, lx1, ly0, ly1, -1, g['stuetzen_oben'] + 1, WEG, s)
    # Stifte auf den Seitenstützen, senkrecht zum Träger: flach am Ursprung bauen, kippen und anfügen
    for vz in (1, -1):
        stift = b.zylinder('Sockel_Stift', 0, vz * g['stift_v'], STIFT_D, -0.5, STIFT_L)
        b.kanten_runden(stift, lambda k: _kante_bei(k, z=STIFT_L), 0.6, 'Stift')
        try:
            b.bewegen(stift, -g['a'], g['T3'])
            b.vereinen(s, stift)
        except:
            b.warnungen.append('Stift auf der Seitenstütze ließ sich nicht kippen: Sockel_ring nicht drucken, Fehler melden')
    # Oberkanten und Rand der Mulde runden (Katze), Unterkanten gegen den Elefantenfuß
    b.kanten_runden(s, lambda k: _kante_bei(k, z=h), KANTE_R, 'Sockel oben')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Sockel unten')
    try:
        bb = s.boundingBox
        if abs(bb.minPoint.x * 10 - g['x_vorn']) > 1.0 or abs(bb.maxPoint.x * 10 - L) > 1.0:
            b.warnungen.append('Sockel_ring reicht von x = {:.1f} bis {:.1f} statt {:.1f} bis {:.1f} mm: nicht drucken, '
                               'Fehler melden'.format(bb.minPoint.x * 10, bb.maxPoint.x * 10, g['x_vorn'], L))
    except:
        pass
    return s


def traeger_ring_bauen(b, m):
    """Antennentraeger und Antennendeckel_ring (Rev. 20): flach um den Ursprung gebaut (Unterseite z = 0), dann um
    RING_NEIGUNG gekippt (an der Box hoch) und in die Lage aus ring() geschoben. Beide hängen nicht vom Winkel ab.
    Den Träger mit der glatten Oberseite aufs Bett drucken (Ringnut, Vertiefung und Sacklöcher oben), den Deckel
    flach."""
    g = ring(m)
    d = g['dicke']
    t = b.zylinder('Antennentraeger', 0, 0, 2 * g['r_aus'], 0, d)
    for vz in (1, -1):
        y0, y1 = sorted((vz * g['ohr_v'][0], vz * g['ohr_v'][1]))
        b.quader('Antennentraeger_Ohr', -OHR[0] / 2, OHR[0] / 2, y0, y1, 0, d, DAZU, t)
    b.zylinder('Antennentraeger_innen', 0, 0, 2 * g['r_in'], -1, d + 1, WEG, t)
    b.kanten_runden(t, lambda k: _senkrecht(k) and abs(k.startVertex.geometry.y * 10) > g['r_aus'] + 1, OHR_R, 'Ohren')
    # Ringnut über der Vertiefung für den Deckel, beide von unten; Kerbe vorn zum Heraushebeln
    z0, z1 = g['nut_w']
    nut = b.zylinder('Antennentraeger_Nut', 0, 0, 2 * g['ra'], z0 - 0.01, z1)
    b.zylinder('Antennentraeger_Nut_innen', 0, 0, 2 * g['ri'], z0 - 1, z1 + 1, WEG, nut)
    b.abziehen(t, nut)
    vt = b.zylinder('Antennentraeger_Vertiefung', 0, 0, 2 * g['va'], -1, ANT_DECKEL_D)
    b.zylinder('Antennentraeger_Vertiefung_innen', 0, 0, 2 * g['vi'], -2, ANT_DECKEL_D + 1, WEG, vt)
    gx0, gx1, gy0, gy1 = g['griff']
    b.quader('Antennentraeger_Vertiefung', gx0, gx1, gy0, gy1, -1, ANT_DECKEL_D, DAZU, vt)
    b.abziehen(t, vt)
    # Sacklöcher für die Stifte der Seitenstützen, von unten in die Ohren
    for vz in (1, -1):
        b.zylinder('Antennentraeger_Stiftloch', 0, vz * g['stift_v'], STIFT_D + STIFT_SPIEL, -1, STIFT_L + 0.5, WEG, t)
    b.kanten_runden(t, lambda k: _kante_bei(k, z=d), KANTE_R, 'Antennenträger oben')
    # Deckel: Ring mit Klemmrippen, Loch für die Zuleitung, bündig in der Unterseite (0,05 mm zurück)
    sp = ANT_DECKEL_SPIEL
    hd = ANT_DECKEL_D - 0.05
    ad = b.zylinder('Antennendeckel_ring', 0, 0, 2 * (g['va'] - sp), 0, hd)
    b.zylinder('Antennendeckel_ring_innen', 0, 0, 2 * (g['vi'] + sp), -1, hd + 1, WEG, ad)
    for u, v in ring_rippen(g):
        b.zylinder('Antennendeckel_ring_Rippe', u, v, ANT_DECKEL_RIPPE_D, 0, hd, DAZU, ad)
    uL, vL = g['leitung_uv']
    b.zylinder('Antennendeckel_ring_Leitung', uL, vL, LEITUNG_D, -1, hd + 1, WEG, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, z=0), 0.3, 'Antennendeckel unten')
    for k, name in ((t, 'Antennentraeger'), (ad, 'Antennendeckel_ring')):
        try:
            b.bewegen(k, -g['a'], g['T3'])
        except:
            b.warnungen.append('{} ließ sich nicht kippen, er liegt flach am Ursprung (zum Drucken richtig)'.format(name))
    try:
        bb = b.root.bRepBodies.itemByName('Antennentraeger').boundingBox
        if abs(bb.maxPoint.z * 10 - g['oben']) > 2.0 or abs(bb.maxPoint.x * 10 - g['hinten']) > 2.0:
            b.warnungen.append('Antennentraeger liegt nicht wie berechnet (oben {:.1f} statt {:.1f} mm, hinten {:.1f} statt {:.1f} '
                               'mm): Fehler melden, zum Drucken flach legen'.format(bb.maxPoint.z * 10, g['oben'],
                                                                                   bb.maxPoint.x * 10, g['hinten']))
    except:
        pass
    return t, ad


def antennendeckel_rund_bauen(b, m):
    """Runder Antennendeckel: Ring, der von unten bündig in die Vertiefung des Sockels gedrückt wird,
    Zunge über dem Kanal, Klemmrippen am Außenrand (Lage wie eingebaut, flach drucken)."""
    g = rund(m)
    sp = ANT_DECKEL_SPIEL
    hd = ANT_DECKEL_D - 0.05                       # 0,05 mm zurück, steht nie über
    ad = b.zylinder('Antennendeckel_rund', g['xc'], 0, 2 * (g['va'] - sp), 0, hd)
    b.zylinder('Antennendeckel_rund_innen', g['xc'], 0, 2 * (g['vi'] + sp), -1, hd + 1, WEG, ad)
    zx0, _, zy0, zy1 = g['zunge']
    b.quader('Antennendeckel_rund_Zunge', zx0, m['L'] - 0.1, zy0 + sp, zy1 - sp, 0, hd, DAZU, ad)
    for x, y in rund_rippen(g):
        b.zylinder('Antennendeckel_rund_Rippe', x, y, ANT_DECKEL_RIPPE_D, 0, hd, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, z=0), 0.3, 'Antennendeckel unten')
    return ad


def _auf_oberseite(kante, g, tol=0.1):
    """True, wenn beide Endpunkte der Kante auf der Oberseite des geneigten Sockels liegen
    (nicht im Schrägschlitz, nicht in der Mulde)."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        if abs(p.z * 10 - schraeg_oberseite(g, p.x * 10)) > tol:
            return False
    return True


def sockel_geneigt_bauen(b, m):
    """Sockel_geneigt (Rev. 15): Profil (Schnitt längs) über die ganze Breite, Schrägschlitz für die
    Antenne von unten offen, Napfmulde, Kanäle der Zuleitung und Taschen wie beim flachen Sockel.
    Auf der Seite drucken, dann steht der Schlitz senkrecht."""
    g = schraeg(m)
    s = b.profil_xz('Sockel_geneigt', g['profil'], SOCKEL_B)
    b.kanten_runden(s, _senkrecht, ECKE_R, 'Sockel Ecken')
    # Napfmulde oben, NAPF_HOEHER höher als beim flachen Sockel
    b.zylinder('Sockel_Mulde', m['xb'], 0, MULDE_D, g['napf_boden'], g['oben'] + 1, WEG, s)
    # Schrägschlitz: Die Spule wird von unten hineingeschoben und steht mit der unteren Kante auf dem Boden
    b.profil_xz('Sockel_Schlitz', g['schlitz'], 2 * g['schlitz_y'], WEG, s)
    # Zuleitung: Sammelkanal hinter der unteren Kante über die ganze Breite, Kanal zur Hinterkante
    b.quader('Sockel_Sammelkanal', g['sammel_x'][0], g['sammel_x'][1], -g['schlitz_y'], g['schlitz_y'],
             -1, KANAL_T, WEG, s)
    b.quader('Sockel_Kanal', g['kanal_x'][0], g['kanal_x'][1], KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2,
             -1, KANAL_T, WEG, s)
    # Taschen für die Laschen der Box, darin je ein Zapfen (wie beim flachen Sockel)
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    # Oberkanten, Nase und Rand der Mulde runden (Katze)
    b.kanten_runden(s, lambda k: _auf_oberseite(k, g), KANTE_R, 'Sockel oben')
    return s


def antennendeckel_bauen(b, m):
    """Rahmen, der von unten in die Vertiefung des Sockels gedrückt wird (Lage wie eingebaut)."""
    sp = ANT_DECKEL_SPIEL
    ax0, ax1, ay0, ay1 = m['ad_aussen']
    ix0, ix1, iy0, iy1 = m['ad_innen']
    h = ANT_DECKEL_D - 0.05                        # 0,05 mm zurück, steht nie über
    ad = b.rahmen('Antennendeckel', (ax0 + sp, ax1 - sp, ay0 + sp, ay1 - sp),
                  (ix0 - sp, ix1 + sp, iy0 - sp, iy1 + sp), m['ad_r'][0] - sp, m['ad_r'][1] + sp, 0, h)
    zx0, zx1, zy0, zy1 = m['ad_zunge']
    b.quader('Antennendeckel_Zunge', ix1 + sp, m['L'] - 0.1, zy0 + sp, zy1 - sp, 0, h, DAZU, ad)
    for x, y in deckel_rippen(m):
        b.zylinder('Antennendeckel_Rippe', x, y, ANT_DECKEL_RIPPE_D, 0, h, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, z=0), 0.3, 'Antennendeckel unten')
    return ad


def box_bauen(b, m):
    x0, x1 = m['box_x']
    yi = m['innen_y']
    w, h, d = SENSOR_PLATINE
    box = b.rundquader('Elektronikbox', x0, x1, -SOCKEL_B / 2, SOCKEL_B / 2, 0, BOX_H, BOX_ECKE_R)
    b.quader('Elektronikbox_Innen', m['xf'], x1 - BOX_WAND, -yi, yi, BOX_BODEN, BOX_H + 1, WEG, box)
    # Schacht für den VL53L0X innen an der Vorderwand: Wangen, Schienen hinter der Platine,
    # unten ein Anschlag. Die Platine wird von oben eingeschoben, Stifte nach hinten.
    sx0, sx1 = m['schlitz_x']
    for vz in (1, -1):
        y_a, y_b = sorted((vz * m['schlitz_y'], vz * m['wange_y']))
        b.quader('Elektronikbox_Schacht_Wange', sx0 - 0.01, m['schiene_x'][1], y_a, y_b,
                 BOX_BODEN - 0.01, m['kanal_oben'], DAZU, box)
        y_a, y_b = sorted((vz * m['fenster_y'], vz * (m['schlitz_y'] + 0.01)))
        b.quader('Elektronikbox_Schacht_Schiene', m['schiene_x'][0], m['schiene_x'][1], y_a, y_b,
                 BOX_BODEN - 0.01, m['kanal_oben'], DAZU, box)
    b.quader('Elektronikbox_Schacht_Anschlag', sx0 - 0.01, m['schiene_x'][1], -m['wange_y'], m['wange_y'],
             BOX_BODEN - 0.01, m['z_stop'], DAZU, box)
    # Fenster in der Vorderwand, über alle Höhen des Sensors und oben offen: Die Lötstellen
    # der Stiftleiste stehen vorn ca. 1,5 mm vor und dürfen beim Einschieben nicht anstoßen
    b.quader('Elektronikbox_Fenster', x0 - 1, sx0 + 0.01, -m['fenster_y'], m['fenster_y'],
             m['z_stop'] + SENSOR_FENSTER_UNTEN, BOX_H + 1, WEG, box)
    # Durchlass der Antennenzuleitung unten in Vorderwand und Boden
    b.quader('Elektronikbox_Durchlass', x0 - 1, m['xf'] + 6, m['durchlass_y'][0], m['durchlass_y'][1],
             -1, 10, WEG, box)
    # Laschen unter den Sockel, mit Loch für den Zapfen
    for vz in (1, -1):
        b.quader('Elektronikbox_Lasche', x0 - LASCHE_L, x0 + 0.5, vz * LASCHE_Y - LASCHE_B / 2,
                 vz * LASCHE_Y + LASCHE_B / 2, 0, LASCHE_D, DAZU, box)
        b.zylinder('Elektronikbox_Laschenloch', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D + SPIEL_LOCKER,
                   -1, LASCHE_D + 1, WEG, box)
    # Schwalbenschwanz-Leisten für die Seitenwände, je Seite zwei
    for vz in (1, -1):
        for xs in m['schwalbe_x']:
            b.prisma('Elektronikbox_Schwalbe', schwalbe_leiste(xs, vz), 0, BOX_H - 5, DAZU, box)
    # Montageöffnung unten in der Vorderwand: Das Lesemodul wird außerhalb der Box an die
    # Antenne gelötet und dann flach hindurchgeschoben
    b.quader('Elektronikbox_Montageoeffnung', x0 - 1, m['xf'] + 0.01, m['montage_y'][0], m['montage_y'][1],
             m['montage_z'][0], m['montage_z'][1], WEG, box)
    # Führungen des Schiebers: an der Seitenwand eine Leiste, zum Sensorschacht hin Steg und Leiste
    fx0, fx1 = m['fuehrung_x']
    gz0, gz1 = BOX_BODEN - 0.01, m['kanal_oben']
    b.quader('Elektronikbox_Fuehrung', fx0, fx1, -m['innen_y'] - 0.01,
             m['schieber_y'][0] + FUEHRUNG_GRIFF, gz0, gz1, DAZU, box)
    b.quader('Elektronikbox_Fuehrung', m['xf'] - 0.01, fx1, m['steg_y'][0], m['steg_y'][1], gz0, gz1, DAZU, box)
    b.quader('Elektronikbox_Fuehrung', fx0, fx1, m['schieber_y'][1] - FUEHRUNG_GRIFF, m['steg_y'][1],
             gz0, gz1, DAZU, box)
    # Akkuplatte an der Rückwand (Rev. 19): zwei Stützen tragen sie, die M6-Schraube geht von außen
    # durch die Rückwand in ihr Innengewinde
    ak = akku(m)
    for (qx, qy, qz) in ak['stuetzen']:
        b.quader('Elektronikbox_Akkustuetze', qx[0], qx[1] + 0.01, qy[0], qy[1], qz[0] - 0.01, qz[1], DAZU, box)
    ly, lz = ak['loch']
    b.zylinder_x('Elektronikbox_Loch_M6', ly, lz, M6_LOCH, m['hinten'] - 1, x1 + 1, WEG, box)
    # Dome für die Einschmelzgewinde des Deckels (Rev. 22): an der Seitenwand, unten 45° schräg zur Wand
    dome = einsatz_dome(m)
    lx, by = EINSATZ_DOM
    zt, zg, zu = dome['z_oben'], dome['z_gerade'], dome['z_unten']
    for (xm, ym), (rx, _, _) in zip(dome['punkte'], dome['raum']):
        vz = 1 if ym > 0 else -1
        yw = vz * (m['innen_y'] + 0.01)            # etwas in die Wand hinein
        yi_ = vz * (m['innen_y'] - by)
        verl = 0.01 if rx[1] >= m['hinten'] - 1e-6 else 0.0     # hinten bis in die Rückwand
        b.profil_yz('Elektronikbox_Dom', [(yw, zt), (yi_, zt), (yi_, zg), (yw, zu - 0.01)], lx + 2 * verl,
                    (rx[0] + rx[1]) / 2 + verl, DAZU, box)
        b.zylinder('Elektronikbox_Einsatzloch', xm, ym, EINSATZ[0], zt - EINSATZ_TIEFE, zt + 1, WEG, box)
        b.zylinder('Elektronikbox_Einsatzloch_Fase', xm, ym, EINSATZ[0] + 2 * EINSATZ_FASE, zt - EINSATZ_FASE, zt + 1,
                   WEG, box)
    # Loch für Versorgung und TXD des Lesemoduls in der linken Seitenwand (Rev. 26, für beide Wände an derselben Stelle).
    # In die schon gedruckte Box durch das Loch im Füllstück der aufgesteckten Wand bohren.
    if seite_art():
        kx, kz, kd = seite_wand(m)['kabel']
        b.zylinder_y('Elektronikbox_Kabelloch_links', kx, kz, kd, yi - 1, SOCKEL_B / 2 + 1, WEG, box)
    b.kanten_runden(box, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Box unten')

    # Schieber wie eingebaut (flach drucken): steht auf dem Boden, liegt an der Vorderwand an.
    # Unten die Kerbe für die Zuleitung, oben ein Griffloch zum Herausziehen.
    sx_0, sx_1 = m['schieber_x']
    sy_0, sy_1 = m['schieber_y']
    sz_0, sz_1 = m['schieber_z']
    schieber = b.quader('Elektronikbox_Schieber', sx_0, sx_1, sy_0, sy_1, sz_0, sz_1)
    b.quader('Elektronikbox_Schieber_Kerbe', sx_0 - 1, sx_1 + 1, m['kerbe_y'][0], m['kerbe_y'][1],
             sz_0 - 1, sz_0 + KERBE[1], WEG, schieber)
    gm = (sy_0 + sy_1) / 2
    b.quader('Elektronikbox_Schieber_Griffloch', sx_0 - 1, sx_1 + 1, gm - GRIFFLOCH[0] / 2, gm + GRIFFLOCH[0] / 2,
             sz_1 - GRIFFLOCH[2] - GRIFFLOCH[1], sz_1 - GRIFFLOCH[2], WEG, schieber)

    # Deckel neben der Box: Platte mit Kragen, der innen in die Box greift
    dy = SOCKEL_B + 20
    deckel = b.rundquader('Elektronikbox_Deckel', x0, x1, dy - SOCKEL_B / 2, dy + SOCKEL_B / 2, 0, DECKEL_D,
                          BOX_ECKE_R)
    k = SPIEL_LOCKER / 2
    xa0, xa1 = m['xf'] + k, x1 - BOX_WAND - k
    ya0, ya1 = dy - yi + k, dy + yi - k
    b.quader('Elektronikbox_Kragen', xa0, xa1, ya0, ya1, DECKEL_D - 0.01, DECKEL_D + KRAGEN_H, DAZU, deckel)
    b.quader('Elektronikbox_Kragen_innen', xa0 + KRAGEN_B, xa1 - KRAGEN_B, ya0 + KRAGEN_B, ya1 - KRAGEN_B,
             DECKEL_D, DECKEL_D + KRAGEN_H + 1, WEG, deckel)
    # Löcher für die Schrauben (Rev. 22). Der Deckel liegt gewendet neben der Box (Kragen oben): Die Löcher liegen
    # symmetrisch in y, deshalb passen sie auch gewendet.
    for xm, ym in dome['punkte']:
        b.zylinder('Elektronikbox_Deckel_Loch', xm, dy + ym, DECKEL_LOCH, -1, DECKEL_D + KRAGEN_H + 1, WEG, deckel)
    # Bohrlehre (ausgeblendet): Rahmen in der Größe der Box mit dem Lochbild, zum Auflegen auf die gedruckte Box
    zl = BOX_H + DECKEL_D + 10
    lehre = b.quader('Bohrlehre_Deckel', x0, x1, -SOCKEL_B / 2, SOCKEL_B / 2, zl, zl + 2)
    b.quader('Bohrlehre_Deckel_innen', x0 + 12, x1 - 12, -SOCKEL_B / 2 + 12, SOCKEL_B / 2 - 12, zl - 1, zl + 3, WEG, lehre)
    for xm, ym in dome['punkte']:
        b.zylinder('Bohrlehre_Deckel_Loch', xm, ym, DECKEL_LOCH, zl - 1, zl + 3, WEG, lehre)
    try:
        lehre.isLightBulbOn = False
    except:
        pass

    # Distanzstücke: so breit und dick wie die Platine, flach neben der Box
    xd = x0
    for hd in DISTANZEN:
        b.quader('Sensor_Distanz_{:.0f}'.format(hd), xd, xd + w - 0.3, -SOCKEL_B / 2 - 20 - hd,
                 -SOCKEL_B / 2 - 20, 0, d - 0.1)
        xd += w + 10
    return box, deckel


def _seitenwand(b, m, vz, name, x0, h=WAND_H, d=WAND_D):
    """Eine Wand, Lage wie eingebaut (vz +1 links, -1 rechts), vorn ab x0, h hoch, d dick (nach außen). Hinten ein
    Füllstück bis zur Boxseite mit zwei Schwalbenschwanznuten: Wand von oben auf die Leisten der Box schieben."""
    x1 = m['wand_x'][1]
    gy = m['gang_y']
    fx0 = m['box_x'][0]
    ya, yb = sorted((vz * gy, vz * (gy + d)))
    w = b.quader(name, x0, x1, ya, yb, 0, h)
    # obere vordere Ecke groß runden, dann alle Kanten außer unten (Boden) und hinten
    b.kanten_runden(w, lambda k: _kante_bei(k, x=x0, z=h), WAND_ECKE_R, name + ' Ecke')
    b.kanten_runden(w, lambda k: not _kante_bei(k, z=0) and not _kante_bei(k, x=x1), WAND_KANTE_R,
                    name + ' Kanten')
    fa, fb = sorted((vz * m['fuell_y'][0], vz * (gy + 0.5)))
    b.quader(name + '_Fuellstueck', fx0, x1, fa, fb, 0, BOX_H, DAZU, w)
    b.kanten_runden(w, lambda k: _kante_bei(k, z=BOX_H) or _kante_bei(k, x=fx0) or _kante_bei(k, x=x1), 2.0,
                    name + ' Füllstück')
    for xs in m['schwalbe_x']:
        b.prisma(name + '_Nut', schwalbe_nut(xs, vz), -1, BOX_H + 1, WEG, w)
    return w


def seitenwaende_bauen(b, m):
    """Zwei Wände, Lage wie eingebaut. Mit SEITE_ANTENNE die linke mit der 97er (Rev. 26) bzw. der runden Antenne (Rev. 27)."""
    waende = []
    for vz, name in ((1, 'Seitenwand_links'), (-1, 'Seitenwand_rechts')):
        if vz == 1 and seite_art() == '97':
            waende.append(seitenwand_antenne_bauen(b, m))
        elif vz == 1 and seite_art() == 'rund':
            waende.append(seitenwand_rund_bauen(b, m))
        else:
            waende.append(_seitenwand(b, m, vz, name, m['wand_x'][0]))
    return waende


def seitenwand_antenne_bauen(b, m):
    """Seitenwand_links_antenne (Rev. 26): die linke Wand, vorn länger, von außen Nut, Sammelkanal und Kanal für die
    97er-Antenne, Tasche für das Lesemodul im Füllstück, Vertiefung für den Deckel und das Loch für die Leitung zur Box.
    Gedruckt wird sie wie die anderen Wände mit der Außenseite aufs Bett, dann liegen Vertiefung und Tasche unten."""
    g = seite(m)
    name = 'Seitenwand_links_antenne'
    w = _seitenwand(b, m, 1, name, g['wand_x'][0])
    ya, yv, yn = g['y_aussen'], g['y_vertiefung'], g['y_nut']
    # Nut in Form der Spule mit Spiel, darunter bleibt die Wand zum Gang geschlossen
    (ax0, ax1), (az0, az1) = g['nut_aussen']
    nut = b.rahmen_y(name + '_Nut', g['nut_aussen'], g['nut_innen'], m['nut_r_a'], m['nut_r_i'], yn, yv + 0.01)
    b.abziehen(w, nut)
    for teil in ('sammel', 'kanal'):
        (x0, x1), (z0, z1) = g[teil]
        b.quader(name + '_' + teil.capitalize(), x0, x1, yn, yv + 0.01, z0, z1, WEG, w)
    (tx0, tx1), (tz0, tz1) = g['tasche']
    b.quader(name + '_Tasche', tx0, tx1, g['tasche_y'][0], yv + 0.01, tz0, tz1, WEG, w)
    # Vertiefung für den Deckel: Rahmen um die Nut, Stücke über Sammelkanal, Kanal und Tasche, Kerbe hinten
    vt = b.rahmen_y(name + '_Deckelvertiefung', g['v_rahmen_aussen'], g['v_rahmen_innen'], g['v_r'][0], g['v_r'][1],
                    yv, ya + 1)
    for (x0, x1), (z0, z1) in g['v_stuecke'] + [g['v_griff']]:
        b.quader(name + '_Deckelvertiefung', x0, x1, yv, ya + 1, z0, z1, DAZU, vt)
    b.abziehen(w, vt)
    # Loch für Versorgung und TXD vom Boden der Tasche durch das Füllstück zur Box
    kx, kz, kd = g['kabel']
    b.zylinder_y(name + '_Kabelloch', kx, kz, kd, m['fuell_y'][0] - 1, g['tasche_y'][0] + 0.01, WEG, w)
    # Rand der Vertiefung brechen: liegt beim Druck auf dem Bett (Elefantenfuß), außen erreichbar
    (vx0, vx1), (vz0, vz1) = g['v_x'], g['v_z']
    innen = lambda p: vx0 - 0.5 <= p.x * 10 <= vx1 + 0.5 and vz0 - 0.5 <= p.z * 10 <= vz1 + 0.5
    b.kanten_runden(w, lambda k: (_kante_bei(k, y=ya) and innen(k.startVertex.geometry) and
                                  innen(k.endVertex.geometry)), KANTE_UNTEN_R, name + ' Vertiefung außen')
    return w


def antennendeckel_seite_bauen(b, m):
    """Antennendeckel_seite (Rev. 26): deckt Nut, Sammelkanal, Kanal und Tasche ab, wird von außen bündig in die
    Vertiefung der linken Wand gedrückt (Lage wie eingebaut, flach drucken)."""
    g = seite(m)
    sp = ANT_DECKEL_SPIEL
    yv = g['y_vertiefung']
    h = ANT_DECKEL_D - 0.05                        # 0,05 mm zurück, steht nie über
    (ax0, ax1), (az0, az1) = g['v_rahmen_aussen']
    (ix0, ix1), (iz0, iz1) = g['v_rahmen_innen']
    ad = b.rahmen_y('Antennendeckel_seite', ((ax0 + sp, ax1 - sp), (az0 + sp, az1 - sp)),
                    ((ix0 - sp, ix1 + sp), (iz0 - sp, iz1 + sp)), g['v_r'][0] - sp, g['v_r'][1] + sp, yv, yv + h)
    stuecke = g['v_stuecke']
    for i, ((x0, x1), (z0, z1)) in enumerate(stuecke):
        # außen um SPIEL kleiner, wo das Stück an ein anderes stößt, ragt es hinein
        x0_ = x0 + sp if i == 2 else x0
        b.quader('Antennendeckel_seite_Stueck', x0_, x1 - sp, yv, yv + h, z0 + sp, z1 - sp, DAZU, ad)
    for x, z in seite_rippen(g):
        b.zylinder_y('Antennendeckel_seite_Rippe', x, z, ANT_DECKEL_RIPPE_D, yv, yv + h, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, y=yv), 0.3, 'Antennendeckel_seite innen')
    return ad


def seitenwand_rund_bauen(b, m):
    """Seitenwand_links_rund (Rev. 27): zweite linke Wand zum Tauschen, höher, dicker und vorn länger, von außen Ringnut und
    Kanal für die runde Antenne, Tasche für das FK-134H im Füllstück, Vertiefung für den Deckel und das Loch für die Leitung
    zur Box (an derselben Stelle wie bei der 97er-Wand). Gedruckt mit der Außenseite aufs Bett."""
    g = seite_rund(m)
    name = 'Seitenwand_links_rund'
    w = _seitenwand(b, m, 1, name, g['wand_x'][0], g['wand_h'], g['wand_d'])
    ya, yv, yn = g['y_aussen'], g['y_vertiefung'], g['y_nut']
    xc, zc = g['xc'], g['zc']
    # Ringnut, darunter bleibt die Wand zum Gang geschlossen
    nut = b.zylinder_y(name + '_Nut', xc, zc, 2 * g['ra'], yn, yv + 0.01)
    b.zylinder_y(name + '_Nut_innen', xc, zc, 2 * g['ri'], yn - 1, yv + 1, WEG, nut)
    b.abziehen(w, nut)
    (x0, x1), (z0, z1) = g['kanal']
    b.quader(name + '_Kanal', x0, x1, yn, yv + 0.01, z0, z1, WEG, w)
    (tx0, tx1), (tz0, tz1) = g['tasche']
    b.quader(name + '_Tasche', tx0, tx1, g['tasche_y'][0], yv + 0.01, tz0, tz1, WEG, w)
    # Vertiefung für den Deckel: Ring um die Nut, Stücke über Kanal und Tasche, Kerbe hinten
    vt = b.zylinder_y(name + '_Deckelvertiefung', xc, zc, 2 * g['va'], yv, ya + 1)
    b.zylinder_y(name + '_Deckelvertiefung_innen', xc, zc, 2 * g['vi'], yv - 1, ya + 2, WEG, vt)
    for (x0, x1), (z0, z1) in g['v_stuecke'] + [g['v_griff']]:
        b.quader(name + '_Deckelvertiefung', x0, x1, yv, ya + 1, z0, z1, DAZU, vt)
    b.abziehen(w, vt)
    # Loch für Versorgung und TXD vom Boden der Tasche durch das Füllstück zur Box
    kx, kz, kd = g['kabel']
    b.zylinder_y(name + '_Kabelloch', kx, kz, kd, m['fuell_y'][0] - 1, g['tasche_y'][0] + 0.01, WEG, w)
    # Rand der Vertiefung brechen: liegt beim Druck auf dem Bett (Elefantenfuß), außen erreichbar
    (vx0, vx1), (vz0, vz1) = g['v_x'], g['v_z']
    innen = lambda p: vx0 - 0.5 <= p.x * 10 <= vx1 + 0.5 and vz0 - 0.5 <= p.z * 10 <= vz1 + 0.5
    b.kanten_runden(w, lambda k: (_kante_bei(k, y=ya) and innen(k.startVertex.geometry) and
                                  innen(k.endVertex.geometry)), KANTE_UNTEN_R, name + ' Vertiefung außen')
    try:
        bb = w.boundingBox
        ist = (bb.minPoint.x * 10, bb.maxPoint.x * 10, bb.maxPoint.z * 10, bb.maxPoint.y * 10)
        soll = (g['wand_x'][0], g['wand_x'][1], g['wand_h'], ya)
        if any(abs(a - b_) > 0.5 for a, b_ in zip(ist, soll)):
            b.warnungen.append('Seitenwand_links_rund reicht von x = {:.1f} bis {:.1f}, {:.1f} hoch, außen bei y = {:.1f} statt '
                               '{:.1f} bis {:.1f}, {:.0f} hoch, {:.1f}: nicht drucken, Fehler melden'.format(*(ist + soll)))
    except:
        pass
    return w


def antennendeckel_seite_rund_bauen(b, m):
    """Antennendeckel_seite_rund (Rev. 27): Ring mit Stücken über Kanal und Tasche, wird von außen bündig in die Vertiefung
    der Seitenwand_links_rund gedrückt (Lage wie eingebaut, flach drucken)."""
    g = seite_rund(m)
    sp = ANT_DECKEL_SPIEL
    yv, xc, zc = g['y_vertiefung'], g['xc'], g['zc']
    h = ANT_DECKEL_D - 0.05                        # 0,05 mm zurück, steht nie über
    ad = b.zylinder_y('Antennendeckel_seite_rund', xc, zc, 2 * (g['va'] - sp), yv, yv + h)
    b.zylinder_y('Antennendeckel_seite_rund_innen', xc, zc, 2 * (g['vi'] + sp), yv - 1, yv + h + 1, WEG, ad)
    (kx0, kx1), (kz0, kz1) = g['v_kanal']
    # Stück über dem Kanal: beginnt im Ring, ragt 1 mm in das Stück über der Tasche
    b.quader('Antennendeckel_seite_rund_Stueck', kx0, kx1 + 1.0, yv, yv + h, kz0 + sp, kz1 - sp, DAZU, ad)
    (tx0, tx1), (tz0, tz1) = g['v_tasche']
    b.quader('Antennendeckel_seite_rund_Stueck', tx0 + sp, tx1 - sp, yv, yv + h, tz0 + sp, tz1 - sp, DAZU, ad)
    for x, z in seite_rund_rippen(g):
        b.zylinder_y('Antennendeckel_seite_rund_Rippe', x, z, ANT_DECKEL_RIPPE_D, yv, yv + h, DAZU, ad)
    b.kanten_runden(ad, lambda k: _kante_bei(k, y=yv), 0.3, 'Antennendeckel_seite_rund innen')
    return ad


def passprobe_bauen(b, m):
    """Teile der Passprobe nebeneinander, jedes ein Körper (Schritte aus passprobe_teile)."""
    teile, _ = passprobe_anordnen(m)
    for name, ops, dx, dy in teile:
        k = None
        for op in ops:
            art, wie = op[0], op[-1]
            if art == 'runden_unten':
                b.kanten_runden(k, lambda kante: _kante_bei(kante, z=0), op[1], name + ' unten')
                continue
            neu = wie == 'neu'
            o = None if neu else (DAZU if wie == 'dazu' else WEG)
            ziel = None if neu else k
            teil = name if neu else '{}_{}'.format(name, art)
            if art == 'quader':
                _, x0, x1, y0, y1, z0, z1, _ = op
                r = b.quader(teil, x0 + dx, x1 + dx, y0 + dy, y1 + dy, z0, z1, o, ziel)
            elif art == 'rundquader':
                _, x0, x1, y0, y1, z0, z1, rad, _ = op
                r = b.rundquader(teil, x0 + dx, x1 + dx, y0 + dy, y1 + dy, z0, z1, rad)
            elif art == 'prisma':
                _, punkte, z0, z1, _ = op
                r = b.prisma(teil, [(x + dx, y + dy) for x, y in punkte], z0, z1, o, ziel)
            elif art == 'zylinder':
                _, cx, cy, d, z0, z1, _ = op
                r = b.zylinder(teil, cx + dx, cy + dy, d, z0, z1, o, ziel)
            elif art == 'rahmen':
                _, au, inn, r_a, r_i, z0, z1, _ = op
                versetzt = lambda q: (q[0] + dx, q[1] + dx, q[2] + dy, q[3] + dy)
                r = b.rahmen(teil, versetzt(au), versetzt(inn), r_a, r_i, z0, z1)
                if wie == 'weg':
                    b.abziehen(k, r)
            else:
                raise ValueError('Unbekannter Schritt der Passprobe: {}'.format(art))
            if neu:
                k = r


def referenz_bauen(b, m):
    r_innen = max(0.5, SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 2)
    if seite_art():
        pass                   # nur ein Lesemodul zugleich: Die Antenne steckt in der Seitenwand, der Sockel bleibt leer
    elif SOCKEL == 'tor':
        # senkrecht, liegt unten in der Ringnut auf
        g = tor(m)
        xa0, xa1 = g['antenne_x']
        ant = b.zylinder_x('REF_Antenne', 0, g['antenne_zc'], RUND_AUSSEN, xa0, xa1)
        b.zylinder_x('REF_Antenne_innen', 0, g['antenne_zc'], RUND_INNEN, xa0 - 1, xa1 + 1, WEG, ant)
    elif SOCKEL == 'keil':
        # flach um den Ursprung bauen (liegt unten in der Ringnut), dann wie die Nut kippen und schieben
        g = keil(m)
        za, zb = g['antenne_w']
        ant = b.zylinder('REF_Antenne', 0, 0, RUND_AUSSEN, za, zb)
        b.zylinder('REF_Antenne_innen', 0, 0, RUND_INNEN, za - 1, zb + 1, WEG, ant)
        try:
            b.bewegen(ant, -g['a'], g['T3'])
        except:
            b.warnungen.append('REF_Antenne ließ sich nicht kippen, nur Ansicht')
    elif SOCKEL == 'ring':
        # flach um den Ursprung bauen (liegt auf dem Deckel im Träger), dann wie der Träger kippen und schieben
        g = ring(m)
        za, zb = g['antenne_w']
        ant = b.zylinder('REF_Antenne', 0, 0, RUND_AUSSEN, za, zb)
        b.zylinder('REF_Antenne_innen', 0, 0, RUND_INNEN, za - 1, zb + 1, WEG, ant)
        try:
            b.bewegen(ant, -g['a'], g['T3'])
        except:
            b.warnungen.append('REF_Antenne ließ sich nicht kippen, nur Ansicht')
    elif SOCKEL == 'rund':
        g = rund(m)
        za, zb = g['antenne_z']
        ant = b.zylinder('REF_Antenne', g['xc'], 0, RUND_AUSSEN, za, zb)
        b.zylinder('REF_Antenne_innen', g['xc'], 0, RUND_INNEN, za - 1, zb + 1, WEG, ant)
    elif SOCKEL == 'geneigt':
        # flach um den Ursprung bauen, dann kippen (hohe Kante vorn) und in die Lage im Schlitz schieben
        g = schraeg(m)
        ant = b.ring('REF_Antenne', 0, 0, SPULE_AUSSEN, SPULE_INNEN, SPULE_ECKRADIUS, r_innen,
                     -SPULE_DICKE / 2, SPULE_DICKE / 2)
        try:
            b.kippen(ant, g['a'], g['spule_mitte'])
        except:
            b.warnungen.append('REF_Antenne ließ sich nicht kippen, nur Ansicht')
        try:
            oben = b.root.bRepBodies.itemByName('REF_Antenne').boundingBox.maxPoint.z * 10
            if abs(oben - g['spule_oben']) > 1.0:
                b.warnungen.append('REF_Antenne liegt nicht wie berechnet (oben {:.1f} statt {:.1f} mm), nur '
                                   'Ansicht'.format(oben, g['spule_oben']))
        except:
            pass
    else:
        b.ring('REF_Antenne', m['xa'], 0, SPULE_AUSSEN, SPULE_INNEN, SPULE_ECKRADIUS, r_innen, *m['antenne_z'])
    z0, zt = m['napf_boden'], m['napf_boden'] + NAPF_H
    xb, rf, ro = m['xb'], NAPF_FUSS_D / 2, NAPF_OBEN_D / 2
    wand = 4.0                                     # Wand und Boden des Napfs (nur Ansicht)
    rf_i = rf + (ro - rf) * wand / NAPF_H - wand   # Innenkante am Boden, parallel zur Außenwand
    try:
        b.drehkoerper('REF_Napf', [(xb, z0 + wand), (xb, z0), (xb + rf, z0), (xb + ro, zt),
                                   (xb + ro - wand, zt), (xb + rf_i, z0 + wand)], xb)
    except:
        napf = b.zylinder('REF_Napf', xb, 0, NAPF_FUSS_D, z0, zt)
        b.zylinder('REF_Napf_innen', xb, 0, NAPF_FUSS_D - 2 * wand, z0 + wand, zt + 1, WEG, napf)
        b.warnungen.append('REF_Napf nur als Zylinder (Drehkörper ging nicht), nur Ansicht')
    w, h, d = SENSOR_PLATINE
    sx0 = m['schlitz_x'][0] + SENSOR_SCHLITZ_SPIEL / 2
    # Mit dem geneigten Sockel steht der Sensor auf den Distanzstücken (unterste Höhe über den Napf)
    frei = [z for z in m['sensor_mitten'] if sicht_frei(m, z) >= SICHT_LUFT]
    if SOCKEL == 'ring' and ring(m)['sensor_frei']:
        frei = ring(m)['sensor_frei']
    zs = m['z_stop'] + ((frei[0] - SENSOR_MITTE_MIN) if (SOCKEL in ('geneigt', 'ring') and frei) else 0.0)
    if MIT_VL53L0X:
        vl = b.quader('REF_VL53L0X', sx0, sx0 + d, -SENSOR_KOERPER_B / 2, SENSOR_KOERPER_B / 2, zs, zs + h)
        lz, lh = SENSOR_LASCHE
        b.quader('REF_VL53L0X_Laschen', sx0, sx0 + d, -w / 2, w / 2, zs + lz - lh / 2, zs + lz + lh / 2, DAZU, vl)
    for name, qx, qy, qz in elektronik_quader(m):
        b.quader(name, qx[0], qx[1], qy[0], qy[1], qz[0], qz[1])
    if seite_art() == 'rund':
        # runde Antenne senkrecht in der linken Wand, liegt unten in der Nut und am Deckel an; FK-134H flach in der Tasche
        g = seite_rund(m)
        ya0, ya1 = g['antenne_y']
        ant = b.zylinder_y('REF_Antenne_seite', g['antenne_xc'], g['antenne_zc'], RUND_AUSSEN, ya0, ya1)
        b.zylinder_y('REF_Antenne_seite_innen', g['antenne_xc'], g['antenne_zc'], RUND_INNEN, ya0 - 1, ya1 + 1, WEG, ant)
        (mx, my, mz) = g['modul']
        b.quader('REF_Lesemodul_seite', mx[0], mx[1], my[0], my[1], mz[0], mz[1])
    elif seite_art() == '97':
        # 97er senkrecht in der linken Wand, liegt unten in der Nut und am Deckel an; ZC-134 hochkant in der Tasche
        g = seite(m)
        xa, za, (ya0, ya1) = g['antenne_xc'], g['antenne_zc'], g['antenne_y']
        a, i = SPULE_AUSSEN / 2, SPULE_INNEN / 2
        b.rahmen_y('REF_Antenne_seite', ((xa - a, xa + a), (za - a, za + a)), ((xa - i, xa + i), (za - i, za + i)),
                   SPULE_ECKRADIUS, r_innen, ya0, ya1)
        (mx, my, mz) = g['modul']
        b.quader('REF_Lesemodul_seite', mx[0], mx[1], my[0], my[1], mz[0], mz[1])


def passprobe_hinweise():
    """Druck und Auswertung der Passprobe (Bericht in Fusion und docs/12)."""
    return [
        'Drucken wie die Station (PETG, Schichthöhe 0,2 mm, ohne Stützen): alle Teile wie modelliert, nur '
        'Probe_Schwalbe_Wand im Slicer wie die Seitenwand mit der Außenseite aufs Bett legen.',
        'Schieber: Streifen mit 1 / 2 / 3 Kerben = 1,8 / 2,0 / 2,2 mm, der mit 2 Kerben ist der echte Schieber. '
        'Er soll sich in der Führung von oben leicht schieben lassen und nicht klappern. Klemmt er: '
        'SCHIEBER_SPIEL (jetzt {}) um 0,2 erhöhen. Wackelt er: um 0,1 senken, aber nur, wenn der 2,2er '
        'noch leicht geht.'.format('{:.1f}'.format(SCHIEBER_SPIEL).replace('.', ',')),
        'Sensorschacht: die echte HW-843 mit angelöteter Stiftleiste von oben einschieben, bis sie auf dem '
        'Anschlag steht. Sie soll ohne Kraft gleiten, die Lötstellen vorn dürfen nicht hängen bleiben, der '
        'Sensorbaustein liegt frei im Fenster, die Dupont-Stecker passen hinten zwischen die Schienen. '
        'Klemmt die Breite: SENSOR_SPIEL, die Dicke: SENSOR_SCHLITZ_SPIEL erhöhen.',
        'Schwalbenschwanz: Wandstück von oben auf die Leiste schieben. Soll mit leichtem Druck gleiten und '
        'ohne Wackeln sitzen. Zu stramm: SCHWALBE_SPIEL erhöhen, wackelt: senken.',
        'Antennendeckel: in die Vertiefung drücken, bis er bündig ist, dann an der Kerbe mit einem '
        'Schraubendreher heraushebeln. Zu stramm: ANT_DECKEL_PRESS senken (0,1), hält nicht: erhöhen (0,2).',
        'Ergebnisse in docs/06 eintragen, Werte im Skript ändern, PASSPROBE = False setzen und die Station '
        'erzeugen.',
    ]


def geneigt_hinweise(m):
    """Druck und Zusammenbau des geneigten Sockels (Bericht in Fusion und docs/12)."""
    g = schraeg(m)
    modul = [q for q in elektronik_quader(m) if q[0] == 'REF_Lesemodul'][0]
    bedarf = (m['L'] - g['xu']) + (modul[1][0] - m['L']) + ZULEITUNG_ZUGABE
    frei = [z for z in m['sensor_mitten'] if sicht_frei(m, z) >= SICHT_LUFT]
    return [
        'Drucken (PETG, ohne Stützen): nur Sockel_geneigt. Auf eine der zwei Seitenflächen legen ({:.0f} x {:.0f} mm '
        'aufs Bett, {:.0f} mm hoch), dann steht der Schrägschlitz senkrecht. Brim 5 mm, Infill 15 %. Box, '
        'Seitenwände, Schieber und Distanzstücke bleiben, der Antennendeckel wird nicht gebraucht.'.format(
            m['L'] - g['x_vorn'], g['grat'][1], SOCKEL_B),
        'Antenne: Sockel auf die Seite legen, die Spule so drehen, dass die Zuleitung an der unteren (hinteren) '
        'Kante rechts liegt, und von unten in den Schrägschlitz schieben, bis sie vorn anstößt. Sockel aufstellen: '
        'Die Spule rutscht zurück, bis ihre untere Kante auf dem Boden steht. Zuleitung in den Sammelkanal hinter '
        'dem Schlitz und durch den Kanal nach hinten zur Box. Damit die Spule beim Anheben nicht herausrutscht, '
        'einen Streifen Klebeband quer über den Schlitz im Boden kleben.',
        'Lesemodul (Antenne angelötet): Der Sockel ist hinten {:.1f} mm hoch und steht vor der Montageöffnung. '
        'Deshalb das Modul bei abgenommener Box auf Höhe des Bodens durch die Montageöffnung schieben, die Zuleitung '
        'in den Durchlass legen, Schieber einstecken. Dann die Box hinter den Sockel stellen und den Sockel hinten '
        'auf die Laschen absenken (Zapfen in die Löcher), die Zuleitung nicht einklemmen. Zuleitung: nötig ca. '
        '{:.0f} von {:.0f} mm (flacher Sockel ca. 91 mm), das Modul in der Box ganz nach vorn legen.'.format(
            g['oben'], bedarf, ANTENNE_ZULEITUNG),
        'Napf steht {:.0f} mm höher (Napfboden {:.1f} mm, Rand {:.1f} mm über dem Boden). VL53L0X mit {} (Sensormitte '
        '{} mm), nur dort geht das Sichtfeld über den Napf hinweg.'.format(
            g['napf_hoeher'], g['napf_boden'], m['napf_rand'],
            'beiden Distanzstücken' if frei and frei[0] >= SENSOR_MITTE_MIN + sum(DISTANZEN) else 'Distanzstücken',
            ' / '.join('{:.0f}'.format(z) for z in frei) if frei else '–'),
        'Seitenwände wie bisher von oben auf die Schwalbenschwänze der Box schieben.',
        "Zurück zum flachen Sockel: SOCKEL = 'flach' setzen (Sockel_flach und Antennendeckel, Sensor wieder ab 80 mm).",
        'REF_-Körper nicht drucken.',
    ]


def akku_hinweise(m):
    """Akkuplatte an der Rückwand (Rev. 19), Bericht in Fusion und docs/12."""
    ak = akku(m)
    gewinde_max = 10.0 - BOX_WAND - 1.6            # M6 x 10 mit Scheibe: so tief geht sie ins Gewinde
    return [
        'Akkuplatte (Rev. 19): hochkant an die Rückwand stellen, die lange Seite waagerecht, Unterkante auf die zwei '
        'Stützen. Von außen eine M6-Schraube mit Scheibe (Ø {:.0f}) durch das Loch Ø {:.1f} in ihr Innengewinde. M6 x 10 '
        'geht {:.0f} mm ins Gewinde: vorher messen, wie tief das Gewinde ist. Die Schraube darf nicht tiefer gehen, '
        'sonst sitzt sie im Gewinde auf oder drückt in die Platte (dann M6 x 8). Nur handfest anziehen, die Rückwand ist {:.1f} mm dick. Ist es doch 1/4"-20 (bei '
        'Kamerazubehör üblich), passt das Loch auch, nur die Schraube ist eine andere.'.format(
            M6_SCHEIBE, M6_LOCH, gewinde_max, BOX_WAND),
        'NP-F750 bei abgenommenem Deckel aufschieben und nach oben herausnehmen. Vor dem Akku bleiben {:.0f} mm zum '
        'Abziehen, darüber ist alles frei. Kabel von 8-V- und USB-Ausgang nach unten oder zur Seite führen, nicht '
        'vor den Akku. Neben der Platte sind je Seite {:.1f} mm frei: Braucht ein gerader Stecker an einer Schmalseite '
        'mehr, AKKUPLATTE_Y verschieben.'.format(AKKU_ABNEHMEN, m['innen_y'] - ak['platte'][1][1]),
        '9-V-Block (nur Variante B oder zum Vergleich) liegend unter der Akkuplatte zwischen den Stützen.',
    ]


def deckel_hinweise(m):
    """Deckel verschrauben (Rev. 22), Bericht in Fusion und docs/12."""
    return [
        'Deckel verschrauben (Rev. 22): vier Einschmelzgewinde M3 (ruthex RX-M3 x {:.1f}) von oben in die Dome der Box, mit '
        'dem Lötkolben senkrecht und langsam einschmelzen, bündig oder 0,1-0,2 mm tiefer. Deckel mit {} (DIN 912 oder ISO '
        '7380) festschrauben, nur handfest. Die Dome enden unter dem Kragen, die Schraube überbrückt {:.1f} mm Luft. '
        'Bohrlehre_Deckel (ausgeblendet) zum Prüfen des Lochbilds an der gedruckten Box.'.format(
            EINSATZ[1], SCHRAUBE_DECKEL, KRAGEN_H + 0.5),
    ]


def rund_hinweise(m):
    """Messen, Druck und Zusammenbau des runden Sockels (Bericht in Fusion und docs/12)."""
    g = rund(m)
    modul = [q for q in elektronik_quader(m) if q[0] == 'REF_Lesemodul'][0]
    bedarf = (m['L'] - g['ausgang_x']) + (modul[1][0] - m['L']) + ZULEITUNG_ZUGABE
    return [
        'Gemessen (26.11.2026): Ring Ø {:.0f} / {:.0f} mm, Zuleitung {:.0f} mm (nötig ca. {:.0f} mm), Modul {:.0f} x {:.0f} '
        'x {:.0f} mm. Noch messen: Dicke des Rings an der dicksten Stelle (RUND_DICKE, angenommen {:.1f} mm, die Nut ist '
        '{:.1f} mm tief) und die Versorgungsspannung des Moduls.'.format(
            RUND_AUSSEN, RUND_INNEN, RUND_ZULEITUNG, bedarf, MODUL_RUND[0], MODUL_RUND[1], MODUL_RUND[2], RUND_DICKE,
            g['nut_z'][1] - g['nut_z'][0]),
        'Drucken (PETG, ohne Stützen): Sockel_rund wie modelliert (Unterseite aufs Bett, {:.0f} x {:.0f} mm), '
        'Antennendeckel_rund flach. Box, Seitenwände, Schieber und Distanzstücke bleiben.'.format(
            m['L'] - g['x_vorn'], 2 * g['rs']),
        'Antenne: von unten in die Ringnut legen und so drehen, dass die Zuleitung hinten rechts (aus Sicht der '
        'Katze) am Kanal herauskommt, Zuleitung durch den Kanal zur Box. Antennendeckel_rund eindrücken, bis er '
        'bündig ist (Klemmrippen). Öffnen: an der Kerbe vorn heraushebeln.',
        'Lesemodul: das neue Modul ({:.0f} x {:.0f} x {:.0f} mm) der Länge nach durch die Montageöffnung schieben (über dem '
        'Sockel {:.1f} mm frei) und in der Box quer vor den Sensorschacht legen. Vor dem Anschließen die '
        'Versorgungsspannung prüfen: Der 8-V-Ausgang der Akkuplatte passt nur, wenn das Modul 8 V verträgt.'.format(
            MODUL_RUND[0], MODUL_RUND[1], MODUL_RUND[2], m['montage_z'][1] - g['h']),
        'Modul FK-134H (fonkan): Pin 1 ANT1 (eckiges Pad), Pin 2 ANT2, Pin 5 TXD (5-V-Pegel, über die Diode an GPIO 26), '
        'Pin 8 GND, Pin 9 VCC 5-9 V. Kondensatoren direkt an die Pins: 2,2 nF und Trimmer 120 pF parallel von Pin 2 nach '
        'Pin 8, 1000 µF mit Plus an Pin 9 und Minus an Pin 8. Trimmer auf größten Modulstrom stellen (docs/12).',
        'Napfboden {:.1f} mm über dem Boden, VL53L0X wie beim flachen Sockel ab 80 mm.'.format(g['napf_boden']),
        "Zurück zur 97er-Antenne: SOCKEL = 'flach' (gedruckter Sockel_flach mit Antennendeckel).",
        'REF_-Körper nicht drucken.',
    ]


def tor_hinweise(m):
    """Test, Druck und Zusammenbau des Tors vor dem Napf (Rev. 25), Bericht in Fusion und docs/12."""
    g = tor(m)
    bedarf = ring_zuleitung(m, g)
    verl = max(0, math.ceil((bedarf - RUND_ZULEITUNG) / 10) * 10)
    u0, u1 = g['oeffnung']
    return [
        'Erst testen, dann drucken: Pappe mit einem Loch Ø {:.0f} mm (Mitte {:.0f} mm über dem Boden) direkt vor den Napf '
        'zwischen die Seitenwände stellen. Steckt die Katze den Kopf hindurch und frisst den Napf leer? Muss sie sich '
        'ducken oder reicht sie nicht bis zum Napfboden: TOR_MITTE_Z ändern. Besser noch die Antenne selbst mit Pappe '
        'dort befestigen und lesen lassen.'.format(2 * g['vi'], g['zc']),
        'Drucken (PETG, ohne Stützen): Sockel_tor auf der Vorderseite des Tors liegend, das Tor flach auf dem Bett (Vertiefung '
        'für den Deckel unten), der Sockel steht {:.0f} mm senkrecht nach oben. Grundfläche {:.0f} x {:.0f} mm, Infill 15 %. '
        'So braucht die runde Öffnung keine Stützen. Antennendeckel_tor flach. Box, Seitenwände, Schieber und Distanzstücke '
        'bleiben.'.format(m['L'] - g['x0'], 2 * g['halb'], g['oben']),
        'Antenne: Sockel_tor auf den Rücken legen, den Ring von vorn in die Ringnut legen und so drehen, dass die Zuleitung '
        'unten rechts (aus Sicht der Katze, bei y = {:.0f}) in den senkrechten Kanal geht, unten in den Kanal unter dem Sockel '
        'und zur Box. Antennendeckel_tor eindrücken, bis er bündig ist (Klemmrippen), seine Zunge deckt den Kanal ab. Öffnen: '
        'an der Kerbe links heraushebeln.'.format(KANAL_Y),
        'Zuleitung: {:.0f} mm, bis ins Lesemodul nötig ca. {:.0f} mm. Am Modul ablöten (Pin 1 und 2) und um mindestens {:.0f} mm '
        'verlängern: zwei Litzen verdrillt, die Lötstellen mit Schrumpfschlauch liegen im Kanal unter dem Sockel ({:.0f} mm '
        'tief). Danach den Trimmer im eingebauten Zustand neu abgleichen (größter Modulstrom).'.format(
            RUND_ZULEITUNG, bedarf, verl + 20, KANAL_T_RING),
        'Lesemodul der Länge nach durch die Montageöffnung (über dem Sockel {:.1f} mm frei), quer vor den Sensorschacht, '
        'Zuleitung in die Kerbe des Schiebers. Sockel_tor auf die Laschen der Box absenken, Seitenwände wie bisher.'.format(
            m['montage_z'][1] - g['h']),
        'Napf in die Mulde hinter dem Tor (Napfboden {:.1f} mm, Rand {:.1f} mm), er lässt sich nach oben herausnehmen. '
        'Öffnung von {:.0f} bis {:.0f} mm über dem Boden. Das Tor steht zwischen den Seitenwänden ({:.0f} mm Luft je Seite) '
        'und ragt {:.0f} mm über sie.'.format(g['napf_boden'], m['napf_rand'], u0, u1, TOR_LUFT_WAND,
                                               max(0.0, g['oben'] - WAND_H)),
        'Sicherheit: Tor und Sockel sind ein Teil, das Tor löst sich nicht. Die Öffnung ist viel weiter als der Hals, der Kopf '
        'geht immer zurück, Umriss und Öffnung sind gerundet. Beim ersten Test beobachten, ob die Katze beim Hochnehmen des '
        'Kopfs den Sockel anhebt (es hält ihn nur sein Gewicht mit dem Napf): dann den Sockel beschweren.',
        'VL53L0X ausgebaut (MIT_VL53L0X = False). Eingebaut würde er ab 80 mm durch die Öffnung über den Napf schauen.'
        if not MIT_VL53L0X else 'VL53L0X schaut durch die Öffnung über den Napf zur Katze.',
        "Zurück zum Keil: SOCKEL = 'keil', zur flachen runden Antenne: SOCKEL = 'rund'.",
        'REF_-Körper nicht drucken.',
    ]


def seite_hinweise(m):
    """Test, Druck und Zusammenbau der Antenne in der linken Seitenwand (Rev. 26: 97er, Rev. 27: rund), Bericht in Fusion
    und docs/12. Leer, wenn SEITE_ANTENNE aus ist."""
    if seite_art() == 'rund':
        return seite_rund_hinweise(m)
    if seite_art() != '97':
        return []
    g = seite(m)
    kx, kz, kd = g['kabel']
    return [
        '97er-Antenne in der linken Seitenwand (SEITE_ANTENNE = \'97\'): Vorher die Freifeld-Reichweite der 97er mit dem Testchip '
        'messen (bisher ca. 15 cm, Messart nicht notiert). Laut Modell liest die Wand bei 15 cm von vorn 56 %, mit dem Chip '
        'links im Nacken fast immer, bei 11 cm nur 24 bzw. 82 % (sim/teststation.py, Teil 9).',
        'Drucken (PETG, ohne Stützen): Seitenwand_links_antenne wie die anderen Wände flach mit der Außenseite aufs Bett, dann '
        'liegen Vertiefung, Nut und Tasche unten (der Rand der Vertiefung ist gegen den Elefantenfuß gebrochen). Über der '
        'Tasche ist eine Brücke von {:.0f} mm. Antennendeckel_seite flach. Die rechte Wand bleibt.'.format(
            g['tasche'][0][1] - g['tasche'][0][0]),
        'Einbauen: Wand mit der Außenseite nach oben hinlegen. Die 97er in die Nut legen und so drehen, dass die Zuleitung '
        'möglichst nah an der hinteren unteren Ecke herauskommt, in den Sammelkanal hinter der Spule und durch den Kanal unten '
        'in die Tasche. Das Lesemodul ZC-134 (Antenne angelötet) hochkant in die Tasche. Versorgung (8 V über Sicherung und S1), '
        'GND und TXD als drei einzelne Litzen durch das Loch Ø {:.0f} im Boden der Tasche zur Box. Antennendeckel_seite eindrücken, '
        'bis er bündig ist, öffnen an der Kerbe hinten.'.format(kd),
        'Box: Die Wand von oben auf die Schwalbenschwänze schieben. In die gedruckte Box durch das Loch im Füllstück (von der '
        'Tasche aus) ein Loch Ø {:.0f} in die linke Seitenwand bohren, {:.0f} mm hinter ihrer Vorderkante und {:.0f} mm über dem '
        'Boden. Die Leitungen hindurchfädeln und in der Box anschließen wie beim FK-134H (TXD über BAT85 an GPIO 26). Zum '
        'Abnehmen der Wand zuerst die Leitungen in der Box abziehen und durch das Loch zurückziehen.'.format(kd, SEITE_KABEL[0], kz),
        'Nie zwei Lesemodule zugleich: Für den Test nur das ZC-134 anschließen. Die runde Antenne samt FK-134H aus Sockel und Box '
        'nehmen, auch abgeschaltet ist sie ein Schwingkreis auf 134 kHz und verstimmt die 97er. Als Sockel geht Sockel_flach '
        '(leere Nut) oder Sockel_rund ohne Antenne, der Napf steht bei beiden gleich.',
        'Sicherheit: Zum Gang bleibt die Wand geschlossen ({:.1f} mm), kein Kabel ist erreichbar, die Leitung geht aus der Tasche '
        'direkt durch das Füllstück in die Box. Die Wand ist {:.0f} mm länger als die rechte, ihre Vorderkante ist gerundet.'.format(
            g['haut'], m['wand_x'][0] - g['wand_x'][0]),
        'Zum Vergleich gibt es eine zweite linke Wand mit der runden Antenne (SEITE_ANTENNE = \'rund\', Rev. 27), sie wird '
        'getauscht. Ohne Antenne in der Wand: SEITE_ANTENNE = None baut wieder die alte linke Wand.',
    ]


def seite_rund_hinweise(m):
    """Druck, Zusammenbau und Tausch der Seitenwand mit der runden Antenne (Rev. 27), Bericht in Fusion und docs/12."""
    g = seite_rund(m)
    kx, kz, kd = g['kabel']
    (tx0, tx1), (tz0, tz1) = g['tasche']
    return [
        'Runde Antenne in der linken Seitenwand (SEITE_ANTENNE = \'rund\'): eine zweite linke Wand zum Tauschen gegen die '
        'Wand mit der 97er (Rev. 26). Laut Modell mit den gemessenen 11 cm des FK-134H 24 % von vorn, mit dem Chip links im '
        'Nacken 88 % (97er in der Wand bei 11 cm: 24 bzw. 82 %), sim/teststation.py, Teil 10. In der rechten Wand läse sie bei '
        'Chip links nie.',
        'Drucken (PETG, ohne Stützen): Seitenwand_links_rund ({:.0f} x {:.0f} mm) wie die anderen Wände flach mit der Außenseite '
        'aufs Bett, dann liegen Vertiefung, Ringnut und Tasche unten. Über der Tasche ist eine Brücke von ca. {:.0f} mm. '
        'Antennendeckel_seite_rund flach.'.format(g['wand_x'][1] - g['wand_x'][0], g['wand_h'], min(tx1 - tx0, tz1 - tz0)),
        'Einbauen: Wand mit der Außenseite nach oben hinlegen. Die runde Antenne in die Ringnut legen und so drehen, dass die '
        'Zuleitung hinten unten am Kanal herauskommt, den Rest der Zuleitung in der Nut neben dem Ring. Das FK-134H flach oben '
        'in die Tasche, Bauteile und Trimmer zum Deckel, die Antennenanschlüsse (Pin 1 und 2) zum Kanal. C1 (2,2 nF) und '
        'Trimmer von Pin 2 nach Pin 8, den Elko (Plus Pin 9, Minus Pin 8) unten in die Tasche, die drei Litzen (8 V über '
        'Sicherung und S1, GND, TXD) durch das Loch Ø {:.0f} im Boden der Tasche. Modul mit einem Stück Moosgummi oder '
        'Klebeband gegen Klappern sichern.'.format(kd),
        'Box: dasselbe Loch wie für die 97er-Wand ({:.0f} mm hinter der Vorderkante der Box, {:.0f} mm hoch), die Box bleibt. '
        'Anschluss wie bisher beim FK-134H (TXD über BAT85 an GPIO 26).'.format(SEITE_KABEL[0], kz),
        'Tauschen: Deckel der Box ab, die drei Litzen in der Box abziehen und durch das Loch zurückziehen, Wand nach oben '
        'abziehen, die andere Wand aufschieben, ihre Litzen hindurchfädeln und anstecken. Nie beide Antennen in der Station: '
        'Die abgeschaltete Antenne ist ein Schwingkreis und verstimmt die andere. Den Sockel leer lassen (Sockel_flach ohne '
        '97er oder Sockel_rund ohne Ring), für beide Wände denselben.',
        'Abgleich: Trimmer im eingebauten Zustand auf größten Modulstrom (Wand aufgesteckt, Deckel der Wand ab, Multimeter in '
        'der 8-V-Litze in der Box), dann Deckel eindrücken. Danach die Reichweite im Gang messen: Testchip längs, 3 cm und 6 cm '
        'neben der Wand, auf Höhe der vorderen Kante des Rings und 3 cm davor.',
        'Sicherheit: Zum Gang bleibt die Wand geschlossen ({:.1f} mm), kein Kabel ist erreichbar, an Pin 1/2 und C1 liegt hohe '
        'Wechselspannung, sie sind unter dem Deckel. Die Wand ist {:.0f} mm höher und vorn {:.1f} mm länger als die rechte, '
        'ihre Vorderkante ist gerundet.'.format(g['haut'], g['wand_h'] - WAND_H, m['wand_x'][0] - g['wand_x'][0]),
        'Wand mit der 97er: SEITE_ANTENNE = \'97\'. Ohne Antenne in der Wand: SEITE_ANTENNE = None.',
    ]


def keil_hinweise(m):
    """Druck und Zusammenbau des Keils mit dem Napf im Ring (Rev. 24), Bericht in Fusion und docs/12."""
    g = keil(m)
    bedarf = ring_zuleitung(m, g)
    verl = max(0, math.ceil((bedarf - RUND_ZULEITUNG) / 10) * 10)
    return [
        'Winkel {:.0f}° (KEIL_NEIGUNG), Napf {:.0f} mm vor der Ringmitte (KEIL_NAPF_VERSATZ). Für einen anderen Winkel nur '
        'Sockel_keil neu drucken, der Antennendeckel_keil passt bei jedem Winkel.'.format(g['grad'], g['versatz']),
        'Drucken (PETG, ohne Stützen): Sockel_keil wie modelliert (Unterseite aufs Bett, {:.0f} x {:.0f} mm, {:.0f} mm hoch, '
        'Infill 10-15 %), Antennendeckel_keil flach (im Modell liegt er schräg, im Slicer auf die große Fläche legen). '
        'Box und Schieber bleiben, die Seitenwände werden länger ({:.0f} mm): neu drucken.'.format(
            m['L'] - g['x_vorn'], 2 * g['breite'], g['kamm'], m['wand_x'][1] - m['wand_x'][0]),
        'Zuleitung: {:.0f} mm, bis ins Lesemodul nötig ca. {:.0f} mm.{} Antenne von oben in die Ringnut legen, so drehen, dass '
        'die Zuleitung hinten rechts (aus Sicht der Katze, bei y = {:.0f}) am Schacht liegt, von oben durch den Schacht in den '
        'Kanal unter dem Sockel und zur Box. Dafür die Zuleitung am Modul ablöten (Pin 1 und 2). Danach den Trimmer neu '
        'abgleichen.'.format(RUND_ZULEITUNG, bedarf,
                             ' Um mindestens {:.0f} mm verlängern (zwei Litzen verdrillt, Schrumpfschlauch).'.format(verl + 20)
                             if verl > 0 else '', KANAL_Y),
        'Antennendeckel_keil eindrücken, bis er bündig ist (Klemmrippen). Öffnen: an der Kerbe vorn heraushebeln.',
        'Lesemodul: Der Keil steht hinten {:.0f} mm hoch vor der Montageöffnung. Das Modul bei abgenommener Box der Länge nach '
        'durch die Montageöffnung legen, Zuleitung in die Kerbe des Schiebers, dann die Box hinter den Sockel stellen und den '
        'Sockel auf die Laschen absenken.'.format(g['kamm']),
        'Napf in den Napfraum mitten im Ring auf die Ablage stellen (Napfboden {:.1f} mm, Rand {:.1f} mm), er lässt sich nach '
        'oben herausnehmen. VL53L0X ausgebaut (MIT_VL53L0X = False).'.format(g['napf_boden'], g['napf_boden'] + NAPF_H),
        "Zurück zum Ring um den Napf: SOCKEL = 'ring', zur flachen runden Antenne: SOCKEL = 'rund'.",
        'REF_-Körper nicht drucken.',
    ]


def ring_hinweise(m):
    """Druck und Zusammenbau des Rings um den Napf (Rev. 20), Bericht in Fusion und docs/12."""
    g = ring(m)
    bedarf = ring_zuleitung(m, g)
    verl = max(0, math.ceil((bedarf - RUND_ZULEITUNG) / 10) * 10)
    # für alle Winkel, die gehen (20-45°), damit nach einem Wechsel nicht neu gelötet werden muss
    alle = [ring_zuleitung(m, gw) for gw in (ring(m, w) for w in range(20, 50, 5)) if gw['T'] is not None]
    verl_alle = max(0, math.ceil((max(alle + [bedarf]) - RUND_ZULEITUNG) / 10) * 10 + 20)
    zs = g['sensor_frei']
    distanz = {0: 'ohne Distanzstück', 10: 'mit dem 10er', 20: 'mit dem 20er', 30: 'mit beiden Distanzstücken'}
    return [
        'Winkel {:.0f}° (RING_NEIGUNG). Für einen anderen Winkel RING_NEIGUNG ändern, das Skript neu laufen lassen und nur '
        'Sockel_ring neu drucken: Antennenträger und Antennendeckel_ring passen bei jedem Winkel.'.format(g['grad']),
        'Drucken (PETG, ohne Stützen): Sockel_ring wie modelliert (Unterseite aufs Bett, {:.0f} x {:.0f} mm, {:.0f} mm hoch), '
        'Antennentraeger mit der glatten Oberseite aufs Bett (Ringnut, Vertiefung und Sacklöcher oben), Antennendeckel_ring '
        'flach. Im Slicer beide auf die große Fläche legen, im Modell liegen sie schräg. Box, Seitenwände, Schieber und '
        'Distanzstücke bleiben.'.format(m['L'] - g['x_vorn'], 2 * g['rs'], g['stuetzen_oben']),
        'Zuleitung: {:.0f} mm, bis ins Lesemodul nötig ca. {:.0f} mm. Am Modul ablöten (Pin 1 und 2) und um mindestens '
        '{:.0f} mm verlängern ({:.0f} mm reichen für jeden Winkel von 20 bis 45°): zwei Litzen verdrillt, Lötstellen mit '
        'Schrumpfschlauch, sie liegen im Kanal unter dem Sockel ({:.0f} mm tief). Danach den Trimmer neu '
        'abgleichen.'.format(RUND_ZULEITUNG, bedarf, verl + 20, verl_alle, KANAL_T_RING),
        'Antenne einlegen: Träger mit der Oberseite nach unten hinlegen, den Ring in die Ringnut legen und so drehen, dass '
        'die Zuleitung vorn rechts (aus Sicht der Katze, bei y = {:.0f}) herauskommt. Zuleitung durch das Loch im '
        'Antennendeckel_ring fädeln, Deckel eindrücken, bis er bündig ist (Klemmrippen). Öffnen: an der Kerbe vorn '
        'heraushebeln.'.format(KANAL_Y),
        'Einbauen: Zuleitung von oben durch die Stütze vorn und den Sockel in den Kanal fädeln, den Träger mit den Ohren auf '
        'die Stifte der Seitenstützen drücken, bis er auf allen drei Stützen aufliegt. Zuleitung im Kanal nach hinten legen, '
        'verlängern, ans Lesemodul löten. Das Modul der Länge nach durch die Montageöffnung in die Box, quer vor den '
        'Sensorschacht, Zuleitung in die Kerbe des Schiebers. Stifte zu stramm: STIFT_SPIEL erhöhen.',
        'Napf: {} Er steht flach in der Mulde (Napfboden {:.1f} mm). Der Träger liegt hinten über dem Napf: Beim Auslecken '
        'hinten kann die Katze mit dem Kopf anstoßen.'.format(
            'zum Herausnehmen schräg nach vorn oben durch die Ringöffnung ziehen.' if g.get('napf_heraus')
            else 'zum Herausnehmen den Träger von den Stiften ziehen und nach vorn klappen. Die Zuleitung bleibt dabei '
                 'in der Stütze, dafür ca. 3 cm Reserve in der Box lassen.',
            g['napf_boden']),
        'VL53L0X {} (Sensormitte {} mm): {}.'.format(
            distanz.get(int(round(zs[0] - SENSOR_MITTE_MIN)), '') if zs else '', ' / '.join('{:.0f}'.format(z) for z in zs),
            'dort schaut er über den Träger' if zs and min(zs) > g['oben'] - 5 else 'dort schaut er durch die Ringöffnung')
        if zs else 'VL53L0X ausgebaut (MIT_VL53L0X = False).',
        "Zurück zum flachen Ring: SOCKEL = 'rund' (Sockel_rund mit Antennendeckel_rund).",
        'REF_-Körper nicht drucken.',
    ]


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        zeilen, fehler = pruefen()
        if PASSPROBE:
            pz, pf = passprobe_pruefen(masse())
            zeilen, fehler = pz, fehler + pf
        if fehler:
            ui.messageBox('Maße passen nicht:\n' + '\n'.join(fehler), SKRIPT_NAME)
            return

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        try:
            doc.name = '{}{}_r{}'.format(SKRIPT_NAME, '_Passprobe' if PASSPROBE else
                                         {'flach': '', 'geneigt': '_geneigt', 'rund': '_rund', 'tor': '_tor',
                                          'ring': '_ring{:.0f}'.format(RING_NEIGUNG),
                                          'keil': '_keil{:.0f}'.format(KEIL_NEIGUNG)}[SOCKEL] +
                                         ({'97': '_seite', 'rund': '_seite_rund', None: ''}[seite_art()]
                                          if not PASSPROBE else ''), REVISION)
        except RuntimeError:
            pass
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        b = Bauer(design, root)
        m = masse()

        if PASSPROBE:
            passprobe_bauen(b, m)
        else:
            if SOCKEL == 'tor':
                sockel_tor_bauen(b, m)
                antennendeckel_tor_bauen(b, m)
            elif SOCKEL == 'keil':
                sockel_keil_bauen(b, m)
                antennendeckel_keil_bauen(b, m)
            elif SOCKEL == 'ring':
                sockel_ring_bauen(b, m)
                traeger_ring_bauen(b, m)
            elif SOCKEL == 'geneigt':
                sockel_geneigt_bauen(b, m)
            elif SOCKEL == 'rund':
                sockel_rund_bauen(b, m)
                antennendeckel_rund_bauen(b, m)
            else:
                sockel_bauen(b, m)
                antennendeckel_bauen(b, m)
            box_bauen(b, m)
            seitenwaende_bauen(b, m)
            if seite_art() == '97':
                antennendeckel_seite_bauen(b, m)
            elif seite_art() == 'rund':
                antennendeckel_seite_rund_bauen(b, m)
            referenz_bauen(b, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        for name in ('Sockel_flach', 'Sockel_geneigt', 'Sockel_rund', 'Sockel_ring', 'Sockel_keil', 'Sockel_tor',
                     'Antennentraeger',
                     'Elektronikbox',
                     'Seitenwand_links', 'Seitenwand_links_antenne', 'Seitenwand_links_rund', 'Seitenwand_rechts'):
            try:
                root.bRepBodies.itemByName(name).opacity = 0.4      # Antenne und Inhalt sichtbar
            except:
                pass
        app.activeViewport.fit()

        w, h, d = SENSOR_PLATINE
        if PASSPROBE:
            validierungs_bericht(app, design, ui, zeilen + [''] + passprobe_hinweise() + b.warnungen)
            return
        if SOCKEL == 'geneigt':
            validierungs_bericht(app, design, ui, zeilen + [''] + geneigt_hinweise(m)[:-1] + akku_hinweise(m) + deckel_hinweise(m) +
                                seite_hinweise(m) + ['REF_-Körper nicht drucken.'] + b.warnungen)
            return
        if SOCKEL == 'rund':
            validierungs_bericht(app, design, ui, zeilen + [''] + rund_hinweise(m)[:-1] + akku_hinweise(m) + deckel_hinweise(m) +
                                seite_hinweise(m) + ['REF_-Körper nicht drucken.'] + b.warnungen)
            return
        if SOCKEL == 'tor':
            validierungs_bericht(app, design, ui, zeilen + [''] + tor_hinweise(m)[:-1] + akku_hinweise(m) + deckel_hinweise(m) +
                                seite_hinweise(m) + ['REF_-Körper nicht drucken.'] + b.warnungen)
            return
        if SOCKEL == 'keil':
            validierungs_bericht(app, design, ui, zeilen + [''] + keil_hinweise(m)[:-1] + akku_hinweise(m) + deckel_hinweise(m) +
                                seite_hinweise(m) + ['REF_-Körper nicht drucken.'] + b.warnungen)
            return
        if SOCKEL == 'ring':
            validierungs_bericht(app, design, ui, zeilen + [''] + ring_hinweise(m)[:-1] + akku_hinweise(m) + deckel_hinweise(m) +
                                seite_hinweise(m) + ['REF_-Körper nicht drucken.'] + b.warnungen)
            return
        hinweise = zeilen + [
            '',
            'Drucken (PETG, ohne Stützen): Sockel, Box und Antennendeckel wie modelliert (Unterseite aufs Bett), '
            'Deckel der Box mit dem Kragen nach oben, Distanzstücke und Schieber flach. Seitenwände flach mit '
            'der Außenseite aufs Bett (Füllstück oben), Infill 10–15 %.',
            'Antenne: von unten in die Nut legen, Zuleitung hinten in den Sammelkanal und durch den Kanal zur '
            'Box. Antennendeckel eindrücken, bis er bündig ist (Klemmrippen). Öffnen: an der Kerbe vorn mit '
            'einem Schraubendreher heraushebeln. Zu stramm oder zu lose: ANT_DECKEL_PRESS ändern.',
            'Box hinter den Sockel stellen, Sockel auf die Laschen absenken: Die Zapfen greifen in die Löcher. '
            'Die Zuleitung dabei nicht einklemmen, das Lesemodul hängt noch draußen.',
            'Lesemodul (Antenne angelötet, hinter dem Sockel ca. {:.0f} mm Zuleitung): Napf heraus, Deckel ab, Schieber '
            'heraus. Das Modul flach (Bauteile oben) über den Sockel hinter der Mulde durch die Montageöffnung in die '
            'Box schieben und von oben auf den Boden legen. Die Zuleitung in den Durchlass legen. Den Schieber von oben '
            'in die zwei Führungen stecken, bis er auf dem Boden steht: Die Kerbe unten sitzt über der Zuleitung, der '
            'Kragen des Deckels hält ihn unten. Herausnehmen: Deckel ab, am Griffloch hochziehen.'.format(
                ANTENNE_ZULEITUNG - (m['L'] - (m['xa'] + m['nut_a'] / 2))),
            'Seitenwände von oben auf die Schwalbenschwänze der Box schieben, bis sie auf dem Boden stehen. '
            'Zu stramm: SCHWALBE_SPIEL erhöhen.',
            'VL53L0X HW-843 ({:.0f} x {:.1f} x {:.1f} mm mit Laschen): Stiftleiste von hinten einstecken und auf der '
            'Sensorseite löten, die langen Stifte zeigen nach hinten, nie zur Katze. Stiftleiste oben, Sensor unten '
            'zur Katze, von oben in den Schacht schieben; der Schacht hält die Platine an den Laschen. Höher mit den '
            'Distanzstücken darunter.'.format(w, h, d),
            'Napf laut Angabe: unten Ø {:.0f}, oben Ø {:.0f}, {:.0f} mm hoch, Napfmulde Ø {:.0f} mm. Annahmen, vor '
            'dem Druck prüfen: Elektronik in der Box (REF_-Quader). Lesemodul {:.0f} x {:.0f} x {:.0f} mm (Höhe mit '
            'Bauteilen gemessen), danach richtet sich die Montageöffnung.'.format(NAPF_FUSS_D, NAPF_OBEN_D, NAPF_H,
                                                                                MULDE_D, *MODUL),
        ] + akku_hinweise(m) + deckel_hinweise(m) + seite_hinweise(m) + [
            'REF_-Körper nicht drucken.',
        ] + b.warnungen
        validierungs_bericht(app, design, ui, hinweise)
    except:
        if ui:
            ui.messageBox('Fehler:\n{}'.format(traceback.format_exc()))


def schnitt_svg(pfad):
    """Schnitt durch die Mitte (y = 0) und Draufsicht mit Sockel, Antenne, Napf, Box, Seitenwänden und
    Sichtfeld des VL53L0X als SVG, maßstäblich, Maße aus masse(), schraeg() und rund(). Gezeichnet wird
    der Sockel, den SOCKEL wählt. Aufruf: python3 Napfstation.py --schnitt"""
    m = masse()
    sk, x_min, z_max, rand = 3.0, min(-40.0, m['xb'] - NAPF_OBEN_D / 2 - 80.0), 195.0, 20.0
    y_max = 100.0                                   # Draufsicht von y = +100 (links) bis -100 (rechts)
    plan_oben = rand + (z_max + 40.0) * sk          # Draufsicht unter dem Schnitt
    X = lambda x: rand + (x - x_min) * sk
    Z = lambda z: rand + (z_max - z) * sk
    Y = lambda y: plan_oben + (y_max - y) * sk
    teile = []

    def poly(punkte, stil, plan=False):
        teile.append('<polygon points="{}" {}/>'.format(
            ' '.join('{:.1f},{:.1f}'.format(X(x), Y(v) if plan else Z(v)) for x, v in punkte), stil))

    def rechteck(x0, x1, v0, v1, stil, plan=False):
        poly([(x0, v0), (x1, v0), (x1, v1), (x0, v1)], stil, plan)

    def kreis(x, y, r, stil):
        teile.append('<circle cx="{:.1f}" cy="{:.1f}" r="{:.1f}" {}/>'.format(X(x), Y(y), r * sk, stil))

    def linie(x0, z0, x1, z1, stil):
        teile.append('<line x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" {}/>'.format(X(x0), Z(z0), X(x1), Z(z1), stil))

    def text(x, v, t, stil='', plan=False):
        teile.append('<text x="{:.1f}" y="{:.1f}" {}>{}</text>'.format(X(x), Y(v) if plan else Z(v), stil, t))

    zahl = lambda v: '{:.1f}'.format(v).replace('.', ',').replace(',0', '')
    xb, hn, ro, rf = m['xb'], m['napf_boden'], NAPF_OBEN_D / 2, NAPF_FUSS_D / 2
    dunkel, duenn = 'stroke="#333" stroke-width="1.2"', 'stroke="#666" stroke-width="0.8"'
    holz, kupfer, gestrichelt = 'fill="#dccfb4" ', 'fill="#b87333" stroke="none"', 'stroke-dasharray="4 3"'
    # --- Schnitt ---
    # Nackenzone wie in sim/teststation.py (0,5-7,5 cm vor dem oberen Napfrand, 9-16 cm über dem Napfboden)
    rechteck(xb - ro - 75, xb - ro - 5, hn + 90, hn + 160, 'fill="#f6dcc0" stroke="none"')
    text(xb - ro - 72, hn + 152, 'Nacken beim Fressen', 'font-size="12"')
    text(xb - ro - 72, hn + 140, '(Annahme im Modell)', 'font-size="12"')
    # Seitenwand dahinter, Box, Sensor mit Sichtfeld
    gs = seite_wand(m)
    if seite_art() == 'rund':
        # zweite linke Wand mit der runden Antenne (Rev. 27): Ring, Kanal, Tasche mit FK-134H und Loch zur Box
        rechteck(gs['wand_x'][0], gs['wand_x'][1], 0, gs['wand_h'], 'fill="none" stroke="#999" ' + gestrichelt)
        text(gs['wand_x'][0] + 3, gs['wand_h'] + 3, 'linke Seitenwand (dahinter, {:.0f} mm hoch)'.format(gs['wand_h']),
             'font-size="12" fill="#777"')
        (a_, b_), (c_, d_) = gs['kanal']
        rechteck(a_, b_, c_, d_, 'fill="none" stroke="#b87333" stroke-width="0.8" ' + gestrichelt)
        teile.append('<circle cx="{:.1f}" cy="{:.1f}" r="{:.1f}" fill="none" stroke="#b87333" stroke-width="{:.1f}"/>'.format(
            X(gs['antenne_xc']), Z(gs['antenne_zc']), (RUND_AUSSEN + RUND_INNEN) / 4 * sk,
            max(1.5, (RUND_AUSSEN - RUND_INNEN) / 2 * sk)))
        text(gs['antenne_xc'] - 48, gs['antenne_zc'] - 22, 'runde Antenne in der linken Wand', 'font-size="12" fill="#7a4a1f"')
    elif seite_art() == '97':
        # linke Wand mit der 97er (Rev. 26): Spule, Sammelkanal, Kanal, Tasche mit Lesemodul und Loch zur Box
        rechteck(gs['wand_x'][0], gs['wand_x'][1], 0, WAND_H, 'fill="none" stroke="#999" ' + gestrichelt)
        text(gs['wand_x'][0] + 3, WAND_H - 12, 'linke Seitenwand (dahinter)', 'font-size="12" fill="#777"')
        for teil in ('sammel', 'kanal'):
            (a_, b_), (c_, d_) = gs[teil]
            rechteck(a_, b_, c_, d_, 'fill="none" stroke="#b87333" stroke-width="0.8" ' + gestrichelt)
        xa_, za_ = gs['antenne_xc'], gs['antenne_zc']
        ha_ = (SPULE_AUSSEN + SPULE_INNEN) / 4
        rechteck(xa_ - ha_, xa_ + ha_, za_ - ha_, za_ + ha_, 'fill="none" stroke="#b87333" stroke-width="{:.1f}"'.format(
            (SPULE_AUSSEN - SPULE_INNEN) / 2 * sk))
        text(xa_ - ha_ + 4, za_ + ha_ - 12, '97er in der linken Wand', 'font-size="12" fill="#7a4a1f"')
    else:
        rechteck(m['wand_x'][0], m['wand_x'][1], 0, WAND_H, 'fill="none" stroke="#999" ' + gestrichelt)
        text(m['wand_x'][0] + 3, WAND_H - 12, 'Seitenwand (dahinter)', 'font-size="12" fill="#777"')
    x0, x1 = m['box_x']
    rechteck(x0, x1, 0, BOX_H, 'fill="#eee" ' + dunkel)
    rechteck(m['xf'], x1 - BOX_WAND, BOX_BODEN, BOX_H + 1, 'fill="#fafafa" stroke="none"')
    text(x0 + 6, 60 if SEITE_ANTENNE else 40, 'Elektronikbox', 'font-size="12"')
    # Akkuplatte mit NP-F750 an der Rückwand (Rev. 19), Stützen dahinter, M6-Schraube durch die Rückwand
    ak = akku(m)
    for st in ak['stuetzen'][:1]:
        rechteck(st[0][0], st[0][1], st[2][0], st[2][1], 'fill="none" stroke="#777" ' + gestrichelt)
    (px, _, pz), (nx, _, nz) = ak['platte'], ak['npf']
    rechteck(px[0], px[1], pz[0], pz[1], 'fill="#555" stroke="none"')
    rechteck(nx[0], nx[1], nz[0], nz[1], 'fill="#8a8a8a" ' + duenn)
    _, lz = ak['loch']
    rechteck(px[1] - 8, x1 + 1.6, lz - M6_LOCH / 2 + 0.6, lz + M6_LOCH / 2 - 0.6, 'fill="#333" stroke="none"')
    rechteck(x1, x1 + 1.6, lz - M6_SCHEIBE / 2, lz + M6_SCHEIBE / 2, 'fill="#333" stroke="none"')
    rechteck(x1 + 1.6, x1 + 5.6, lz - 5, lz + 5, 'fill="#333" stroke="none"')
    text(nx[0] + 2, nz[1] + 5, 'NP-F750 auf der Akkuplatte', 'font-size="11"')
    text(x1 + 1, lz + 9, 'M6', 'font-size="11"')
    if SEITE_ANTENNE:
        # Tasche mit dem Lesemodul im Füllstück der linken Wand, hinter der Box (dahinter), und das Loch zur Box
        (a_, b_), (c_, d_) = gs['tasche']
        rechteck(a_, b_, c_, d_, 'fill="none" stroke="#777" ' + gestrichelt)
        (a_, b_), _, (c_, d_) = gs['modul']
        rechteck(a_, b_, c_, d_, 'fill="#9bb59b" fill-opacity="0.6" stroke="none"')
        kx_, kz_, kd_ = gs['kabel']
        teile.append('<circle cx="{:.1f}" cy="{:.1f}" r="{:.1f}" fill="#fff" stroke="#333"/>'.format(
            X(kx_), Z(kz_), kd_ / 2 * sk))
        if gs['art'] == 'rund':             # über der Tasche steht die Beschriftung der Box
            text(gs['tasche'][0][0], gs['tasche'][1][0] - 9, 'FK-134H (in der Wand)', 'font-size="11" fill="#555"')
        else:
            text(gs['tasche'][0][0], gs['tasche'][1][1] + 4, 'ZC-134 (in der Wand)', 'font-size="11" fill="#555"')
    frei = [z for z in m['sensor_mitten'] if sicht_frei(m, z) >= SICHT_LUFT]
    if SOCKEL == 'ring':
        frei = ring(m)['sensor_frei']
    zs = frei[0] if frei else SENSOR_MITTE_MIN
    t = math.tan(math.radians(SENSOR_FOV / 2))
    if MIT_VL53L0X:
        for vz in (1, -1):
            linie(m['sensor_x'], zs, x_min, zs + vz * t * (m['sensor_x'] - x_min), 'stroke="#c33" stroke-dasharray="3 3"')
        rechteck(m['sensor_x'], m['sensor_x'] + SENSOR_PLATINE[2], zs - SENSOR_CHIP_UNTEN, zs - SENSOR_CHIP_UNTEN +
                 SENSOR_PLATINE[1], 'fill="#c33" stroke="none"')
        text(m['xf'] + 6, zs + 6, 'VL53L0X {} mm'.format(zahl(zs)), 'font-size="12" fill="#c33"')
    else:
        text(m['xf'] + 6, 95, 'ohne VL53L0X', 'font-size="12" fill="#999"')
    # Sockel, Schlitz bzw. Nut, Mulde, Antenne
    if SOCKEL == 'tor':
        g = tor(m)
        x0t, x1t, zc, h = g['x0'], g['x1'], g['zc'], g['h']
        u0, u1 = g['oeffnung']
        sb, sl, sh = TOR_STUETZE
        poly([(x1t, h), (x1t + sl, h), (x1t, h + sh)], 'fill="none" stroke="#777" ' + gestrichelt)   # Knotenblech (Seite)
        rechteck(x0t, m['L'], 0, h, holz + dunkel)
        rechteck(x0t, x1t, 0, u0, holz + dunkel)
        rechteck(x0t, x1t, u1, g['oben'], holz + dunkel)
        for vz in (-1, 1):                              # Nut, Deckel und Antenne oben und unten
            a, b_ = sorted((zc + vz * g['ri'], zc + vz * g['ra']))
            rechteck(g['nut_x'][0], g['nut_x'][1], a, b_, 'fill="#fff" stroke="none"')
            a, b_ = sorted((zc + vz * g['vi'], zc + vz * g['va']))
            rechteck(x0t, x0t + ANT_DECKEL_D, a, b_, 'fill="#9a9a9a" stroke="none"')
            a, b_ = sorted((g['antenne_zc'] + vz * RUND_INNEN / 2, g['antenne_zc'] + vz * RUND_AUSSEN / 2))
            rechteck(g['antenne_x'][0], g['antenne_x'][1], a, b_, kupfer)
        linie(x0t - 4, zc, x1t + 4, zc, 'stroke="#b87333" stroke-width="0.8" stroke-dasharray="2 2"')
        mulde_b, oben = g['napf_boden'], h
        text(x0t - 52, g['oben'] + 6, 'Tor, Antenne Ø {:.0f} senkrecht'.format(RUND_AUSSEN), 'font-size="12" fill="#7a4a1f"')
        text(x0t - 52, zc + 4, 'Öffnung', 'font-size="11" fill="#555"')
        text(x0t - 52, zc - 9, 'Ø {:.0f}'.format(2 * g['vi']), 'font-size="11" fill="#555"')
        text(x1t + 4, h + sh - 4, 'Knotenblech (Seite)', 'font-size="11" fill="#555"')
        text(x0t - 30, -9, 'Zuleitung unten rechts im Kanal in der Vorderseite, dann unter dem Sockel zur Box',
             'font-size="11" fill="#555"')
        titel = 'Tor vor dem Napf'
    elif SOCKEL == 'keil':
        g = keil(m)
        welt = g['welt']
        poly(g['profil'], holz + dunkel)
        xn, H = g['napf_x'], g['ablage']
        rechteck(xn - g['podest_r'], xn + g['podest_r'], 0, H, holz + 'stroke="none"')          # Ablage
        (_, za_), (_, zo_), (ro_, _), (ru_, _) = g['napfraum']
        poly([(2 * xn - ru_, H), (ru_, H), (ro_, zo_), (2 * xn - ro_, zo_)], 'fill="#fff" stroke="none"')   # Napfraum
        for xs_ in (-1, 1):                                               # Wand des Napfraums nur im Keil zeichnen
            x_a, x_b = xn + xs_ * (ru_ - xn), xn + xs_ * (ro_ - xn)
            z_b = H + (zo_ - H) * 1.0
            pkt = [(x_a + (x_b - x_a) * i / 40.0, H + (z_b - H) * i / 40.0) for i in range(41)]
            pkt = [(x, z) for x, z in pkt if z <= g['schraege'](x) + 0.01 and g['x_vorn'] <= x <= m['L']]
            if len(pkt) > 1:
                linie(pkt[0][0], pkt[0][1], pkt[-1][0], pkt[-1][1], dunkel)
        linie(xn - g['podest_r'], H, xn + g['podest_r'], H, dunkel)

        def schnitt_uw(u0, u1, w0, w1, stil):
            poly([welt(u, 0.0, w)[0::2] for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))], stil)
        for vz in (-1, 1):                              # Nut, Deckel und Antenne vorn und hinten
            a, b_ = sorted((vz * g['ri'], vz * g['ra']))
            schnitt_uw(a, b_, -g['tief'], -ANT_DECKEL_D, 'fill="#fff" stroke="none"')
            a, b_ = sorted((vz * g['vi'], vz * g['va']))
            schnitt_uw(a, b_, -ANT_DECKEL_D, 0.0, 'fill="#9a9a9a" stroke="none"')
            a, b_ = sorted((vz * RUND_INNEN / 2, vz * RUND_AUSSEN / 2))
            schnitt_uw(a, b_, g['antenne_w'][0], g['antenne_w'][1], kupfer)
        (lx0, lx1), _ = g['leitung_loch']                # Schacht der Zuleitung (bei y = KANAL_Y, hinter dem Schnitt)
        poly([(lx0, 0), (lx1, 0), (lx1, g['leitung_oben']), (lx0, g['leitung_oben'])], 'fill="none" stroke="#777" ' +
             gestrichelt)
        mulde_b, oben = g['napf_boden'], H
        text(g['x_vorn'] - 30, 100, 'Antenne Ø {:.0f} versteckt im Keil, {:.0f}°, Napf mitten im Ring'.format(
            RUND_AUSSEN, g['grad']), 'font-size="12" fill="#7a4a1f"')
        text(m['L'] - 62, g['kamm'] + 8, 'Kamm {} mm'.format(zahl(g['kamm'])), 'font-size="11" fill="#555"')
        text(g['x_vorn'] - 30, -9, 'Zuleitung durch den Schacht im Keil (gestrichelt) in den Kanal unter dem Sockel, zur Box',
             'font-size="11" fill="#555"')
        titel = 'Keil mit Napf im Ring, {:.0f}°'.format(g['grad'])
    elif SOCKEL == 'ring':
        g = ring(m)
        welt, ebene, h = g['welt'], g['ebene'], g['h']
        rechteck(g['x_vorn'], m['L'], 0, h, holz + dunkel)
        for name, (sx0, sx1), _ in g['stuetzen']:       # Stützen liegen neben dem Schnitt
            poly([(sx0, h), (sx1, h), (sx1, ebene(sx1)), (sx0, ebene(sx0))], 'fill="none" stroke="#777" ' + gestrichelt)
        sx0, sx1 = g['stuetzen'][0][1]
        text(sx0 - 4, g['napf_boden'] + NAPF_H + 4, 'Stützen (seitlich)', 'font-size="11" fill="#555"')

        def schnitt_uw(u0, u1, w0, w1, stil):
            poly([welt(u, 0.0, w)[0::2] for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))], stil)
        for vz in (-1, 1):                              # Träger, Deckel, Nut und Antenne vorn und hinten
            a, b_ = sorted((vz * g['r_in'], vz * g['r_aus']))
            schnitt_uw(a, b_, 0.0, g['dicke'], holz + dunkel)
            a, b_ = sorted((vz * g['ri'], vz * g['ra']))
            schnitt_uw(a, b_, g['nut_w'][0], g['nut_w'][1], 'fill="#fff" stroke="none"')
            a, b_ = sorted((vz * g['vi'], vz * g['va']))
            schnitt_uw(a, b_, 0.0, ANT_DECKEL_D, 'fill="#9a9a9a" stroke="none"')
            a, b_ = sorted((vz * RUND_INNEN / 2, vz * RUND_AUSSEN / 2))
            schnitt_uw(a, b_, g['antenne_w'][0], g['antenne_w'][1], kupfer)
        mulde_b, oben = g['napf_boden'], h
        text(g['x_vorn'] + 2, g['napf_boden'] + NAPF_H + 16, 'Antennenträger {:.0f}°, Antenne Ø {:.0f}'.format(
            g['grad'], RUND_AUSSEN), 'font-size="12" fill="#7a4a1f"')
        xh, _, zh = welt(g['r_aus'], 0.0, g['dicke'])
        text(xh - 48, zh + 8, 'oben {} mm'.format(zahl(g['oben'])), 'font-size="11" fill="#555"')
        text(g['x_vorn'] + 2, -9, 'Zuleitung aus dem Träger durch die Stütze vorn (gestrichelt) in den Kanal unter dem '
             'Sockel, zur Box', 'font-size="11" fill="#555"')
        titel = 'Ring um den Napf, {:.0f}°'.format(g['grad'])
    elif SOCKEL == 'geneigt':
        g = schraeg(m)
        poly(g['profil'], holz + dunkel)
        poly([(x, max(z, 0.0)) for x, z in g['schlitz']], 'fill="#fff" ' + duenn)
        rechteck(g['sammel_x'][0], g['sammel_x'][1], 0, KANAL_T, 'fill="#fff" stroke="none"')
        poly(g['spule'], 'fill="#b87333" stroke="#7a4a1f" stroke-width="0.8"')
        mulde_b, oben = g['napf_boden'], g['oben']
        text(g['x_vorn'] + 2, g['grat'][1] + 4, 'Nase {} mm'.format(zahl(g['grat'][1])), 'font-size="12"')
        xm, zm = g['spule_mitte']
        text(xm - 30, zm - 16, 'Antenne {:.0f}°, im Schrägschlitz'.format(g['grad']), 'font-size="12" fill="#7a4a1f"')
        text(g['xu'] + 2, -9, 'Schlitz unten offen', 'font-size="11" fill="#555"')
        titel = 'geneigter Sockel'
    elif SOCKEL == 'rund':
        g = rund(m)
        xc, (z0, z1) = g['xc'], g['nut_z']
        rechteck(g['x_vorn'], m['L'], 0, g['h'], holz + dunkel)
        for vz in (-1, 1):
            a, b = sorted((xc + vz * g['ri'], xc + vz * g['ra']))
            rechteck(a, b, z0, z1, 'fill="#fff" stroke="none"')
            a, b = sorted((xc + vz * g['vi'], xc + vz * g['va']))
            rechteck(a, b, 0, ANT_DECKEL_D, 'fill="#9a9a9a" stroke="none"')
            a, b = sorted((xc + vz * RUND_INNEN / 2, xc + vz * RUND_AUSSEN / 2))
            rechteck(a, b, g['antenne_z'][0], g['antenne_z'][1], kupfer)
        mulde_b, oben = g['napf_boden'], g['h']
        text(g['x_vorn'] + 2, -9, 'Antenne Ø {:.0f} in der Ringnut, darunter der Antennendeckel'.format(
            RUND_AUSSEN), 'font-size="11" fill="#7a4a1f"')
        titel = 'Sockel für die runde Antenne'
    else:
        rechteck(0, m['L'], 0, SOCKEL_H, holz + dunkel)
        za = m['antenne_z']
        rechteck(m['xa'] - SPULE_AUSSEN / 2, m['xa'] + SPULE_AUSSEN / 2, za[0], za[1],
                 'fill="#fff" stroke="none"' if SEITE_ANTENNE else kupfer)
        if SEITE_ANTENNE:
            text(2, -9, 'Nut im Sockel leer: nur das Lesemodul in der Wand ist angeschlossen', 'font-size="11" fill="#555"')
        mulde_b, oben = m['mulde_boden'], SOCKEL_H
        titel = 'flacher Sockel'
    rechteck(xb - MULDE_D / 2, xb + MULDE_D / 2, mulde_b, oben + 0.5, 'fill="#fff" stroke="none"')
    # Napf (Kegelstumpf)
    poly([(xb - rf, hn), (xb + rf, hn), (xb + ro, hn + NAPF_H), (xb - ro, hn + NAPF_H)],
         'fill="#cfe3f3" fill-opacity="0.8" ' + dunkel)
    text(xb - 30, hn + NAPF_H / 2, 'Napf, Boden {} mm'.format(zahl(hn)), 'font-size="12"')
    # Boden und Maße
    linie(x_min, 0, x1 + 5, 0, 'stroke="#333" stroke-width="1.5"')
    for x, beschriftung in ((xb, 'Napfmitte'), (x0, 'Box')):
        linie(x, -1, x, -5, duenn)
        text(x - 30 if beschriftung == 'Napfmitte' else x - 8, -17, '{} {}'.format(beschriftung, zahl(x)),
             'font-size="11" fill="#555"')
    text(x_min + 2, 20, '◀ Katze', 'font-size="13"')
    if gs:
        titel += ', {} in der linken Seitenwand'.format('runde Antenne' if gs['art'] == 'rund' else '97er')
    text(x_min + 2, z_max - 8, 'Napfstation, {} (Rev. {}): Schnitt in der Mitte und Draufsicht, Maße in mm'.format(
        titel, REVISION), 'font-size="14" font-weight="bold"')
    # --- Draufsicht ---
    text(x_min + 2, y_max - 4, 'Draufsicht', 'font-size="13" font-weight="bold"', plan=True)
    for vz in (1, -1):                              # Seitenwände
        wx0 = gs['wand_x'][0] if (vz == 1 and gs) else m['wand_x'][0]
        wd = gs['wand_d'] if (vz == 1 and gs) else WAND_D
        rechteck(wx0, m['wand_x'][1], vz * m['gang_y'], vz * (m['gang_y'] + wd),
                 'fill="#eee" stroke="#999"', plan=True)
    if gs:
        (a_, b_), (c_, d_) = gs['tasche'][0], gs['tasche_y']
        rechteck(a_, b_, c_, d_, 'fill="#fff" stroke="#777"', plan=True)
        mx_, my_, _ = gs['modul']
        rechteck(mx_[0], mx_[1], my_[0], my_[1], 'fill="#9bb59b" stroke="none"', plan=True)
        kx_, _, kd_ = gs['kabel']
        rechteck(kx_ - kd_ / 2, kx_ + kd_ / 2, m['innen_y'], gs['tasche_y'][0], 'fill="#fff" stroke="#333"', plan=True)
        ya0_, ya1_ = gs['antenne_y']
        breite_ = RUND_AUSSEN if gs['art'] == 'rund' else SPULE_AUSSEN
        rechteck(gs['antenne_xc'] - breite_ / 2, gs['antenne_xc'] + breite_ / 2, ya0_, ya1_, kupfer, plan=True)
        text(gs['antenne_xc'] + breite_ / 2 - 8, m['gang_y'] + gs['wand_d'] + 3,
             '{} in der linken Wand'.format('runde Antenne' if gs['art'] == 'rund' else '97er'),
             'font-size="11" fill="#7a4a1f"', plan=True)
    rechteck(x0, x1, -SOCKEL_B / 2, SOCKEL_B / 2, 'fill="#eee" ' + dunkel, plan=True)
    text(x0 + 6, 0, 'Box', 'font-size="12"', plan=True)
    rechteck(nx[0], nx[1], ak['npf'][1][0], ak['npf'][1][1], 'fill="#8a8a8a" ' + duenn, plan=True)
    rechteck(px[0], px[1], ak['platte'][1][0], ak['platte'][1][1], 'fill="#555" stroke="none"', plan=True)
    for st in ak['stuetzen']:
        rechteck(st[0][0], st[0][1], st[1][0], st[1][1], 'fill="none" stroke="#777" ' + gestrichelt, plan=True)
    rechteck(x1, x1 + 5.6, -5, 5, 'fill="#333" stroke="none"', plan=True)
    text(nx[0] + 2, -2, 'Akku', 'font-size="12"', plan=True)
    for (rx, ry, _) in einsatz_dome(m)['raum']:     # Dome mit den Gewindeeinsätzen für den Deckel (Rev. 22)
        rechteck(rx[0], rx[1], ry[0], ry[1], 'fill="#ccc" ' + duenn, plan=True)
    for xm, ym in einsatz_dome(m)['punkte']:
        kreis(xm, ym, EINSATZ[0] / 2, 'fill="#333" stroke="none"')
    if SOCKEL == 'tor':
        rechteck(g['x0'], m['L'], -g['halb'], g['halb'], holz + dunkel, plan=True)
        for y0_, y1_ in g['stuetzen_y']:
            rechteck(g['x1'], g['x1'] + TOR_STUETZE[1], y0_, y1_, 'fill="#c9b994" ' + duenn, plan=True)
        rechteck(g['x0'], g['x1'], -g['halb'], g['halb'], 'fill="#c9b994" ' + dunkel, plan=True)
        rechteck(g['antenne_x'][0], g['antenne_x'][1], -RUND_AUSSEN / 2, RUND_AUSSEN / 2, kupfer, plan=True)
        kanal_x = g['kanal_x']
        text(g['x0'] - 2, g['halb'] + 12, 'Tor mit der Antenne (senkrecht)', 'font-size="12" fill="#7a4a1f"', plan=True)
    elif SOCKEL == 'keil':
        rechteck(g['x_vorn'], m['L'], -g['breite'], g['breite'], holz + dunkel, plan=True)

        def umriss_keil(r, stil):
            poly([(welt(r * math.cos(w), r * math.sin(w), 0.0)[0], r * math.sin(w))
                  for w in [2 * math.pi * i / 96 for i in range(96)]], stil, plan=True)
        umriss_keil(g['va'], 'fill="#9a9a9a" fill-opacity="0.5" stroke="none"')
        umriss_keil(g['vi'], 'fill="#dccfb4" stroke="none"')
        umriss_keil((RUND_AUSSEN + RUND_INNEN) / 4, 'fill="none" stroke="#b87333" stroke-width="{:.1f}"'.format(
            (RUND_AUSSEN - RUND_INNEN) / 2 * sk))
        kreis(g['napf_x'], 0, g['podest_r'], 'fill="none" stroke="#333" stroke-width="1"')
        (lx0, lx1), (ly0, ly1) = g['leitung_loch']
        rechteck(lx0, lx1, ly0, ly1, 'fill="#777" stroke="none"', plan=True)
        kanal_x = g['kanal_x']
        text(g['x_vorn'] + 4, g['breite'] - 10, 'Keil, Antenne Ø {:.0f} unter dem Deckel'.format(RUND_AUSSEN),
             'font-size="12" fill="#7a4a1f"', plan=True)
    elif SOCKEL == 'ring':
        bogen = [(g['sockel_x'] + g['rs'] * math.cos(w), g['rs'] * math.sin(w))
                 for w in [math.pi / 2 + math.pi * i / 48 for i in range(49)]]
        poly([(m['L'], -g['rs']), (m['L'], g['rs'])] + bogen, holz + dunkel, plan=True)
        for name, xx, yy in g['stuetzen']:
            rechteck(xx[0], xx[1], yy[0], yy[1], 'fill="#c9b994" ' + duenn, plan=True)

        def umriss(r, stil):
            poly([(welt(r * math.cos(w), r * math.sin(w), 0.0)[0], r * math.sin(w))
                  for w in [2 * math.pi * i / 96 for i in range(96)]], stil, plan=True)
        umriss(g['r_aus'], 'fill="none" ' + dunkel)
        umriss(g['r_in'], 'fill="none" ' + dunkel)
        umriss((RUND_AUSSEN + RUND_INNEN) / 4, 'fill="none" stroke="#b87333" stroke-width="{:.1f}"'.format(
            (RUND_AUSSEN - RUND_INNEN) / 2 * sk))
        for vz in (1, -1):                              # Ohren mit Stift
            x0_, x1_ = welt(-OHR[0] / 2, 0, 0)[0], welt(OHR[0] / 2, 0, 0)[0]
            rechteck(x0_, x1_, vz * g['r_aus'], vz * g['ohr_v'][1], 'fill="none" ' + dunkel, plan=True)
            kreis(welt(0, 0, 0)[0], vz * g['stift_v'], STIFT_D / 2, 'fill="#777" stroke="none"')
        kanal_x = g['kanal_x']
        text(g['vorn'] + 4, g['r_aus'] - 14, 'Antennenträger, Antenne Ø {:.0f}'.format(RUND_AUSSEN),
             'font-size="12" fill="#7a4a1f"', plan=True)
    elif SOCKEL == 'rund':
        bogen = [(g['xc'] + g['rs'] * math.cos(w), g['rs'] * math.sin(w))
                 for w in [math.pi / 2 + math.pi * i / 48 for i in range(49)]]
        poly([(m['L'], -g['rs']), (m['L'], g['rs'])] + bogen, holz + dunkel, plan=True)
        kreis(g['xc'], 0, g['va'], 'fill="none" stroke="#777" ' + gestrichelt)
        kreis(g['xc'], 0, (RUND_AUSSEN + RUND_INNEN) / 4, 'fill="none" stroke="#b87333" stroke-width="{:.1f}"'.format(
            (RUND_AUSSEN - RUND_INNEN) / 2 * sk))
        kanal_x = g['kanal_x']
        text(g['xc'] - 25, -g['ra'] + 8, 'Antenne Ø {:.0f}'.format(RUND_AUSSEN), 'font-size="12" fill="#7a4a1f"', plan=True)
    else:
        xv = schraeg(m)['x_vorn'] if SOCKEL == 'geneigt' else 0.0
        rechteck(xv, m['L'], -SOCKEL_B / 2, SOCKEL_B / 2, holz + dunkel, plan=True)
        if SOCKEL == 'geneigt':
            g = schraeg(m)
            xs = [p[0] for p in g['spule']]
            ant = (min(xs), max(xs))
            kanal_x = g['kanal_x']
        else:
            ant = (m['xa'] - SPULE_AUSSEN / 2, m['xa'] + SPULE_AUSSEN / 2)
            kanal_x = m['kanal_x']
        leer = SEITE_ANTENNE and SOCKEL == 'flach'
        rechteck(ant[0], ant[1], -SPULE_AUSSEN / 2, SPULE_AUSSEN / 2, 'fill="none" stroke="#{}" stroke-width="4"{}'.format(
            '999' if leer else 'b87333', ' ' + gestrichelt if leer else ''), plan=True)
        text(ant[0] + 4, SPULE_AUSSEN / 2 - 8, 'Nut leer' if leer else '97er-Antenne', 'font-size="12" fill="#7a4a1f"',
             plan=True)
    rechteck(kanal_x[0], m['L'], KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2, 'fill="none" stroke="#777" ' + gestrichelt,
             plan=True)
    for vz in (1, -1):                              # Taschen für die Laschen der Box
        rechteck(m['tasche_x'][0], m['L'], vz * (LASCHE_Y - LASCHE_B / 2), vz * (LASCHE_Y + LASCHE_B / 2),
                 'fill="none" stroke="#777" ' + gestrichelt, plan=True)
    kreis(xb, 0, rf, 'fill="#cfe3f3" fill-opacity="0.8" ' + dunkel)
    kreis(xb, 0, ro, 'fill="none" stroke="#333" ' + gestrichelt)
    text(xb - 14, 3, 'Napf', 'font-size="12"', plan=True)
    text(x_min + 2, 4, '◀ Katze', 'font-size="13"', plan=True)
    breite, hoehe = X(x1 + 10) + rand, Y(-y_max) + rand
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" viewBox="0 0 {:.0f} {:.0f}" '
           'font-family="Helvetica, Arial, sans-serif">'.format(breite, hoehe, breite, hoehe),
           '<rect width="100%" height="100%" fill="#fff"/>'] + teile + ['</svg>']
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(svg) + '\n')
    return pfad


if __name__ == '__main__' and adsk is None:
    if '--schnitt' in sys.argv:
        import os
        print('geschrieben:', schnitt_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                      'schnitt_{}{}.svg'.format(SOCKEL, {'97': '_seite',
                                                                                         'rund': '_seite_rund',
                                                                                         None: ''}[seite_art()]))))
    z, f = pruefen()
    if PASSPROBE or '--passprobe' in sys.argv:
        pz, pf = passprobe_pruefen(masse())
        z, f = z + [''] + pz, f + pf
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
