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

void test_tof_live() {
  TofLive t{87, true, true, 12, 40, 200};
  size_t l = tof(puf, sizeof(puf), t);
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"tof\",\"mm\":87,\"nah\":1,\"ok\":1,\"id\":12,\"tb\":40,\"sw\":200}", puf);
  TEST_ASSERT_EQUAL(strlen(puf), l);
  TofLive leer{-1, false, false, 0, 0, 200};
  tof(puf, sizeof(puf), leer);
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"mm\":-1,\"nah\":0,\"ok\":0"));
}

void test_tof_besuch() {
  TofDatensatz d{};
  d.id = 12;
  d.boot = 3;
  d.aufbau = 2;
  d.von_s = 100;
  d.bis_s = 160;
  d.nah_s = 41;
  d.min_mm = 35;
  d.lesungen = 7;
  strcpy(d.nummer, "276098100123456");
  tofBesuch(puf, sizeof(puf), d, 1763650000);
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"tbes\",\"id\":12,\"von\":1763650100,\"bis\":1763650160,\"vs\":100,\"bs\":160,"
                           "\"boot\":3,\"a\":2,\"ns\":41,\"mm\":35,\"n\":7,\"nr\":\"276098100123456\",\"mehr\":0}",
                           puf);
  // ohne Lesung und ohne Uhr
  TofDatensatz o{};
  o.id = 13;
  o.min_mm = 0xFFFF;
  tofBesuch(puf, sizeof(puf), o, 0);
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"von\":0,\"bis\":0"));
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"mm\":-1,\"n\":0,\"nr\":\"\""));
  // 16 Zeichen ohne Nullbyte im Flash dürfen nicht über das Feld hinaus gelesen werden
  memset(o.nummer, '7', sizeof(o.nummer));
  tofBesuch(puf, sizeof(puf), o, 0);
  TEST_ASSERT_NOT_NULL(strstr(puf, "\"nr\":\"777777777777777\""));
  tofEnde(puf, sizeof(puf), 14);
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"tende\",\"next\":14}", puf);
}

void test_tof_laengste_nachrichten_passen() {
  TofDatensatz d{};
  // von_s und bis_s sind millis() / 1000, also höchstens 4294967 (7 Stellen)
  d.id = 0xFFFFFFFFu;
  d.von_s = d.bis_s = 0xFFFFFFFFu / 1000;
  d.boot = d.aufbau = d.nah_s = d.min_mm = d.lesungen = 0xFFFE;
  d.mehrere = 1;
  strcpy(d.nummer, "999999999999999");
  size_t l = tofBesuch(puf, sizeof(puf), d, 0xFFFFFFFFu);
  TEST_ASSERT_TRUE(l > 0 && l <= MAX_LAENGE);
  TofLive t{-2147483647 - 1, true, true, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFF};
  l = tof(puf, sizeof(puf), t);
  TEST_ASSERT_TRUE(l > 0 && l <= MAX_LAENGE);
}

void test_tof_befehle() {
  const char* j = "{\"tof_schwelle\":180}";
  Befehl b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::TofSchwelle), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(180, b.zahl);
  j = "{\"tof_schwelle\":5}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"tof_schwelle\":5000}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"tof_verlauf_ab\":7}";
  b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::TofVerlauf), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(7, b.zahl);
  // "verlauf_ab" darf nicht in "tof_verlauf_ab" gefunden werden und umgekehrt
  j = "{\"verlauf_ab\":3}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Verlauf), static_cast<int>(befehlLesen(j, strlen(j)).art));
}

void test_live_befehl() {
  const char* j = "{\"live\":0}";
  Befehl b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Live), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(0, b.zahl);
  j = "{\"live\": 1}";
  b = befehlLesen(j, strlen(j));
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Live), static_cast<int>(b.art));
  TEST_ASSERT_EQUAL_UINT32(1, b.zahl);
  j = "{\"live\":2}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"live\":true}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
}

void test_update_befehl() {
  const char* j = "{\"update\":true}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Update), static_cast<int>(befehlLesen(j, strlen(j)).art));
  j = "{\"update\":false}";
  TEST_ASSERT_EQUAL(static_cast<int>(Art::Unbekannt), static_cast<int>(befehlLesen(j, strlen(j)).art));
}

void test_wlan() {
  size_t l = wlan(puf, sizeof(puf), WlanZustand::Bereit, "192.168.178.23");
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"wlan\",\"w\":2,\"ip\":\"192.168.178.23\"}", puf);
  TEST_ASSERT_EQUAL(strlen(puf), l);
  wlan(puf, sizeof(puf), WlanZustand::KeineDaten, "");
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"wlan\",\"w\":3}", puf);
  wlan(puf, sizeof(puf), WlanZustand::Aus, nullptr);
  TEST_ASSERT_EQUAL_STRING("{\"t\":\"wlan\",\"w\":0}", puf);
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
  RUN_TEST(test_tof_live);
  RUN_TEST(test_tof_besuch);
  RUN_TEST(test_tof_laengste_nachrichten_passen);
  RUN_TEST(test_tof_befehle);
  RUN_TEST(test_live_befehl);
  RUN_TEST(test_update_befehl);
  RUN_TEST(test_wlan);
  return UNITY_END();
}
