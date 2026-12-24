// Ersatzweg über das Modem, siehe notweg.h

#include "notweg.h"

#include <Arduino.h>
#include <Preferences.h>
#include <esp_system.h>
#include <stdarg.h>

#include <modemsms.h>

#include "fernupdate.h"
#include "kamera.h"
#include "leser.h"

#include "../../modemtest/src/pins.h"

#if defined(EXP_ADRESSE)
#include <Wire.h>
#endif

namespace notweg {

static const char *STANDARD_APN = "internet.telekom";      // die SIM im Vortest (congstar, Telekom-Netz)
static const uint32_t HINWEIS_PAUSE_MS = 6 * 3600000UL;    // „Kein WLAN“ höchstens so oft
static const uint32_t TEST_MAX_MS = 4 * 60000UL;
static const uint32_t LTE_STUMM_MS = 2 * 60000UL;          // so lange kein Server über LTE: Chips per SMS
static const int UNKLAR_MAX = 3;                           // Fang ohne Bestätigung: so oft noch einmal
static const uint32_t SMS_PAUSE_MS[] = {30000, 60000, 120000, 300000, 600000};  // nach Fehlern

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

// ---------------------------------------------------------------------------------------------
// UART und Pins

static HardwareSerial &uart = Serial2;  // Serial1 hat der Chipleser
static void (*bedienen)() = nullptr;
static bool roh = false;

#if defined(EXP_ADRESSE)
// Port-Expander der Platine auf einem eigenen I²C-Bus, Wire gehört der Kamera. Erst das Ausgangsregister
// (0x02), dann die Richtung (0x06, 0 = Ausgang): Nach dem Einschalten steht das Ausgangsregister auf
// 0xFF, sonst ginge PWR kurz auf High. Die anderen Bits bleiben, wie sie sind.
static bool exp_lesen(uint8_t reg, uint8_t &wert) {
  Wire1.beginTransmission(EXP_ADRESSE);
  Wire1.write(reg);
  if (Wire1.endTransmission(false) != 0) return false;
  if (Wire1.requestFrom((uint8_t)EXP_ADRESSE, (uint8_t)1) != 1) return false;
  wert = Wire1.read();
  return true;
}

static bool exp_schreiben(uint8_t reg, uint8_t wert) {
  Wire1.beginTransmission(EXP_ADRESSE);
  Wire1.write(reg);
  Wire1.write(wert);
  return Wire1.endTransmission() == 0;
}

static bool exp_bit(uint8_t bit, bool high) {
  uint8_t aus, richtung;
  if (!exp_lesen(0x02, aus) || !exp_lesen(0x06, richtung)) return false;
  aus = high ? (aus | (1 << bit)) : (aus & ~(1 << bit));
  if (!exp_schreiben(0x02, aus)) return false;
  return !(richtung & (1 << bit)) || exp_schreiben(0x06, richtung & ~(1 << bit));
}
#endif

static bool pwr_setzen(bool gedrueckt) {
#if PIN_MODEM_PWR >= 0
  digitalWrite(PIN_MODEM_PWR, gedrueckt ? HIGH : LOW);
  return true;
#else
  return exp_bit(EXP_MODEM_PWR, gedrueckt);
#endif
}

class Hat : public modemsms::Leitung {
 public:
  void schreiben(const char *p, size_t n) override { uart.write((const uint8_t *)p, n); }
  int lesen() override { return uart.read(); }
  uint32_t ms() override { return millis(); }
  void ruhen(uint32_t ms) override {
    const uint32_t t0 = millis();
    do {
      bedienen();
      delay(1);
    } while (millis() - t0 < ms);
  }

  bool strom(bool an) override {
    bool frisch = false;
#if PIN_MODEM_EN >= 0
    if (an && !an_) {
      // PWR losgelassen und DTR Low (wach), bevor das HAT Strom bekommt
      if (!exp_bit(EXP_MODEM_PWR, false) || !exp_bit(EXP_MODEM_DTR, false))
        notweg::zeile("Modem: Port-Expander antwortet nicht, PWR geht nicht");
      frisch = true;
    }
    digitalWrite(PIN_MODEM_EN, an ? HIGH : LOW);
    an_ = an;
#endif
    if (an && !uart_an_) {
      uart.setRxBufferSize(8192);  // 90 ms bei 921600 Baud
      uart.begin(modemsms::BAUD_START, SERIAL_8N1, PIN_MODEM_RX, PIN_MODEM_TX);
      uart_an_ = true;
    }
#if PIN_MODEM_EN >= 0
    if (!an && uart_an_) {  // keinen Strom über TX ins ausgeschaltete HAT
      uart.end();
      pinMode(PIN_MODEM_TX, INPUT);
      uart_an_ = false;
    }
#endif
    return frisch;
  }

