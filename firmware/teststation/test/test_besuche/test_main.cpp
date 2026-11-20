// Tests der Besuchslogik, ohne Hardware: pio test -e native
#include <besuche.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

namespace {

besuche::Besuch fertig[16];
int n_fertig = 0;

void merken(const besuche::Besuch& b, void*) { fertig[n_fertig++] = b; }

const char* A = "276098100000001";
const char* B = "276098100000002";

}  // namespace

void setUp() { n_fertig = 0; }
void tearDown() {}

void test_lesungen_ergeben_einen_besuch() {
  besuche::Zaehler z(7, merken, nullptr);
  bool neu = false;
  z.lesung(A, 1000, 3, &neu);
  TEST_ASSERT_TRUE(neu);
  z.lesung(A, 5000, 3, &neu);
  TEST_ASSERT_FALSE(neu);
  const besuche::Besuch& b = z.lesung(A, 30000, 3, &neu);
  TEST_ASSERT_FALSE(neu);
  TEST_ASSERT_EQUAL_UINT32(7, b.id);
  TEST_ASSERT_EQUAL_UINT32(3, b.lesungen);
  TEST_ASSERT_EQUAL_UINT32(1000, b.von_ms);
  TEST_ASSERT_EQUAL_UINT32(30000, b.bis_ms);
  TEST_ASSERT_EQUAL_UINT8(1, z.offen());
  TEST_ASSERT_EQUAL(0, n_fertig);
}

void test_pause_schliesst_besuch() {
  besuche::Zaehler z(1, merken, nullptr);
  z.lesung(A, 1000, 0);
  z.pruefen(1000 + besuche::LUECKE_MS);       // genau die Lücke: noch offen
  TEST_ASSERT_EQUAL(0, n_fertig);
  z.pruefen(1001 + besuche::LUECKE_MS);
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_STRING(A, fertig[0].nummer);
  TEST_ASSERT_EQUAL_UINT8(0, z.offen());
  bool neu = false;
  const besuche::Besuch& b = z.lesung(A, 40000, 0, &neu);
  TEST_ASSERT_TRUE(neu);
  TEST_ASSERT_EQUAL_UINT32(2, b.id);
}

void test_spaete_lesung_ohne_pruefen_beginnt_neuen_besuch() {
  besuche::Zaehler z(1, merken, nullptr);
  z.lesung(A, 0, 0);
  bool neu = false;
  z.lesung(A, besuche::LUECKE_MS + 5000, 0, &neu);
  TEST_ASSERT_TRUE(neu);
  TEST_ASSERT_EQUAL(1, n_fertig);
}

void test_zwei_katzen_gleichzeitig() {
  besuche::Zaehler z(1, merken, nullptr);
  z.lesung(A, 0, 0);
  z.lesung(B, 1000, 0);
  z.lesung(A, 2000, 0);
  TEST_ASSERT_EQUAL_UINT8(2, z.offen());
  z.abschliessen();
  TEST_ASSERT_EQUAL(2, n_fertig);
  TEST_ASSERT_EQUAL_UINT32(3, fertig[0].lesungen + fertig[1].lesungen);   // A zweimal, B einmal
}

void test_anderer_aufbau_beginnt_neuen_besuch() {
  besuche::Zaehler z(1, merken, nullptr);
  z.lesung(A, 0, 1);
  bool neu = false;
  z.lesung(A, 1000, 2, &neu);
  TEST_ASSERT_TRUE(neu);
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_UINT16(1, fertig[0].aufbau);
}

void test_zu_viele_offene_schliesst_den_aeltesten() {
  besuche::Zaehler z(1, merken, nullptr);
  char nr[16];
  for (int i = 0; i < besuche::OFFEN_MAX + 1; i++) {
    snprintf(nr, sizeof(nr), "27609810000001%d", i);
    z.lesung(nr, 100 * i, 0);
  }
  TEST_ASSERT_EQUAL_UINT8(besuche::OFFEN_MAX, z.offen());
  TEST_ASSERT_EQUAL(1, n_fertig);
  TEST_ASSERT_EQUAL_STRING("276098100000010", fertig[0].nummer);
}

void test_millis_ueberlauf() {
  besuche::Zaehler z(1, merken, nullptr);
  z.lesung(A, 0xFFFFF000u, 0);
  bool neu = true;
  z.lesung(A, 0x00000100u, 0, &neu);   // 4352 ms später, über den Überlauf
  TEST_ASSERT_FALSE(neu);
  z.pruefen(0x00000100u + 1000);
  TEST_ASSERT_EQUAL(0, n_fertig);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_lesungen_ergeben_einen_besuch);
  RUN_TEST(test_pause_schliesst_besuch);
  RUN_TEST(test_spaete_lesung_ohne_pruefen_beginnt_neuen_besuch);
  RUN_TEST(test_zwei_katzen_gleichzeitig);
  RUN_TEST(test_anderer_aufbau_beginnt_neuen_besuch);
  RUN_TEST(test_zu_viele_offene_schliesst_den_aeltesten);
  RUN_TEST(test_millis_ueberlauf);
  return UNITY_END();
}
