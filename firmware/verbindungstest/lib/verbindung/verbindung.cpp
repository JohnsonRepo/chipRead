#include "verbindung.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

namespace verbindung {

// ---------------------------------------------------------------------------------------------

static bool leer(char z) { return z == ' ' || z == '\t'; }

bool kv_wert(const char *text, size_t len, const char *name, char *wert, size_t n) {
  if (!text || !name || !wert || n == 0) return false;
  const size_t name_len = strlen(name);
  size_t i = 0;
  while (i < len) {
    size_t ende = i;
    while (ende < len && text[ende] != '\n') ende++;
    size_t a = i, e = ende;
    while (a < e && leer(text[a])) a++;
    while (e > a && (text[e - 1] == '\r' || leer(text[e - 1]))) e--;
    const char *gleich = (const char *)memchr(text + a, '=', e - a);
    if (gleich) {
      size_t ne = gleich - text;
      while (ne > a && leer(text[ne - 1])) ne--;
      if (ne - a == name_len && memcmp(text + a, name, name_len) == 0) {
        size_t w = gleich - text + 1;
        while (w < e && leer(text[w])) w++;
        size_t l = e - w;
        if (l >= n) l = n - 1;
        memcpy(wert, text + w, l);
        wert[l] = '\0';
        return true;
      }
    }
    i = ende + 1;
  }
  return false;
}

long kv_zahl(const char *text, size_t len, const char *name, long standard) {
  char w[24];
  if (!kv_wert(text, len, name, w, sizeof w) || !w[0]) return standard;
  char *ende = nullptr;
  const long z = strtol(w, &ende, 10);
  return (ende && *ende == '\0') ? z : standard;
}

// ---------------------------------------------------------------------------------------------

size_t kopf_bauen(char *puffer, size_t n, const char *pfad, const char *host, uint16_t port, const char *token,
                  const char *typ, size_t laenge, const char *programm) {
  if (!puffer || n == 0) return 0;
  char auth[96] = "";
  if (token && token[0]) {
    const int a = snprintf(auth, sizeof auth, "Authorization: Bearer %s\r\n", token);
    if (a < 0 || (size_t)a >= sizeof auth) return 0;
  }
  char p[8] = "";
  if (port) snprintf(p, sizeof p, ":%u", (unsigned)port);
  const int l = snprintf(puffer, n,
                         "POST %s HTTP/1.1\r\n"
                         "Host: %s%s\r\n"
                         "User-Agent: %s\r\n"
                         "Content-Type: %s\r\n"
                         "Content-Length: %u\r\n"
                         "%s"
                         "\r\n",
                         pfad, host, p, programm, typ, (unsigned)laenge, auth);
  if (l < 0 || (size_t)l >= n) {
    puffer[0] = '\0';
    return 0;
  }
  return (size_t)l;
}

// ---------------------------------------------------------------------------------------------

bool adresse_lesen(const char *text, uint16_t standard_port, Adresse &a) {
  a = Adresse();
  while (leer(*text)) text++;
  if (!strncasecmp(text, "https://", 8)) {
    a.tls = true;
    text += 8;
  } else if (!strncasecmp(text, "http://", 7)) {
    text += 7;
  }
  size_t n = 0;
  for (; isalnum((unsigned char)*text) || *text == '.' || *text == '-'; text++) {
    if (n + 1 >= sizeof a.host) return false;
    a.host[n++] = *text;
  }
  if (!n) return false;
  long port = a.tls ? 443 : standard_port;
  if (*text == ':' || leer(*text)) {
    while (*text == ':' || leer(*text)) text++;
    if (*text) {
      if (!isdigit((unsigned char)*text)) return false;
      char *ende = nullptr;
      port = strtol(text, &ende, 10);
      text = ende;
    }
  }
  if (*text == '/') text++;
  if (*text || port < 1 || port > 65535) return false;
  a.port = (uint16_t)port;
  return true;
}

// ---------------------------------------------------------------------------------------------

void Antwort::beginnen(char *puffer, size_t max) {
  puffer_ = puffer;
  max_ = max;
  if (puffer_ && max_) puffer_[0] = '\0';
  zustand_ = KOPF;
  zeile_len_ = 0;
  erste_zeile_ = true;
  angefangen_ = false;
  status_ = 0;
  laenge_ = -1;
  schliessen_ = false;
  gespeichert_ = 0;
  empfangen_ = 0;
  fehler_ = "";
}

Antwort::Zustand Antwort::fehler(const char *text) {
  fehler_ = text;
  zustand_ = FEHLER;
  return zustand_;
}

static bool kopf_ist(const char *zeile, const char *name, const char **wert) {
  const size_t l = strlen(name);
  if (strncasecmp(zeile, name, l) != 0 || zeile[l] != ':') return false;
  const char *w = zeile + l + 1;
  while (leer(*w)) w++;
  *wert = w;
  return true;
}

// Eine Zeile des Kopfs ist komplett in zeile_ (ohne \r\n)
Antwort::Zustand Antwort::kopfzeile() {
  zeile_[zeile_len_] = '\0';
  if (erste_zeile_) {
    erste_zeile_ = false;
    int s = 0;
    if (strncmp(zeile_, "HTTP/1.", 7) != 0 || sscanf(zeile_ + 8, " %3d", &s) != 1 || s < 100 || s > 599)
      return fehler("keine HTTP-Antwort");
    status_ = s;
    if (zeile_[7] == '0') schliessen_ = true;  // HTTP/1.0 ohne Keep-Alive
    return KOPF;
  }
  if (zeile_len_ == 0) {  // Leerzeile: Ende des Kopfs
    if (status_ == 204 || status_ == 304) laenge_ = 0;
    if (laenge_ == 0) return zustand_ = FERTIG;
    if (laenge_ < 0 && !schliessen_) return fehler("Antwort ohne Content-Length");
    return zustand_ = KOERPER;
  }
  const char *w;
  if (kopf_ist(zeile_, "Content-Length", &w)) {
    char *ende = nullptr;
    const long l = strtol(w, &ende, 10);
    if (!isdigit((unsigned char)*w) || l < 0 || (ende && *ende)) return fehler("Content-Length ungültig");
    laenge_ = l;
  } else if (kopf_ist(zeile_, "Connection", &w)) {
    schliessen_ = strncasecmp(w, "close", 5) == 0;
  } else if (kopf_ist(zeile_, "Transfer-Encoding", &w)) {
    return fehler("Transfer-Encoding wird nicht unterstützt");
  }
  return KOPF;
}

Antwort::Zustand Antwort::futtern(const uint8_t *daten, size_t n, size_t *verbraucht) {
  size_t i = 0;
  if (n) angefangen_ = true;
  while (i < n && (zustand_ == KOPF || zustand_ == KOERPER)) {
    if (zustand_ == KOPF) {
      const char z = (char)daten[i++];
      if (z == '\n') {
        if (zeile_len_ && zeile_[zeile_len_ - 1] == '\r') zeile_len_--;
        kopfzeile();
        zeile_len_ = 0;
      } else if (zeile_len_ + 1 < sizeof zeile_) {
        zeile_[zeile_len_++] = z;
      } else {
        fehler("Kopfzeile zu lang");
      }
    } else {
      size_t stueck = n - i;
      if (laenge_ >= 0 && stueck > (size_t)laenge_ - empfangen_) stueck = (size_t)laenge_ - empfangen_;
      if (puffer_ && max_ > gespeichert_ + 1) {
        size_t platz = max_ - 1 - gespeichert_;
        size_t k = stueck < platz ? stueck : platz;
        memcpy(puffer_ + gespeichert_, daten + i, k);
        gespeichert_ += k;
        puffer_[gespeichert_] = '\0';
      }
      empfangen_ += stueck;
      i += stueck;
      if (laenge_ >= 0 && empfangen_ >= (size_t)laenge_) zustand_ = FERTIG;
    }
  }
  if (verbraucht) *verbraucht = i;
  return zustand_;
}

Antwort::Zustand Antwort::geschlossen() {
  if (zustand_ == KOERPER && laenge_ < 0) return zustand_ = FERTIG;
  if (zustand_ == KOPF || zustand_ == KOERPER)
    return fehler(angefangen_ ? "Verbindung mitten in der Antwort getrennt" : "Verbindung ohne Antwort getrennt");
  return zustand_;
}

// ---------------------------------------------------------------------------------------------

struct ArtName {
  Art art;
  const char *name;
};
static const ArtName ARTEN[] = {
    {Art::KEINER, "keiner"}, {Art::LIVE, "live"},           {Art::STOPP, "stopp"},
    {Art::FOTO, "foto"},     {Art::PING, "ping"},           {Art::AUSLOESEN, "ausloesen"},
    {Art::UPDATE, "update"},
};

const char *art_text(Art a) {
  for (const ArtName &x : ARTEN)
    if (x.art == a) return x.name;
  return "unbekannt";
}

bool befehl_lesen(const char *text, size_t len, Befehl &b) {
  b = Befehl();
  if (!kv_wert(text, len, "befehl", b.name, sizeof b.name)) return false;
  b.art = Art::UNBEKANNT;
  for (const ArtName &x : ARTEN)
    if (strcmp(b.name, x.name) == 0) b.art = x.art;
  b.nr = kv_zahl(text, len, "nr", 0);
  b.dauer = kv_zahl(text, len, "dauer", 0);
  char g[8] = "";
  kv_wert(text, len, "groesse", g, sizeof g);
  b.vga = strcmp(g, "vga") == 0;
  kv_wert(text, len, "version", b.version, sizeof b.version);
  return true;
}

}  // namespace verbindung
