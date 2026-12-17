// Tests für lib/sichtungen und den Weg vom Paket des Lesemoduls bis zur Sichtung
//   pio test -e native

#include <fdxb.h>
#include <sichtungen.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

using namespace sichtungen;

static const char *A = "999000000000001";
static const char *B = "999000000000002";

void setUp() {}
void tearDown() {}

static void test_erste_lesung_sofort() {
  Liste l;
  TEST_ASSERT_NULL(l.letzte());
  TEST_ASSERT_NULL(l.faellig(0));
  TEST_ASSERT_TRUE(l.gelesen(A, true, false, 1000));
  const Sichtung *s = l.faellig(1000);
  TEST_ASSERT_NOT_NULL(s);
  TEST_ASSERT_EQUAL_STRING(A, s->nummer);
  TEST_ASSERT_TRUE(s->tier);
  TEST_ASSERT_EQUAL_UINT32(1, s->lesungen);
  TEST_ASSERT_EQUAL(1, l.offen());
  l.angenommen(s->nr, 1, 1100);
  TEST_ASSERT_EQUAL(0, l.offen());
  TEST_ASSERT_NULL(l.faellig(60000));
}

static void test_nachtrag_gebuendelt() {
  Liste l;
  l.gelesen(A, true, false, 1000);
  l.angenommen(1, 1, 1000);
  // EM4095: 30 Lesungen je Sekunde, 9 s lang
  for (uint32_t t = 1033; t < 10000; t += 33) TEST_ASSERT_FALSE(l.gelesen(A, true, false, t));
  TEST_ASSERT_NULL(l.faellig(10999));
  const Sichtung *s = l.faellig(11000);
  TEST_ASSERT_NOT_NULL(s);
  TEST_ASSERT_EQUAL_UINT32(1, s->nr);
  TEST_ASSERT_GREATER_THAN_UINT32(250, s->lesungen);
  l.angenommen(1, s->lesungen, 11000);
  TEST_ASSERT_NULL(l.faellig(30000));
}

static void test_lesung_waehrend_der_meldung_bleibt_offen() {
  Liste l;
  l.gelesen(A, true, false, 1000);
  l.gelesen(A, true, false, 1050);  // kam an, während die erste Meldung unterwegs war
  l.angenommen(1, 1, 1100);
  TEST_ASSERT_NULL(l.faellig(2000));
  TEST_ASSERT_NOT_NULL(l.faellig(11100));
}

static void test_neue_sichtung_nach_pause() {
  Liste l;
  l.gelesen(A, true, false, 0);
  TEST_ASSERT_FALSE(l.gelesen(A, true, false, ENDE_MS - 1));
  TEST_ASSERT_TRUE(l.gelesen(A, true, false, 2 * ENDE_MS - 1));
  TEST_ASSERT_EQUAL_UINT32(2, l.letzte()->nr);
}

static void test_zwei_chips_abwechselnd() {
  Liste l;
  TEST_ASSERT_TRUE(l.gelesen(A, true, false, 0));
  TEST_ASSERT_TRUE(l.gelesen(B, true, false, 100));
  TEST_ASSERT_FALSE(l.gelesen(A, true, false, 200));
  TEST_ASSERT_FALSE(l.gelesen(B, true, false, 300));
  TEST_ASSERT_EQUAL_STRING(B, l.letzte()->nummer);
  TEST_ASSERT_EQUAL_STRING(A, l.faellig(300)->nummer);  // älteste zuerst
  TEST_ASSERT_TRUE(l.gelesen(A, true, true, 400));      // Test über die Konsole zählt extra
}

static void test_ohne_verbindung_gehen_die_aeltesten_verloren() {
  Liste l;
  char n[16];
  for (size_t i = 0; i < PLAETZE + 3; i++) {
    snprintf(n, sizeof n, "999%012u", (unsigned)i);
    l.gelesen(n, true, false, (uint32_t)i * 1000);
  }
  TEST_ASSERT_EQUAL(PLAETZE, l.offen());
  TEST_ASSERT_EQUAL_UINT32(3, l.verloren());
  TEST_ASSERT_EQUAL_STRING("999000000000003", l.faellig(99999)->nummer);
}

static void test_gemeldete_machen_platz() {
  Liste l;
  char n[16];
  for (size_t i = 0; i < PLAETZE; i++) {
    snprintf(n, sizeof n, "999%012u", (unsigned)i);
    l.gelesen(n, true, false, (uint32_t)i);
  }
  l.angenommen(5, 1, 100);
  l.gelesen(A, true, true, 200);
  TEST_ASSERT_EQUAL_UINT32(0, l.verloren());
  TEST_ASSERT_EQUAL(PLAETZE, l.offen());
}

static void test_ueberlauf_von_millis() {
  Liste l;
  l.gelesen(A, true, false, 0xFFFFFFF0u);
  TEST_ASSERT_FALSE(l.gelesen(A, true, false, 0x10u));  // 32 ms später
  l.angenommen(1, 1, 0xFFFFFFF0u);
  TEST_ASSERT_NULL(l.faellig(0x100u));
  TEST_ASSERT_NOT_NULL(l.faellig(NACHTRAG_MS));
}

static void test_nummer_gueltig() {
  TEST_ASSERT_TRUE(nummer_gueltig("276098100123456"));
  TEST_ASSERT_TRUE(nummer_gueltig("999274877906943"));
  TEST_ASSERT_FALSE(nummer_gueltig("999274877906944"));  // mehr als 38 Bit
  TEST_ASSERT_FALSE(nummer_gueltig("27609810012345"));
  TEST_ASSERT_FALSE(nummer_gueltig("2760981001234567"));
  TEST_ASSERT_FALSE(nummer_gueltig("27609810012345a"));
  TEST_ASSERT_FALSE(nummer_gueltig(""));
  TEST_ASSERT_FALSE(nummer_gueltig(nullptr));
}

static void test_vom_paket_zur_sichtung() {
  uint8_t paket[fdxb::PAKET_LAENGE];
  fdxb::paketBauen(276, 98100123456ULL, true, paket);
  fdxb::Parser p;
  Liste l;
  p.verarbeite(0x00);  // Störung vor dem Paket
  p.verarbeite(0xFF);
  int nummern = 0;
  for (uint8_t b : paket)
    if (p.verarbeite(b) == fdxb::Ergebnis::Nummer) {
      nummern++;
      l.gelesen(p.nummer().text, p.nummer().tier, false, 5);
    }
  TEST_ASSERT_EQUAL(1, nummern);
  TEST_ASSERT_EQUAL_STRING("276098100123456", l.letzte()->nummer);
  TEST_ASSERT_TRUE(l.letzte()->tier);
  TEST_ASSERT_TRUE(nummer_gueltig(l.letzte()->nummer));
}

int main(int, char **) {
  UNITY_BEGIN();
  RUN_TEST(test_erste_lesung_sofort);
  RUN_TEST(test_nachtrag_gebuendelt);
  RUN_TEST(test_lesung_waehrend_der_meldung_bleibt_offen);
  RUN_TEST(test_neue_sichtung_nach_pause);
  RUN_TEST(test_zwei_chips_abwechselnd);
  RUN_TEST(test_ohne_verbindung_gehen_die_aeltesten_verloren);
  RUN_TEST(test_gemeldete_machen_platz);
  RUN_TEST(test_ueberlauf_von_millis);
  RUN_TEST(test_nummer_gueltig);
  RUN_TEST(test_vom_paket_zur_sichtung);
  return UNITY_END();
}
