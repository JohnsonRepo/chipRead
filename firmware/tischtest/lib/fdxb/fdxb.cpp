#include "fdxb.h"

#include <stdio.h>
#include <string.h>

namespace fdxb {

namespace {

constexpr size_t ID_START = 1, ID_LAENGE = 10;
constexpr size_t LAND_START = 11, LAND_LAENGE = 4;
constexpr size_t DATEN_FLAG = 15, TIER_FLAG = 16;
constexpr size_t RESERVIERT_START = 17, RESERVIERT_LAENGE = 10;
constexpr size_t PRUEFSUMME = 27, PRUEFSUMME_INV = 28, ENDE = 29;

int hexZiffer(uint8_t c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

// ASCII-Hex, niederwertigste Ziffer zuerst: "4110" -> 0x0114
bool hexLsb(const uint8_t* p, size_t n, uint64_t& wert) {
  wert = 0;
  for (size_t i = n; i-- > 0;) {
    int d = hexZiffer(p[i]);
    if (d < 0) return false;
    wert = (wert << 4) | static_cast<uint64_t>(d);
  }
  return true;
}

bool istFlag(uint8_t c) { return c == '0' || c == '1'; }

bool istTrennzeichen(char c) {
  return c == ' ' || c == '_' || c == '-' || c == '.' || c == ':';
}

}  // namespace

void textSetzen(Nummer& n) {
  // Modulo nur, damit der Compiler die Stellenzahl kennt; land und id sind
  // beim Lesen schon auf 3 bzw. 12 Stellen begrenzt.
  snprintf(n.text, sizeof(n.text), "%03u%012llu", static_cast<unsigned>(n.land % 1000),
           static_cast<unsigned long long>(n.id % 1000000000000ULL));
}

void paketBauen(uint16_t land, uint64_t id, bool tier, uint8_t* p) {
  static const char ZIFFERN[] = "0123456789ABCDEF";
  p[0] = 0x02;
  for (size_t i = 0; i < ID_LAENGE; i++) p[ID_START + i] = ZIFFERN[(id >> (4 * i)) & 0xF];
  for (size_t i = 0; i < LAND_LAENGE; i++) p[LAND_START + i] = ZIFFERN[(land >> (4 * i)) & 0xF];
  p[DATEN_FLAG] = '0';
  p[TIER_FLAG] = tier ? '1' : '0';
  memset(p + RESERVIERT_START, '0', RESERVIERT_LAENGE);
  uint8_t summe = 0;
  for (size_t i = ID_START; i < PRUEFSUMME; i++) summe ^= p[i];
  p[PRUEFSUMME] = summe;
  p[PRUEFSUMME_INV] = static_cast<uint8_t>(~summe);
  p[ENDE] = 0x03;
}

void Parser::zuruecksetzen() {
  gefuellt_ = 0;
  zeilen_laenge_ = 0;
  zeile_ungueltig_ = false;
}

Ergebnis Parser::verarbeite(uint8_t b) {
  // Schiebefenster für das 30-Byte-Paket
  if (gefuellt_ < PAKET_LAENGE) {
    fenster_[gefuellt_++] = b;
  } else {
    memmove(fenster_, fenster_ + 1, PAKET_LAENGE - 1);
    fenster_[PAKET_LAENGE - 1] = b;
  }
  if (gefuellt_ == PAKET_LAENGE) {
    Ergebnis e = pruefePaket();
    if (e != Ergebnis::Nichts) {
      if (e == Ergebnis::Nummer) zuruecksetzen();
      return e;
    }
  }

  // Textzeile
  if (b == '\r' || b == '\n') {
    bool ok = zeilen_laenge_ > 0 && !zeile_ungueltig_ && pruefeZeile();
    zeilen_laenge_ = 0;
    zeile_ungueltig_ = false;
    if (ok) {
      gefuellt_ = 0;
      return Ergebnis::Nummer;
    }
  } else if (zeilen_laenge_ < sizeof(zeile_) - 1) {
    zeile_[zeilen_laenge_++] = static_cast<char>(b);
  } else {
    zeile_ungueltig_ = true;
  }
  return Ergebnis::Nichts;
}

Ergebnis Parser::pruefePaket() {
  const uint8_t* p = fenster_;
  if (p[0] != 0x02 || (p[ENDE] != 0x03 && p[ENDE] != 0x07)) return Ergebnis::Nichts;
  if (!istFlag(p[DATEN_FLAG]) || !istFlag(p[TIER_FLAG])) return Ergebnis::Nichts;
  uint64_t id, land, reserviert;
  if (!hexLsb(p + ID_START, ID_LAENGE, id) || !hexLsb(p + LAND_START, LAND_LAENGE, land) ||
      !hexLsb(p + RESERVIERT_START, RESERVIERT_LAENGE, reserviert)) {
    return Ergebnis::Nichts;
  }
  // Ab hier sieht es nach einem echten Paket aus.
  uint8_t summe = 0;
  for (size_t i = ID_START; i < PRUEFSUMME; i++) summe ^= p[i];
  if (summe != p[PRUEFSUMME] || static_cast<uint8_t>(~summe) != p[PRUEFSUMME_INV]) {
    return Ergebnis::Pruefsummenfehler;
  }
  if (id > ID_MAX || land > LAND_MAX) return Ergebnis::Nichts;

  nummer_ = Nummer();
  nummer_.id = id;
  nummer_.land = static_cast<uint16_t>(land);
  nummer_.zusatzdaten = p[DATEN_FLAG] == '1';
  nummer_.tier = p[TIER_FLAG] == '1';
  textSetzen(nummer_);
  return Ergebnis::Nummer;
}

bool Parser::pruefeZeile() {
  char ziffern[16];
  size_t n = 0;
  for (size_t i = 0; i < zeilen_laenge_; i++) {
    char c = zeile_[i];
    if (c >= '0' && c <= '9') {
      if (n == 15) return false;
      ziffern[n++] = c;
    } else if (!istTrennzeichen(c)) {
      return false;
    }
  }
  if (n != 15) return false;

  nummer_ = Nummer();
  for (size_t i = 0; i < 3; i++) nummer_.land = nummer_.land * 10 + (ziffern[i] - '0');
  for (size_t i = 3; i < 15; i++) nummer_.id = nummer_.id * 10 + (ziffern[i] - '0');
  textSetzen(nummer_);
  return true;
}

}  // namespace fdxb
