// Tests des Ersatzwegs über das Modem, ohne Hardware: pio test -e native
// Das nachgebildete Modem verhält sich wie das A7670E am Steckbrett (docs/06 Schritt 27, 11.12.2026):
// startet erst mit PWR, antwortet 9 s danach, „SMS DONE“ nach 11 s, Prompt als ganze Zeile.
#include <modemsms.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

#include <algorithm>
#include <deque>
#include <map>
#include <string>
#include <vector>

using namespace modemsms;

namespace {

const char *const ICH = "+491701234567";

struct Post {
  std::string von, text;
};

class SimModem : public Leitung {
 public:
  // Einstellungen je Test
  bool hat_strom = true;          // Steckbrett: eigenes Netzteil. Platine: false, 5 V schaltet der ESP32
  bool startet_mit_strom = false; // laut Schaltplan des HATs, am Steckbrett war es nicht so
  bool taub = false;              // antwortet nie (RX und TX vertauscht)
  std::string cpin = "READY";
  std::string apn;                // ab Werk leer
  uint32_t netz_nach_ms = 5000;   // nach dem Start bzw. nach CFUN=1
  bool ohne_netz = false;
  bool nur_ps = false;            // CREG 0, CEREG 1
  int cmgs_fehler = 0;            // so viele SMS mit +CMS ERROR ablehnen
  bool cmgs_schweigt = false;     // nach dem Text kommt nichts mehr
  bool kein_prompt = false;
  bool prompt_als_zeile = true;
  bool cpof_geht = true;
  bool kann_baud = false;         // der ESP32 stellt seine UART um
  bool schnell_kaputt = false;    // bei 921600 Baud kommt nichts Brauchbares an
  int cipopen_fehler = 0;         // „+CIPOPEN: 0,10“
  bool netopen_fehler = false;
  bool stirbt_beim_senden = false;  // startet zwischen „OK“ und „+CIPSEND: …“ von selbst neu
  bool stirbt_beim_verbinden = false;
  int sendepuffer = 1 << 20;      // so viel nimmt das Modem an, dann „+CIPSEND: 0,n,0“
  bool meldung_verschluckt = false;  // „+CIPRXGET: 1,0“ geht verloren
  bool ok_nach_cipsend = false;   // Reihenfolge vertauscht

  // Zustand
  bool an = false, hoch = false;
  uint32_t start = 0, netz_ab = 0;
  bool echo = true, textmodus = false;
  std::map<int, Post> sim;
  std::vector<std::string> gesendet, befehle, hinweise;
  std::vector<uint32_t> pwr_ms;
  int cfun = 1, apn_gesetzt = 0;
  bool strom_hart_weg = false;    // Strom weg, während es lief: das darf nie passieren
  std::string an_nummer;
  uint32_t modem_baud = 115200, esp_baud = 115200;
  bool netz_offen = false, socket = false, holen_selbst = false;
  int netopen_n = 0, cipopen_n = 0;
  std::string ziel, hoch_daten;       // was beim Server ankam
  std::string runter;                 // liegt im Modem, noch nicht abgeholt
  bool echo_server = false;           // schickt alles zurück

  // Leitung
  void schreiben(const char *p, size_t n) override {
    for (size_t i = 0; i < n; i++)
      if (lesbar()) byte(p[i]);
  }
  bool baud(uint32_t rate) override {
    if (!kann_baud) return false;
    esp_baud = rate;
    return true;
  }
  bool lesbar() const { return esp_baud == modem_baud && !(schnell_kaputt && modem_baud != 115200); }
  int lesen() override {
    takt();
    if (aus.empty() || aus.front().first > jetzt) return -1;
    const int c = (uint8_t)aus.front().second;
    aus.pop_front();
    return lesbar() ? c : 0x7F;
  }
  uint32_t ms() override { return (uint32_t)jetzt; }
  void ruhen(uint32_t ms) override {
    jetzt += ms ? ms : 1;
    takt();
  }
  bool strom(bool ein) override {
    if (hat_strom && eigenes_netzteil) return false;
    const bool frisch = ein && !hat_strom;
    if (!ein && an) strom_hart_weg = true;
    hat_strom = ein;
    if (!ein) an = hoch = false;
    if (frisch && startet_mit_strom) einschalten();
    return frisch;
  }
  void pwr(uint32_t ms) override {
    pwr_ms.push_back(ms);
    jetzt += ms;
    if (!an && hat_strom && ms >= 50) einschalten();
    else if (an && ms >= 2500) an = hoch = false;
  }
  void hinweis(const char *t) override { hinweise.push_back(t); }

  void sms_kommt(const std::string &von, const std::string &text) {
    int platz = 0;
    while (sim.count(platz)) platz++;
    sim[platz] = {von, text};
    if (hoch) antwort("+CMTI: \"SM\"," + std::to_string(platz));
  }
  void server_schickt(const std::string &d) {
    runter += d;
    if (!meldung_verschluckt) antwort("+CIPRXGET: 1,0");
  }
  void server_legt_auf() {
    socket = false;
    antwort("+IPCLOSE: 0,1");
  }
  void neustart() {  // von sich aus, z. B. nach einem Spannungseinbruch
    an = false;
    einschalten();
  }
  bool gab_hinweis(const char *teil) const {
    for (const auto &h : hinweise)
      if (h.find(teil) != std::string::npos) return true;
    return false;
  }
  int anzahl(const char *b) const {
    int n = 0;
    for (const auto &x : befehle) n += x == b;
    return n;
  }

