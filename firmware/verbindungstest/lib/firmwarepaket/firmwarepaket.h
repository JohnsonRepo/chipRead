#pragma once

// Kopf eines signierten Firmware-Pakets (server/firmware_paket.py, dort steht der Aufbau): lesen und
// prüfen, ob es zu dieser Falle passt. Ohne Arduino, Tests: pio test -e native.
// Die Signatur selbst prüft src/fernupdate.cpp mit mbedTLS.

#include <stddef.h>
#include <stdint.h>

namespace firmwarepaket {

constexpr size_t KOPF_MAX = 1000;  // so lang ist der Kopf höchstens, samt Signatur

struct Kopf {
  char programm[32] = "";
  char geraet[16] = "";   // vortest, platine
  char version[16] = "";  // 1.2.0
  char gebaut[24] = "";
  uint32_t groesse = 0;   // der Firmware
  uint8_t sha256[32] = {};
  uint8_t signatur[80] = {};
  size_t signatur_len = 0;
  size_t signiert_len = 0;  // so viele Zeichen vom Anfang an deckt die Signatur ab
  size_t beginn = 0;        // hier beginnt die Firmware in der Datei
};

// Liest den Kopf aus den ersten len Byte der Datei. Streng: genau diese Felder in dieser Reihenfolge,
// dann die Signatur und eine Leerzeile. nullptr = gut, sonst der Grund.
const char *lesen(const char *text, size_t len, Kopf *k);

// Drei Zahlen 0–999 mit Punkt, ohne führende Null
bool version_gueltig(const char *v);
// < 0: a ist älter, 0: gleich, > 0: a ist neuer. Eine unlesbare Version gilt als älteste.
int version_vergleichen(const char *a, const char *b);

// Passt das Paket? Gleiches Gerät, neuer als die laufende Version, passt in den Platz. nullptr = ja.
// Das Programm darf ein anderes sein: So kommt später die Fallen-Firmware auf dem gleichen Weg.
const char *pruefen(const Kopf &k, const char *geraet, const char *laufend, size_t platz);

}  // namespace firmwarepaket
