#pragma once

// Pins für den Modemtest. Gewählt in platformio.ini (-DPINS_VORTEST oder -DPINS_PLATINE).
// Vortest: docs/15, „Vortest auf dem Steckbrett“, und hardware/pinbelegung_vortest.svg.
// Platine: hardware/steuerplatine/schaltung.py (U5, J5, U9) und docs/15, GPIO-Tabelle.
// -1 heißt: gibt es hier nicht.

#if defined(PINS_VORTEST)

// Waveshare ESP32-S3-DEV-KIT-N8R8 auf dem Steckbrett, A7670E Cat-1/GNSS HAT an Dupont-Kabeln.
// Das HAT hat eigenen Strom (USB-Netzteil an seiner USB-C-Buchse), nur GND ist gemeinsam.
#define PINS_NAME "Vortest, Waveshare ESP32-S3-DEV-KIT-N8R8"
#define PIN_MODEM_TX 16       // an P2 RX (Modem empfängt), über 1 kOhm
#define PIN_MODEM_RX 17       // von P2 TX (Modem sendet), über 1 kOhm
#define PIN_MODEM_RI 9        // von TP1 (RI), über 1 kOhm
#define PIN_MODEM_RI_MODUS INPUT_PULLUP  // hält RI High, solange TP1 nicht angelötet ist
#define PIN_MODEM_DTR 10      // an TP2 (DTR), über 1 kOhm
#define PIN_MODEM_PWR 11      // an P2 PWR, über 1 kOhm. High = Taste gedrückt
#define PIN_MODEM_EN -1       // 5 V kommen vom eigenen Netzteil des HATs
#define PIN_LED_RGB 38        // WS2812B auf dem Board

#elif defined(PINS_PLATINE)

// Steuerplatine Rev 0.1, HAT an J5. PWR und DTR hängen am Port-Expander U9 (TCA9535).
#define PINS_NAME "Steuerplatine Rev 0.1"
#define PIN_MODEM_TX 16       // R31 1 kOhm, J5 Pin 5
#define PIN_MODEM_RX 17       // R32 1 kOhm, J5 Pin 6
#define PIN_MODEM_RI 9        // R33 1 kOhm, R34 100 kOhm nach 3V3, J5 Pin 7. RTC-Pin (Wecken)
#define PIN_MODEM_RI_MODUS INPUT
#define PIN_MODEM_DTR -1      // am Port-Expander
#define PIN_MODEM_PWR -1      // am Port-Expander
#define PIN_MODEM_EN 10       // EN des AP63205 (5V_MODEM), R4 100 kOhm nach GND: aus beim Start
#define PIN_SDA 14
#define PIN_SCL 15
#define EXP_ADRESSE 0x20      // TCA9535, A0–A2 an GND
#define EXP_MODEM_PWR 2       // P02, R35 1 kOhm, R36 100 kOhm nach GND, J5 Pin 8
#define EXP_MODEM_DTR 3       // P03, R37 1 kOhm, J5 Pin 9
#define PIN_LED_RGB -1

#elif defined(PINS_IDEASPARK)

// ideaspark ESP32 (ESP-WROOM-32), nur für den Verbindungstest als Ersatz für das Waveshare-Board
// (24.12.2026). Andere Pins als dort: GPIO 6-11 hängen hier am Flash, der Aufdruck RX2/TX2 ist GPIO 16/17.
#define PINS_NAME "ideaspark ESP32 (ohne Kamera)"
#define PIN_MODEM_TX 17       // Aufdruck TX2, an P2 RX (Modem empfängt), über 1 kOhm
#define PIN_MODEM_RX 16       // Aufdruck RX2, von P2 TX (Modem sendet), über 1 kOhm
#define PIN_MODEM_RI 27       // von TP1 (RI), über 1 kOhm
#define PIN_MODEM_RI_MODUS INPUT_PULLUP  // hält RI High, solange TP1 nicht angelötet ist
#define PIN_MODEM_DTR 32      // an TP2 (DTR), über 1 kOhm
#define PIN_MODEM_PWR 33      // an P2 PWR, über 1 kOhm. High = Taste gedrückt
#define PIN_MODEM_EN -1       // 5 V kommen vom eigenen Netzteil des HATs
#define PIN_LED_RGB -1

#else
#error "In platformio.ini PINS_VORTEST, PINS_PLATINE oder PINS_IDEASPARK setzen"
#endif
