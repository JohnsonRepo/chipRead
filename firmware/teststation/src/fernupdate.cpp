#include "fernupdate.h"

#include <Arduino.h>
#include <ESPmDNS.h>
#include <Update.h>
#include <WiFi.h>
#include <mdns.h>

#include "config.h"
#include "speicher.h"

// Ablauf: Fenster auf → WLAN verbinden → alle FERNUPDATE_SUCHE_MS per Bonjour nach dem Dienst
// _chipread-update._tcp suchen (tools/update_server.py auf dem Mac) → GET /firmware.bin als
// Datenstrom laden, direkt in den freien Programmplatz schreiben → MD5 prüfen → Neustart.
//
// Erst war es ArduinoOTA (espota): Der Mac schickt 1,4 KB und wartet auf die Bestätigung, gut
// 800-mal. Über den devolo-Adapter (Ping 11–125 ms) brach das am 26.11.2026 in 6 von 6
// Versuchen ab. Ein Datenstrom verträgt die schwankende Antwortzeit besser.

namespace fernupdate {

namespace {

using protokoll::WlanZustand;

WlanZustand z = WlanZustand::Aus;
bool geaendert_ = false;
uint32_t seit_ms = 0;         // Beginn des Verbindens bzw. des Fensters
uint32_t gesucht_ms = 0;      // letzte Suche nach dem Update-Dienst
char ip_[16] = {0};
bool mdns_an = false;
Rueckruf vor = nullptr;
Rueckruf melden = nullptr;
bool zweiter_versuch = false;
volatile uint8_t grund = 0;   // letzter Trennungsgrund des WLAN (wifi_err_reason_t), 0 = keiner

const char* grundText(uint8_t g) {
  switch (g) {
    case 0: return "keine Meldung";
    case 201: return "WLAN nicht gefunden (Name falsch, nur 5 GHz oder zu weit weg)";
    case 202: return "Anmeldung abgelehnt (Passwort?)";
    case 15: return "Schlüsselaustausch abgebrochen (Passwort falsch?)";
    case 204: return "Schlüsselaustausch fehlgeschlagen (Passwort falsch?)";
    case 203: return "Zuordnung abgelehnt (Router lässt das Gerät nicht zu?)";
    case 205: return "Verbindung fehlgeschlagen";
    case 2: return "Anmeldung abgelaufen (Signal schwach?)";
    case 200: return "keine Antwort vom Router (Signal schwach?)";
    default: return "anderer Grund";
  }
}

void setzen(WlanZustand neu) {
  if (neu == z) return;
  z = neu;
  geaendert_ = true;
}

void wlanAus() {
  if (mdns_an) {
    MDNS.end();
    mdns_an = false;
  }
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  ip_[0] = '\0';
}

// Eine Zeile des HTTP-Kopfs ohne \r\n. Rückgabe: Länge, -1 = keine Zeile in der Zeit.
int zeileLesen(WiFiClient& c, char* zeile, size_t n, uint32_t warten_ms) {
  size_t k = 0;
  uint32_t start = millis();
  while (millis() - start < warten_ms) {
    if (!c.available()) {
      if (!c.connected()) return -1;
      delay(2);
      continue;
    }
    char ch = static_cast<char>(c.read());
    if (ch == '\n') {
      zeile[k] = '\0';
      return static_cast<int>(k);
    }
    if (ch != '\r' && k + 1 < n) zeile[k++] = ch;
  }
  return -1;
}

// Sucht den Update-Dienst des Macs. false: keiner im Netz.
bool dienstFinden(IPAddress* ip, uint16_t* port) {
  mdns_result_t* r = nullptr;
  // max. 1 Ergebnis: antwortet der Mac, kehrt die Abfrage sofort zurück, sonst nach FERNUPDATE_MDNS_MS
  if (mdns_query_ptr("_chipread-update", "_tcp", FERNUPDATE_MDNS_MS, 1, &r) != ESP_OK || !r) return false;
  bool ok = false;
  *port = r->port;
  for (mdns_ip_addr_t* a = r->addr; a; a = a->next) {
    if (a->addr.type == ESP_IPADDR_TYPE_V4) {
      *ip = IPAddress(a->addr.u_addr.ip4.addr);
      ok = true;
      break;
    }
  }
  if (!ok && r->hostname) {   // nur der Name kam mit, die Adresse eigens erfragen
    esp_ip4_addr_t a{};
    if (mdns_query_a(r->hostname, FERNUPDATE_MDNS_MS, &a) == ESP_OK) {
      *ip = IPAddress(a.addr);
      ok = true;
    }
  }
  mdns_query_results_free(r);
  return ok && *port;
}

// Lädt /firmware.bin und flasht sie. Bei Erfolg startet die Station neu (kehrt nicht zurück).
// Bei einem Fehler bleibt die bisherige Firmware, das Fenster bleibt offen.
void laden(IPAddress ip, uint16_t port) {
  Serial.printf("Update-Dienst gefunden: %s:%u, lade Firmware ...\n", ip.toString().c_str(), port);
  WiFiClient c;
  if (!c.connect(ip, port, 5000)) {
    Serial.println("Update: keine Verbindung zum Mac (Port, Firewall?)");
    return;
  }
  c.printf("GET /firmware.bin HTTP/1.0\r\nHost: %s:%u\r\nUser-Agent: %s\r\nConnection: close\r\n\r\n",
           ip.toString().c_str(), port, FERNUPDATE_NAME);

  char zeile[160];
  int status = 0;
  long laenge = -1;
  char md5[33] = {0};
  for (bool erste = true;; erste = false) {
    int l = zeileLesen(c, zeile, sizeof(zeile), FERNUPDATE_EMPFANG_MS);
    if (l < 0) {
      Serial.println("Update: keine Antwort vom Mac");
      return;
    }
    if (l == 0) break;   // Leerzeile: Ende des Kopfs
    if (erste) {
      sscanf(zeile, "HTTP/%*s %d", &status);
    } else if (strncasecmp(zeile, "Content-Length:", 15) == 0) {
      laenge = atol(zeile + 15);
    } else if (strncasecmp(zeile, "X-MD5:", 6) == 0) {
      const char* p = zeile + 6;
      while (*p == ' ') p++;
      snprintf(md5, sizeof(md5), "%s", p);
    }
  }
  if (status != 200 || laenge <= 0) {
    Serial.printf("Update: Antwort %d, Länge %ld, abgebrochen\n", status, laenge);
    return;
  }
  if (!Update.begin(static_cast<size_t>(laenge))) {
    Serial.printf("Update: passt nicht in den Programmplatz (%ld Byte): %s\n", laenge, Update.errorString());
    return;
  }
  if (strlen(md5) == 32) Update.setMD5(md5);

  setzen(WlanZustand::Update);
  if (melden) melden();   // die Hauptschleife steht während des Ladens
  static uint8_t puffer[2048];
  long gelesen = 0;
  uint32_t letzte_daten = millis();
  uint32_t start = letzte_daten;
  int zehner = -1;
  while (gelesen < laenge) {
    size_t da = c.available();
    if (da) {
      int r = c.read(puffer, da < sizeof(puffer) ? da : sizeof(puffer));
      if (r <= 0) continue;
      if (Update.write(puffer, static_cast<size_t>(r)) != static_cast<size_t>(r)) {
        Serial.printf("Update: Schreibfehler: %s\n", Update.errorString());
        break;
      }
      gelesen += r;
      letzte_daten = millis();
      int jetzt_zehner = static_cast<int>(gelesen * 10 / laenge);
      if (jetzt_zehner != zehner) {
        zehner = jetzt_zehner;
        Serial.printf("Update %d %%\n", zehner * 10);
      }
    } else if (!c.connected()) {
      break;
    } else if (millis() - letzte_daten > FERNUPDATE_EMPFANG_MS) {
      Serial.printf("Update: %lu s keine Daten\n", static_cast<unsigned long>(FERNUPDATE_EMPFANG_MS / 1000));
      break;
    } else {
      delay(2);
    }
  }
  c.stop();
  if (gelesen != laenge) {
    Update.abort();
    Serial.printf("Update abgebrochen bei %ld von %ld Byte, bisherige Firmware bleibt\n", gelesen, laenge);
    setzen(WlanZustand::Bereit);
    seit_ms = millis();   // Fenster neu, damit der Mac es noch einmal versuchen kann
    return;
  }
  if (!Update.end()) {
    Serial.printf("Update: Prüfung fehlgeschlagen (%s), bisherige Firmware bleibt\n", Update.errorString());
    setzen(WlanZustand::Bereit);
    seit_ms = millis();
    return;
  }
  Serial.printf("Update fertig (%ld Byte in %lu s, MD5 %s), Neustart\n", laenge,
                static_cast<unsigned long>((millis() - start) / 1000), md5[0] ? "geprüft" : "nicht mitgeschickt");
  if (vor) vor();   // offene Besuche speichern, Bluetooth aus
  delay(200);
  ESP.restart();
}

}  // namespace

void begin(Rueckruf vor_neustart, Rueckruf bei_meldung) {
  vor = vor_neustart;
  melden = bei_meldung;
  WiFi.mode(WIFI_OFF);
  WiFi.onEvent(
      [](WiFiEvent_t, WiFiEventInfo_t info) {
        grund = info.wifi_sta_disconnected.reason;
        if (z == WlanZustand::Bereit || z == WlanZustand::Update)   // mitten im Fenster: ins Log
          Serial.printf("WLAN getrennt, Grund %u: %s\n", static_cast<unsigned>(grund), grundText(grund));
      },
      ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
}

WlanZustand starten(uint32_t jetzt_ms) {
  if (z == WlanZustand::Verbindet || z == WlanZustand::Update) return z;
  if (z == WlanZustand::Bereit) {   // Fenster verlängern
    seit_ms = jetzt_ms;
    geaendert_ = true;              // App bekommt die Meldung erneut
    return z;
  }
  if (!speicher::wlanName()[0]) {
    Serial.println("Kein WLAN eingerichtet. Per USB: tools/wlan_einrichten.py oder in der Konsole wlan name, wlan passwort");
    setzen(WlanZustand::KeineDaten);
    geaendert_ = true;
    return z;
  }
  grund = 0;
  zweiter_versuch = false;
  WiFi.mode(WIFI_STA);
  WiFi.setHostname(FERNUPDATE_NAME);
  WiFi.begin(speicher::wlanName(), speicher::wlanPasswort());
  seit_ms = jetzt_ms;
  setzen(WlanZustand::Verbindet);
  Serial.printf("WLAN: verbinde mit \"%s\" ...\n", speicher::wlanName());
  return z;
}

void beenden() {
  if (z == WlanZustand::Aus) return;
  wlanAus();
  setzen(WlanZustand::Aus);
  Serial.println("WLAN aus");
}

void schleife(uint32_t jetzt_ms) {
  switch (z) {
    case WlanZustand::Verbindet:
      if (WiFi.status() == WL_CONNECTED) {
        snprintf(ip_, sizeof(ip_), "%s", WiFi.localIP().toString().c_str());
        mdns_an = MDNS.begin(FERNUPDATE_NAME);
        seit_ms = jetzt_ms;
        gesucht_ms = jetzt_ms - FERNUPDATE_SUCHE_MS;   // gleich zum ersten Mal suchen
        setzen(WlanZustand::Bereit);
        Serial.printf("WLAN verbunden, IP %s (%s.local). Warte %lu min auf den Mac: python3 tools/update_server.py\n",
                      ip_, FERNUPDATE_NAME, static_cast<unsigned long>(FERNUPDATE_FENSTER_MS / 60000));
      } else if (!zweiter_versuch && jetzt_ms - seit_ms > FERNUPDATE_VERBINDEN_MS / 2) {
        // Manchmal bleibt der erste Versuch ohne jede Meldung hängen (26.11.2026), ein neuer klappt dann.
        zweiter_versuch = true;
        Serial.printf("WLAN: noch keine Verbindung (Status %d, Grund %u), zweiter Versuch ...\n",
                      static_cast<int>(WiFi.status()), static_cast<unsigned>(grund));
        WiFi.disconnect();
        WiFi.begin(speicher::wlanName(), speicher::wlanPasswort());
      } else if (jetzt_ms - seit_ms > FERNUPDATE_VERBINDEN_MS) {
        uint8_t g = grund;
        wlanAus();
        setzen(WlanZustand::Fehler);
        Serial.printf("WLAN: keine Verbindung mit \"%s\", Grund %u: %s. WLAN aus. \"wlan suchen\" zeigt die Netze.\n",
                      speicher::wlanName(), g, grundText(g));
      }
      break;
    case WlanZustand::Bereit:
      if (jetzt_ms - seit_ms > FERNUPDATE_FENSTER_MS) {
        wlanAus();
        setzen(WlanZustand::Aus);
        Serial.println("Update-Fenster abgelaufen, WLAN aus");
      } else if (WiFi.status() == WL_CONNECTED && jetzt_ms - gesucht_ms >= FERNUPDATE_SUCHE_MS) {
        gesucht_ms = jetzt_ms;
        IPAddress ip;
        uint16_t port = 0;
        if (dienstFinden(&ip, &port)) laden(ip, port);   // startet bei Erfolg neu
      }
      break;
    default:
      break;
  }
}

void suchen() {
  bool war_aus = z == WlanZustand::Aus || z == WlanZustand::KeineDaten || z == WlanZustand::Fehler;
  if (war_aus) WiFi.mode(WIFI_STA);
  Serial.println("Suche WLAN-Netze (2,4 GHz) ...");
  int n = WiFi.scanNetworks();
  if (n <= 0) Serial.println("Kein Netz gefunden");
  for (int i = 0; i < n; i++) {
    bool gesucht = WiFi.SSID(i) == speicher::wlanName();
    Serial.printf("%s %-32s %4d dBm  Kanal %2d  %s\n", gesucht ? "*" : " ", WiFi.SSID(i).c_str(), WiFi.RSSI(i),
                  WiFi.channel(i), WiFi.encryptionType(i) == WIFI_AUTH_OPEN ? "offen" : "verschlüsselt");
  }
  WiFi.scanDelete();
  if (war_aus) WiFi.mode(WIFI_OFF);
  Serial.println("* = gespeichertes WLAN. Unter ca. -80 dBm wird es knapp.");
}

WlanZustand zustand() { return z; }
const char* ip() { return ip_; }

uint32_t restSekunden(uint32_t jetzt_ms) {
  if (z != WlanZustand::Bereit) return 0;
  uint32_t vorbei = jetzt_ms - seit_ms;
  return vorbei >= FERNUPDATE_FENSTER_MS ? 0 : (FERNUPDATE_FENSTER_MS - vorbei) / 1000;
}

bool geaendert() {
  bool g = geaendert_;
  geaendert_ = false;
  return g;
}

}  // namespace fernupdate
