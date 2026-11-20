// ChipRead Teststation: liest das 134,2-kHz-Lesemodul im Dauerbetrieb, fasst
// die Lesungen zu Besuchen zusammen, speichert sie im Flash und gibt sie per
// Bluetooth LE an die iPhone-App (ios/). Plan und Verkabelung: docs/11,
// Protokoll und Bedienung: README.md.
//
// Über USB (115200 Baud) kommt ein Protokoll jeder Lesung. Befehle dort:
// hilfe | status | test | zeit <unix> | aufbau <n> [name] | verlauf | loeschen

#include <Arduino.h>
#include <besuche.h>
#include <fdxb.h>
#include <protokoll.h>

#include "anzeige.h"
#include "ble.h"
#include "config.h"
#include "speicher.h"

namespace {

fdxb::Parser parser;
uint32_t lesungen_gesamt = 0;
uint32_t fehler_gesamt = 0;
uint32_t besuche_seit_start = 0;
uint32_t offset_uhr = 0;            // Unix-Zeit beim Start, 0 = Uhr nicht gestellt

char letzte_nummer[16] = {0};
uint32_t letzte_lesung_ms = 0;
uint32_t letzte_besuch_lesungen = 0;
bool uebersicht = false;
char hinweis[20] = {0};
uint32_t hinweis_bis_ms = 0;

constexpr uint16_t TEST_LAND = 999;  // 999 = Testchip nach ISO 11784
constexpr uint64_t TEST_ID = 123456;

// Verlauf an die App: Index des nächsten Datensatzes, -1 = kein Abruf
int32_t verlauf_index = -1;
uint32_t verlauf_letzter_ms = 0;

char puffer[protokoll::MAX_LAENGE + 20];

void zeitstempel() { Serial.printf("[%9.3f] ", millis() / 1000.0); }

uint32_t unix(uint32_t ms) { return offset_uhr ? offset_uhr + ms / 1000 : 0; }

void hinweisSetzen(const char* text) {
  snprintf(hinweis, sizeof(hinweis), "%s", text);
  hinweis_bis_ms = millis() + 5000;
}

protokoll::Datensatz datensatz(const besuche::Besuch& b) {
  protokoll::Datensatz d{};
  d.id = b.id;
  d.boot = speicher::boot();
  d.aufbau = b.aufbau;
  d.von_s = b.von_ms / 1000;
  d.bis_s = b.bis_ms / 1000;
  d.lesungen = b.lesungen;
  memcpy(d.nummer, b.nummer, sizeof(d.nummer));
  return d;
}

// Ein Besuch ist vorbei: speichern und melden
void besuchFertig(const besuche::Besuch& b, void*) {
  protokoll::Datensatz d = datensatz(b);
  bool ok = speicher::anhaengen(d);
  besuche_seit_start++;
  zeitstempel();
  Serial.printf("Besuch %lu zu Ende: %s, %lu Lesungen in %lu s, Aufbau %u%s\n",
                static_cast<unsigned long>(b.id), b.nummer, static_cast<unsigned long>(b.lesungen),
                static_cast<unsigned long>((b.bis_ms - b.von_ms) / 1000), b.aufbau,
                ok ? "" : "  NICHT GESPEICHERT");
  size_t l = protokoll::besuch(puffer, sizeof(puffer), d, offset_uhr, false);
  if (l) ble::daten(puffer, l);
}

besuche::Zaehler zaehler(1, besuchFertig, nullptr);

void statusSenden() {
  protokoll::Status s{};
  s.laufzeit_s = millis() / 1000;
  s.zeit_gestellt = offset_uhr != 0;
  s.boot = speicher::boot();
  s.aufbau = speicher::aufbau();
  s.aufbau_name = speicher::aufbauName();
  s.besuche = speicher::anzahl();
  s.naechste_id = zaehler.naechsteId();
  s.lesungen = lesungen_gesamt;
  s.fehler = fehler_gesamt;
  s.offen = zaehler.offen();
  size_t l = protokoll::status(puffer, sizeof(puffer), s);
  if (l) ble::status(puffer, l);
}

void nummerGelesen(const fdxb::Nummer& n, uint32_t jetzt) {
  lesungen_gesamt++;
  bool neu = false;
  const besuche::Besuch& b = zaehler.lesung(n.text, jetzt, speicher::aufbau(), &neu);
  if (neu) speicher::naechsteIdMerken(zaehler.naechsteId());
  memcpy(letzte_nummer, n.text, sizeof(letzte_nummer));
  letzte_lesung_ms = jetzt;
  letzte_besuch_lesungen = b.lesungen;

  zeitstempel();
  Serial.printf("CHIP %.3s %s  Besuch %lu, %lux%s\n", n.text, n.text + 3, static_cast<unsigned long>(b.id),
                static_cast<unsigned long>(b.lesungen), neu ? " (neu)" : "");
  size_t l = protokoll::lesung(puffer, sizeof(puffer), n.text, unix(jetzt), jetzt / 1000, speicher::boot(),
                               b.aufbau, b.id, b.lesungen);
  if (l) ble::daten(puffer, l);
}

// --- Modul-UART -----------------------------------------------------------------

void uartStarten(int8_t tx_pin) {
  Serial2.end();
  Serial2.begin(MODUL_BAUD, SERIAL_8N1, MODUL_RX_PIN, tx_pin, MODUL_RX_INVERTIERT);
}

void uartVerarbeiten(uint32_t jetzt) {
  while (Serial2.available()) {
    fdxb::Ergebnis e = parser.verarbeite(static_cast<uint8_t>(Serial2.read()));
    if (e == fdxb::Ergebnis::Nummer) {
      nummerGelesen(parser.nummer(), jetzt);
    } else if (e == fdxb::Ergebnis::Pruefsummenfehler) {
      fehler_gesamt++;
      zeitstempel();
      Serial.println("Prüfsummenfehler");
    }
  }
}

// RXD kurz auf Low: Das Modul gibt die Nummer erneut aus (laut Händler, ungeprüft)
void rxdTakt(uint32_t jetzt) {
  if (RXD_PIN < 0) return;
  static uint32_t takt_ms = 0;
  static bool puls = false;
  if (!puls && jetzt - takt_ms >= RXD_TAKT_MS) {
    takt_ms = jetzt;
    puls = true;
    digitalWrite(RXD_PIN, HIGH);   // HIGH am Treiber = RXD auf Low
  } else if (puls && jetzt - takt_ms >= RXD_PULS_MS) {
    puls = false;
    digitalWrite(RXD_PIN, LOW);
  }
}

// --- Selbsttest (wie im Tischtest) ----------------------------------------------

bool pegelFolgt() {
  const uint8_t PEGEL[] = {LOW, HIGH, LOW, HIGH};
  bool ok = true;
  pinMode(TEST_TX_PIN, OUTPUT);
  for (uint8_t pegel : PEGEL) {
    digitalWrite(TEST_TX_PIN, MODUL_RX_INVERTIERT ? !pegel : pegel);
    delay(2);
    if (digitalRead(MODUL_RX_PIN) != (MODUL_RX_INVERTIERT ? !pegel : pegel)) ok = false;
  }
  pinMode(TEST_TX_PIN, INPUT);
  return ok;
}

void selbsttest() {
  uint8_t paket[fdxb::PAKET_LAENGE];
  fdxb::paketBauen(TEST_LAND, TEST_ID, true, paket);
  bool pegel_ok = pegelFolgt();
  uint32_t vorher = lesungen_gesamt;
  uartStarten(TEST_TX_PIN);
  Serial2.write(paket, sizeof(paket));
  Serial2.flush();
  for (uint32_t t0 = millis(); lesungen_gesamt == vorher && millis() - t0 < 200;) {
    uartVerarbeiten(millis());
    delay(5);
  }
  uartStarten(-1);
  pinMode(TEST_TX_PIN, INPUT);
  zeitstempel();
  if (lesungen_gesamt > vorher) {
    Serial.println("Selbsttest OK: Empfang, Parser, Besuch und BLE-Meldung arbeiten.");
    hinweisSetzen("TEST OK");
  } else {
    Serial.printf("Selbsttest fehlgeschlagen: %s. Brücke D%d-D%d prüfen, Modul-TXD abziehen.\n",
                  pegel_ok ? "Pegel folgt, aber keine Nummer über die UART" : "GPIO 26 folgt GPIO 25 nicht",
                  TEST_TX_PIN, MODUL_RX_PIN);
    hinweisSetzen(pegel_ok ? "TEST: UART" : "TEST: BR\x9A" "CKE?");   // CP437: Ü
  }
}

// --- Befehle (App und USB-Konsole) -----------------------------------------------

void uhrStellen(uint32_t zeit) {
  offset_uhr = zeit - millis() / 1000;
  speicher::uhrStellen(offset_uhr);
  zeitstempel();
  Serial.printf("Uhr gestellt: %lu\n", static_cast<unsigned long>(zeit));
}

void aufbauSetzen(uint16_t nummer, const char* name) {
  zaehler.abschliessen();   // laufende Besuche gehören zum alten Aufbau
  speicher::aufbauMerken(nummer, name);
  zeitstempel();
  Serial.printf("Aufbau %u \"%s\"\n", nummer, speicher::aufbauName());
  hinweisSetzen("AUFBAU NEU");
}

void ausfuehren(const protokoll::Befehl& b) {
  switch (b.art) {
    case protokoll::Art::Zeit:
      uhrStellen(b.zahl);
      break;
    case protokoll::Art::Aufbau:
      aufbauSetzen(static_cast<uint16_t>(b.zahl), b.name);
      break;
    case protokoll::Art::Verlauf:
      verlauf_index = static_cast<int32_t>(speicher::suchen(b.zahl));
      break;
    case protokoll::Art::Loeschen:
      speicher::loeschen();
      Serial.println("Verlauf gelöscht");
      break;
    case protokoll::Art::Test:
      selbsttest();
      break;
    case protokoll::Art::Status:
    case protokoll::Art::Unbekannt:
      break;
  }
  statusSenden();
}

// Ein Datensatz pro Aufruf, damit die Hauptschleife weiterläuft
void verlaufSenden(uint32_t jetzt) {
  if (verlauf_index < 0) return;
  if (!ble::verbunden()) {
    verlauf_index = -1;
    return;
  }
  if (jetzt - verlauf_letzter_ms < 15) return;
  verlauf_letzter_ms = jetzt;
  protokoll::Datensatz d;
  size_t l;
  if (speicher::lesen(static_cast<uint32_t>(verlauf_index), &d)) {
    l = protokoll::besuch(puffer, sizeof(puffer), d, speicher::offset(d.boot), false);
    verlauf_index++;
  } else {
    l = protokoll::ende(puffer, sizeof(puffer), zaehler.naechsteId());
    verlauf_index = -1;
  }
  if (l) ble::daten(puffer, l);
}

void verlaufAusgeben() {
  Serial.printf("%lu Besuche gespeichert (Start %u):\n", static_cast<unsigned long>(speicher::anzahl()),
                speicher::boot());
  protokoll::Datensatz d;
  for (uint32_t i = 0; speicher::lesen(i, &d); i++) {
    protokoll::besuch(puffer, sizeof(puffer), d, speicher::offset(d.boot), false);
    Serial.println(puffer);
  }
}

void konsolenbefehl(char* s) {
  unsigned long wert;
  char name[17] = {0};
  if (sscanf(s, "zeit %lu", &wert) == 1) {
    uhrStellen(wert);
  } else if (sscanf(s, "aufbau %lu %16[^\n]", &wert, name) >= 1) {
    aufbauSetzen(static_cast<uint16_t>(wert), name);
  } else if (strcmp(s, "test") == 0) {
    selbsttest();
  } else if (strcmp(s, "verlauf") == 0) {
    verlaufAusgeben();
  } else if (strcmp(s, "loeschen") == 0) {
    speicher::loeschen();
    Serial.println("Verlauf gelöscht");
  } else if (strcmp(s, "status") == 0) {
    protokoll::Status st{millis() / 1000, offset_uhr != 0, speicher::boot(), speicher::aufbau(),
                         speicher::aufbauName(), speicher::anzahl(), zaehler.naechsteId(),
                         lesungen_gesamt, fehler_gesamt, zaehler.offen()};
    protokoll::status(puffer, sizeof(puffer), st);
    Serial.println(puffer);
    Serial.printf("BLE %s\n", ble::verbunden() ? "verbunden" : "nicht verbunden");
  } else {
    Serial.println("Befehle: status | test | zeit <unix> | aufbau <n> [name] | verlauf | loeschen");
  }
}

char konsole[48];
size_t konsole_n = 0;

void konsolePruefen() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r' || c == '\n') {
      konsole[konsole_n] = '\0';
      if (konsole_n > 0) konsolenbefehl(konsole);
      konsole_n = 0;
    } else if (konsole_n < sizeof(konsole) - 1) {
      konsole[konsole_n++] = c;
    }
  }
}