  bool eigenes_netzteil = true;
  uint64_t jetzt = 1000;

 private:
  std::deque<std::pair<uint64_t, char>> aus;
  std::string zeile;
  bool sms_text = false, sms_done = false;
  int netz_rest = 0, netz_soll = 0;
  uint64_t stirbt_um = 0;
  std::string paket;

  void einschalten() {
    an = true;
    hoch = false;
    echo = true;
    textmodus = false;
    sms_text = sms_done = false;
    modem_baud = 115200;
    netz_offen = socket = holen_selbst = false;
    netz_rest = 0;
    runter.clear();
    zeile.clear();
    aus.clear();
    start = ms();
    netz_ab = start + 9000 + netz_nach_ms;
  }
  void takt() {
    if (stirbt_um && jetzt >= stirbt_um) {
      stirbt_um = 0;
      stirbt_beim_senden = stirbt_beim_verbinden = false;
      neustart();
    }
    if (an && !hoch && ms() - start >= 8000) {
      hoch = true;
      if (!taub) antwort("*ATREADY: 1");
    }
    if (hoch && !sms_done && ms() - start >= 11200) {
      sms_done = true;
      if (!taub) antwort("SMS DONE");
    }
  }
  void antwort(const std::string &s, uint32_t nach = 2) {
    uint64_t t = jetzt + nach;
    for (char c : "\r\n" + s + "\r\n") aus.push_back({t, c});
  }
  bool im_netz() { return cfun == 1 && !ohne_netz && ms() >= netz_ab; }

  void byte(char c) {
    if (!an || !hoch || ms() - start < 9000 || taub) return;
    if (netz_rest) {
      paket += c;
      if (--netz_rest) return;
      const int an_genommen = std::min(netz_soll, sendepuffer);
      sendepuffer -= an_genommen;
      hoch_daten += paket.substr(0, an_genommen);
      const std::string q = "+CIPSEND: 0," + std::to_string(netz_soll) + "," + std::to_string(an_genommen);
      if (ok_nach_cipsend) antwort(q, 40), antwort("OK", 60);
      else antwort("OK", 5), antwort(q, 40);
      if (stirbt_beim_senden) stirbt_um = jetzt + 20;
      if (echo_server) server_schickt(paket.substr(0, an_genommen));
      return;
    }
    if (sms_text) {
      if (c == 0x1B) {
        sms_text = false;
        antwort("OK");
      } else if (c == 0x1A) {
        sms_text = false;
        const std::string text = zeile;
        zeile.clear();
        if (cmgs_schweigt) return;
        if (cmgs_fehler > 0) {
          cmgs_fehler--;
          return antwort("+CMS ERROR: network timeout", 700);
        }
        gesendet.push_back(text);
        antwort("+CMGS: 0", 700);
        antwort("OK", 700);
      } else {
        zeile += c;
      }
      return;
    }
    if (c == '\r') {
      const std::string b = zeile;
      zeile.clear();
      if (echo)
        for (char x : b + "\r") aus.push_back({jetzt, x});
      befehle.push_back(b);
      ausfuehren(b);
    } else if (c >= 0x20) {
      zeile += c;
    }
  }

