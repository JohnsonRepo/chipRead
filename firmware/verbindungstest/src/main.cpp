// Verbindungstest für die Kastenfalle (docs/15 „Verbindung zur Falle“, docs/06 Schritt 29):
// Die Falle verbindet sich mit dem Fallenserver (server/fallenserver.py), das Handy steuert sie
// über die Web-App des Servers. Der Server läuft auf dem Mac im selben WLAN oder im Internet
// (server/mietserver, verschlüsselt). Ist er im Internet und fällt das WLAN aus, nimmt die Falle das
// Handynetz über das A7670E (src/strecke.h).
//
// Ablauf: WLAN verbinden → Fallenserver per Bonjour (_chipread-falle._tcp) suchen, wenn in der Konsole keiner
// eingetragen ist („server https://...“) → koppeln (in der Web-App „Zulassen“) → lange Abfrage /falle/warten → Befehle ausführen:
//   live       Livebild: Bild holen, JPEG, hochladen, bis der Server „weiter=0“ sagt
//   foto       ein Bild
//   ping       nur quittieren (Zeit vom Tippen bis zur Quittung zeigt die Web-App)
//   ausloesen  NUR SIMULIERT: LED blinkt rot, Meldung. Hier hängt kein Hubmagnet.
//   update     signierte Firmware holen, prüfen, in den freien Programmplatz schreiben, neu starten
//              (src/fernupdate.h). Meldet sich die neue nicht beim Server, startet wieder die alte.
// Taster BOOT (Steckbrett) oder „ereignis“ in der Konsole melden einen Fang (Test des Alarms).
// Chipleser: ein fertiges Lesemodul (WL-134/ZC-134) an GPIO 12, bis die Steuerplatine mit dem EM4095
// da ist (src/leser.h). Lesungen werden zu Sichtungen gebündelt (lib/sichtungen) und gehen an
// /falle/chip. Ohne Verbindung warten die letzten 16 im Arbeitsspeicher, dazu die letzten 8 Ereignisse.
// Ersatzweg: 60 s ohne WLAN, dann startet das Modem. Es schickt Fang und Chipnummer per SMS (src/notweg.h),
// mit einem Server im Internet läuft darüber auch die Web-App weiter.
// Protokoll in server/fallenserver.py, Teil ohne Arduino in lib/verbindung (mit Tests).

#include <Arduino.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <WiFi.h>
#include <esp_mac.h>
#include <mdns.h>
#include <stdarg.h>
#include <esp_heap_caps.h>
#include <esp_timer.h>

#include <firmwarepaket.h>
#include <sichtungen.h>
#include <smsweg.h>
#include <verbindung.h>

#include "fernupdate.h"
#include "kamera.h"
#include "leser.h"
#include "notweg.h"
#include "pins_leser.h"
#include "strecke.h"
#include "version.h"

// Eine Quelle für die Pins: Kamera wie im Kameratest, Modem wie im Modemtest
#include "../../kameratest/src/pins.h"
#include "../../modemtest/src/pins.h"

#if defined(PINS_VORTEST) || defined(PINS_IDEASPARK)
#define PIN_TASTER 0  // BOOT-Taster auf dem Board, gedrückt = Low
#else
#define PIN_TASTER -1
#endif

using namespace verbindung;

// Die Signaturprüfung eines Updates rechnet auf dem Stack der Hauptschleife (Standard 8 kB)
SET_LOOP_TASK_STACK_SIZE(16 * 1024);

static const char *FIRMWARE = FW_PROGRAMM " " FW_VERSION;
static const char KENNUNG[] = FW_KENNUNG;  // sucht server/firmware_paket.py in der firmware.bin
static const char *DIENST = "_chipread-falle";       // Bonjour: _chipread-falle._tcp
static const uint16_t STANDARD_PORT = 8090;
static const uint32_t WARTEN_MS = 35000;   // lange Abfrage, der Server antwortet spätestens nach 25 s
static const uint32_t ANTWORT_MS = 10000;  // übrige Anfragen
static const uint32_t ANTWORT_LTE_MS = 25000;
static const int WLAN_FEHLER_MAX = 3;            // so oft kein Server im Internet: Das WLAN taugt nicht
static const uint32_t PROBE_MS = 5 * 60000UL;    // im Handynetz so oft versuchen, ob es über WLAN wieder geht
static const uint32_t PROBE_NEU_MS = 10000;      // so lange nach einer neuen WLAN-Verbindung
static const uint32_t LTE_PAUSE_MS = 5000;       // nach einem Fehler, verdoppelt sich bis LTE_PAUSE_MAX_MS
static const uint32_t LTE_PAUSE_MAX_MS = 300000;
static const uint32_t WLAN_VERSUCH_MS = 20000;
static const uint32_t SUCHE_MS = 5000;
static const uint32_t MDNS_MS = 1500;
static const uint32_t KOPPELN_MS = 2000;
static const uint32_t KOPPELN_ZU_MS = 10000;  // der Server nimmt gerade keine neue Falle an
static const long LIVE_MAX_S = 300;
static const uint32_t CHIP_PAUSE_MS = 60000;  // Server kennt /falle/chip nicht: so lange warten
static const size_t TEIL = 16384;            // so viel Firmware je Anfrage (Server: höchstens 65536)
static const int TEIL_VERSUCHE = 15;         // so oft dasselbe Stück, je 2 s Pause
static const char *TEST_CHIP = "999000000000001";  // 999 = Testcode nach ISO 11784, kein echtes Tier

// ---------------------------------------------------------------------------------------------
// Ausgabe

