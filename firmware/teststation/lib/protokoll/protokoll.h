// protokoll.h – Nachrichten zwischen Station und App (BLE), als kurzes JSON
//
// Jede Nachricht ist ein JSON-Objekt unter 180 Byte, damit sie in eine
// BLE-Benachrichtigung passt (iOS handelt eine MTU von 185 aus). Aufbau in
// README.md, Abschnitt „Protokoll“. Die iOS-App (ios/) liest dieselben Felder.
//
// Zeiten: Die Station hat keine Uhr. Bis die App die Uhr stellt, zählt sie
// Sekunden seit dem Start („s“) und die Nummer des Starts („boot“). Ist die
// Uhr für einen Start bekannt, stehen Unix-Zeiten in „zeit“, „von“ und „bis“.
//
// Reine C++-Datei ohne Arduino-Abhängigkeit, nativ testbar.

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace protokoll {

constexpr size_t MAX_LAENGE = 180;
constexpr const char* VERSION = "1.0";

// Ein abgeschlossener Besuch, so wie er im Flash steht (36 Byte).
struct Datensatz {
  uint32_t id;
  uint16_t boot;       // Nummer des Starts, zu dem von_s/bis_s gehören
  uint16_t aufbau;
  uint32_t von_s;      // Sekunden seit dem Start
  uint32_t bis_s;
  uint32_t lesungen;
  char nummer[16];
};
static_assert(sizeof(Datensatz) == 36, "Datensatz muss 36 Byte groß sein (Format im Flash)");

struct Status {
  uint32_t laufzeit_s;
  bool zeit_gestellt;
  uint16_t boot;
  uint16_t aufbau;
  const char* aufbau_name;
  uint32_t besuche;          // gespeicherte Besuche
  uint32_t naechste_id;
  uint32_t lesungen;         // seit dem Start
  uint32_t fehler;           // Prüfsummenfehler seit dem Start
  uint8_t offen;             // offene Besuche
};

// unix = 0 heißt: Uhr nicht gestellt. Rückgabe: Länge ohne Nullbyte, 0 bei Überlauf.
size_t lesung(char* puffer, size_t n, const char* nummer, uint32_t unix, uint32_t s_seit_start,
              uint16_t boot, uint16_t aufbau, uint32_t besuch_id, uint32_t lesungen_im_besuch);

// offset = Unix-Zeit des Starts d.boot, 0 = unbekannt. offen = Besuch läuft noch.
size_t besuch(char* puffer, size_t n, const Datensatz& d, uint32_t offset, bool offen);

size_t status(char* puffer, size_t n, const Status& s);

size_t ende(char* puffer, size_t n, uint32_t naechste_id);

enum class Art : uint8_t { Unbekannt, Zeit, Aufbau, Verlauf, Loeschen, Test, Status };

struct Befehl {
  Art art = Art::Unbekannt;
  uint32_t zahl = 0;       // Zeit (Unix), Aufbau-Nummer oder erste Besuchs-ID
  char name[17] = {0};     // Kurzname des Aufbaus für das Display
};

// Erkennt {"zeit":…}, {"aufbau":…,"name":"…"}, {"verlauf_ab":…}, {"loeschen":true},
// {"test":true}, {"status":true}. Nur flache Objekte, mehr schickt die App nicht.
Befehl befehlLesen(const char* json, size_t laenge);

}  // namespace protokoll
