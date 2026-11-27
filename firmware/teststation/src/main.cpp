// ChipRead Teststation: liest das 134,2-kHz-Lesemodul im Dauerbetrieb, fasst
// die Lesungen zu Besuchen zusammen, speichert sie im Flash und gibt sie per
// Bluetooth LE an die iPhone-App (ios/). Plan und Verkabelung: docs/11,
// Protokoll und Bedienung: README.md.
//
// Mit einem Entfernungssensor VL53L0X am I2C-Bus (Napfstation, docs/12) erkennt
// sie Besuche am Napf zusätzlich ohne Chip und ordnet ihnen die Lesungen zu.
//
// Über USB (115200 Baud) kommt ein Protokoll jeder Lesung. Befehle dort:
// hilfe | status | test | zeit <unix> | aufbau <n> [name] | verlauf | loeschen |
// tof | tof <mm> | tof roh | tofverlauf |
// update | wlan | wlan name <SSID> | wlan passwort <Passwort> | wlan suchen | wlan aus | wlan loeschen

#include <Arduino.h>
#include <anwesenheit.h>
#include <esp_ota_ops.h>
#include <besuche.h>
#include <fdxb.h>
#include <protokoll.h>

#include "anzeige.h"
#include "ble.h"
#include "config.h"
#include "fernupdate.h"
#include "speicher.h"
#include "tof.h"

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

uint32_t tof_besuche_seit_start = 0;
bool tof_roh = false;               // Konsole: jeden Messwert ausgeben
// Live-Werte des Sensors und Status-Takt an die App. Im Hintergrund schaltet die App sie
// ab ({"live":0}), damit das iPhone nur noch für Lesungen und Besuche aufwacht.
bool live = true;

// Verlauf an die App: Index des nächsten Datensatzes, -1 = kein Abruf
int32_t verlauf_index = -1;
int32_t tof_verlauf_index = -1;
uint32_t verlauf_letzter_ms = 0;

char puffer[protokoll::MAX_LAENGE + 20];

void zeitstempel() { Serial.printf("[%9.3f] ", millis() / 1000.0); }

uint32_t unix(uint32_t ms) { return offset_uhr ? offset_uhr + ms / 1000 : 0; }

