// Tests des Uploads über die Socket-Befehle des A7670E, ohne Hardware: pio test -e native
// Das nachgebildete Modem folgt dem A76XX AT Command Manual V1.12 (Kapitel 15 und 2.2.5) und
// hängt einen Server an, der den HTTP-POST zählt wie Cloudflares Speedtest.
#include <hochladen.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

#include <deque>
#include <string>

using namespace hochladen;

namespace {

class SimModem : public Leitung {
 public:
  // Einstellungen je Test
  bool echo = true;            // ATE1 (Werkseinstellung), auch die Daten nach dem Prompt
  bool prompt_als_zeile = false;  // „> “ mit Zeilenende (so kam der SMS-Prompt am A7670E)
  bool sende_closed = true;    // transparent: „CLOSED“, wenn der Server auflegt
  int puffer_voll_ab = 0;      // ab diesem Paket „+CIPSEND: 0,n,0“ (0 = nie)
  long verlust_ab = -1;        // transparent: ab diesem Byte 100 Byte verwerfen
  int netopen_err = 0, cipopen_err = 0;
  bool connect_fail = false;
  bool antwort_vor_bestaetigung = false;  // Antwort des Servers vor „+CIPSEND“ des letzten Pakets
  uint32_t baud = 921600;

  // Zustand
  bool netz = false, socket = false;
  int cipmode = 0;
  enum { BEFEHL, CIPSEND, DATEN } zustand = BEFEHL;
  size_t erwartet = 0, max_paket = 0;
  int pakete = 0, netclose = 0;
  bool paket_zu_gross = false, befehl_im_datenmodus = false, escape_gelungen = false;
  std::string host;

  // Server
  std::string kopf;
  bool kopf_fertig = false, chunked = false, beantwortet = false;
  long content_length = -1;
  long body = 0;           // angekommene Nutzdaten
  long eingang = 0;        // alle Bytes in die Verbindung
  enum { GROESSE, STUECK, STUECK_ENDE, SCHLUSS } cz = GROESSE;
  std::string zeile;
  long rest = 0;

  // Leitung
  void schreiben(const uint8_t *p, size_t n) override {
    jetzt_us += (uint64_t)n * 10 * 1000000 / baud;  // Zeit auf der UART
    for (size_t i = 0; i < n; i++) byte(p[i]);
  }
  int lesen() override {
    takt();
    if (aus.empty() || aus.front().first > jetzt_us) return -1;
    const int c = aus.front().second;
    aus.pop_front();
    return c;
  }
  void leeren() override {}
  uint32_t ms() override { return (uint32_t)(jetzt_us / 1000); }
  void ruhen(uint32_t ms) override {
    jetzt_us += ms ? (uint64_t)ms * 1000 : 100;
    takt();
  }

 private:
  uint64_t jetzt_us = 0;
  std::deque<std::pair<uint64_t, int>> aus;
  std::string befehl;
  uint64_t letztes_datum_us = 0;  // transparent: letztes Byte an den Server
  int plus = 0;
  uint64_t plus_us = 0;

  void senden(const std::string &s, uint32_t nach_ms = 0) {
    uint64_t t = jetzt_us + (uint64_t)nach_ms * 1000;
    if (!aus.empty() && aus.back().first > t) t = aus.back().first;
    for (char c : s) aus.push_back({t, (uint8_t)c});
  }
  void antwort(const std::string &s, uint32_t nach_ms = 0) { senden("\r\n" + s + "\r\n", nach_ms); }

  void takt() {
    // „+++“ gilt erst, wenn danach 1 s nichts mehr kommt
    if (zustand == DATEN && plus == 3 && jetzt_us - plus_us >= 1000000) {
      plus = 0;
      zustand = BEFEHL;
      escape_gelungen = true;
      antwort("OK");
    }
  }

  void byte(uint8_t c) {
    switch (zustand) {
      case BEFEHL:
        if (c == '\r') {
          if (echo) senden(befehl + "\r");
          ausfuehren(befehl);
          befehl.clear();
        } else if (c != '\n') {
          befehl += (char)c;
        }
        break;
      case CIPSEND:
        if (echo) senden(std::string(1, (char)c));
        if (--erwartet == 0) {
          zustand = BEFEHL;
          pakete++;
          const bool voll = puffer_voll_ab && pakete >= puffer_voll_ab;
          if (!antwort_vor_bestaetigung) bestaetigen(voll);
          an_server(c);  // letztes Byte: der Server antwortet vielleicht gleich
          if (antwort_vor_bestaetigung) bestaetigen(voll);
          if (voll) socket = false;
        } else {
          an_server(c);
        }
        break;
      case DATEN:
        // „+++“ nur nach 1 s Pause (Handbuch 2.2.5), sonst sind es Daten
        if (c == '+' && plus < 3 && (plus > 0 || jetzt_us - letztes_datum_us >= 1000000)) {
          plus++;
          plus_us = jetzt_us;
          break;
        }
        for (; plus > 0; plus--) daten('+');
        daten(c);
        break;
    }
  }

