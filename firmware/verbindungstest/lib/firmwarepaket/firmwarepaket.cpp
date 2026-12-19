#include "firmwarepaket.h"

#include <stdio.h>
#include <string.h>

namespace firmwarepaket {

static int hexziffer(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

static bool hex_lesen(const char *t, size_t len, uint8_t *ziel, size_t n) {
  if (len != 2 * n) return false;
  for (size_t i = 0; i < n; i++) {
    const int a = hexziffer(t[2 * i]), b = hexziffer(t[2 * i + 1]);
    if (a < 0 || b < 0) return false;
    ziel[i] = (uint8_t)(a << 4 | b);
  }
  return true;
}

// Nächste Zeile „name=wert\n“ ab *pos. false: fehlt oder heißt anders.
static bool zeile(const char *text, size_t len, size_t *pos, const char *name, const char **wert, size_t *wert_len) {
  const size_t nl = strlen(name);
  const char *a = text + *pos;
  const size_t rest = len - *pos;
  const char *ende = (const char *)memchr(a, '\n', rest);
  if (!ende || (size_t)(ende - a) < nl + 1 || memcmp(a, name, nl) != 0 || a[nl] != '=') return false;
  *wert = a + nl + 1;
  *wert_len = (size_t)(ende - *wert);
  *pos += (size_t)(ende - a) + 1;
  return true;
}

static bool kopieren(char *ziel, size_t n, const char *wert, size_t len) {
  if (len == 0 || len >= n || memchr(wert, '\0', len)) return false;
  memcpy(ziel, wert, len);
  ziel[len] = '\0';
  return true;
}

const char *lesen(const char *text, size_t len, Kopf *k) {
  *k = Kopf();
  static const char *KEIN = "das ist kein Firmware-Paket";
  static const char *KAPUTT = "Kopf des Pakets unlesbar";
  if (len > KOPF_MAX + 1) len = KOPF_MAX + 1;
  size_t pos = 0, l = 0;
  const char *w = nullptr;
  if (!zeile(text, len, &pos, "format", &w, &l) || l != 19 || memcmp(w, "chipread-firmware-1", 19) != 0) return KEIN;
  if (!zeile(text, len, &pos, "programm", &w, &l) || !kopieren(k->programm, sizeof k->programm, w, l)) return KAPUTT;
  if (!zeile(text, len, &pos, "geraet", &w, &l) || !kopieren(k->geraet, sizeof k->geraet, w, l)) return KAPUTT;
  if (!zeile(text, len, &pos, "version", &w, &l) || !kopieren(k->version, sizeof k->version, w, l)) return KAPUTT;
  if (!version_gueltig(k->version)) return KAPUTT;
  if (!zeile(text, len, &pos, "groesse", &w, &l) || l == 0 || l > 8 || w[0] == '0') return KAPUTT;
  for (size_t i = 0; i < l; i++) {
    if (w[i] < '0' || w[i] > '9') return KAPUTT;
    k->groesse = k->groesse * 10 + (uint32_t)(w[i] - '0');
  }
  if (!zeile(text, len, &pos, "sha256", &w, &l) || !hex_lesen(w, l, k->sha256, sizeof k->sha256)) return KAPUTT;
  if (!zeile(text, len, &pos, "gebaut", &w, &l) || !kopieren(k->gebaut, sizeof k->gebaut, w, l)) return KAPUTT;
  k->signiert_len = pos;
  if (!zeile(text, len, &pos, "signatur", &w, &l) || l < 16 || l / 2 > sizeof k->signatur ||
      !hex_lesen(w, l, k->signatur, l / 2))
    return "im Paket fehlt die Signatur";
  k->signatur_len = l / 2;
  if (pos >= len || text[pos] != '\n') return KAPUTT;
  k->beginn = pos + 1;
  return nullptr;
}

static bool version_lesen(const char *v, int z[3]) {
  for (int i = 0; i < 3; i++) {
    if (*v < '0' || *v > '9' || (v[0] == '0' && v[1] >= '0' && v[1] <= '9')) return false;
    z[i] = 0;
    for (int n = 0; *v >= '0' && *v <= '9'; v++, n++) {
      if (n == 3) return false;
      z[i] = z[i] * 10 + (*v - '0');
    }
    if (*v != (i < 2 ? '.' : '\0')) return false;
    v++;
  }
  return true;
}

bool version_gueltig(const char *v) {
  int z[3];
  return version_lesen(v, z);
}

int version_vergleichen(const char *a, const char *b) {
  int x[3], y[3];
  const bool ga = version_lesen(a, x), gb = version_lesen(b, y);
  if (!ga || !gb) return (int)ga - (int)gb;
  for (int i = 0; i < 3; i++)
    if (x[i] != y[i]) return x[i] < y[i] ? -1 : 1;
  return 0;
}

const char *pruefen(const Kopf &k, const char *geraet, const char *laufend, size_t platz) {
  if (strcmp(k.geraet, geraet) != 0) return "das Paket ist für ein anderes Gerät gebaut";
  if (version_vergleichen(k.version, laufend) <= 0) return "das Paket ist nicht neuer als die laufende Firmware";
  if (k.groesse > platz) return "die Firmware ist zu groß für den Speicherplatz";
  return nullptr;
}

}  // namespace firmwarepaket