void hinweisSetzen(const char* text, uint32_t dauer_ms = 5000) {
  snprintf(hinweis, sizeof(hinweis), "%s", text);
  hinweis_bis_ms = millis() + dauer_ms;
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

// --- Entfernungssensor ----------------------------------------------------------

protokoll::TofDatensatz tofDatensatz(const anwesenheit::Besuch& b) {
  protokoll::TofDatensatz d{};
  d.id = b.id;
  d.boot = speicher::boot();
  d.aufbau = b.aufbau;
  d.von_s = b.von_ms / 1000;
  d.bis_s = b.bis_ms / 1000;
  d.nah_s = static_cast<uint16_t>(b.nah_ms / 1000 > 0xFFFF ? 0xFFFF : b.nah_ms / 1000);
  d.min_mm = b.min_mm;
  d.lesungen = static_cast<uint16_t>(b.lesungen > 0xFFFF ? 0xFFFF : b.lesungen);
  d.mehrere = b.mehrere ? 1 : 0;
  memcpy(d.nummer, b.nummer, sizeof(d.nummer));
  return d;
}

// Ein Besuch nach dem Sensor ist vorbei: speichern und melden
void tofBesuchFertig(const anwesenheit::Besuch& b, void*) {
  protokoll::TofDatensatz d = tofDatensatz(b);
  bool ok = speicher::tofAnhaengen(d);
  tof_besuche_seit_start++;
  zeitstempel();
  Serial.printf("Sensor: Besuch %lu zu Ende, %lu s, davon %u s im Sichtfeld, min %u mm, %s%s\n",
                static_cast<unsigned long>(b.id), static_cast<unsigned long>((b.bis_ms - b.von_ms) / 1000), d.nah_s,
                d.min_mm, b.lesungen ? b.nummer : "OHNE LESUNG", ok ? "" : "  NICHT GESPEICHERT");
  if (b.lesungen) Serial.printf("        %lu Lesungen%s\n", static_cast<unsigned long>(b.lesungen),
                                b.mehrere ? ", mehrere Nummern" : "");
  size_t l = protokoll::tofBesuch(puffer, sizeof(puffer), d, offset_uhr);
  if (l) ble::daten(puffer, l);
}

anwesenheit::Melder melder(1, tofBesuchFertig, nullptr);

void tofLiveSenden() {
  protokoll::TofLive t{};
  uint16_t mm = melder.letzterWert();
  t.mm = (!tof::vorhanden() || mm == anwesenheit::KEIN_ZIEL) ? -1 : mm;
  t.nah = melder.nah();
  t.sensor = tof::vorhanden();
  t.besuch_id = melder.offen() ? melder.besuch().id : 0;
  t.besuche = speicher::tofAnzahl();
  t.schwelle_mm = melder.einstellung().schwelle_mm;
  size_t l = protokoll::tof(puffer, sizeof(puffer), t);
  if (l) ble::daten(puffer, l);
}

void tofVerarbeiten(uint32_t jetzt) {
  uint16_t mm;
  if (tof::lesen(&mm, jetzt)) {
    bool beginnt = melder.messung(mm, jetzt, speicher::aufbau());
    if (tof_roh) {
      zeitstempel();
      if (mm == anwesenheit::KEIN_ZIEL)
        Serial.printf("ToF  --  %s\n", melder.nah() ? "nah" : "");
      else
        Serial.printf("ToF %4u mm %s\n", mm, melder.nah() ? "nah" : "");
    }
    if (beginnt) {
      speicher::tofNaechsteIdMerken(melder.naechsteId());
      zeitstempel();
      Serial.printf("Sensor: Besuch %lu beginnt (%u mm)\n", static_cast<unsigned long>(melder.besuch().id), mm);
    }
  }
  melder.pruefen(jetzt);

  // Live-Wert an die App: bei jedem Wechsel nah/fern sofort, sonst alle TOF_LIVE_MS
  static uint32_t live_ms = 0;
  static bool war_nah = false;
  if (ble::verbunden() && live && (melder.nah() != war_nah || jetzt - live_ms >= TOF_LIVE_MS)) {
    live_ms = jetzt;
    war_nah = melder.nah();
    tofLiveSenden();
  }
}

void tofSchwelleSetzen(uint16_t mm) {
  anwesenheit::Einstellung e = melder.einstellung();
  e.schwelle_mm = mm;
  melder.einstellen(e);
  speicher::tofSchwelleMerken(mm);
  zeitstempel();
  Serial.printf("Sensor: Schwelle %u mm\n", mm);
  char t[20];
  snprintf(t, sizeof(t), "SCHWELLE %u", mm);
  hinweisSetzen(t);
}

void tofZeigen() {
  uint16_t mm = melder.letzterWert();
  Serial.printf("VL53L0X %s, %lu Messwerte, %lu I2C-Fehler, %lu Neustarts\n", tof::vorhanden() ? "da" : "fehlt",
                static_cast<unsigned long>(tof::messungen()), static_cast<unsigned long>(tof::fehler()),
                static_cast<unsigned long>(tof::neustarts()));
  if (mm == anwesenheit::KEIN_ZIEL)
    Serial.printf("Letzter Wert --, %s, Schwelle %u mm\n", melder.nah() ? "nah" : "fern",
                  melder.einstellung().schwelle_mm);
  else
    Serial.printf("Letzter Wert %u mm, %s, Schwelle %u mm\n", mm, melder.nah() ? "nah" : "fern",
                  melder.einstellung().schwelle_mm);
  Serial.printf("Sensorbesuche: %lu seit dem Start, %lu gespeichert%s\n",
                static_cast<unsigned long>(tof_besuche_seit_start), static_cast<unsigned long>(speicher::tofAnzahl()),
                melder.offen() ? ", einer läuft" : "");
}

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
  melder.lesung(n.text, jetzt);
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
  Serial.printf("VL53L0X: %s\n", tof::vorhanden() ? "gefunden" : "nicht gefunden (am Napf ohne Sensor normal)");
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

// --- Update über WLAN ------------------------------------------------------------

void wlanMelden() {
  size_t l = protokoll::wlan(puffer, sizeof(puffer), fernupdate::zustand(), fernupdate::ip());
  if (l) ble::daten(puffer, l);
  char t[20];
  switch (fernupdate::zustand()) {
    case protokoll::WlanZustand::Verbindet:
      hinweisSetzen("WLAN ...", FERNUPDATE_VERBINDEN_MS);
      break;
    case protokoll::WlanZustand::Bereit:
      snprintf(t, sizeof(t), "WLAN %s", fernupdate::ip());
      hinweisSetzen(t, FERNUPDATE_FENSTER_MS);
      break;
    case protokoll::WlanZustand::KeineDaten:
      hinweisSetzen("WLAN FEHLT");
      break;
    case protokoll::WlanZustand::Fehler:
      hinweisSetzen("WLAN FEHLER");
      break;
    case protokoll::WlanZustand::Update:
      hinweisSetzen("UPDATE ...", 60000);
      break;
    case protokoll::WlanZustand::Aus:
      hinweis_bis_ms = millis();
      break;
  }
}

// Nach einem gelungenen Update über WLAN, vor dem Neustart: offene Besuche speichern, sonst
// fehlen sie danach. Der App melden, dann Bluetooth sauber beenden.
void vorUpdate() {
  zaehler.abschliessen();
  melder.abschliessen();
  wlanMelden();   // die Hauptschleife steht während des Updates, also hier melden
  delay(100);     // Meldungen an die App noch rausschicken
  ble::beenden();
}

void wlanZeigen() {
  static const char* const text[] = {"aus", "verbindet", "bereit für ein Update", "nicht eingerichtet",
                                     "keine Verbindung", "Update läuft"};
  uint8_t z = static_cast<uint8_t>(fernupdate::zustand());
  Serial.printf("WLAN \"%s\", Passwort %s, %s", speicher::wlanName()[0] ? speicher::wlanName() : "(keins)",
                speicher::wlanPasswort()[0] ? "gespeichert" : "fehlt", z < 6 ? text[z] : "?");
  if (fernupdate::zustand() == protokoll::WlanZustand::Bereit)
    Serial.printf(", IP %s (%s.local), noch %lu s", fernupdate::ip(), FERNUPDATE_NAME,
                  static_cast<unsigned long>(fernupdate::restSekunden(millis())));
  Serial.println();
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
  melder.abschliessen();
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
      Serial.println("Verlauf gelöscht (Chip- und Sensorbesuche)");
      break;
    case protokoll::Art::Test:
      selbsttest();
      break;
    case protokoll::Art::TofSchwelle:
      tofSchwelleSetzen(static_cast<uint16_t>(b.zahl));
      tofLiveSenden();
      break;
    case protokoll::Art::TofVerlauf:
      tof_verlauf_index = static_cast<int32_t>(speicher::tofSuchen(b.zahl));
      break;
    case protokoll::Art::Live:
      live = b.zahl == 1;
      zeitstempel();
      Serial.printf("Live-Werte %s\n", live ? "an" : "aus (App im Hintergrund)");
      if (live) tofLiveSenden();
      break;
    case protokoll::Art::Update:
      fernupdate::starten(millis());   // die Hauptschleife meldet den Zustand an die App
      break;
    case protokoll::Art::Status:
    case protokoll::Art::Unbekannt:
      break;
  }
  statusSenden();
}

