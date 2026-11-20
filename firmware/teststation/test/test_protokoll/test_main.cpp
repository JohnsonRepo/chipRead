// Tests der JSON-Nachrichten, ohne Hardware: pio test -e native
#include <protokoll.h>
#include <string.h>
#include <unity.h>

using namespace protokoll;

void setUp() {}
void tearDown() {}

namespace {

char puf[MAX_LAENGE + 20];

protokoll::Datensatz beispiel() {
  protokoll::Datensatz d{};
  d.id = 57;
  d.boot = 3;
  d.aufbau = 2;
  d.von_s = 100;
  d.bis_s = 142;
  d.lesungen = 14;
  strcpy(d.nummer, "276098100123456");
  return d;
}

}  // namespace

void test_lesung() {
  size_t l = lesung(puf, sizeof(puf), "276098100123456", 1763650012, 812, 3, 2, 57, 5);
  TEST_ASSERT_EQUAL_STRING(
      "{\"t\":\"lesung\",\"nr\":\"276098100123456\",\"zeit\":1763650012,\"s\":812,\"boot\":3,\"a\":2,"
      "\"id\":57,\"n\":5}",
      puf);
  TEST_ASSERT_EQUAL(strlen(puf), l);
}

void test_besuch_mit_und_ohne_uhr() {
  besuch(puf, sizeof(puf), beispiel(), 1763650000, false);
  TEST_ASSERT_EQUAL_STRING(
      "{\"t\":\"besuch\",\"id\":57,\"nr\":\"276098100123456\",\"von\":1763650100,\"bis\":1763650142,"
      "\"vs\":100,\"bs\":142,\"boot\":3,\"n\":14,\"a\":2,\"offen\":0}",
      puf);
  besuch(puf, sizeof(puf), beispiel(), 0, true);
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"von\":0,\"bis\":0,"));
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"offen\":1}"));
}

void test_laengste_nachrichten_passen() {
  protokoll::Datensatz d{};
  d.id = d.von_s = d.bis_s = d.lesungen = 0xFFFFFFFFu;
  d.boot = d.aufbau = 0xFFFF;
  strcpy(d.nummer, "999999999999999");
  size_t l = besuch(puf, sizeof(puf), d, 0xFFFFFFFFu, true);
  TEST_ASSERT_TRUE(l > 0 && l <= MAX_LAENGE);
  Status s{0xFFFFFFFFu, true, 0xFFFF, 0xFFFF, "1234567890123456", 0xFFFFFFFFu, 0xFFFFFFFFu,
           0xFFFFFFFFu, 0xFFFFFFFFu, 255};
  l = status(puf, sizeof(puf), s);
  TEST_ASSERT_TRUE(l > 0 && l <= MAX_LAENGE);
  l = lesung(puf, sizeof(puf), "999999999999999", 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFF, 0xFFFF, 0xFFFFFFFFu,
             0xFFFFFFFFu);
  TEST_ASSERT_TRUE(l > 0 && l <= MAX_LAENGE);
}

void test_name_wird_bereinigt() {
  Status s{};
  s.aufbau_name = "Keil \"+45\"\\x";
  status(puf, sizeof(puf), s);
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"name\":\"Keil +45x\""));
}

void test_zu_kleiner_puffer() {
  char p[30];
  const char* soll = "{\"t\":\"ende\",\"next\":5}";   // 21 Zeichen, braucht 22 Byte
  TEST_ASSERT_EQUAL(0, ende(p, 21, 5));
  TEST_ASSERT_EQUAL(strlen(soll), ende(p, 22, 5));
  TEST_ASSERT_EQUAL_STRING(soll, p);
}

void test_befehle() {
  const char* j = "{\"zeit\": 1763650000}";
  Befehl b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Zeit), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(1763650000u, b.zahl);

  j = "{\"aufbau\":4,\"name\":\"Keil +45\"}";
  b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Aufbau), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(4, b.zahl);
  TEST_ASSERT_EQUAL_STRING("Keil +45", b.name);

  j = "{\"verlauf_ab\":120}";
  b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Verlauf), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(120, b.zahl);

  j = "{\"loeschen\":true}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Loeschen), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"test\":true}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Test), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"loeschen\":false}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"zeit\":99999999999}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"aufbau\":70000}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
}

void test_befehl_ohne_nullbyte() {
  // Die App schickt keine Null am Ende: Der Parser darf nur laenge Byte lesen
  char roh[] = {'{', '"', 't', 'e', 's', 't', '"', ':', 't', 'r', 'u', 'e', '}', 'X', 'X'};
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Test), static_cast<int>(befehlLesen(roh, 13).art));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(roh, 10).art));
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_lesung);
  RUN_TEST(test_besuch_mit_und_ohne_uhr);
  RUN_TEST(test_laengste_nachrichten_passen);
  RUN_TEST(test_name_wird_bereinigt);
  RUN_TEST(test_zu_kleiner_puffer);
  RUN_TEST(test_befehle);
  RUN_TEST(test_befehl_ohne_nullbyte);
  return UNITY_END();
}
