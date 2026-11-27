#include "tof.h"

#include <Arduino.h>
#include <VL53L0X.h>
#include <Wire.h>
#include <anwesenheit.h>

#include "config.h"

namespace tof {

namespace {

VL53L0X sensor;
bool ok = false;
uint32_t such_ms = 0;
uint32_t n_mess = 0;
uint32_t n_fehler = 0;
uint8_t fehler_folge = 0;
uint32_t abfrage_ms = 0;
uint32_t wert_ms = 0;        // letzter neuer Messwert (oder Start der Dauermessung)
uint32_t n_neustarts = 0;    // wie oft der Sensor stand und neu eingerichtet wurde
uint8_t still_folge = 0;     // Neustarts hintereinander ohne Messwert dazwischen
constexpr uint32_t ABFRAGE_MS = 10;   // so oft nach einem neuen Wert fragen, nicht in jedem Schleifendurchlauf
constexpr uint8_t STILL_VERSUCHE = 3; // danach nur noch alle TOF_SUCHEN_MS versuchen

bool starten() {
  if (TOF_XSHUT_PIN >= 0) {   // Neustart des Sensors über XSHUT
    pinMode(TOF_XSHUT_PIN, OUTPUT);
    digitalWrite(TOF_XSHUT_PIN, LOW);
    delay(2);
    digitalWrite(TOF_XSHUT_PIN, HIGH);
    delay(5);
  }
  Wire.beginTransmission(TOF_ADRESSE);
  if (Wire.endTransmission() != 0) return false;
  sensor.setTimeout(100);
  if (!sensor.init()) return false;
  sensor.setMeasurementTimingBudget(TOF_BUDGET_US);
  sensor.startContinuous(TOF_TAKT_MS);
  fehler_folge = 0;
  wert_ms = millis();
  return true;
}

}  // namespace

bool begin() {
  such_ms = millis();
  ok = starten();
  if (ok)
    Serial.printf("VL53L0X gefunden (0x%02X), %lu Messwerte pro Sekunde\n", TOF_ADRESSE,
                  static_cast<unsigned long>(1000 / TOF_TAKT_MS));
  else
    Serial.printf("VL53L0X nicht gefunden (I2C SDA %d, SCL %d, 0x%02X), weiter ohne\n", OLED_SDA, OLED_SCL,
                  TOF_ADRESSE);
  return ok;
}

bool vorhanden() { return ok; }

bool lesen(uint16_t* mm, uint32_t jetzt_ms) {
  if (!ok) {
    if (jetzt_ms - such_ms >= TOF_SUCHEN_MS) {
      such_ms = jetzt_ms;
      ok = starten();
      if (ok) Serial.println("VL53L0X gefunden");
    }
    return false;
  }
  if (jetzt_ms - abfrage_ms < ABFRAGE_MS) return false;
  abfrage_ms = jetzt_ms;
  uint8_t st = sensor.readReg(VL53L0X::RESULT_INTERRUPT_STATUS);
  if (sensor.last_status != 0) {
    n_fehler++;
    if (++fehler_folge >= 20) {   // 20 Abfragen (0,2 s) ohne Antwort: Sensor gilt als abgezogen
      ok = false;
      such_ms = jetzt_ms;
      Serial.println("VL53L0X antwortet nicht mehr, suche ihn wieder");
    }
    return false;
  }
  fehler_folge = 0;
  if ((st & 0x07) == 0) {   // noch kein neuer Wert
    // Antwortet, misst aber nicht mehr: typisch nach einem kurzen Wackler an VIN, dann
    // startet der Sensor neu und wartet ohne Dauermessung. Neu einrichten; bis dahin gilt
    // er als fehlend, damit App und Anzeige keinen alten Wert stehen lassen.
    if (jetzt_ms - wert_ms > TOF_STILL_MS) {
      n_neustarts++;
      ok = false;
      if (++still_folge < STILL_VERSUCHE) {
        such_ms = jetzt_ms - TOF_SUCHEN_MS;   // beim nächsten Aufruf sofort neu einrichten
        Serial.printf("VL53L0X liefert seit %lu ms keine Messwerte, richte ihn neu ein\n",
                      static_cast<unsigned long>(jetzt_ms - wert_ms));
      } else {
        such_ms = jetzt_ms;                   // steht er immer wieder: nur noch alle TOF_SUCHEN_MS
        Serial.printf("VL53L0X liefert wiederholt keine Messwerte, nächster Versuch in %lu s\n",
                      static_cast<unsigned long>(TOF_SUCHEN_MS / 1000));
      }
    }
    return false;
  }
  uint16_t r = sensor.readRangeContinuousMillimeters();   // wartet nicht, der Wert liegt bereit
  if (sensor.timeoutOccurred() || sensor.last_status != 0) {
    n_fehler++;
    return false;
  }
  wert_ms = jetzt_ms;
  still_folge = 0;
  n_mess++;
  *mm = r >= TOF_MAX_MM ? anwesenheit::KEIN_ZIEL : r;
  return true;
}

uint32_t messungen() { return n_mess; }
uint32_t fehler() { return n_fehler; }
uint32_t neustarts() { return n_neustarts; }

}  // namespace tof
