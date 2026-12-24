// Tests ohne Hardware: pio test -e native
#include <stdio.h>
#include <string.h>
#include <unity.h>
#include <verbindung.h>

using namespace verbindung;

void setUp() {}
void tearDown() {}

static Antwort::Zustand alles(Antwort &a, const char *text, size_t *verbraucht = nullptr) {
  return a.futtern((const uint8_t *)text, strlen(text), verbraucht);
}

// ---- name=wert

static void test_kv() {
  const char t[] = "befehl=live\r\nnr=12\n  dauer = 60 \nleer=\nohne gleich\ngroesse=vga";
  char w[16];
  TEST_ASSERT_TRUE(kv_wert(t, strlen(t), "befehl", w, sizeof w));
  TEST_ASSERT_EQUAL_STRING("live", w);
  TEST_ASSERT_TRUE(kv_wert(t, strlen(t), "dauer", w, sizeof w));
  TEST_ASSERT_EQUAL_STRING("60", w);
  TEST_ASSERT_TRUE(kv_wert(t, strlen(t), "groesse", w, sizeof w));  // letzte Zeile ohne \n
  TEST_ASSERT_EQUAL_STRING("vga", w);
  TEST_ASSERT_TRUE(kv_wert(t, strlen(t), "leer", w, sizeof w));
  TEST_ASSERT_EQUAL_STRING("", w);
  TEST_ASSERT_FALSE(kv_wert(t, strlen(t), "ohne gleich", w, sizeof w));
  TEST_ASSERT_FALSE(kv_wert(t, strlen(t), "nr2", w, sizeof w));
  TEST_ASSERT_FALSE(kv_wert(t, strlen(t), "n", w, sizeof w));  // kein Präfix-Treffer
  TEST_ASSERT_EQUAL(12, kv_zahl(t, strlen(t), "nr", -1));
  TEST_ASSERT_EQUAL(-1, kv_zahl(t, strlen(t), "befehl", -1));  // keine Zahl
  TEST_ASSERT_EQUAL(-1, kv_zahl(t, strlen(t), "leer", -1));
}

static void test_kv_kurzer_puffer_und_laenge() {
  const char t[] = "token=0123456789abcdef\nx=1";
  char w[5];
  TEST_ASSERT_TRUE(kv_wert(t, strlen(t), "token", w, sizeof w));
  TEST_ASSERT_EQUAL_STRING("0123", w);
  // nur die ersten 9 Zeichen gelten: "token=012"
  char v[32];
  TEST_ASSERT_TRUE(kv_wert(t, 9, "token", v, sizeof v));
  TEST_ASSERT_EQUAL_STRING("012", v);
  TEST_ASSERT_FALSE(kv_wert(t, 9, "x", v, sizeof v));
}

// ---- Anfrage

static void test_kopf() {
  char p[300];
  size_t l = kopf_bauen(p, sizeof p, "/falle/warten", "192.168.1.20", 8090, "abc", "text/plain", 42, "test/1");
  TEST_ASSERT_EQUAL(strlen(p), l);
  TEST_ASSERT_EQUAL_STRING(
      "POST /falle/warten HTTP/1.1\r\nHost: 192.168.1.20:8090\r\nUser-Agent: test/1\r\n"
      "Content-Type: text/plain\r\nContent-Length: 42\r\nAuthorization: Bearer abc\r\n\r\n",
      p);
  l = kopf_bauen(p, sizeof p, "/falle/anmelden", "h", 80, "", "text/plain", 0, "t");
  TEST_ASSERT_NULL(strstr(p, "Authorization"));
  TEST_ASSERT_EQUAL(0, kopf_bauen(p, 40, "/falle/warten", "h", 80, nullptr, "text/plain", 0, "t"));
  TEST_ASSERT_EQUAL_STRING("", p);
  kopf_bauen(p, sizeof p, "/falle/warten", "falle.example.org", 0, "abc", "text/plain", 42, "test/1");
  TEST_ASSERT_NOT_NULL(strstr(p, "\r\nHost: falle.example.org\r\n"));  // Standardport
}

