// Tests: wann umgeschaltet wird und was in der SMS steht. pio test -e native
#include <smsweg.h>
#include <stdio.h>
#include <string.h>
#include <unity.h>

#include <string>

using namespace smsweg;

void setUp() {}
void tearDown() {}

static std::string nummer(const char *ein) {
  char n[20] = "";
  return nummer_ordnen(ein, n, sizeof n) ? n : "-";
}

void test_nummer() {
  TEST_ASSERT_EQUAL_STRING("+491701234567", nummer("+491701234567").c_str());
  TEST_ASSERT_EQUAL_STRING("+491701234567", nummer("0170 1234567").c_str());
  TEST_ASSERT_EQUAL_STRING("+491701234567", nummer("0049 170/123-4567").c_str());
  TEST_ASSERT_EQUAL_STRING("+436601234567", nummer("+43 660 1234567").c_str());
  for (const char *falsch : {"", "+", "110", "0170", "congstar", "+49 (0)170 1234567", "170 1234567",
                             "+4917012345678901234", "0170 1234567;ATD0190", "+49170+1234567"})
    TEST_ASSERT_EQUAL_STRING("-", nummer(falsch).c_str());
  char k[16];
  nummer_kurz("+491701234567", k, sizeof k);
  TEST_ASSERT_EQUAL_STRING("+49…567", k);
  nummer_kurz("", k, sizeof k);
  TEST_ASSERT_EQUAL_STRING("keine", k);
}

void test_ascii() {
  char t[40];
  nach_ascii("Tür schließt, Größe Ä\n„x“", t, sizeof t);
  TEST_ASSERT_EQUAL_STRING("Tuer schliesst, Groesse Ae ?x?", t);
  nach_ascii("a\x1A" "b\x1B" "c", t, sizeof t);  // Strg+Z und ESC steuern das Modem
  TEST_ASSERT_EQUAL_STRING("a b c", t);
  char eng[4];
  nach_ascii("abü", eng, sizeof eng);  // passt nicht mehr ganz
  TEST_ASSERT_EQUAL_STRING("ab", eng);
}

void test_alter() {
  char t[32];
  alter_text(t, sizeof t, 20000);
  TEST_ASSERT_EQUAL_STRING("gerade eben", t);
  alter_text(t, sizeof t, 5 * 60000 + 1000);
  TEST_ASSERT_EQUAL_STRING("vor 5 min", t);
  alter_text(t, sizeof t, 130 * 60000);
  TEST_ASSERT_EQUAL_STRING("vor 2 h 10 min", t);
  alter_text(t, sizeof t, 3u * 24 * 3600000);
  TEST_ASSERT_EQUAL_STRING("vor 3 Tagen", t);
}

// ---- Umschalter

void test_umschalten_nach_dem_start_ohne_wlan() {
  Umschalter u;
  TEST_ASSERT_FALSE(u.takt(false, 5000));
  TEST_ASSERT_FALSE(u.takt(false, 5000 + WARTEN_MS - 1));
  TEST_ASSERT_TRUE(u.takt(false, 5000 + WARTEN_MS));
}

void test_kurzer_aussetzer_schaltet_nicht_um() {
  Umschalter u;
  uint32_t t = 0;
  for (; t < 5000; t += 100) u.takt(false, t);
  for (; t < 3600000; t += 100) TEST_ASSERT_FALSE(u.takt(true, t));
  for (const uint32_t e = t + 50000; t < e; t += 100) TEST_ASSERT_FALSE(u.takt(false, t));
  for (const uint32_t e = t + 60000; t < e; t += 100) TEST_ASSERT_FALSE(u.takt(true, t));
  // Der nächste Ausfall zählt wieder von vorn
  for (const uint32_t e = t + 59000; t < e; t += 100) TEST_ASSERT_FALSE(u.takt(false, t));
}

void test_wlan_das_nur_blinkt_zaehlt_als_weg() {
  Umschalter u;
  uint32_t t = 0;
  bool an = false;
  for (int i = 0; i < 10 && !an; i++) {  // 20 s weg, 3 s da
    for (const uint32_t e = t + 20000; t < e; t += 100) an = u.takt(false, t);
    for (const uint32_t e = t + 3000; t < e; t += 100) u.takt(true, t);
  }
  TEST_ASSERT_TRUE(an);
  TEST_ASSERT_TRUE(t < 90000);
}

void test_zurueck_erst_wenn_der_server_antwortet() {
  Umschalter u;
  u.takt(false, 0);
  TEST_ASSERT_TRUE(u.takt(false, 60000));
  TEST_ASSERT_TRUE(u.takt(true, 61000));
  TEST_ASSERT_TRUE(u.takt(true, 600000));  // WLAN da, aber der Mac ist aus
  u.server_antwortet();
  TEST_ASSERT_FALSE(u.takt(true, 600100));
  TEST_ASSERT_FALSE(u.takt(false, 601000));  // gleich wieder weg: noch einmal 60 s warten
}