  void daten(uint8_t c) {
    letztes_datum_us = jetzt_us;
    if (beantwortet) {  // nach der Antwort: z. B. ein AT-Befehl, der fälschlich in die Verbindung geht
      befehl_im_datenmodus = true;
      return;
    }
    if (verlust_ab >= 0 && eingang >= verlust_ab && eingang < verlust_ab + 100) {
      eingang++;
      return;
    }
    an_server(c);
  }

  size_t max_paket_jetzt = 0;

  void bestaetigen(bool voll) {
    const std::string n = std::to_string(max_paket_jetzt);
    antwort("OK");
    antwort("+CIPSEND: 0," + n + "," + (voll ? "0" : n), 5);
  }

  void ausfuehren(const std::string &b) {
    if (b == "AT") return antwort("OK");
    if (b == "AT+NETOPEN?") return antwort("+NETOPEN: " + std::to_string(netz ? 1 : 0)), antwort("OK");
    if (b == "AT+CIPMODE?") return antwort("+CIPMODE: " + std::to_string(cipmode)), antwort("OK");
    if (b.rfind("AT+CIPMODE=", 0) == 0) {
      if (netz) return antwort("ERROR");
      cipmode = b.back() - '0';
      return antwort("OK");
    }
    if (b == "AT+NETOPEN") {
      if (netz) return antwort("+IPERROR: Network is already opened"), antwort("ERROR");
      antwort("OK");
      antwort("+NETOPEN: " + std::to_string(netopen_err), 300);
      netz = netopen_err == 0;
      return;
    }
    if (b == "AT+NETCLOSE") {
      netclose++;
      if (!netz) return antwort("+NETCLOSE: 2"), antwort("ERROR");
      antwort("OK");
      if (socket) {
        if (cipmode) antwort("CLOSED");
        antwort("+CIPCLOSE: 0,0");
      }
      antwort("+NETCLOSE: 0", 100);
      netz = socket = false;
      return;
    }
    if (b.rfind("AT+CIPOPEN=0,\"TCP\",\"", 0) == 0) {
      host = b.substr(20, b.find('"', 20) - 20);
      if (!netz) return antwort("+CIPOPEN: 0,2"), antwort("ERROR");
      server_neu();
      if (cipmode) {
        if (connect_fail) return antwort("CONNECT FAIL", 200);
        socket = true;
        zustand = DATEN;
        letztes_datum_us = jetzt_us;
        return antwort("CONNECT " + std::to_string(baud), 200);
      }
      antwort("OK");
      antwort("+CIPOPEN: 0," + std::to_string(cipopen_err), 200);
      socket = cipopen_err == 0;
      return;
    }
    if (b.rfind("AT+CIPSEND=0,", 0) == 0) {
      if (!socket) return antwort("+CIPERROR: 4"), antwort("ERROR");
      erwartet = max_paket_jetzt = (size_t)atoi(b.c_str() + 13);
      if (erwartet > 1500) paket_zu_gross = true;
      if (erwartet > max_paket) max_paket = erwartet;
      zustand = CIPSEND;
      senden(prompt_als_zeile ? "\r\n> \r\n" : "\r\n> ", 2);
      return;
    }
    if (b == "AT+CIPCLOSE=0") {
      if (!socket) return antwort("+CIPCLOSE: 0,4"), antwort("ERROR");
      antwort("OK");
      if (cipmode) antwort("CLOSED");
      antwort("+CIPCLOSE: 0,0", 50);
      socket = false;
      return;
    }
    antwort("ERROR");
  }

  void server_neu() {
    kopf.clear();
    kopf_fertig = chunked = beantwortet = false;
    content_length = -1;
    body = eingang = 0;
    cz = GROESSE;
    zeile.clear();
  }

  void an_server(uint8_t c) {
    eingang++;
    if (beantwortet) return;
    if (!kopf_fertig) {
      kopf += (char)c;
      if (kopf.size() >= 4 && kopf.compare(kopf.size() - 4, 4, "\r\n\r\n") == 0) {
        kopf_fertig = true;
        chunked = kopf.find("Transfer-Encoding: chunked") != std::string::npos;
        const size_t p = kopf.find("Content-Length: ");
        if (p != std::string::npos) content_length = atol(kopf.c_str() + p + 16);
        if (content_length == 0) antworten();
      }
      return;
    }
    if (!chunked) {
      if (++body == content_length) antworten();
      return;
    }
    switch (cz) {
      case GROESSE:
        if (c != '\n') {
          zeile += (char)c;
          break;
        }
        rest = strtol(zeile.c_str(), nullptr, 16);
        zeile.clear();
        cz = rest ? STUECK : SCHLUSS;
        break;
      case STUECK:
        body++;
        if (--rest == 0) cz = STUECK_ENDE;
        break;
      case STUECK_ENDE:  // „\r\n“ nach den Daten
        if (c == '\n') cz = GROESSE;
        break;
      case SCHLUSS:  // „\r\n“ nach „0\r\n“
        if (c == '\n') antworten();
        break;
    }
  }

