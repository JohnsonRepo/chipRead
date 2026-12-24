#pragma once

// Die eine Verbindung zum Fallenserver: über WLAN oder über das Modem (LTE), offen im eigenen WLAN (Fallenserver
// auf dem Mac) oder verschlüsselt ins Internet (lib/tls). main.cpp schickt darüber seine HTTP-Anfragen und merkt
// vom Weg nichts. Wann das Modem dran ist, entscheiden src/notweg.cpp und wegWaehlen() in main.cpp.

#include <IPAddress.h>
#include <stddef.h>
#include <stdint.h>

namespace strecke {

enum class Weg : uint8_t { WLAN, LTE };

// bedienen läuft, während die Falle auf den Server wartet (Konsole, Taster, Chipleser, LED). Es darf die
// Verbindung nicht anfassen.
void starten(void (*bedienen)());

Weg weg();
void weg_setzen(Weg w);  // ein anderer Weg schließt die Verbindung

bool verbinden(IPAddress ip, uint16_t port);           // offen, nur im WLAN
bool verbinden_tls(const char *host, uint16_t port);   // verschlüsselt, WLAN oder LTE
bool offen();
int lesen(uint8_t *p, size_t n);  // Zahl der Bytes, 0 = gerade nichts da, -1 = zu
bool schreiben(const uint8_t *p, size_t n);
void zu();

const char *fehler();   // warum verbinden() nicht ging
const char *aufbau();   // „TCP 600 ms, TLS 2900 ms“
const char *name(Weg w);

}  // namespace strecke
