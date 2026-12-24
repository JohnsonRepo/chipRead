#pragma once

// Pinlisten der Kamera. Gewählt in platformio.ini (-DPINS_VORTEST oder -DPINS_PLATINE).
// Vortest: docs/15, „Vortest auf dem Steckbrett“. Platine: docs/15, GPIO-Tabelle, und
// hardware/steuerplatine/schaltung.py (J15, D0–D7 = CAM_Y2–Y9).

#if defined(PINS_VORTEST)

// Waveshare ESP32-S3-DEV-KIT-N8R8 auf dem Steckbrett, OV7670 ohne FIFO an Dupont-Kabeln.
// Nicht frei: 35–37 (Octal-PSRAM), 43/44 (CH343), 38 (RGB-LED), 19/20 (USB).
#define PINS_NAME "Vortest, Waveshare ESP32-S3-DEV-KIT-N8R8"
#define PIN_SIOD 1        // Pull-up 4,7 kOhm nach 3V3
#define PIN_SIOC 2        // Pull-up 4,7 kOhm nach 3V3
#define PIN_VSYNC 48
#define PIN_HREF 18
#define PIN_PCLK 47
#define PIN_XCLK 21
#define PIN_D7 42
#define PIN_D6 41
#define PIN_D5 40
#define PIN_D4 39
#define PIN_D3 7
#define PIN_D2 6
#define PIN_D1 5
#define PIN_D0 4
#define PIN_RESET -1      // am Modul fest an 3V3
#define PIN_PWDN -1       // am Modul fest an GND
#define PIN_KAMERA_EIN -1 // Kamera hängt direkt an 3V3
#define PIN_LED_RGB 38    // WS2812B auf dem Board

#elif defined(PINS_PLATINE)

// Steuerplatine Rev 0.1, Kameramodul an J15 (oder FPC an J7, nur eines stecken).
#define PINS_NAME "Steuerplatine Rev 0.1"
#define PIN_SIOD 43       // U0TXD, Pull-ups an der Kameraschiene
#define PIN_SIOC 44       // U0RXD
#define PIN_VSYNC 48
#define PIN_HREF 18
#define PIN_PCLK 47
#define PIN_XCLK 21       // über R28 (33 Ohm)
#define PIN_D7 42         // CAM_Y9
#define PIN_D6 41
#define PIN_D5 40
#define PIN_D4 39
#define PIN_D3 38
#define PIN_D2 37
#define PIN_D1 36
#define PIN_D0 35         // CAM_Y2
#define PIN_RESET -1      // R26 10 kOhm nach oben
#define PIN_PWDN -1       // R27 10 kOhm nach GND
#define PIN_KAMERA_EIN 8  // High: Q10/Q9 schalten CAM_3V3, dazu die LDOs der FPC-Kamera
#define PIN_LED_RGB -1

#elif defined(PINS_IDEASPARK)

// ideaspark ESP32 (ESP-WROOM-32) mit 0,96"-OLED, nur für den Verbindungstest als Ersatz für das
// Waveshare-Board (24.12.2026). Es hat kein PSRAM, deshalb keine Kamera: überall -1.
#define PINS_NAME "ideaspark ESP32 (ohne Kamera)"
#define PIN_SIOD -1
#define PIN_SIOC -1
#define PIN_VSYNC -1
#define PIN_HREF -1
#define PIN_PCLK -1
#define PIN_XCLK -1
#define PIN_D7 -1
#define PIN_D6 -1
#define PIN_D5 -1
#define PIN_D4 -1
#define PIN_D3 -1
#define PIN_D2 -1
#define PIN_D1 -1
#define PIN_D0 -1
#define PIN_RESET -1
#define PIN_PWDN -1
#define PIN_KAMERA_EIN -1
#define PIN_LED_RGB -1

#else
#error "In platformio.ini PINS_VORTEST, PINS_PLATINE oder PINS_IDEASPARK setzen"
#endif

// Startwert für XCLK. Der OV7670 verträgt 10–48 MHz. Lange Dupont-Kabel mögen es langsam,
// im Browser lässt sich der Wert ändern (Neustart).
#define XCLK_START_MHZ 10