static void zeile(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void zeile(const char *format, ...) {
  char p[256];
  va_list a;
  va_start(a, format);
  vsnprintf(p, sizeof p, format, a);
  va_end(a);
  Serial.print(p);
  Serial.print("\r\n");
}

// Zahl mit Komma, für Texte in der Web-App
static const char *komma(char *p, size_t n, float x, int stellen = 1) {
  snprintf(p, n, "%.*f", stellen, x);
  for (char *c = p; *c; c++)
    if (*c == '.') *c = ',';
  return p;
}

// ---------------------------------------------------------------------------------------------
// Gespeichert im NVS (Namensraum „verbindung“). Das WLAN-Passwort und das Token werden nie ausgegeben.

static Preferences nvs;
static char wlan_name[33] = "";
static char wlan_pw[65] = "";
static char token[65] = "";
static char server_name[64] = "";  // leer = per Bonjour suchen
static uint16_t server_port_fest = STANDARD_PORT;
static bool server_tls = false;    // im Internet, verschlüsselt („server https://...“)
static char falle_name[41] = "Testfalle";
static char falle_id[16] = "";

static void laden() {
  nvs.begin("verbindung", false);
  // isKey vorher: Sonst meldet Preferences fehlende Einträge beim ersten Start als Fehler
  if (nvs.isKey("wname")) nvs.getString("wname", wlan_name, sizeof wlan_name);
  if (nvs.isKey("wpw")) nvs.getString("wpw", wlan_pw, sizeof wlan_pw);
  if (nvs.isKey("token")) nvs.getString("token", token, sizeof token);
  if (nvs.isKey("server")) nvs.getString("server", server_name, sizeof server_name);
  if (nvs.isKey("port")) server_port_fest = nvs.getUShort("port", STANDARD_PORT);
  if (nvs.isKey("tls")) server_tls = nvs.getBool("tls", false) && server_name[0];
  if (nvs.isKey("name")) nvs.getString("name", falle_name, sizeof falle_name);
}

static void merken(const char *schluessel, const char *wert) { nvs.putString(schluessel, wert); }

// ---------------------------------------------------------------------------------------------
// Zustand

enum class Phase { OHNE_WLAN, WLAN, SUCHEN, KOPPELN, BEREIT };
static Phase phase = Phase::OHNE_WLAN;

static bool wlan_verbunden = false;  // gemeldet
static uint32_t wlan_seit = 0;
static volatile uint8_t wlan_grund = 0;

static IPAddress server_ip;
static uint16_t server_port = 0;
static bool server_da = false;
static bool server_bonjour = false;
static char server_text[80] = "";  // „192.168.1.20:8090“ oder „https://falle.example.org“
static char host_text[64] = "";    // für den Host-Kopf und die Prüfung des Zertifikats
static uint32_t gesucht_ms = 0;
static uint32_t suche_seit = 0;
static bool suche_gemeldet = false;

static char anfrage_nr[17] = "";
static uint32_t koppeln_ms = 0;
static bool koppeln_pause = false;  // abgelehnt: erst wieder mit „koppeln“
static char kopplung_zuletzt[16] = "";

// Gespeichert ist der Beginn, nicht das Ende: Ein altes Ende läge nach 25 Tagen scheinbar in der Zukunft
struct Frist {
  uint32_t seit = 0, dauer = 0;
  void setzen(uint32_t ms) {
    seit = millis();
    dauer = ms;
  }
  bool laeuft() const { return millis() - seit < dauer; }
};
static Frist wlan_pause;  // nach Fehlern über das WLAN
static Frist lte_pause;   // nach Fehlern über das Handynetz
static int fehler_in_folge = 0;
static bool server_erreicht = false;  // gemeldet

// Welcher Weg zum Server im Internet, siehe wegWaehlen()
static int wlan_fehler = 0;        // so oft in Folge kam über das WLAN nichts
static bool probe = false;         // im Handynetz: gerade ein Versuch über das WLAN
static Frist probe_pause;          // bis zum nächsten Versuch

static bool live_an = false;
static bool update_an = false;
// Livebild „ruhig“: nur Bilder senden, deren Aufnahme nach dem letzten Senden begann. Zum Vergleich,
// ob das Senden über WLAN die Kamera stört. Am Steckbrett half es nicht gegen das Rauschen im
// Livebild (14.12.2026), es halbiert nur die Bildrate. Deshalb aus.
static bool ruhig = false;
static int64_t funk_ruhig_ab = 0;  // Ende der letzten Anfrage an den Server (µs, esp_timer_get_time)
static bool abbrechen = false;  // lange Abfrage abbrechen, weil etwas anderes ansteht

// Aufgaben aus der Konsole und vom Taster. Die Konsole läuft auch während einer Anfrage,
// deshalb setzt sie nur Merker, die Hauptschleife erledigt sie.
static smsweg::Ereignisse ereignisse;    // bis der Server sie hat
static bool wlan_neu = false;
static bool wlan_abschalten = false;
static bool wlan_gesperrt = false;       // „wlan aus“: bis „wlan an“ oder zum Neustart
static bool wlan_suchen = false;
static int kamera_test = -1;  // -1 nichts, 0 QVGA, 1 VGA
static bool leitungen_test = false;
static Adresse server_wunsch;            // host leer = wieder per Bonjour suchen
static bool server_neu = false;
static Befehl naechster;
static bool naechster_da = false;

static sichtungen::Liste chips;
static uint32_t start_nr = 0;            // Zufallszahl je Start: Sichtungsnummern beginnen jedes Mal bei 1
static uint32_t chip_pause_bis = 0;
static bool chip_pause = false;
static uint32_t led_blitz_bis = 0;       // kurz weiß nach einer Chiplesung
static bool led_blitz = false;

static void abfrageAbbrechen() { abbrechen = true; }

// ---------------------------------------------------------------------------------------------
// LED

static void led(uint8_t r, uint8_t g, uint8_t b) {
#if PIN_LED_RGB >= 0
  static uint32_t alt = 0xFFFFFFFF;
  const uint32_t neu = (uint32_t)r << 16 | (uint32_t)g << 8 | b;
  if (neu == alt) return;
  alt = neu;
  neopixelWrite(PIN_LED_RGB, r, g, b);
#endif
}

static void ledZeigen() {
  if (led_blitz) {
    if ((int32_t)(millis() - led_blitz_bis) < 0) return led(24, 24, 24);  // weiß: Chip gelesen
    led_blitz = false;
  }
  if (live_an) return led(16, 0, 16);  // magenta
  if (update_an) return millis() / 300 % 2 ? led(0, 16, 16) : led(0, 0, 0);  // türkis blinkend
  switch (notweg::anzeige()) {  // orange: Modem statt WLAN
    case notweg::Anzeige::BEREIT: return led(24, 6, 0);
    case notweg::Anzeige::STARTET: return millis() / 500 % 2 ? led(24, 6, 0) : led(0, 0, 0);
    case notweg::Anzeige::FEHLER: return millis() / 2000 % 2 ? led(24, 6, 0) : led(0, 0, 0);
    case notweg::Anzeige::KEINE: break;
  }
  switch (phase) {
    case Phase::OHNE_WLAN: return led(0, 0, 0);
    case Phase::WLAN: return led(0, 0, 20);        // blau
    case Phase::SUCHEN: return led(0, 12, 12);     // türkis
    case Phase::KOPPELN: return led(16, 10, 0);    // gelb
    case Phase::BEREIT: return led(0, fehler_in_folge ? 4 : 12, 0);  // grün
  }
}

// ---------------------------------------------------------------------------------------------
// Konsole (Befehle mit oder ohne „!“)

static void konsoleLesen();
static void tasterPruefen();
static void chipBefehl(const char *a);
static void updateZeigen();
static void ereignisNeu(const char *art, const char *text);

static void hilfe() {
  zeile("Befehle (mit oder ohne !):");
  zeile("  status                     Zustand von WLAN, Server, Kopplung, Kamera");
  zeile("  wlan                       WLAN-Zustand, verbindet neu");
  zeile("  wlan name <SSID>           WLAN-Name speichern (2,4 GHz)");
  zeile("  wlan passwort <Passwort>   besser mit ../teststation/tools/wlan_einrichten.py (README)");
  zeile("  wlan suchen | wlan loeschen");
  zeile("  wlan aus|an                WLAN abschalten (Ersatzweg testen), bis zum Neustart");
  zeile("  modem                      Ersatzweg über das Modem: Zustand");
  zeile("  modem nummer <+49...>      Handynummer für die SMS speichern (modem nummer loeschen)");
  zeile("  modem test                 Modem starten, eine SMS schicken, wieder ausschalten");
  zeile("  modem an|aus               Ersatzweg erlauben oder abschalten (bleibt gespeichert)");
  zeile("  modem apn <Name>|auto, modem roh an|aus");
  zeile("  server                     Fallenserver anzeigen");
  zeile("  server https://<Name>      Server im Internet eintragen (verschlüsselt, auch über das Handynetz)");
  zeile("  server <Adresse> [Port]    Server im eigenen WLAN fest eintragen (IP, Name oder name.local)");
  zeile("  server auto                Server wieder per Bonjour suchen");
  zeile("  koppeln                    Schlüssel vergessen, neu koppeln (in der Web-App zulassen)");
  zeile("  name <Text>                Name der Falle in der Web-App (gilt ab der nächsten Kopplung)");
  zeile("  ereignis [art] [text]      Ereignis melden, ohne Angabe „fang“ (wie Taster BOOT)");
  zeile("  chip                       Chipleser: Zustand, letzte Nummer, was noch zu melden ist");
  zeile("  chip test [Nummer]         Lesung nachmachen (ohne Modul), erscheint in der Web-App als Test");
  zeile("  chip roh an|aus            empfangene Bytes des Lesemoduls zeigen (Verkabelung prüfen)");
  zeile("  update                     Version, Programmplatz, ob Updates über den Server gehen");
  zeile("  kamera [vga|qvga]          ein Bild holen und umwandeln, ohne Senden");
  zeile("  testbild balken|verlauf|aus  Testbild aus dem Sensor statt Kamerabild (Übertragung prüfen)");
  zeile("  leitungen                  Datenleitungen D0–D7 an 5 Bildern prüfen (mit testbild verlauf)");
  zeile("  ruhig [an|aus]             Livebild nur aus Bildern, die nach dem Senden aufgenommen wurden");
}

static bool ueberLte() { return strecke::weg() == strecke::Weg::LTE; }

static const char *phaseText() {
  if (ueberLte()) return token[0] ? "über das Handynetz verbunden, wartet auf Befehle" : "koppeln über das Handynetz";
  switch (phase) {
    case Phase::OHNE_WLAN:
      return wlan_gesperrt ? "WLAN abgeschaltet (wlan an)" : wlan_name[0] ? "WLAN getrennt" : "kein WLAN eingerichtet";
    case Phase::WLAN: return "verbinde mit dem WLAN";
    case Phase::SUCHEN: return "suche den Fallenserver";
    case Phase::KOPPELN: return "koppeln";
    case Phase::BEREIT: return "gekoppelt, wartet auf Befehle";
  }
  return "?";
}

static void status() {
  zeile("Falle %s „%s“, %s, %s, läuft seit %lu s", falle_id, falle_name, FIRMWARE, PINS_NAME,
        (unsigned long)(millis() / 1000));
  zeile("Zustand: %s", phaseText());
  if (WiFi.status() == WL_CONNECTED)
    zeile("WLAN \"%s\" verbunden, IP %s, %d dBm", wlan_name, WiFi.localIP().toString().c_str(), WiFi.RSSI());
  else
    zeile("WLAN \"%s\", Passwort %s, nicht verbunden", wlan_name[0] ? wlan_name : "(keins)",
          wlan_pw[0] ? "gespeichert" : "fehlt");
  if (server_da)
    zeile("Fallenserver %s (%s)%s%s", server_text, server_bonjour ? "per Bonjour gefunden" : "fest eingetragen",
          server_tls && strecke::aufbau()[0] ? ", letzter Aufbau " : "", server_tls ? strecke::aufbau() : "");
  else if (server_name[0])
    zeile("Fallenserver fest eingetragen: %s:%u (noch nicht erreicht)", server_name, server_port_fest);
  else
    zeile("Fallenserver: wird per Bonjour gesucht");
  zeile("Kopplung: %s", token[0] ? "gekoppelt" : koppeln_pause ? "abgelehnt (neu: koppeln)" : "nicht gekoppelt");
  zeile("Kamera: %s, %s, Livebild ruhig %s%s", kamera::sensor(), kamera::vga() ? "640 × 480" : "320 × 240",
        ruhig ? "an" : "aus", kamera::testbild() != kamera::Muster::AUS ? ", Testbild" : "");
  chipBefehl("");
  notweg::zeigen();
  updateZeigen();
  zeile("Speicher frei: %u kB, PSRAM %u kB", ESP.getFreeHeap() / 1024, ESP.getFreePsram() / 1024);
}

static void wlanZeigen() {
  if (WiFi.status() == WL_CONNECTED)
    zeile("WLAN \"%s\" verbunden, IP %s, %d dBm", wlan_name, WiFi.localIP().toString().c_str(), WiFi.RSSI());
  else
    zeile("WLAN \"%s\", Passwort %s, nicht verbunden", wlan_name[0] ? wlan_name : "(keins)",
          wlan_pw[0] ? "gespeichert" : "fehlt");
}

static void tokenLoeschen() {
  token[0] = '\0';
  merken("token", "");
  koppeln_pause = false;
  kopplung_zuletzt[0] = '\0';
  anfrage_nr[0] = '\0';
  naechster_da = false;
}

// Während einer Anfrage läuft nur die Konsole weiter, den Wechsel macht aufgaben()
static void serverMerken(const Adresse &a) {
  server_wunsch = a;
  server_neu = true;
  abfrageAbbrechen();
}

static void serverVergessen() {
  server_da = false;
  server_text[0] = '\0';
  suche_seit = millis();
  suche_gemeldet = false;
  gesucht_ms = millis() - SUCHE_MS;
}

// Tabulator und geschütztes Leerzeichen (UTF-8 C2 A0, Wahltaste + Leertaste am Mac) werden zu einem
// Leerzeichen, mehrere Leerzeichen zu einem. Nicht für WLAN-Name und -Passwort.
static void leerzeichenGlaetten(char *z) {
  char *r = z, *w = z;
  while (*r) {
    char c = *r++;
    if (c == '\t') c = ' ';
    if ((uint8_t)c == 0xC2 && (uint8_t)*r == 0xA0) {
      c = ' ';
      r++;
    }
    if (c == ' ' && w > z && w[-1] == ' ') continue;
    *w++ = c;
  }
  *w = '\0';
}

static const char *musterText(kamera::Muster m);

static void befehl(char *z) {
  if (strncmp(z, "wlan name ", 10) && strncmp(z, "wlan passwort ", 14) && strncmp(z, "!wlan name ", 11) &&
      strncmp(z, "!wlan passwort ", 15))
    leerzeichenGlaetten(z);
  while (*z == ' ' || *z == '!') z++;
  // Leerzeichen am Ende weg, nur nicht beim Passwort (darf mit Leerzeichen enden)
  if (strncmp(z, "wlan passwort ", 14) != 0)
    for (char *e = z + strlen(z); e > z && e[-1] == ' ';) *--e = '\0';
  if (!*z) return;
  if (!strcmp(z, "hilfe") || !strcmp(z, "?")) {
    hilfe();
  } else if (!strcmp(z, "status")) {
    status();
  } else if (!strcmp(z, "wlan")) {
    wlanZeigen();
    if (wlan_gesperrt) zeile("Mit „wlan aus“ abgeschaltet, wieder an: wlan an");
    else if (wlan_name[0] && WiFi.getMode() == WIFI_OFF) wlan_neu = true;  // läuft schon ein Versuch, bleibt er
  } else if (!strcmp(z, "wlan aus")) {
    wlan_abschalten = true;
    abfrageAbbrechen();
  } else if (!strcmp(z, "wlan an")) {
    wlan_neu = true;
  } else if (!strncmp(z, "wlan name ", 10)) {
    snprintf(wlan_name, sizeof wlan_name, "%s", z + 10);
    merken("wname", wlan_name);
    zeile("WLAN-Name \"%s\" gespeichert", wlan_name);
  } else if (!strncmp(z, "wlan passwort ", 14)) {
    snprintf(wlan_pw, sizeof wlan_pw, "%s", z + 14);
    merken("wpw", wlan_pw);
    memset(z, 0, strlen(z));  // nicht im Eingabepuffer liegen lassen
    zeile("WLAN-Passwort gespeichert (%u Zeichen), verbinde neu", (unsigned)strlen(wlan_pw));
    wlan_neu = true;
  } else if (!strcmp(z, "wlan suchen")) {
    wlan_suchen = true;
  } else if (!strcmp(z, "wlan loeschen")) {
    wlan_name[0] = wlan_pw[0] = '\0';
    merken("wname", "");
    merken("wpw", "");
    wlan_neu = true;
    zeile("WLAN-Daten gelöscht");
  } else if (!strcmp(z, "server")) {
    if (server_da) zeile("Fallenserver %s (%s)", server_text, server_bonjour ? "per Bonjour" : "fest eingetragen");
    else zeile("Kein Fallenserver gefunden. %s", server_name[0] ? server_name : "Suche per Bonjour.");
  } else if (!strcmp(z, "server auto")) {
    serverMerken(Adresse());
  } else if (!strncmp(z, "server ", 7)) {
    Adresse a;
    if (!adresse_lesen(z + 7, STANDARD_PORT, a)) {
      zeile("Form: server https://<Name> (im Internet) oder server <Adresse> [Port] (im eigenen WLAN)");
      return;
    }
    serverMerken(a);
  } else if (!strcmp(z, "koppeln") || !strcmp(z, "entkoppeln")) {
    tokenLoeschen();
    abfrageAbbrechen();
    zeile("Schlüssel vergessen, frage neu an. In der Web-App „Zulassen“ tippen.");
  } else if (!strncmp(z, "name ", 5)) {
    snprintf(falle_name, sizeof falle_name, "%s", z + 5);
    merken("name", falle_name);
    zeile("Name „%s“ gespeichert, gilt ab der nächsten Kopplung (koppeln)", falle_name);
  } else if (!strcmp(z, "ereignis") || !strncmp(z, "ereignis ", 9)) {
    char art[16] = "fang";
    const char *text = "";
    if (z[8]) {
      const char *a = z + 9;
      const char *leer = strchr(a, ' ');
      const size_t l = leer ? (size_t)(leer - a) : strlen(a);
      snprintf(art, sizeof art, "%.*s", (int)l, a);
      text = leer ? leer + 1 : "";
    }
    ereignisNeu(art, text[0] ? text : (!strcmp(art, "fang") ? "Tür zu (Test über die Konsole)" : art));
  } else if (!strcmp(z, "chip") || !strncmp(z, "chip ", 5)) {
    chipBefehl(z[4] ? z + 5 : "");
  } else if (!strcmp(z, "modem") || !strncmp(z, "modem ", 6)) {
    notweg::befehl(z[5] ? z + 6 : "");
    abfrageAbbrechen();
  } else if (!strcmp(z, "testbild") || !strncmp(z, "testbild ", 9)) {
    const char *a = z[8] ? z + 9 : "";
    kamera::Muster m;
    if (!*a) {
      zeile("Testbild: %s. testbild balken|verlauf|aus", musterText(kamera::testbild()));
      return;
    } else if (!strcmp(a, "an") || !strcmp(a, "balken")) {
      m = kamera::Muster::BALKEN;
    } else if (!strcmp(a, "verlauf")) {
      m = kamera::Muster::VERLAUF;
    } else if (!strcmp(a, "aus")) {
      m = kamera::Muster::AUS;
    } else {
      zeile("testbild balken|verlauf|aus");
      return;
    }
    if (kamera::testbild_setzen(m))
      zeile("Testbild: %s", musterText(m));
    else
      zeile("Testbild geht nicht: Sensor kann es nicht oder Kamera aus");
  } else if (!strcmp(z, "update")) {
    updateZeigen();
    zeile("  %s", KENNUNG);
  } else if (!strcmp(z, "leitungen")) {
    leitungen_test = true;
  } else if (!strcmp(z, "ruhig an") || !strcmp(z, "ruhig aus") || !strcmp(z, "ruhig")) {
    if (z[5]) ruhig = !strcmp(z + 6, "an");
    zeile("Livebild ruhig: %s", ruhig ? "an (nur Bilder, die nach dem Senden aufgenommen wurden)"
                                      : "aus (jedes Bild, auch während des Sendens aufgenommene)");
  } else if (!strcmp(z, "kamera") || !strcmp(z, "kamera qvga")) {
    kamera_test = 0;
  } else if (!strcmp(z, "kamera vga")) {
    kamera_test = 1;
  } else {
    zeile("Unbekannt: %s (hilfe zeigt die Befehle)", z);
  }
}

static char eingabe[128];
static size_t eingabe_len = 0;

static void konsoleLesen() {
  static bool laeuft = false;
  if (laeuft) return;
  laeuft = true;
  while (Serial.available()) {
    const char z = (char)Serial.read();
    if (z == '\r' || z == '\n') {
      if (eingabe_len) {
        eingabe[eingabe_len] = '\0';
        befehl(eingabe);
        memset(eingabe, 0, sizeof eingabe);
        eingabe_len = 0;
      }
    } else if (z == 8 || z == 127) {
      if (eingabe_len) eingabe_len--;
    } else if (eingabe_len + 1 < sizeof eingabe) {
      eingabe[eingabe_len++] = z;
    }
  }
  laeuft = false;
}

static void tasterPruefen() {
#if PIN_TASTER >= 0
  static bool gedrueckt = false;
  static uint32_t seit = 0;
  const bool jetzt = digitalRead(PIN_TASTER) == LOW;
  if (jetzt != gedrueckt && millis() - seit > 50) {
    gedrueckt = jetzt;
    seit = millis();
    if (jetzt) {
      zeile("Taster BOOT: melde einen Fang");
      ereignisNeu("fang", "Tür zu (Test: Taster BOOT)");
    }
  }
#endif
}

// ---------------------------------------------------------------------------------------------
// Chipleser: auswerten darf auch während einer Anfrage laufen, gesendet wird nur aus der Hauptschleife
// und zwischen zwei Bildern des Livebilds (chipSenden)

static void chipGelesen(const char *nummer, bool tier, bool test) {
  const bool neu = chips.gelesen(nummer, tier, test, millis());
  led_blitz = true;
  led_blitz_bis = millis() + 300;
  if (neu)
    zeile("Chip gelesen: %.3s %s%s%s", nummer, nummer + 3, tier ? "" : " (ohne Tier-Kennung)", test ? " (Test)" : "");
}

static void leserPruefen() {
  fdxb::Nummer n;
  while (leser::gelesen(&n)) {
    if (sichtungen::nummer_gueltig(n.text)) chipGelesen(n.text, n.tier, false);
  }
}

static bool chipFaellig() {
  if (chip_pause && (int32_t)(millis() - chip_pause_bis) >= 0) chip_pause = false;
  return !chip_pause && chips.faellig(millis()) != nullptr;
}

static void chipZustand() {
  const leser::Zustand z = leser::zustand();
  if (!z.bytes)
    zeile("Chipleser %s an GPIO %d: noch keine Daten, Leitung %s", leser::NAME, PIN_LESER_RX,
          z.ruhe ? "High (Ruhe, auch ohne Modul)" : "dauernd Low (Diode verpolt oder Modul ohne Strom?)");
  else
    zeile("Chipleser %s an GPIO %d: %lu Bytes, %lu Lesungen, %lu Prüfsummenfehler, letzte Daten vor %lu s",
          leser::NAME, PIN_LESER_RX, (unsigned long)z.bytes, (unsigned long)z.lesungen,
          (unsigned long)z.pruefsummenfehler, (unsigned long)((millis() - z.letztes_byte_ms) / 1000));
  if (const sichtungen::Sichtung *s = chips.letzte())
    zeile("  zuletzt %.3s %s%s, %lu Lesungen, vor %lu s, %s", s->nummer, s->nummer + 3, s->test ? " (Test)" : "",
          (unsigned long)s->lesungen, (unsigned long)((millis() - s->letzte_ms) / 1000),
          s->gemeldet ? "gemeldet" : "noch nicht gemeldet");
  if (chips.offen() || chips.verloren())
    zeile("  noch zu melden: %u, ohne Verbindung verloren: %lu", (unsigned)chips.offen(),
          (unsigned long)chips.verloren());
}

static void chipBefehl(const char *a) {
  if (!*a) return chipZustand();
  if (!strcmp(a, "roh an") || !strcmp(a, "roh aus")) {
    leser::roh(!strcmp(a + 4, "an"));
    zeile("Rohbytes des Lesemoduls: %s", leser::roh() ? "an (30 Byte je Lesung, 02 ... 03)" : "aus");
    return;
  }
  if (!strcmp(a, "test") || !strncmp(a, "test ", 5)) {
    // Leerzeichen in der Nummer erlauben („276 098100123456“)
    char nummer[24] = "";
    size_t l = 0;
    for (const char *c = a[4] ? a + 5 : TEST_CHIP; *c && l + 1 < sizeof nummer; c++)
      if (*c != ' ') nummer[l++] = *c;
    nummer[l] = '\0';
    if (!sichtungen::nummer_gueltig(nummer)) {
      zeile("Das ist keine Chipnummer: 15 Ziffern, z. B. chip test %s", TEST_CHIP);
      return;
    }
    chipGelesen(nummer, true, true);
    return;
  }
  zeile("chip | chip test [Nummer] | chip roh an|aus");
}

// ---------------------------------------------------------------------------------------------
// WLAN

static const char *grundText(uint8_t g) {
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
    case 8: return "vom Gerät getrennt";
    default: return "anderer Grund";
  }
}

