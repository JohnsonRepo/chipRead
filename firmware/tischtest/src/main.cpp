// ChipRead Tischtest: liest das 134,2-kHz-FDX-B-Lesemodul per UART und zeigt
// die Chipnummer live auf dem Display des ideaspark-ESP32.
//
// Ablauf wie später in der Falle: Ein Tasterdruck (später der Hubmagnet)
// öffnet ein Lesefenster. Nur in diesem Fenster werden Nummern angenommen.
// Erneut drücken verlängert es, lang drücken beendet es.
//
// Über USB (115200 Baud) kommt ein Protokoll mit Zeitstempel, allen Rohbytes
// und jeder gelesenen Nummer. Damit lässt sich ein unbekanntes Ausgabeformat
// erkennen und das Nummernformat gegen den Aufdruck prüfen (Testplan Schritt 1).
//
// Selbsttest ohne Modul und ohne Chip: Brücke GPIO 25 -> GPIO 26, dann "test"
// über USB oder beim Einschalten den Taster halten. Siehe README.
//
// Über Bluetooth LE steuert die iOS-App (ios/ChipLeser) das Lesefenster und
// zeigt die gelesenen Nummern. Jede Lesung steht dazu im Verlauf und wird
// nachgeliefert, wenn das Telefon zwischendurch weg war. Protokoll: lib/funk.

#include <Arduino.h>
#include <ctype.h>
#include <fdxb.h>
#include <funk.h>

#include "anzeige.h"
#include "bluetooth.h"
#include "config.h"
#include "zustand.h"