  // Ohne bedienen(): Hält beim Einschalten etwas auf, dürfen es nie 2,5 s werden (schaltet aus). Der
  // Chipleser hat Platz für gut 1 s.
  void pwr(uint32_t ms) override {
    notweg::zeile("Modem: PWR %lu ms", (unsigned long)ms);
    if (!pwr_setzen(true)) notweg::zeile("Modem: Port-Expander antwortet nicht, PWR geht nicht");
    delay(ms);
    pwr_setzen(false);
  }

  bool baud(uint32_t rate) override {
    if (!uart_an_) return false;
    uart.flush();
    uart.updateBaudRate(rate);
    return true;
  }

  void zeile(const char *z, bool vom_modem) override {
    if (roh) notweg::zeile("  Modem %c %s", vom_modem ? '<' : '>', z);
  }
  void hinweis(const char *text) override { notweg::zeile("%s", text); }

 private:
#if PIN_MODEM_EN >= 0
  bool an_ = false;
#endif
  bool uart_an_ = false;
};

static Hat hat;
static modemsms::Modem modem_(hat);

modemsms::Modem &modem() { return modem_; }

// ---------------------------------------------------------------------------------------------
// Zustand

static Preferences nvs;
static char nummer[20] = "";
static char apn[40] = "";      // leer = Standard, nur wenn das Modem noch keinen hat
static bool erlaubt = true;    // „modem aus“

static const char *falle_name = "";
static sichtungen::Liste *chips = nullptr;
static smsweg::Ereignisse *ereignisse = nullptr;
static smsweg::Meldung *meldung = nullptr;
static smsweg::Umschalter schalter;
static smsweg::Konto konto;

static bool weg = false;             // kein WLAN, der Ersatzweg gilt
static bool internet_an = false;     // der Fallenserver steht im Internet
static bool war_bereit = false;
static bool lte_ging = false;        // in diesem Ausfall schon einmal
static uint32_t lte_zuletzt = 0;     // der Server hat geantwortet, sonst seit wann es ginge
static bool angekuendigt = false;    // Konsole
static const char *grund_alt = nullptr;
static bool test = false;
static uint32_t test_seit = 0;
static bool server_war_da = false;   // seit dem Start schon einmal
static bool hinweis_offen = false;
static bool hinweis_je = false;
static uint32_t hinweis_ms = 0;
static bool status_offen = false;
static int fehler_in_folge = 0, unklar_in_folge = 0;
static uint32_t gesperrt_seit = 0, gesperrt_ms = 0;
static bool grenze_gemeldet = false;

static void apn_uebernehmen() { modem_.apn(apn[0] ? apn : STANDARD_APN, apn[0] != '\0'); }

void starten(smsweg::Ereignisse *e, sichtungen::Liste *c, const char *name, void (*b)()) {
  static smsweg::Meldung m(*e, *c);
  meldung = &m;
  ereignisse = e;
  chips = c;
  falle_name = name;
  bedienen = b;
  nvs.begin("modem", false);
  if (nvs.isKey("nummer")) nvs.getString("nummer", nummer, sizeof nummer);
  if (nvs.isKey("apn")) nvs.getString("apn", apn, sizeof apn);
  erlaubt = nvs.getBool("an", true);
  modem_.nummer(nummer);
  apn_uebernehmen();
#if defined(EXP_ADRESSE)
  Wire1.begin(PIN_SDA, PIN_SCL, 100000);
#endif
}

void server_antwortet() {
  schalter.server_antwortet();
  server_war_da = true;
}

void server_ueber_lte() {
  if (!lte_ging) zeile("Die Falle ist jetzt über das Handynetz mit dem Fallenserver verbunden");
  lte_ging = true;
  lte_zuletzt = millis();
}

void internet(bool an) { internet_an = an; }
bool lte() { return internet_an && weg && modem_.bereit() && !test; }
int rssi() { return modem_.empfang() < 0 ? 0 : 2 * modem_.empfang() - 113; }
bool sms_geht() { return nummer[0] != '\0'; }

static bool lte_geht() { return internet_an && lte_ging && millis() - lte_zuletzt < LTE_STUMM_MS; }

bool testet() { return test; }
bool modem_aus() { return modem_.aus(); }

Anzeige anzeige() {
  if (modem_.aus()) return Anzeige::KEINE;
  if (modem_.bereit()) return Anzeige::BEREIT;
  return modem_.zustand() == modemsms::Zustand::FEHLER ? Anzeige::FEHLER : Anzeige::STARTET;
}

// Warum das Modem trotz fehlendem WLAN aus bleibt. nullptr: nichts spricht dagegen
static const char *hindernis() {
  if (!nummer[0] && !internet_an) return "keine Handynummer gespeichert (modem nummer +49...)";
  if (!erlaubt && !test) return "mit „modem aus“ abgeschaltet";
  // Im Probelauf startet der ESP32 vielleicht hart neu, auf der Platine verlöre das Modem den Strom
  if (fernupdate::probelauf()) return "die neue Firmware läuft noch auf Probe";
  return nullptr;
}

// ---------------------------------------------------------------------------------------------
// Senden

static void status_text(bool wlan) {
  char s[80], d[32];
  meldung->beginnen(falle_name);
  meldung->satz(lte_geht()    ? "Über das Handynetz mit der App verbunden."
                : wlan        ? "WLAN da, aber kein Kontakt zum Server."
                : internet_an ? "Kein Kontakt zum Server."
                              : "Kein WLAN.");
  if (*modemsms::empfang_text(modem_.empfang())) {
    snprintf(s, sizeof s, "Handynetz %s.", modemsms::empfang_text(modem_.empfang()));
    meldung->satz(s);
  }
  smsweg::dauer_text(d, sizeof d, millis());
  snprintf(s, sizeof s, "Läuft seit %s.", d);
  meldung->satz(s);
  if (const sichtungen::Sichtung *c = chips->letzte()) {
    smsweg::alter_text(d, sizeof d, millis() - c->letzte_ms);
    snprintf(s, sizeof s, "Letzter Chip %.3s %s%s, %s.", c->nummer, c->nummer + 3, c->test ? " (Test)" : "", d);
    meldung->satz(s);
  } else {
    meldung->satz("Noch kein Chip gelesen.");
  }
  meldung->satz("Testversion, die Tür schließt nicht.");
  if (!kamera::bereit()) meldung->satz("Kamera geht nicht.");
}

// Schickt, was in meldung steht. true: raus (oder vermutlich raus)
static bool abschicken() {
  const uint32_t t0 = millis();
  const modemsms::Senden r = modem_.senden(meldung->text());
  if (r != modemsms::Senden::FEHLER) konto.gesendet(millis());  // UNKLAR kostet vielleicht auch
  if (r == modemsms::Senden::OK) {
    zeile("SMS gesendet (%lu ms): %s", (unsigned long)(millis() - t0), meldung->text());
    fehler_in_folge = unklar_in_folge = 0;
    gesperrt_ms = 0;
    return true;
  }
  zeile("SMS nicht bestätigt (%s): %s", modem_.fehler(), meldung->text());
  // Unklar: Einen Fang lieber doppelt melden als gar nicht, alles andere nicht noch einmal
  if (r == modemsms::Senden::UNKLAR && (!meldung->fang() || ++unklar_in_folge >= UNKLAR_MAX)) {
    unklar_in_folge = 0;
    return true;
  }
  const int stufen = sizeof SMS_PAUSE_MS / sizeof SMS_PAUSE_MS[0];
  gesperrt_ms = SMS_PAUSE_MS[fehler_in_folge < stufen ? fehler_in_folge : stufen - 1];
  gesperrt_seit = millis();
  fehler_in_folge++;
  return false;
}

static void sms_senden(bool wlan) {
  if (gesperrt_ms && millis() - gesperrt_seit < gesperrt_ms) return;
  const uint32_t jetzt = millis();
  meldung->beginnen(falle_name);
  // Läuft die Web-App über das Handynetz, hat der Server die Chips. Ein Fang geht immer auch per SMS.
  const int n = meldung->offenes(jetzt, !internet_an || millis() - lte_zuletzt > LTE_STUMM_MS);
  bool mit_hinweis = false, mit_status = false;
  if (n || (hinweis_offen && !status_offen)) {
    mit_hinweis = hinweis_offen &&
                  meldung->satz(internet_an ? "Über das WLAN geht es gerade nicht, die Falle nutzt jetzt das Handynetz."
                                            : "Kein WLAN, Meldungen kommen jetzt per SMS.");
  } else if (status_offen) {
    status_text(wlan);
    mit_status = true;
  } else {
    return;
  }
  if (!konto.darf(meldung->fang(), jetzt)) {
    if (!grenze_gemeldet) zeile("Grenze von %d SMS je Stunde erreicht, der Rest wartet", smsweg::SMS_JE_STUNDE);
    grenze_gemeldet = true;
    return;
  }
  grenze_gemeldet = false;
  if (!abschicken()) return;
  meldung->erledigt(jetzt);
  if (mit_status) status_offen = false;
  if (mit_hinweis || mit_status) {  // die Antwort auf „status“ sagt es auch
    hinweis_offen = false;
    hinweis_je = true;
    hinweis_ms = jetzt;
  }
}

static void test_senden() {
  if (modem_.bereit()) {
    meldung->beginnen(falle_name);
    meldung->satz("Test, SMS von der Falle kommen an.");
    if (konto.darf(false, millis())) {
      char k[16];
      smsweg::nummer_kurz(nummer, k, sizeof k);
      zeile("SMS-Test an %s: %s", k, modem_.senden(meldung->text()) == modemsms::Senden::OK ? "gesendet" : modem_.fehler());
      konto.gesendet(millis());
    } else {
      zeile("SMS-Test: Grenze von %d SMS je Stunde erreicht", smsweg::SMS_JE_STUNDE);
    }
    test = false;
  } else if (modem_.zustand() == modemsms::Zustand::FEHLER) {
    zeile("SMS-Test gescheitert: %s", modem_.fehler());
    test = false;
  } else if (millis() - test_seit > TEST_MAX_MS) {
    zeile("SMS-Test gescheitert: Modem %s, nach %lu min aufgegeben", modemsms::zustand_text(modem_.zustand()),
          (unsigned long)(TEST_MAX_MS / 60000));
    test = false;
  }
}

static void eingang_lesen() {
  char t[40];
  while (modem_.eingang(t, sizeof t)) {
    char *e = t + strlen(t);
    while (e > t && (e[-1] == ' ' || e[-1] == '.' || e[-1] == '!')) *--e = '\0';
    // Unbekanntes nicht beantworten: Antwortet am anderen Ende ein Automat, schrieben sich beide endlos
    if (!strcasecmp(t, "status")) {
      zeile("SMS erhalten: status");
      status_offen = true;
    } else {
      zeile("SMS erhalten, kenne ich nicht: %s", t);
    }
  }
}

void takt(bool wlan) {
  const bool jetzt_weg = schalter.takt(wlan, millis());
  if (jetzt_weg != weg) {
    weg = jetzt_weg;
    if (weg) {
      // Nach einem Absturz ohne WLAN nicht jedes Mal eine SMS schicken, sie kosten Geld
      hinweis_offen = (server_war_da || esp_reset_reason() == ESP_RST_POWERON) &&
                      (!hinweis_je || millis() - hinweis_ms >= HINWEIS_PAUSE_MS);
      fehler_in_folge = unklar_in_folge = 0;
      gesperrt_ms = 0;
      lte_ging = false;
    } else {
      if (angekuendigt) zeile("Der Fallenserver antwortet wieder über das WLAN, das Modem geht aus");
      ereignisse->sms_vorbei();
      status_offen = hinweis_offen = false;
    }
    angekuendigt = false;
    grund_alt = nullptr;
  }
  if (test && !nummer[0]) {
    zeile("SMS-Test geht nicht: keine Handynummer gespeichert (modem nummer +49...)");
    test = false;
  }
  const char *grund = hindernis();
  if (weg && grund && grund != grund_alt) zeile("Kein WLAN. Das Modem bleibt aus: %s", grund);
  if (weg && !grund && !angekuendigt) {
    if (internet_an)
      zeile("Seit %lu s kein Kontakt über das WLAN: Die Falle nimmt jetzt das Handynetz%s",
            (unsigned long)(smsweg::WARTEN_MS / 1000), nummer[0] ? "" : " (ohne Handynummer keine SMS)");
    else
      zeile("Kein WLAN seit %lu s: Die Falle meldet sich jetzt per SMS", (unsigned long)(smsweg::WARTEN_MS / 1000));
    angekuendigt = true;
  }
  grund_alt = grund;
  if (grund && test) {
    zeile("SMS-Test geht nicht: %s", grund);
    test = false;
  }

  modem_.soll(!grund && (weg || test));
  modem_.schritt();
  if (modem_.bereit() && !war_bereit) lte_zuletzt = millis();
  war_bereit = modem_.bereit();
  if (modem_.bereit()) eingang_lesen();
  if (test) return test_senden();
  if (weg && modem_.bereit() && nummer[0]) sms_senden(wlan);
}

// ---------------------------------------------------------------------------------------------
// Konsole

void zeigen() {
  char k[16];
  smsweg::nummer_kurz(nummer, k, sizeof k);
  zeile("Ersatzweg %s: %s, Handynummer %s, Modem %s%s%s", internet_an ? "Handynetz und SMS" : "SMS",
        !erlaubt ? "abgeschaltet" : weg ? "aktiv" : "bereit für Ausfall", k, modemsms::zustand_text(modem_.zustand()), *modemsms::empfang_text(modem_.empfang()) ? ", Empfang " : "",
        modemsms::empfang_text(modem_.empfang()));
  if (modem_.fehler()[0]) zeile("  letzter Fehler: %s", modem_.fehler());
  if (modem_.netz_fehler()[0]) zeile("  Internet über das Modem: %s", modem_.netz_fehler());
  if (modem_.fremde()) zeile("  %d SMS anderer Absender auf der SIM, sie bleiben liegen", modem_.fremde());
}

void befehl(const char *a) {
  if (!*a) {
    zeigen();
    zeile("  APN %s%s", apn[0] ? apn : STANDARD_APN, apn[0] ? "" : " (nur falls das Modem noch keinen hat)");
  } else if (!strcmp(a, "nummer loeschen")) {
    nummer[0] = '\0';
    nvs.putString("nummer", "");
    modem_.nummer("");
    zeile("Handynummer gelöscht, es gehen keine SMS mehr hinaus.");
  } else if (!strncmp(a, "nummer ", 7)) {
    char n[20];
    if (!smsweg::nummer_ordnen(a + 7, n, sizeof n)) {
      zeile("Das ist keine Handynummer. Form: modem nummer +49... (oder 01...)");
      return;
    }
    snprintf(nummer, sizeof nummer, "%s", n);
    nvs.putString("nummer", nummer);
    modem_.nummer(nummer);
    char k[16];
    smsweg::nummer_kurz(nummer, k, sizeof k);
    zeile("Handynummer %s gespeichert. „modem test“ schickt eine SMS dorthin.", k);
  } else if (!strcmp(a, "test")) {
    test = true;
    test_seit = millis();
    zeile("SMS-Test: starte das Modem, das dauert bis zu einer Minute");
  } else if (!strcmp(a, "an") || !strcmp(a, "aus")) {
    erlaubt = !strcmp(a, "an");
    nvs.putBool("an", erlaubt);
    zeile("Ersatzweg über das Modem %s", erlaubt ? "an: startet nach 60 s ohne WLAN" : "abgeschaltet, auch nach einem Neustart");
  } else if (!strcmp(a, "apn auto")) {
    apn[0] = '\0';
    nvs.putString("apn", "");
    apn_uebernehmen();
    zeile("APN %s, nur falls das Modem noch keinen hat", STANDARD_APN);
  } else if (!strncmp(a, "apn ", 4)) {
    const char *n = a + 4;
    bool gut = *n && strlen(n) < sizeof apn;
    for (const char *p = n; *p; p++) gut = gut && (isalnum((unsigned char)*p) || *p == '.' || *p == '-');
    if (!gut) {
      zeile("Das ist kein APN: Buchstaben, Ziffern, Punkt und Bindestrich, z. B. modem apn internet.telekom");
      return;
    }
    snprintf(apn, sizeof apn, "%s", n);
    nvs.putString("apn", apn);
    apn_uebernehmen();
    zeile("APN %s gespeichert, gilt ab dem nächsten Start des Modems", apn);
  } else if (!strcmp(a, "roh an") || !strcmp(a, "roh aus")) {
    roh = !strcmp(a, "roh an");
    zeile("Zeilen vom und zum Modem: %s", roh ? "an (darin steht auch die Handynummer)" : "aus");
  } else {
    zeile("modem | modem nummer <+49...>|loeschen | modem test | modem an|aus | modem apn <Name>|auto | modem roh an|aus");
  }
}

}  // namespace notweg