// Nicht über strecke::zu(), wenn die Falle gerade das Handynetz benutzt
static void wlanStreckeZu() {
  if (!ueberLte()) strecke::zu();
}

static void wlanStarten() {
  WiFi.disconnect(true);
  wlan_verbunden = false;
  wlan_gesperrt = false;
  wlan_grund = 0;
  if (!wlan_name[0]) {
    WiFi.mode(WIFI_OFF);
    phase = Phase::OHNE_WLAN;
    zeile("Kein WLAN eingerichtet. ../teststation/tools/wlan_einrichten.py <Port> (README.md)");
    return;
  }
  WiFi.mode(WIFI_STA);
  WiFi.setHostname(falle_id);
  WiFi.setSleep(false);  // sonst bis zu einige 100 ms mehr Wartezeit je Antwort
  WiFi.setAutoReconnect(true);
  WiFi.begin(wlan_name, wlan_pw);
  wlan_seit = millis();
  phase = Phase::WLAN;
  zeile("WLAN: verbinde mit \"%s\" ...", wlan_name);
}

// Zum Testen des Ersatzwegs, ohne den Router auszuschalten
static void wlanAbschalten() {
  wlan_gesperrt = true;
  wlan_verbunden = false;
  wlanStreckeZu();
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  phase = Phase::OHNE_WLAN;
  zeile("WLAN abgeschaltet, wieder an mit „wlan an“ oder einem Neustart");
}

