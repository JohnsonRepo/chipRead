#include "protokoll.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace protokoll {

namespace {

size_t fertig(int r, size_t n) { return (r > 0 && static_cast<size_t>(r) < n) ? static_cast<size_t>(r) : 0; }

// Nur Ziffern übernehmen, damit nichts Fremdes im JSON landet
void ziffern(char* ziel, const char* quelle) {
  size_t k = 0;
  for (size_t i = 0; quelle[i] && k < 15; i++)
    if (isdigit(static_cast<unsigned char>(quelle[i]))) ziel[k++] = quelle[i];
  ziel[k] = '\0';
}

// Name für das JSON: druckbares ASCII ohne Anführungszeichen und Backslash
void sauber(char* ziel, size_t n, const char* quelle) {
  size_t k = 0;
  for (size_t i = 0; quelle && quelle[i] && k + 1 < n; i++) {
    char c = quelle[i];
    if (c >= 0x20 && c < 0x7F && c != '"' && c != '\\') ziel[k++] = c;
  }
  ziel[k] = '\0';
}

// Wert hinter "schluessel": suchen. Gibt den Zeiger hinter dem Doppelpunkt zurück.
const char* wert(const char* json, size_t laenge, const char* schluessel) {
  char muster[24];
  snprintf(muster, sizeof(muster), "\"%s\"", schluessel);
  size_t m = strlen(muster);
  for (size_t i = 0; i + m <= laenge; i++) {
    if (memcmp(json + i, muster, m) != 0) continue;
    size_t k = i + m;
    while (k < laenge && isspace(static_cast<unsigned char>(json[k]))) k++;
    if (k >= laenge || json[k] != ':') continue;
    k++;
    while (k < laenge && isspace(static_cast<unsigned char>(json[k]))) k++;
    return k < laenge ? json + k : nullptr;
  }
  return nullptr;
}

bool zahl(const char* json, size_t laenge, const char* schluessel, uint32_t* ergebnis) {
  const char* p = wert(json, laenge, schluessel);
  if (!p || !isdigit(static_cast<unsigned char>(*p))) return false;
  uint64_t z = 0;
  const char* ende = json + laenge;
  while (p < ende && isdigit(static_cast<unsigned char>(*p))) {
    z = z * 10 + static_cast<uint64_t>(*p - '0');
    if (z > 0xFFFFFFFFULL) return false;
    p++;
  }
  *ergebnis = static_cast<uint32_t>(z);
  return true;
}

bool wahr(const char* json, size_t laenge, const char* schluessel) {
  const char* p = wert(json, laenge, schluessel);
  return p && static_cast<size_t>(json + laenge - p) >= 4 && memcmp(p, "true", 4) == 0;
}

void text(const char* json, size_t laenge, const char* schluessel, char* ziel, size_t n) {
  const char* p = wert(json, laenge, schluessel);
  ziel[0] = '\0';
  if (!p || *p != '"') return;
  p++;
  size_t k = 0;
  while (p < json + laenge && *p != '"' && k + 1 < n) {
    char c = *p++;
    if (c >= 0x20 && c < 0x7F && c != '\\') ziel[k++] = c;
  }
  ziel[k] = '\0';
}

}  // namespace

size_t lesung(char* puffer, size_t n, const char* nummer, uint32_t unix, uint32_t s_seit_start,
              uint16_t boot, uint16_t aufbau, uint32_t besuch_id, uint32_t lesungen_im_besuch) {
  char nr[16];
  ziffern(nr, nummer);
  int r = snprintf(puffer, n,
                   "{\"t\":\"lesung\",\"nr\":\"%s\",\"zeit\":%lu,\"s\":%lu,\"boot\":%u,\"a\":%u,"
                   "\"id\":%lu,\"n\":%lu}",
                   nr, static_cast<unsigned long>(unix), static_cast<unsigned long>(s_seit_start), boot,
                   aufbau, static_cast<unsigned long>(besuch_id),
                   static_cast<unsigned long>(lesungen_im_besuch));
  return fertig(r, n);
}

size_t besuch(char* puffer, size_t n, const Datensatz& d, uint32_t offset, bool offen) {
  char nr[16];
  ziffern(nr, d.nummer);
  uint32_t von = offset ? offset + d.von_s : 0;
  uint32_t bis = offset ? offset + d.bis_s : 0;
  int r = snprintf(puffer, n,
                   "{\"t\":\"besuch\",\"id\":%lu,\"nr\":\"%s\",\"von\":%lu,\"bis\":%lu,\"vs\":%lu,"
                   "\"bs\":%lu,\"boot\":%u,\"n\":%lu,\"a\":%u,\"offen\":%d}",
                   static_cast<unsigned long>(d.id), nr, static_cast<unsigned long>(von),
                   static_cast<unsigned long>(bis), static_cast<unsigned long>(d.von_s),
                   static_cast<unsigned long>(d.bis_s), d.boot, static_cast<unsigned long>(d.lesungen),
                   d.aufbau, offen ? 1 : 0);
  return fertig(r, n);
}