  void ausfuehren(const std::string &b) {
    if (b == "AT" || b == "AT+CMEE=2") return antwort("OK");
    if (b == "ATE0") return echo = false, antwort("OK");
    if (b == "AT+CPIN?") {
      if (cpin.empty()) return antwort("+CME ERROR: SIM not inserted");
      return antwort("+CPIN: " + cpin), antwort("OK");
    }
    if (b == "AT+CGDCONT?") {
      if (!apn.empty()) antwort("+CGDCONT: 1,\"IP\",\"" + apn + "\",\"0.0.0.0\",0,0,,,,");
      antwort("+CGDCONT: 8,\"IPV4V6\",\"IMS\",\"\",0,0,,,,");
      return antwort("OK");
    }
    if (b.rfind("AT+CGDCONT=1,\"IP\",\"", 0) == 0) {
      apn = b.substr(19, b.size() - 20);
      apn_gesetzt++;
      return antwort("OK");
    }
    if (b == "AT+CFUN=4") return cfun = 4, antwort("OK", 300);
    if (b == "AT+CFUN=1") {
      cfun = 1;
      netz_ab = ms() + netz_nach_ms;
      return antwort("OK", 300);
    }
    if (b == "AT+CMGF=1") {
      if (ms() - start < 11200) return antwort("+CMS ERROR: SIM busy");
      textmodus = true;
      return antwort("OK");
    }
    if (b == "AT+CSCS=\"IRA\"" || b == "AT+CNMI=2,1") return antwort("OK");
    if (b == "AT+CREG?") return antwort(im_netz() && !nur_ps ? "+CREG: 0,1" : "+CREG: 0,2"), antwort("OK");
    if (b == "AT+CEREG?") return antwort(im_netz() ? "+CEREG: 0,1" : "+CEREG: 0,2"), antwort("OK");
    if (b == "AT+CSQ") return antwort(im_netz() ? "+CSQ: 17,99" : "+CSQ: 99,99"), antwort("OK");
    if (b == "AT+CMGL=\"ALL\"") {
      for (const auto &s : sim) {
        antwort("+CMGL: " + std::to_string(s.first) + ",\"REC UNREAD\",\"" + s.second.von +
                "\",\"\",\"26/12/23,10:00:00+04\"");
        antwort(s.second.text);
      }
      return antwort("OK");
    }
    if (b.rfind("AT+CMGD=", 0) == 0) return sim.erase(atoi(b.c_str() + 8)), antwort("OK");
    if (b.rfind("AT+CMGS=\"", 0) == 0) {
      if (!textmodus || !im_netz()) return antwort("+CMS ERROR: no network service");
      an_nummer = b.substr(9, b.size() - 10);
      if (kein_prompt) return;
      sms_text = true;
      if (prompt_als_zeile) return antwort("> ", 20);
      for (char x : std::string("\r\n> ")) aus.push_back({jetzt + 20, x});
      return;
    }
    if (b.rfind("AT+IPR=", 0) == 0) {
      antwort("OK", 0);
      modem_baud = (uint32_t)atoi(b.c_str() + 7);
      return;
    }
    if (b == "AT+CIPMODE=0") return antwort(netz_offen ? "ERROR" : "OK");
    if (b == "AT+CIPRXGET=1") return holen_selbst = true, antwort("OK");
    if (b == "AT+NETOPEN?") return antwort(netz_offen ? "+NETOPEN: 1" : "+NETOPEN: 0"), antwort("OK");
    if (b == "AT+NETOPEN") {
      netopen_n++;
      if (netz_offen) return antwort("+IP ERROR: Network is already opened"), antwort("ERROR");
      antwort("OK");
      if (netopen_fehler) return antwort("+NETOPEN: 1", 3000);
      netz_offen = true;
      return antwort("+NETOPEN: 0", 300);
    }
    if (b == "AT+NETCLOSE") {
      if (!netz_offen) return antwort("+NETCLOSE: 2"), antwort("ERROR");
      netz_offen = socket = false;
      return antwort("OK"), antwort("+NETCLOSE: 0", 200);
    }
    if (b.rfind("AT+CIPOPEN=0,\"TCP\",", 0) == 0) {
      cipopen_n++;
      if (!netz_offen || socket || !holen_selbst) return antwort("+CIPOPEN: 0,4"), antwort("ERROR");
      antwort("OK");
      if (stirbt_beim_verbinden) stirbt_um = jetzt + 20;
      if (cipopen_fehler) return antwort("+CIPOPEN: 0," + std::to_string(cipopen_fehler), 5000);
      ziel = b.substr(19);
      socket = true;
      runter.clear();
      return antwort("+CIPOPEN: 0,0", 150);
    }
    if (b == "AT+CIPCLOSE=0") {
      if (!socket) return antwort("+CIPCLOSE: 0,4"), antwort("ERROR");
      socket = false;
      return antwort("OK"), antwort("+CIPCLOSE: 0,0", 100);
    }
    if (b.rfind("AT+CIPSEND=0,", 0) == 0) {
      if (!socket) return antwort("+CIPERROR: 4"), antwort("ERROR");
      if (kein_prompt) return;
      netz_soll = netz_rest = atoi(b.c_str() + 13);
      paket.clear();
      return antwort("> ", 3);
    }
    if (b == "AT+CIPRXGET=4,0") {
      if (!socket) return antwort("+IP ERROR: Invalid parameter"), antwort("ERROR");
      return antwort("+CIPRXGET: 4,0," + std::to_string(runter.size())), antwort("OK");
    }
    if (b.rfind("AT+CIPRXGET=2,0,", 0) == 0) {
      if (runter.empty()) return antwort("+IP ERROR: No data"), antwort("ERROR");
      const std::string d = runter.substr(0, atoi(b.c_str() + 16));
      runter.erase(0, d.size());
      antwort("+CIPRXGET: 2,0," + std::to_string(d.size()) + "," + std::to_string(runter.size()));
      for (char x : d) aus.push_back({jetzt + 2, x});
      return antwort("OK");
    }
    if (b == "AT+CPOF") {
      if (!cpof_geht) return antwort("ERROR");
      antwort("OK");
      an = hoch = false;  // das OK ist schon unterwegs und kommt noch an
      return;
    }
    antwort("ERROR");
  }
};

struct Aufbau {
  SimModem s;
  Modem m{s};
  Aufbau() {
    m.nummer(ICH);
    m.apn("internet.telekom", false);
  }
  // Hauptschleife der Falle: schritt() alle 10 ms
  bool bis(Zustand z, uint32_t max_ms) {
    for (const uint64_t ende = s.jetzt + max_ms; s.jetzt < ende; s.ruhen(10)) {
      m.schritt();
      if (m.zustand() == z) return true;
    }
    return false;
  }
  void laufen(uint32_t ms) {
    for (const uint64_t ende = s.jetzt + ms; s.jetzt < ende; s.ruhen(10)) m.schritt();
  }
};

}  // namespace

void setUp() {}
void tearDown() {}

// ---- Einschalten

