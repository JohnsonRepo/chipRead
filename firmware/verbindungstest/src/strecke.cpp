// Verbindung zum Fallenserver, siehe strecke.h

#include "strecke.h"

#include <Arduino.h>
#include <WiFi.h>
#include <bootloader_random.h>

#include <tls.h>

#include "notweg.h"
#include "stammzertifikate.h"

namespace strecke {

static const uint32_t TCP_MS = 5000;
static const uint32_t TLS_MS = 30000;

static void (*bedienen)() = nullptr;
static Weg weg_ = Weg::WLAN;
static char fehler_[140] = "";
static char aufbau_[48] = "";

class WlanKanal : public tls::Kanal {
 public:
  int lesen(uint8_t *p, size_t n) override {
    const int da = client.available();
    if (da > 0) {
      const int k = client.read(p, (size_t)da < n ? (size_t)da : n);
      if (k > 0) return k;
    }
    // Zwischen beiden Abfragen kamen vielleicht noch die letzten Daten
    return client.connected() || client.available() > 0 ? 0 : -1;
  }
  bool schreiben(const uint8_t *p, size_t n) override { return client.write(p, n) == n; }
  uint32_t ms() override { return millis(); }
  void ruhen() override {
    bedienen();
    delay(1);
  }

  WiFiClient client;
};

// Holt immer ein ganzes Paket aus dem Modem: TLS liest erst 5 Byte Kopf, das wäre je ein eigener AT-Befehl
class ModemKanal : public tls::Kanal {
 public:
  int lesen(uint8_t *p, size_t n) override {
    if (ab_ == da_) {
      ab_ = da_ = 0;
      const int k = notweg::modem().holen(puffer_, sizeof puffer_);
      if (k <= 0) return k;
      da_ = (size_t)k;
    }
    const size_t k = da_ - ab_ < n ? da_ - ab_ : n;
    memcpy(p, puffer_ + ab_, k);
    ab_ += k;
    return (int)k;
  }
  bool schreiben(const uint8_t *p, size_t n) override { return notweg::modem().schicken(p, n); }
  uint32_t ms() override { return millis(); }
  void ruhen() override {
    bedienen();
    delay(1);
  }
  void leeren() { ab_ = da_ = 0; }

 private:
  uint8_t puffer_[modemsms::PAKET];
  size_t ab_ = 0, da_ = 0;
};

static WlanKanal wlan;
static ModemKanal lte;
static bool mit_tls = false;

// Erst beim ersten Gebrauch, mbedTLS legt dabei schon Sperren an
static tls::Verbindung &sicher() {
  static tls::Verbindung v;
  return v;
}

static tls::Kanal &kanal() { return weg_ == Weg::LTE ? (tls::Kanal &)lte : (tls::Kanal &)wlan; }

static bool gescheitert(const char *text) {
  snprintf(fehler_, sizeof fehler_, "%s", text);
  zu();
  return false;
}

void starten(void (*b)()) { bedienen = b; }

Weg weg() { return weg_; }

void weg_setzen(Weg w) {
  if (w == weg_) return;
  zu();
  weg_ = w;
}

const char *name(Weg w) { return w == Weg::LTE ? "das Handynetz" : "WLAN"; }
const char *fehler() { return fehler_; }
const char *aufbau() { return aufbau_; }

bool verbinden(IPAddress ip, uint16_t port) {
  zu();
  mit_tls = false;
  if (!wlan.client.connect(ip, port, 3000)) return gescheitert("keine Verbindung zum Server (läuft er? macOS-Firewall?)");
  wlan.client.setNoDelay(true);
  return true;
}

bool verbinden_tls(const char *host, uint16_t port) {
  zu();
  char h[64];  // Kopie: Die Konsole kann die Adresse währenddessen ändern
  snprintf(h, sizeof h, "%s", host);
  if (!sicher().eingerichtet()) {
    // Echten Zufall gibt es nur bei laufendem Funkteil oder mit diesem Umweg über den A/D-Wandler
    const bool funk = WiFi.getMode() != WIFI_OFF;
    if (!funk) bootloader_random_enable();
    const bool gut = sicher().einrichten(STAMMZERTIFIKATE);
    if (!funk) bootloader_random_disable();
    if (!gut) return gescheitert(sicher().fehler());
  }
  mit_tls = true;
  const uint32_t t0 = millis();
  if (weg_ == Weg::LTE) {
    lte.leeren();
    if (!notweg::modem().verbinden(h, port)) return gescheitert(notweg::modem().netz_fehler());
  } else {
    IPAddress ip;
    if (WiFi.hostByName(h, ip) != 1) return gescheitert("Name des Servers nicht gefunden (WLAN ohne Internet?)");
    if (!wlan.client.connect(ip, port, TCP_MS)) return gescheitert("Server über das WLAN nicht erreichbar");
    wlan.client.setNoDelay(true);
  }
  const uint32_t t1 = millis();
  if (!sicher().beginnen(kanal(), h, TLS_MS)) return gescheitert(sicher().fehler());
  snprintf(aufbau_, sizeof aufbau_, "TCP %lu ms, TLS %lu ms%s", (unsigned long)(t1 - t0),
           (unsigned long)(millis() - t1), sicher().fortgesetzt() ? " fortgesetzt" : "");
  return true;
}

bool offen() {
  if (mit_tls && !sicher().offen()) return false;
  return weg_ == Weg::LTE ? notweg::modem().verbunden() : wlan.client.connected();
}

int lesen(uint8_t *p, size_t n) { return mit_tls ? sicher().lesen(p, n) : kanal().lesen(p, n); }

bool schreiben(const uint8_t *p, size_t n) { return mit_tls ? sicher().schreiben(p, n) : kanal().schreiben(p, n); }

void zu() {
  if (mit_tls && offen()) sicher().beenden();
  if (weg_ == Weg::LTE) notweg::modem().trennen();
  else wlan.client.stop();
  lte.leeren();
}

}  // namespace strecke