size_t status(char* puffer, size_t n, const Status& s) {
  char name[17];
  sauber(name, sizeof(name), s.aufbau_name);
  int r = snprintf(puffer, n,
                   "{\"t\":\"status\",\"fw\":\"%s\",\"up\":%lu,\"uhr\":%d,\"boot\":%u,\"a\":%u,"
                   "\"name\":\"%s\",\"bes\":%lu,\"next\":%lu,\"les\":%lu,\"err\":%lu,"
                   "\"offen\":%u}",
                   VERSION, static_cast<unsigned long>(s.laufzeit_s), s.zeit_gestellt ? 1 : 0, s.boot,
                   s.aufbau, name, static_cast<unsigned long>(s.besuche),
                   static_cast<unsigned long>(s.naechste_id), static_cast<unsigned long>(s.lesungen),
                   static_cast<unsigned long>(s.fehler), s.offen);
  return fertig(r, n);
}

size_t ende(char* puffer, size_t n, uint32_t naechste_id) {
  int r = snprintf(puffer, n, "{\"t\":\"ende\",\"next\":%lu}", static_cast<unsigned long>(naechste_id));
  return fertig(r, n);
}

size_t tof(char* puffer, size_t n, const TofLive& t) {
  int r = snprintf(puffer, n, "{\"t\":\"tof\",\"mm\":%ld,\"nah\":%d,\"ok\":%d,\"id\":%lu,\"tb\":%lu,\"sw\":%u}",
                   static_cast<long>(t.mm), t.nah ? 1 : 0, t.sensor ? 1 : 0, static_cast<unsigned long>(t.besuch_id),
                   static_cast<unsigned long>(t.besuche), t.schwelle_mm);
  return fertig(r, n);
}

size_t tofBesuch(char* puffer, size_t n, const TofDatensatz& d, uint32_t offset) {
  char nr[16];
  char roh[17];
  memcpy(roh, d.nummer, sizeof(d.nummer));
  roh[16] = '\0';
  ziffern(nr, roh);
  uint32_t von = offset ? offset + d.von_s : 0;
  uint32_t bis = offset ? offset + d.bis_s : 0;
  long mm = d.min_mm == 0xFFFF ? -1L : static_cast<long>(d.min_mm);
  int r = snprintf(puffer, n,
                   "{\"t\":\"tbes\",\"id\":%lu,\"von\":%lu,\"bis\":%lu,\"vs\":%lu,\"bs\":%lu,\"boot\":%u,"
                   "\"a\":%u,\"ns\":%u,\"mm\":%ld,\"n\":%u,\"nr\":\"%s\",\"mehr\":%d}",
                   static_cast<unsigned long>(d.id), static_cast<unsigned long>(von), static_cast<unsigned long>(bis),
                   static_cast<unsigned long>(d.von_s), static_cast<unsigned long>(d.bis_s), d.boot, d.aufbau,
                   d.nah_s, mm, d.lesungen, nr, d.mehrere ? 1 : 0);
  return fertig(r, n);
}

size_t tofEnde(char* puffer, size_t n, uint32_t naechste_id) {
  int r = snprintf(puffer, n, "{\"t\":\"tende\",\"next\":%lu}", static_cast<unsigned long>(naechste_id));
  return fertig(r, n);
}

size_t wlan(char* puffer, size_t n, WlanZustand w, const char* ip) {
  char sauber_ip[16];
  sauber(sauber_ip, sizeof(sauber_ip), ip);
  int r = sauber_ip[0] ? snprintf(puffer, n, "{\"t\":\"wlan\",\"w\":%u,\"ip\":\"%s\"}", static_cast<unsigned>(w), sauber_ip)
                       : snprintf(puffer, n, "{\"t\":\"wlan\",\"w\":%u}", static_cast<unsigned>(w));
  return fertig(r, n);
}

Befehl befehlLesen(const char* json, size_t laenge) {
  Befehl b;
  if (zahl(json, laenge, "zeit", &b.zahl)) {
    b.art = Art::Zeit;
  } else if (zahl(json, laenge, "aufbau", &b.zahl)) {
    b.art = b.zahl <= 0xFFFF ? Art::Aufbau : Art::Unbekannt;
    text(json, laenge, "name", b.name, sizeof(b.name));
  } else if (zahl(json, laenge, "verlauf_ab", &b.zahl)) {
    b.art = Art::Verlauf;
  } else if (wahr(json, laenge, "loeschen")) {
    b.art = Art::Loeschen;
  } else if (wahr(json, laenge, "test")) {
    b.art = Art::Test;
  } else if (wahr(json, laenge, "status")) {
    b.art = Art::Status;
  } else if (zahl(json, laenge, "tof_schwelle", &b.zahl)) {
    b.art = (b.zahl >= 20 && b.zahl <= 2000) ? Art::TofSchwelle : Art::Unbekannt;
  } else if (zahl(json, laenge, "tof_verlauf_ab", &b.zahl)) {
    b.art = Art::TofVerlauf;
  } else if (zahl(json, laenge, "live", &b.zahl)) {
    b.art = b.zahl <= 1 ? Art::Live : Art::Unbekannt;
  } else if (wahr(json, laenge, "update")) {
    b.art = Art::Update;
  }
  return b;
}

}  // namespace protokoll
