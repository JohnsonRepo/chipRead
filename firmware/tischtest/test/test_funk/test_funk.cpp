// Nativer Test des Funkprotokolls: pio test -e native
//
// Die Bytefolgen sind unabhängig von funk.cpp erzeugt (Python, struct.pack).
// Dieselben Folgen prüft die App in ios/ChipLeser/ChipLeserTests/ProtokollTests.swift.
// Ändert sich das Protokoll, beide Tests anpassen.
#include <funk.h>
#include <string.h>
#include <unity.h>

namespace {

// Lesefenster offen, noch 47 s von 60 s, Verlauf 3 … 11, 2 Prüfsummenfehler
const uint8_t STATUS_1[funk::STATUS_LAENGE] = {0x01, 0x05, 0xEF, 0xBE, 0x2F, 0x00, 0x3C, 0x00,
                                               0x03, 0x00, 0x0C, 0x00, 0x02, 0x00, 0x05, 0x00};
// Ohne Zeitlimit, Modulschalter, Werte am Anschlag, Sequenznummer übergelaufen
const uint8_t STATUS_2[funk::STATUS_LAENGE] = {0x01, 0x0B, 0x02, 0x01, 0x00, 0x00, 0xFF, 0xFF,
                                               0xFA, 0xFF, 0x04, 0x00, 0xFF, 0xFF, 0xFF, 0x00};
// Land 276, ID 98100123456, Tier-Flag, vor 250 ms gelesen
const uint8_t LESUNG_1[funk::LESUNG_LAENGE] = {0x07, 0x00, 0xFA, 0x00, 0x00, 0x00, 0x14, 0x01, 0x40,
                                               0x17, 0x39, 0xD7, 0x16, 0x00, 0x00, 0x00, 0x02};
// Land 999, größte ID (38 Bit), Daten-Flag, Wiederholung, millis() übergelaufen
const uint8_t LESUNG_2[funk::LESUNG_LAENGE] = {0xFF, 0xFF, 0xE8, 0x03, 0x00, 0x00, 0xE7, 0x03, 0xFF,
                                               0xFF, 0xFF, 0xFF, 0x3F, 0x00, 0x00, 0x00, 0x05};

void test_status_packen() {
  funk::Status s;
  s.lesen = true;
  s.daten = true;
  s.start_kennung = 0xBEEF;
  s.rest_s = 47;
  s.fenster_s = 60;
  s.erste_seq = 3;
  s.naechste_seq = 12;
  s.fehler = 2;
  s.generation = 5;
  uint8_t p[funk::STATUS_LAENGE];
  memset(p, 0xAA, sizeof(p));
  funk::statusPacken(s, p);
  TEST_ASSERT_EQUAL_HEX8_ARRAY(STATUS_1, p, sizeof(p));
}

void test_status_begrenzt_grosse_werte() {
  funk::Status s;
  s.lesen = true;
  s.ohne_limit = true;
  s.modulschalter = true;
  s.start_kennung = 0x0102;
  s.rest_s = 0;
  s.fenster_s = 70000;
  s.erste_seq = 65530;
  s.naechste_seq = 4;
  s.fehler = 100000;
  s.generation = 255;
  uint8_t p[funk::STATUS_LAENGE];
  funk::statusPacken(s, p);
  TEST_ASSERT_EQUAL_HEX8_ARRAY(STATUS_2, p, sizeof(p));
}

void test_lesung_packen() {
  funk::Lesung l;
  l.seq = 7;
  l.ms = 1000;
  l.land = 276;
  l.id = 98100123456ULL;
  l.tier = true;
  uint8_t p[funk::LESUNG_LAENGE];
  memset(p, 0xAA, sizeof(p));
  funk::lesungPacken(l, 1250, false, p);
  TEST_ASSERT_EQUAL_HEX8_ARRAY(LESUNG_1, p, sizeof(p));
}

void test_lesung_alter_bei_ueberlauf_von_millis() {
  funk::Lesung l;
  l.seq = 65535;
  l.ms = 4294967000UL;  // kurz vor dem Überlauf von millis()
  l.land = 999;
  l.id = 274877906943ULL;
  l.zusatzdaten = true;
  uint8_t p[funk::LESUNG_LAENGE];
  funk::lesungPacken(l, 704, true, p);  // 1000 ms später, nach dem Überlauf
  TEST_ASSERT_EQUAL_HEX8_ARRAY(LESUNG_2, p, sizeof(p));
}

void test_befehle() {
  const uint8_t start[] = {0x01};
  funk::Befehl b = funk::befehlLesen(start, sizeof(start));
  TEST_ASSERT_TRUE(b.art == funk::Art::Start);
  TEST_ASSERT_FALSE(b.hat_wert);

  const uint8_t start_ohne_limit[] = {0x01, 0x00, 0x00};
  b = funk::befehlLesen(start_ohne_limit, sizeof(start_ohne_limit));
  TEST_ASSERT_TRUE(b.art == funk::Art::Start);
  TEST_ASSERT_TRUE(b.hat_wert);
  TEST_ASSERT_EQUAL_UINT16(0, b.wert);

  const uint8_t start_600[] = {0x01, 0x58, 0x02};
  b = funk::befehlLesen(start_600, sizeof(start_600));
  TEST_ASSERT_TRUE(b.art == funk::Art::Start);
  TEST_ASSERT_EQUAL_UINT16(600, b.wert);

  const uint8_t stopp[] = {0x02};
  TEST_ASSERT_TRUE(funk::befehlLesen(stopp, sizeof(stopp)).art == funk::Art::Stopp);

  const uint8_t verlauf[] = {0x03, 0x0A, 0x00};
  b = funk::befehlLesen(verlauf, sizeof(verlauf));
  TEST_ASSERT_TRUE(b.art == funk::Art::Verlauf);
  TEST_ASSERT_EQUAL_UINT16(10, b.wert);

  const uint8_t leeren[] = {0x04};
  TEST_ASSERT_TRUE(funk::befehlLesen(leeren, sizeof(leeren)).art == funk::Art::Leeren);

  const uint8_t selbsttest[] = {0x05};
  TEST_ASSERT_TRUE(funk::befehlLesen(selbsttest, sizeof(selbsttest)).art == funk::Art::Selbsttest);
}

void test_unbekannte_befehle() {
  const uint8_t unbekannt[] = {0x09, 0x01, 0x02};
  TEST_ASSERT_TRUE(funk::befehlLesen(unbekannt, sizeof(unbekannt)).art == funk::Art::Unbekannt);
  TEST_ASSERT_TRUE(funk::befehlLesen(unbekannt, 0).art == funk::Art::Unbekannt);
  TEST_ASSERT_TRUE(funk::befehlLesen(nullptr, 3).art == funk::Art::Unbekannt);
  // Ein einzelnes Byte hinter dem Befehl ist kein Wert
  const uint8_t halb[] = {0x01, 0x58};
  funk::Befehl b = funk::befehlLesen(halb, sizeof(halb));
  TEST_ASSERT_TRUE(b.art == funk::Art::Start);
  TEST_ASSERT_FALSE(b.hat_wert);
}

funk::Lesung lesung(uint64_t id) {
  funk::Lesung l;
  l.land = 276;
  l.id = id;
  return l;
}

void test_verlauf_vergibt_sequenznummern() {
  funk::Verlauf v;
  TEST_ASSERT_EQUAL_UINT16(0, v.anzahl());
  TEST_ASSERT_EQUAL_UINT16(0, v.ersteSeq());
  TEST_ASSERT_EQUAL_UINT16(0, v.naechsteSeq());
  TEST_ASSERT_EQUAL_UINT16(0, v.anhaengen(lesung(100)).seq);
  TEST_ASSERT_EQUAL_UINT16(1, v.anhaengen(lesung(101)).seq);
  TEST_ASSERT_EQUAL_UINT16(2, v.anhaengen(lesung(102)).seq);
  TEST_ASSERT_EQUAL_UINT16(3, v.anzahl());
  TEST_ASSERT_EQUAL_UINT16(0, v.ersteSeq());
  TEST_ASSERT_EQUAL_UINT16(3, v.naechsteSeq());

  funk::Lesung l;
  TEST_ASSERT_TRUE(v.hole(1, l));
  TEST_ASSERT_EQUAL_UINT16(1, l.seq);
  TEST_ASSERT_TRUE(l.id == 101);
  TEST_ASSERT_FALSE(v.hole(3, l));
  TEST_ASSERT_FALSE(v.hole(65535, l));
}

void test_verlauf_laeuft_ueber() {
  funk::Verlauf v;
  for (uint16_t i = 0; i < funk::Verlauf::MAX + 5; i++) v.anhaengen(lesung(1000 + i));
  TEST_ASSERT_EQUAL_UINT16(funk::Verlauf::MAX, v.anzahl());
  TEST_ASSERT_EQUAL_UINT16(5, v.ersteSeq());
  TEST_ASSERT_EQUAL_UINT16(funk::Verlauf::MAX + 5, v.naechsteSeq());

  funk::Lesung l;
  TEST_ASSERT_FALSE(v.hole(4, l));  // herausgefallen
  TEST_ASSERT_TRUE(v.hole(5, l));
  TEST_ASSERT_TRUE(l.id == 1005);
  TEST_ASSERT_TRUE(v.hole(funk::Verlauf::MAX + 4, l));
  TEST_ASSERT_TRUE(l.id == 1000u + funk::Verlauf::MAX + 4);
}

void test_verlauf_ab_seq() {
  funk::Verlauf v;
  TEST_ASSERT_EQUAL_UINT16(0, v.abSeq(0));  // leer: nichts zu senden
  for (uint16_t i = 0; i < funk::Verlauf::MAX + 5; i++) v.anhaengen(lesung(i));
  TEST_ASSERT_EQUAL_UINT16(5, v.abSeq(0));    // davor: ab der ältesten
  TEST_ASSERT_EQUAL_UINT16(5, v.abSeq(5));
  TEST_ASSERT_EQUAL_UINT16(50, v.abSeq(50));
  TEST_ASSERT_EQUAL_UINT16(funk::Verlauf::MAX + 5, v.abSeq(funk::Verlauf::MAX + 5));  // dahinter
  TEST_ASSERT_EQUAL_UINT16(funk::Verlauf::MAX + 5, v.abSeq(funk::Verlauf::MAX + 500));
}

void test_verlauf_leeren_zaehlt_weiter() {
  funk::Verlauf v;
  v.anhaengen(lesung(1));
  v.anhaengen(lesung(2));
  TEST_ASSERT_EQUAL_UINT8(0, v.generation());
  v.leeren();
  TEST_ASSERT_EQUAL_UINT8(1, v.generation());
  TEST_ASSERT_EQUAL_UINT16(0, v.anzahl());
  TEST_ASSERT_EQUAL_UINT16(2, v.ersteSeq());
  TEST_ASSERT_EQUAL_UINT16(2, v.naechsteSeq());
  funk::Lesung l;
  TEST_ASSERT_FALSE(v.hole(1, l));
  TEST_ASSERT_EQUAL_UINT16(2, v.anhaengen(lesung(3)).seq);  // die Nummer wird nicht neu vergeben
  TEST_ASSERT_TRUE(v.hole(2, l));
  TEST_ASSERT_TRUE(l.id == 3);
}

void test_verlauf_ueberlauf_der_sequenznummer() {
  funk::Verlauf v;
  for (uint32_t i = 0; i < 65536u + 3; i++) v.anhaengen(lesung(i));
  TEST_ASSERT_EQUAL_UINT16(3, v.naechsteSeq());
  TEST_ASSERT_EQUAL_UINT16(static_cast<uint16_t>(3 - funk::Verlauf::MAX), v.ersteSeq());
  funk::Lesung l;
  TEST_ASSERT_TRUE(v.hole(65535, l));
  TEST_ASSERT_TRUE(l.id == 65535);
  TEST_ASSERT_TRUE(v.hole(2, l));
  TEST_ASSERT_TRUE(l.id == 65538);
  TEST_ASSERT_FALSE(v.hole(3, l));
  TEST_ASSERT_EQUAL_UINT16(65535, v.abSeq(65535));
  TEST_ASSERT_EQUAL_UINT16(v.ersteSeq(), v.abSeq(static_cast<uint16_t>(v.ersteSeq() - 10)));
}

}  // namespace

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_status_packen);
  RUN_TEST(test_status_begrenzt_grosse_werte);
  RUN_TEST(test_lesung_packen);
  RUN_TEST(test_lesung_alter_bei_ueberlauf_von_millis);
  RUN_TEST(test_befehle);
  RUN_TEST(test_unbekannte_befehle);
  RUN_TEST(test_verlauf_vergibt_sequenznummern);
  RUN_TEST(test_verlauf_laeuft_ueber);
  RUN_TEST(test_verlauf_ab_seq);
  RUN_TEST(test_verlauf_leeren_zaehlt_weiter);
  RUN_TEST(test_verlauf_ueberlauf_der_sequenznummer);
  return UNITY_END();
}
