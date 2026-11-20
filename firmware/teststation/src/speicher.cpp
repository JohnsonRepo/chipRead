#include "speicher.h"

#include <Arduino.h>
#include <LittleFS.h>
#include <Preferences.h>

#include "config.h"

namespace speicher {

namespace {

constexpr const char* DATEI = "/besuche.bin";
constexpr const char* NEU = "/besuche.neu";
constexpr uint8_t OFFSET_PLAETZE = 16;   // so viele Starts merkt sich der NVS die Uhrzeit

struct OffsetEintrag {
  uint16_t boot;
  uint32_t offset;
};

Preferences nvs;
bool fs_ok = false;
uint16_t boot_nr = 0;
uint32_t offset_jetzt = 0;
uint16_t aufbau_nr = 0;
char aufbau_name[17] = {0};
uint32_t datensaetze = 0;

void offsetSchluessel(uint16_t b, char* schluessel) { snprintf(schluessel, 8, "o%u", b % OFFSET_PLAETZE); }

// Ältere Hälfte verwerfen: die neuere in eine neue Datei kopieren und umbenennen
void kuerzen() {
  File alt = LittleFS.open(DATEI, "r");
  File neu = LittleFS.open(NEU, "w");
  if (!alt || !neu) return;
  uint32_t ab = datensaetze / 2;
  alt.seek(ab * sizeof(protokoll::Datensatz));
  protokoll::Datensatz d;
  uint32_t n = 0;
  while (alt.read(reinterpret_cast<uint8_t*>(&d), sizeof(d)) == sizeof(d)) {
    neu.write(reinterpret_cast<const uint8_t*>(&d), sizeof(d));
    n++;
  }
  alt.close();
  neu.close();
  LittleFS.remove(DATEI);
  LittleFS.rename(NEU, DATEI);
  datensaetze = n;
  Serial.printf("Speicher voll: %lu ältere Besuche verworfen\n", static_cast<unsigned long>(ab));
}

}  // namespace

bool begin() {
  nvs.begin("station", false);
  boot_nr = nvs.getUShort("boot", 0) + 1;
  nvs.putUShort("boot", boot_nr);
  aufbau_nr = nvs.getUShort("aufbau", 0);
  nvs.getString("name", aufbau_name, sizeof(aufbau_name));

  fs_ok = LittleFS.begin(true);   // formatiert beim ersten Start
  if (fs_ok) {
    File f = LittleFS.open(DATEI, "r");
    if (f) {
      datensaetze = f.size() / sizeof(protokoll::Datensatz);
      f.close();
    }
  }
  return fs_ok;
}

uint16_t boot() { return boot_nr; }
uint32_t naechsteId() { return nvs.getULong("id", 1); }
void naechsteIdMerken(uint32_t id) { nvs.putULong("id", id); }

uint16_t aufbau() { return aufbau_nr; }
const char* aufbauName() { return aufbau_name; }

void aufbauMerken(uint16_t nummer, const char* name) {
  aufbau_nr = nummer;
  snprintf(aufbau_name, sizeof(aufbau_name), "%s", name ? name : "");
  nvs.putUShort("aufbau", aufbau_nr);
  nvs.putString("name", aufbau_name);
}

uint32_t offset(uint16_t b) {
  if (b == boot_nr) return offset_jetzt;
  char schluessel[8];
  offsetSchluessel(b, schluessel);
  OffsetEintrag e{};
  if (nvs.getBytes(schluessel, &e, sizeof(e)) == sizeof(e) && e.boot == b) return e.offset;
  return 0;
}

void uhrStellen(uint32_t offset_dieser_start) {
  offset_jetzt = offset_dieser_start;
  char schluessel[8];
  offsetSchluessel(boot_nr, schluessel);
  OffsetEintrag e{boot_nr, offset_dieser_start};
  nvs.putBytes(schluessel, &e, sizeof(e));
}

bool anhaengen(const protokoll::Datensatz& d) {
  if (!fs_ok) return false;
  if (datensaetze >= BESUCHE_MAX) kuerzen();
  File f = LittleFS.open(DATEI, "a");
  if (!f) return false;
  bool ok = f.write(reinterpret_cast<const uint8_t*>(&d), sizeof(d)) == sizeof(d);
  f.close();
  if (ok) datensaetze++;
  return ok;
}

uint32_t anzahl() { return datensaetze; }

bool lesen(uint32_t i, protokoll::Datensatz* d) {
  if (!fs_ok || i >= datensaetze) return false;
  File f = LittleFS.open(DATEI, "r");
  if (!f) return false;
  bool ok = f.seek(i * sizeof(*d)) && f.read(reinterpret_cast<uint8_t*>(d), sizeof(*d)) == sizeof(*d);
  f.close();
  return ok;
}

uint32_t suchen(uint32_t ab) {
  // IDs steigen in der Datei, also binär suchen
  uint32_t lo = 0, hi = datensaetze;
  protokoll::Datensatz d;
  while (lo < hi) {
    uint32_t mitte = (lo + hi) / 2;
    if (!lesen(mitte, &d)) return datensaetze;
    if (d.id < ab)
      lo = mitte + 1;
    else
      hi = mitte;
  }
  return lo;
}

void loeschen() {
  if (fs_ok) LittleFS.remove(DATEI);
  datensaetze = 0;
}

}  // namespace speicher
