// Modemtest für die Steuerplatine der Kastenfalle (docs/15, „Modem: LTE-HAT direkt am ESP32“;
// docs/06, Schritt 27).
//
// Der ESP32 reicht die Konsole an die UART des Modems durch (115200 8N1). Eine Zeile mit Enter
// geht als Befehl ans Modem (AT+CSQ), Zeilen mit „!“ sind eigene Befehle (!hilfe). Was das
// Modem schickt, erscheint mit Zeitstempel, einige Antworten mit Erklärung (dBm, Netzstatus).
// Flanken an RI misst ein Interrupt. Bedienung in README.md, Pins in pins.h.
//
// Aus den Unterlagen von SIMCom (A7672X/A7670X Hardware Design V1.03, A76XX AT Command Manual
// V1.09):
//  - PWRKEY: einschalten typ. 50 ms Low, ausschalten mindestens 2,5 s Low. Am HAT zieht ein NPN
//    die Taste, deshalb PWR High = gedrückt. Die UART antwortet ca. 8 s nach dem Einschalten.
//  - Den Strom erst wegnehmen, wenn das Modem mit AT+CPOF (oder PWRKEY) heruntergefahren ist,
//    sonst kann der Flash des Moduls Schaden nehmen.
//  - RI: in Ruhe High, bei einer SMS 120 ms Low, bei anderen Meldungen 60 ms, bei einem Anruf
//    Low bis zum Annehmen oder Auflegen. Einstellbar mit AT+CFGRI (wird nicht gespeichert).
//  - DTR: Nach AT+CSCLK=1 schläft das Modem bei DTR High, sobald es nichts zu tun hat, die UART
//    antwortet dann nicht. DTR Low weckt es. Mit AT+CSCLK=0 ist DTR egal.

#include <Arduino.h>

#include "esp_timer.h"
#include "soc/gpio_reg.h"
#include "soc/soc.h"

#include "pins.h"

#if defined(EXP_ADRESSE)
#include <Wire.h>
#endif

static_assert(PIN_MODEM_RI >= 0 && PIN_MODEM_RI < 32, "RI muss an GPIO 0–31 liegen (GPIO_IN_REG)");

static HardwareSerial &modem = Serial1;

static const uint32_t BAUD_START = 115200;   // Werkseinstellung des A7670
static const uint32_t PWR_EIN_MS = 1000;     // > 50 ms schaltet ein, < 2,5 s schaltet nie aus
static const uint32_t PWR_AUS_MS = 3000;     // mindestens 2,5 s schaltet aus
static const uint32_t START_MAX_MS = 20000;  // so lange nach dem Einschalten auf Antwort warten
static const uint32_t TEIL_MS = 50;          // angefangene Zeile (Prompt „> “) nach 50 ms Ruhe zeigen

static uint32_t modemBaud = BAUD_START;
static uint32_t einschaltZeit = 0;           // für „bereit nach … s“, 0 = unbekannt

// ---------------------------------------------------------------------------------------------
// Ausgabe. Was gerade eingetippt wird, steht in der letzten Zeile. Kommt währenddessen etwas,
// wird die Eingabe mit Leerzeichen überschrieben, die Meldung ausgegeben und die Eingabe wieder
// hingeschrieben (ohne ANSI-Folgen, die der Monitor je nach Filter als Symbole zeigt).

static char eingabe[400];
static size_t eingabeLaenge = 0;

static size_t eingabeSpalten() {
  size_t n = 0;
  for (size_t i = 0; i < eingabeLaenge; i++)
    if ((eingabe[i] & 0xC0) != 0x80) n++;  // UTF-8-Folgebytes zählen nicht
  return n;
}

static void ausgabeVor() {
  if (eingabeLaenge == 0) return;
  Serial.write('\r');
  for (size_t i = eingabeSpalten(); i > 0; i--) Serial.write(' ');
  Serial.write('\r');
}

static void ausgabeNach() {
  if (eingabeLaenge > 0) Serial.write((const uint8_t *)eingabe, eingabeLaenge);
}