void test_bleibt_aus_ohne_auftrag() {
  Aufbau a;
  a.laufen(60000);
  TEST_ASSERT_TRUE(a.m.aus());
  TEST_ASSERT_EQUAL(0, a.s.pwr_ms.size());
  TEST_ASSERT_EQUAL(0, a.s.befehle.size());
}

void test_start_am_steckbrett() {
  Aufbau a;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL(1, a.s.pwr_ms.size());
  TEST_ASSERT_TRUE(a.s.pwr_ms[0] >= 50 && a.s.pwr_ms[0] < 2500);  // schaltet nie aus
  TEST_ASSERT_EQUAL(17, a.m.empfang());
  TEST_ASSERT_EQUAL_STRING("gut", empfang_text(a.m.empfang()));
}

void test_laeuft_schon_ohne_taste() {
  Aufbau a;
  a.s.neustart();
  a.s.ruhen(20000);
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 20000));
  TEST_ASSERT_EQUAL(0, a.s.pwr_ms.size());
}

void test_platine_startet_mit_dem_strom() {
  Aufbau a;
  a.s.eigenes_netzteil = a.s.hat_strom = false;
  a.s.startet_mit_strom = true;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL(0, a.s.pwr_ms.size());
}

void test_platine_braucht_doch_die_taste() {
  Aufbau a;
  a.s.eigenes_netzteil = a.s.hat_strom = false;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 60000));
  TEST_ASSERT_EQUAL(1, a.s.pwr_ms.size());
}

void test_antwortet_nie_pausen_werden_laenger() {
  Aufbau a;
  a.s.taub = true;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::FEHLER, 60000));
  TEST_ASSERT_NOT_NULL(strstr(a.m.fehler(), "antwortet nicht"));
  a.laufen(3600000);
  // Pausen 2, 4, 8, dann je 16 min: in einer Stunde höchstens 7 Versuche
  TEST_ASSERT_TRUE(a.s.pwr_ms.size() >= 4 && a.s.pwr_ms.size() <= 7);
}

// ---- Einrichten

void test_apn_wird_einmal_gesetzt() {
  Aufbau a;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL_STRING("internet.telekom", a.s.apn.c_str());
  TEST_ASSERT_EQUAL(1, a.s.apn_gesetzt);
  TEST_ASSERT_EQUAL(1, a.s.cfun);
  a.m.soll(false);
  TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 30000));
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL(1, a.s.apn_gesetzt);  // das Modem merkt ihn sich
}

void test_anderer_apn_bleibt_ausser_er_ist_fest() {
  Aufbau a;
  a.s.apn = "web.vodafone.de";
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL_STRING("web.vodafone.de", a.s.apn.c_str());
  Aufbau b;
  b.s.apn = "web.vodafone.de";
  b.m.apn("internet", true);
  b.m.soll(true);
  TEST_ASSERT_TRUE(b.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_EQUAL_STRING("internet", b.s.apn.c_str());
}

void test_sim_fehlt() {
  Aufbau a;
  a.s.cpin = "";
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::FEHLER, 90000));
  TEST_ASSERT_NOT_NULL(strstr(a.m.fehler(), "SIM nicht erkannt"));
}

void test_sim_will_pin() {
  Aufbau a;
  a.s.cpin = "SIM PIN";
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::FEHLER, 40000));
  TEST_ASSERT_NOT_NULL(strstr(a.m.fehler(), "PIN"));
  for (const auto &b : a.s.befehle) TEST_ASSERT_TRUE(b.rfind("AT+CPIN=", 0) != 0);  // nie raten: PUK
}

void test_netz_kommt_spaet() {
  Aufbau a;
  a.s.ohne_netz = true;
  a.m.soll(true);
  TEST_ASSERT_FALSE(a.bis(Zustand::BEREIT, 200000));
  TEST_ASSERT_EQUAL(Zustand::SUCHT_NETZ, a.m.zustand());
  TEST_ASSERT_TRUE(a.s.gab_hinweis("Noch kein Mobilfunknetz"));
  a.s.ohne_netz = false;
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 10000));
}

void test_nur_lte_eingebucht() {
  Aufbau a;
  a.s.nur_ps = true;
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
}

// ---- Senden

void bereit(Aufbau &a) {
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
}

void test_sms_senden() {
  for (bool zeile : {true, false}) {
    Aufbau a;
    a.s.prompt_als_zeile = zeile;
    bereit(a);
    TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("Testfalle: Tuer zu"));
    TEST_ASSERT_EQUAL(1, a.s.gesendet.size());
    TEST_ASSERT_EQUAL_STRING("Testfalle: Tuer zu", a.s.gesendet[0].c_str());
    TEST_ASSERT_EQUAL_STRING(ICH, a.s.an_nummer.c_str());
    TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("Testfalle: noch eine"));
    TEST_ASSERT_EQUAL(2, a.s.gesendet.size());
  }
}

void test_senden_nur_wenn_es_geht() {
  Aufbau a;
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("zu frueh"));
  bereit(a);
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden(""));
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden(std::string(161, 'x').c_str()));
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("Strg+Z \x1A AT+CPOF"));
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("Tür"));
  TEST_ASSERT_EQUAL(Senden::OK, a.m.senden(std::string(160, 'x').c_str()));
  a.m.nummer("");
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("an wen"));
  TEST_ASSERT_EQUAL(1, a.s.gesendet.size());
}

