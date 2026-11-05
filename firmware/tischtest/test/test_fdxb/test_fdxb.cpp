// Nativer Test des FDX-B-Parsers: pio test -e native
#include <fdxb.h>
#include <string.h>
#include <unity.h>

#include <string>
#include <vector>

using fdxb::Ergebnis;

namespace {

// Referenzpaket, unabhängig vom Parser in Python erzeugt:
// Land 276, ID 98100123456, Daten-Flag 0, Tier-Flag 1.
const uint8_t PAKET_276[] = {
    0x02, 0x30, 0x34, 0x37, 0x31, 0x39, 0x33, 0x37, 0x44, 0x36, 0x31, 0x34, 0x31, 0x31, 0x30,
    0x30, 0x31, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x30, 0x79, 0x86, 0x03};

std::vector<uint8_t> baueWlPaket(uint16_t land, uint64_t id, bool tier, uint8_t ende = 0x03) {
  char hex[16];
  std::string text;
  snprintf(hex, sizeof(hex), "%010llX", static_cast<unsigned long long>(id));
  text += std::string(hex).substr(0, 10);
  std::string id_lsb(text.rbegin(), text.rend());
  snprintf(hex, sizeof(hex), "%04X", land);
  std::string l(hex);
  std::string rumpf = id_lsb + std::string(l.rbegin(), l.rend()) + "0" + (tier ? "1" : "0") +
                      "0000" + "000000";
  uint8_t summe = 0;
  for (char c : rumpf) summe ^= static_cast<uint8_t>(c);
  std::vector<uint8_t> p{0x02};
  p.insert(p.end(), rumpf.begin(), rumpf.end());
  p.push_back(summe);
  p.push_back(static_cast<uint8_t>(~summe));
  p.push_back(ende);
  return p;
}

// Füttert alle Bytes und sammelt die gelesenen Nummern.
std::vector<std::string> fuettere(fdxb::Parser& parser, const std::vector<uint8_t>& daten,
                                  int* fehler = nullptr) {
  std::vector<std::string> nummern;
  for (uint8_t b : daten) {
    Ergebnis e = parser.verarbeite(b);
    if (e == Ergebnis::Nummer) nummern.push_back(parser.nummer().text);
    if (e == Ergebnis::Pruefsummenfehler && fehler) (*fehler)++;
  }
  return nummern;
}

std::vector<uint8_t> bytes(const char* s) {
  return std::vector<uint8_t>(s, s + strlen(s));
}

}  // namespace

void setUp() {}
void tearDown() {}

void test_referenzpaket() {
  fdxb::Parser parser;
  auto n = fuettere(parser, std::vector<uint8_t>(PAKET_276, PAKET_276 + sizeof(PAKET_276)));
  TEST_ASSERT_EQUAL(1, n.size());
  TEST_ASSERT_EQUAL_STRING("276098100123456", n[0].c_str());
  TEST_ASSERT_EQUAL(276, parser.nummer().land);
  TEST_ASSERT_TRUE(parser.nummer().tier);
  TEST_ASSERT_FALSE(parser.nummer().zusatzdaten);
}

void test_paketbauer_stimmt_mit_referenz() {
  auto p = baueWlPaket(276, 98100123456ULL, true);
  TEST_ASSERT_EQUAL(sizeof(PAKET_276), p.size());
  TEST_ASSERT_EQUAL_UINT8_ARRAY(PAKET_276, p.data(), p.size());
}

void test_muell_davor_und_dahinter() {
  fdxb::Parser parser;
  std::vector<uint8_t> d{0x00, 0xFF, 0x02, 0x41, '\r', '\n', 0x03};
  auto p = baueWlPaket(999, 123456ULL, false);
  d.insert(d.end(), p.begin(), p.end());
  d.push_back('\r');
  d.push_back('\n');
  auto n = fuettere(parser, d);
  TEST_ASSERT_EQUAL(1, n.size());
  TEST_ASSERT_EQUAL_STRING("999000000123456", n[0].c_str());
}

void test_zwei_pakete_hintereinander() {
  fdxb::Parser parser;
  auto d = baueWlPaket(276, 1ULL, true);
  auto p2 = baueWlPaket(40, fdxb::ID_MAX, true, 0x07);
  d.insert(d.end(), p2.begin(), p2.end());
  auto n = fuettere(parser, d);
  TEST_ASSERT_EQUAL(2, n.size());
  TEST_ASSERT_EQUAL_STRING("276000000000001", n[0].c_str());
  TEST_ASSERT_EQUAL_STRING("040274877906943", n[1].c_str());
}