namespace {

Anzeige anzeige;
fdxb::Parser parser;
Zustand z;
uint32_t fenster_ende_ms = 0;
uint32_t modul_baud = MODUL_BAUD;

funk::Verlauf verlauf;        // alle Lesungen seit dem Einschalten bzw. Leeren, für die App
uint16_t start_kennung = 0;   // bei jedem Einschalten neu, daran erkennt die App einen Neustart

constexpr uint16_t TEST_LAND = 999;  // 999 = Testchip nach ISO 11784
constexpr uint64_t TEST_ID = 123456;
bool test_laeuft = false;
bool test_empfangen = false;

// --- USB-Protokoll -------------------------------------------------------------

uint8_t log_puffer[32];
size_t log_n = 0;
uint32_t log_letztes_ms = 0;

void zeitstempel(uint32_t ms) { Serial.printf("[%8.3f] ", ms / 1000.0); }

// Gesammelte Rohbytes als Hex und als Text ausgeben
void rohLogAusgeben() {
  if (log_n == 0) return;
  zeitstempel(log_letztes_ms);
  Serial.print("roh ");
  for (size_t i = 0; i < log_n; i++) Serial.printf("%02X ", log_puffer[i]);
  Serial.print(" |");
  for (size_t i = 0; i < log_n; i++) Serial.print(isprint(log_puffer[i]) ? char(log_puffer[i]) : '.');
  Serial.println("|");
  log_n = 0;
}

void rohLog(uint8_t b, uint32_t jetzt) {
  if (log_n == sizeof(log_puffer)) rohLogAusgeben();
  log_puffer[log_n++] = b;
  log_letztes_ms = jetzt;
}

// --- Lesefenster ---------------------------------------------------------------

// dauer_s = 0: ohne Zeitlimit, das Fenster bleibt bis zum Stopp offen
void fensterStarten(uint32_t jetzt, uint32_t dauer_s) {
  z.ohne_limit = dauer_s == 0;
  fenster_ende_ms = jetzt + dauer_s * 1000;
  z.rest_s = dauer_s;
  zeitstempel(jetzt);
  if (z.lesen) {
    Serial.println("Lesefenster verlängert");
    return;
  }
  z.lesen = true;
  z.lesungen = z.fehler = z.rohbytes = 0;
  z.liste_n = z.roh_n = 0;
  parser.zuruecksetzen();
  while (Serial2.available()) Serial2.read();  // Daten von vor dem Fenster verwerfen
  if (MODUL_EIN_PIN >= 0) digitalWrite(MODUL_EIN_PIN, HIGH);
  if (z.ohne_limit)
    Serial.println("Lesefenster offen (ohne Zeitlimit)");
  else
    Serial.printf("Lesefenster offen (%lu s)\n", static_cast<unsigned long>(dauer_s));
}

void fensterBeenden(uint32_t jetzt, const char* grund) {
  z.lesen = false;
  z.ohne_limit = false;
  z.rest_s = 0;
  if (MODUL_EIN_PIN >= 0) digitalWrite(MODUL_EIN_PIN, LOW);
  rohLogAusgeben();
  zeitstempel(jetzt);
  Serial.printf("Lesefenster zu (%s): %lu Lesungen, %u Nummern, %lu Prüfsummenfehler, %lu Byte\n",
                grund, static_cast<unsigned long>(z.lesungen), z.liste_n,
                static_cast<unsigned long>(z.fehler), static_cast<unsigned long>(z.rohbytes));
}

void lesungSenden(const funk::Lesung& l, bool wiederholung) {
  uint8_t paket[funk::LESUNG_LAENGE];
  funk::lesungPacken(l, millis(), wiederholung, paket);
  bluetooth::lesungSenden(paket);
}

void nummerGelesen(const fdxb::Nummer& n, uint32_t jetzt) {
  if (test_laeuft && n.land == TEST_LAND && n.id == TEST_ID) test_empfangen = true;
  z.lesungen++;
  z.letzte_lesung_ms = jetzt;

  funk::Lesung l;
  l.ms = jetzt;
  l.land = n.land;
  l.id = n.id;
  l.tier = n.tier;
  l.zusatzdaten = n.zusatzdaten;
  lesungSenden(verlauf.anhaengen(l), false);

  // In die Liste einsortieren, neueste zuerst; bei voller Liste fällt die älteste raus
  uint8_t i = 0;
  while (i < z.liste_n && strcmp(z.liste[i].nummer.text, n.text) != 0) i++;
  Eintrag e;
  if (i < z.liste_n) {
    e = z.liste[i];
  } else {
    if (z.liste_n < Zustand::LISTE_MAX) z.liste_n++;
    i = z.liste_n - 1;
  }
  e.nummer = n;
  e.anzahl++;
  for (uint8_t k = i; k > 0; k--) z.liste[k] = z.liste[k - 1];
  z.liste[0] = e;

  rohLogAusgeben();
  zeitstempel(jetzt);
  Serial.printf("CHIP %.3s %s  Tier-Flag %d, Daten-Flag %d  (Lesung %lu, diese Nummer %lux)\n",
                n.text, n.text + 3, n.tier, n.zusatzdaten, static_cast<unsigned long>(z.lesungen),
                static_cast<unsigned long>(e.anzahl));
}

// --- Modul-UART -----------------------------------------------------------------

// end() löst alle Pins und setzt die Zuordnung im Kern zurück, begin() hängt
// sie neu an. tx_pin = -1: nur Empfang, so wie das Modul angeschlossen ist.
void uartStarten(int8_t tx_pin) {
  Serial2.end();
  Serial2.begin(modul_baud, SERIAL_8N1, MODUL_RX_PIN, tx_pin);
}

void uartVerarbeiten(uint32_t jetzt) {
  while (Serial2.available()) {
    uint8_t b = Serial2.read();
    if (!z.lesen) continue;  // außerhalb des Lesefensters verwerfen
    z.rohbytes++;
    if (z.roh_n == Zustand::ROH_MAX) {
      memmove(z.roh, z.roh + 1, Zustand::ROH_MAX - 1);
      z.roh_n--;
    }
    z.roh[z.roh_n++] = b;
    rohLog(b, jetzt);

    fdxb::Ergebnis e = parser.verarbeite(b);
    if (e == fdxb::Ergebnis::Nummer) {
      nummerGelesen(parser.nummer(), jetzt);
    } else if (e == fdxb::Ergebnis::Pruefsummenfehler) {
      z.fehler++;
      rohLogAusgeben();
      zeitstempel(jetzt);
      Serial.println("Prüfsummenfehler");
    }
  }
}

// --- Selbsttest ----------------------------------------------------------------
// Das Testpaket geht über TEST_TX_PIN hinaus und über die Drahtbrücke an
// MODUL_RX_PIN wieder herein. So werden Empfang, Parser und Anzeige ohne Modul
// geprüft. Der Sendepin ist nur für die Dauer des Tests (unter 0,3 s) aktiv.

void hinweisSetzen(const char* text, uint32_t jetzt) {
  snprintf(z.hinweis, sizeof(z.hinweis), "%s", text);
  z.hinweis_bis_ms = jetzt + 5000;
}

// Pegeltest: GPIO 25 als einfacher Ausgang, GPIO 26 per digitalRead. Prüft nur
// die Verbindung, unabhängig von der UART. Die Störbytes, die die UART dabei
// sieht, verschwinden beim Neustart der UART im nächsten Schritt.
bool pegelFolgt() {
  const uint8_t PEGEL[] = {LOW, HIGH, LOW, HIGH};
  bool ok = true;
  pinMode(TEST_TX_PIN, OUTPUT);
  for (uint8_t pegel : PEGEL) {
    digitalWrite(TEST_TX_PIN, pegel);
    delay(2);
    if (digitalRead(MODUL_RX_PIN) != pegel) ok = false;
  }
  pinMode(TEST_TX_PIN, INPUT);
  return ok;
}

void selbsttest(uint32_t jetzt) {
  if (!z.lesen) fensterStarten(jetzt, z.fenster_s);
  uint8_t paket[fdxb::PAKET_LAENGE];
  fdxb::paketBauen(TEST_LAND, TEST_ID, true, paket);

  bool pegel_ok = pegelFolgt();
  zeitstempel(millis());
  Serial.printf("Selbsttest 1/2, Pegel: GPIO %d %s GPIO %d\n", MODUL_RX_PIN,
                pegel_ok ? "folgt" : "folgt NICHT", TEST_TX_PIN);

  zeitstempel(millis());
  Serial.printf("Selbsttest 2/2, UART: sende Testpaket 999 000000123456 auf GPIO %d (%lu Baud)\n",
                TEST_TX_PIN, static_cast<unsigned long>(modul_baud));
  test_laeuft = true;
  test_empfangen = false;
  uint32_t bytes_vorher = z.rohbytes;
  uartStarten(TEST_TX_PIN);
  Serial2.write(paket, sizeof(paket));
  Serial2.flush();  // wartet, bis das Paket gesendet ist (ca. 31 ms bei 9600 Baud)
  for (uint32_t t0 = millis(); !test_empfangen && millis() - t0 < 200;) {
    uartVerarbeiten(millis());
    delay(5);
  }
  uint32_t empfangen = z.rohbytes - bytes_vorher;
  uartStarten(-1);  // Sendepin wieder lösen
  pinMode(TEST_TX_PIN, INPUT);
  test_laeuft = false;

  jetzt = millis();
  zeitstempel(jetzt);
  if (test_empfangen) {
    Serial.printf("Selbsttest OK: GPIO %d empfängt, Parser und Anzeige arbeiten.\n", MODUL_RX_PIN);
    hinweisSetzen("TEST OK", jetzt);
    return;
  }
  if (!pegel_ok) {
    Serial.printf("Selbsttest: keine Verbindung von GPIO %d nach GPIO %d. Brücke D%d-D%d und "
                  "ihren Kontakt prüfen, Modul-TXD von GPIO %d abziehen.\n",
                  TEST_TX_PIN, MODUL_RX_PIN, TEST_TX_PIN, MODUL_RX_PIN, MODUL_RX_PIN);
    hinweisSetzen("TEST: BR\x9A" "CKE?", jetzt);  // CP437: Ü
  } else {
    Serial.printf("Selbsttest: Verbindung in Ordnung, über die UART kamen aber %lu Byte und keine "
                  "Nummer an. Diese Ausgabe bitte sichern.\n",
                  static_cast<unsigned long>(empfangen));
    hinweisSetzen("TEST: UART", jetzt);
  }
  zeitstempel(jetzt);
  Serial.println("Zeige das Testpaket jetzt ohne UART an.");
  fdxb::Parser direkt;
  for (uint8_t b : paket)
    if (direkt.verarbeite(b) == fdxb::Ergebnis::Nummer) nummerGelesen(direkt.nummer(), jetzt);
}

// --- Taster --------------------------------------------------------------------

struct Taster {
  int pin;
  bool roh;
  bool stabil;
  uint32_t wechsel_ms;
  uint32_t gedrueckt_seit_ms;
  bool lang_erledigt;
};
Taster taster[] = {{TASTER_PIN, false, false, 0, 0, false}, {BOOT_PIN, false, false, 0, 0, false}};

void tasterPruefen(uint32_t jetzt) {
  for (Taster& t : taster) {
    bool gedrueckt = digitalRead(t.pin) == LOW;
    if (gedrueckt != t.roh) {
      t.roh = gedrueckt;
      t.wechsel_ms = jetzt;
    }
    if (t.roh != t.stabil && jetzt - t.wechsel_ms >= ENTPRELL_MS) {
      t.stabil = t.roh;
      if (t.stabil) {
        t.gedrueckt_seit_ms = jetzt;
        t.lang_erledigt = false;
        fensterStarten(jetzt, z.fenster_s);
      }
    }
    if (t.stabil && !t.lang_erledigt && jetzt - t.gedrueckt_seit_ms >= LANG_DRUECKEN_MS) {
      t.lang_erledigt = true;
      if (z.lesen) fensterBeenden(jetzt, "lang gedrückt");
    }
  }
}

// --- USB-Konsole ---------------------------------------------------------------

void hilfe() {
  Serial.println("Befehle: start | stop | test | fenster <s> (0 = ohne Zeitlimit) | baud <n> | leeren");
}

void befehl(const char* s, uint32_t jetzt) {
  unsigned long wert;
  if (sscanf(s, "baud %lu", &wert) == 1 && wert >= 1200) {
    modul_baud = wert;
    Serial2.updateBaudRate(wert);
    Serial.printf("Modul-Baudrate jetzt %lu\n", wert);
  } else if (sscanf(s, "fenster %lu", &wert) == 1) {
    z.fenster_s = wert;
    if (wert == 0)
      Serial.println("Lesefenster jetzt ohne Zeitlimit");
    else
      Serial.printf("Lesefenster jetzt %lu s\n", wert);
  } else if (strcmp(s, "start") == 0) {
    fensterStarten(jetzt, z.fenster_s);
  } else if (strcmp(s, "test") == 0) {
    selbsttest(jetzt);
  } else if (strcmp(s, "stop") == 0) {
    if (z.lesen) fensterBeenden(jetzt, "Konsole");
  } else if (strcmp(s, "leeren") == 0) {
    verlauf.leeren();
    Serial.println("Verlauf geleert");
  } else {
    hilfe();
  }
}

char konsole[32];
size_t konsole_n = 0;

void konsolePruefen(uint32_t jetzt) {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r' || c == '\n') {
      konsole[konsole_n] = '\0';
      if (konsole_n > 0) befehl(konsole, jetzt);
      konsole_n = 0;
    } else if (konsole_n < sizeof(konsole) - 1) {
      konsole[konsole_n++] = c;
    }
  }
}

