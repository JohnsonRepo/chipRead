// config.h – Pins und Einstellungen des Tischtests. GPIO-Nummern des ESP32.
#pragma once

#include <stdint.h>

// Lesemodul: TXD (J1 Pin 4) über Spannungsteiler an diesen Pin, siehe README.
// Das Modul hat kein RXD. Der ESP32 sendet nur im Selbsttest (TEST_TX_PIN).
constexpr int MODUL_RX_PIN = 26;
constexpr uint32_t MODUL_BAUD = 9600;        // per USB-Konsole änderbar: "baud 19200"

// Selbsttest: Der ESP32 sendet ein Testpaket auf diesem Pin, nur während des
// Tests. Dafür eine Drahtbrücke zu MODUL_RX_PIN stecken und Modul-TXD abziehen.
constexpr int TEST_TX_PIN = 25;

// Taster zwischen Pin und GND (interner Pull-up). Die BOOT-Taste löst ebenfalls aus.
constexpr int TASTER_PIN = 27;
constexpr int BOOT_PIN = 0;
constexpr uint32_t ENTPRELL_MS = 30;
constexpr uint32_t LANG_DRUECKEN_MS = 1500;  // lang drücken beendet das Lesefenster

// Ein Druck öffnet das Lesefenster, wie später der Hubmagnet in der Falle.
constexpr uint32_t LESEFENSTER_S = 60;       // per USB-Konsole änderbar: "fenster 120"

// Bluetooth LE für die iOS-App (ios/ChipLeser). false: kein Funk, Taster und
// USB-Konsole arbeiten wie bisher.
constexpr bool BLUETOOTH_EIN = true;

// Später: Highside-Schalter für die Modulversorgung, -1 = Modul hängt fest an 5 V.
constexpr int MODUL_EIN_PIN = -1;

// Display: Erst wird ein SSD1306-OLED an diesen I2C-Pins gesucht (SDA, SCL,
// Reset oder -1), sonst nimmt die Firmware das 1,14"-TFT (ST7789) an.
struct OledPins {
  int sda, scl, rst;
};
constexpr OledPins OLED_KANDIDATEN[] = {{21, 22, -1}, {4, 15, 16}, {5, 4, -1}};
constexpr uint8_t OLED_DREHUNG = 0;          // 2 = um 180° gedreht

// ideaspark ESP32 mit 1,14"-TFT 135 x 240. MOSI = VSPI-Standard, nicht bestätigt.
constexpr int TFT_MOSI = 23;
constexpr int TFT_SCLK = 18;
constexpr int TFT_CS = 15;
constexpr int TFT_DC = 2;
constexpr int TFT_RST = 4;
constexpr int TFT_BL = 32;
constexpr uint8_t TFT_DREHUNG = 1;           // 3 = um 180° gedreht