// Zeile ohne Zeitstempel (Hilfe, Zusammenfassung)
static void zeile(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void zeile(const char *format, ...) {
  char text[200];
  va_list args;
  va_start(args, format);
  vsnprintf(text, sizeof text, format, args);
  va_end(args);
  ausgabeVor();
  Serial.print(text);
  Serial.print("\r\n");
  ausgabeNach();
}

static void leer() {
  ausgabeVor();
  Serial.print("\r\n");
  ausgabeNach();
}

// Protokollzeile: '>' ans Modem, '<' vom Modem, '!' eigener Befehl, '*' Hinweis der Firmware.
// Steuerzeichen erscheinen als <1A>.
static void protokoll(char art, const char *text, const char *erklaerung = nullptr) {
  ausgabeVor();
  unsigned long ms = millis();
  Serial.printf("[%5lu.%03lu] %c ", ms / 1000, ms % 1000, art);
  for (const uint8_t *p = (const uint8_t *)text; *p; p++) {
    if (*p < 0x20 || *p == 0x7F) Serial.printf("<%02X>", *p);
    else Serial.write(*p);
  }
  if (erklaerung && *erklaerung) {
    Serial.print("   (");
    Serial.print(erklaerung);
    Serial.print(')');
  }
  Serial.print("\r\n");
  ausgabeNach();
}

static void hinweis(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void hinweis(const char *format, ...) {
  char text[240];
  va_list args;
  va_start(args, format);
  vsnprintf(text, sizeof text, format, args);
  va_end(args);
  protokoll('*', text);
}

// ---------------------------------------------------------------------------------------------
// RI: Ein Interrupt merkt sich jede Flanke mit Zeit, loop() meldet sie und misst die Pulse.

struct Flanke {
  int64_t us;
  uint8_t pegel;
};
static const uint32_t FLANKEN = 32;
static volatile Flanke flanken[FLANKEN];
static volatile uint32_t flankenGeschrieben = 0;
static uint32_t flankenGelesen = 0;
static int riPegel = 1;            // zuletzt gemeldet
static int64_t riLowSeit = 0;      // µs, 0 = unbekannt
static uint32_t riPulse = 0;
static uint32_t riLetzterPuls = 0; // ms
static uint32_t riVerpasst = 0;    // Pulse, deren steigende Flanke nicht ankam

static void IRAM_ATTR riFlanke() {
  uint32_t i = flankenGeschrieben;
  flanken[i % FLANKEN].us = esp_timer_get_time();
  flanken[i % FLANKEN].pegel = (REG_READ(GPIO_IN_REG) >> PIN_MODEM_RI) & 1;
  flankenGeschrieben = i + 1;
}

static const char *riDeutung(uint32_t ms) {
  if (ms >= 84 && ms <= 156) return ", so lang wie bei einer SMS (120 ms)";
  if (ms >= 42 && ms <= 78) return ", so lang wie bei einer anderen Meldung (60 ms)";
  if (ms >= 1000) return ", lang: Anruf?";
  return "";
}

// Pulse mit weniger als RI_RUHE_MS Abstand bilden eine Gruppe. Gemeldet wird der erste Puls, die
// übrigen am Ende zusammengefasst: Beim Senden über 2G kamen am Steckbrett (11.12.2026) Hunderte
// kurze Störpulse an RI, gemessen unter 1 bis 83 ms, alle Vielfache von 4,6 ms (Takt der GSM-Rahmen).
// Vermutlich Spitzen von wenigen µs, deren steigende Flanke der Interrupt nicht mitbekam; gemessen
// wurde dann bis zur nächsten Spitze. Deshalb prüft riMelden() den Pegel auch selbst (riVerpasst).
static const uint32_t RI_RUHE_MS = 1000;
struct RiGruppe {
  bool aktiv = false, langGemeldet = false;
  int64_t startUs = 0, letzteUs = 0;
  uint32_t weitere = 0, minMs = 0, maxMs = 0, smsLang = 0, verpasst = 0, endeVerpasst = 0;
};
static RiGruppe riGruppe;

static const char *riMs(uint32_t ms, char *puffer, size_t n) {  // „unter 1“ statt „0“
  if (ms == 0) return "unter 1";
  snprintf(puffer, n, "%lu", (unsigned long)ms);
  return puffer;
}

static void riGruppeEnde() {
  const RiGruppe &g = riGruppe;
  if (g.weitere) {
    char a[12], b[12], spanne[40], smsText[48] = "";
    if (g.weitere == 1)
      snprintf(spanne, sizeof spanne, "%s ms", riMs(g.minMs, a, sizeof a));
    else if (g.minMs == g.maxMs)
      snprintf(spanne, sizeof spanne, "alle %s ms", riMs(g.minMs, a, sizeof a));
    else
      snprintf(spanne, sizeof spanne, "%s bis %s ms", riMs(g.minMs, a, sizeof a), riMs(g.maxMs, b, sizeof b));
    if (g.smsLang) snprintf(smsText, sizeof smsText, ", %lu so lang wie eine SMS-Meldung", (unsigned long)g.smsLang);
    hinweis("RI: danach noch %lu %s in %.1f s, %s Low%s", (unsigned long)g.weitere, g.weitere == 1 ? "Puls" : "Pulse",
            (g.letzteUs - g.startUs) / 1e6, spanne, smsText);
    if (g.endeVerpasst)
      hinweis("    bei %lu kam die steigende Flanke nicht an: Spitzen von wenigen µs", (unsigned long)g.endeVerpasst);
    if (g.weitere >= 3) hinweis("    vermutlich Störungen, während das Modem sendet (docs/15, RI)");
  }
  if (g.verpasst) hinweis("RI: %lu Flanken verpasst (zu viele auf einmal)", (unsigned long)g.verpasst);
  riGruppe = RiGruppe();
}

static void riPulsEnde(int64_t us, bool verpasst) {
  RiGruppe &g = riGruppe;
  uint32_t ms = (uint32_t)((us - riLowSeit) / 1000);
  riPulse++;
  riLetzterPuls = ms;
  if (verpasst) riVerpasst++;
  if (!g.aktiv || riLowSeit == g.startUs || g.langGemeldet) {
    char a[12];
    hinweis("RI wieder High nach %s ms Low%s%s", riMs(ms, a, sizeof a), riDeutung(ms),
            verpasst ? " (steigende Flanke nicht angekommen)" : "");
    g.langGemeldet = false;
  } else {
    if (g.weitere == 0 || ms < g.minMs) g.minMs = ms;
    if (ms > g.maxMs) g.maxMs = ms;
    if (ms >= 84 && ms <= 156) g.smsLang++;
    if (verpasst) g.endeVerpasst++;
    g.weitere++;
  }
  if (g.aktiv) g.letzteUs = us;
}

static void riMelden() {
  while (flankenGelesen != flankenGeschrieben) {
    uint32_t geschrieben = flankenGeschrieben;
    if (geschrieben - flankenGelesen > FLANKEN) {
      uint32_t verpasst = geschrieben - flankenGelesen - FLANKEN;
      if (riGruppe.aktiv)
        riGruppe.verpasst += verpasst;
      else
        hinweis("RI: %lu Flanken verpasst", (unsigned long)verpasst);
      flankenGelesen = geschrieben - FLANKEN;
      riLowSeit = 0;  // Beginn des Pulses verpasst, nicht messen
    }
    uint32_t i = flankenGelesen++ % FLANKEN;
    int64_t us = flanken[i].us;
    int pegel = flanken[i].pegel;
    if (pegel == riPegel) continue;  // doppelt gemeldet
    riPegel = pegel;
    RiGruppe &g = riGruppe;
    if (pegel == 0) {
      riLowSeit = us;
      if (g.aktiv && us - g.letzteUs > (int64_t)RI_RUHE_MS * 1000) riGruppeEnde();
      if (!g.aktiv) {
        g.aktiv = true;
        g.startUs = us;
        hinweis("RI geht auf Low");
      }
      g.letzteUs = us;
    } else if (riLowSeit) {
      riPulsEnde(us, false);
    } else if (!g.aktiv) {
      hinweis("RI geht auf High");
    }
  }
  // Gemeldet ist Low, RI steht aber schon wieder auf High und keine Flanke ist offen: Die steigende
  // Flanke kam nicht an. Der Puls endet jetzt (riMelden() läuft etwa jede Millisekunde).
  if (riPegel == 0 && riLowSeit && digitalRead(PIN_MODEM_RI) == 1) {
    delayMicroseconds(20);  // eine eben gekommene Flanke ist dann gespeichert
    if (flankenGelesen == flankenGeschrieben) {
      riPegel = 1;
      riPulsEnde(esp_timer_get_time(), true);
    }
  }
  RiGruppe &g = riGruppe;
  if (!g.aktiv) return;
  int64_t jetzt = esp_timer_get_time();
  if (riPegel == 1 && jetzt - g.letzteUs > (int64_t)RI_RUHE_MS * 1000) {
    riGruppeEnde();
  } else if (riPegel == 0 && riLowSeit && !g.langGemeldet && jetzt - riLowSeit > 1000000) {
    hinweis("RI seit 1 s Low (Anruf?)");
    g.langGemeldet = true;
  }
}

static void ledSetzen() {
#if PIN_LED_RGB >= 0
  static int gezeigt = -1;  // blau, solange RI Low ist
  int soll = riPegel == 0;
  if (soll != gezeigt) {
    neopixelWrite(PIN_LED_RGB, 0, 0, soll ? 40 : 0);
    gezeigt = soll;
  }
#endif
}

// ---------------------------------------------------------------------------------------------
// Erklärungen zu Antworten des Modems

static char erklaerungText[100];

static const char *csqStufe(int rssi) {
  if (rssi < 10) return "schwach";
  if (rssi < 15) return "mittel";
  if (rssi < 20) return "gut";
  return "sehr gut";
}

static const char *regText(int stat) {
  switch (stat) {
    case 0: return "nicht eingebucht, sucht nicht";
    case 1: return "eingebucht, Heimnetz";
    case 2: return "sucht ein Netz";
    case 3: return "Einbuchen abgelehnt";
    case 4: return "unbekannt, kein Netz?";
    case 5: return "eingebucht, Roaming";
    case 6: return "eingebucht, nur SMS";
    case 7: return "eingebucht, nur SMS, Roaming";
    case 11: return "nur Notrufe";
    default: return "";
  }
}

// <stat> aus „+CREG: …“ (Text nach dem Doppelpunkt). Abfrage: <n>,<stat>[,…],
// Meldung: <stat>[,"lac",…]. Zählt nur die Zahlen am Anfang.
static int regStatus(const char *p) {
  int werte[2];
  int n = 0;
  while (p && n < 2) {
    while (*p == ' ') p++;
    if (!isdigit((unsigned char)*p)) break;
    werte[n++] = atoi(p);
    while (isdigit((unsigned char)*p)) p++;
    if (*p != ',') break;
    p++;
  }
  if (n == 0) return -1;
  return n == 1 ? werte[0] : werte[1];
}

static bool eingebucht(int stat) { return stat == 1 || stat == 5 || stat == 6 || stat == 7; }

static const char *fehlerText(int code, bool sms) {
  if (sms) {
    switch (code) {
      case 310: return "keine SIM";
      case 311: return "SIM will die PIN";
      case 313: return "SIM-Fehler";
      case 314: return "SIM beschäftigt, gleich noch einmal";
      case 316: return "SIM will die PUK";
      case 322: return "SMS-Speicher voll";
      case 330: return "Nummer der SMS-Zentrale fehlt (AT+CSCA?)";
      case 331: return "kein Netz";
      case 332: return "Netz antwortet nicht";
      case 500: return "unbekannter Fehler";
    }
  } else {
    switch (code) {
      case 3: return "nicht erlaubt";
      case 4: return "nicht unterstützt";
      case 10: return "keine SIM";
      case 11: return "SIM will die PIN";
      case 12: return "SIM will die PUK";
      case 13: return "SIM-Fehler";
      case 14: return "SIM beschäftigt, gleich noch einmal";
      case 15: return "falsche SIM";
      case 16: return "falsche PIN";
      case 30: return "kein Netz";
      case 50: return "falsche Parameter";
      case 100: return "unbekannter Fehler";
    }
  }
  return "";
}

// Zahl nach dem nr-ten Komma, -1 wenn die Zeile so viele nicht hat
static int nachKomma(const char *s, int nr) {
  for (; nr > 0; nr--) {
    s = strchr(s, ',');
    if (!s) return -1;
    s++;
  }
  return atoi(s);
}

// Feld nr (ab 0) einer Zeile mit Kommas, ohne Leerzeichen am Rand
static String feldNr(const String &s, int nr) {
  int a = 0;
  for (int i = 0; i < nr; i++) {
    a = s.indexOf(',', a);
    if (a < 0) return "";
    a++;
  }
  int e = s.indexOf(',', a);
  String t = s.substring(a, e < 0 ? s.length() : e);
  t.trim();
  return t;
}

// Text im nr-ten Paar Anführungszeichen (ab 0), sonst leer
static String inAnfuehrung(const String &s, int nr) {
  int a = -1;
  for (int i = 0;; i++) {
    a = s.indexOf('"', a + 1);
    if (a < 0) return "";
    int e = s.indexOf('"', a + 1);
    if (e < 0) return "";
    if (i == nr) return s.substring(a + 1, e);
    a = e;
  }
}

// Ergebnis von AT+HTTPACTION: HTTP-Status (100–599) oder Fehler des Moduls (600–604, 701–719)
static const char *httpText(int code) {
  switch (code) {
    case 200: return "OK";
    case 204: return "ohne Inhalt";
    case 301:
    case 302:
    case 303:
    case 307:
    case 308: return "Weiterleitung";
    case 400: return "Anfrage ungültig";
    case 401:
    case 403: return "verweigert";
    case 404: return "nicht gefunden";
    case 408: return "Zeitüberschreitung";
    case 500:
    case 502:
    case 503:
    case 504: return "Fehler am Server";
    case 600: return "keine HTTP-Antwort";
    case 601: return "Netzfehler";
    case 602: return "kein Speicher";
    case 603: return "Namensauflösung (DNS) gescheitert";
    case 604: return "HTTP-Dienst beschäftigt";
    case 701: return "Alert-Zustand";
    case 702: return "unbekannter Fehler";
    case 703: return "beschäftigt";
    case 704: return "Verbindung geschlossen";
    case 705: return "Zeitüberschreitung";
    case 706: return "Senden oder Empfangen gescheitert";
    case 707: return "Datei- oder Speicherfehler";
    case 708: return "ungültiger Parameter";
    case 709: return "Netzfehler";
    case 710: return "SSL-Sitzung gescheitert";
    case 711: return "falscher Zustand";
    case 712: return "kein Socket";
    case 713: return "Namensauflösung (DNS) gescheitert";
    case 714: return "keine Verbindung zum Server";
    case 715: return "SSL-Handshake gescheitert";
    case 716: return "Socket nicht geschlossen";
    case 717: return "kein Datennetz";
    case 718: return "Zeitüberschreitung beim Senden";
    case 719: return "Zertifikat fehlt";
  }
  return "";
}

static const char *erklaerung(const char *z) {
  erklaerungText[0] = 0;
  int a, b;
  if (!strncmp(z, "+CGEV: ", 7)) {  // Ereignisse der Datenverbindung, z. B. „ME PDN DEACT 1“
    const char *e = z + 7;
    const char *zahl = strrchr(e, ' ');
    int cid = zahl ? atoi(zahl + 1) : -1;
    if (!strncmp(e, "ME PDN ACT", 10))
      snprintf(erklaerungText, sizeof erklaerungText, "Datenverbindung %d aufgebaut", cid);
    else if (!strncmp(e, "ME PDN DEACT", 12))
      snprintf(erklaerungText, sizeof erklaerungText, "Datenverbindung %d vom Modem getrennt", cid);
    else if (!strncmp(e, "NW PDN ACT", 10))
      snprintf(erklaerungText, sizeof erklaerungText, "Datenverbindung %d vom Netz aufgebaut", cid);
    else if (!strncmp(e, "NW PDN DEACT", 12))
      snprintf(erklaerungText, sizeof erklaerungText, "Datenverbindung %d vom Netz getrennt", cid);
    else if (!strncmp(e, "EPS PDN ACT", 11))
      snprintf(erklaerungText, sizeof erklaerungText, "LTE-Datenverbindung %d aufgebaut", cid);
    else if (!strncmp(e, "NW REATTACH", 11))
      return "Netz verlangt eine neue Anmeldung im Datennetz";
    else if (!strncmp(e, "NW DETACH", 9))
      return "vom Netz aus dem Datennetz abgemeldet";
    else if (!strncmp(e, "ME DETACH", 9))
      return "vom Modem aus dem Datennetz abgemeldet";
    return erklaerungText;
  }
  if (!strncmp(z, "+CPING: ", 8)) {  // 1,<IP>,<Bytes>,<ms>,<TTL> / 2 / 3,<ges.>,<zurück>,<verl.>,<min>,<max>,<Mittel>
    int typ = atoi(z + 8);
    if (typ == 1) {
      snprintf(erklaerungText, sizeof erklaerungText, "Antwort nach %d ms", nachKomma(z, 3));
    } else if (typ == 2) {
      return "keine Antwort";
    } else if (typ == 3) {
      if (nachKomma(z, 2) > 0)
        snprintf(erklaerungText, sizeof erklaerungText, "%d gesendet, %d zurück, %d–%d ms, Mittel %d ms", nachKomma(z, 1),
                 nachKomma(z, 2), nachKomma(z, 4), nachKomma(z, 5), nachKomma(z, 6));
      else
        snprintf(erklaerungText, sizeof erklaerungText, "%d gesendet, keins zurück", nachKomma(z, 1));
    }
    return erklaerungText;
  }
  if (!strncmp(z, "+HTTPACTION: ", 13)) {  // <Methode>,<Status>,<Länge>
    int code = nachKomma(z, 1);
    if (code >= 100 && code < 600)
      snprintf(erklaerungText, sizeof erklaerungText, "HTTP %d %s, %d Bytes", code, httpText(code), nachKomma(z, 2));
    else
      snprintf(erklaerungText, sizeof erklaerungText, "Fehler %d: %s", code, httpText(code));
    return erklaerungText;
  }
  if (!strncmp(z, "+CGATT: ", 8)) return atoi(z + 8) == 1 ? "im Datennetz angemeldet" : "nicht im Datennetz angemeldet";
  if (!strncmp(z, "+CGACT: ", 8)) {
    snprintf(erklaerungText, sizeof erklaerungText, "Kontext %d %s", atoi(z + 8),
             nachKomma(z, 1) == 1 ? "aktiv" : "nicht aktiv");
    return erklaerungText;
  }
  if (!strncmp(z, "+CGDCONT: ", 10)) {
    String apn = inAnfuehrung(String(z), 1);
    snprintf(erklaerungText, sizeof erklaerungText, "Kontext %d, APN %s", atoi(z + 10),
             apn.length() ? apn.c_str() : "leer");
    return erklaerungText;
  }
  if (!strncmp(z, "+CNMP: ", 7)) {
    switch (atoi(z + 7)) {
      case 2: return "Netzwahl automatisch";
      case 13: return "nur GSM (2G)";
      case 14: return "nur WCDMA (3G)";
      case 38: return "nur LTE";
    }
    return "";
  }
  if (sscanf(z, "+CSQ: %d,%d", &a, &b) == 2) {
    if (a == 99) return "kein Wert, noch nicht im Netz?";
    snprintf(erklaerungText, sizeof erklaerungText, "%d dBm, %s", -113 + 2 * a, csqStufe(a));
    return erklaerungText;
  }
  if (!strncmp(z, "+CREG:", 6) || !strncmp(z, "+CGREG:", 7) || !strncmp(z, "+CEREG:", 7))
    return regText(regStatus(strchr(z, ':') + 1));
  if (!strncmp(z, "+CME ERROR: ", 12) && isdigit((unsigned char)z[12])) return fehlerText(atoi(z + 12), false);
  if (!strncmp(z, "+CMS ERROR: ", 12) && isdigit((unsigned char)z[12])) return fehlerText(atoi(z + 12), true);
  if (!strcmp(z, "+CPIN: READY")) return "SIM bereit";
  if (!strcmp(z, "+CPIN: SIM PIN")) return "SIM will die PIN: AT+CPIN=<PIN>, besser die PIN-Abfrage im Handy abschalten";
  if (!strcmp(z, "RING")) return "Anruf: RI bleibt Low, ATH legt auf";
  if (!strncmp(z, "+CMTI:", 6)) return "neue SMS, die Firmware liest sie";
  if (!strncmp(z, "+CMGS:", 6)) return "SMS gesendet";
  const char *was = nullptr;
  if (!strcmp(z, "RDY") || !strncmp(z, "*ATREADY", 8)) was = "Modem bereit";
  else if (!strcmp(z, "SMS DONE")) was = "SMS bereit";
  else if (!strcmp(z, "PB DONE")) was = "Telefonbuch bereit";
  if (was) {
    if (einschaltZeit)
      snprintf(erklaerungText, sizeof erklaerungText, "%s, %.1f s nach dem Einschalten", was,
               (millis() - einschaltZeit) / 1000.0);
    else
      snprintf(erklaerungText, sizeof erklaerungText, "%s", was);
  }
  return erklaerungText;
}

// ---------------------------------------------------------------------------------------------
// Modem lesen und Befehle senden

static char modemZeile[600];
static size_t modemLaenge = 0;
static uint32_t modemLetztesByte = 0;
static uint32_t modemLetzteZeile = 0;  // 0 = noch nichts gekommen

enum Ergebnis : uint8_t { OFFEN, ERG_OK, ERG_FEHLER, ERG_ZEIT };
static bool wartet = false;      // at() wartet auf das Endergebnis
static bool leise = false;       // Befehl und Endergebnis nicht zeigen (Abfrage nebenbei)
static Ergebnis ergebnis = OFFEN;
static String antwort;           // Zeilen zwischen Befehl und Endergebnis
static String endzeile;          // OK, ERROR, +CME ERROR: …
static bool prompt = false;      // „> “ gesehen

static bool nutzerOffen = false; // getippter Befehl ohne Endergebnis
static uint32_t nutzerSeit = 0;
static bool smsText = false;     // nach „> “: Eingaben sind SMS-Text, Strg+Z sendet, ESC bricht ab
static int smsPlatz = -1;        // neue SMS (+CMTI), die loop() liest

static const char *gesucht = nullptr;  // warteAufMeldung(): diese Meldung beendet das Warten
static bool gefunden = false;
static bool sammeln = false;           // Zeilen auch nach dem Endergebnis in „antwort“ sammeln

// Das Modem wiederholt jeden Befehl (ATE1). Die Firmware merkt sich die letzten vier gesendeten
// Zeilen und blendet ihr Echo aus, auch wenn es verspätet kommt (Abfragen beim Hochfahren).
static const int ECHOS = 4;
static char echos[ECHOS][sizeof eingabe];
static uint32_t echoZeit[ECHOS];
static int echoNaechstes = 0;

static void echoMerken(const char *text) {
  strlcpy(echos[echoNaechstes], text, sizeof echos[0]);
  echoZeit[echoNaechstes] = millis();
  echoNaechstes = (echoNaechstes + 1) % ECHOS;
}

static bool istEcho(const char *z) {
  for (int k = ECHOS; k >= 1; k--) {  // älteste zuerst, in dieser Reihenfolge kommen die Echos
    int i = (echoNaechstes - k + ECHOS) % ECHOS;
    if (!echos[i][0] || millis() - echoZeit[i] > 5000) continue;
    size_t n = strlen(echos[i]);
    if (strncmp(z, echos[i], n) != 0) continue;
    const char *p = z + n;
    while (*p && (uint8_t)*p < 0x20) p++;  // dahinter dürfen nur Steuerzeichen stehen (Strg+Z)
    if (*p) continue;
    echos[i][0] = 0;
    return true;
  }
  return false;
}

static bool istEnde(const char *z, bool &fehler) {
  fehler = false;
  if (!strcmp(z, "OK")) return true;
  if (!strcmp(z, "ERROR") || !strncmp(z, "+CME ERROR", 10) || !strncmp(z, "+CMS ERROR", 10) ||
      !strcmp(z, "NO CARRIER") || !strcmp(z, "BUSY") || !strcmp(z, "NO ANSWER") || !strcmp(z, "NO DIALTONE")) {
    fehler = true;
    return true;
  }
  return false;
}

// Prompt für den SMS-Text „> “: Meist kommt er ohne Zeilenende (angefangene Zeile), am A7670E
// (11.12.2026) aber als ganze Zeile, 20 ms nach AT+CMGS. Bis dahin erkannte die Firmware ihn nicht.
static bool istPrompt(const char *z, bool teil) {
  if (z[0] != '>') return false;
  if (teil) return true;
  for (const char *p = z + 1; *p; p++)
    if (*p != ' ') return false;
  return true;
}

static void zeileVomModem(const char *z, bool teil) {
  modemLetzteZeile = millis();
  if (istEcho(z)) return;
  bool fehler = false;
  bool ende = !teil && istEnde(z, fehler);
  const char *erkl = erklaerung(z);
  if (istPrompt(z, teil)) {
    prompt = true;
    smsText = true;
    if (!wartet) erkl = "SMS-Text tippen, Strg+Z sendet, ESC bricht ab";
  }
  if (!(ende && leise)) protokoll('<', z, erkl);
  if (ende) {
    smsText = false;
    nutzerOffen = false;
    if (wartet && ergebnis == OFFEN) {
      ergebnis = fehler ? ERG_FEHLER : ERG_OK;
      endzeile = z;
    }
    return;
  }
  if (wartet || sammeln) {
    antwort += z;
    antwort += '\n';
  }
  if (gesucht && strstr(z, gesucht)) gefunden = true;
  int platz;
  if (sscanf(z, "+CMTI: \"%*[^\"]\",%d", &platz) == 1) smsPlatz = platz;
}

static void modemLesen() {
  while (modem.available()) {
    int c = modem.read();
    modemLetztesByte = millis();
    if (c == '\r' || c == '\n') {  // \r allein: auch nach ATV0
      if (modemLaenge > 0) {
        modemZeile[modemLaenge] = 0;
        modemLaenge = 0;
        zeileVomModem(modemZeile, false);
      }
      continue;
    }
    if (c == 0) continue;
    if (modemLaenge >= sizeof modemZeile - 1) {  // überlange Zeile teilen
      modemZeile[modemLaenge] = 0;
      modemLaenge = 0;
      zeileVomModem(modemZeile, true);
    }
    modemZeile[modemLaenge++] = (char)c;
  }
  if (modemLaenge > 0 && millis() - modemLetztesByte >= TEIL_MS) {
    modemZeile[modemLaenge] = 0;
    modemLaenge = 0;
    zeileVomModem(modemZeile, true);
  }
}

static void bedienen() {
  modemLesen();
  riMelden();
  ledSetzen();
}

static void warte(uint32_t ms) {
  for (uint32_t t0 = millis(); millis() - t0 < ms;) {
    bedienen();
    delay(1);
  }
}

static void senden(const char *text, bool zeigen) {
  if (zeigen) protokoll('>', text);
  modem.print(text);
  modem.write('\r');
  echoMerken(text);
}

static void anfrageBeginnen(bool still) {
  antwort = "";
  endzeile = "";
  ergebnis = OFFEN;
  prompt = false;
  wartet = true;
  leise = still;
}

static Ergebnis anfrageAbwarten(uint32_t wartezeit, bool still) {
  for (uint32_t t0 = millis(); ergebnis == OFFEN && millis() - t0 < wartezeit;) {
    bedienen();
    delay(1);
  }
  wartet = false;
  leise = false;
  if (ergebnis == OFFEN) {
    ergebnis = ERG_ZEIT;
    if (!still) hinweis("keine Antwort nach %lu ms", (unsigned long)wartezeit);
  }
  return ergebnis;
}

// Befehl senden und auf OK oder Fehler warten. Die Zeilen dazwischen stehen danach in „antwort“.
static Ergebnis at(const char *befehl, uint32_t wartezeit = 3000, bool still = false) {
  anfrageBeginnen(still);
  senden(befehl, !still);
  return anfrageAbwarten(wartezeit, still);
}

// Zeile aus der letzten Antwort, die mit praefix beginnt (ohne praefix, ohne Leerzeichen)
static String feld(const char *praefix) {
  size_t n = strlen(praefix);
  int start = 0;
  while (start < (int)antwort.length()) {
    int ende = antwort.indexOf('\n', start);
    if (ende < 0) ende = antwort.length();
    if (antwort.startsWith(praefix, start)) {
      String s = antwort.substring(start + n, ende);
      s.trim();
      return s;
    }
    start = ende + 1;
  }
  return "";
}

// Nach dem OK auf eine Meldung warten (z. B. „+HTTPACTION:“). Die Zeilen sammeln sich weiter in
// „antwort“, dazu zählt auch, was schon zusammen mit dem OK kam.
static bool warteAufMeldung(const char *text, uint32_t wartezeit) {
  char name[24];  // für die Hinweise, ohne Komma am Ende
  snprintf(name, sizeof name, "%s", text);
  size_t n = strlen(name);
  if (n && name[n - 1] == ',') name[n - 1] = 0;
  gefunden = antwort.indexOf(text) >= 0;
  gesucht = text;
  sammeln = true;
  bool gemeldet = false;
  for (uint32_t t0 = millis(); !gefunden && millis() - t0 < wartezeit;) {
    bedienen();
    delay(1);
    if (!gemeldet && millis() - t0 > 5000) {
      hinweis("warte auf %s (bis %lu s)", name, (unsigned long)(wartezeit / 1000));
      gemeldet = true;
    }
  }
  sammeln = false;
  gesucht = nullptr;
  if (!gefunden) hinweis("keine Meldung %s nach %lu s", name, (unsigned long)(wartezeit / 1000));
  return gefunden;
}

// Antwortet das Modem? Fragt leise mit „AT“.
static bool antwortet(int versuche = 1) {
  for (int i = 0; i < versuche; i++) {
    Ergebnis e = at("AT", 700, true);
    if (e == ERG_OK || e == ERG_FEHLER) return true;
  }
  return false;
}

// ---------------------------------------------------------------------------------------------
// PWR, DTR und 5V_MODEM. Am Steckbrett direkt an GPIOs, auf der Platine PWR und DTR am
// Port-Expander und 5V_MODEM an GPIO 10.

static bool pwrGedrueckt = false;
static bool dtrHigh = false;

#if defined(EXP_ADRESSE)
static bool expanderOk = false;

static bool expLesen(uint8_t reg, uint8_t &wert) {
  Wire.beginTransmission(EXP_ADRESSE);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)EXP_ADRESSE, (uint8_t)1) != 1) return false;
  wert = Wire.read();
  return true;
}