static void wlanPruefen() {
  if (!wlan_name[0] || wlan_gesperrt) return;
  const bool da = WiFi.status() == WL_CONNECTED;
  if (da && !wlan_verbunden) {
    wlan_verbunden = true;
    wlan_fehler = 0;
    probe_pause.setzen(PROBE_NEU_MS);
    zeile("WLAN verbunden, IP %s, %d dBm (Hostname %s.local)", WiFi.localIP().toString().c_str(), WiFi.RSSI(),
          falle_id);
    static bool mdns_an = false;
    if (!mdns_an) mdns_an = MDNS.begin(falle_id);
    if (!server_da) {
      suche_seit = millis();
      suche_gemeldet = false;
    }
  } else if (!da && wlan_verbunden) {
    wlan_verbunden = false;
    wlan_seit = millis();
    wlanStreckeZu();
    zeile("WLAN getrennt (%s), verbinde neu ...", grundText(wlan_grund));
  } else if (!da && millis() - wlan_seit > WLAN_VERSUCH_MS) {
    zeile("WLAN: keine Verbindung mit \"%s\" (%s), neuer Versuch. \"wlan suchen\" zeigt die Netze.", wlan_name,
          grundText(wlan_grund));
    if (wlan_grund == 201) zeile("  Name genau so wie am Router? Groß- und Kleinschreibung und Bindestriche zählen.");
    WiFi.disconnect();
    WiFi.begin(wlan_name, wlan_pw);
    wlan_seit = millis();
  }
  if (!da && !ueberLte()) phase = Phase::WLAN;
}

static void wlanSuchen() {
  zeile("Suche WLAN-Netze (2,4 GHz) ...");
  const bool verbunden = WiFi.status() == WL_CONNECTED;
  if (WiFi.getMode() == WIFI_OFF) WiFi.mode(WIFI_STA);
  // Ein laufender Verbindungsversuch lässt keine Suche zu (WIFI_SCAN_FAILED): erst anhalten
  if (!verbunden) WiFi.disconnect();
  int n = WiFi.scanNetworks();
  if (n == WIFI_SCAN_FAILED) {
    delay(500);
    n = WiFi.scanNetworks();
  }
  if (n < 0) zeile("Suche gescheitert (Fehler %d)", n);
  else if (n == 0) zeile("Kein Netz gefunden");
  bool gefunden = false;
  for (int i = 0; i < n; i++) {
    const bool gleich = WiFi.SSID(i) == wlan_name;
    gefunden |= gleich;
    zeile("%s %-32s %4d dBm  Kanal %2d", gleich ? "*" : " ", WiFi.SSID(i).c_str(), WiFi.RSSI(i), WiFi.channel(i));
  }
  WiFi.scanDelete();
  if (n > 0)
    zeile(gefunden ? "* = gespeichertes WLAN. Unter ca. -80 dBm wird es knapp."
                   : "Das gespeicherte WLAN ist nicht dabei: Name genau prüfen (Groß- und Kleinschreibung, Bindestriche)");
  if (wlan_gesperrt) {
    WiFi.mode(WIFI_OFF);
  } else if (!verbunden && wlan_name[0]) {  // weiter verbinden
    WiFi.begin(wlan_name, wlan_pw);
    wlan_seit = millis();
  }
}

// ---------------------------------------------------------------------------------------------
// Fallenserver finden

static bool bonjourSuchen(IPAddress &ip, uint16_t &port) {
  mdns_result_t *r = nullptr;
  if (mdns_query_ptr(DIENST, "_tcp", MDNS_MS, 1, &r) != ESP_OK || !r) return false;
  bool ok = false;
  port = r->port;
  for (mdns_ip_addr_t *a = r->addr; a; a = a->next) {
    if (a->addr.type == ESP_IPADDR_TYPE_V4) {
      ip = IPAddress(a->addr.u_addr.ip4.addr);
      ok = true;
      break;
    }
  }
  if (!ok && r->hostname) {  // nur der Name kam mit, die Adresse eigens erfragen
    esp_ip4_addr_t a{};
    if (mdns_query_a(r->hostname, MDNS_MS, &a) == ESP_OK) {
      ip = IPAddress(a.addr);
      ok = true;
    }
  }
  mdns_query_results_free(r);
  return ok && port;
}

static bool namenAufloesen(const char *name, IPAddress &ip) {
  if (ip.fromString(name)) return true;
  const size_t l = strlen(name);
  if (l > 6 && !strcasecmp(name + l - 6, ".local")) {
    char kurz[64];
    snprintf(kurz, sizeof kurz, "%.*s", (int)(l - 6), name);
    ip = MDNS.queryHost(kurz, 2000);
    return ip != IPAddress();
  }
  return WiFi.hostByName(name, ip) == 1;
}

static void serverSuchen() {
  gesucht_ms = millis();
  if (server_tls) {  // im Internet: nichts zu suchen, den Namen löst der Verbindungsaufbau auf
    snprintf(host_text, sizeof host_text, "%s", server_name);
    server_port = server_port_fest;
    if (server_port == 443) snprintf(server_text, sizeof server_text, "https://%s", host_text);
    else snprintf(server_text, sizeof server_text, "https://%s:%u", host_text, server_port);
    server_bonjour = false;
    server_da = true;
    server_erreicht = false;
    fehler_in_folge = 0;
    zeile("Fallenserver im Internet: %s", server_text);
    return;
  }
  IPAddress ip;
  uint16_t port = 0;
  bool ok;
  if (server_name[0]) {
    ok = namenAufloesen(server_name, ip);
    port = server_port_fest;
    if (!ok && !suche_gemeldet) zeile("Fallenserver: Name \"%s\" nicht gefunden", server_name);
  } else {
    if (!suche_gemeldet && millis() - suche_seit < 1000)
      zeile("Suche den Fallenserver per Bonjour (%s._tcp) ...", DIENST);
    ok = bonjourSuchen(ip, port);
  }
  if (!ok) {
    if (!suche_gemeldet && millis() - suche_seit > 30000) {
      suche_gemeldet = true;
      zeile("Noch kein Fallenserver gefunden. Läuft python3 server/fallenserver.py auf dem Mac im selben WLAN? "
            "Sonst mit „server <IP des Macs>“ fest eintragen.");
    }
    return;
  }
  server_ip = ip;
  server_port = port;
  server_bonjour = !server_name[0];
  server_da = true;
  server_erreicht = false;
  fehler_in_folge = 0;
  snprintf(host_text, sizeof host_text, "%s", ip.toString().c_str());
  snprintf(server_text, sizeof server_text, "%s:%u", host_text, port);
  zeile("Fallenserver %s: %s", server_bonjour ? "gefunden" : "eingetragen", server_text);
}

// ---------------------------------------------------------------------------------------------
// Welcher Weg zum Server? Ist er auf dem Mac, immer das WLAN. Ist er im Internet, nimmt die Falle das
// Handynetz, sobald src/notweg.cpp auf den Ersatzweg umgeschaltet hat und das Modem im Netz ist. Besteht dabei
// ein WLAN, versucht sie es alle 5 min darüber. Antwortet der Server, geht das Modem aus (notweg).