// --- App (Bluetooth) -----------------------------------------------------------

bool app_war_verbunden = false;
bool wiedergabe = false;          // der Verlauf wird gerade nachgeliefert
uint16_t wiedergabe_seq = 0;
uint32_t wiedergabe_ms = 0;
uint8_t status_gesendet[funk::STATUS_LAENGE];
uint32_t status_ms = 0;

void appBefehl(const funk::Befehl& b, uint32_t jetzt) {
  switch (b.art) {
    case funk::Art::Start:
      zeitstempel(jetzt);
      Serial.println("App: Start");
      fensterStarten(jetzt, b.hat_wert ? b.wert : z.fenster_s);
      break;
    case funk::Art::Stopp:
      zeitstempel(jetzt);
      Serial.println("App: Stopp");
      if (z.lesen) fensterBeenden(jetzt, "App");
      break;
    case funk::Art::Verlauf:
      wiedergabe_seq = verlauf.abSeq(b.hat_wert ? b.wert : verlauf.ersteSeq());
      wiedergabe = wiedergabe_seq != verlauf.naechsteSeq();
      break;
    case funk::Art::Leeren:
      verlauf.leeren();
      wiedergabe = false;
      zeitstempel(jetzt);
      Serial.println("App: Verlauf geleert");
      break;
    case funk::Art::Selbsttest:
      zeitstempel(jetzt);
      Serial.println("App: Selbsttest");
      selbsttest(jetzt);
      break;
    case funk::Art::Unbekannt:
      break;
  }
}

