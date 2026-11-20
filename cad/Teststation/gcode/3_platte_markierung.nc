; ChipRead Teststation: Platte: Markierung
; erzeugt von cad/Teststation/laser.py, nicht von Hand ändern
; Vorher: Homing, Werkstück an den Anschlag, Autofokus (Z0 = Oberfläche),
;         Air Assist und Absaugung an, Schutzbrille, Makro Rahmen.
; Nie unbeaufsichtigt lasern.
; Platte 155 x 135 x 25 mm, Vorderkante (Katze) rechts am Anschlag.
G21 G90 G54 G17
M5 S0
G0 Z0
; --- Mittelstriche, Ziffern: F3000 S300, 1 Durchgang/Durchgänge
M4 S0
G0 X-1.500 Y67.500
G1 F3000 S300
G1 X-4.614 Y67.500
G0 X-148.500 Y67.500
G1 F3000 S300
G1 X-153.500 Y67.500
G0 X-74.597 Y12.500
G1 F3000 S300
G1 X-74.597 Y10.500
G0 X-74.597 Y10.500
G1 F3000 S300
G1 X-74.597 Y8.500
G0 X-8.750 Y12.500
G1 F3000 S300
G1 X-6.750 Y12.500
G0 X-6.750 Y12.500
G1 F3000 S300
G1 X-6.750 Y10.500
G0 X-8.750 Y8.500
G1 F3000 S300
G1 X-6.750 Y8.500
G0 X-8.750 Y8.500
G1 F3000 S300
G1 X-8.750 Y10.500
G0 X-8.750 Y10.500
G1 F3000 S300
G1 X-6.750 Y10.500
M5 S0
G0 Z0
M5 S0
G0 Z0
G0 X0 Y0
M2