static void test_adresse() {
  Adresse a;
  TEST_ASSERT_TRUE(adresse_lesen("https://falle.example.org", 8090, a));
  TEST_ASSERT_EQUAL_STRING("falle.example.org", a.host);
  TEST_ASSERT_EQUAL(443, a.port);
  TEST_ASSERT_TRUE(a.tls);
  TEST_ASSERT_TRUE(adresse_lesen("HTTPS://falle.example.org:8443/", 8090, a));
  TEST_ASSERT_EQUAL(8443, a.port);
  TEST_ASSERT_TRUE(a.tls);
  TEST_ASSERT_TRUE(adresse_lesen("192.168.1.20", 8090, a));
  TEST_ASSERT_EQUAL_STRING("192.168.1.20", a.host);
  TEST_ASSERT_EQUAL(8090, a.port);
  TEST_ASSERT_FALSE(a.tls);
  TEST_ASSERT_TRUE(adresse_lesen("mac.local 8091", 8090, a));
  TEST_ASSERT_EQUAL(8091, a.port);
  TEST_ASSERT_TRUE(adresse_lesen("http://mac.local:8092/", 8090, a));
  TEST_ASSERT_EQUAL(8092, a.port);
  TEST_ASSERT_FALSE(a.tls);
  static const char *const FALSCH[] = {"",    "https://", "https://a.b/web", "a b",  "a:0",
                                       "a:70000", "a_b",  "ftp://a",         "a:80x"};
  for (const char *x : FALSCH)
    TEST_ASSERT_FALSE_MESSAGE(adresse_lesen(x, 8090, a), x);
  char lang[90];
  memset(lang, 'a', sizeof lang);
  lang[63] = '\0';
  TEST_ASSERT_TRUE(adresse_lesen(lang, 8090, a));
  lang[63] = 'a';
  lang[64] = '\0';
  TEST_ASSERT_FALSE(adresse_lesen(lang, 8090, a));
}

// ---- Antwort

static const char ANTWORT[] =
    "HTTP/1.1 200 OK\r\nServer: ChipRead/1\r\ncontent-length: 21\r\nContent-Type: text/plain\r\n\r\n"
    "befehl=foto\nnr=7\nx=1\n";

static void test_antwort_ganz() {
  char k[64];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_FALSE(a.angefangen());
  TEST_ASSERT_EQUAL(Antwort::FERTIG, alles(a, ANTWORT));
  TEST_ASSERT_EQUAL(200, a.status());
  TEST_ASSERT_EQUAL(21, a.laenge());
  TEST_ASSERT_FALSE(a.schliessen());
  TEST_ASSERT_EQUAL_STRING("befehl=foto\nnr=7\nx=1\n", a.koerper());
  Befehl b;
  TEST_ASSERT_TRUE(befehl_lesen(a.koerper(), a.koerper_len(), b));
  TEST_ASSERT_EQUAL(Art::FOTO, b.art);
  TEST_ASSERT_EQUAL(7, b.nr);
  TEST_ASSERT_FALSE(b.vga);
}

static void test_antwort_byteweise() {
  char k[64];
  Antwort a;
  a.beginnen(k, sizeof k);
  const size_t n = strlen(ANTWORT);
  for (size_t i = 0; i < n; i++) {
    size_t v = 0;
    Antwort::Zustand z = a.futtern((const uint8_t *)ANTWORT + i, 1, &v);
    TEST_ASSERT_EQUAL(1, v);
    TEST_ASSERT_EQUAL(i + 1 == n ? Antwort::FERTIG : (i < n - 21 - 1 ? Antwort::KOPF : Antwort::KOERPER), z);
  }
  TEST_ASSERT_EQUAL_STRING("befehl=foto\nnr=7\nx=1\n", a.koerper());
}

static void test_antwort_danach_weitere_bytes() {
  char k[64];
  Antwort a;
  a.beginnen(k, sizeof k);
  char doppelt[sizeof ANTWORT + 20];
  snprintf(doppelt, sizeof doppelt, "%sHTTP/1.1", ANTWORT);
  size_t v = 0;
  TEST_ASSERT_EQUAL(Antwort::FERTIG, alles(a, doppelt, &v));
  TEST_ASSERT_EQUAL(strlen(ANTWORT), v);
  TEST_ASSERT_EQUAL(21, a.empfangen());
}

static void test_antwort_ueberlauf() {
  char k[8];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FERTIG, alles(a, ANTWORT));
  TEST_ASSERT_TRUE(a.ueberlauf());
  TEST_ASSERT_EQUAL(7, a.koerper_len());
  TEST_ASSERT_EQUAL_STRING("befehl=", a.koerper());
  TEST_ASSERT_EQUAL(21, a.empfangen());
}

static void test_antwort_401_close() {
  char k[64];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FERTIG,
                    alles(a, "HTTP/1.1 401 Unauthorized\r\nConnection: close\r\nContent-Length: 16\r\n\r\n"
                             "fehler=unbekannt"));
  TEST_ASSERT_EQUAL(401, a.status());
  TEST_ASSERT_TRUE(a.schliessen());
  char w[16];
  TEST_ASSERT_TRUE(kv_wert(a.koerper(), a.koerper_len(), "fehler", w, sizeof w));
  TEST_ASSERT_EQUAL_STRING("unbekannt", w);
}

