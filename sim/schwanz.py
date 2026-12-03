"""Schwanzschutz an der Kastenfalle: Kann die fallende Tür den Schwanz treffen?

Rechnet nach (Maße wie im CAD-Modell cad/Kastenfalle, Rev. 25):

1. Spalte an der Tür: Wo bildet die fallende Tür mit einer festen Kante eine
   Scherstelle, und wie viel bleibt unter der geschlossenen Tür frei?
2. Reichweite: Wo liegt die Schwanzspitze im Moment des Auslösens, wenn der
   Schwanz ganz ausgestreckt nach hinten am Boden liegt?
3. Wucht: Wie viel Energie bringt die Tür mit, und welche Kraft wirkt grob,
   wenn sie trotzdem etwas trifft?

Katzenmaße sind Schätz- bzw. Literaturwerte, keine Messungen. Mit Tieren des
Vereins nachmessen und unten eintragen.

Aufruf:  python3 schwanz.py           (nur Python, kein numpy nötig)
"""
import math

G = 9.81

# --- Kastenfalle (CAD Rev. 25, Standardparameter), Maße in mm -----------------
# x = 0 ist die Innenseite des Stirnbretts, die Tür liegt davor (x < 0).
STIRNBRETT_VORN = -19.0       # Vorderseite Stirnbrett
TUER_HINTEN = -22.5           # Rückseite der Tür
TUER_VORN = -26.5             # Vorderseite der Tür
OEFFNUNG_H = 220.0            # Sturz der Türöffnung (z)
GESPANNT = 230.0              # Türunterkante gespannt über Boden
SPALT_UNTEN = 25.0            # Tür zu: mindestens frei unter der Tür, auch beim Aufprall
DAEMPFER_D = 2.0              # Moosgummi auf dem Anschlag (Rev. 25), unbelastet
DAEMPFER_MIN = 0.5            # ganz zusammengedrückt (Platzhalter, messen)
ZU = SPALT_UNTEN + DAEMPFER_D - DAEMPFER_MIN   # Türunterkante zu, auf dem Dämpfer
SPERR_SPALT = 2.5             # so weit lässt sich die geschlossene Tür bis zum Riegel anheben
FALLHOEHE = GESPANNT - ZU
TUER = (214.0, 236.0, 4.0)    # Breite, Höhe, Dicke der Polycarbonattür
DICHTE_PC = 1.2e-6            # kg/mm³
LS_B_X = 650.0                # Lichtschranke B am Napf
NAPF_X = 680.0                # Napfmitte
NAPF_ABST = 70.0              # Napfmitte vor der Rückwand
LS_ABST = 100.0               # Lichtschranke B vor der Rückwand

# Stand Rev. 6 zum Vergleich: Schwelle vor der Tür
SCHWELLE_R6 = {'hinten': -26.0, 'hoehe': 12.0, 'tuer_vorn': -25.5}

# --- Katze (Schätz- und Literaturwerte, nachmessen) ---------------------------
KOERPER = (400.0, 460.0, 500.0)    # Nase bis Schwanzansatz: klein, mittel, groß
SCHWANZ = (250.0, 300.0)           # Schwanzlänge
SCHWANZ_D = (10.0, 25.0)           # Schwanzdicke mit Fell, Spitze bis Ansatz
PFOTE_H = (15.0, 25.0)             # Pfote flach am Boden, Höhe (Schätzung)
BREMSWEG_HART = 3.0                # so weit gibt ein Schwanz unter einer harten Kante nach


