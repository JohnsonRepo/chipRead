// anzeige.h – OLED 128 x 64 (SSD1306). Ohne Display läuft die Station trotzdem.
#pragma once

#include <stdint.h>

struct AnzeigeDaten {
  bool ble = false;
  bool uhr = false;
  uint16_t aufbau = 0;
  const char* aufbau_name = "";
  uint32_t besuche = 0;          // abgeschlossene Besuche seit dem Start
  uint32_t lesungen = 0;         // seit dem Start
  uint32_t fehler = 0;
  uint8_t offen = 0;
  const char* nummer = "";       // letzte gelesene Nummer, "" = noch keine
  uint32_t lesungen_besuch = 0;  // Lesungen im Besuch der letzten Nummer
  uint32_t seit_ms = 0;          // seit der letzten Lesung
  bool uebersicht = false;       // Taster: Übersicht statt letzter Lesung
  const char* hinweis = nullptr; // ersetzt kurz die Statuszeile, z. B. "TEST OK"
  bool tof = false;              // VL53L0X vorhanden
  int32_t tof_mm = -1;           // letzter Messwert, -1 = nichts im Sichtfeld
  bool tof_nah = false;          // Katze am Napf laut Sensor
  uint32_t tof_besuche = 0;      // Sensorbesuche seit dem Start (mit dem laufenden)
};

namespace anzeige {

bool begin();
void zeichne(const AnzeigeDaten& d);

}  // namespace anzeige