void test_netz_lehnt_sms_ab() {
  Aufbau a;
  bereit(a);
  a.s.cmgs_fehler = 1;
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("eins"));
  TEST_ASSERT_NOT_NULL(strstr(a.m.fehler(), "network timeout"));
  TEST_ASSERT_TRUE(a.m.bereit());
  TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("eins"));
}

void test_kein_prompt_schickt_keinen_befehl_als_sms() {
  Aufbau a;
  bereit(a);
  a.s.kein_prompt = true;
  TEST_ASSERT_EQUAL(Senden::FEHLER, a.m.senden("eins"));
  a.s.kein_prompt = false;
  TEST_ASSERT_TRUE(a.m.bereit());
  TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("zwei"));
  TEST_ASSERT_EQUAL(1, a.s.gesendet.size());
  TEST_ASSERT_EQUAL_STRING("zwei", a.s.gesendet[0].c_str());
}

void test_keine_bestaetigung_ist_unklar() {
  Aufbau a;
  bereit(a);
  a.s.cmgs_schweigt = true;
  const uint64_t t0 = a.s.jetzt;
  TEST_ASSERT_EQUAL(Senden::UNKLAR, a.m.senden("eins"));
  TEST_ASSERT_TRUE(a.s.jetzt - t0 < 75000);
}

// ---- Empfangen

void test_befehl_von_der_eigenen_nummer() {
  Aufbau a;
  bereit(a);
  char t[40];
  a.laufen(1000);
  TEST_ASSERT_FALSE(a.m.eingang(t, sizeof t));
  a.s.sms_kommt(ICH, "Status");
  a.laufen(2000);  // +CMTI, nicht erst nach einer Minute
  TEST_ASSERT_TRUE(a.m.eingang(t, sizeof t));
  TEST_ASSERT_EQUAL_STRING("Status", t);
  TEST_ASSERT_FALSE(a.m.eingang(t, sizeof t));
  TEST_ASSERT_EQUAL(0, a.s.sim.size());  // gelesen und gelöscht
}

void test_fremde_sms_bleiben_liegen() {
  Aufbau a;
  a.s.sms_kommt("congstar", "Dein Guthaben");
  a.s.sms_kommt("+4915199999999", "status");
  a.s.sms_kommt("0170 1234567", "status");  // eigene Nummer ohne Landesvorwahl
  bereit(a);
  a.laufen(2000);
  char t[40];
  TEST_ASSERT_TRUE(a.m.eingang(t, sizeof t));
  TEST_ASSERT_FALSE(a.m.eingang(t, sizeof t));
  TEST_ASSERT_EQUAL(2, a.s.sim.size());
  TEST_ASSERT_EQUAL(2, a.m.fremde());
}

void test_sms_mit_ok_im_text_bringt_nichts_durcheinander() {
  Aufbau a;
  a.s.sms_kommt("+4915199999999", "OK");
  a.s.sms_kommt("+4915199999999", "Hallo\r\nOK\r\nERROR\r\nmehr");
  a.s.sms_kommt(ICH, "OK");
  a.s.sms_kommt(ICH, "status\r\nOK");
  bereit(a);
  a.laufen(5000);
  char t[40];
  TEST_ASSERT_TRUE(a.m.bereit());
  TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("geht noch"));
  a.laufen(130000);
  std::string alle;
  while (a.m.eingang(t, sizeof t)) alle += std::string(t) + "|";
  TEST_ASSERT_NOT_NULL(strstr(alle.c_str(), "OK|status|"));
  TEST_ASSERT_TRUE(a.m.bereit());
}

void test_leere_sms_haelt_nicht_auf() {
  Aufbau a;
  a.s.sms_kommt("+4915199999999", "");
  bereit(a);
  const uint64_t t0 = a.s.jetzt;
  a.m.schritt();
  TEST_ASSERT_TRUE(a.s.jetzt - t0 < 3000);
}

void test_viele_befehle_auf_einmal() {
  Aufbau a;
  for (int i = 0; i < 7; i++) a.s.sms_kommt(ICH, "status " + std::to_string(i));
  bereit(a);
  int n = 0;
  char t[40];
  for (int i = 0; i < 20; i++) {
    a.laufen(10000);
    while (a.m.eingang(t, sizeof t)) n++;
  }
  TEST_ASSERT_EQUAL(7, n);
}

// ---- Störungen

void test_modem_startet_von_selbst_neu() {
  Aufbau a;
  bereit(a);
  a.laufen(5000);
  a.s.neustart();
  a.laufen(60000);
  TEST_ASSERT_TRUE(a.m.bereit());
  TEST_ASSERT_TRUE(a.s.textmodus);
  TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("wieder da"));
}

void test_hat_verliert_den_strom() {
  Aufbau a;
  bereit(a);
  a.s.an = a.s.hoch = false;
  TEST_ASSERT_TRUE(a.bis(Zustand::FEHLER, 120000));
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 300000));  // nach der Pause mit PWR wieder an
}

void test_netz_weg_und_wieder_da() {
  Aufbau a;
  bereit(a);
  a.s.ohne_netz = true;
  a.laufen(70000);
  TEST_ASSERT_EQUAL(Zustand::SUCHT_NETZ, a.m.zustand());
  a.s.ohne_netz = false;
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 10000));
}

