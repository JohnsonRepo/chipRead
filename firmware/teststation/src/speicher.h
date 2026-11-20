// speicher.h – Besuche im Flash (LittleFS) und Einstellungen im NVS
#pragma once

#include <protokoll.h>
#include <stdint.h>

namespace speicher {

// Startet LittleFS und NVS, zählt den Start hoch. false: Flash nicht nutzbar.
bool begin();

uint16_t boot();                 // Nummer dieses Starts
uint32_t naechsteId();           // nächste freie Besuchs-ID (überlebt Neustarts)
void naechsteIdMerken(uint32_t id);

uint16_t aufbau();
const char* aufbauName();
void aufbauMerken(uint16_t nummer, const char* name);

// Unix-Zeit zum Start boot, 0 = unbekannt. Für den laufenden Start nach uhrStellen().
uint32_t offset(uint16_t boot);
void uhrStellen(uint32_t offset_dieser_start);

bool anhaengen(const protokoll::Datensatz& d);
uint32_t anzahl();
// i-ter Datensatz in der Datei (0 = ältester). false, wenn es ihn nicht gibt.
bool lesen(uint32_t i, protokoll::Datensatz* d);
// Index des ersten Datensatzes mit id >= ab (anzahl(), wenn keiner).
uint32_t suchen(uint32_t ab);
void loeschen();

}  // namespace speicher