static bool expSchreiben(uint8_t reg, uint8_t wert) {
  Wire.beginTransmission(EXP_ADRESSE);
  Wire.write(reg);
  Wire.write(wert);
  return Wire.endTransmission() == 0;
}

// Ein Bit von Port 0 als Ausgang setzen, die anderen bleiben, wie sie sind (P04 SENS_G: High =
// Sensorschiene aus). Erst das Ausgangsregister (0x02), dann die Richtung (0x06, 0 = Ausgang):
// Nach dem Einschalten steht das Ausgangsregister auf 0xFF, sonst ginge PWR kurz auf High.
static bool expBit(uint8_t bit, bool high) {
  uint8_t aus, richtung;
  if (!expLesen(0x02, aus) || !expLesen(0x06, richtung)) return false;
  aus = high ? (aus | (1 << bit)) : (aus & ~(1 << bit));
  if (!expSchreiben(0x02, aus)) return false;
  if (richtung & (1 << bit)) return expSchreiben(0x06, richtung & ~(1 << bit));
  return true;
}
#endif

static bool pwrSetzen(bool gedrueckt) {
#if PIN_MODEM_PWR >= 0
  digitalWrite(PIN_MODEM_PWR, gedrueckt ? HIGH : LOW);
#elif defined(EXP_MODEM_PWR)
  if (!expBit(EXP_MODEM_PWR, gedrueckt)) {
    hinweis("Port-Expander antwortet nicht, PWR unverändert");
    return false;
  }
#endif
  pwrGedrueckt = gedrueckt;
  return true;
}

