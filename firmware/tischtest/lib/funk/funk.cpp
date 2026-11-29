#include "funk.h"

namespace funk {

namespace {

void u16(uint8_t* p, uint32_t wert) {
  if (wert > 0xFFFF) wert = 0xFFFF;
  p[0] = wert & 0xFF;
  p[1] = (wert >> 8) & 0xFF;
}

void u32(uint8_t* p, uint32_t wert) {
  for (uint8_t i = 0; i < 4; i++) p[i] = (wert >> (8 * i)) & 0xFF;
}

void u64(uint8_t* p, uint64_t wert) {
  for (uint8_t i = 0; i < 8; i++) p[i] = (wert >> (8 * i)) & 0xFF;
}

}  // namespace

void statusPacken(const Status& s, uint8_t* p) {
  p[0] = VERSION;
  p[1] = (s.lesen ? 0x01 : 0) | (s.ohne_limit ? 0x02 : 0) | (s.daten ? 0x04 : 0) |
         (s.modulschalter ? 0x08 : 0);
  u16(p + 2, s.start_kennung);
  u16(p + 4, s.rest_s);
  u16(p + 6, s.fenster_s);
  u16(p + 8, s.erste_seq);
  u16(p + 10, s.naechste_seq);
  u16(p + 12, s.fehler);
  p[14] = s.generation;
  p[15] = 0;
}

void lesungPacken(const Lesung& l, uint32_t jetzt_ms, bool wiederholung, uint8_t* p) {
  u16(p, l.seq);
  u32(p + 2, jetzt_ms - l.ms);  // läuft millis() über, stimmt die Differenz trotzdem
  u16(p + 6, l.land);
  u64(p + 8, l.id);
  p[16] = (wiederholung ? 0x01 : 0) | (l.tier ? 0x02 : 0) | (l.zusatzdaten ? 0x04 : 0);
}

Befehl befehlLesen(const uint8_t* daten, size_t n) {
  Befehl b;
  if (daten == nullptr || n == 0) return b;
  if (n >= 3) {
    b.hat_wert = true;
    b.wert = static_cast<uint16_t>(daten[1] | (daten[2] << 8));
  }
  switch (daten[0]) {
    case 0x01: b.art = Art::Start; break;
    case 0x02: b.art = Art::Stopp; break;
    case 0x03: b.art = Art::Verlauf; break;
    case 0x04: b.art = Art::Leeren; break;
    case 0x05: b.art = Art::Selbsttest; break;
    default: b.art = Art::Unbekannt; break;
  }
  return b;
}

const Lesung& Verlauf::anhaengen(Lesung l) {
  l.seq = naechste_++;
  uint16_t i;
  if (anzahl_ < MAX) {
    i = (anfang_ + anzahl_) % MAX;
    anzahl_++;
  } else {
    i = anfang_;  // voll: die älteste überschreiben
    anfang_ = (anfang_ + 1) % MAX;
  }
  eintraege_[i] = l;
  return eintraege_[i];
}

void Verlauf::leeren() {
  anfang_ = 0;
  anzahl_ = 0;
  generation_++;
}

bool Verlauf::hole(uint16_t seq, Lesung& l) const {
  uint16_t versatz = static_cast<uint16_t>(seq - ersteSeq());
  if (versatz >= anzahl_) return false;
  l = eintraege_[(anfang_ + versatz) % MAX];
  return true;
}

uint16_t Verlauf::abSeq(uint16_t ab) const {
  uint16_t versatz = static_cast<uint16_t>(ab - ersteSeq());
  if (versatz < anzahl_) return ab;
  // Außerhalb des Verlaufs: Liegt `ab` (im Zahlenkreis) vor der ältesten, gilt
  // die älteste, sonst gibt es nichts zu senden.
  return static_cast<int16_t>(ab - ersteSeq()) < 0 ? ersteSeq() : naechste_;
}

}  // namespace funk
