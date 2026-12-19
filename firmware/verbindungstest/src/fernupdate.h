#pragma once

// Neue Firmware in den freien Programmplatz schreiben, prüfen und starten (docs/15 „Updates über den
// Server“). Der ESP32 hat zwei Plätze (default_8MB.csv), die laufende Firmware bleibt liegen:
//   1. beginnen(): Kopf des Pakets lesen, Signatur, Gerät und Version prüfen. Erst dann wird geschrieben.
//   2. schreiben(): die Firmware Stück für Stück, dabei die Prüfsumme mitrechnen
//   3. abschliessen(): Prüfsumme gegen den signierten Kopf, dann den neuen Platz für den Start wählen
// Nach dem Neustart läuft die neue Firmware auf Probe. Antwortet der Server ihr, ruft sie bestaetigen() auf.
// Kommt in PROBE_MS keine Antwort, stürzt sie ab oder wird sie neu gestartet, startet wieder die alte.

#include <stddef.h>
#include <stdint.h>

namespace fernupdate {

constexpr uint32_t PROBE_MS = 5 * 60 * 1000;

void starten();       // einmal in setup(), nach der Konsole
bool moeglich();      // Schlüssel lesbar und zweiter Platz da?
const char *grund();  // falls nicht: warum
bool probelauf();     // läuft diese Firmware noch auf Probe?
void bestaetigen();   // der Server hat geantwortet: Diese Firmware bleibt

// Laden. Rückgabe nullptr = gut, sonst der Grund; danach abbrechen() aufrufen.
// beginnen: daten = Anfang des Pakets (mindestens 1001 Byte, wenn es so lang ist). *ab = Beginn der Firmware im
// Paket, *gesamt = Länge des Pakets.
const char *beginnen(const char *daten, size_t len, const char *version, size_t *ab, size_t *gesamt);
const char *schreiben(const void *daten, size_t len);
const char *abschliessen();  // danach neu starten
void abbrechen();

// Was nach einem Neustart noch an den Server zu melden ist
struct Meldung {
  bool offen = false;
  bool ok = false;         // true: die neue läuft, false: zurück zur alten
  char version[16] = "";   // die Version des Updates
  char text[64] = "";
};
const Meldung &meldung();
void gemeldet();

const char *platz();  // Name des laufenden Programmplatzes, app0 oder app1

}  // namespace fernupdate