static bool dtrSetzen(bool high) {
#if PIN_MODEM_DTR >= 0
  digitalWrite(PIN_MODEM_DTR, high ? HIGH : LOW);
#elif defined(EXP_MODEM_DTR)
  if (!expBit(EXP_MODEM_DTR, high)) {
    hinweis("Port-Expander antwortet nicht, DTR unverändert");
    return false;
  }
#endif
  dtrHigh = high;
  return true;
}

static void pwrPuls(uint32_t ms) {
  if (!pwrSetzen(true)) return;
  warte(ms);
  pwrSetzen(false);
}

#if PIN_MODEM_EN >= 0
static bool fuenfVolt = false;

static void fuenfVoltSetzen(bool an) {
  digitalWrite(PIN_MODEM_EN, an ? HIGH : LOW);
  fuenfVolt = an;
  if (an) einschaltZeit = millis();
}
#endif

// ---------------------------------------------------------------------------------------------
// Eigene Befehle

static void hilfe() {
  leer();
  zeile("Modemtest, %s", PINS_NAME);
  zeile("  AT...             Zeile mit Enter geht ans Modem, z. B. AT+CSQ (Echo ausgeblendet)");
  zeile("  !test             Grundtest: Modem, SIM, Empfang, Netz, Band, mit Zusammenfassung");
  zeile("  !sms <Nr> <Text>  SMS senden, ohne Umlaute (ä wird ae), höchstens 160 Zeichen");
  zeile("  !internet [URL]   Datenverbindung: APN, IP-Adresse, Ping, Webseite, mit Zusammenfassung");
  zeile("  !ein              Modem einschalten (Platine: 5V_MODEM an; sonst PWR %lu ms)", (unsigned long)PWR_EIN_MS);
  zeile("  !aus              Modem mit AT+CPOF herunterfahren, erst danach den Strom weg");
  zeile("  !pwr <ms>         PWR drücken: %lu schaltet ein, %lu aus (ab 2500)", (unsigned long)PWR_EIN_MS,
        (unsigned long)PWR_AUS_MS);
  zeile("  !schlaf / !wach   Schlaf über DTR (AT+CSCLK=1, DTR High) / wecken (DTR Low, AT+CSCLK=0)");
  zeile("  !dtr 0|1          DTR setzen");
  zeile("  !ri               RI-Pegel und gemessene Pulse");
  zeile("  !suche            Baudrate des Modems suchen");
  zeile("  !baud <Rate>      Baudrate am ESP32 umstellen");
#if PIN_MODEM_EN >= 0
  zeile("  !5v 0|1           5V_MODEM aus/an (aus nur, wenn das Modem nicht mehr antwortet)");
#endif
  zeile("  !status           Pins und Zustand");
  zeile("SMS von Hand: AT+CMGF=1, dann AT+CMGS=\"<Nr>\", Text tippen, Strg+Z sendet, ESC bricht ab.");
  zeile("Neue SMS liest die Firmware selbst (AT+CMGR). Strg+C beendet den Monitor von PlatformIO.");
  leer();
}

static void keineAntwort() {
  hinweis("Keine Antwort vom Modem. Der Reihe nach prüfen:");
#if PIN_MODEM_EN >= 0
  zeile("  - 5V_MODEM an (!ein)? HAT an J5, Kabel nach docs/15?");
  zeile("  - J5 Pin 5 an P2 RX, Pin 6 an P2 TX, GND an Pin 3 und 4?");
#else
  zeile("  - Leuchtet am HAT die Power-LED (USB-Netzteil mit mindestens 2 A an seiner USB-C-Buchse)?");
  zeile("  - Blinkt die NET-LED? Sonst ist das Modem aus: !ein (braucht P2 PWR an GPIO %d)", PIN_MODEM_PWR);
  zeile("  - GND zwischen HAT (P2 GND) und Board verbunden?");
  zeile("  - GPIO %d an P2 RX und GPIO %d an P2 TX? Zum Probieren die beiden Kabel tauschen.", PIN_MODEM_TX,
        PIN_MODEM_RX);
#endif
  zeile("  - Startet das Modem gerade? Es antwortet erst ca. 8 s nach dem Einschalten.");
  zeile("  - Andere Baudrate eingestellt? !suche");
}

