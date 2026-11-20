// besuche.h – fasst einzelne Lesungen zu Besuchen zusammen
//
// Ein Besuch ist eine Folge von Lesungen derselben Chipnummer, zwischen denen
// höchstens LUECKE_MS liegen. Er bleibt offen, bis LUECKE_MS lang keine Lesung
// mehr kam, oder bis abschliessen() ihn schließt (z. B. beim Wechsel des
// Aufbaus). Für jeden abgeschlossenen Besuch ruft der Zähler die übergebene
// Funktion auf; dort wird er gespeichert und gemeldet.
//
// Reine C++-Datei ohne Arduino-Abhängigkeit, nativ testbar. Zeiten in ms
// (millis()), Überlauf nach 49 Tagen ist durch unsigned-Differenzen abgedeckt.

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace besuche {

constexpr uint32_t LUECKE_MS = 30000;
constexpr uint8_t OFFEN_MAX = 4;   // mehr Katzen gleichzeitig am Napf: der älteste Besuch wird geschlossen

struct Besuch {
  uint32_t id = 0;
  char nummer[16] = {0};   // 15 Ziffern wie auf dem Etikett
  uint32_t von_ms = 0;
  uint32_t bis_ms = 0;
  uint32_t lesungen = 0;
  uint16_t aufbau = 0;
};

using Fertig = void (*)(const Besuch& b, void* kontext);

class Zaehler {
 public:
  Zaehler(uint32_t naechste_id, Fertig fertig, void* kontext)
      : naechste_id_(naechste_id), fertig_(fertig), kontext_(kontext) {}

  // Verbucht eine Lesung und gibt den (offenen) Besuch zurück, zu dem sie gehört.
  // neu = true, wenn die Lesung einen neuen Besuch begonnen hat.
  const Besuch& lesung(const char* nummer, uint32_t jetzt_ms, uint16_t aufbau, bool* neu = nullptr);

  // Schließt alle Besuche, deren letzte Lesung mehr als LUECKE_MS zurückliegt.
  void pruefen(uint32_t jetzt_ms);

  // Schließt alle offenen Besuche sofort.
  void abschliessen();

  uint8_t offen() const { return n_; }
  const Besuch& offenerBesuch(uint8_t i) const { return offen_[i]; }
  uint32_t naechsteId() const { return naechste_id_; }

 private:
  void schliessen(uint8_t i);

  Besuch offen_[OFFEN_MAX];
  uint8_t n_ = 0;
  uint32_t naechste_id_;
  Fertig fertig_;
  void* kontext_;
};

}  // namespace besuche
