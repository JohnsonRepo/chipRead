// tof.h – Entfernungssensor VL53L0X (Bibliothek pololu/VL53L0X), Dauermessung ohne Warten
#pragma once

#include <stdint.h>

namespace tof {

// Sucht den Sensor am I2C-Bus (nach anzeige::begin(), das den Bus startet) und
// startet die Dauermessung. false: kein Sensor, weiter ohne.
bool begin();
bool vorhanden();

// Holt einen neuen Messwert, falls einer bereitliegt (blockiert nicht).
// mm = anwesenheit::KEIN_ZIEL, wenn nichts im Sichtfeld ist. Fehlt der Sensor,
// sucht die Funktion ihn alle TOF_SUCHEN_MS erneut. Antwortet er, liefert aber
// TOF_STILL_MS lang keinen Wert, gilt er als fehlend und wird sofort neu eingerichtet.
bool lesen(uint16_t* mm, uint32_t jetzt_ms);

uint32_t messungen();   // Messwerte seit dem Start
uint32_t fehler();      // I²C-Fehler seit dem Start
uint32_t neustarts();   // wie oft der Sensor stand und neu eingerichtet wurde

}  // namespace tof
