#include "sichtungen.h"

#include <stdlib.h>
#include <string.h>

namespace sichtungen {

bool nummer_gueltig(const char *nummer) {
  if (!nummer || strlen(nummer) != 15) return false;
  for (const char *c = nummer; *c; c++)
    if (*c < '0' || *c > '9') return false;
  // Die ersten 3 Ziffern sind immer höchstens 999, die Kennnummer hat 38 Bit
  return strtoull(nummer + 3, nullptr, 10) <= 274877906943ULL;
}

bool Liste::gelesen(const char *nummer, bool tier, bool test, uint32_t jetzt) {
  for (size_t i = 0; i < PLAETZE; i++) {
    Sichtung &s = s_[i];
    if (s.nr && s.test == test && !strcmp(s.nummer, nummer) && jetzt - s.letzte_ms < ENDE_MS) {
      s.letzte_ms = jetzt;
      s.lesungen++;
      letzte_ = i;
      return false;
    }
  }
  Sichtung &s = *platz();
  s = Sichtung();
  s.nr = naechste_++;
  strncpy(s.nummer, nummer, sizeof s.nummer - 1);
  s.tier = tier;
  s.test = test;
  s.erste_ms = s.letzte_ms = jetzt;
  s.lesungen = 1;
  letzte_ = (size_t)(&s - s_);
  return true;
}

// Freier Platz, sonst die älteste gemeldete, sonst die älteste aus einer SMS, sonst die älteste überhaupt.
// Die beiden letzten fehlen dann auf dem Server.
Sichtung *Liste::platz() {
  Sichtung *gemeldet = nullptr, *sms = nullptr, *alt = nullptr;
  for (Sichtung &s : s_) {
    if (!s.nr) return &s;
    if (s.gemeldet && (!gemeldet || s.nr < gemeldet->nr)) gemeldet = &s;
    if (s.sms && (!sms || s.nr < sms->nr)) sms = &s;
    if (!alt || s.nr < alt->nr) alt = &s;
  }
  if (gemeldet) return gemeldet;
  verloren_++;
  return sms ? sms : alt;
}

const Sichtung *Liste::faellig(uint32_t jetzt) const {
  const Sichtung *neu = nullptr, *nachtrag = nullptr;
  for (const Sichtung &s : s_) {
    if (!s.nr) continue;
    if (!s.gemeldet) {
      if (!neu || s.nr < neu->nr) neu = &s;
    } else if (s.lesungen > s.gemeldet && jetzt - s.gemeldet_ms >= NACHTRAG_MS) {
      if (!nachtrag || s.nr < nachtrag->nr) nachtrag = &s;
    }
  }
  return neu ? neu : nachtrag;
}

void Liste::angenommen(uint32_t nr, uint32_t lesungen, uint32_t jetzt) {
  for (Sichtung &s : s_) {
    if (nr && s.nr == nr) {
      s.gemeldet = lesungen;
      s.gemeldet_ms = jetzt;
    }
  }
}

const Sichtung *Liste::offen_sms(uint32_t nach_nr) const {
  const Sichtung *n = nullptr;
  for (const Sichtung &s : s_)
    if (s.nr > nach_nr && !s.gemeldet && !s.sms && (!n || s.nr < n->nr)) n = &s;
  return n;
}

void Liste::sms_erledigt(uint32_t nr) {
  for (Sichtung &s : s_)
    if (nr && s.nr == nr) s.sms = true;
}

const Sichtung *Liste::letzte() const { return letzte_ < PLAETZE ? &s_[letzte_] : nullptr; }

size_t Liste::offen() const {
  size_t n = 0;
  for (const Sichtung &s : s_) n += s.nr && !s.gemeldet;
  return n;
}

}  // namespace sichtungen