static bool wlanTaugt() {
  return WiFi.status() == WL_CONNECTED && !(server_tls && wlan_fehler >= WLAN_FEHLER_MAX);
}

// false: Zurzeit gibt es keinen Weg
static bool wegWaehlen() {
  const bool wlan = WiFi.status() == WL_CONNECTED;
  strecke::Weg w = strecke::Weg::WLAN;
  if (server_tls && notweg::lte()) {
    if (!wlan) {
      probe = false;
    } else if (!probe && ueberLte() && !probe_pause.laeuft()) {
      probe = true;
      wlan_pause.setzen(0);
    }
    if (!probe) w = strecke::Weg::LTE;
  } else {
    probe = false;
  }
  if (w != strecke::weg()) {
    if (w == strecke::Weg::LTE && !probe_pause.laeuft()) probe_pause.setzen(PROBE_MS);
    strecke::weg_setzen(w);
    server_erreicht = false;
  }
  return w == strecke::Weg::LTE || wlan;
}

static bool wegPause() { return ueberLte() ? lte_pause.laeuft() : wlan_pause.laeuft(); }

// ---------------------------------------------------------------------------------------------
// HTTP über eine Keep-Alive-Verbindung (strecke)

static char kopf[400];
static char koerper[1024];
static Antwort antwort;
static const char *letzter_fehler = "";
enum { FEHLER_VERBINDUNG = -1, FEHLER_ANTWORT = -2, FEHLER_ZEIT = -3, ABGEBROCHEN = -4 };

// Konsole, Taster, Chipleser und LED: läuft auch, während die Falle auf den Server wartet
static void nebenbei() {
  konsoleLesen();
  tasterPruefen();
  leserPruefen();
  ledZeigen();
}

static int lesen(uint32_t warten_ms, bool darf_abbrechen) {
  uint8_t stueck[512];
  const uint32_t start = millis();
  for (;;) {
    const int n = strecke::lesen(stueck, sizeof stueck);
    if (n > 0) {
      const Antwort::Zustand z = antwort.futtern(stueck, (size_t)n);
      if (z == Antwort::FERTIG) return 0;
      if (z == Antwort::FEHLER) {
        letzter_fehler = antwort.fehler();
        return FEHLER_ANTWORT;
      }
      continue;
    }
    if (n < 0) {
      if (antwort.geschlossen() == Antwort::FERTIG) return 0;
      letzter_fehler = antwort.fehler();
      return FEHLER_ANTWORT;
    }
    if (millis() - start > warten_ms) {
      letzter_fehler = "Server antwortet nicht";
      return FEHLER_ZEIT;
    }
    nebenbei();
    if (ueberLte()) notweg::takt(wlanTaugt());  // SMS gehen auch während der langen Abfrage hinaus
    if (darf_abbrechen && (abbrechen || chipFaellig())) return ABGEBROCHEN;
    delay(2);
  }
}

static int sendenRoh(const char *pfad, const char *typ, const void *daten, size_t len, uint32_t warten_ms,
                     bool darf_abbrechen, char *ziel, size_t ziel_max) {
  if (ueberLte() && warten_ms < ANTWORT_LTE_MS) warten_ms = ANTWORT_LTE_MS;
  const uint16_t port = server_tls && server_port == 443 ? 0 : server_port;
  for (int versuch = 0; versuch < 2; versuch++) {
    const bool neu = !strecke::offen();
    if (neu &&
        !(server_tls ? strecke::verbinden_tls(host_text, server_port) : strecke::verbinden(server_ip, server_port))) {
      letzter_fehler = strecke::fehler();
      return FEHLER_VERBINDUNG;
    }
    const size_t k = kopf_bauen(kopf, sizeof kopf, pfad, host_text, port, token, typ, len, FIRMWARE);
    antwort.beginnen(ziel, ziel_max);
    int r = FEHLER_ANTWORT;
    letzter_fehler = "Senden abgebrochen";
    if (k && strecke::schreiben((const uint8_t *)kopf, k) &&
        (len == 0 || strecke::schreiben((const uint8_t *)daten, len)))
      r = lesen(warten_ms, darf_abbrechen);
    if (r == 0) {
      if (antwort.schliessen()) strecke::zu();
      return antwort.status();
    }
    strecke::zu();
    if (r == ABGEBROCHEN || r == FEHLER_ZEIT) return r;
    // Eine alte Keep-Alive-Verbindung, die der Server schon geschlossen hatte: einmal neu verbinden
    if (neu || antwort.angefangen()) break;
  }
  return FEHLER_ANTWORT;
}

// Schickt einen POST und liest die Antwort (Körper in koerper oder ziel). Rückgabe: HTTP-Status oder Fehler < 0.
// Merkt sich das Ende, damit das Livebild nur Bilder nimmt, die danach aufgenommen wurden.
static int senden(const char *pfad, const char *typ, const void *daten, size_t len, uint32_t warten_ms,
                  bool darf_abbrechen = false, char *ziel = koerper, size_t ziel_max = sizeof koerper) {
  const int st = sendenRoh(pfad, typ, daten, len, warten_ms, darf_abbrechen, ziel, ziel_max);
  funk_ruhig_ab = esp_timer_get_time();
  if (st == 200 && token[0]) {  // ungekoppelt nimmt er keinen Fang an
    if (ueberLte()) notweg::server_ueber_lte();
    else notweg::server_antwortet();
  }
  if (st > 0 && fernupdate::probelauf()) {  // der Server antwortet dieser Firmware, sie darf bleiben
    fernupdate::bestaetigen();
    zeile("Update: Der Server antwortet, Firmware %s bleibt", FW_VERSION);
  }
  return st;
}

// true bei 200. Sonst Meldung, bei 401 neu koppeln, bei wiederholten Fehlern Pause.
static bool antwortPruefen(int st, const char *was) {
  if (st == 200) {
    fehler_in_folge = 0;
    if (ueberLte()) {
      lte_pause.setzen(0);
    } else {
      wlan_fehler = 0;
      if (probe) probe_pause.setzen(PROBE_MS);
      probe = false;
    }
    if (!server_erreicht) {
      server_erreicht = true;
      if (server_tls)
        zeile("Mit dem Fallenserver verbunden (%s über %s, %s)", server_text, strecke::name(strecke::weg()),
              strecke::aufbau());
      else
        zeile("Mit dem Fallenserver verbunden (%s)", server_text);
    }
    return true;
  }
  if (st == ABGEBROCHEN) return false;
  if (st == 401) {
    zeile("%s: Der Server kennt die Falle nicht (mehr), neu koppeln", was);
    tokenLoeschen();
    return false;
  }
  fehler_in_folge++;
  server_erreicht = false;
  if (st < 0) zeile("%s: %s (%s)", was, letzter_fehler, server_text);
  else zeile("%s: Server antwortet %d: %.80s", was, st, koerper);
  if (ueberLte()) {  // jeder Aufbau kostet Datenvolumen
    lte_pause.setzen(!lte_pause.dauer                          ? LTE_PAUSE_MS
                     : lte_pause.dauer < LTE_PAUSE_MAX_MS / 2 ? lte_pause.dauer * 2
                                                              : LTE_PAUSE_MAX_MS);
    return false;
  }
  if (st < 0 || st >= 500) wlan_fehler++;
  if (probe) {
    probe = false;
    probe_pause.setzen(PROBE_MS);
  }
  wlan_pause.setzen(2000UL * (fehler_in_folge < 5 ? fehler_in_folge : 5));
  if (fehler_in_folge >= 3 && server_bonjour) {
    zeile("Suche den Fallenserver neu (Adresse geändert?)");
    serverVergessen();
  }
  return false;
}

// ---------------------------------------------------------------------------------------------
// Protokoll

static void koppelnSchritt() {
  koppeln_ms = millis();
  if (!anfrage_nr[0]) snprintf(anfrage_nr, sizeof anfrage_nr, "%08lx%08lx", (unsigned long)esp_random(),
                               (unsigned long)esp_random());
  char k[200];
  const int l = snprintf(k, sizeof k, "id=%s\nname=%s\nanfrage=%s\nfirmware=%s\n", falle_id, falle_name, anfrage_nr,
                         FIRMWARE);
  const int st = senden("/falle/anmelden", "text/plain", k, (size_t)l, ANTWORT_MS);
  if (!antwortPruefen(st, "Kopplung")) return;
  char zustand[16] = "";
  kv_wert(koerper, antwort.koerper_len(), "zustand", zustand, sizeof zustand);
  char t[65] = "";
  if (!strcmp(zustand, "gekoppelt") && kv_wert(koerper, antwort.koerper_len(), "token", t, sizeof t) && t[0]) {
    snprintf(token, sizeof token, "%s", t);
    merken("token", token);
    anfrage_nr[0] = '\0';
    zeile("Gekoppelt. Die Falle wartet jetzt auf Befehle aus der Web-App.");
    return;
  }
  if (strcmp(zustand, kopplung_zuletzt) != 0) {
    snprintf(kopplung_zuletzt, sizeof kopplung_zuletzt, "%s", zustand);
    if (!strcmp(zustand, "wartet"))
      zeile("Kopplung angefragt: In der Web-App bei „%s (%s)“ auf „Zulassen“ tippen.", falle_name, falle_id);
    else if (!strcmp(zustand, "abgelehnt"))
      zeile("Kopplung in der Web-App abgelehnt. Neue Anfrage mit „koppeln“.");
    else if (!strcmp(zustand, "geschlossen"))
      zeile("Der Server nimmt gerade keine neue Falle an: In der Web-App auf „Neue Falle hinzufügen“ tippen.");
    else if (!strcmp(zustand, "voll"))
      zeile("Kopplung: zu viele offene Anfragen am Server, versuche es weiter");
    else
      zeile("Kopplung: unerwartete Antwort „%s“", zustand);
  }
  if (!strcmp(zustand, "abgelehnt")) koppeln_pause = true;
}

