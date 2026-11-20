#include "besuche.h"

#include <string.h>

namespace besuche {

const Besuch& Zaehler::lesung(const char* nummer, uint32_t jetzt_ms, uint16_t aufbau, bool* neu) {
  for (uint8_t i = 0; i < n_; i++) {
    Besuch& b = offen_[i];
    if (strncmp(b.nummer, nummer, sizeof(b.nummer)) != 0) continue;
    if (b.aufbau == aufbau && jetzt_ms - b.bis_ms <= LUECKE_MS) {
      b.bis_ms = jetzt_ms;
      b.lesungen++;
      if (neu) *neu = false;
      return b;
    }
    schliessen(i);   // zu lange Pause oder anderer Aufbau: alter Besuch ist vorbei
    break;
  }
  if (n_ == OFFEN_MAX) {
    uint8_t aeltester = 0;
    for (uint8_t i = 1; i < n_; i++)
      if (jetzt_ms - offen_[i].bis_ms > jetzt_ms - offen_[aeltester].bis_ms) aeltester = i;
    schliessen(aeltester);
  }
  Besuch& b = offen_[n_++];
  b = Besuch();
  b.id = naechste_id_++;
  strncpy(b.nummer, nummer, sizeof(b.nummer) - 1);
  b.von_ms = b.bis_ms = jetzt_ms;
  b.lesungen = 1;
  b.aufbau = aufbau;
  if (neu) *neu = true;
  return b;
}

void Zaehler::pruefen(uint32_t jetzt_ms) {
  for (uint8_t i = 0; i < n_;) {
    if (jetzt_ms - offen_[i].bis_ms > LUECKE_MS)
      schliessen(i);   // rückt nach, i bleibt
    else
      i++;
  }
}

void Zaehler::abschliessen() {
  while (n_ > 0) schliessen(0);
}

void Zaehler::schliessen(uint8_t i) {
  Besuch b = offen_[i];
  for (uint8_t k = i; k + 1 < n_; k++) offen_[k] = offen_[k + 1];
  n_--;
  if (fertig_) fertig_(b, kontext_);
}

}  // namespace besuche
