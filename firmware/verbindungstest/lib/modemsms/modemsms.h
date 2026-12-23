// modemsms.h – das A7670E einschalten, einbuchen, SMS senden und empfangen, wieder ausschalten
//
// Der Ersatzweg der Falle, wenn sie kein WLAN findet (src/notweg.cpp). schritt() läuft in der
// Hauptschleife und erledigt jedes Mal nur das Nächste:
//
//   AUS → STARTET (AT, sonst PWR 1 s) → EINRICHTEN (SIM, APN, SMS-Textmodus) → SUCHT_NETZ → BEREIT
//
// Klappt etwas nicht: FEHLER, Pause, noch einmal von vorn. soll(false) fährt das Modem mit AT+CPOF
// herunter, erst danach darf der Strom weg (Flash des Moduls, docs/15 „Modem“).
// Am echten A7670E gemessen (11.12.2026, docs/06 Schritt 27): antwortet ca. 9 s nach PWR, ohne APN
// nur 2G, der Prompt „> “ kommt als ganze Zeile, +CMGS 0,7 s nach dem Text.
//
// Ohne Arduino, Tests gegen ein nachgebildetes Modem: pio test -e native (test/test_modemsms)

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace modemsms {

constexpr uint32_t PWR_EIN_MS = 1000;        // ab 50 ms schaltet ein, ab 2,5 s schaltet aus
constexpr uint32_t START_MAX_MS = 20000;     // so lange nach dem Einschalten auf Antwort warten
constexpr uint32_t PAUSE_MS = 120000;        // nach einem Fehler, verdoppelt sich
constexpr uint32_t PAUSE_MAX_MS = 960000;
constexpr uint32_t NETZ_TAKT_MS = 3000;
constexpr uint32_t ABFRAGE_MS = 60000;       // neue SMS und Netz auch ohne Meldung des Modems prüfen
constexpr int SIM_VERSUCHE = 15;             // je 2 s, die SIM ist erst nach dem Start bereit

// Verbindung zum Modem. Auf dem ESP32 UART und Pins (src/notweg.cpp), in den Tests ein Nachbau.
class Leitung {
 public:
  virtual ~Leitung() {}
  virtual void schreiben(const char *p, size_t n) = 0;
  virtual int lesen() = 0;               // nächstes Byte oder -1
  virtual uint32_t ms() = 0;
  virtual void ruhen(uint32_t ms) = 0;   // die Falle liest derweil Konsole, Taster und Chipleser
  virtual bool strom(bool an) = 0;       // 5 V des HATs. true: eben erst eingeschaltet
  virtual void pwr(uint32_t ms) = 0;     // so lange die Taste drücken, kehrt danach zurück
  virtual void zeile(const char *z, bool vom_modem) {}  // jede Zeile (Konsole „modem roh an“)
  virtual void hinweis(const char *text) {}             // was gerade passiert, im Klartext
};

enum class Zustand : uint8_t { AUS, STARTET, EINRICHTEN, SUCHT_NETZ, BEREIT, FEHLER };
enum class Senden : uint8_t { OK, FEHLER, UNKLAR };  // UNKLAR: Text ist raus, aber keine Antwort

class Modem {
 public:
  explicit Modem(Leitung &l) : l(l) {}

  // SMS gehen nur an diese Nummer, und nur sie darf Befehle schicken. Form: +49…, siehe smsweg.h
  void nummer(const char *n);
  // APN für Kontext 1. fest: auch dann setzen, wenn das Modem schon einen anderen hat.
  void apn(const char *a, bool fest);

  void soll(bool an);
  void schritt();  // meist unter 1 s, beim Einschalten ca. 2 s, bei einer SMS höchstens ca. 75 s

  // Nur im Zustand BEREIT. text: ASCII, höchstens 160 Zeichen, ohne Steuerzeichen.
  Senden senden(const char *text);
  // Nächster Befehl per SMS von der gespeicherten Nummer (erste Zeile). false: keiner da
  bool eingang(char *text, size_t n);

  Zustand zustand() const { return z_; }
  bool bereit() const { return z_ == Zustand::BEREIT; }
  bool aus() const { return z_ == Zustand::AUS; }
  const char *fehler() const { return fehler_; }  // Grund für FEHLER oder die letzte SMS, die nicht ging
  int empfang() const { return csq_; }            // 0–31, -1 = unbekannt
  int fremde() const { return fremde_; }          // SMS anderer Absender auf der SIM, bleiben liegen

 private:
  enum Antwort { A_OK, A_FEHLER, A_ZEIT };
  struct Befehl {
    char text[40];
  };

  void senden_roh(const char *befehl);
  Antwort at(const char *befehl, uint32_t wartezeit_ms = 3000);
  Antwort ende_abwarten(uint32_t wartezeit_ms);
  bool prompt_abwarten(uint32_t wartezeit_ms);
  bool antwortet(int versuche);
  bool feld(const char *praefix, char *rest, size_t n) const;
  void futtern(int c);
  void zeile_fertig();
  void pruefen();
  void ruhe_abwarten();

  void beginnen();
  void starten();
  void einrichten();
  bool apn_einrichten();
  void netz_suchen();
  void abfragen();
  void herunterfahren();
  void scheitern(const char *grund);
  void wechseln(Zustand z, uint32_t nach_ms = 0);
  bool eingebucht();

  Leitung &l;
  Zustand z_ = Zustand::AUS;
  bool soll_ = false;
  uint32_t faellig_ = 0;
  uint32_t start_ms_ = 0, pwr_nach_ms_ = 0, pause_ = PAUSE_MS, abgefragt_ = 0;
  bool pwr_ = false;         // schon gedrückt
  bool netz_gemeldet_ = false;
  bool apn_ok_ = false;
  int versuche_ = 0;
  int csq_ = -1;
  int fremde_ = 0;
  char fehler_[80] = "";

  char nummer_[20] = "";
  char apn_[40] = "";
  bool apn_fest_ = false;

  // Zeilen vom Modem
  char zeile_[256] = "";
  size_t len_ = 0;
  char antwort_[512] = "";
  size_t alen_ = 0;
  char gesendet_[80] = "";   // fürs Echo
  bool wartet_ = false;
  int ergebnis_ = -1;        // Antwort, -1 = noch keine
  char endzeile_[64] = "";
  bool prompt_suchen_ = false, prompt_ = false;
  uint32_t letztes_byte_ = 0;
  bool neue_sms_ = false;
  bool neustart_ = false;    // das Modem hat von sich aus neu gestartet

  // Beim Lesen der SMS (AT+CMGL) gleich je Zeile ausgewertet, die Liste kann mehrere kB lang sein
  static constexpr int POST = 4;
  bool liste_ = false;
  int liste_platz_ = -1;     // Kopf gesehen, der Text folgt
  bool liste_eigene_ = false;
  bool ok_als_text_ = false;
  int post_platz_[POST];
  Befehl post_[POST];
  int post_n_ = 0;
  Befehl eingang_[POST];
  int eingang_n_ = 0;
};

const char *zustand_text(Zustand z);
// Empfang nach AT+CSQ in Worten: schwach, mittel, gut, sehr gut. "" = unbekannt
const char *empfang_text(int csq);

}  // namespace modemsms
