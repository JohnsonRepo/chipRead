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
// erst den Ruhepegel an RXD messen). Mit einem NPN (2N3904, BC337), 2N7000 oder PC817 zieht
// HIGH am GPIO den RXD des Moduls auf Low.
constexpr int RXD_PIN = -1;
constexpr uint32_t RXD_TAKT_MS = 330;    // ca. dreimal pro Sekunde
constexpr uint32_t RXD_PULS_MS = 50;

// Selbsttest: Brücke GPIO 25 -> R6 1 kΩ -> GPIO 26. In Variante A darf sie fest bleiben
// (Modul an, kein Chip an der Antenne), in Variante B nur zum Test mit abgezogenem Modul-TXD.
constexpr int TEST_TX_PIN = 25;

// Taster S2 (optional) zwischen Pin und GND, interner Pull-up. Beim Einschalten gehalten:
// Selbsttest. Kurz drücken: Anzeige wechselt zwischen letzter Lesung und Übersicht.
// Ohne Taster bleibt der Pin offen, den Selbsttest startet dann die App oder `test` in der Konsole.
constexpr int TASTER_PIN = 27;
constexpr uint32_t ENTPRELL_MS = 30;

// OLED SSD1306 128 x 64 (am Prüfstand bestätigt: SDA 21, SCL 22, 0x3C)
constexpr int OLED_SDA = 21;
constexpr int OLED_SCL = 22;
constexpr uint8_t OLED_ADRESSE = 0x3C;
constexpr uint8_t OLED_DREHUNG = 0;      // 2 = um 180° gedreht

// Entfernungssensor VL53L0X (Napfstation, docs/12) am I2C-Bus des OLED, Adresse 0x29.
// Er erkennt Besuche am Napf auch ohne Chiplesung. Ohne Sensor läuft die Station wie
// bisher und sucht ihn alle TOF_SUCHEN_MS erneut.
constexpr uint8_t TOF_ADRESSE = 0x29;
constexpr int TOF_XSHUT_PIN = -1;           // XSHUT des Sensors an einem GPIO, -1 = nicht angeschlossen
constexpr uint32_t TOF_TAKT_MS = 100;       // Dauermessung, 10 Messwerte pro Sekunde
constexpr uint32_t TOF_BUDGET_US = 33000;   // Messzeit je Wert (Standard des Sensors)
constexpr uint16_t TOF_MAX_MM = 2000;       // weiter (oder 8190/8191 vom Sensor) = nichts im Sichtfeld
constexpr uint16_t TOF_SCHWELLE_MM = 200;   // Startwert, näher = Katze am Napf; App und Konsole ändern ihn
constexpr uint32_t TOF_LIVE_MS = 500;       // Live-Wert an die App, solange verbunden
constexpr uint32_t TOF_SUCHEN_MS = 30000;
constexpr uint32_t TOF_BESUCHE_MAX = 4000;  // 40 Byte je Sensorbesuch, 160 kB

// Bluetooth: Name in der App und in nRF Connect
constexpr const char* BLE_NAME = "ChipRead-Station";
constexpr uint32_t STATUS_TAKT_MS = 5000;   // Status an die App, solange verbunden

// Speicher: höchstens so viele Besuche im Flash. Ist die Datei voll, fällt die
// ältere Hälfte weg (die App hat sie dann längst abgeholt).
constexpr uint32_t BESUCHE_MAX = 4000;   // 36 Byte je Besuch, 144 kB