static void quittung(long nr, const char *ergebnis, const char *text) {
  char k[200];
  const int l = snprintf(k, sizeof k, "nr=%ld\nergebnis=%s\ntext=%s\n", nr, ergebnis, text);
  antwortPruefen(senden("/falle/quittung", "text/plain", k, (size_t)l, ANTWORT_MS), "Quittung");
}

static void ereignisNeu(const char *art, const char *text) {
  ereignisse.neu(art, text, millis());
  if (!strcmp(art, "fang")) lte_pause.setzen(0);  // gleich versuchen, auch nach Fehlern
  if (!token[0] || !server_da) zeile("Ereignis „%s“ gemerkt, geht hinaus, sobald der Server erreichbar ist", art);
  abfrageAbbrechen();
}

// Das älteste Ereignis schicken, das der Server noch nicht hat. Es bleibt gemerkt, bis er es bestätigt.
static void ereignisSenden() {
  const smsweg::Ereignis *f = ereignisse.offen_server();
  if (!f) return;
  const smsweg::Ereignis e = *f;  // Kopie: während der Anfrage kommt vielleicht ein weiteres
  char k[200];
  const uint32_t t0 = millis();
  const int l = snprintf(k, sizeof k, "art=%s\ntext=%s\nalter_ms=%lu\n", e.art, e.text, (unsigned long)(t0 - e.ms));
  const int st = senden("/falle/ereignis", "text/plain", k, (size_t)l, ANTWORT_MS);
  if (st == 400) {  // wiederholen hilft nicht
    zeile("Ereignis „%s“ vom Server abgelehnt: %.80s", e.art, koerper);
    ereignisse.server_hat(e.nr);
    return;
  }
  if (!antwortPruefen(st, "Ereignis")) return;
  // Über das Handynetz geht ein Fang zusätzlich per SMS hinaus: Die Web-App klingelt nicht
  ereignisse.server_hat(e.nr, ueberLte() && !strcmp(e.art, "fang") && notweg::sms_geht());
  zeile("Ereignis „%s“ gemeldet (%lu ms)", e.art, (unsigned long)(millis() - t0));
}

// Die älteste noch nicht gemeldete Chipsichtung schicken. start und sichtung machen sie eindeutig: Geht
// die Antwort verloren, trägt der Server sie beim nächsten Versuch nicht doppelt ein.
static void chipSenden() {
  const sichtungen::Sichtung *f = chips.faellig(millis());
  if (!f) return;
  const sichtungen::Sichtung s = *f;  // Kopie: während der Anfrage kommen vielleicht weitere Lesungen
  const uint32_t jetzt = millis();
  char k[240];
  const int l = snprintf(k, sizeof k,
                         "nummer=%s\ntier=%d\ntest=%d\nlesungen=%lu\nerste_ms=%lu\nletzte_ms=%lu\nstart=%08lx\n"
                         "sichtung=%lu\nleser=%s\n",
                         s.nummer, s.tier, s.test, (unsigned long)s.lesungen, (unsigned long)(jetzt - s.erste_ms),
                         (unsigned long)(jetzt - s.letzte_ms), (unsigned long)start_nr, (unsigned long)s.nr,
                         s.test ? "Konsole" : leser::NAME);
  const int st = senden("/falle/chip", "text/plain", k, (size_t)l, ANTWORT_MS);
  if (st == 404) {
    strecke::zu();  // ein alter Server hat den Körper nicht gelesen, Verbindung nicht weiter benutzen
    chip_pause = true;
    chip_pause_bis = millis() + CHIP_PAUSE_MS;
    zeile("Chip %s nicht gemeldet: Der Fallenserver ist zu alt. fallenserver.py beenden und neu starten, die Falle "
          "versucht es jede Minute wieder.", s.nummer);
    return;
  }
  if (st == 400) {  // wiederholen hilft nicht
    zeile("Chip %s vom Server abgelehnt: %.80s", s.nummer, koerper);
    chips.angenommen(s.nr, s.lesungen, millis());
    return;
  }
  if (!antwortPruefen(st, "Chip")) return;
  chips.angenommen(s.nr, s.lesungen, millis());
  if (!s.gemeldet) zeile("Chip %s gemeldet (%lu ms)", s.nummer, (unsigned long)(millis() - jetzt));
}

static size_t statusText(char *p, size_t n) {
  const int l = snprintf(p, n,
                         "netz=%s\nrssi=%d\nlaufzeit=%lu\nfrei=%u kB\nkamera=%s\nfirmware=%s\ngeraet=%s\n"
                         "version=%s\nupdates=%s\nleser=%s%s\n",
                         ueberLte() ? "LTE" : "WLAN", ueberLte() ? notweg::rssi() : WiFi.RSSI(),
                         (unsigned long)(millis() / 1000), ESP.getFreeHeap() / 1024,
                         kamera::sensor_kurz(), FIRMWARE, FW_GERAET, FW_VERSION, fernupdate::moeglich() ? "ja" : "nein",
                         leser::NAME, leser::zustand().bytes ? "" : " (noch keine Daten)");
  return l > 0 && (size_t)l < n ? (size_t)l : 0;
}

static void ausloesenSimuliert(long nr) {
  zeile("AUSLÖSEN (Test): Hier hängt kein Hubmagnet, die Falle meldet nur. Die echte Firmware prüft vorher die "
        "Türschranke T.");
  for (int i = 0; i < 3; i++) {
    led(30, 0, 0);
    delay(250);
    led(0, 0, 0);
    delay(250);
  }
  quittung(nr, "simuliert", "kein Hubmagnet angeschlossen");
}

// Bild aufnehmen und hochladen. Rückgabe: HTTP-Status oder Fehler < 0; *bytes, Zeiten in ms.
static int bildSenden(const char *art, size_t *bytes, uint32_t *holen, uint32_t *umwandeln, uint32_t *hoch,
                      int *verworfen = nullptr) {
  const uint8_t *d;
  size_t len;
  if (!kamera::jpeg(&d, &len, holen, umwandeln, ruhig ? funk_ruhig_ab : 0, verworfen)) {
    letzter_fehler = "kein Bild von der Kamera";
    return FEHLER_ANTWORT;
  }
  char pfad[40];
  snprintf(pfad, sizeof pfad, "/falle/bild?art=%s", art);
  const uint32_t t0 = millis();
  const int st = senden(pfad, "image/jpeg", d, len, ANTWORT_MS);
  *hoch = millis() - t0;
  *bytes = len;
  return st;
}

static const char *groesse(bool vga) { return vga ? "640 × 480" : "320 × 240"; }

static void foto(long nr, bool vga) {
  if (!kamera::starten(vga)) {
    zeile("Kamera: %s", kamera::sensor());
    quittung(nr, "fehler", kamera::sensor());
    return;
  }
  size_t bytes = 0;
  uint32_t h = 0, u = 0, s = 0;
  const int st = bildSenden("foto", &bytes, &h, &u, &s);
  if (st != 200) {
    antwortPruefen(st, "Foto");
    if (st != 401) quittung(nr, "fehler", letzter_fehler);
    return;
  }
  Befehl n;
  if (befehl_lesen(koerper, antwort.koerper_len(), n) && n.art != Art::KEINER) {
    naechster = n;
    naechster_da = true;
  }
  char kb[12], t[64];
  zeile("Foto %s: %s kB, holen %lu ms, JPEG %lu ms, hochladen %lu ms", groesse(vga),
        komma(kb, sizeof kb, bytes / 1000.0f), (unsigned long)h, (unsigned long)u, (unsigned long)s);
  snprintf(t, sizeof t, "%s, %s kB", groesse(vga), kb);
  quittung(nr, "ok", t);
}