void appVerarbeiten(uint32_t jetzt) {
  if (!BLUETOOTH_EIN) return;
  bool verbunden = bluetooth::verbunden();
  if (verbunden != app_war_verbunden) {
    app_war_verbunden = verbunden;
    z.app_verbunden = verbunden;
    wiedergabe = false;
    zeitstempel(jetzt);
    Serial.println(verbunden ? "App verbunden" : "App getrennt");
  }

  funk::Befehl b;
  while (bluetooth::befehlHolen(b)) appBefehl(b, jetzt);

  // Verlauf nachliefern: eine Lesung alle 25 ms, damit der Sendepuffer nicht überläuft
  if (wiedergabe && jetzt - wiedergabe_ms >= 25) {
    wiedergabe_ms = jetzt;
    funk::Lesung l;
    if (verbunden && verlauf.hole(wiedergabe_seq, l)) {
      lesungSenden(l, true);
      wiedergabe_seq++;
      if (wiedergabe_seq == verlauf.naechsteSeq()) wiedergabe = false;
    } else {
      wiedergabe = false;
    }
  }

  // Status bei jeder Änderung, im Lesefenster also etwa einmal je Sekunde
  if (jetzt - status_ms < 100) return;
  status_ms = jetzt;
  funk::Status s;
  s.lesen = z.lesen;
  s.ohne_limit = z.ohne_limit;
  s.daten = z.rohbytes > 0;
  s.modulschalter = MODUL_EIN_PIN >= 0;
  s.start_kennung = start_kennung;
  s.rest_s = z.rest_s;
  s.fenster_s = z.fenster_s;
  s.erste_seq = verlauf.ersteSeq();
  s.naechste_seq = verlauf.naechsteSeq();
  s.fehler = z.fehler;
  s.generation = verlauf.generation();
  uint8_t paket[funk::STATUS_LAENGE];
  funk::statusPacken(s, paket);
  if (memcmp(paket, status_gesendet, sizeof(paket)) != 0) {
    memcpy(status_gesendet, paket, sizeof(paket));
    bluetooth::statusSetzen(paket);
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println();
  Serial.println("ChipRead Tischtest - FDX-B-Lesemodul");

  pinMode(TASTER_PIN, INPUT_PULLUP);
  pinMode(BOOT_PIN, INPUT_PULLUP);
  delay(5);
  // Taster beim Einschalten gehalten: Selbsttest. Der gehaltene Taster zählt
  // nicht als Druck, erst nach dem Loslassen wieder.
  bool selbsttest_beim_start = digitalRead(TASTER_PIN) == LOW;
  for (Taster& t : taster) {
    t.roh = t.stabil = digitalRead(t.pin) == LOW;
    t.lang_erledigt = true;
  }
  if (MODUL_EIN_PIN >= 0) {
    pinMode(MODUL_EIN_PIN, OUTPUT);
    digitalWrite(MODUL_EIN_PIN, LOW);
  }
  uartStarten(-1);
  z.fenster_s = LESEFENSTER_S;

  anzeige.begin();
  Serial.printf("Modul-TXD an GPIO %d, %lu Baud. Taster an GPIO %d oder BOOT.\n", MODUL_RX_PIN,
                static_cast<unsigned long>(MODUL_BAUD), TASTER_PIN);
  if (BLUETOOTH_EIN) {
    bluetooth::starten();
    start_kennung = static_cast<uint16_t>(esp_random());
    memset(status_gesendet, 0xFF, sizeof(status_gesendet));  // erzwingt den ersten Status
    Serial.printf("Bluetooth: Dienst gestartet, Name \"%s\" (App ios/ChipLeser)\n", funk::GERAETENAME);
  }
  hilfe();
  if (selbsttest_beim_start) selbsttest(millis());
}

void loop() {
  uint32_t jetzt = millis();
  tasterPruefen(jetzt);
  konsolePruefen(jetzt);

  uartVerarbeiten(jetzt);
  if (log_n > 0 && jetzt - log_letztes_ms > 20) rohLogAusgeben();

  if (z.lesen && !z.ohne_limit) {
    int32_t rest_ms = static_cast<int32_t>(fenster_ende_ms - jetzt);
    if (rest_ms <= 0)
      fensterBeenden(jetzt, "Zeit abgelaufen");
    else
      z.rest_s = (rest_ms + 999) / 1000;
  }
  appVerarbeiten(jetzt);

  static uint32_t letzte_anzeige_ms = 0;
  if (jetzt - letzte_anzeige_ms >= 100) {
    letzte_anzeige_ms = jetzt;
    anzeige.zeichne(z, jetzt);
  }
}