void test_umschalter_ueberlauf_von_millis() {
  Umschalter u;
  const uint32_t t = 0xFFFFFFFFu - 30000;
  u.takt(false, t);
  TEST_ASSERT_FALSE(u.takt(false, t + 59000));
  TEST_ASSERT_TRUE(u.takt(false, t + 60000));
}

// ---- Konto

void test_konto() {
  Konto k;
  uint32_t t = 1000;
  for (int i = 0; i < SMS_JE_STUNDE; i++, t += 1000) {
    TEST_ASSERT_TRUE(k.darf(false, t));
    k.gesendet(t);
  }
  TEST_ASSERT_FALSE(k.darf(false, t));
  TEST_ASSERT_TRUE(k.darf(true, t));  // ein Fang geht noch
  for (int i = SMS_JE_STUNDE; i < SMS_JE_STUNDE_FANG; i++, t += 1000) k.gesendet(t);
  TEST_ASSERT_FALSE(k.darf(true, t));
  TEST_ASSERT_TRUE(k.darf(true, 1000 + STUNDE_MS));
  TEST_ASSERT_FALSE(k.darf(false, 1000 + STUNDE_MS));
  TEST_ASSERT_TRUE(k.darf(false, t + STUNDE_MS));
}

// ---- Meldung

struct Aufbau {
  Ereignisse e;
  sichtungen::Liste c;
  Meldung m{e, c};
};

void test_fang_und_chip_in_einer_sms() {
  Aufbau a;
  a.e.neu("fang", "Tür zu", 1000);
  a.c.gelesen("276098100123456", true, false, 61000);
  a.m.beginnen("Falle Süd");
  TEST_ASSERT_EQUAL(2, a.m.offenes(121000));
  TEST_ASSERT_TRUE(a.m.fang());
  TEST_ASSERT_EQUAL_STRING("Falle Sued: Tuer zu, vor 2 min. Chip 276 098100123456, vor 1 min.", a.m.text());
  a.m.erledigt(121000);
  a.m.beginnen("Falle Süd");
  TEST_ASSERT_EQUAL(0, a.m.offenes(122000));
  // Der Server bekommt beides trotzdem noch
  TEST_ASSERT_NOT_NULL(a.e.offen_server());
  TEST_ASSERT_EQUAL(1, a.c.offen());
}

void test_nicht_gesendet_bleibt_offen() {
  Aufbau a;
  a.e.neu("fang", "Tür zu", 1000);
  a.m.beginnen("Falle");
  TEST_ASSERT_EQUAL(1, a.m.offenes(2000));
  a.m.beginnen("Falle");  // erledigt() kam nicht
  TEST_ASSERT_EQUAL(1, a.m.offenes(3000));
}

void test_was_der_server_weiss_braucht_keine_sms() {
  Aufbau a;
  a.e.neu("fang", "Tür zu", 1000);
  a.c.gelesen("276098100123456", true, false, 1000);
  a.e.server_hat(a.e.offen_server()->nr);
  a.c.angenommen(1, 1, 2000);
  a.m.beginnen("Falle");
  TEST_ASSERT_EQUAL(0, a.m.offenes(3000));
}

// Der Fallenserver ist über das Handynetz erreichbar: Chips hat er, ein Fang geht zusätzlich per SMS hinaus
void test_fang_ueber_lte_geht_auch_per_sms() {
  Aufbau a;
  a.m.beginnen("Falle");
  a.c.gelesen("276098100123456", true, false, 1000);
  TEST_ASSERT_EQUAL(0, a.m.offenes(2000, false));  // Chips allein nicht
  a.e.neu("fang", "Tür zu", 2000);
  const uint32_t nr = a.e.offen_server()->nr;
  a.e.server_hat(nr, true);
  TEST_ASSERT_NULL(a.e.offen_server());
  TEST_ASSERT_NOT_NULL(a.e.offen_sms(0));
  for (int i = 0; i < 7; i++) a.e.neu("x", "voll", 2100);  // der offene Fang behält seinen Platz
  TEST_ASSERT_EQUAL(nr, a.e.offen_sms(0)->nr);
  a.m.beginnen("Falle");
  TEST_ASSERT_TRUE(a.m.offenes(3000, false) >= 2);  // mit dem Chip zusammen
  TEST_ASSERT_TRUE(a.m.fang());
  TEST_ASSERT_NOT_NULL(strstr(a.m.text(), "Tuer zu"));
  a.m.erledigt(3000);
  TEST_ASSERT_TRUE(!a.e.offen_sms(0) || a.e.offen_sms(0)->nr != nr);
}

void test_nach_dem_ausfall_keine_sms_mehr_fuer_bekanntes() {
  Aufbau a;
  a.e.neu("fang", "Tür zu", 1000);
  a.e.server_hat(a.e.offen_server()->nr, true);
  a.e.sms_vorbei();
  TEST_ASSERT_NULL(a.e.offen_sms(0));
}

