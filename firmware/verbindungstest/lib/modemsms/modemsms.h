// modemsms.h – das A7670E einschalten, einbuchen, SMS und Internet, wieder ausschalten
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
// Internet (modemnetz.cpp): eine TCP-Verbindung über die Socket-Befehle des Modems, die Verschlüsselung
// macht der ESP32 (lib/tls). Im Befehlsmodus statt transparent, damit SMS daneben weitergehen, und weil dabei
// am echten Modem bei 921600 Baud kein Byte verloren ging (docs/06 Schritt 28).
//
// Ohne Arduino, Tests gegen ein nachgebildetes Modem: pio test -e native (test/test_modemsms)

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace modemsms {

constexpr uint32_t PWR_EIN_MS = 1000;        // ab 50 ms schaltet ein, ab 2,5 s schaltet aus
constexpr uint32_t PWR_AUS_MS = 3000;
constexpr uint32_t START_MAX_MS = 20000;     // so lange nach dem Einschalten auf Antwort warten
constexpr uint32_t PAUSE_MS = 120000;        // nach einem Fehler, verdoppelt sich
constexpr uint32_t PAUSE_KURZ_MS = 10000;     // ging es gerade noch, startet das Modem wohl von selbst neu
constexpr uint32_t PAUSE_MAX_MS = 960000;
constexpr uint32_t NETZ_TAKT_MS = 3000;
constexpr uint32_t ABFRAGE_MS = 60000;       // neue SMS und Netz auch ohne Meldung des Modems prüfen
constexpr int SIM_VERSUCHE = 15;             // je 2 s, die SIM ist erst nach dem Start bereit
constexpr uint32_t BAUD_START = 115200;      // so startet das Modem immer, AT+IPR speichert es nicht
constexpr uint32_t BAUD_NETZ = 921600;
constexpr size_t PAKET = 1460;               // Byte je AT+CIPSEND und AT+CIPRXGET (höchstens 1500)
constexpr uint32_t NACHSEHEN_MS = 4000;      // so oft nach Daten fragen, falls eine Meldung verloren ging
constexpr uint32_t NACHFRAGEN_MS = 8000;     // kommt eine Meldung so lange nicht: Ist das Modem noch da?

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
  virtual bool baud(uint32_t rate) { return false; }    // false: geht nicht, es bleibt bei BAUD_START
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

  // Internet, nur im Zustand BEREIT. host: Name oder IP-Adresse, den Namen löst das Modem auf.
  bool verbinden(const char *host, uint16_t port);  // meist 1–3 s, höchstens ca. 80 s
  bool verbunden() const { return offen_; }
  int holen(uint8_t *p, size_t n);                  // Zahl der Bytes, 0 = gerade nichts da, -1 = zu
  bool schicken(const uint8_t *p, size_t n);        // false: Verbindung zu
  void trennen();
  const char *netz_fehler() const { return netz_fehler_; }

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

  void senden_roh(const char *befehl, bool ruhe = true);
  Antwort at(const char *befehl, uint32_t wartezeit_ms = 3000, bool ruhe = true);
  Antwort ende_abwarten(uint32_t wartezeit_ms);
  bool prompt_abwarten(uint32_t wartezeit_ms);
  bool antwortet(int versuche);
  bool feld(const char *praefix, char *rest, size_t n) const;
  void futtern(int c);
  void zeile_fertig();
  bool netzmeldung(const char *z);
  void pruefen();
  void ruhe_abwarten();

  void rate(bool schnell);
  bool schneller();
  bool netz_oeffnen();
  void netz_schliessen();
  bool code_abwarten(const int &code, uint32_t wartezeit_ms);
  bool nachfragen(uint32_t &zuletzt);
  bool netz_gescheitert(const char *grund);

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

  // Internet
  static constexpr int OFFEN = -99;  // Meldung steht noch aus
  bool netz_ = false;        // AT+NETOPEN gilt
  bool offen_ = false;       // Verbindung steht
  bool benutzt_ = false;     // Socket 0 vor dem nächsten Mal schließen
  bool da_ = false;          // Daten liegen im Modem
  bool schnell_ = false, schnell_versucht_ = false, nie_schnell_ = false;
  uint32_t geprueft_ = 0;
  int netopen_ = OFFEN, netclose_ = OFFEN, cipopen_ = OFFEN, cipclose_ = OFFEN, bestaetigt_ = OFFEN;
  uint8_t *ziel_ = nullptr;  // AT+CIPRXGET=2 läuft: hierhin
  size_t ziel_max_ = 0, geholt_ = 0, roh_ = 0;  // roh_: so viele Bytes kommen noch, keine Zeilen
  bool roh_lf_ = false;      // davor noch das \n der Kopfzeile
  int rest_ = 0;             // danach liegt noch so viel im Modem
  char netz_fehler_[80] = "";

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
