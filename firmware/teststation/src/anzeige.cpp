#include "anzeige.h"

#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Arduino.h>
#include <Wire.h>

#include "config.h"

namespace anzeige {

namespace {

Adafruit_SSD1306 oled(128, 64, &Wire, -1);
bool vorhanden = false;

void zeitText(char* puffer, size_t n, uint32_t ms) {
  uint32_t s = ms / 1000;
  if (s < 60)
    snprintf(puffer, n, "%lus", static_cast<unsigned long>(s));
  else if (s < 3600)
    snprintf(puffer, n, "%lumin", static_cast<unsigned long>(s / 60));
  else
    snprintf(puffer, n, "%luh", static_cast<unsigned long>(s / 3600));
}

// Messwert des Sensors rechts unten, z. B. "T 87" oder "T --"
void tofUnten(const AnzeigeDaten& d) {
  if (!d.tof) return;
  char z[8];
  if (d.tof_mm >= 0)
    snprintf(z, sizeof(z), "T%4ld", static_cast<long>(d.tof_mm > 9999 ? 9999 : d.tof_mm));
  else
    snprintf(z, sizeof(z), "T  --");
  oled.setTextSize(1);
  oled.setCursor(128 - 6 * strlen(z), 56);
  oled.print(z);
}

}  // namespace

bool begin() {
  Wire.begin(OLED_SDA, OLED_SCL, 400000);
  Wire.beginTransmission(OLED_ADRESSE);
  vorhanden = Wire.endTransmission() == 0 && oled.begin(SSD1306_SWITCHCAPVCC, OLED_ADRESSE, false, false);
  if (!vorhanden) {
    Serial.println("Display: kein OLED gefunden, weiter ohne Anzeige");
    return false;
  }
  oled.setRotation(OLED_DREHUNG);
  oled.cp437(true);
  oled.setTextWrap(false);
  oled.clearDisplay();
  oled.display();
  return true;
}

void zeichne(const AnzeigeDaten& d) {
  if (!vorhanden) return;
  char z[32];
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);

  // Statuszeile (bei zweifarbigen OLEDs der gelbe Streifen oben)
  oled.setCursor(0, 0);
  if (d.hinweis) {
    oled.print(d.hinweis);
  } else {
    snprintf(z, sizeof(z), "%s %s A%u", d.ble ? "BLE" : "---", d.uhr ? "UHR" : "   ", d.aufbau);
    oled.print(z);
    snprintf(z, sizeof(z), "#%lu", static_cast<unsigned long>(d.besuche + d.offen));
    oled.setCursor(128 - 6 * strlen(z), 0);
    oled.print(z);
  }

  bool liest = d.nummer[0] && d.seit_ms < 1500;
  if (liest) oled.fillCircle(124, 12, 3, SSD1306_WHITE);   // Punkt: Chip gerade im Feld
  if (d.tof_nah) oled.fillRect(121, 20, 7, 7, SSD1306_WHITE);   // Quadrat: Katze laut Sensor am Napf

  if (d.uebersicht) {
    oled.setCursor(0, 16);
    snprintf(z, sizeof(z), "Aufbau %u %s", d.aufbau, d.aufbau_name);
    oled.print(z);
    oled.setCursor(0, 26);
    snprintf(z, sizeof(z), "Besuche  %lu", static_cast<unsigned long>(d.besuche + d.offen));
    oled.print(z);
    oled.setCursor(0, 36);
    snprintf(z, sizeof(z), "Lesungen %lu", static_cast<unsigned long>(d.lesungen));
    oled.print(z);
    oled.setCursor(0, 46);
    snprintf(z, sizeof(z), "Fehler   %lu", static_cast<unsigned long>(d.fehler));
    oled.print(z);
    oled.setCursor(0, 56);
    if (d.tof)
      snprintf(z, sizeof(z), "ToF-Bes. %lu", static_cast<unsigned long>(d.tof_besuche));
    else
      snprintf(z, sizeof(z), "ToF      fehlt");
    oled.print(z);
  } else if (!d.nummer[0]) {
    oled.setTextSize(2);
    oled.setCursor(0, 26);
    oled.print("BEREIT");
    tofUnten(d);
  } else {
    // 15 Ziffern: Land (3) groß, Rest in zwei Gruppen zu 6
    oled.setTextSize(2);
    oled.setCursor(0, 18);
    snprintf(z, sizeof(z), "%.3s", d.nummer);
    oled.print(z);
    oled.setCursor(44, 18);
    snprintf(z, sizeof(z), "%.6s", d.nummer + 3);
    oled.print(z);
    oled.setCursor(44, 36);
    snprintf(z, sizeof(z), "%.6s", d.nummer + 9);
    oled.print(z);
    oled.setTextSize(1);
    char t[12];
    zeitText(t, sizeof(t), d.seit_ms);
    snprintf(z, sizeof(z), "%lux  vor %s", static_cast<unsigned long>(d.lesungen_besuch), t);
    oled.setCursor(0, 56);
    oled.print(z);
    tofUnten(d);
  }
  oled.display();
}

}  // namespace anzeige
