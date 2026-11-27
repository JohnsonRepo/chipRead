// speicher.h – Besuche (Chip und Entfernungssensor) im Flash (LittleFS), Einstellungen im NVS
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
// Löscht beide Verläufe (Chip- und Sensorbesuche).
void loeschen();

// Besuche nach dem Entfernungssensor, eigene Datei und eigene IDs
uint32_t tofNaechsteId();
void tofNaechsteIdMerken(uint32_t id);
uint16_t tofSchwelle();
void tofSchwelleMerken(uint16_t mm);
bool tofAnhaengen(const protokoll::TofDatensatz& d);
uint32_t tofAnzahl();
bool tofLesen(uint32_t i, protokoll::TofDatensatz* d);
uint32_t tofSuchen(uint32_t ab);

// WLAN für das Update über WLAN (fernupdate.cpp), im NVS. Leer = nicht eingerichtet.
const char* wlanName();
const char* wlanPasswort();
void wlanNameMerken(const char* name);
void wlanPasswortMerken(const char* passwort);
void wlanLoeschen();

}  // namespace speicher
