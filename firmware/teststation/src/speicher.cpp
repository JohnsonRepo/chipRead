#include "speicher.h"

#include <Arduino.h>
#include <LittleFS.h>
#include <Preferences.h>

#include "config.h"

namespace speicher {

namespace {

constexpr uint8_t OFFSET_PLAETZE = 16;   // so viele Starts merkt sich der NVS die Uhrzeit

struct OffsetEintrag {
  uint16_t boot;
  uint32_t offset;
};

// Eine Datei mit Datensätzen fester Länge, die mit der ID (uint32_t) beginnen
struct Ablage {
  const char* datei;
  const char* neu;
  size_t groesse;
  uint32_t max;
  const char* was;
  uint32_t n;
};

Ablage chip{"/besuche.bin", "/besuche.neu", sizeof(protokoll::Datensatz), BESUCHE_MAX, "Besuche", 0};
Ablage sensor{"/tof.bin", "/tof.neu", sizeof(protokoll::TofDatensatz), TOF_BESUCHE_MAX, "Sensorbesuche", 0};

Preferences nvs;
bool fs_ok = false;
uint16_t boot_nr = 0;
uint32_t offset_jetzt = 0;
uint16_t aufbau_nr = 0;
char aufbau_name[17] = {0};
char wlan_name[33] = {0};       // SSID, höchstens 32 Zeichen
char wlan_pw[65] = {0};         // WPA2, höchstens 64 Zeichen
uint16_t tof_schwelle = TOF_SCHWELLE_MM;

void offsetSchluessel(uint16_t b, char* schluessel) { snprintf(schluessel, 8, "o%u", b % OFFSET_PLAETZE); }

void zaehlen(Ablage& a) {
  File f = LittleFS.open(a.datei, "r");
  if (f) {
    a.n = f.size() / a.groesse;
    f.close();
  }
}

// Ältere Hälfte verwerfen: die neuere in eine neue Datei kopieren und umbenennen
void kuerzen(Ablage& a) {
  File alt = LittleFS.open(a.datei, "r");
  File neu = LittleFS.open(a.neu, "w");
  if (!alt || !neu) return;
  uint32_t ab = a.n / 2;
  alt.seek(ab * a.groesse);
  uint8_t d[64];
  uint32_t n = 0;
  while (alt.read(d, a.groesse) == a.groesse) {
    neu.write(d, a.groesse);
    n++;
  }
  alt.close();
  neu.close();
  LittleFS.remove(a.datei);
  LittleFS.rename(a.neu, a.datei);
  a.n = n;
  Serial.printf("Speicher voll: %lu ältere %s verworfen\n", static_cast<unsigned long>(ab), a.was);
}

bool anhaengen(Ablage& a, const void* d) {
  if (!fs_ok) return false;
  if (a.n >= a.max) kuerzen(a);
  File f = LittleFS.open(a.datei, "a");
  if (!f) return false;
  bool ok = f.write(static_cast<const uint8_t*>(d), a.groesse) == a.groesse;
  f.close();
  if (ok) a.n++;
  return ok;
}

bool lesen(const Ablage& a, uint32_t i, void* d) {
  if (!fs_ok || i >= a.n) return false;
  File f = LittleFS.open(a.datei, "r");
  if (!f) return false;
  bool ok = f.seek(i * a.groesse) && f.read(static_cast<uint8_t*>(d), a.groesse) == a.groesse;
  f.close();
  return ok;
}

uint32_t suchen(const Ablage& a, uint32_t ab) {
  // IDs steigen in der Datei, also binär suchen
  uint32_t lo = 0, hi = a.n;
  uint8_t d[64];
  while (lo < hi) {
    uint32_t mitte = (lo + hi) / 2;
    if (!lesen(a, mitte, d)) return a.n;
    uint32_t id;
    memcpy(&id, d, sizeof(id));
    if (id < ab)
      lo = mitte + 1;
    else
      hi = mitte;
  }
  return lo;
}

static_assert(sizeof(protokoll::Datensatz) <= 64 && sizeof(protokoll::TofDatensatz) <= 64, "Puffer zu klein");

}  // namespace

bool begin() {
  nvs.begin("station", false);
  boot_nr = nvs.getUShort("boot", 0) + 1;
  nvs.putUShort("boot", boot_nr);
  aufbau_nr = nvs.getUShort("aufbau", 0);
  if (nvs.isKey("name")) nvs.getString("name", aufbau_name, sizeof(aufbau_name));
  tof_schwelle = nvs.getUShort("tsw", TOF_SCHWELLE_MM);
  if (nvs.isKey("wname")) nvs.getString("wname", wlan_name, sizeof(wlan_name));
  if (nvs.isKey("wpw")) nvs.getString("wpw", wlan_pw, sizeof(wlan_pw));

  fs_ok = LittleFS.begin(true);   // formatiert beim ersten Start
  if (fs_ok) {
    zaehlen(chip);
    zaehlen(sensor);
  }
  return fs_ok;
}

uint16_t boot() { return boot_nr; }

const char* wlanName() { return wlan_name; }
const char* wlanPasswort() { return wlan_pw; }

void wlanNameMerken(const char* name) {
  snprintf(wlan_name, sizeof(wlan_name), "%s", name ? name : "");
  nvs.putString("wname", wlan_name);
}

void wlanPasswortMerken(const char* passwort) {
  snprintf(wlan_pw, sizeof(wlan_pw), "%s", passwort ? passwort : "");
  nvs.putString("wpw", wlan_pw);
}

void wlanLoeschen() {
  wlan_name[0] = wlan_pw[0] = '\0';
  if (nvs.isKey("wname")) nvs.remove("wname");
  if (nvs.isKey("wpw")) nvs.remove("wpw");
}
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

bool anhaengen(const protokoll::Datensatz& d) { return anhaengen(chip, &d); }
uint32_t anzahl() { return chip.n; }
bool lesen(uint32_t i, protokoll::Datensatz* d) { return lesen(chip, i, d); }
uint32_t suchen(uint32_t ab) { return suchen(chip, ab); }

void loeschen() {
  if (fs_ok) {
    LittleFS.remove(chip.datei);
    LittleFS.remove(sensor.datei);
  }
  chip.n = sensor.n = 0;
}

uint32_t tofNaechsteId() { return nvs.getULong("tid", 1); }
void tofNaechsteIdMerken(uint32_t id) { nvs.putULong("tid", id); }
uint16_t tofSchwelle() { return tof_schwelle; }

void tofSchwelleMerken(uint16_t mm) {
  tof_schwelle = mm;
  nvs.putUShort("tsw", mm);
}

bool tofAnhaengen(const protokoll::TofDatensatz& d) { return anhaengen(sensor, &d); }
uint32_t tofAnzahl() { return sensor.n; }
bool tofLesen(uint32_t i, protokoll::TofDatensatz* d) { return lesen(sensor, i, d); }
uint32_t tofSuchen(uint32_t ab) { return suchen(sensor, ab); }

}  // namespace speicher
