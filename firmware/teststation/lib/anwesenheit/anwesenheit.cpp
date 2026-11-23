#include "anwesenheit.h"

#include <string.h>

namespace anwesenheit {

bool Melder::messung(uint16_t mm, uint32_t jetzt_ms, uint16_t aufbau) {
  uint32_t dt = hat_messung_ ? jetzt_ms - letzte_ms_ : 0;
  if (dt > DT_MAX_MS) dt = 0;
  hat_messung_ = true;
  letzte_ms_ = jetzt_ms;
  letzter_mm_ = mm;

  if (nah_ && offen_) b_.nah_ms += dt;   // Zeit seit dem letzten Messwert war im Sichtfeld

  uint32_t grenze = nah_ ? static_cast<uint32_t>(e_.schwelle_mm) + e_.hysterese_mm : e_.schwelle_mm;
  bool roh = mm != KEIN_ZIEL && mm < grenze;
  if (roh != roh_nah_) {
    roh_nah_ = roh;
    roh_seit_ms_ = jetzt_ms;
    roh_min_mm_ = KEIN_ZIEL;
  }
  if (roh && mm < roh_min_mm_) roh_min_mm_ = mm;

  bool beginnt = false;
  if (!nah_ && roh_nah_ && jetzt_ms - roh_seit_ms_ >= e_.ein_ms) {
    nah_ = true;
    if (!offen_) {
      oeffnen(roh_seit_ms_, aufbau);
      beginnt = true;
    }
  } else if (nah_ && !roh_nah_ && jetzt_ms - roh_seit_ms_ >= e_.aus_ms) {
    nah_ = false;
  }

  if (offen_ && roh) {
    b_.bis_ms = jetzt_ms;
    if (mm < b_.min_mm) b_.min_mm = mm;
  }
  return beginnt;
}

void Melder::lesung(const char* nummer, uint32_t jetzt_ms) {
  if (offen_) {
    zuordnen(nummer);
    return;
  }
  vor_ = true;
  vor_ms_ = jetzt_ms;
  strncpy(vor_nummer_, nummer, sizeof(vor_nummer_) - 1);
  vor_nummer_[sizeof(vor_nummer_) - 1] = '\0';
}

void Melder::pruefen(uint32_t jetzt_ms) {
  if (hat_messung_ && jetzt_ms - letzte_ms_ > MESSLUECKE_MS) {
    nah_ = false;          // Sensor still: nichts gilt als nah
    roh_nah_ = false;
    hat_messung_ = false;
  }
  if (offen_ && !nah_ && jetzt_ms - b_.bis_ms > e_.luecke_ms) schliessen();
}

void Melder::abschliessen() {
  if (offen_) schliessen();
}

void Melder::oeffnen(uint32_t von_ms, uint16_t aufbau) {
  b_ = Besuch();
  b_.id = naechste_id_++;
  b_.von_ms = b_.bis_ms = von_ms;
  b_.aufbau = aufbau;
  b_.min_mm = roh_min_mm_;
  offen_ = true;
  // Chiplesung kurz vor dem Beginn (oder während der Entprellung) gehört dazu
  if (vor_ && static_cast<int32_t>(von_ms - vor_ms_) <= static_cast<int32_t>(e_.vorlauf_ms)) zuordnen(vor_nummer_);
  vor_ = false;
}

void Melder::zuordnen(const char* nummer) {
  b_.lesungen++;
  if (!b_.nummer[0]) {
    strncpy(b_.nummer, nummer, sizeof(b_.nummer) - 1);
    b_.nummer[sizeof(b_.nummer) - 1] = '\0';
  } else if (strncmp(b_.nummer, nummer, sizeof(b_.nummer) - 1) != 0) {
    b_.mehrere = true;
  }
}

void Melder::schliessen() {
  offen_ = false;
  if (fertig_) fertig_(b_, kontext_);
}

}  // namespace anwesenheit
