// config.h – Pins und Einstellungen der Teststation. GPIO-Nummern des ESP32.
// Board: ideaspark ESP32 mit 0,96"-OLED (wie am Prüfstand), Verkabelung in README.md.
#pragma once

#include <stdint.h>

// Lesemodul ZC-134: TXD an diesen Pin, Variante A über BAT85 + 10 kΩ nach 3V3,
// Variante B über einen PC817 (dann MODUL_RX_INVERTIERT = true).
constexpr int MODUL_RX_PIN = 26;
constexpr uint32_t MODUL_BAUD = 9600;
constexpr bool MODUL_RX_INVERTIERT = false;

// RXD des Moduls für die wiederholte Ausgabe. -1 = nicht angeschlossen (Standard,
// erst den Ruhepegel an RXD messen). Mit 2N7000 oder PC817 zieht HIGH am GPIO
// den RXD des Moduls auf Low.
constexpr int RXD_PIN = -1;
constexpr uint32_t RXD_TAKT_MS = 330;    // ca. dreimal pro Sekunde
constexpr uint32_t RXD_PULS_MS = 50;

// Selbsttest wie im Tischtest: Brücke GPIO 25 -> GPIO 26, Modul-TXD abziehen.
constexpr int TEST_TX_PIN = 25;

// Taster zwischen Pin und GND. Beim Einschalten gehalten: Selbsttest.
// Kurz drücken: Anzeige wechselt zwischen letzter Lesung und Übersicht.
constexpr int TASTER_PIN = 27;
constexpr uint32_t ENTPRELL_MS = 30;

// OLED SSD1306 128 x 64 (am Prüfstand bestätigt: SDA 21, SCL 22, 0x3C)
constexpr int OLED_SDA = 21;
constexpr int OLED_SCL = 22;
constexpr uint8_t OLED_ADRESSE = 0x3C;
constexpr uint8_t OLED_DREHUNG = 0;      // 2 = um 180° gedreht

// Bluetooth: Name in der App und in nRF Connect
constexpr const char* BLE_NAME = "ChipRead-Station";
constexpr uint32_t STATUS_TAKT_MS = 5000;   // Status an die App, solange verbunden

// Speicher: höchstens so viele Besuche im Flash. Ist die Datei voll, fällt die
// ältere Hälfte weg (die App hat sie dann längst abgeholt).
constexpr uint32_t BESUCHE_MAX = 4000;   // 36 Byte je Besuch, 144 kB