static void live(const Befehl &b) {
  if (!kamera::starten(b.vga)) {
    zeile("Kamera: %s", kamera::sensor());
    quittung(b.nr, "fehler", kamera::sensor());
    return;
  }
  live_an = true;
  ledZeigen();
  long dauer = b.dauer > 0 ? (b.dauer < LIVE_MAX_S ? b.dauer : LIVE_MAX_S) : 60;
  uint32_t ende = millis() + (uint32_t)(dauer + 5) * 1000;  // eigene Grenze, falls der Server schweigt
  long quittieren = b.nr;
  zeile("Livebild %s für höchstens %ld s, %s%s", groesse(kamera::vga()), dauer,
        ruhig ? "ruhig (nur Bilder, die nach dem Senden aufgenommen wurden)" : "ruhig aus (jedes Bild)",
        kamera::testbild() != kamera::Muster::AUS ? ", Testbild" : "");

  const uint32_t start = millis();
  uint32_t zwischen = start;
  unsigned long bilder = 0, bytes_summe = 0, holen_summe = 0, jpeg_summe = 0, hoch_summe = 0, hoch_max = 0;
  unsigned long z_bilder = 0, z_bytes = 0;
  int verworfen = 0;
  const char *grund = "Zeit abgelaufen";

  while ((int32_t)(millis() - ende) < 0) {
    konsoleLesen();
    tasterPruefen();
    leserPruefen();
    if (ereignisse.offen_server()) ereignisSenden();
    if (token[0] && chipFaellig()) chipSenden();
    if (!token[0]) {
      grund = "nicht mehr gekoppelt";
      break;
    }
    size_t bytes = 0;
    uint32_t h = 0, u = 0, s = 0;
    const int st = bildSenden("live", &bytes, &h, &u, &s, &verworfen);
    if (st != 200) {
      antwortPruefen(st, "Livebild");
      if (quittieren && st != 401) quittung(quittieren, "fehler", letzter_fehler);
      grund = "Fehler";
      break;
    }
    bilder++;
    bytes_summe += bytes;
    holen_summe += h;
    jpeg_summe += u;
    hoch_summe += s;
    if (s > hoch_max) hoch_max = s;
    z_bilder++;
    z_bytes += bytes;

    // Antwort auswerten, bevor eine Quittung den Puffer überschreibt
    const bool weiter = kv_zahl(koerper, antwort.koerper_len(), "weiter", 0) == 1;
    Befehl n;
    befehl_lesen(koerper, antwort.koerper_len(), n);

    if (quittieren) {
      char kb[12], t[64];
      snprintf(t, sizeof t, "%s, erstes Bild %s kB%s", groesse(kamera::vga()), komma(kb, sizeof kb, bytes / 1000.0f),
               ruhig ? ", ruhig" : "");
      quittung(quittieren, "ok", t);
      quittieren = 0;
    }
    if (n.art == Art::LIVE) {  // andere Größe oder verlängert
      if (n.vga != kamera::vga() && !kamera::starten(n.vga)) {
        quittung(n.nr, "fehler", kamera::sensor());
        grund = "Kamera";
        break;
      }
      dauer = n.dauer > 0 ? (n.dauer < LIVE_MAX_S ? n.dauer : LIVE_MAX_S) : 60;
      ende = millis() + (uint32_t)(dauer + 5) * 1000;
      quittieren = n.nr;
      zeile("Livebild jetzt %s", groesse(kamera::vga()));
    } else if (n.art == Art::STOPP) {
      grund = "gestoppt";
      break;
    } else if (n.art == Art::UPDATE) {  // erst das Livebild beenden, loop() macht weiter
      naechster = n;
      naechster_da = true;
      grund = "Update";
      break;
    } else if (n.art == Art::PING) {
      quittung(n.nr, "ok", "");
    } else if (n.art == Art::AUSLOESEN) {
      ausloesenSimuliert(n.nr);
    } else if (n.art == Art::FOTO) {
      foto(n.nr, kamera::vga());  // in der Größe des Livebilds
    } else if (n.art != Art::KEINER) {
      quittung(n.nr, "unbekannt", n.name);
    }
    if (!weiter) {
      grund = "Server sagt Ende";
      break;
    }
    if (millis() - zwischen >= 5000) {
      const float sek = (millis() - zwischen) / 1000.0f;
      zeile("  %lu Bilder, %.2f Bilder/s, %.1f kB je Bild, %.1f kB/s", (unsigned long)bilder, z_bilder / sek,
            z_bytes / 1000.0f / z_bilder, z_bytes / 1000.0f / sek);
      zwischen = millis();
      z_bilder = z_bytes = 0;
    }
  }
  live_an = false;
  const float sek = (millis() - start) / 1000.0f;
  if (bilder) {
    zeile("Livebild beendet (%s): %lu Bilder in %.1f s = %.2f Bilder/s, %.1f kB je Bild, %.1f kB/s", grund, bilder,
          sek, bilder / sek, bytes_summe / 1000.0f / bilder, bytes_summe / 1000.0f / sek);
    zeile("  je Bild: holen %lu ms, JPEG %lu ms, hochladen %lu ms (längstes %lu ms)", holen_summe / bilder,
          jpeg_summe / bilder, hoch_summe / bilder, hoch_max);
    if (ruhig) zeile("  verworfen: %d Bilder (Aufnahme lief während des Sendens)", verworfen);
  } else {
    zeile("Livebild beendet (%s), kein Bild gesendet", grund);
  }
}

// ---------------------------------------------------------------------------------------------
// Update über den Server: Die Falle holt das freigegebene Paket in Teilen (/falle/firmware). Geht einer
// verloren, holt sie nur diesen noch einmal. Prüfen und Schreiben in src/fernupdate.cpp.

static void updateZeigen() {
  zeile("Firmware %s (%s) in %s%s. Updates über den Server: %s%s%s", FIRMWARE, FW_GERAET, fernupdate::platz(),
        fernupdate::probelauf() ? ", noch auf Probe" : "", fernupdate::moeglich() ? "ja" : "nein (",
        fernupdate::grund(), fernupdate::moeglich() ? "" : ")");
}

// Darf die Falle jetzt neu starten? Im Test steht dem nur ein laufendes Livebild im Weg, das endet vorher.
// Die Fallen-Firmware muss hier ablehnen, solange die Falle scharf ist, eine Tür gespannt ist, ein Tier
// darin sitzt oder der Akku schwach ist: Während des Neustarts liest und meldet sie nichts.
static const char *updateHindernis() {
  if (!fernupdate::moeglich()) return fernupdate::grund();
  if (ueberLte()) return "Updates gehen nur über WLAN";
  if (ereignisse.offen_server()) return "erst das Ereignis melden";
  if (!notweg::modem_aus()) return "das Modem fährt noch herunter";  // Strom weg ohne AT+CPOF schadet ihm
  return nullptr;
}

static void pauseMitKonsole(uint32_t ms) {
  for (const uint32_t t0 = millis(); millis() - t0 < ms; delay(5)) {
    konsoleLesen();
    leserPruefen();
    wlanPruefen();
    ledZeigen();
  }
}

// Holt das Paket und schreibt es. nullptr = fertig geprüft, sonst der Grund.
static const char *updateHolen(const char *version, char *puffer) {
  size_t ab = 0, gesamt = 0, gemeldet = 0;
  int versuche = 0;
  while (!gesamt || ab < gesamt) {
    // Das erste Stück ist nur für den Kopf, danach geht es genau beim Beginn der Firmware weiter
    const size_t rest = gesamt ? gesamt - ab : firmwarepaket::KOPF_MAX + 1;
    const size_t soll = rest < TEIL ? rest : TEIL;
    char k[80];
    const int l = snprintf(k, sizeof k, "version=%s\nab=%u\nlaenge=%u\n", version, (unsigned)ab, (unsigned)soll);
    const int st = senden("/falle/firmware", "text/plain", k, (size_t)l, ANTWORT_MS, false, puffer, TEIL + 1);
    if (st == 200 && (gesamt ? antwort.koerper_len() == soll : antwort.koerper_len() > 0) && !antwort.ueberlauf()) {
      versuche = 0;
      if (!gesamt) {
        if (const char *f = fernupdate::beginnen(puffer, antwort.koerper_len(), version, &ab, &gesamt)) return f;
        zeile("Update: Signatur stimmt, lade %u kB", (unsigned)((gesamt - ab) / 1000));
        continue;
      }
      if (const char *f = fernupdate::schreiben(puffer, soll)) return f;
      ab += soll;
      if (ab - gemeldet >= gesamt / 10 || ab == gesamt) {
        gemeldet = ab;
        zeile("  %u %%", (unsigned)((uint64_t)ab * 100 / gesamt));
      }
      continue;
    }
    if (st == 409) return "vom Server abgebrochen";
    if (st == 401) {
      antwortPruefen(st, "Update");
      return "nicht mehr gekoppelt";
    }
    if (st == 400 || st == 404) return "der Server kennt das Paket nicht";
    if (++versuche >= TEIL_VERSUCHE) return "Verbindung zum Server verloren";
    zeile("Update: Stück ab %u fehlt (%s), noch einmal", (unsigned)ab, st < 0 ? letzter_fehler : "unvollständig");
    pauseMitKonsole(2000);
  }
  return fernupdate::abschliessen();
}

static void updateLaden(const Befehl &b) {
  if (const char *grund = updateHindernis()) {
    zeile("Update auf %s abgelehnt: %s", b.version, grund);
    quittung(b.nr, "fehler", grund);
    return;
  }
  // Interner Speicher, kein PSRAM: Während der Flash beschrieben wird, ist das PSRAM nicht erreichbar
  char *puffer = (char *)heap_caps_malloc(TEIL + 1, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!puffer) {
    quittung(b.nr, "fehler", "zu wenig Arbeitsspeicher");
    return;
  }
  zeile("Update auf %s: hole das Paket", b.version);
  const uint32_t t0 = millis();
  kamera::anhalten();
  update_an = true;
  const char *f = updateHolen(b.version, puffer);
  update_an = false;
  free(puffer);
  if (f) {
    fernupdate::abbrechen();
    zeile("Update abgebrochen: %s. Firmware %s läuft weiter.", f, FW_VERSION);
    if (token[0]) quittung(b.nr, "fehler", f);
    return;
  }
  char dauer[16], text[64];
  snprintf(text, sizeof text, "geladen in %s s", komma(dauer, sizeof dauer, (millis() - t0) / 1000.0f));
  zeile("Update %s, geprüft. Starte neu mit %s.", text, b.version);
  for (size_t i = 0; i < sichtungen::PLAETZE && chips.offen(); i++) chipSenden();  // gehen beim Neustart verloren
  quittung(b.nr, "ok", text);
  strecke::zu();
  delay(300);
  ESP.restart();
}

// Nach dem Neustart: Läuft die neue Firmware, oder ist die Falle zur alten zurückgekehrt?
static void updateMelden() {
  const fernupdate::Meldung m = fernupdate::meldung();
  char k[120];
  const int l = snprintf(k, sizeof k, "version=%s\nergebnis=%s\ntext=%s\n", m.version, m.ok ? "ok" : "zurueck", m.text);
  const int st = senden("/falle/update", "text/plain", k, (size_t)l, ANTWORT_MS);
  if (st != 400 && st != 404 && !antwortPruefen(st, "Update")) return;  // sonst: wiederholen hilft nicht
  if (st == 404) strecke::zu();  // Körper nicht gelesen
  fernupdate::gemeldet();
  if (m.ok) zeile("Update auf %s fertig", m.version);
  else zeile("Update auf %s gescheitert (%s), Firmware %s läuft wieder", m.version, m.text, FW_VERSION);
}

static void ausfuehren(const Befehl &b) {
  zeile("Befehl %s (Nr. %ld)", b.name, b.nr);
  switch (b.art) {
    case Art::LIVE: return live(b);
    case Art::FOTO: return foto(b.nr, b.vga);
    case Art::PING: return quittung(b.nr, "ok", "");
    case Art::AUSLOESEN: return ausloesenSimuliert(b.nr);
    case Art::UPDATE: return updateLaden(b);
    case Art::KEINER:
    case Art::STOPP: return;
    default: return quittung(b.nr, "unbekannt", b.name);
  }
}

static void warten() {
  char s[320];
  const size_t l = statusText(s, sizeof s);
  abbrechen = false;
  const int st = senden("/falle/warten", "text/plain", s, l, WARTEN_MS, true);
  if (!antwortPruefen(st, "Warten")) return;
  Befehl b;
  if (befehl_lesen(koerper, antwort.koerper_len(), b) && b.art != Art::KEINER) ausfuehren(b);
}