// Nach dem Einschalten auf die erste Antwort warten (fragt etwa jede Sekunde leise mit „AT“)
static bool warteAufStart(uint32_t maxMs) {
  for (uint32_t t0 = millis(); millis() - t0 < maxMs;) {
    if (antwortet()) {
      hinweis("Modem antwortet, %.1f s nach dem Einschalten", (millis() - einschaltZeit) / 1000.0);
      at("AT+CMEE=2");  // Fehler als Text (wird nicht gespeichert)
      return true;
    }
    warte(300);
  }
  return false;
}

static void befehlEin() {
#if PIN_MODEM_EN >= 0
  if (!fuenfVolt) {
    fuenfVoltSetzen(true);
    hinweis("5V_MODEM an, das HAT schaltet das Modem selbst ein");
    if (warteAufStart(START_MAX_MS)) return;
    hinweis("nach %lu s keine Antwort, jetzt mit PWR", (unsigned long)(START_MAX_MS / 1000));
  }
#endif
  if (antwortet(2)) {
    hinweis("Modem läuft schon");
    return;
  }
  hinweis("PWR %lu ms drücken", (unsigned long)PWR_EIN_MS);
  einschaltZeit = millis();
  pwrPuls(PWR_EIN_MS);
  if (!warteAufStart(START_MAX_MS)) keineAntwort();
}

static void befehlAus() {
  if (at("AT+CPOF", 9000) != ERG_OK) {
    hinweis("AT+CPOF nicht bestätigt. Läuft das Modem sicher (NET-LED blinkt), mit !pwr %lu ausschalten;",
            (unsigned long)PWR_AUS_MS);
    hinweis("ist es schon aus, nichts weiter tun");
    return;
  }
  hinweis("Modem fährt herunter");
  warte(3000);
  if (antwortet(2)) {
    hinweis("antwortet noch: Strom nicht abschalten, später noch einmal !aus");
    return;
  }
  hinweis("Modem ist aus");
#if PIN_MODEM_EN >= 0
  fuenfVoltSetzen(false);
  hinweis("5V_MODEM aus");
#else
  hinweis("Jetzt darf das Netzteil vom HAT ab. Wieder an: !ein (braucht PWR)");
#endif
}

static void befehlPwr(const char *arg) {
  char *ende;
  unsigned long ms = strtoul(arg, &ende, 10);
  if (ende == arg || ms < 10 || ms > 10000) {
    hinweis("So: !pwr <ms>, %lu schaltet ein, %lu schaltet aus (ab 2500)", (unsigned long)PWR_EIN_MS,
            (unsigned long)PWR_AUS_MS);
    return;
  }
  hinweis("PWR %lu ms gedrückt", ms);
  if (ms < 2500) einschaltZeit = millis();
  pwrPuls(ms);
  hinweis("PWR losgelassen");
}

static void befehlSchlaf() {
  if (at("AT+CSCLK=1") != ERG_OK) return;
  if (!dtrSetzen(true)) return;
  hinweis("DTR High: Das Modem schläft, sobald es nichts zu tun hat, und antwortet dann nicht.");
  hinweis("Jetzt den Strom am HAT messen. Eine SMS kommt trotzdem an (RI-Puls). Wecken: !wach");
}

static void befehlWach() {
  if (!dtrSetzen(false)) return;
  hinweis("DTR Low");
  warte(100);
  if (!antwortet(5)) {
    hinweis("Modem antwortet nicht");
    return;
  }
  at("AT+CSCLK=0");
}

static void befehlRi() {
  if (riPegel == 0 && riLowSeit)
    hinweis("RI (GPIO %d) ist Low, seit %.1f s", PIN_MODEM_RI, (esp_timer_get_time() - riLowSeit) / 1e6);
  else
    hinweis("RI (GPIO %d) ist %s", PIN_MODEM_RI, riPegel ? "High (Ruhe)" : "Low");
  if (riPulse) {
    hinweis("%lu Pulse seit dem Start, der letzte %lu ms", (unsigned long)riPulse, (unsigned long)riLetzterPuls);
    if (riVerpasst) hinweis("bei %lu kam die steigende Flanke nicht an (Störspitzen)", (unsigned long)riVerpasst);
  } else {
    hinweis("noch kein Puls gemessen");
  }
  hinweis("Kommt bei einer SMS kein Puls: AT+CFGRI? zeigt die Einstellung, AT+CFGRI=1 schaltet RI ein");
}

static void befehlSuche() {
  static const uint32_t RATEN[] = {115200, 9600, 19200, 38400, 57600, 230400, 460800, 921600};
  uint32_t vorher = modemBaud;
  for (uint32_t rate : RATEN) {
    modem.updateBaudRate(rate);
    modemBaud = rate;
    warte(30);
    if (antwortet(2)) {
      hinweis("Antwort bei %lu Baud, bleibt so eingestellt", (unsigned long)rate);
      if (rate != BAUD_START) hinweis("Zurück auf 115200: AT+IPREX=115200, dann !baud 115200");
      return;
    }
    hinweis("%lu Baud: keine Antwort", (unsigned long)rate);
  }
  modem.updateBaudRate(vorher);
  modemBaud = vorher;
  hinweis("Bei keiner Baudrate eine Antwort, wieder %lu Baud", (unsigned long)vorher);
  keineAntwort();
}

static void befehlBaud(const char *arg) {
  unsigned long rate = strtoul(arg, nullptr, 10);
  if (rate < 300 || rate > 4000000) {
    hinweis("So: !baud <Rate>, z. B. !baud 115200");
    return;
  }
  modem.updateBaudRate(rate);
  modemBaud = rate;
  hinweis("ESP32 jetzt mit %lu Baud (am Modem stellt AT+IPR die Rate um)", rate);
}

static void befehl5v(const char *arg) {
#if PIN_MODEM_EN >= 0
  if (*arg == '1') {
    fuenfVoltSetzen(true);
    hinweis("5V_MODEM an, das HAT startet das Modem selbst (antwortet nach ca. 8 s)");
  } else if (*arg == '0') {
    if (fuenfVolt && antwortet(2)) {
      hinweis("Modem läuft noch: erst !aus (fährt es herunter und schaltet dann 5V_MODEM ab)");
      return;
    }
    fuenfVoltSetzen(false);
    hinweis("5V_MODEM aus");
  } else {
    hinweis("So: !5v 0 oder !5v 1");
  }
#else
  (void)arg;
  hinweis("Nur auf der Platine. Hier hat das HAT sein eigenes Netzteil.");
#endif
}

static void befehlStatus() {
  hinweis("%s", PINS_NAME);
  hinweis("Modem an UART1 mit %lu Baud: TX GPIO %d, RX GPIO %d", (unsigned long)modemBaud, PIN_MODEM_TX,
          PIN_MODEM_RX);
#if PIN_MODEM_PWR >= 0
  hinweis("PWR GPIO %d: %s, DTR GPIO %d: %s, RI GPIO %d: %s", PIN_MODEM_PWR, pwrGedrueckt ? "High (gedrückt)" : "Low",
          PIN_MODEM_DTR, dtrHigh ? "High" : "Low", PIN_MODEM_RI, riPegel ? "High" : "Low");
#else
  hinweis("Port-Expander 0x%02X: %s; PWR P0%d: %s, DTR P0%d: %s; RI GPIO %d: %s", EXP_ADRESSE,
          expanderOk ? "da" : "antwortet nicht", EXP_MODEM_PWR, pwrGedrueckt ? "High (gedrückt)" : "Low", EXP_MODEM_DTR,
          dtrHigh ? "High" : "Low", PIN_MODEM_RI, riPegel ? "High" : "Low");
#endif
#if PIN_MODEM_EN >= 0
  hinweis("5V_MODEM (GPIO %d): %s", PIN_MODEM_EN, fuenfVolt ? "an" : "aus");
#endif
  if (modemLetzteZeile)
    hinweis("letzte Zeile vom Modem vor %.1f s", (millis() - modemLetzteZeile) / 1000.0);
  else
    hinweis("vom Modem ist noch nichts gekommen");
}

static bool nummerGueltig(const char *n) {
  size_t ziffern = 0;
  for (size_t i = (n[0] == '+') ? 1 : 0; n[i]; i++) {
    if (!isdigit((unsigned char)n[i])) return false;
    ziffern++;
  }
  return ziffern >= 3 && ziffern <= 20;
}

// UTF-8 nach ASCII für SMS-Text (Zeichensatz IRA): Umlaute ausgeschrieben, Unbekanntes als '?'
static void nachAscii(const char *ein, char *aus, size_t max) {
  size_t n = 0;
  const uint8_t *p = (const uint8_t *)ein;
  while (*p && n + 3 < max) {
    if (*p < 0x80) {
      aus[n++] = (char)*p++;
      continue;
    }
    const char *ersatz = nullptr;
    if (p[0] == 0xC3) {
      switch (p[1]) {
        case 0xA4: ersatz = "ae"; break;
        case 0xB6: ersatz = "oe"; break;
        case 0xBC: ersatz = "ue"; break;
        case 0x84: ersatz = "Ae"; break;
        case 0x96: ersatz = "Oe"; break;
        case 0x9C: ersatz = "Ue"; break;
        case 0x9F: ersatz = "ss"; break;
      }
    }
    if (ersatz) {
      aus[n++] = ersatz[0];
      aus[n++] = ersatz[1];
      p += 2;
      continue;
    }
    p++;
    while ((*p & 0xC0) == 0x80) p++;  // Folgebytes des unbekannten Zeichens
    aus[n++] = '?';
  }
  aus[n] = 0;
}