// ---- Ausschalten

void test_aus_mit_cpof_vor_dem_strom() {
  Aufbau a;
  a.s.eigenes_netzteil = a.s.hat_strom = false;
  a.s.startet_mit_strom = true;
  bereit(a);
  a.m.soll(false);
  TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 30000));
  TEST_ASSERT_EQUAL(1, a.s.anzahl("AT+CPOF"));
  TEST_ASSERT_FALSE(a.s.hat_strom);
  TEST_ASSERT_FALSE(a.s.strom_hart_weg);
}

void test_aus_waehrend_es_noch_startet() {
  for (uint32_t nach : {500u, 3000u, 8500u, 11000u}) {
    Aufbau a;
    a.s.eigenes_netzteil = a.s.hat_strom = false;
    a.s.startet_mit_strom = true;
    a.m.soll(true);
    a.laufen(nach);
    a.m.soll(false);
    TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 60000));
    TEST_ASSERT_FALSE(a.s.hat_strom);
    TEST_ASSERT_FALSE(a.s.strom_hart_weg);
  }
}

void test_ohne_cpof_bleibt_der_strom_an() {
  Aufbau a;
  a.s.eigenes_netzteil = a.s.hat_strom = false;
  a.s.startet_mit_strom = true;
  bereit(a);
  a.s.cpof_geht = false;
  a.m.soll(false);
  a.laufen(60000);
  TEST_ASSERT_FALSE(a.m.aus());
  TEST_ASSERT_TRUE(a.s.hat_strom);
  a.s.cpof_geht = true;
  TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 30000));
  TEST_ASSERT_FALSE(a.s.strom_hart_weg);
}

void test_an_aus_an() {
  Aufbau a;
  for (int i = 0; i < 3; i++) {
    bereit(a);
    TEST_ASSERT_EQUAL(Senden::OK, a.m.senden("Runde"));
    a.m.soll(false);
    TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 30000));
    TEST_ASSERT_FALSE(a.s.an);
  }
  TEST_ASSERT_EQUAL(3, a.s.gesendet.size());
}

// ---- Internet

// Beliebige Bytes, auch 0, OK, Zeilenenden, ESC, Strg+Z und was wie eine Meldung des Modems aussieht
std::string bytes(size_t n) {
  std::string d = "\r\nOK\r\n+IPCLOSE: 0,1\r\n> \x1A\x1B\r\nERROR\r\n+CIPRXGET: 2,0,9,9\r\n*ATREADY: 1\r\n";
  d.push_back('\0');
  uint32_t z = 1;
  while (d.size() < n) d.push_back((char)((z = z * 1103515245 + 12345) >> 16));
  return d.substr(0, n);
}

struct Online : Aufbau {
  explicit Online(bool baud = true) {
    s.kann_baud = baud;
    m.soll(true);
    TEST_ASSERT_TRUE(bis(Zustand::BEREIT, 40000));
  }
  bool verbinden() { return m.verbinden("falle.example.org", 443); }
  std::string holen(size_t n, uint32_t max_ms, size_t stueck = 1460) {
    std::string d;
    uint8_t p[2000];
    for (const uint64_t ende = s.jetzt + max_ms; d.size() < n && s.jetzt < ende; s.ruhen(5)) {
      m.schritt();
      const int k = m.holen(p, stueck);
      if (k < 0) break;
      d.append((const char *)p, (size_t)k);
    }
    return d;
  }
  bool schicken(const std::string &d) { return m.schicken((const uint8_t *)d.data(), d.size()); }
};

void test_verbinden_senden_empfangen() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  TEST_ASSERT_TRUE(a.m.verbunden());
  TEST_ASSERT_NOT_NULL(strstr(a.s.befehle.back().c_str(), "AT+CIPOPEN=0,\"TCP\",\"falle.example.org\",443"));
  TEST_ASSERT_EQUAL(921600, a.s.modem_baud);
  uint8_t p[10];
  TEST_ASSERT_EQUAL(0, a.m.holen(p, sizeof p));  // noch nichts da
  a.s.echo_server = true;
  const std::string d = bytes(10000);
  TEST_ASSERT_TRUE(a.schicken(d));
  TEST_ASSERT_TRUE(a.s.hoch_daten == d);
  TEST_ASSERT_TRUE(a.holen(d.size(), 10000) == d);
  TEST_ASSERT_TRUE(a.m.verbunden());
}

void test_langsame_uart_geht_auch() {
  for (int fall = 0; fall < 2; fall++) {
    Online a(fall == 1);
    a.s.schnell_kaputt = true;
    a.s.echo_server = true;
    if (fall == 1) {  // Das Modem versteht nach AT+IPR nichts mehr: aus und wieder ein, dann langsam
      TEST_ASSERT_FALSE(a.verbinden());
      TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 60000));
      TEST_ASSERT_EQUAL(3, a.s.pwr_ms.size());
    }
    TEST_ASSERT_TRUE(a.verbinden());
    TEST_ASSERT_EQUAL(115200, a.s.modem_baud);
    TEST_ASSERT_EQUAL(115200, a.s.esp_baud);
    const std::string d = bytes(3000);
    TEST_ASSERT_TRUE(a.schicken(d));
    TEST_ASSERT_TRUE(a.holen(d.size(), 10000, 100) == d);
  }
}

