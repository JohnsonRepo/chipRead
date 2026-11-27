// protokoll.h – Nachrichten zwischen Station und App (BLE), als kurzes JSON
//
// Jede Nachricht ist ein JSON-Objekt unter 180 Byte, damit sie in eine
// BLE-Benachrichtigung passt (iOS handelt eine MTU von 185 aus). Aufbau in
// README.md, Abschnitt „Protokoll“. Die iOS-App (ios/) liest dieselben Felder.
//
// Zeiten: Die Station hat keine Uhr. Bis die App die Uhr stellt, zählt sie
// Sekunden seit dem Start („s“) und die Nummer des Starts („boot“). Ist die
// Uhr für einen Start bekannt, stehen Unix-Zeiten in „zeit“, „von“ und „bis“.
//
// Reine C++-Datei ohne Arduino-Abhängigkeit, nativ testbar.

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace protokoll {

constexpr size_t MAX_LAENGE = 180;
constexpr const char* VERSION = "1.3";   // 1.1: Entfernungssensor (tof, tbes, tende), 1.2: Befehl live,
                                         // 1.3: Update über WLAN (Befehl update, Nachricht wlan)

// Ein abgeschlossener Besuch, so wie er im Flash steht (36 Byte).
struct Datensatz {
  uint32_t id;
  uint16_t boot;       // Nummer des Starts, zu dem von_s/bis_s gehören
  uint16_t aufbau;
  uint32_t von_s;      // Sekunden seit dem Start
  uint32_t bis_s;
  uint32_t lesungen;
  char nummer[16];
};
static_assert(sizeof(Datensatz) == 36, "Datensatz muss 36 Byte groß sein (Format im Flash)");

// Ein abgeschlossener Besuch nach dem Entfernungssensor VL53L0X, im Flash (40 Byte).
struct TofDatensatz {
  uint32_t id;
  uint16_t boot;
  uint16_t aufbau;
  uint32_t von_s;      // Sekunden seit dem Start
  uint32_t bis_s;
  uint16_t nah_s;      // Sekunden im Sichtfeld, höchstens 65535
  uint16_t min_mm;     // kleinster Abstand, 65535 = keiner
  uint16_t lesungen;   // Chiplesungen im Besuch, höchstens 65535
  uint8_t mehrere;     // 1 = mehr als eine Chipnummer
  uint8_t reserve;
  char nummer[16];     // erste Chipnummer, "" = Besuch ohne Lesung
};
static_assert(sizeof(TofDatensatz) == 40, "TofDatensatz muss 40 Byte groß sein (Format im Flash)");

// Live-Wert des Entfernungssensors
struct TofLive {
  int32_t mm;            // -1 = nichts im Sichtfeld oder kein Sensor
  bool nah;              // Katze am Napf (entprellt)
  bool sensor;           // VL53L0X gefunden
  uint32_t besuch_id;    // laufender Sensorbesuch, 0 = keiner
  uint32_t besuche;      // gespeicherte Sensorbesuche
  uint16_t schwelle_mm;
};

struct Status {
  uint32_t laufzeit_s;
  bool zeit_gestellt;
  uint16_t boot;
  uint16_t aufbau;
  const char* aufbau_name;
  uint32_t besuche;          // gespeicherte Besuche
  uint32_t naechste_id;
  uint32_t lesungen;         // seit dem Start
  uint32_t fehler;           // Prüfsummenfehler seit dem Start
  uint8_t offen;             // offene Besuche
};

// unix = 0 heißt: Uhr nicht gestellt. Rückgabe: Länge ohne Nullbyte, 0 bei Überlauf.
size_t lesung(char* puffer, size_t n, const char* nummer, uint32_t unix, uint32_t s_seit_start,
              uint16_t boot, uint16_t aufbau, uint32_t besuch_id, uint32_t lesungen_im_besuch);

// offset = Unix-Zeit des Starts d.boot, 0 = unbekannt. offen = Besuch läuft noch.
size_t besuch(char* puffer, size_t n, const Datensatz& d, uint32_t offset, bool offen);

size_t status(char* puffer, size_t n, const Status& s);

size_t ende(char* puffer, size_t n, uint32_t naechste_id);

size_t tof(char* puffer, size_t n, const TofLive& t);

// offset = Unix-Zeit des Starts d.boot, 0 = unbekannt.
size_t tofBesuch(char* puffer, size_t n, const TofDatensatz& d, uint32_t offset);

size_t tofEnde(char* puffer, size_t n, uint32_t naechste_id);

// Update über WLAN (1.3): Zustand des Update-Fensters, kommt bei jedem Wechsel.
enum class WlanZustand : uint8_t {
  Aus = 0,         // WLAN aus (Normalfall, auch nach Ablauf des Fensters)
  Verbindet = 1,   // verbindet mit dem gespeicherten WLAN
  Bereit = 2,      // verbunden, wartet auf ein Update (ip gesetzt)
  KeineDaten = 3,  // kein WLAN eingerichtet (Konsole: wlan name …, wlan passwort …)
  Fehler = 4,      // keine Verbindung (Name, Passwort, Reichweite)
  Update = 5,      // Update läuft, danach startet die Station neu
};

// {"t":"wlan","w":2,"ip":"192.168.178.23"}, ip nur, wenn bekannt.
size_t wlan(char* puffer, size_t n, WlanZustand w, const char* ip);

enum class Art : uint8_t { Unbekannt, Zeit, Aufbau, Verlauf, Loeschen, Test, Status, TofSchwelle, TofVerlauf, Live, Update };

struct Befehl {
  Art art = Art::Unbekannt;
  uint32_t zahl = 0;       // Zeit (Unix), Aufbau-Nummer, erste Besuchs-ID, Schwelle in mm oder live 0/1
  char name[17] = {0};     // Kurzname des Aufbaus für das Display
};

// Erkennt {"zeit":…}, {"aufbau":…,"name":"…"}, {"verlauf_ab":…}, {"loeschen":true},
// {"test":true}, {"status":true}, {"tof_schwelle":…} (20–2000 mm), {"tof_verlauf_ab":…},
// {"live":0|1} (1.2: Live-Werte des Sensors und Status-Takt aus bzw. an, App im Hintergrund),
// {"update":true} (1.3: WLAN an und auf ein Update warten).
// Nur flache Objekte, mehr schickt die App nicht.
Befehl befehlLesen(const char* json, size_t laenge);

}  // namespace protokoll
