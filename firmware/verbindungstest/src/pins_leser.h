#pragma once

// Chipleser am Verbindungstest. GPIO 12 ist auf dem Steckbrett frei und auf der Steuerplatine der
// Eingang LESER_RX (hardware/steuerplatine/schaltung.py), deshalb auf beiden derselbe Pin.
// hardware/pinbelegung_vortest.py liest PIN_LESER_RX aus dieser Datei (erste Zeile mit #define).

#if !defined(PINS_IDEASPARK)
#define PIN_LESER_RX 12
#else
// ESP-WROOM-32: GPIO 12 legt beim Einschalten die Spannung des Flash fest. Die Leitung des Lesers liegt in
// Ruhe auf High, damit startet das Board nicht. Deshalb GPIO 26 wie an der Napfstation (firmware/teststation).
#define PIN_LESER_RX 26
#endif

#if defined(PINS_PLATINE)
// Fertiges Lesemodul an J10, Lötbrücke JP1 auf 2-3 (Rückfallebene). Der EM4095 bleibt dabei aus.
#define PIN_LESER_EIN 11      // High = Feld des EM4095 an, R10 100 kOhm nach GND
#else
// Steckbrett: Lesemodul WL-134/ZC-134, TXD über BAT85 (Kathode an TXD) und 10 kOhm nach 3V3.
#define PIN_LESER_EIN -1      // das Modul liest, solange es Strom hat
#endif