void test_derselbe_chip_hoechstens_einmal_je_stunde() {
  Aufbau a;
  uint32_t t = 1000;
  a.c.gelesen("276098100123456", true, false, t);
  a.m.beginnen("Falle");
  TEST_ASSERT_EQUAL(1, a.m.offenes(t));
  a.m.erledigt(t);
  a.c.gelesen("276098100123456", true, false, t += 120000);
  a.c.gelesen("900012345678901", true, false, t);
  a.m.beginnen("Falle");
  TEST_ASSERT_EQUAL(1, a.m.offenes(t));
  TEST_ASSERT_NOT_NULL(strstr(a.m.text(), "900 012345678901"));
  TEST_ASSERT_NULL(strstr(a.m.text(), "276"));
  a.m.erledigt(t);
  a.c.gelesen("276098100123456", true, false, t += STUNDE_MS);
  a.m.beginnen("Falle");
  TEST_ASSERT_EQUAL(1, a.m.offenes(t));
}

void test_viele_chips_verteilen_sich_auf_mehrere_sms() {
  Aufbau a;
  char n[16];
  for (int i = 0; i < 12; i++) {
    snprintf(n, sizeof n, "2760981000000%02d", i);
    a.c.gelesen(n, true, false, 1000);
  }
  int chips = 0, sms = 0;
  for (;; sms++) {
    a.m.beginnen("Testfalle");
    const int k = a.m.offenes(2000);
    if (!k) break;
    TEST_ASSERT_TRUE(strlen(a.m.text()) <= SMS_MAX);
    chips += k;
    a.m.erledigt(2000);
  }
  TEST_ASSERT_EQUAL(12, chips);
  TEST_ASSERT_EQUAL(3, sms);  // 4 je SMS
}

void test_langer_name_und_langer_text() {
  Aufbau a;
  a.e.neu("fang", "ÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ", 0);
  a.m.beginnen("ÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜÜ");
  TEST_ASSERT_EQUAL(1, a.m.offenes(200u * 60000));
  TEST_ASSERT_TRUE(strlen(a.m.text()) <= SMS_MAX);
  for (const char *p = a.m.text(); *p; p++) TEST_ASSERT_TRUE(*p >= 0x20 && *p < 0x7F);
}

void test_ereignisse_ueberlauf() {
  Ereignisse e;
  char t[16];
  for (int i = 1; i <= 8; i++) {
    snprintf(t, sizeof t, "Nr %d", i);
    e.neu("fang", t, i);
  }
  e.sms_erledigt(3);
  e.neu("fang", "Nr 9", 9);  // ersetzt Nr 3: Davon weiß schon jemand
  TEST_ASSERT_EQUAL_STRING("Nr 1", e.offen_server()->text);
  int n = 0;
  for (const Ereignis *x = e.offen_sms(0); x; x = e.offen_sms(x->nr)) {
    TEST_ASSERT_TRUE(strcmp(x->text, "Nr 3") != 0);
    n++;
  }
  TEST_ASSERT_EQUAL(8, n);
  e.server_hat(1);
  e.neu("fang", "Nr 10", 10);  // nimmt den Platz von Nr 1
  TEST_ASSERT_EQUAL_STRING("Nr 2", e.offen_server()->text);
}

void test_sichtungen_aus_der_sms_machen_platz() {
  sichtungen::Liste c;
  char n[16];
  for (size_t i = 0; i < sichtungen::PLAETZE; i++) {
    snprintf(n, sizeof n, "2760981000000%02u", (unsigned)i);
    c.gelesen(n, true, false, 1000);
  }
  c.sms_erledigt(5);
  c.gelesen("900012345678901", true, false, 2000);
  TEST_ASSERT_EQUAL(1, c.offen_sms(0)->nr);  // Nr. 1 blieb, Nr. 5 ging
  TEST_ASSERT_EQUAL(6, c.offen_sms(4)->nr);
  TEST_ASSERT_EQUAL(1, c.verloren());
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_nummer);
  RUN_TEST(test_ascii);
  RUN_TEST(test_alter);
  RUN_TEST(test_umschalten_nach_dem_start_ohne_wlan);
  RUN_TEST(test_kurzer_aussetzer_schaltet_nicht_um);
  RUN_TEST(test_wlan_das_nur_blinkt_zaehlt_als_weg);
  RUN_TEST(test_zurueck_erst_wenn_der_server_antwortet);
  RUN_TEST(test_umschalter_ueberlauf_von_millis);
  RUN_TEST(test_konto);
  RUN_TEST(test_fang_und_chip_in_einer_sms);
  RUN_TEST(test_nicht_gesendet_bleibt_offen);
  RUN_TEST(test_was_der_server_weiss_braucht_keine_sms);
  RUN_TEST(test_fang_ueber_lte_geht_auch_per_sms);
  RUN_TEST(test_nach_dem_ausfall_keine_sms_mehr_fuer_bekanntes);
  RUN_TEST(test_derselbe_chip_hoechstens_einmal_je_stunde);
  RUN_TEST(test_viele_chips_verteilen_sich_auf_mehrere_sms);
  RUN_TEST(test_langer_name_und_langer_text);
  RUN_TEST(test_ereignisse_ueberlauf);
  RUN_TEST(test_sichtungen_aus_der_sms_machen_platz);
  return UNITY_END();
}
