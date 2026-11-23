// anwesenheit.h – erkennt Besuche am Napf aus den Messwerten des VL53L0X
//
// Der Entfernungssensor schaut über den Napf zur Katze (docs/12). Ist etwas näher
// als die Schwelle, und das mindestens ein_ms lang, beginnt ein Besuch. Er endet,
// wenn luecke_ms lang nichts mehr nah war (Kopf kurz gehoben zählt nicht als Ende).
// Damit zählt die Station Besuche auch ohne Chiplesung. Chiplesungen während eines
// Besuchs (und kurz davor) werden ihm zugeordnet: Ein Besuch ohne Lesung ist genau
// der Fall, den die Teststation finden soll.
//
// Reine C++-Datei ohne Arduino-Abhängigkeit, nativ testbar. Zeiten in ms
// (millis()), Überlauf nach 49 Tagen ist durch unsigned-Differenzen abgedeckt.

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace anwesenheit {

constexpr uint16_t KEIN_ZIEL = 0xFFFF;     // nichts im Sichtfeld oder außer Reichweite
constexpr uint32_t MESSLUECKE_MS = 1000;   // so lange ohne Messwert: Sensor gilt als still, nichts nah
constexpr uint32_t DT_MAX_MS = 500;        // längerer Abstand zweier Messungen zählt nicht als Zeit im Sichtfeld

struct Einstellung {
  uint16_t schwelle_mm = 200;   // näher als das: Katze am Napf
  uint16_t hysterese_mm = 30;   // nah bleibt nah bis schwelle + hysterese
  uint32_t ein_ms = 300;        // so lange nah, bis ein Besuch beginnt (filtert Ausreißer)
  uint32_t aus_ms = 500;        // so lange fern, bis "nah" endet
  uint32_t luecke_ms = 30000;   // so lange nichts nah, bis der Besuch endet (wie bei den Chipbesuchen)
  uint32_t vorlauf_ms = 5000;   // Chiplesung so kurz vor dem Beginn gehört noch zum Besuch
};

struct Besuch {
  uint32_t id = 0;
  uint32_t von_ms = 0;       // erster naher Messwert
  uint32_t bis_ms = 0;       // letzter naher Messwert
  uint32_t nah_ms = 0;       // Zeit im Sichtfeld (Summe)
  uint16_t min_mm = KEIN_ZIEL;
  uint32_t lesungen = 0;     // Chiplesungen im Besuch
  bool mehrere = false;      // mehr als eine Chipnummer
  char nummer[16] = {0};     // erste Chipnummer, "" = keine Lesung
  uint16_t aufbau = 0;
};

using Fertig = void (*)(const Besuch& b, void* kontext);

class Melder {
 public:
  Melder(uint32_t naechste_id, Fertig fertig, void* kontext)
      : naechste_id_(naechste_id), fertig_(fertig), kontext_(kontext) {}

  void einstellen(const Einstellung& e) { e_ = e; }
  const Einstellung& einstellung() const { return e_; }

  // Ein Messwert (mm, KEIN_ZIEL = nichts gemessen). true, wenn damit ein Besuch beginnt.
  bool messung(uint16_t mm, uint32_t jetzt_ms, uint16_t aufbau);

  // Eine Chiplesung. Läuft kein Besuch, wird sie vorgemerkt (vorlauf_ms).
  void lesung(const char* nummer, uint32_t jetzt_ms);

  // Schließt den Besuch, wenn luecke_ms lang nichts nah war. Regelmäßig aufrufen,
  // auch wenn keine Messwerte kommen (Sensor abgezogen).
  void pruefen(uint32_t jetzt_ms);

  // Schließt einen laufenden Besuch sofort (z. B. beim Wechsel des Aufbaus).
  void abschliessen();

  bool nah() const { return nah_; }
  bool offen() const { return offen_; }
  const Besuch& besuch() const { return b_; }
  uint16_t letzterWert() const { return letzter_mm_; }
  uint32_t naechsteId() const { return naechste_id_; }

 private:
  void oeffnen(uint32_t von_ms, uint16_t aufbau);
  void zuordnen(const char* nummer);
  void schliessen();

  Einstellung e_;
  Besuch b_;
  bool offen_ = false;
  bool nah_ = false;          // entprellt
  bool roh_nah_ = false;      // letzter Messwert nah
  uint32_t roh_seit_ms_ = 0;
  uint16_t roh_min_mm_ = KEIN_ZIEL;   // kleinster Wert, seit roh_nah_ gilt
  bool hat_messung_ = false;
  uint32_t letzte_ms_ = 0;
  uint16_t letzter_mm_ = KEIN_ZIEL;
  bool vor_ = false;          // vorgemerkte Chiplesung
  uint32_t vor_ms_ = 0;
  char vor_nummer_[16] = {0};
  uint32_t naechste_id_;
  Fertig fertig_;
  void* kontext_;
};

}  // namespace anwesenheit
