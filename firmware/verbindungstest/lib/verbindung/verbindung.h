#pragma once

// Protokoll zwischen Falle und Fallenserver (server/fallenserver.py, Kopf der Datei), ohne
// Arduino, damit es sich am Mac testen lässt (pio test -e native):
//  - Textkörper mit einer Angabe je Zeile „name=wert“
//  - Kopf einer HTTP/1.1-Anfrage (POST, Keep-Alive)
//  - Antwort des Servers Stück für Stück lesen (Status, Content-Length, Connection: close)
//  - Befehl aus der Antwort auf /falle/warten bzw. /falle/bild

#include <stddef.h>
#include <stdint.h>

namespace verbindung {

// ---- „name=wert“ je Zeile

// Wert zu name in text (len Zeichen) nach wert (n Byte, mit Nullbyte). false: nicht da.
// Leerzeichen um Name und Wert fallen weg, \r\n und \n gehen beide.
bool kv_wert(const char *text, size_t len, const char *name, char *wert, size_t n);
// Zahl zu name, sonst standard
long kv_zahl(const char *text, size_t len, const char *name, long standard);

// ---- Anfrage

// Kopf eines POST nach puffer (n Byte, mit Nullbyte). token leer oder nullptr: ohne Authorization.
// port 0: nicht im Host-Kopf nennen (Standardport von https).
// Rückgabe: Länge ohne Nullbyte, 0 = passt nicht.
size_t kopf_bauen(char *puffer, size_t n, const char *pfad, const char *host, uint16_t port, const char *token,
                  const char *typ, size_t laenge, const char *programm);

// Adresse des Fallenservers aus der Konsole: „https://falle.example.org“ (verschlüsselt, Port 443),
// „192.168.1.20“, „mac.local 8090“ oder „http://name:8090/“. false: keine brauchbare Adresse.
struct Adresse {
  char host[64] = "";
  uint16_t port = 0;
  bool tls = false;
};
bool adresse_lesen(const char *text, uint16_t standard_port, Adresse &a);

// ---- Antwort

class Antwort {
 public:
  enum Zustand { KOPF, KOERPER, FERTIG, FEHLER };

  // puffer nimmt den Körper auf (mit Nullbyte). Was nicht hineinpasst, wird gezählt, aber verworfen.
  void beginnen(char *puffer, size_t max);
  // Neue Bytes vom Server. Bytes nach dem Ende der Antwort bleiben unverbraucht (*verbraucht).
  Zustand futtern(const uint8_t *daten, size_t n, size_t *verbraucht = nullptr);
  // Verbindung zu: ohne Content-Length ist das das Ende, sonst ein Fehler (falls noch nicht fertig).
  Zustand geschlossen();

  Zustand zustand() const { return zustand_; }
  int status() const { return status_; }
  long laenge() const { return laenge_; }              // Content-Length, -1 = keine
  bool schliessen() const { return schliessen_; }      // Server schließt danach (Connection: close)
  const char *koerper() const { return puffer_; }
  size_t koerper_len() const { return gespeichert_; }  // im Puffer
  size_t empfangen() const { return empfangen_; }      // Körper insgesamt
  bool ueberlauf() const { return empfangen_ > gespeichert_; }
  const char *fehler() const { return fehler_; }
  bool angefangen() const { return angefangen_; }      // schon ein Byte vom Server?

 private:
  Zustand kopfzeile();
  Zustand fehler(const char *text);

  char *puffer_ = nullptr;
  size_t max_ = 0;
  Zustand zustand_ = FEHLER;
  char zeile_[256];
  size_t zeile_len_ = 0;
  bool erste_zeile_ = true;
  bool angefangen_ = false;
  int status_ = 0;
  long laenge_ = -1;
  bool schliessen_ = false;
  size_t gespeichert_ = 0;
  size_t empfangen_ = 0;
  const char *fehler_ = "";
};

// ---- Befehle

enum class Art { KEINER, LIVE, STOPP, FOTO, PING, AUSLOESEN, UPDATE, UNBEKANNT };

struct Befehl {
  Art art = Art::KEINER;
  long nr = 0;
  long dauer = 0;     // Livebild: Sekunden
  bool vga = false;   // Bildgröße 640 × 480 statt 320 × 240
  char version[16] = "";  // Update: diese Firmware holen
  char name[16] = "";
};

// Liest befehl, nr, dauer, groesse, version. false: kein „befehl=“ im Text.
bool befehl_lesen(const char *text, size_t len, Befehl &b);
const char *art_text(Art a);

}  // namespace verbindung
