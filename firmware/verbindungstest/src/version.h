#pragma once

// Version dieser Firmware. Für jedes Update über den Server erhöhen: Die Falle nimmt nur eine
// neuere an (drei Zahlen, 1.2.9 → 1.2.10). Danach: python3 server/firmware_paket.py packen --bauen
#define FW_VERSION "1.4.0"

#define FW_PROGRAMM "verbindungstest"

// Steckbrett und Platine haben andere Pins und anderes PSRAM, die Firmware des einen startet auf der
// anderen nicht. Deshalb steht das Gerät im signierten Teil des Pakets.
#if defined(PINS_VORTEST)
#define FW_GERAET "vortest"
#elif defined(PINS_PLATINE)
#define FW_GERAET "platine"
#elif defined(PINS_IDEASPARK)
#define FW_GERAET "ideaspark"  // ESP-WROOM-32 statt ESP32-S3
#else
#error "PINS_VORTEST, PINS_PLATINE oder PINS_IDEASPARK fehlt (platformio.ini)"
#endif

// Steht so in der firmware.bin, daraus liest firmware_paket.py Programm, Gerät und Version.
#define FW_KENNUNG "CHIPREAD-FW|programm=" FW_PROGRAMM "|geraet=" FW_GERAET "|version=" FW_VERSION "|"
