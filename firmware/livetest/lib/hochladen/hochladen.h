// Upload über das A7670E mit den Socket-Befehlen des Moduls (A76XX AT Command Manual V1.12,
// Kapitel 15): Datenverbindung (AT+NETOPEN), TCP-Verbindung (AT+CIPOPEN), darüber ein HTTP-POST.
// Zwei Arten zu senden:
//
//  - Befehlsmodus (Standard): je Paket AT+CIPSEND=0,<n> mit höchstens 1500 Byte, Prompt „>“,
//    Daten, dann „+CIPSEND: 0,<n>,<bestätigt>“. Weicht <bestätigt> ab, ist der Socket laut
//    Handbuch nicht mehr zu gebrauchen (0 = Sendepuffer des Moduls voll, -1 = getrennt).
//  - Transparent (AT+CIPMODE=1 vor AT+NETOPEN): Nach „CONNECT“ geht jedes Byte der UART direkt
//    in die Verbindung. Ohne RTS/CTS (die Leiste P2 des HATs hat sie nicht) merkt der ESP32 nicht,
//    wenn das Modem nicht nachkommt. Dann fehlen Bytes, und der Server antwortet nicht.
//    Zurück in den Befehlsmodus: 1 s Pause, „+++“, 1 s Pause (Handbuch 2.2.5).
//
// Ohne Arduino, damit es sich auf dem Mac gegen ein nachgebildetes Modem testen lässt:
// pio test -e native (test/test_hochladen).
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace hochladen {

// Verbindung zum Modem. Auf dem ESP32 die UART (main.cpp), in den Tests ein nachgebildetes Modem.
class Leitung {
 public:
  virtual ~Leitung() {}
  virtual void schreiben(const uint8_t *p, size_t n) = 0;
  virtual int lesen() = 0;                              // nächstes Byte vom Modem oder -1
  virtual void leeren() = 0;                            // zurück erst, wenn alles hinaus ist
  virtual uint32_t ms() = 0;
  virtual void ruhen(uint32_t ms) = 0;                  // 0 = nur kurz abgeben
  virtual void zeile(const char *z, bool vom_modem) {}  // fürs Protokoll
};

enum Antwort { OK = 1, FEHLER = 0, ZEIT = -1 };

class Modem {
 public:
  explicit Modem(Leitung &l) : l(l) {}

  void senden(const char *befehl);  // mit \r, leert antwort()
  Antwort at(const char *befehl, uint32_t wartezeit_ms = 3000);
  // Liest, bis eine Zeile mit einem der Präfixe beginnt (Groß-/Kleinschreibung egal), und gibt
  // dessen Index zurück, -1 nach der Wartezeit. Die Zeile steht danach in letzte().
  int warte_auf(const char *const *praefixe, int n, uint32_t wartezeit_ms);
  // Wie warte_auf() mit einem Präfix, sucht aber zuerst in antwort() (kam schon vor dem OK).
  bool meldung(const char *praefix, uint32_t wartezeit_ms, char *rest, size_t n);
  // Wartet auf den Prompt „>“ (Anfang einer Zeile). false bei ERROR oder nach der Wartezeit.
  bool prompt_abwarten(uint32_t wartezeit_ms);
  void lauschen(uint32_t ms);  // so lange lesen
  void pruefen();              // lesen, was gerade da ist

  // Erste Zeile in antwort(), die mit praefix beginnt: der Rest dahinter, ohne Leerzeichen vorn.
  bool feld(const char *praefix, char *rest, size_t n) const;
  const char *letzte() const { return letzte_; }
  const char *antwort() const { return antwort_; }  // Zeilen seit dem letzten senden(), bis 1 KB

  bool zeigen = true;        // Zeilen an Leitung::zeile() geben
  bool geschlossen = false;  // „CLOSED“, „+IPCLOSE: 0,…“ oder „+CIPEVENT“ gesehen
  // Antwort des Servers, gleich beim Lesen erkannt (sie kann zwischen den Meldungen eines
  // Pakets kommen): Statuszeile „HTTP/1.x <Status>“ und Cloudflares „cf-meta-upload-bytes“.
  int http = -1;
  uint32_t http_ms = 0;
  long server_bytes = -1;
  Leitung &l;

 private:
  bool verarbeiten(int c);  // true, wenn damit eine Zeile fertig ist (steht dann in letzte_)
  char zeile_[256];
  size_t len_ = 0;
  char letzte_[256] = "";
  char antwort_[1024] = "";
  size_t alen_ = 0;
  bool prompt_suchen_ = false;
  bool prompt_ = false;
};

enum class Modus : uint8_t { BEFEHL, TRANSPARENT };
const char *modus_text(Modus m);

struct Ziel {
  char host[64];
  uint16_t port;
  char pfad[64];
};
// Cloudflares Speedtest nimmt beliebige Uploads an und meldet im Kopf der Antwort
// „cf-meta-upload-bytes“, wie viele Byte angekommen sind (geprüft am 13.12.2026).
Ziel ziel_standard();

struct Bericht {
  bool ok = false;
  char fehler[160] = "";
  uint32_t netopen_ms = 0, cipopen_ms = 0;
  uint64_t bytes = 0;         // alles, was in die Verbindung ging (HTTP-Kopf, Rahmen, Daten)
  uint64_t nutz = 0;          // Nutzdaten (Body ohne Rahmen)
  uint32_t pakete = 0;        // AT+CIPSEND (nur Befehlsmodus)
  uint32_t paket_max_ms = 0;  // längstes Paket vom Befehl bis „+CIPSEND“
  uint32_t start_ms = 0;      // erstes Byte des HTTP-Kopfs
  uint32_t ende_ms = 0;       // letztes Byte hinaus (UART leer)
  uint32_t antwort_ms = 0;    // Statuszeile des Servers da, 0 = keine
  int http = -1;              // HTTP-Status, -1 = keine Antwort
  long server_bytes = -1;     // laut Server angekommen, -1 = nicht gemeldet
};

class Upload {
 public:
  explicit Upload(Modem &m) : m_(m) {}
  // Datenverbindung, TCP-Verbindung, HTTP-Kopf. laenge = Länge des Bodys, 0 = in Stücken
  // (Transfer-Encoding: chunked, jedes daten() ein Stück).
  bool beginnen(const Ziel &z, Modus modus, uint32_t laenge);
  bool daten(const uint8_t *p, size_t n);
  // Rest senden, Antwort des Servers abwarten, Verbindung und Datenverbindung schließen.
  bool beenden(uint32_t antwort_wartezeit_ms = 30000);
  // Nach einem Fehler: schließen, was offen ist. beenden() und Fehler in beginnen()/daten()
  // erledigen das selbst.
  void aufraeumen();
  const Bericht &bericht() const { return b_; }

 private:
  bool roh(const uint8_t *p, size_t n);
  bool paket_senden();
  bool fehler(const char *format, ...) __attribute__((format(printf, 2, 3)));
  void netz_schliessen();
  void transparent_verlassen();

  Modem &m_;
  Modus modus_ = Modus::BEFEHL;
  bool chunked_ = false;
  bool kaputt_ = false;
  bool netz_ = false;   // AT+NETOPEN gelungen
  bool offen_ = false;  // TCP-Verbindung steht
  uint8_t puf_[1500];
  size_t n_ = 0;
  Bericht b_;
};

// Fehler <err> von +NETOPEN und +CIPOPEN (Handbuch 15.3.2)
const char *socket_fehler(int err);

}  // namespace hochladen
