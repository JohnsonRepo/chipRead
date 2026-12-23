// Tests des Ersatzwegs über das Modem, ohne Hardware: pio test -e native
// Das nachgebildete Modem verhält sich wie das A7670E am Steckbrett (docs/06 Schritt 27, 11.12.2026):
// startet erst mit PWR, antwortet 9 s danach, „SMS DONE“ nach 11 s, Prompt als ganze Zeile.
#include <modemsms.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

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

  // Leitung
  void schreiben(const char *p, size_t n) override {
    for (size_t i = 0; i < n; i++) byte(p[i]);
  }
  int lesen() override {
    takt();
    if (aus.empty() || aus.front().first > jetzt) return -1;
    const int c = (uint8_t)aus.front().second;
    aus.pop_front();
    return c;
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

  void einschalten() {
    an = true;
    hoch = false;
    echo = true;
    textmodus = false;
    sms_text = sms_done = false;
    zeile.clear();
    aus.clear();
    start = ms();
    netz_ab = start + 9000 + netz_nach_ms;
  }
  void takt() {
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
  return UNITY_END();
}