void test_sms_neben_der_verbindung() {
  Online a;
  a.s.echo_server = true;
  TEST_ASSERT_TRUE(a.verbinden());
  const std::string d = bytes(5000);
  TEST_ASSERT_TRUE(a.schicken(d));
  TEST_ASSERT_TRUE(a.m.senden("Testfalle: Fang") == Senden::OK);
  a.s.sms_kommt(ICH, "status");
  a.s.sms_kommt("+4915111111111", "+IPCLOSE: 0,1\r\n+CIPEVENT: X\r\n*ATREADY: 1\r\nRDY");  // stört nicht
  TEST_ASSERT_TRUE(a.holen(d.size(), 10000) == d);
  a.laufen(2 * ABFRAGE_MS + 1000);
  char t[40];
  TEST_ASSERT_TRUE(a.m.eingang(t, sizeof t));
  TEST_ASSERT_EQUAL_STRING("status", t);
  TEST_ASSERT_TRUE(a.m.verbunden());
  TEST_ASSERT_EQUAL(1, a.s.gesendet.size());
  TEST_ASSERT_TRUE(a.schicken(d));
  TEST_ASSERT_TRUE(a.holen(d.size(), 10000) == d);
  TEST_ASSERT_EQUAL(1, a.s.cipopen_n);
}

void test_meldung_geht_verloren() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.meldung_verschluckt = true;
  a.s.server_schickt("Hallo");
  TEST_ASSERT_TRUE(a.holen(5, NACHSEHEN_MS + 500) == "Hallo");
}

void test_server_legt_auf() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.server_legt_auf();
  uint8_t p[10];
  a.s.ruhen(100);
  TEST_ASSERT_EQUAL(-1, a.m.holen(p, sizeof p));
  TEST_ASSERT_FALSE(a.schicken("x"));
  TEST_ASSERT_TRUE(a.verbinden());  // ohne neue Datenverbindung
  TEST_ASSERT_TRUE(a.schicken("x"));
  TEST_ASSERT_EQUAL(1, a.s.netopen_n);
  // Meldung verloren: Das Nachsehen merkt es
  a.s.socket = false;
  a.s.ruhen(NACHSEHEN_MS);
  TEST_ASSERT_EQUAL(-1, a.m.holen(p, sizeof p));
}

void test_server_nicht_erreichbar() {
  Online a;
  a.s.cipopen_fehler = 10;
  TEST_ASSERT_FALSE(a.verbinden());
  TEST_ASSERT_NOT_NULL(strstr(a.m.netz_fehler(), "Fehler 10"));
  TEST_ASSERT_FALSE(a.s.netz_offen);
  a.s.cipopen_fehler = 0;
  a.s.netopen_fehler = true;
  TEST_ASSERT_FALSE(a.verbinden());
  TEST_ASSERT_NOT_NULL(strstr(a.m.netz_fehler(), "Datenverbindung"));
  a.s.netopen_fehler = false;
  TEST_ASSERT_TRUE(a.verbinden());
  TEST_ASSERT_EQUAL(0, a.m.netz_fehler()[0]);
  TEST_ASSERT_TRUE(a.m.senden("SMS gehen weiter") == Senden::OK);
}

void test_sendepuffer_voll() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.sendepuffer = 2000;  // danach nimmt es nichts mehr an
  const std::string d = bytes(4000);
  const uint64_t t0 = a.s.jetzt;
  TEST_ASSERT_FALSE(a.schicken(d));
  TEST_ASSERT_TRUE(a.s.jetzt - t0 < 40000);
  TEST_ASSERT_TRUE(a.s.hoch_daten == d.substr(0, 2000));  // angenommen und nichts doppelt
  TEST_ASSERT_FALSE(a.m.verbunden());
}

void test_reihenfolge_nach_cipsend_egal() {
  Online a;
  a.s.ok_nach_cipsend = a.s.echo_server = true;
  TEST_ASSERT_TRUE(a.verbinden());
  const std::string d = bytes(4000);
  TEST_ASSERT_TRUE(a.schicken(d));
  TEST_ASSERT_TRUE(a.holen(d.size(), 10000) == d);
}

void test_kein_prompt_beim_senden() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.kein_prompt = true;
  TEST_ASSERT_FALSE(a.schicken("abc"));
  TEST_ASSERT_FALSE(a.m.verbunden());
  a.s.kein_prompt = false;
  TEST_ASSERT_TRUE(a.verbinden());
  TEST_ASSERT_TRUE(a.schicken("abc"));
}

// Das Modem startet von selbst neu und redet wieder mit 115200 Baud
void test_modem_neustart_waehrend_der_verbindung() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.neustart();
  uint8_t p[10];
  for (int i = 0; i < 4000 && a.m.verbunden(); i++) {
    a.m.schritt();
    a.m.holen(p, sizeof p);
    a.s.ruhen(10);
  }
  TEST_ASSERT_FALSE(a.m.verbunden());
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 60000));
  TEST_ASSERT_TRUE(a.s.textmodus);
  TEST_ASSERT_TRUE(a.verbinden());
  TEST_ASSERT_TRUE(a.schicken("abc"));
  TEST_ASSERT_EQUAL(921600, a.s.modem_baud);
}