void tasterPruefen(uint32_t jetzt) {
  static bool roh = false, stabil = false;
  static uint32_t wechsel_ms = 0;
  bool gedrueckt = digitalRead(TASTER_PIN) == LOW;
  if (gedrueckt != roh) {
    roh = gedrueckt;
    wechsel_ms = jetzt;
  }
  if (roh != stabil && jetzt - wechsel_ms >= ENTPRELL_MS) {
    stabil = roh;
    if (stabil) uebersicht = !uebersicht;
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println();
  Serial.println("ChipRead Teststation");

  pinMode(TASTER_PIN, INPUT_PULLUP);
  pinMode(TEST_TX_PIN, INPUT);
  if (RXD_PIN >= 0) {
    pinMode(RXD_PIN, OUTPUT);
    digitalWrite(RXD_PIN, LOW);
  }
  delay(5);
  bool test_beim_start = digitalRead(TASTER_PIN) == LOW;

  if (!speicher::begin()) Serial.println("Flash (LittleFS) nicht nutzbar, Besuche werden nicht gespeichert");
  zaehler = besuche::Zaehler(speicher::naechsteId(), besuchFertig, nullptr);
  anzeige::begin();
  uartStarten(-1);
  ble::begin(BLE_NAME);

  Serial.printf("Start %u, %lu Besuche gespeichert, nächste ID %lu, Aufbau %u \"%s\"\n", speicher::boot(),
                static_cast<unsigned long>(speicher::anzahl()), static_cast<unsigned long>(zaehler.naechsteId()),
                speicher::aufbau(), speicher::aufbauName());
  Serial.printf("Modul-TXD an GPIO %d, %lu Baud%s. BLE-Name %s\n", MODUL_RX_PIN,
                static_cast<unsigned long>(MODUL_BAUD), MODUL_RX_INVERTIERT ? ", invertiert" : "", BLE_NAME);
  if (test_beim_start) selbsttest();
}

void loop() {
  uint32_t jetzt = millis();
  uartVerarbeiten(jetzt);
  zaehler.pruefen(jetzt);
  rxdTakt(jetzt);
  tasterPruefen(jetzt);
  konsolePruefen();

  char befehl[200];
  size_t l = ble::befehl(befehl, sizeof(befehl));
  if (l) {
    zeitstempel();
    Serial.printf("App: %s\n", befehl);
    ausfuehren(protokoll::befehlLesen(befehl, l));
  }
  verlaufSenden(jetzt);

  static bool war_verbunden = false;
  static uint32_t status_ms = 0;
  bool verbunden = ble::verbunden();
  if (verbunden != war_verbunden) {
    war_verbunden = verbunden;
    zeitstempel();
    Serial.println(verbunden ? "App verbunden" : "App getrennt");
    status_ms = jetzt - STATUS_TAKT_MS + 500;   // Status kurz nach dem Verbinden
  }
  if (verbunden && jetzt - status_ms >= STATUS_TAKT_MS) {
    status_ms = jetzt;
    statusSenden();
  }

  static uint32_t anzeige_ms = 0;
  if (jetzt - anzeige_ms >= 200) {
    anzeige_ms = jetzt;
    AnzeigeDaten d;
    d.ble = verbunden;
    d.uhr = offset_uhr != 0;
    d.aufbau = speicher::aufbau();
    d.aufbau_name = speicher::aufbauName();
    d.besuche = besuche_seit_start;
    d.lesungen = lesungen_gesamt;
    d.fehler = fehler_gesamt;
    d.offen = zaehler.offen();
    d.nummer = letzte_nummer;
    d.lesungen_besuch = letzte_besuch_lesungen;
    d.seit_ms = jetzt - letzte_lesung_ms;
    d.uebersicht = uebersicht;
    d.hinweis = static_cast<int32_t>(hinweis_bis_ms - jetzt) > 0 ? hinweis : nullptr;
    anzeige::zeichne(d);
  }
}
