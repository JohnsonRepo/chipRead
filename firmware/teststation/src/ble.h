// ble.h – Bluetooth LE: ein Dienst mit den Merkmalen status, daten und befehl
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace ble {

// UUIDs, gleich in der App (ios/ChipRead/Station/StationUUIDs.swift)
constexpr const char* DIENST = "b6b03b2d-402c-4c0c-a0c9-38d733c83e7b";
constexpr const char* STATUS = "148f17e8-d497-4443-a4c0-b0036cddd692";
constexpr const char* DATEN = "25642039-a4f5-4db8-a1ef-b5861746d1b4";
constexpr const char* BEFEHL = "a41a8f1c-7584-47b4-bdbf-c1bf6d4436d3";

void begin(const char* name);
bool verbunden();
// Schaltet Bluetooth ganz ab (vor einem Update über WLAN, danach startet die Station neu).
void beenden();
// Sendet über das Merkmal daten bzw. status (Benachrichtigung). false: niemand
// hört zu oder die Nachricht ist länger, als die ausgehandelte MTU erlaubt.
bool daten(const char* json, size_t laenge);
bool status(const char* json, size_t laenge);
// Holt einen Befehl der App ab (aus dem BLE-Task in die Hauptschleife).
// Rückgabe: Länge, 0 = keiner da.
size_t befehl(char* puffer, size_t n);

}  // namespace ble
