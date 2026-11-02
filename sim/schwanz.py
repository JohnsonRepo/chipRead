"""Schwanzschutz an der Kastenfalle: Kann die fallende Tür den Schwanz treffen?

Rechnet drei Dinge nach (Maße wie im CAD-Modell cad/Kastenfalle, Rev. 7):

1. Spalte an der Tür: Wo bildet die fallende Tür mit einer festen Kante eine
   Scherstelle?
2. Reichweite: Wo liegt die Schwanzspitze im Moment des Auslösens, wenn der
   Schwanz ganz ausgestreckt nach hinten am Boden liegt?
3. Wucht: Wie viel Energie bringt die Tür mit, und welche Kraft wirkt grob auf
   ein Hindernis unter ihr?

Katzenmaße sind Schätz- bzw. Literaturwerte, keine Messungen. Mit Tieren des
Vereins nachmessen und unten eintragen.

Aufruf:  python3 schwanz.py           (nur Python, kein numpy nötig)
"""
import math

G = 9.81

# --- Kastenfalle (CAD Rev. 7, Standardparameter), Maße in mm ------------------
# x = 0 ist die Innenseite des Stirnbretts, die Tür liegt davor (x < 0).
STIRNBRETT_VORN = -19.0       # Vorderseite Stirnbrett
TUER_HINTEN = -22.5           # Rückseite der Tür
TUER_VORN = -26.5             # Vorderseite der Tür
OEFFNUNG_H = 220.0            # Sturz der Türöffnung (z)
FALLHOEHE = 230.0             # Unterkante Schließkante gespannt über Boden
TUER = (214.0, 253.0, 4.0)    # Breite, Höhe, Dicke der Polycarbonattür
DICHTE_PC = 1.2e-6            # kg/mm³
KAMMER = 5.0                  # Höhe der Hohlkammer in der Schließkante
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
BREMSWEG_HART = 3.0                # so weit gibt ein Schwanz unter einer harten Kante nach


def spalte():
    print('1. Spalte an der Tür')
    print('   Rev. 6, Schwelle: Spalt zwischen Schwellenrückseite und Türvorderseite '
          f"{SCHWELLE_R6['tuer_vorn'] - SCHWELLE_R6['hinten']:.1f} mm bei "
          f"{SCHWELLE_R6['hoehe']:.0f} mm Schwellenhöhe.")
    print(f'      Ein Schwanz ({SCHWANZ_D[0]:.0f}–{SCHWANZ_D[1]:.0f} mm dick), der über der Schwelle liegt, '
          'gerät zwischen Türkante und Schwellenkante: Scherstelle.')
    print('      Zum Vergleich ISO 13854: Ein Finger braucht mindestens 25 mm, um nicht gequetscht zu werden.')
    print('   Rev. 7: keine Schwelle, der Boden geht flach durch die Türebene. Die Tür setzt nur noch auf.')
    sturz = STIRNBRETT_VORN - TUER_HINTEN
    v = math.sqrt(2 * G * (FALLHOEHE - OEFFNUNG_H) / 1000)
    print(f'   Sturz der Öffnung ({OEFFNUNG_H:.0f} mm hoch): Spalt zur Tür {sturz:.1f} mm. Die Unterkante '
          f'passiert ihn nach {FALLHOEHE - OEFFNUNG_H:.0f} mm Fall mit {v:.2f} m/s, kaum Wucht.')
    print('      Ein Schwanz liegt dort, 22 cm hoch in der Türebene, praktisch nie. Kante trotzdem runden.')
    print()


def wucht():
    m = TUER[0] * TUER[1] * TUER[2] * DICHTE_PC
    e = m * G * FALLHOEHE / 1000
    v = math.sqrt(2 * G * FALLHOEHE / 1000)
    print('3. Wucht der fallenden Tür (ohne Reibung, also ungünstigster Fall)')
    print(f'   Tür {m * 1000:.0f} g, Fallhöhe {FALLHOEHE:.0f} mm: {e:.2f} J, {v:.2f} m/s beim Aufsetzen, '
          f'{m * G:.1f} N Ruhelast')
    for weg, was in ((BREMSWEG_HART, 'harte Kante'), (BREMSWEG_HART + KAMMER, 'Schließkante mit Hohlkammer')):
        print(f'   mittlere Kraft auf ein Hindernis, {was:28s} ({weg:.0f} mm Bremsweg): {e / (weg / 1000):4.0f} N')
    print('   Das ist eine grobe Energiebilanz. Auch weich ist das zu viel für einen Schwanz:')
    print('   Die Tür darf gar nicht erst auf ihn fallen.')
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
    print('   unter die Tür. Das lässt sich nur über die Auslösebedingung verhindern (Lichtschranke S).')
    print()


if __name__ == '__main__':
    spalte()
    reichweite()
    wucht()
