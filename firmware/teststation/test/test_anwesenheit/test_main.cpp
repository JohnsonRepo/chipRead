// Tests der Besuchserkennung mit dem Entfernungssensor, ohne Hardware: pio test -e native
#include <anwesenheit.h>
#include <string.h>
#include <unity.h>

using anwesenheit::Besuch;
using anwesenheit::KEIN_ZIEL;
using anwesenheit::Melder;

namespace {

Besuch fertig[8];
int n_fertig = 0;

void merken(const Besuch& b, void*) { fertig[n_fertig++] = b; }

const char* A = "276098100000001";
const char* B = "276098100000002";

// Messwerte alle 100 ms von t0 bis vor t1, wie der Sensor im Dauerbetrieb
uint32_t reihe(Melder& m, uint32_t t0, uint32_t t1, uint16_t mm, uint16_t aufbau = 1) {
  for (uint32_t t = t0; t < t1; t += 100) {
    m.messung(mm, t, aufbau);
    m.pruefen(t);
  }
  return t1;
}

}  // namespace

void setUp() { n_fertig = 0; }
void tearDown() {}

void test_ausreisser_ergibt_keinen_besuch() {
  Melder m(1, merken, nullptr);
  reihe(m, 0, 1000, KEIN_ZIEL);
  m.messung(80, 1000, 1);              // ein einzelner naher Wert
  reihe(m, 1100, 2000, KEIN_ZIEL);
  m.messung(80, 2000, 1);              // zwei nahe Werte = 200 ms, unter ein_ms
  m.messung(80, 2100, 1);
  reihe(m, 2200, 40000, 900);
  TEST_ASSERT_FALSE(m.offen());
  TEST_ASSERT_EQUAL(0, n_fertig);
  TEST_ASSERT_EQUAL_UINT32(1, m.naechsteId());
}

void test_besuch_beginnt_und_endet() {
  Melder m(5, merken, nullptr);
  reihe(m, 0, 1000, KEIN_ZIEL);
  TEST_ASSERT_FALSE(m.messung(120, 1000, 2));
  TEST_ASSERT_FALSE(m.messung(110, 1100, 2));
  TEST_ASSERT_FALSE(m.messung(100, 1200, 2));
  TEST_ASSERT_TRUE(m.messung(90, 1300, 2));     // 300 ms nah: Besuch beginnt
  TEST_ASSERT_TRUE(m.offen());
  TEST_ASSERT_TRUE(m.nah());
  TEST_ASSERT_EQUAL_UINT32(5, m.besuch().id);
  TEST_ASSERT_EQUAL_UINT32(1000, m.besuch().von_ms);   // ab dem ersten nahen Wert
  reihe(m, 1400, 11000, 60);                      // 10 s am Napf
  reihe(m, 11000, 41000, KEIN_ZIEL);              // weg, 30 s Lücke reichen noch nicht
  TEST_ASSERT_TRUE(m.offen());
  reihe(m, 41000, 42000, KEIN_ZIEL);
  TEST_ASSERT_FALSE(m.offen());
  TEST_ASSERT_EQUAL(1, n_fertig);
  const Besuch& b = fertig[0];
  TEST_ASSERT_EQUAL_UINT32(5, b.id);
  TEST_ASSERT_EQUAL_UINT32(1000, b.von_ms);
  TEST_ASSERT_EQUAL_UINT32(10900, b.bis_ms);
  TEST_ASSERT_EQUAL_UINT16(60, b.min_mm);
  TEST_ASSERT_EQUAL_UINT16(2, b.aufbau);
  TEST_ASSERT_EQUAL_UINT32(0, b.lesungen);
  TEST_ASSERT_EQUAL_STRING("", b.nummer);
  // ab Beginn (1300) bis "nah" endet (500 ms nach 10900): ca. 10,1 s im Sichtfeld
  TEST_ASSERT_UINT32_WITHIN(200, 10100, b.nah_ms);
  TEST_ASSERT_EQUAL_UINT32(6, m.naechsteId());
}

void test_min_mm_auch_aus_der_entprellung() {
  Melder m(1, merken, nullptr);
  m.messung(40, 0, 1);
  m.messung(150, 100, 1);
  m.messung(150, 200, 1);
  TEST_ASSERT_TRUE(m.messung(150, 300, 1));
  TEST_ASSERT_EQUAL_UINT16(40, m.besuch().min_mm);
}

void test_kopf_kurz_gehoben_teilt_den_besuch_nicht() {
  Melder m(1, merken, nullptr);
  reihe(m, 0, 5000, 80);
  reihe(m, 5000, 15000, KEIN_ZIEL);   // 10 s weg
  reihe(m, 15000, 20000, 80);
  reihe(m, 20000, 52000, KEIN_ZIEL);
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_UINT32(0, fertig[0].von_ms);
  TEST_ASSERT_EQUAL_UINT32(19900, fertig[0].bis_ms);
  TEST_ASSERT_UINT32_WITHIN(400, 10000, fertig[0].nah_ms);
}