static void befehlSms(char *rest) {
  char *nummer = rest;
  while (*rest && *rest != ' ') rest++;
  if (*rest) *rest++ = 0;
  while (*rest == ' ') rest++;
  if (!nummerGueltig(nummer) || !*rest) {
    hinweis("So: !sms <Nummer> <Text>, z. B. !sms +49170... Test von der Falle");
    return;
  }
  char text[sizeof eingabe];
  nachAscii(rest, text, sizeof text);
  if (strlen(text) > 160) {
    hinweis("Text zu lang: %u Zeichen, höchstens 160", (unsigned)strlen(text));
    return;
  }
  if (at("AT+CMGF=1") != ERG_OK) return;  // Textmodus
  if (at("AT+CSCS=\"IRA\"") != ERG_OK) return;
  char befehl[40];
  snprintf(befehl, sizeof befehl, "AT+CMGS=\"%s\"", nummer);
  anfrageBeginnen(false);
  senden(befehl, true);
  for (uint32_t t0 = millis(); !prompt && ergebnis == OFFEN && millis() - t0 < 10000;) {
    bedienen();
    delay(1);
  }
  if (!prompt) {
    wartet = false;
    if (ergebnis == OFFEN) {
      modem.write(0x1B);
      hinweis("kein Prompt „> “ vom Modem, abgebrochen");
    }
    return;
  }
  protokoll('>', text, "Strg+Z sendet");
  modem.print(text);
  modem.write(0x1A);
  echoMerken(text);
  if (anfrageAbwarten(60000, false) == ERG_OK && antwort.indexOf("+CMGS:") >= 0)
    hinweis("SMS ist raus");
  else if (ergebnis != ERG_ZEIT)
    hinweis("SMS nicht gesendet: %s", endzeile.c_str());
}

// Von der Firmware gelesen, sobald +CMTI eine neue SMS meldet
static void neueSmsLesen() {
  int platz = smsPlatz;
  smsPlatz = -1;
  if (at("AT+CMGF=1") != ERG_OK) return;
  char befehl[24];
  snprintf(befehl, sizeof befehl, "AT+CMGR=%d", platz);
  at(befehl, 5000);
}

static void befehlTest() {
  if (!antwortet(3)) {
    keineAntwort();
    return;
  }
  hinweis("Modem antwortet mit %lu Baud", (unsigned long)modemBaud);
  at("AT+CMEE=2");  // Fehler als Text (wird nicht gespeichert)
  at("ATI", 5000);
  String modell = feld("Model:");
  String version = feld("Revision:");
  String sim = at("AT+CPIN?", 5000) == ERG_OK ? feld("+CPIN:") : endzeile;
  at("AT+CSQ");
  int rssi = -1, ber = -1;
  sscanf(feld("+CSQ:").c_str(), "%d,%d", &rssi, &ber);
  at("AT+CREG?");
  int creg = regStatus(feld("+CREG:").c_str());
  at("AT+CEREG?");
  int cereg = regStatus(feld("+CEREG:").c_str());
  at("AT+COPS?", 10000);
  String cops = feld("+COPS:");
  at("AT+CPSI?");
  String cpsi = feld("+CPSI:");
  at("AT+CICCID");
  at("AT+CNMI?");
  int cnmiMode = -1, cnmiMt = -1;
  sscanf(feld("+CNMI:").c_str(), "%d,%d", &cnmiMode, &cnmiMt);
  at("AT+CPMS?", 5000);
  int smsBelegt = -1, smsPlaetze = -1;
  sscanf(feld("+CPMS:").c_str(), "\"%*[^\"]\",%d,%d", &smsBelegt, &smsPlaetze);
  at("AT+CFGRI?");
  int riAn = -1, riUrc = 0, riSms = 0;
  sscanf(feld("+CFGRI:").c_str(), "%d,%d,%d", &riAn, &riUrc, &riSms);

  // Betreiber und Netzart aus +COPS: <mode>,<format>,"<Name>",<AcT>
  String betreiber = "keiner";
  int q1 = cops.indexOf('"'), q2 = cops.indexOf('"', q1 + 1);
  if (q1 >= 0 && q2 > q1) {
    betreiber = cops.substring(q1, q2 + 1);
    int komma = cops.lastIndexOf(',');
    if (komma > q2) {
      int act = cops.substring(komma + 1).toInt();
      betreiber += act == 7 ? ", LTE" : (act == 0 || act == 1 || act == 3) ? ", 2G" : ", 3G";
    }
  }
  // Zelle aus +CPSI: System, Betriebsart und Band
  String zelle = cpsi;
  int k1 = cpsi.indexOf(','), k2 = k1 >= 0 ? cpsi.indexOf(',', k1 + 1) : -1;
  if (k2 > 0) zelle = cpsi.substring(0, k2);
  zelle.replace(",", ", ");
  int band = cpsi.indexOf("BAND");
  if (band >= 0) {
    int a = cpsi.lastIndexOf(',', band) + 1;
    int e = cpsi.indexOf(',', band);
    zelle += ", " + cpsi.substring(a, e < 0 ? cpsi.length() : e);
  }
  bool simOk = sim == "READY";
  bool netzOk = eingebucht(creg) || eingebucht(cereg);

  leer();
  zeile("---- Zusammenfassung ----");
  zeile("Modem:        %s, Firmware %s", modell.length() ? modell.c_str() : "?", version.length() ? version.c_str() : "?");
  zeile("SIM:          %s%s", sim.length() ? sim.c_str() : "?", simOk ? " (bereit)" : "");
  if (rssi >= 0 && rssi <= 31)
    zeile("Empfang:      CSQ %d = %d dBm (%s)", rssi, -113 + 2 * rssi, csqStufe(rssi));
  else
    zeile("Empfang:      kein Wert (CSQ %d)", rssi);
  zeile("Netz (CREG):  %s", creg >= 0 ? regText(creg) : "?");
  zeile("LTE (CEREG):  %s", cereg >= 0 ? regText(cereg) : "?");
  zeile("Betreiber:    %s", betreiber.c_str());
  if (zelle.length()) zeile("Zelle:        %s", zelle.c_str());
  if (smsPlaetze > 0) zeile("SMS:          %d von %d Plätzen auf der SIM belegt", smsBelegt, smsPlaetze);
  if (cnmiMt == 0) zeile("              neue SMS werden nicht gemeldet, einschalten: AT+CNMI=2,1");
  if (riAn == 0)
    zeile("RI:           AT+CFGRI meldet 0 (laut Handbuch aus, am A7670E pulst RI bei SMS trotzdem)");
  else if (riAn == 1)
    zeile("RI:           an, %d ms bei Meldungen, %d ms bei SMS", riUrc, riSms);
  zeile("-------------------------");
  if (!simOk) zeile("SIM: nur stromlos stecken, Sitz und Richtung prüfen, PIN-Abfrage im Handy abschalten.");
  if (simOk && !netzOk)
    zeile("Noch nicht im Netz: Antenne dran? 1 bis 2 Minuten warten, dann noch einmal !test.");
  if (netzOk && rssi >= 0 && rssi < 10)
    zeile("Empfang schwach: Antenne am LTE-Anschluss (nicht an GNSS)? Anders stellen, näher ans Fenster.");
  if (simOk && netzOk)
    zeile("Weiter: !sms <Nummer> Test, eine SMS an die SIM (Firmware liest sie, RI-Puls?), dann !internet.");
  leer();
}

// ---------------------------------------------------------------------------------------------
// Internet: Datennetz, APN, IP-Adresse, Ping und eine Webseite

// Apples Prüfseite für WLAN-Anmeldeseiten, antwortet mit „Success“. Kommt etwas anderes, steht
// eine Vorschaltseite des Anbieters dazwischen. Nur http, https bräuchte SSL-Einstellungen.
static const char *URL_STANDARD = "http://captive.apple.com/hotspot-detect.html";
static const char *PING_NAME = "google.com";
static const char *PING_IP = "8.8.8.8";  // ohne Namensauflösung

// Deutsche Netze und der dort übliche APN (Zweitmarken teils anders)
struct Netz {
  const char *mccmnc, *name, *apn;
};
static const Netz NETZE[] = {
    {"26201", "Telekom", "internet.telekom"}, {"26206", "Telekom", "internet.telekom"},
    {"26202", "Vodafone", "web.vodafone.de"}, {"26204", "Vodafone", "web.vodafone.de"},
    {"26209", "Vodafone", "web.vodafone.de"}, {"26203", "o2", "internet"},
    {"26207", "o2", "internet"},              {"26208", "o2", "internet"},
    {"26277", "o2", "internet"},
};

static const Netz *netzSuchen(String mccmnc) {
  mccmnc.replace("-", "");
  for (const Netz &n : NETZE)
    if (mccmnc == n.mccmnc) return &n;
  return nullptr;
}

struct Ping {
  bool versucht = false;
  String ziel, ip, fehler;
  int gesendet = 0, zurueck = 0, minMs = 0, maxMs = 0, mittelMs = 0;
};

// 4 Pakete, Werte wie im Beispiel des Handbuchs (64 Bytes, 1 s Abstand, 10 s Wartezeit, TTL 255)
static void ping(const char *ziel, Ping &p) {
  p = Ping();
  p.versucht = true;
  p.ziel = ziel;
  char befehl[96];
  snprintf(befehl, sizeof befehl, "AT+CPING=\"%s\",1,4,64,1000,10000,255", ziel);
  if (at(befehl, 10000) != ERG_OK) {
    p.fehler = endzeile.length() ? endzeile : String("keine Antwort");
    return;
  }
  warteAufMeldung("+CPING: 3,", 60000);
  String s = feld("+CPING: 3,");
  if (s.length()) {
    sscanf(s.c_str(), "%d,%d,%*d,%d,%d,%d", &p.gesendet, &p.zurueck, &p.minMs, &p.maxMs, &p.mittelMs);
  } else {  // Abschluss fehlt: aus den einzelnen Antworten zählen
    int summe = 0;
    for (int start = 0; start < (int)antwort.length();) {
      int ende = antwort.indexOf('\n', start);
      if (ende < 0) ende = antwort.length();
      String z = antwort.substring(start, ende);
      if (z.startsWith("+CPING: 1,")) {
        int ms = nachKomma(z.c_str(), 3);
        if (p.zurueck == 0 || ms < p.minMs) p.minMs = ms;
        if (ms > p.maxMs) p.maxMs = ms;
        summe += ms;
        p.zurueck++;
        p.gesendet++;
      } else if (z.startsWith("+CPING: 2")) {
        p.gesendet++;
      }
      start = ende + 1;
    }
    if (p.zurueck) p.mittelMs = summe / p.zurueck;
  }
  String erste = feld("+CPING: 1,");  // <IP>,<Bytes>,<ms>,<TTL>
  if (erste.length()) {
    p.ip = feldNr(erste, 0);
    p.ip.replace("\"", "");
  }
}