  void antworten() {
    beantwortet = true;
    const std::string r = "HTTP/1.1 200 OK\r\nContent-Length: 0\r\nConnection: close\r\ncf-meta-upload-bytes: " +
                          std::to_string(body) + "\r\n\r\n";
    if (cipmode) {
      senden(r, 150);
      if (sende_closed) {
        antwort("CLOSED", 50);
        zustand = BEFEHL;
        socket = false;
      }
    } else {
      antwort("RECV FROM:104.16.0.1:80", 150);
      senden("+IPD" + std::to_string(r.size()) + "\r\n" + r);
      antwort("+IPCLOSE: 0,1", 50);
      socket = false;
    }
  }
};

const uint8_t *fuell() {
  static uint8_t f[4096];
  static const char M[] = "chipread-livetest-0123456789abcdefghijklmnopqrstuvwxyz-";
  for (size_t i = 0; i < sizeof f; i++) f[i] = (uint8_t)M[i % (sizeof M - 1)];
  return f;
}

// Lädt n Byte hoch, in Stücken bis 4096 Byte
bool hoch(Upload &u, Modus modus, uint32_t n, bool chunked) {
  if (!u.beginnen(ziel_standard(), modus, chunked ? 0 : n)) return false;
  for (uint32_t i = 0; i < n;) {
    const uint32_t k = n - i < 4096 ? n - i : 4096;
    if (!u.daten(fuell(), k)) return false;
    i += k;
  }
  return u.beenden();
}

void sauber(const SimModem &s) {
  TEST_ASSERT_FALSE_MESSAGE(s.netz, "Datenverbindung noch offen");
  TEST_ASSERT_FALSE_MESSAGE(s.socket, "Socket noch offen");
  TEST_ASSERT_EQUAL_MESSAGE(0, s.cipmode, "AT+CIPMODE nicht zurück auf 0");
  TEST_ASSERT_EQUAL_MESSAGE(SimModem::BEFEHL, s.zustand, "Modem nicht im Befehlsmodus");
  TEST_ASSERT_FALSE_MESSAGE(s.befehl_im_datenmodus, "Befehl ging in die Verbindung");
  TEST_ASSERT_FALSE(s.paket_zu_gross);
}

}  // namespace

void setUp() {}
void tearDown() {}

void test_befehlsmodus_feste_laenge() {
  SimModem s;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::BEFEHL, 10000, false), u.bericht().fehler);
  const Bericht &b = u.bericht();
  TEST_ASSERT_TRUE(b.ok);
  TEST_ASSERT_EQUAL(200, b.http);
  TEST_ASSERT_EQUAL(10000, b.server_bytes);
  TEST_ASSERT_EQUAL(10000, (long)b.nutz);
  TEST_ASSERT_EQUAL(10000, s.body);
  TEST_ASSERT_EQUAL(1500, (int)s.max_paket);
  TEST_ASSERT_EQUAL((int)((b.bytes + 1499) / 1500), (int)b.pakete);
  TEST_ASSERT_EQUAL_STRING("speed.cloudflare.com", s.host.c_str());
  TEST_ASSERT_TRUE(b.antwort_ms >= b.ende_ms && b.ende_ms > b.start_ms);
  sauber(s);
}

void test_befehlsmodus_stuecke_prompt_als_zeile_ohne_echo() {
  SimModem s;
  s.prompt_als_zeile = true;
  s.echo = false;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::BEFEHL, 23456, true), u.bericht().fehler);
  TEST_ASSERT_EQUAL(23456, u.bericht().server_bytes);
  TEST_ASSERT_TRUE(s.chunked);
  sauber(s);
}

void test_befehlsmodus_sendepuffer_voll() {
  SimModem s;
  s.puffer_voll_ab = 3;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_FALSE(hoch(u, Modus::BEFEHL, 10000, false));
  TEST_ASSERT_NOT_NULL_MESSAGE(strstr(u.bericht().fehler, "Sendepuffer"), u.bericht().fehler);
  TEST_ASSERT_NOT_NULL(strstr(u.bericht().fehler, "Paket 3"));
  sauber(s);
}

