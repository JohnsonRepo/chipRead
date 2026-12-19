#include "hochladen.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

namespace hochladen {

namespace {

bool beginnt(const char *z, const char *praefix) { return strncasecmp(z, praefix, strlen(praefix)) == 0; }

const char *ohne_leer(const char *p) {
  while (*p == ' ') p++;
  return p;
}

}  // namespace

const char *modus_text(Modus m) {
  return m == Modus::TRANSPARENT ? "transparent (AT+CIPMODE=1)" : "Befehlsmodus (AT+CIPSEND, bis 1500 Byte je Paket)";
}

Ziel ziel_standard() {
  Ziel z;
  snprintf(z.host, sizeof z.host, "%s", "speed.cloudflare.com");
  z.port = 80;
  snprintf(z.pfad, sizeof z.pfad, "%s", "/__up");
  return z;
}

const char *socket_fehler(int err) {
  switch (err) {
    case 0: return "gelungen";
    case 1: return "Netzfehler";
    case 2: return "Datenverbindung nicht offen";
    case 3: return "falscher Parameter";
    case 4: return "nicht unterstützt";
    case 5: return "Socket nicht angelegt";
    case 6: return "Socket nicht gebunden";
    case 7: return "TCP-Server lauscht schon";
    case 8: return "beschäftigt";
    case 9: return "Sockets noch offen";
    case 10: return "Zeitüberschreitung";
    case 11: return "Name nicht aufgelöst (DNS)";
    default: return "unbekannter Fehler";
  }
}

// ---------------------------------------------------------------------------------------------
// Modem: Zeilen lesen, Befehle senden

bool Modem::verarbeiten(int c) {
  if (c == '\r' || c == '\n') {
    if (!len_) return false;
    zeile_[len_] = 0;
    len_ = 0;
    if (!*ohne_leer(zeile_)) return false;  // nur Leerzeichen (nach dem Prompt „> “)
  } else {
    if (c == 0) return false;
    if (c == '>' && len_ == 0 && prompt_suchen_) {  // Prompt, mit oder ohne Zeilenende danach
      prompt_ = true;
      return false;
    }
    zeile_[len_++] = (char)c;
    if (len_ < sizeof zeile_ - 1) return false;
    zeile_[len_] = 0;  // überlange Zeile teilen
    len_ = 0;
  }
  memcpy(letzte_, zeile_, sizeof letzte_);
  if (!strcmp(letzte_, "CLOSED") || beginnt(letzte_, "+IPCLOSE: 0,") || beginnt(letzte_, "+CIPEVENT:"))
    geschlossen = true;
  if (beginnt(letzte_, "HTTP/1.")) {
    const char *s = strchr(letzte_, ' ');
    http = s ? atoi(s + 1) : 0;
    http_ms = l.ms();
  } else if (beginnt(letzte_, "cf-meta-upload-bytes:")) {
    server_bytes = atol(ohne_leer(letzte_ + strlen("cf-meta-upload-bytes:")));
  }
  size_t n = strlen(letzte_);
  if (alen_ + n + 2 <= sizeof antwort_) {
    memcpy(antwort_ + alen_, letzte_, n);
    alen_ += n;
    antwort_[alen_++] = '\n';
    antwort_[alen_] = 0;
  }
  if (zeigen) l.zeile(letzte_, true);
  return true;
}

void Modem::senden(const char *befehl) {
  alen_ = 0;
  antwort_[0] = 0;
  if (zeigen) l.zeile(befehl, false);
  l.schreiben((const uint8_t *)befehl, strlen(befehl));
  l.schreiben((const uint8_t *)"\r", 1);
}

int Modem::warte_auf(const char *const *praefixe, int n, uint32_t wartezeit_ms) {
  const uint32_t t0 = l.ms();
  for (;;) {
    const int c = l.lesen();
    if (c >= 0) {
      if (verarbeiten(c))
        for (int i = 0; i < n; i++)
          if (beginnt(letzte_, praefixe[i])) return i;
      continue;
    }
    if (l.ms() - t0 >= wartezeit_ms) return -1;
    l.ruhen(0);
  }
}

Antwort Modem::at(const char *befehl, uint32_t wartezeit_ms) {
  static const char *const ENDE[] = {"OK", "ERROR", "+CME ERROR", "+CMS ERROR"};
  senden(befehl);
  const int i = warte_auf(ENDE, 4, wartezeit_ms);
  return i < 0 ? ZEIT : i == 0 ? OK : FEHLER;
}

bool Modem::feld(const char *praefix, char *rest, size_t n) const {
  const size_t lp = strlen(praefix);
  for (const char *z = antwort_; *z;) {
    const char *e = strchr(z, '\n');
    const size_t lz = e ? (size_t)(e - z) : strlen(z);
    if (lz >= lp && strncasecmp(z, praefix, lp) == 0) {
      const char *r = ohne_leer(z + lp);
      size_t k = lz - (size_t)(r - z);
      if (k >= n) k = n - 1;
      memcpy(rest, r, k);
      rest[k] = 0;
      return true;
    }
    if (!e) break;
    z = e + 1;
  }
  return false;
}

bool Modem::meldung(const char *praefix, uint32_t wartezeit_ms, char *rest, size_t n) {
  if (feld(praefix, rest, n)) return true;
  const char *const p[] = {praefix};
  if (warte_auf(p, 1, wartezeit_ms) < 0) return false;
  snprintf(rest, n, "%s", ohne_leer(letzte_ + strlen(praefix)));
  return true;
}

bool Modem::prompt_abwarten(uint32_t wartezeit_ms) {
  static const char *const FEHL[] = {"ERROR", "+CIPERROR", "+CME ERROR"};
  prompt_ = false;
  prompt_suchen_ = true;
  const uint32_t t0 = l.ms();
  bool ok = false;
  for (;;) {
    const int c = l.lesen();
    if (c >= 0) {
      if (verarbeiten(c)) {
        bool fehler = false;
        for (const char *f : FEHL) fehler = fehler || beginnt(letzte_, f);
        if (fehler) break;
      }
      if (prompt_) {
        ok = true;
        break;
      }
      continue;
    }
    if (l.ms() - t0 >= wartezeit_ms) break;
    l.ruhen(0);
  }
  prompt_suchen_ = false;
  return ok;
}

void Modem::lauschen(uint32_t ms) {
  const uint32_t t0 = l.ms();
  while (l.ms() - t0 < ms) {
    const int c = l.lesen();
    if (c >= 0) verarbeiten(c);
    else l.ruhen(1);
  }
}

void Modem::pruefen() {
  for (int c; (c = l.lesen()) >= 0;) verarbeiten(c);
}

// ---------------------------------------------------------------------------------------------
// Upload

bool Upload::fehler(const char *format, ...) {
  if (!b_.fehler[0]) {
    va_list a;
    va_start(a, format);
    vsnprintf(b_.fehler, sizeof b_.fehler, format, a);
    va_end(a);
  }
  kaputt_ = true;
  aufraeumen();
  return false;
}

void Upload::netz_schliessen() {
  char r[32];
  if (m_.at("AT+NETCLOSE", 10000) == OK) m_.meldung("+NETCLOSE:", 10000, r, sizeof r);
  netz_ = false;
}

// Zurück in den Befehlsmodus: vor und nach „+++“ mindestens 1 s nichts senden (Handbuch 2.2.5).
// Das OK schickt das Modem erst nach seiner Pause, bis dahin sendet der ESP32 nichts.
void Upload::transparent_verlassen() {
  static const char *const OKS[] = {"OK"};
  m_.lauschen(1100);
  m_.l.schreiben((const uint8_t *)"+++", 3);
  if (m_.warte_auf(OKS, 1, 3000) < 0) m_.at("AT", 1000);  // war schon im Befehlsmodus: Zeile abschließen
}

void Upload::aufraeumen() {
  char r[32];
  if (offen_) {
    if (modus_ == Modus::TRANSPARENT && !m_.geschlossen) transparent_verlassen();
    if (!m_.geschlossen && m_.at("AT+CIPCLOSE=0", 5000) == OK) m_.meldung("+CIPCLOSE:", 5000, r, sizeof r);
    offen_ = false;
  }
  if (netz_) netz_schliessen();
  if (modus_ == Modus::TRANSPARENT) {
    m_.at("AT+CIPMODE=0");
    modus_ = Modus::BEFEHL;  // nur einmal
  }
}

bool Upload::beginnen(const Ziel &z, Modus modus, uint32_t laenge) {
  b_ = Bericht();
  modus_ = Modus::BEFEHL;  // bis AT+CIPMODE gesetzt ist, nichts zurückstellen
  chunked_ = laenge == 0;
  kaputt_ = netz_ = offen_ = false;
  n_ = 0;
  char r[64], befehl[160];

  if (m_.at("AT", 1000) == ZEIT && m_.at("AT", 1000) == ZEIT) return fehler("Modem antwortet nicht");

  // Datenverbindung von einem früheren Lauf? Dann erst schließen (schließt auch alle Sockets),
  // AT+CIPMODE geht nur bei geschlossener Datenverbindung.
  m_.at("AT+NETOPEN?");
  if (m_.feld("+NETOPEN:", r, sizeof r) && atoi(r) == 1) netz_schliessen();
  if (m_.at(modus == Modus::TRANSPARENT ? "AT+CIPMODE=1" : "AT+CIPMODE=0") != OK)
    return fehler("AT+CIPMODE abgelehnt: %s", m_.letzte());
  modus_ = modus;

  uint32_t t = m_.l.ms();
  if (m_.at("AT+NETOPEN", 10000) != OK) return fehler("AT+NETOPEN abgelehnt: %s", m_.letzte());
  netz_ = true;
  if (!m_.meldung("+NETOPEN:", 30000, r, sizeof r)) return fehler("keine Meldung +NETOPEN nach 30 s");
  if (atoi(r) != 0) {
    netz_ = false;
    return fehler("Datenverbindung: Fehler %d (%s). APN gesetzt? Modemtest !internet", atoi(r), socket_fehler(atoi(r)));
  }
  b_.netopen_ms = m_.l.ms() - t;

  snprintf(befehl, sizeof befehl, "AT+CIPOPEN=0,\"TCP\",\"%s\",%u", z.host, (unsigned)z.port);
  m_.geschlossen = false;
  m_.http = -1;
  m_.server_bytes = -1;
  t = m_.l.ms();
  if (modus == Modus::TRANSPARENT) {
    static const char *const P[] = {"CONNECT FAIL", "CONNECTFAIL", "CONNECT", "+CIPOPEN: 0,", "ERROR"};
    m_.senden(befehl);
    const int i = m_.warte_auf(P, 5, 30000);
    if (i == 3) {
      const int err = atoi(m_.letzte() + 12);
      return fehler("TCP-Verbindung zu %s: Fehler %d (%s)", z.host, err, socket_fehler(err));
    }
    if (i != 2) return fehler("TCP-Verbindung zu %s: %s", z.host, i < 0 ? "keine Antwort nach 30 s" : m_.letzte());
  } else {
    const Antwort a = m_.at(befehl, 10000);
    const bool da = m_.meldung("+CIPOPEN: 0,", a == OK ? 30000 : 0, r, sizeof r);
    if (!da) return fehler("TCP-Verbindung zu %s: %s", z.host, a == ZEIT ? "keine Antwort" : m_.letzte());
    const int err = atoi(r);
    if (err != 0) return fehler("TCP-Verbindung zu %s: Fehler %d (%s)", z.host, err, socket_fehler(err));
  }
  offen_ = true;
  b_.cipopen_ms = m_.l.ms() - t;

  char laenge_text[48];
  if (chunked_) snprintf(laenge_text, sizeof laenge_text, "Transfer-Encoding: chunked");
  else snprintf(laenge_text, sizeof laenge_text, "Content-Length: %lu", (unsigned long)laenge);
  char kopf[320];
  const int k = snprintf(kopf, sizeof kopf,
                         "POST %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: chipread-livetest\r\n"
                         "Content-Type: application/octet-stream\r\n%s\r\nConnection: close\r\n\r\n",
                         z.pfad, z.host, laenge_text);
  b_.start_ms = m_.l.ms();
  return roh((const uint8_t *)kopf, (size_t)k);
}

bool Upload::paket_senden() {
  if (!n_) return true;
  static const char *const P[] = {"+CIPSEND: 0,", "ERROR", "+CIPERROR"};
  char befehl[32];
  snprintf(befehl, sizeof befehl, "AT+CIPSEND=0,%u", (unsigned)n_);
  const uint32_t t = m_.l.ms();
  m_.senden(befehl);
  if (!m_.prompt_abwarten(10000))
    return fehler("kein Prompt auf AT+CIPSEND (Paket %lu): %s", (unsigned long)b_.pakete + 1,
                  m_.geschlossen ? "Verbindung getrennt" : m_.letzte());
  m_.l.schreiben(puf_, n_);
  const int i = m_.warte_auf(P, 3, 30000);
  if (i != 0)
    return fehler("Paket %lu nicht bestätigt: %s", (unsigned long)b_.pakete + 1, i < 0 ? "keine Antwort nach 30 s" : m_.letzte());
  int angefragt = -2, bestaetigt = -2;
  sscanf(m_.letzte() + 12, "%d,%d", &angefragt, &bestaetigt);
  if (bestaetigt != (int)n_) {
    if (bestaetigt == 0)
      return fehler("Paket %lu: Sendepuffer des Modems voll (Netz langsamer als die UART)", (unsigned long)b_.pakete + 1);
    if (bestaetigt < 0) return fehler("Paket %lu: Verbindung getrennt", (unsigned long)b_.pakete + 1);
    return fehler("Paket %lu: nur %d von %u Byte angenommen", (unsigned long)b_.pakete + 1, bestaetigt, (unsigned)n_);
  }
  const uint32_t dt = m_.l.ms() - t;
  if (dt > b_.paket_max_ms) b_.paket_max_ms = dt;
  b_.pakete++;
  b_.bytes += n_;
  n_ = 0;
  return true;
}

bool Upload::roh(const uint8_t *p, size_t n) {
  if (kaputt_) return false;
  if (modus_ == Modus::TRANSPARENT) {
    m_.l.schreiben(p, n);
    b_.bytes += n;
    m_.pruefen();  // „CLOSED“: der Server hat aufgelegt
    if (m_.geschlossen) return fehler("Verbindung während des Sendens getrennt: %s", m_.letzte());
    return true;
  }
  while (n) {
    size_t k = sizeof puf_ - n_;
    if (k > n) k = n;
    memcpy(puf_ + n_, p, k);
    n_ += k;
    p += k;
    n -= k;
    if (n_ == sizeof puf_ && !paket_senden()) return false;
  }
  return true;
}

bool Upload::daten(const uint8_t *p, size_t n) {
  if (kaputt_ || !n) return !kaputt_;
  if (chunked_) {
    char rahmen[16];
    const int k = snprintf(rahmen, sizeof rahmen, "%x\r\n", (unsigned)n);
    if (!roh((const uint8_t *)rahmen, (size_t)k)) return false;
  }
  if (!roh(p, n)) return false;
  if (chunked_ && !roh((const uint8_t *)"\r\n", 2)) return false;
  b_.nutz += n;
  return true;
}

bool Upload::beenden(uint32_t antwort_wartezeit_ms) {
  if (kaputt_) return false;
  if (chunked_ && !roh((const uint8_t *)"0\r\n\r\n", 5)) return false;
  if (modus_ == Modus::BEFEHL && !paket_senden()) return false;
  m_.l.leeren();
  b_.ende_ms = m_.l.ms();

  // Antwort: Statuszeile, dann die Kopfzeilen. Im Befehlsmodus steht davor „RECV FROM:…“ und
  // „+IPD<Länge>“, danach „+IPCLOSE: 0,1“ (Server legt auf, Connection: close). Transparent kommt
  // die Antwort roh, danach vermutlich „CLOSED“.
  static const char *const STATUS[] = {"HTTP/1."};
  if (m_.http < 0 && m_.warte_auf(STATUS, 1, antwort_wartezeit_ms) < 0)
    return fehler("keine Antwort vom Server %lu s nach dem letzten Byte%s", (unsigned long)(antwort_wartezeit_ms / 1000),
                  modus_ == Modus::TRANSPARENT ? ": Bytes unterwegs verloren? (transparent ohne Flusskontrolle)" : "");
  // Kopfzeilen lesen, bis der Server auflegt (Connection: close) oder 3 s nichts mehr kommt
  static const char *const ZU[] = {"+IPCLOSE:", "CLOSED"};
  while (!m_.geschlossen && m_.warte_auf(ZU, 2, 3000) >= 0) {
  }
  b_.http = m_.http;
  b_.antwort_ms = m_.http_ms;
  b_.server_bytes = m_.server_bytes;
  aufraeumen();
  if (b_.http < 200 || b_.http > 299) return fehler("Server antwortet mit HTTP %d", b_.http);
  if (b_.server_bytes >= 0 && (uint64_t)b_.server_bytes != b_.nutz)
    return fehler("Server hat %ld von %llu Byte bekommen", b_.server_bytes, (unsigned long long)b_.nutz);
  b_.ok = true;
  return true;
}

}  // namespace hochladen
