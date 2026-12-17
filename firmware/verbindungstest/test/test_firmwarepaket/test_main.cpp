// Tests ohne Hardware: pio test -e native
// SIGNIERT stammt aus server/firmware_paket.py, kopf_text("verbindungstest", "vortest", "1.2.1",
// b"\xe9" + b"firmware" * 4, "2026-12-17 10:30"). So fällt auf, wenn beide Seiten auseinanderlaufen.
#include <firmwarepaket.h>
#include <string.h>
#include <unity.h>

#include <string>

using namespace firmwarepaket;

static const char SIGNIERT[] =
    "format=chipread-firmware-1\n"
    "programm=verbindungstest\n"
    "geraet=vortest\n"
    "version=1.2.1\n"
    "groesse=33\n"
    "sha256=6bd620139a591afcb9fde4df0391bb304f3e7090a1c09f266c5234a2c8125079\n"
    "gebaut=2026-12-17 10:30\n";
static const std::string SIG(142, '3');  // 71 Byte, Inhalt prüft erst die Falle

static std::string paket(const std::string &signiert = SIGNIERT, const std::string &sig = SIG) {
  return signiert + "signatur=" + sig + "\n\n\xe9 hier beginnt die Firmware";
}

static const char *versuch(const std::string &t, Kopf *k) { return lesen(t.data(), t.size(), k); }

static std::string ersetzt(const char *alt, const char *neu) {
  std::string t = SIGNIERT;
  t.replace(t.find(alt), strlen(alt), neu);
  return t;
}

void setUp() {}
void tearDown() {}

static void test_lesen() {
  Kopf k;
  const std::string t = paket();
  TEST_ASSERT_NULL(versuch(t, &k));
  TEST_ASSERT_EQUAL_STRING("verbindungstest", k.programm);
  TEST_ASSERT_EQUAL_STRING("vortest", k.geraet);
  TEST_ASSERT_EQUAL_STRING("1.2.1", k.version);
  TEST_ASSERT_EQUAL_STRING("2026-12-17 10:30", k.gebaut);
  TEST_ASSERT_EQUAL(33, k.groesse);
  TEST_ASSERT_EQUAL(0x6b, k.sha256[0]);
  TEST_ASSERT_EQUAL(0xd6, k.sha256[1]);
  TEST_ASSERT_EQUAL(71, k.signatur_len);
  TEST_ASSERT_EQUAL(0x33, k.signatur[70]);
  TEST_ASSERT_EQUAL(188, k.signiert_len);
  TEST_ASSERT_EQUAL((uint8_t)0xE9, (uint8_t)t[k.beginn]);
}

static void test_unvollstaendig() {
  Kopf k;
  const std::string t = paket();
  TEST_ASSERT_NULL(versuch(t, &k));
  const size_t beginn = k.beginn;
  for (size_t n = 0; n < beginn; n++) TEST_ASSERT_NOT_NULL(lesen(t.data(), n, &k));  // nie über das Ende hinaus
  TEST_ASSERT_NULL(lesen(t.data(), beginn, &k));
}

static void test_kaputt() {
  Kopf k;
  TEST_ASSERT_NOT_NULL(versuch("<html>", &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("firmware-1", "firmware-2")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("geraet=vortest\n", "")), &k));                   // Feld fehlt
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("geraet=vortest", "geraet=vortest\ngeraet=x")), &k));  // doppelt
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("geraet=vortest", "geraet=viel-zu-langer-name")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("geraet=vortest", "geraet=")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("1.2.1", "1.2")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("groesse=33", "groesse=-33")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("groesse=33", "groesse=999999999")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(ersetzt("sha256=", "sha256=00")), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(SIGNIERT, ""), &k));
  TEST_ASSERT_NOT_NULL(versuch(paket(SIGNIERT, SIG + "3"), &k));                // ungerade
  TEST_ASSERT_NOT_NULL(versuch(paket(SIGNIERT, std::string(162, '3')), &k));    // passt nicht in den Puffer
  TEST_ASSERT_NOT_NULL(versuch(paket(SIGNIERT, std::string(142, 'G')), &k));
  TEST_ASSERT_NOT_NULL(versuch(std::string(SIGNIERT) + "\n\xe9", &k));          // ohne Signatur
}

static void test_version() {
  TEST_ASSERT_TRUE(version_gueltig("0.0.1"));
  TEST_ASSERT_TRUE(version_gueltig("12.345.0"));
  for (const char *v : {"", "1", "1.2", "1.2.3.4", "1.2.x", "1..3", "01.2.3", "1.2.1000", "1.2.3 ", "v1.2.3"})
    TEST_ASSERT_FALSE_MESSAGE(version_gueltig(v), v);
  TEST_ASSERT_EQUAL(0, version_vergleichen("1.2.0", "1.2.0"));
  TEST_ASSERT_LESS_THAN(0, version_vergleichen("1.2.9", "1.2.10"));
  TEST_ASSERT_GREATER_THAN(0, version_vergleichen("2.0.0", "1.99.99"));
  TEST_ASSERT_LESS_THAN(0, version_vergleichen("kaputt", "0.0.0"));
  TEST_ASSERT_GREATER_THAN(0, version_vergleichen("0.0.0", "kaputt"));
}

static void test_pruefen() {
  Kopf k;
  TEST_ASSERT_NULL(versuch(paket(), &k));
  TEST_ASSERT_NULL(pruefen(k, "vortest", "1.2.0", 1000));
  TEST_ASSERT_NOT_NULL(pruefen(k, "platine", "1.2.0", 1000));   // andere Pins, anderes PSRAM
  TEST_ASSERT_NOT_NULL(pruefen(k, "vortest", "1.2.1", 1000));   // läuft schon
  TEST_ASSERT_NOT_NULL(pruefen(k, "vortest", "1.10.0", 1000));  // wäre ein Rückschritt
  TEST_ASSERT_NOT_NULL(pruefen(k, "vortest", "1.2.0", 32));
}

int main(int, char **) {
  UNITY_BEGIN();
  RUN_TEST(test_lesen);
  RUN_TEST(test_unvollstaendig);
  RUN_TEST(test_kaputt);
  RUN_TEST(test_version);
  RUN_TEST(test_pruefen);
  return UNITY_END();
}