static void pingZeile(const char *titel, const Ping &p) {
  String ziel = p.ziel;
  if (p.ip.length() && p.ip != p.ziel) ziel += " (" + p.ip + ")";
  if (p.fehler.length())
    zeile("%s%s: %s", titel, ziel.c_str(), p.fehler.c_str());
  else if (p.zurueck > 0)
    zeile("%s%s: %d von %d zurück, %d–%d ms, Mittel %d ms", titel, ziel.c_str(), p.zurueck, p.gesendet, p.minMs,
          p.maxMs, p.mittelMs);
  else
    zeile("%s%s: keins von %d zurück", titel, ziel.c_str(), p.gesendet);
}

struct Web {
  bool versucht = false;
  int code = -1, laenge = 0;  // code: HTTP-Status oder Fehler des Moduls (600–604, 701–719)
  uint32_t ms = 0;
  bool inhaltOk = false;      // „Success“ in der Antwort der Standardseite
  String fehler;
};

static void webseite(const char *url, Web &w) {
  w = Web();
  w.versucht = true;
  at("AT+HTTPTERM", 3000, true);  // falls vom letzten Mal noch offen
  if (at("AT+HTTPINIT", 30000) != ERG_OK) {
    w.fehler = "AT+HTTPINIT meldet " + (endzeile.length() ? endzeile : String("nichts"));
    at("AT+HTTPTERM", 3000, true);  // sonst versucht das Modem weiter, eine Verbindung aufzubauen
    return;
  }
  String befehl = String("AT+HTTPPARA=\"URL\",\"") + url + "\"";
  if (at(befehl.c_str()) != ERG_OK) {
    w.fehler = "URL abgelehnt: " + endzeile;
  } else {
    at("AT+HTTPPARA=\"CONNECTTO\",30");  // Standard 120 s
    uint32_t t0 = millis();
    if (at("AT+HTTPACTION=0", 10000) != ERG_OK) {
      w.fehler = "AT+HTTPACTION meldet " + (endzeile.length() ? endzeile : String("nichts"));
    } else if (!warteAufMeldung("+HTTPACTION:", 60000)) {
      w.fehler = "keine Antwort (+HTTPACTION)";
    } else {
      w.ms = millis() - t0;
      String s = feld("+HTTPACTION:");  // <Methode>,<Status>,<Länge>
      w.code = nachKomma(s.c_str(), 1);
      w.laenge = nachKomma(s.c_str(), 2);
      if (w.code >= 100 && w.code < 600 && w.laenge > 0) {
        char lesen[32];
        snprintf(lesen, sizeof lesen, "AT+HTTPREAD=0,%d", w.laenge < 200 ? w.laenge : 200);
        if (at(lesen, 10000) == ERG_OK) warteAufMeldung("+HTTPREAD: 0", 10000);
        w.inhaltOk = antwort.indexOf("Success") >= 0;
      }
    }
  }
  at("AT+HTTPTERM");
}

static void befehlInternet(const char *arg) {
  if (*arg && strncmp(arg, "http://", 7) != 0 && strncmp(arg, "https://", 8) != 0) {
    hinweis("So: !internet oder !internet http://…");
    return;
  }
  const char *url = *arg ? arg : URL_STANDARD;
  bool standard = !*arg;
  if (!antwortet(3)) {
    keineAntwort();
    return;
  }
  hinweis("Internettest: Datennetz, APN, IP-Adresse, Ping, Webseite (meist unter 30 s)");
  at("AT+CMEE=2", 3000, true);  // Fehler als Text (wird nicht gespeichert)

  // Netz und Datennetz
  at("AT+CPSI?");
  String cpsi = feld("+CPSI:");
  at("AT+CREG?");
  int creg = regStatus(feld("+CREG:").c_str());
  at("AT+CGREG?");
  int cgreg = regStatus(feld("+CGREG:").c_str());
  at("AT+CEREG?");
  int cereg = regStatus(feld("+CEREG:").c_str());
  at("AT+CGATT?");
  String s = feld("+CGATT:");
  int cgatt = s.length() ? s.toInt() : -1;
  bool imNetz = eingebucht(creg) || eingebucht(cgreg) || eingebucht(cereg);
  if (imNetz && cgatt == 0 && at("AT+CGATT=1", 30000) == ERG_OK) {
    cgatt = 1;
    at("AT+CGREG?");
    cgreg = regStatus(feld("+CGREG:").c_str());
    at("AT+CEREG?");
    cereg = regStatus(feld("+CEREG:").c_str());
  }
  bool lte = cereg == 1 || cereg == 5;
  bool datenNetz = lte || cgreg == 1 || cgreg == 5;
  int cnmp = -1;
  if (imNetz && !lte) {
    at("AT+CNMP?");
    s = feld("+CNMP:");
    if (s.length()) cnmp = s.toInt();
  }

  // Datenverbindung über Kontext 1
  bool kontextDa = false, aktiv = false, aktiviert = false, ipOk = false;
  String apn, ip, aktivFehler;
  if (datenNetz) {
    at("AT+CGDCONT?");
    String kontext = feld("+CGDCONT: 1,");
    kontextDa = kontext.length() > 0;
    apn = inAnfuehrung(kontext, 1);
    at("AT+CGACT?");
    aktiv = feld("+CGACT: 1,") == "1";
    // Auf LTE ist Kontext 1 die Standardverbindung, die nur das Einbuchen schaltet (laut
    // Handbuch darf AT+CGACT sie dort nicht schalten). Auf 2G baut AT+CGACT=1,1 sie auf.
    if (!aktiv && !lte && kontextDa) {
      if (at("AT+CGACT=1,1", 30000) == ERG_OK)
        aktiv = aktiviert = true;
      else
        aktivFehler = endzeile.length() ? endzeile : String("nichts");
    }
    at("AT+CGPADDR=1");
    ip = feld("+CGPADDR: 1,");
    ip.replace("\"", "");
    ipOk = ip.length() > 0 && !ip.startsWith("0.0.0.0");
  }

  // Ping, ohne Antwort noch einmal ohne Namensauflösung, dann die Webseite
  Ping p1, p2;
  Web web;
  if (ipOk || aktiv) {
    ping(PING_NAME, p1);
    if (p1.zurueck == 0) ping(PING_IP, p2);
  }
  if (ipOk || aktiv) webseite(url, web);

  // Netz in Worten: System, Netz, Band
  String system = feldNr(cpsi, 0);
  String mccmnc = feldNr(cpsi, 2);
  const Netz *netz = netzSuchen(mccmnc);
  String netzText = system.length() ? system : String("?");
  if (system == "GSM") netzText += " (2G)";
  if (system == "LTE") netzText += " (4G)";
  if (mccmnc.length() && mccmnc != "000-00") netzText += ", " + mccmnc + (netz ? String(" ") + netz->name : String(""));
  int band = cpsi.indexOf("BAND");
  if (band >= 0) {
    int a = cpsi.lastIndexOf(',', band) + 1;
    int e = cpsi.indexOf(',', band);
    netzText += ", " + cpsi.substring(a, e < 0 ? cpsi.length() : e);
  } else if (system == "GSM") {
    String f = feldNr(cpsi, 5);  // „74 PGSM 900“: Kanal und Band
    int sp = f.indexOf(' ');
    if (sp > 0) netzText += ", " + f.substring(sp + 1);
  }

  leer();
  zeile("---- Zusammenfassung ----");
  zeile("Netz:         %s", netzText.c_str());
  if (!imNetz)
    zeile("Datennetz:    nicht eingebucht");
  else if (!datenNetz)
    zeile("Datennetz:    nicht eingebucht (CGREG %d, CEREG %d, CGATT %d)", cgreg, cereg, cgatt);
  else
    zeile("Datennetz:    eingebucht über %s", lte ? "LTE" : "2G (GPRS/EDGE)");
  if (datenNetz) {
    if (!kontextDa)
      zeile("APN:          Kontext 1 nicht angelegt");
    else
      zeile("APN:          %s", apn.length() ? apn.c_str() : "leer");
    if (ipOk)
      zeile("Verbindung:   %s, IP-Adresse %s", aktiviert ? "eben aufgebaut" : "steht", ip.c_str());
    else if (!kontextDa && !aktiv)
      zeile("Verbindung:   keine, ohne Kontext 1 nicht möglich");
    else if (aktivFehler.length())
      zeile("Verbindung:   keine, AT+CGACT=1,1 meldet %s", aktivFehler.c_str());
    else
      zeile("Verbindung:   %s, keine IP-Adresse", aktiv ? "aktiv" : "keine");
    if (!ipOk && !aktiv) zeile("Ping/Webseite: nicht versucht, ohne Verbindung");
  }
  if (p1.versucht) pingZeile("Ping:         ", p1);
  if (p2.versucht) pingZeile("              ", p2);
  if (web.versucht) {
    if (web.code >= 100 && web.code < 600)
      zeile("Webseite:     HTTP %d %s, %d Bytes in %.1f s%s", web.code, httpText(web.code), web.laenge, web.ms / 1000.0,
            !standard ? "" : web.inhaltOk ? ", Inhalt stimmt" : ", Inhalt unerwartet");
    else if (web.code >= 0)
      zeile("Webseite:     Fehler %d (%s)", web.code, httpText(web.code));
    else
      zeile("Webseite:     %s", web.fehler.c_str());
  }
  zeile("-------------------------");

  bool antwortDa = web.code >= 100 && web.code < 600;
  bool webOk = web.code >= 200 && web.code < 300 && (!standard || web.inhaltOk);
  bool dns = web.code == 603 || web.code == 713 || (p1.versucht && p1.zurueck == 0 && p2.zurueck > 0);
  if (webOk) {
    zeile("Internet geht.");
    if (p1.versucht && p1.zurueck == 0 && p2.zurueck == 0)
      zeile("Der Ping kam nicht zurück, das Netz blockt ihn vielleicht. Für die Falle zählt die Webseite.");
  } else if (antwortDa) {
    zeile("Ein Server antwortet, aber nicht mit der erwarteten Seite: Vorschaltseite des Anbieters?");
    zeile("Datenoption gebucht und schon aktiv?");
  } else if (!imNetz) {
    zeile("Nicht im Netz. Erst !test: SIM, Empfang, Netz.");
  } else if (!datenNetz) {
    zeile("Im Netz, aber nicht im Datennetz. Datenoption aktiv? 1 bis 2 Minuten warten, dann noch einmal.");
  } else if (!ipOk) {
    zeile("Keine Datenverbindung. Meist fehlt der APN. So setzen (bleibt im Modem gespeichert):");
    if (netz)
      zeile("  AT+CGDCONT=1,\"IP\",\"%s\"   (üblich im Netz der %s%s, Zweitmarken teils anders)", netz->apn, netz->name,
            !strcmp(netz->name, "Telekom") ? ", auch congstar" : "");
    else
      zeile("  AT+CGDCONT=1,\"IP\",\"<APN laut Anbieter>\"");
    zeile(lte ? "  dann AT+CFUN=4 und AT+CFUN=1 (bucht neu ein), danach !internet"
              : "  dann AT+CFUN=4 und AT+CFUN=1 (bucht neu ein, vielleicht auch ins LTE-Netz), danach !test und !internet");
  } else if (dns) {
    zeile("Die Verbindung steht (Ping auf %s kam zurück), aber die Namensauflösung (DNS) geht nicht.", PING_IP);
  } else {
    zeile("Die Verbindung steht (IP-Adresse), aber die Webseite kam nicht. Datenoption aktiv?");
  }
  if (imNetz && !lte) {
    zeile("Nur 2G: SMS und kleine Bilder gehen, aber langsam. Für LTE: Empfang (!test), Antenne am LTE-Anschluss?");
    if (cnmp == 13) zeile("Das Modem ist auf nur GSM gestellt. Automatisch: AT+CNMP=2 (bleibt gespeichert).");
  }
  if (aktiviert) zeile("Die Datenverbindung bleibt aufgebaut, trennen mit AT+CGACT=0,1.");
  leer();
}