// Es stirbt mitten im Senden bzw. Verbinden: Die Falle darf nicht minutenlang auf die Antwort warten
void test_modem_neustart_mitten_im_befehl() {
  for (const bool senden : {true, false}) {
    Online a;
    TEST_ASSERT_TRUE(a.verbinden());
    (senden ? a.s.stirbt_beim_senden : a.s.stirbt_beim_verbinden) = true;
    const uint32_t t0 = a.s.ms();
    if (senden) TEST_ASSERT_FALSE(a.schicken("abc"));
    else TEST_ASSERT_FALSE(a.verbinden());
    a.m.trennen();
    TEST_ASSERT_LESS_THAN(25000, a.s.ms() - t0);
    TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 60000));
    TEST_ASSERT_TRUE(a.verbinden());
    TEST_ASSERT_TRUE(a.schicken("abc"));
  }
}

// Der ESP32 startet neu, das Modem läuft weiter: schnelle UART, Verbindung noch offen
void test_esp_neustart_waehrend_der_verbindung() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.s.esp_baud = 115200;
  Modem neu(a.s);
  neu.nummer(ICH);
  neu.apn("internet.telekom", false);
  neu.soll(true);
  for (int i = 0; i < 4000 && !neu.bereit(); i++) {
    neu.schritt();
    a.s.ruhen(10);
  }
  TEST_ASSERT_TRUE(neu.bereit());
  TEST_ASSERT_EQUAL(1, a.s.pwr_ms.size());  // nur vom ersten Start
  TEST_ASSERT_TRUE(neu.verbinden("falle.example.org", 443));
  TEST_ASSERT_TRUE(neu.schicken((const uint8_t *)"abc", 3));
}

void test_aus_waehrend_der_verbindung() {
  Online a;
  TEST_ASSERT_TRUE(a.verbinden());
  a.m.soll(false);
  TEST_ASSERT_TRUE(a.bis(Zustand::AUS, 30000));
  TEST_ASSERT_FALSE(a.m.verbunden());
  TEST_ASSERT_EQUAL(115200, a.s.esp_baud);
  uint8_t p[4];
  TEST_ASSERT_EQUAL(-1, a.m.holen(p, sizeof p));
  TEST_ASSERT_FALSE(a.verbinden());
  a.m.soll(true);
  TEST_ASSERT_TRUE(a.bis(Zustand::BEREIT, 40000));
  TEST_ASSERT_TRUE(a.verbinden());
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_bleibt_aus_ohne_auftrag);
  RUN_TEST(test_start_am_steckbrett);
  RUN_TEST(test_laeuft_schon_ohne_taste);
  RUN_TEST(test_platine_startet_mit_dem_strom);
  RUN_TEST(test_platine_braucht_doch_die_taste);
  RUN_TEST(test_antwortet_nie_pausen_werden_laenger);
  RUN_TEST(test_apn_wird_einmal_gesetzt);
  RUN_TEST(test_anderer_apn_bleibt_ausser_er_ist_fest);
  RUN_TEST(test_sim_fehlt);
  RUN_TEST(test_sim_will_pin);
  RUN_TEST(test_netz_kommt_spaet);
  RUN_TEST(test_nur_lte_eingebucht);
  RUN_TEST(test_sms_senden);
  RUN_TEST(test_senden_nur_wenn_es_geht);
  RUN_TEST(test_netz_lehnt_sms_ab);
  RUN_TEST(test_kein_prompt_schickt_keinen_befehl_als_sms);
  RUN_TEST(test_keine_bestaetigung_ist_unklar);
  RUN_TEST(test_befehl_von_der_eigenen_nummer);
  RUN_TEST(test_fremde_sms_bleiben_liegen);
  RUN_TEST(test_sms_mit_ok_im_text_bringt_nichts_durcheinander);
  RUN_TEST(test_leere_sms_haelt_nicht_auf);
  RUN_TEST(test_viele_befehle_auf_einmal);
  RUN_TEST(test_modem_startet_von_selbst_neu);
  RUN_TEST(test_hat_verliert_den_strom);
  RUN_TEST(test_netz_weg_und_wieder_da);
  RUN_TEST(test_aus_mit_cpof_vor_dem_strom);
  RUN_TEST(test_aus_waehrend_es_noch_startet);
  RUN_TEST(test_ohne_cpof_bleibt_der_strom_an);
  RUN_TEST(test_an_aus_an);
  RUN_TEST(test_verbinden_senden_empfangen);
  RUN_TEST(test_langsame_uart_geht_auch);
  RUN_TEST(test_sms_neben_der_verbindung);
  RUN_TEST(test_meldung_geht_verloren);
  RUN_TEST(test_server_legt_auf);
  RUN_TEST(test_server_nicht_erreichbar);
  RUN_TEST(test_sendepuffer_voll);
  RUN_TEST(test_reihenfolge_nach_cipsend_egal);
  RUN_TEST(test_kein_prompt_beim_senden);
  RUN_TEST(test_modem_neustart_waehrend_der_verbindung);
  RUN_TEST(test_modem_neustart_mitten_im_befehl);
  RUN_TEST(test_esp_neustart_waehrend_der_verbindung);
  RUN_TEST(test_aus_waehrend_der_verbindung);
  return UNITY_END();
}
