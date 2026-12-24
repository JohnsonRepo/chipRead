// tls.h – verschlüsselte Verbindung zum Fallenserver im Internet, über WLAN oder über das Modem
//
// Die Falle prüft, dass das Zertifikat des Servers auf seinen Namen ausgestellt ist und von Let's Encrypt
// stammt (src/stammzertifikate.h). Sonst bricht sie ab, bevor sie ihren Schlüssel schickt. Ob das Zertifikat
// abgelaufen ist, prüft sie nicht: Dafür fehlt ihr eine Uhr, der sie trauen kann.
//
// Der Weg darunter ist ein Kanal (WLAN oder Modem). Bibliothek: mbedTLS 2.28 aus dem Arduino-SDK.

#pragma once

#include <stddef.h>
#include <stdint.h>

#include <mbedtls/ctr_drbg.h>
#include <mbedtls/entropy.h>
#include <mbedtls/ssl.h>
#include <mbedtls/x509_crt.h>

namespace tls {

// Eine offene TCP-Verbindung
class Kanal {
 public:
  virtual ~Kanal() {}
  virtual int lesen(uint8_t *p, size_t n) = 0;            // Zahl der Bytes, 0 = gerade nichts da, -1 = zu
  virtual bool schreiben(const uint8_t *p, size_t n) = 0;  // alles oder false = zu
  virtual uint32_t ms() = 0;
  virtual void ruhen() = 0;  // kurz warten, die Falle bedient derweil Konsole, Taster und Chipleser
};

class Verbindung {
 public:
  Verbindung();
  ~Verbindung();

  // Einmal am Anfang, holt den Zufall. wurzeln: Zertifikate als PEM hintereinander.
  bool einrichten(const char *wurzeln);
  bool eingerichtet() const { return bereit_; }

  // Schlüssel austauschen und den Server prüfen, dauert auf dem ESP32 einige Sekunden
  bool beginnen(Kanal &k, const char *host, uint32_t hoechstens_ms);
  int lesen(uint8_t *p, size_t n);             // wie Kanal::lesen
  bool schreiben(const uint8_t *p, size_t n);
  void beenden();                              // verabschiedet sich, wenn der Kanal noch offen ist
  bool offen() const { return k_ != nullptr; }
  bool fortgesetzt() const { return fortgesetzt_; }  // ohne neue Prüfung, mit dem Schlüssel vom letzten Mal

  const char *fehler() const { return fehler_; }

 private:
  static int senden(void *ich, const unsigned char *p, size_t n);
  static int empfangen(void *ich, unsigned char *p, size_t n);
  bool gescheitert(const char *was, int code);

  mbedtls_entropy_context entropie_;
  mbedtls_ctr_drbg_context zufall_;
  mbedtls_x509_crt wurzeln_;
  mbedtls_ssl_config konf_;
  mbedtls_ssl_context ssl_;
  mbedtls_ssl_session sitzung_;
  char sitzung_host_[64] = "";
  bool bereit_ = false;
  bool fortgesetzt_ = false;
  Kanal *k_ = nullptr;
  char fehler_[120] = "";
};

}  // namespace tls