def spalte():
    print('1. Spalte an der Tür')
    print('   Rev. 6, Schwelle: Spalt zwischen Schwellenrückseite und Türvorderseite '
          f"{SCHWELLE_R6['tuer_vorn'] - SCHWELLE_R6['hinten']:.1f} mm bei "
          f"{SCHWELLE_R6['hoehe']:.0f} mm Schwellenhöhe.")
    print(f'      Ein Schwanz ({SCHWANZ_D[0]:.0f}–{SCHWANZ_D[1]:.0f} mm dick), der über der Schwelle liegt, '
          'gerät zwischen Türkante und Schwellenkante: Scherstelle.')
    print('      Zum Vergleich ISO 13854: Ein Finger braucht mindestens 25 mm, um nicht gequetscht zu werden.')
    print('   Seit Rev. 7: keine Schwelle, der Boden geht flach durch die Türebene.')
    print('   Rev. 8: Die Tür bleibt auf einem Anschlag in den Führungen über dem Boden stehen. Seit Rev. 25 liegt')
    print(f'      dort ein Dämpfer ({DAEMPFER_D:.0f} mm Moosgummi): zu {ZU:.1f} mm, beim Aufprall ganz zusammengedrückt '
          f'{SPALT_UNTEN:.0f} mm,')
    print(f'      angehoben bis zum Riegel {ZU + SPERR_SPALT:.1f} mm. Schwanz {SCHWANZ_D[0]:.0f}–{SCHWANZ_D[1]:.0f} mm '
          f'und Pfote {PFOTE_H[0]:.0f}–{PFOTE_H[1]:.0f} mm passen darunter,')
    print('      die Tür erreicht sie nicht. Ein Kopf passt nicht durch (bei sehr jungen Kätzchen prüfen).')
    print('      Weil die Tür nie auf etwas aufliegt, rastet der Riegel immer ein.')
    sturz = STIRNBRETT_VORN - TUER_HINTEN
    v = math.sqrt(2 * G * (GESPANNT - OEFFNUNG_H) / 1000)
    print(f'   Sturz der Öffnung ({OEFFNUNG_H:.0f} mm hoch): Spalt zur Tür {sturz:.1f} mm. Die Unterkante '
          f'passiert ihn nach {GESPANNT - OEFFNUNG_H:.0f} mm Fall mit {v:.2f} m/s, kaum Wucht.')
    print('      Ein Schwanz liegt dort, 22 cm hoch in der Türebene, praktisch nie. Kante trotzdem runden.')
    print()


def wucht():
    m = TUER[0] * TUER[1] * TUER[2] * DICHTE_PC
    e = m * G * FALLHOEHE / 1000
    v = math.sqrt(2 * G * FALLHOEHE / 1000)
    print('3. Wucht der fallenden Tür (ohne Reibung, also ungünstigster Fall)')
    print('   Am Boden trifft die Tür nichts mehr. Das gilt nur, wenn ein Schwanz in der Luft durch die')
    print('   Türebene ragt. Dann drückt sie ihn nach unten in den Spalt, eingeklemmt wird er nicht.')
    print(f'   Tür {m * 1000:.0f} g, Fallhöhe {FALLHOEHE:.0f} mm: {e:.2f} J, {v:.2f} m/s beim Aufsetzen, '
          f'{m * G:.1f} N Ruhelast')
    print(f'   mittlere Kraft, wenn ein Schwanz fest aufläge ({BREMSWEG_HART:.0f} mm Bremsweg): {e / (BREMSWEG_HART / 1000):.0f} N')
    print('   Grobe Energiebilanz für den Fall, dass ein Schwanz fest aufliegt. In der Luft weicht er aus,')
    print('   dann ist die Kraft viel kleiner. Eine weiche Schließkante ist nicht nötig, Unterkante runden.')
    print(f'   Der Dämpfer auf dem Anschlag fängt die Tür auf {DAEMPFER_D - DAEMPFER_MIN:.1f} mm statt auf einem '
          'Bruchteil davon ab: schont Tür und Führung, leiser.')
    print()


def reichweite():
    print('2. Reichweite: Schwanz ganz ausgestreckt am Boden, Spitze im Moment des Auslösens')
    print(f'   Tür von x = {TUER_VORN:.1f} bis {TUER_HINTEN:.1f} mm. Positive Werte: Abstand der Spitze vor der Tür.')
    print('   Nase bei      Körper  Schwanz   Spitze    Ergebnis')
    for nase, wann in ((LS_B_X, 'B (650)'), (NAPF_X, 'Napf (680)')):
        for k in KOERPER:
            for s in SCHWANZ:
                spitze = nase - k - s
                frei = spitze - TUER_HINTEN
                text = 'unter der Tür' if frei <= 0 else f'{frei:.0f} mm frei'
                print(f'   {wann:12s} {k:5.0f}  {s:6.0f}   {spitze:6.0f}    {text}')
    k, s = max(KOERPER), max(SCHWANZ)
    for abst, wann in ((LS_ABST, 'Nase ab Lichtschranke B'), (NAPF_ABST, 'Nase ab Napfmitte')):
        print(f'   Innenlänge, damit {k:.0f} + {s:.0f} mm nie bis zur Tür reichen ({wann}, 20 mm Reserve): '
              f'{abst + k + s + 20:.0f} mm')
    print('   Mit 750 mm Innenlänge reicht ein ausgestreckter Schwanz bei einer mittelgroßen Katze bis')
    print(f'   unter die Tür. Deshalb bleibt sie mindestens {SPALT_UNTEN:.0f} mm über dem Boden stehen (Rev. 8, '
          f'mit Dämpfer {ZU:.1f} mm).')
    print()


if __name__ == '__main__':
    spalte()
    reichweite()
    wucht()