void test_pruefsummenfehler() {
  fdxb::Parser parser;
  auto p = baueWlPaket(276, 98100123456ULL, true);
  p[5] ^= 0x01;  // eine Ziffer verfälscht: '9' -> '8'
  int fehler = 0;
  auto n = fuettere(parser, p, &fehler);
  TEST_ASSERT_EQUAL(0, n.size());
  TEST_ASSERT_EQUAL(1, fehler);
}

void test_id_zu_gross() {
  fdxb::Parser parser;
  auto n = fuettere(parser, baueWlPaket(276, fdxb::ID_MAX + 1, true));
  TEST_ASSERT_EQUAL(0, n.size());
}

void test_kleinbuchstaben_hex() {
  fdxb::Parser parser;
  auto p = baueWlPaket(276, 98100123456ULL, true);
  // Kleinbuchstaben im Paket, Prüfsumme passend neu berechnen
  for (size_t i = 1; i <= 26; i++)
    if (p[i] >= 'A' && p[i] <= 'F') p[i] = static_cast<uint8_t>(p[i] + 32);
  uint8_t summe = 0;
  for (size_t i = 1; i <= 26; i++) summe ^= p[i];
  p[27] = summe;
  p[28] = static_cast<uint8_t>(~summe);
  auto n = fuettere(parser, p);
  TEST_ASSERT_EQUAL(1, n.size());
  TEST_ASSERT_EQUAL_STRING("276098100123456", n[0].c_str());
}

void test_textzeilen() {
  fdxb::Parser parser;
  auto n = fuettere(parser, bytes("276098100123456\r\n276_098100123456\n"
                                  "276 0981 0012 3456\r"));
  TEST_ASSERT_EQUAL(3, n.size());
  for (auto& s : n) TEST_ASSERT_EQUAL_STRING("276098100123456", s.c_str());
  TEST_ASSERT_FALSE(parser.nummer().tier);
}

void test_ungueltige_textzeilen() {
  fdxb::Parser parser;
  auto n = fuettere(parser, bytes("12345\r\nID276098100123456\r\n2760981001234567\n"
                                  "\r\n27609810012345\n"));
  TEST_ASSERT_EQUAL(0, n.size());
}

void test_zuruecksetzen_verwirft_halbes_paket() {
  fdxb::Parser parser;
  auto p = baueWlPaket(276, 98100123456ULL, true);
  std::vector<uint8_t> haelfte(p.begin(), p.begin() + 15);
  fuettere(parser, haelfte);
  parser.zuruecksetzen();
  std::vector<uint8_t> rest(p.begin() + 15, p.end());
  TEST_ASSERT_EQUAL(0, fuettere(parser, rest).size());
  TEST_ASSERT_EQUAL(1, fuettere(parser, p).size());
}

void test_paketBauen_gleich_referenz() {
  uint8_t p[fdxb::PAKET_LAENGE];
  fdxb::paketBauen(276, 98100123456ULL, true, p);
  TEST_ASSERT_EQUAL_UINT8_ARRAY(PAKET_276, p, sizeof(p));
}

void test_paketBauen_selbsttest_rundlauf() {
  uint8_t p[fdxb::PAKET_LAENGE];
  fdxb::paketBauen(999, 123456ULL, true, p);
  fdxb::Parser parser;
  auto n = fuettere(parser, std::vector<uint8_t>(p, p + sizeof(p)));
  TEST_ASSERT_EQUAL(1, n.size());
  TEST_ASSERT_EQUAL_STRING("999000000123456", n[0].c_str());
  TEST_ASSERT_TRUE(parser.nummer().tier);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_paketBauen_gleich_referenz);
  RUN_TEST(test_paketBauen_selbsttest_rundlauf);
  RUN_TEST(test_referenzpaket);
  RUN_TEST(test_paketbauer_stimmt_mit_referenz);
  RUN_TEST(test_muell_davor_und_dahinter);
  RUN_TEST(test_zwei_pakete_hintereinander);
  RUN_TEST(test_pruefsummenfehler);
  RUN_TEST(test_id_zu_gross);
  RUN_TEST(test_kleinbuchstaben_hex);
  RUN_TEST(test_textzeilen);
  RUN_TEST(test_ungueltige_textzeilen);
  RUN_TEST(test_zuruecksetzen_verwirft_halbes_paket);
  return UNITY_END();
}