void test_transparent_mit_closed() {
  SimModem s;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::TRANSPARENT, 50000, false), u.bericht().fehler);
  TEST_ASSERT_EQUAL(50000, u.bericht().server_bytes);
  TEST_ASSERT_EQUAL(0, (int)u.bericht().pakete);
  TEST_ASSERT_FALSE(s.escape_gelungen);  // nicht nötig, das Modem war schon im Befehlsmodus
  sauber(s);
}

void test_transparent_ohne_closed_verlaesst_mit_plus() {
  SimModem s;
  s.sende_closed = false;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::TRANSPARENT, 30000, true), u.bericht().fehler);
  TEST_ASSERT_EQUAL(30000, u.bericht().server_bytes);
  TEST_ASSERT_TRUE(s.escape_gelungen);
  sauber(s);
}

// Abbruch mitten im Senden (z. B. Kamerafehler): direkt nach den Daten „+++“ mit Pause davor
void test_transparent_abbruch_mitten_im_senden() {
  SimModem s;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE(u.beginnen(ziel_standard(), Modus::TRANSPARENT, 0));
  TEST_ASSERT_TRUE(u.daten(fuell(), 4000));
  u.aufraeumen();
  TEST_ASSERT_TRUE(s.escape_gelungen);
  sauber(s);
}

void test_befehlsmodus_antwort_vor_bestaetigung() {
  SimModem s;
  s.antwort_vor_bestaetigung = true;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::BEFEHL, 7000, false), u.bericht().fehler);
  TEST_ASSERT_EQUAL(7000, u.bericht().server_bytes);
  sauber(s);
}

void test_transparent_verlust_ergibt_fehler() {
  SimModem s;
  s.sende_closed = false;
  s.verlust_ab = 5000;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_FALSE(hoch(u, Modus::TRANSPARENT, 20000, false));
  TEST_ASSERT_NOT_NULL_MESSAGE(strstr(u.bericht().fehler, "keine Antwort"), u.bericht().fehler);
  TEST_ASSERT_EQUAL(-1, u.bericht().http);
  TEST_ASSERT_TRUE(s.escape_gelungen);
  sauber(s);
}

void test_offene_datenverbindung_wird_erst_geschlossen() {
  SimModem s;
  s.netz = true;  // von einem früheren Lauf, Modus 0
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::TRANSPARENT, 4000, false), u.bericht().fehler);
  TEST_ASSERT_TRUE(s.netclose >= 2);  // vorher und am Ende
  sauber(s);
}

void test_netopen_fehler() {
  SimModem s;
  s.netopen_err = 1;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_FALSE(hoch(u, Modus::TRANSPARENT, 1000, false));
  TEST_ASSERT_NOT_NULL_MESSAGE(strstr(u.bericht().fehler, "Netzfehler"), u.bericht().fehler);
  sauber(s);
}

void test_cipopen_dns_fehler() {
  SimModem s;
  s.cipopen_err = 11;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_FALSE(hoch(u, Modus::BEFEHL, 1000, false));
  TEST_ASSERT_NOT_NULL_MESSAGE(strstr(u.bericht().fehler, "DNS"), u.bericht().fehler);
  sauber(s);
}

void test_connect_fail() {
  SimModem s;
  s.connect_fail = true;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_FALSE(hoch(u, Modus::TRANSPARENT, 1000, false));
  TEST_ASSERT_NOT_NULL_MESSAGE(strstr(u.bericht().fehler, "CONNECT FAIL"), u.bericht().fehler);
  sauber(s);
}

void test_zwei_laeufe_nacheinander() {
  SimModem s;
  Modem m(s);
  Upload u(m);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::TRANSPARENT, 3000, false), u.bericht().fehler);
  TEST_ASSERT_TRUE_MESSAGE(hoch(u, Modus::BEFEHL, 3000, true), u.bericht().fehler);
  TEST_ASSERT_EQUAL(3000, u.bericht().server_bytes);
  sauber(s);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_befehlsmodus_feste_laenge);
  RUN_TEST(test_befehlsmodus_stuecke_prompt_als_zeile_ohne_echo);
  RUN_TEST(test_befehlsmodus_sendepuffer_voll);
  RUN_TEST(test_transparent_mit_closed);
  RUN_TEST(test_transparent_ohne_closed_verlaesst_mit_plus);
  RUN_TEST(test_transparent_abbruch_mitten_im_senden);
  RUN_TEST(test_befehlsmodus_antwort_vor_bestaetigung);
  RUN_TEST(test_transparent_verlust_ergibt_fehler);
  RUN_TEST(test_offene_datenverbindung_wird_erst_geschlossen);
  RUN_TEST(test_netopen_fehler);
  RUN_TEST(test_cipopen_dns_fehler);
  RUN_TEST(test_connect_fail);
  RUN_TEST(test_zwei_laeufe_nacheinander);
  return UNITY_END();
}