static void kameraTest(bool vga) {
  if (!kamera::starten(vga)) {
    zeile("Kamera: %s", kamera::sensor());
    return;
  }
  const uint8_t *d;
  size_t len;
  uint32_t h, u;
  if (!kamera::jpeg(&d, &len, &h, &u)) {
    zeile("Kamera: kein Bild");
    return;
  }
  zeile("Kamera %s, %s: %.1f kB JPEG, holen %lu ms, umwandeln %lu ms", kamera::sensor(), groesse(vga), len / 1000.0f,
        (unsigned long)h, (unsigned long)u);
}

// Aufgaben aus Konsole und Taster, außerhalb jeder Anfrage
static const char *musterText(kamera::Muster m) {
  switch (m) {
    case kamera::Muster::BALKEN:
      return "Farbbalken (prüft D5–D7, D3–D4 und D0–D2 nur gemeinsam)";
    case kamera::Muster::VERLAUF:
      return "Farbbalken mit Verlauf ins Grau (alle Datenleitungen wechseln)";
    default:
      return "aus (Kamerabild)";
  }
}

// Konsole „leitungen“: 5 Bilder auswerten (kamera::leitungen_pruefen). Sinnvoll mit dem Testbild
// Verlauf: Darin sind die Spalten glatt, Wechsel zur Zeile darüber sind selten.
static void leitungenPruefen() {
  if (!kamera::bereit()) {
    zeile("Kamera nicht bereit");
    return;
  }
  if (kamera::testbild() != kamera::Muster::VERLAUF)
    zeile("Hinweis: aussagekräftig nur mit \"testbild verlauf\" (Kamerabild hat echte Kanten und Rauschen)");
  static const int PIN[8] = {PIN_D0, PIN_D1, PIN_D2, PIN_D3, PIN_D4, PIN_D5, PIN_D6, PIN_D7};
  kamera::Pruefung p, summe = {};
  char t[24], u[24];
  char spr[96] = "";
  int n = 0;
  for (int i = 0; i < 5; i++) {
    if (!kamera::leitungen_pruefen(&p)) continue;
    for (int d = 0; d < 8; d++)
      for (int k = 0; k < 2; k++) summe.wechsel[d][k] += p.wechsel[d][k];
    summe.breite = p.breite;
    summe.hoehe = p.hoehe;
    snprintf(spr + strlen(spr), sizeof spr - strlen(spr), "%s%s", n ? " / " : "", komma(t, sizeof t, p.spruenge, 2));
    n++;
  }
  if (!n) {
    zeile("Kein Bild bekommen");
    return;
  }
  zeile("Leitungen an %d Bildern %d × %d: Sprünge zur Zeile darüber %s %% der Pixel", n, summe.breite, summe.hoehe,
        spr);
  zeile("  Leitung  GPIO  Wechsel zur Zeile darüber: Byte 1 (R, G oben)  Byte 2 (G unten, B)");
  // Grenzen aus einer Nachbildung am Mac (14.12.2026): Ein sauberer Verlauf 640 × 480 wechselt je
  // Leitung höchstens ca. 7 %, eine Leitung, die in jedem vierten Byte kippt, ca. 38 %; Sprünge sauber
  // 0 %, mit loser Leitung, die ihren Nachbarn annimmt, ca. 1 % (dabei fällt keine Leitung auf).
  bool auffaellig = false;
  for (int d = 7; d >= 0; d--) {
    const float a = summe.wechsel[d][0] / n, b = summe.wechsel[d][1] / n;
    const bool auff = a > 15.0f || b > 15.0f;
    auffaellig |= auff;
    zeile("  D%d       %2d    %8s %%  %8s %%%s", d, PIN[d], komma(t, sizeof t, a, 2), komma(u, sizeof u, b, 2),
          auff ? "   <- auffällig" : "");
  }
  if (auffaellig)
    zeile("Eine Leitung wechselt viel zu oft: Kabel dieser Leitung prüfen (Kontakt, Länge, neben XCLK?).");
  else
    zeile("Mit dem Verlauf: Sprünge über ca. 0,5 %% heißen Übertragungsfehler, auch wenn keine Leitung auffällt "
          "(eine lose Leitung, die den Nachbarn annimmt). Dann zeigt der Verlauf Stufen oder falsche Farben.");
}

static void serverWechseln() {
  const Adresse a = server_wunsch;
  strecke::zu();
  // Der Schlüssel für einen Server im Internet darf nie unverschlüsselt an einen anderen gehen
  const bool derselbe = server_tls == a.tls && server_port_fest == a.port && !strcasecmp(server_name, a.host);
  if (token[0] && (server_tls || a.tls) && !derselbe) {
    tokenLoeschen();
    zeile("Anderer Fallenserver: Schlüssel vergessen, dort neu koppeln");
  }
  snprintf(server_name, sizeof server_name, "%s", a.host);
  server_port_fest = a.host[0] ? a.port : STANDARD_PORT;
  server_tls = a.tls;
  merken("server", server_name);
  nvs.putUShort("port", server_port_fest);
  nvs.putBool("tls", server_tls);
  koppeln_pause = false;
  kopplung_zuletzt[0] = '\0';
  wlan_fehler = 0;
  lte_pause.setzen(0);
  wlan_pause.setzen(0);
  serverVergessen();
  if (!server_name[0]) zeile("Suche den Fallenserver wieder per Bonjour");
  else zeile("Fallenserver fest eingetragen: %s%s:%u", server_tls ? "https://" : "", server_name, server_port_fest);
}

static void aufgaben() {
  if (server_neu) {
    server_neu = false;
    serverWechseln();
  }
  if (wlan_abschalten) {
    wlan_abschalten = false;
    wlanAbschalten();
  }
  if (wlan_neu) {
    wlan_neu = false;
    wlanStreckeZu();
    if (!server_tls) serverVergessen();
    wlanStarten();
  }
  if (wlan_suchen) {
    wlan_suchen = false;
    wlanSuchen();
  }
  if (kamera_test >= 0) {
    const bool vga = kamera_test == 1;
    kamera_test = -1;
    kameraTest(vga);
  }
  if (leitungen_test) {
    leitungen_test = false;
    leitungenPruefen();
  }
}

// ---------------------------------------------------------------------------------------------

// Läuft weiter, während die Falle auf das Modem wartet
static void bedienen() {
  nebenbei();
  wlanPruefen();
}

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  for (uint32_t t0 = millis(); !Serial && millis() - t0 < 3000;) delay(10);
#endif
  // Modem in Ruhe, bis der Ersatzweg es braucht (src/notweg.cpp)
#if PIN_MODEM_PWR >= 0
  digitalWrite(PIN_MODEM_PWR, LOW);  // nicht gedrückt
  pinMode(PIN_MODEM_PWR, OUTPUT);
#endif
#if PIN_MODEM_DTR >= 0
  digitalWrite(PIN_MODEM_DTR, LOW);
  pinMode(PIN_MODEM_DTR, OUTPUT);
#endif
#if PIN_MODEM_EN >= 0
  digitalWrite(PIN_MODEM_EN, LOW);  // 5V_MODEM aus
  pinMode(PIN_MODEM_EN, OUTPUT);
#endif
#if PIN_TASTER >= 0
  pinMode(PIN_TASTER, INPUT_PULLUP);
#endif
  led(0, 0, 0);
  leser::starten();

  uint8_t mac[6] = {};
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  snprintf(falle_id, sizeof falle_id, "falle-%02x%02x%02x", mac[3], mac[4], mac[5]);
  laden();

  Serial.print("\r\n");
  zeile("Verbindungstest %s (docs/15, docs/06 Schritt 29), %s, Falle %s. hilfe zeigt die Befehle.", FW_VERSION,
        PINS_NAME, falle_id);
  fernupdate::starten();
  updateZeigen();
  if (fernupdate::probelauf())
    zeile("Update: Probelauf. Antwortet der Server nicht in %lu min, startet wieder die alte Firmware.",
          (unsigned long)(fernupdate::PROBE_MS / 60000));
#if PIN_XCLK >= 0
  if (!psramFound()) zeile("Kein PSRAM gefunden: Kamera und JPEG brauchen es. Env in platformio.ini prüfen.");
#endif
  if (kamera::starten(false)) zeile("Kamera: %s, 320 × 240", kamera::sensor());
  else zeile("Kamera: %s. Ohne Kamera gehen Ping, Auslösen und Ereignisse trotzdem.", kamera::sensor());

  WiFi.onEvent([](WiFiEvent_t, WiFiEventInfo_t info) { wlan_grund = info.wifi_sta_disconnected.reason; },
               ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  strecke::starten(nebenbei);
  wlanStarten();
  start_nr = esp_random();  // erst mit laufendem Funkteil wirklich zufällig
  notweg::starten(&ereignisse, &chips, falle_name, bedienen);
}

void loop() {
  bedienen();
  aufgaben();
  notweg::internet(server_tls);
  notweg::takt(wlanTaugt());
  if (notweg::testet() || !wegWaehlen()) {
    delay(10);
    return;
  }
  if (!server_da) {
    phase = Phase::SUCHEN;
    if (millis() - gesucht_ms >= SUCHE_MS) serverSuchen();
    delay(10);
    return;
  }
  if (wegPause()) {
    delay(10);
    return;
  }
  if (!token[0]) {
    phase = Phase::KOPPELN;
    const bool zu = !strcmp(kopplung_zuletzt, "geschlossen");
    if (!koppeln_pause && millis() - koppeln_ms >= (zu ? KOPPELN_ZU_MS : KOPPELN_MS)) koppelnSchritt();
    delay(10);
    return;
  }
  phase = Phase::BEREIT;
  if (fernupdate::meldung().offen) return updateMelden();
  if (ereignisse.offen_server()) return ereignisSenden();
  if (chipFaellig()) return chipSenden();
  if (naechster_da) {
    naechster_da = false;
    return ausfuehren(naechster);
  }
  warten();
}