static void eigenerBefehl(char *z) {
  protokoll('!', z + 1);
  char *name = z + 1;
  char *arg = name;
  while (*arg && *arg != ' ') {
    *arg = tolower((unsigned char)*arg);
    arg++;
  }
  if (*arg) *arg++ = 0;
  while (*arg == ' ') arg++;
  if (!strcmp(name, "hilfe") || !strcmp(name, "h") || !strcmp(name, "?") || !*name) hilfe();
  else if (!strcmp(name, "test")) befehlTest();
  else if (!strcmp(name, "internet")) befehlInternet(arg);
  else if (!strcmp(name, "ein")) befehlEin();
  else if (!strcmp(name, "aus")) befehlAus();
  else if (!strcmp(name, "pwr")) befehlPwr(arg);
  else if (!strcmp(name, "sms")) befehlSms(arg);
  else if (!strcmp(name, "schlaf")) befehlSchlaf();
  else if (!strcmp(name, "wach")) befehlWach();
  else if (!strcmp(name, "dtr")) {
    if (*arg == '0' || *arg == '1') {
      if (dtrSetzen(*arg == '1')) hinweis("DTR %s", dtrHigh ? "High" : "Low");
    } else {
      hinweis("So: !dtr 0 oder !dtr 1");
    }
  } else if (!strcmp(name, "ri")) befehlRi();
  else if (!strcmp(name, "suche")) befehlSuche();
  else if (!strcmp(name, "baud")) befehlBaud(arg);
  else if (!strcmp(name, "5v")) befehl5v(arg);
  else if (!strcmp(name, "status")) befehlStatus();
  else hinweis("unbekannt: !%s, siehe !hilfe", name);
}

// ---------------------------------------------------------------------------------------------
// Konsole

static uint8_t escFolge = 0;  // 1 = nach ESC, 2 = in einer Folge ESC [ … (Pfeiltasten)
static bool nachCR = false;

static void smsAbbrechen() {
  ausgabeVor();
  eingabeLaenge = 0;
  modem.write(0x1B);
  protokoll('>', "<ESC>", "SMS abgebrochen");
  smsText = false;
}

static void zeileAbschicken(char ende) {
  char zeileText[sizeof eingabe];
  memcpy(zeileText, eingabe, eingabeLaenge);
  zeileText[eingabeLaenge] = 0;
  ausgabeVor();  // getippte Zeile durch die Protokollzeile ersetzen
  eingabeLaenge = 0;

  if (smsText) {  // Text nach dem Prompt „> “: Enter = neue Zeile im SMS-Text, Strg+Z = senden
    char text[sizeof eingabe];
    nachAscii(zeileText, text, sizeof text);
    protokoll('>', text, ende == 0x1A ? "Strg+Z sendet" : "Zeilenumbruch in der SMS");
    modem.print(text);
    modem.write(ende);
    echoMerken(text);
    if (ende == 0x1A) {
      smsText = false;
      nutzerOffen = true;
      nutzerSeit = millis();
    }
    return;
  }

  char *z = zeileText;
  while (*z == ' ') z++;
  size_t n = strlen(z);
  while (n && z[n - 1] == ' ') z[--n] = 0;
  if (!*z) {
    Serial.print("\r\n");
    return;
  }
  if (*z == '!') {
    eigenerBefehl(z);
    return;
  }
  senden(z, true);
  nutzerOffen = true;
  nutzerSeit = millis();
}

static void konsoleLesen() {
  while (Serial.available()) {
    int c = Serial.read();
    if (escFolge == 1) {
      escFolge = (c == '[' || c == 'O') ? 2 : 0;
      continue;
    }
    if (escFolge == 2) {
      if (c >= 0x40 && c <= 0x7E) escFolge = 0;
      continue;
    }
    if (c == '\n' && nachCR) {  // Enter schickt \r\n
      nachCR = false;
      continue;
    }
    nachCR = c == '\r';
    switch (c) {
      case '\r':
      case '\n':
        zeileAbschicken('\r');
        break;
      case 0x1A:  // Strg+Z
        if (smsText) zeileAbschicken(0x1A);
        break;
      case 0x1B:  // ESC
        if (smsText) smsAbbrechen();
        else escFolge = 1;
        break;
      case 0x03:  // Strg+C: Eingabe verwerfen (pio device monitor beendet sich damit selbst)
        ausgabeVor();
        eingabeLaenge = 0;
        break;
      case 0x08:
      case 0x7F:  // Rückschritt, ganze UTF-8-Zeichen
        if (eingabeLaenge) {
          ausgabeVor();
          do eingabeLaenge--;
          while (eingabeLaenge && (eingabe[eingabeLaenge] & 0xC0) == 0x80);
          ausgabeNach();
        }
        break;
      default:
        if (c >= 0x20 && eingabeLaenge < sizeof eingabe - 1) {
          eingabe[eingabeLaenge++] = (char)c;
          Serial.write((uint8_t)c);
        }
    }
  }
}

// ---------------------------------------------------------------------------------------------

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  for (uint32_t t0 = millis(); !Serial && millis() - t0 < 3000;) delay(10);  // auf den Monitor warten
#endif

  // Ruhezustand: PWR losgelassen, DTR Low (wach), 5V_MODEM aus
#if PIN_MODEM_PWR >= 0
  digitalWrite(PIN_MODEM_PWR, LOW);
  pinMode(PIN_MODEM_PWR, OUTPUT);
#endif
#if PIN_MODEM_DTR >= 0
  digitalWrite(PIN_MODEM_DTR, LOW);
  pinMode(PIN_MODEM_DTR, OUTPUT);
#endif
#if PIN_MODEM_EN >= 0
  digitalWrite(PIN_MODEM_EN, LOW);
  pinMode(PIN_MODEM_EN, OUTPUT);
#endif
#if PIN_LED_RGB >= 0
  neopixelWrite(PIN_LED_RGB, 0, 0, 0);
#endif

  pinMode(PIN_MODEM_RI, PIN_MODEM_RI_MODUS);
  riPegel = digitalRead(PIN_MODEM_RI);
  if (riPegel == 0) riLowSeit = esp_timer_get_time();
  attachInterrupt(digitalPinToInterrupt(PIN_MODEM_RI), riFlanke, CHANGE);

  modem.setRxBufferSize(2048);
  modem.begin(modemBaud, SERIAL_8N1, PIN_MODEM_RX, PIN_MODEM_TX);

  leer();
  zeile("Modemtest (docs/15, docs/06 Schritt 27), %s", PINS_NAME);
  zeile("Enter schickt die Zeile ans Modem (z. B. AT+CSQ), !hilfe zeigt die eigenen Befehle.");

#if defined(EXP_ADRESSE)
  Wire.begin(PIN_SDA, PIN_SCL, 100000);
  expanderOk = pwrSetzen(false) && dtrSetzen(false);
  if (!expanderOk) hinweis("Port-Expander 0x%02X antwortet nicht: PWR und DTR gehen nicht", EXP_ADRESSE);
#endif
  hinweis("Modem an UART1: TX GPIO %d, RX GPIO %d, %lu Baud; RI an GPIO %d ist %s", PIN_MODEM_TX, PIN_MODEM_RX,
          (unsigned long)modemBaud, PIN_MODEM_RI, riPegel ? "High" : "Low");
#if PIN_MODEM_EN >= 0
  hinweis("5V_MODEM ist aus. Einschalten mit !ein");
#else
  if (antwortet(2)) {
    hinweis("Modem antwortet. Grundtest: !test");
    at("AT+CMEE=2");  // Fehler als Text (wird nicht gespeichert)
  } else {
    hinweis("Modem antwortet noch nicht. Startet es gerade, meldet es sich nach ca. 8 s; sonst !test oder !ein");
  }
#endif
}

void loop() {
  konsoleLesen();
  bedienen();
  if (nutzerOffen && millis() - nutzerSeit > 20000) nutzerOffen = false;
  if (smsPlatz >= 0 && !nutzerOffen && !smsText) neueSmsLesen();
  delay(1);
}