// Ein Datensatz pro Aufruf, damit die Hauptschleife weiterläuft. Erst die
// Chipbesuche, dann die Sensorbesuche, falls beide angefordert sind.
void verlaufSenden(uint32_t jetzt) {
  if (verlauf_index < 0 && tof_verlauf_index < 0) return;
  if (!ble::verbunden()) {
    verlauf_index = tof_verlauf_index = -1;
    return;
  }
  if (jetzt - verlauf_letzter_ms < 15) return;
  verlauf_letzter_ms = jetzt;
  size_t l;
  if (verlauf_index >= 0) {
    protokoll::Datensatz d;
    if (speicher::lesen(static_cast<uint32_t>(verlauf_index), &d)) {
      l = protokoll::besuch(puffer, sizeof(puffer), d, speicher::offset(d.boot), false);
      verlauf_index++;
    } else {
      l = protokoll::ende(puffer, sizeof(puffer), zaehler.naechsteId());
      verlauf_index = -1;
    }
  } else {
    protokoll::TofDatensatz d;
    if (speicher::tofLesen(static_cast<uint32_t>(tof_verlauf_index), &d)) {
      l = protokoll::tofBesuch(puffer, sizeof(puffer), d, speicher::offset(d.boot));
      tof_verlauf_index++;
    } else {
      l = protokoll::tofEnde(puffer, sizeof(puffer), melder.naechsteId());
      tof_verlauf_index = -1;
    }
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

void tofVerlaufAusgeben() {
  Serial.printf("%lu Sensorbesuche gespeichert (Start %u):\n", static_cast<unsigned long>(speicher::tofAnzahl()),
                speicher::boot());
  protokoll::TofDatensatz d;
  for (uint32_t i = 0; speicher::tofLesen(i, &d); i++) {
    protokoll::tofBesuch(puffer, sizeof(puffer), d, speicher::offset(d.boot));
    Serial.println(puffer);
  }
}

void konsolenbefehl(char* s) {
  unsigned long wert;
  char name[17] = {0};
  if (strcmp(s, "tof") == 0) {
    tofZeigen();
  } else if (strcmp(s, "tof roh") == 0) {
    tof_roh = !tof_roh;
    Serial.printf("Messwerte %s\n", tof_roh ? "an (nochmal \"tof roh\" schaltet sie ab)" : "aus");
  } else if (sscanf(s, "tof %lu", &wert) == 1) {
    if (wert >= 20 && wert <= 2000)
      tofSchwelleSetzen(static_cast<uint16_t>(wert));
    else
      Serial.println("Schwelle 20 bis 2000 mm");
  } else if (strcmp(s, "tofverlauf") == 0) {
    tofVerlaufAusgeben();
  } else if (sscanf(s, "zeit %lu", &wert) == 1) {
    uhrStellen(wert);
  } else if (sscanf(s, "aufbau %lu %16[^\n]", &wert, name) >= 1) {
    aufbauSetzen(static_cast<uint16_t>(wert), name);
  } else if (strcmp(s, "test") == 0) {
    selbsttest();
  } else if (strcmp(s, "verlauf") == 0) {
    verlaufAusgeben();
  } else if (strcmp(s, "loeschen") == 0) {
    speicher::loeschen();
    Serial.println("Verlauf gelöscht (Chip- und Sensorbesuche)");
  } else if (strcmp(s, "update") == 0) {
    fernupdate::starten(millis());
  } else if (strcmp(s, "wlan") == 0) {
    wlanZeigen();
  } else if (strncmp(s, "wlan name ", 10) == 0) {
    speicher::wlanNameMerken(s + 10);
    Serial.printf("WLAN-Name \"%s\" gespeichert\n", speicher::wlanName());
  } else if (strncmp(s, "wlan passwort ", 14) == 0) {
    speicher::wlanPasswortMerken(s + 14);
    Serial.printf("WLAN-Passwort gespeichert (%u Zeichen)\n", static_cast<unsigned>(strlen(speicher::wlanPasswort())));
  } else if (strcmp(s, "wlan suchen") == 0) {
    fernupdate::suchen();
  } else if (strcmp(s, "wlan aus") == 0) {
    fernupdate::beenden();
  } else if (strcmp(s, "wlan loeschen") == 0) {
    fernupdate::beenden();
    speicher::wlanLoeschen();
    Serial.println("WLAN-Name und -Passwort gelöscht");
  } else if (strcmp(s, "status") == 0) {
    protokoll::Status st{millis() / 1000, offset_uhr != 0, speicher::boot(), speicher::aufbau(),
                         speicher::aufbauName(), speicher::anzahl(), zaehler.naechsteId(),
                         lesungen_gesamt, fehler_gesamt, zaehler.offen()};
    protokoll::status(puffer, sizeof(puffer), st);
    Serial.println(puffer);
    Serial.printf("BLE %s%s\n", ble::verbunden() ? "verbunden" : "nicht verbunden",
                  ble::verbunden() && !live ? ", Live-Werte aus" : "");
  } else {
    Serial.println("Befehle: status | test | zeit <unix> | aufbau <n> [name] | verlauf | loeschen");
    Serial.println("Sensor:  tof | tof <mm> (Schwelle) | tof roh (Messwerte an/aus) | tofverlauf");
    Serial.println("Update:  update (WLAN-Fenster öffnen) | wlan | wlan name <SSID> | wlan passwort <Passwort> |");
    Serial.println("         wlan suchen | wlan aus | wlan loeschen");
  }
}

char konsole[112];   // reicht für "wlan passwort" mit 63 Zeichen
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
  // app0 nach dem Flashen per USB, nach jedem Update über WLAN wechselt es (app1, app0, …)
  const esp_partition_t* platz = esp_ota_get_running_partition();
  Serial.printf("Firmware %s, gebaut %s %s, läuft aus %s\n", protokoll::VERSION, __DATE__, __TIME__,
                platz ? platz->label : "?");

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
  melder = anwesenheit::Melder(speicher::tofNaechsteId(), tofBesuchFertig, nullptr);
  anwesenheit::Einstellung e;
  e.schwelle_mm = speicher::tofSchwelle();
  e.luecke_ms = besuche::LUECKE_MS;   // gleiche Lücke wie bei den Chipbesuchen, damit beide vergleichbar sind
  melder.einstellen(e);
  anzeige::begin();
  tof::begin();                       // nach anzeige::begin(), das den I2C-Bus startet
  uartStarten(-1);
  ble::begin(BLE_NAME);
  fernupdate::begin(vorUpdate, wlanMelden);

  Serial.printf("Start %u, %lu Besuche gespeichert, nächste ID %lu, Aufbau %u \"%s\"\n", speicher::boot(),
                static_cast<unsigned long>(speicher::anzahl()), static_cast<unsigned long>(zaehler.naechsteId()),
                speicher::aufbau(), speicher::aufbauName());
  Serial.printf("Modul-TXD an GPIO %d, %lu Baud%s. BLE-Name %s\n", MODUL_RX_PIN,
                static_cast<unsigned long>(MODUL_BAUD), MODUL_RX_INVERTIERT ? ", invertiert" : "", BLE_NAME);
  Serial.printf("Sensor: Schwelle %u mm, %lu Sensorbesuche gespeichert, nächste ID %lu\n", e.schwelle_mm,
                static_cast<unsigned long>(speicher::tofAnzahl()), static_cast<unsigned long>(melder.naechsteId()));
  if (test_beim_start) selbsttest();
}

void loop() {
  uint32_t jetzt = millis();
  uartVerarbeiten(jetzt);
  zaehler.pruefen(jetzt);
  tofVerarbeiten(jetzt);
  rxdTakt(jetzt);
  tasterPruefen(jetzt);
  konsolePruefen();
  fernupdate::schleife(jetzt);
  if (fernupdate::geaendert()) wlanMelden();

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
    live = true;                                // jede neue Verbindung beginnt mit Live-Werten
  }
  if (verbunden && live && jetzt - status_ms >= STATUS_TAKT_MS) {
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
    d.tof = tof::vorhanden();
    uint16_t mm = melder.letzterWert();
    d.tof_mm = mm == anwesenheit::KEIN_ZIEL ? -1 : mm;
    d.tof_nah = melder.nah();
    d.tof_besuche = tof_besuche_seit_start + (melder.offen() ? 1 : 0);
    anzeige::zeichne(d);
  }
}