void test_hysterese() {
  Melder m(1, merken, nullptr);   // Schwelle 200, Hysterese 30
  reihe(m, 0, 1000, 190);
  TEST_ASSERT_TRUE(m.nah());
  reihe(m, 1000, 3000, 220);      // über der Schwelle, unter Schwelle + Hysterese: bleibt nah
  TEST_ASSERT_TRUE(m.nah());
  reihe(m, 3000, 4000, 235);
  TEST_ASSERT_FALSE(m.nah());
  reihe(m, 4000, 5000, 220);      // von fern kommend zählt wieder die Schwelle
  TEST_ASSERT_FALSE(m.nah());
}

void test_schwelle_einstellbar() {
  Melder m(1, merken, nullptr);
  anwesenheit::Einstellung e;
  e.schwelle_mm = 100;
  m.einstellen(e);
  reihe(m, 0, 1000, 150);
  TEST_ASSERT_FALSE(m.offen());
  reihe(m, 1000, 2000, 90);
  TEST_ASSERT_TRUE(m.offen());
}

void test_lesungen_werden_zugeordnet() {
  Melder m(1, merken, nullptr);
  m.lesung(B, 0);                 // zu früh, gehört nicht dazu
  reihe(m, 0, 10000, KEIN_ZIEL);
  m.lesung(A, 10000);             // 2 s vor dem Beginn: gehört dazu
  reihe(m, 10000, 12000, KEIN_ZIEL);
  reihe(m, 12000, 15000, 70);
  m.lesung(A, 15000);
  m.lesung(A, 15500);
  reihe(m, 15000, 50000, KEIN_ZIEL);
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_UINT32(3, fertig[0].lesungen);
  TEST_ASSERT_EQUAL_STRING(A, fertig[0].nummer);
  TEST_ASSERT_FALSE(fertig[0].mehrere);
}

void test_alte_lesung_und_zweite_katze() {
  Melder m(1, merken, nullptr);
  m.lesung(B, 0);
  reihe(m, 0, 10000, KEIN_ZIEL);
  reihe(m, 10000, 12000, 70);     // Lesung 10 s vorher: zu alt
  m.lesung(A, 12000);
  m.lesung(B, 13000);
  m.abschliessen();
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_UINT32(2, fertig[0].lesungen);
  TEST_ASSERT_EQUAL_STRING(A, fertig[0].nummer);
  TEST_ASSERT_TRUE(fertig[0].mehrere);
}

void test_lesung_waehrend_der_entprellung() {
  Melder m(1, merken, nullptr);
  m.messung(80, 1000, 1);
  m.lesung(A, 1100);              // vor dem entprellten Beginn, aber nach dem ersten nahen Wert
  m.messung(80, 1200, 1);
  m.messung(80, 1300, 1);
  TEST_ASSERT_TRUE(m.offen());
  TEST_ASSERT_EQUAL_UINT32(1, m.besuch().lesungen);
}

void test_sensor_still_schliesst_den_besuch() {
  Melder m(1, merken, nullptr);
  reihe(m, 0, 2000, 80);
  TEST_ASSERT_TRUE(m.nah());
  m.pruefen(3500);                // 1,6 s ohne Messwert
  TEST_ASSERT_FALSE(m.nah());
  TEST_ASSERT_TRUE(m.offen());
  m.pruefen(32000);
  TEST_ASSERT_EQUAL(1, n_fertig);
}

void test_ueberlauf_von_millis() {
  Melder m(1, merken, nullptr);
  uint32_t t0 = 0xFFFFFFFFu - 2000;
  for (uint32_t i = 0; i < 40; i++) m.messung(80, t0 + i * 100, 1);   // läuft über 0
  TEST_ASSERT_TRUE(m.offen());
  uint32_t t = t0 + 4000;
  for (uint32_t i = 0; i < 320; i++, t += 100) {
    m.messung(KEIN_ZIEL, t, 1);
    m.pruefen(t);
  }
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_UINT32_WITHIN(300, 3900, fertig[0].nah_ms);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_ausreisser_ergibt_keinen_besuch);
  RUN_TEST(test_besuch_beginnt_und_endet);
  RUN_TEST(test_min_mm_auch_aus_der_entprellung);
  RUN_TEST(test_kopf_kurz_gehoben_teilt_den_besuch_nicht);
  RUN_TEST(test_hysterese);
  RUN_TEST(test_schwelle_einstellbar);
  RUN_TEST(test_lesungen_werden_zugeordnet);
  RUN_TEST(test_alte_lesung_und_zweite_katze);
  RUN_TEST(test_lesung_waehrend_der_entprellung);
  RUN_TEST(test_sensor_still_schliesst_den_besuch);
  RUN_TEST(test_ueberlauf_von_millis);
  return UNITY_END();
}