static void test_antwort_ohne_laenge() {
  char k[64];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::KOERPER, alles(a, "HTTP/1.0 200 OK\r\n\r\nok=1\n"));
  TEST_ASSERT_TRUE(a.schliessen());
  TEST_ASSERT_EQUAL(Antwort::FERTIG, a.geschlossen());
  TEST_ASSERT_EQUAL_STRING("ok=1\n", a.koerper());

  a.beginnen(k, sizeof k);  // Keep-Alive ohne Länge: lässt sich nicht lesen
  TEST_ASSERT_EQUAL(Antwort::FEHLER, alles(a, "HTTP/1.1 200 OK\r\n\r\n"));
}

static void test_antwort_leer_und_204() {
  char k[16];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FERTIG, alles(a, "HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n"));
  TEST_ASSERT_EQUAL_STRING("", a.koerper());
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FERTIG, alles(a, "HTTP/1.1 204 No Content\r\n\r\n"));
}

static void test_antwort_fehler() {
  char k[16];
  Antwort a;
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FEHLER, alles(a, "SSH-2.0-OpenSSH\r\n"));
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FEHLER, alles(a, "HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"));
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FEHLER, alles(a, "HTTP/1.1 200 OK\r\nContent-Length: zwei\r\n\r\n"));
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::KOERPER, alles(a, "HTTP/1.1 200 OK\r\nContent-Length: 10\r\n\r\nabc"));
  TEST_ASSERT_EQUAL(Antwort::FEHLER, a.geschlossen());
  TEST_ASSERT_EQUAL_STRING("Verbindung mitten in der Antwort getrennt", a.fehler());
  a.beginnen(k, sizeof k);
  TEST_ASSERT_EQUAL(Antwort::FEHLER, a.geschlossen());
  TEST_ASSERT_EQUAL_STRING("Verbindung ohne Antwort getrennt", a.fehler());
  // überlange Kopfzeile
  a.beginnen(k, sizeof k);
  alles(a, "HTTP/1.1 200 OK\r\nX: ");
  char lang[400];
  memset(lang, 'x', sizeof lang - 1);
  lang[sizeof lang - 1] = '\0';
  TEST_ASSERT_EQUAL(Antwort::FEHLER, alles(a, lang));
}

// ---- Befehle

static void test_befehle() {
  Befehl b;
  const char live[] = "befehl=live\nnr=3\ndauer=60\ngroesse=vga\n";
  TEST_ASSERT_TRUE(befehl_lesen(live, strlen(live), b));
  TEST_ASSERT_EQUAL(Art::LIVE, b.art);
  TEST_ASSERT_EQUAL(3, b.nr);
  TEST_ASSERT_EQUAL(60, b.dauer);
  TEST_ASSERT_TRUE(b.vga);
  TEST_ASSERT_EQUAL_STRING("live", art_text(b.art));
  const char keiner[] = "befehl=keiner\n";
  TEST_ASSERT_TRUE(befehl_lesen(keiner, strlen(keiner), b));
  TEST_ASSERT_EQUAL(Art::KEINER, b.art);
  const char update[] = "befehl=update\nnr=4\nversion=1.2.1\n";
  TEST_ASSERT_TRUE(befehl_lesen(update, strlen(update), b));
  TEST_ASSERT_EQUAL(Art::UPDATE, b.art);
  TEST_ASSERT_EQUAL_STRING("1.2.1", b.version);
  const char neu[] = "befehl=tanzen\nnr=9";
  TEST_ASSERT_TRUE(befehl_lesen(neu, strlen(neu), b));
  TEST_ASSERT_EQUAL(Art::UNBEKANNT, b.art);
  TEST_ASSERT_EQUAL_STRING("tanzen", b.name);
  const char bild[] = "weiter=1\nrest=40\n";
  TEST_ASSERT_FALSE(befehl_lesen(bild, strlen(bild), b));
  TEST_ASSERT_EQUAL(Art::KEINER, b.art);
}

int main(int, char **) {
  UNITY_BEGIN();
  RUN_TEST(test_kv);
  RUN_TEST(test_kv_kurzer_puffer_und_laenge);
  RUN_TEST(test_kopf);
  RUN_TEST(test_adresse);
  RUN_TEST(test_antwort_ganz);
  RUN_TEST(test_antwort_byteweise);
  RUN_TEST(test_antwort_danach_weitere_bytes);
  RUN_TEST(test_antwort_ueberlauf);
  RUN_TEST(test_antwort_401_close);
  RUN_TEST(test_antwort_ohne_laenge);
  RUN_TEST(test_antwort_leer_und_204);
  RUN_TEST(test_antwort_fehler);
  RUN_TEST(test_befehle);
  return UNITY_END();
}
