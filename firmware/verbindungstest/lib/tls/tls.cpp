#include "tls.h"

#include <mbedtls/error.h>
#include <mbedtls/version.h>
#include <stdio.h>
#include <string.h>

namespace tls {

Verbindung::Verbindung() {
  mbedtls_entropy_init(&entropie_);
  mbedtls_ctr_drbg_init(&zufall_);
  mbedtls_x509_crt_init(&wurzeln_);
  mbedtls_ssl_config_init(&konf_);
  mbedtls_ssl_init(&ssl_);
  mbedtls_ssl_session_init(&sitzung_);
}

Verbindung::~Verbindung() {
  mbedtls_ssl_session_free(&sitzung_);
  mbedtls_ssl_free(&ssl_);
  mbedtls_ssl_config_free(&konf_);
  mbedtls_x509_crt_free(&wurzeln_);
  mbedtls_ctr_drbg_free(&zufall_);
  mbedtls_entropy_free(&entropie_);
}

bool Verbindung::gescheitert(const char *was, int code) {
  if (code == MBEDTLS_ERR_X509_CERT_VERIFY_FAILED) {
    const uint32_t f = mbedtls_ssl_get_verify_result(&ssl_);
    snprintf(fehler_, sizeof fehler_, "Der Server ist nicht der richtige: %s (0x%lx)",
             f & MBEDTLS_X509_BADCERT_CN_MISMATCH ? "sein Zertifikat gilt für einen anderen Namen"
             : f & MBEDTLS_X509_BADCERT_NOT_TRUSTED ? "sein Zertifikat ist nicht von Let's Encrypt"
                                                    : "sein Zertifikat ist ungültig",
             (unsigned long)f);
  } else if (code == MBEDTLS_ERR_SSL_ALLOC_FAILED || code == MBEDTLS_ERR_X509_ALLOC_FAILED) {
    snprintf(fehler_, sizeof fehler_, "%s: zu wenig Arbeitsspeicher", was);
  } else if (code) {
    snprintf(fehler_, sizeof fehler_, "%s (mbedTLS -0x%04x)", was, (unsigned)-code);
  } else {
    snprintf(fehler_, sizeof fehler_, "%s", was);
  }
  return false;
}

bool Verbindung::einrichten(const char *wurzeln) {
  if (bereit_) return true;
  static const char EIGEN[] = "chipread-falle";
  int r = mbedtls_ctr_drbg_seed(&zufall_, mbedtls_entropy_func, &entropie_, (const unsigned char *)EIGEN,
                                sizeof EIGEN - 1);
  if (r) return gescheitert("kein Zufall für die Verschlüsselung", r);
  r = mbedtls_x509_crt_parse(&wurzeln_, (const unsigned char *)wurzeln, strlen(wurzeln) + 1);
  if (r) return gescheitert("Stammzertifikate nicht lesbar", r);
  r = mbedtls_ssl_config_defaults(&konf_, MBEDTLS_SSL_IS_CLIENT, MBEDTLS_SSL_TRANSPORT_STREAM,
                                  MBEDTLS_SSL_PRESET_DEFAULT);
  if (r) return gescheitert("TLS-Einstellungen", r);
  mbedtls_ssl_conf_min_version(&konf_, MBEDTLS_SSL_MAJOR_VERSION_3, MBEDTLS_SSL_MINOR_VERSION_3);  // TLS 1.2
  mbedtls_ssl_conf_authmode(&konf_, MBEDTLS_SSL_VERIFY_REQUIRED);
  mbedtls_ssl_conf_ca_chain(&konf_, &wurzeln_, nullptr);
  mbedtls_ssl_conf_rng(&konf_, mbedtls_ctr_drbg_random, &zufall_);
  // Der Puffer (2 × 16 kB) bleibt belegt, solange die Falle läuft: Immer wieder anfordern ginge
  // irgendwann schief, wenn der Arbeitsspeicher zerstückelt ist
  r = mbedtls_ssl_setup(&ssl_, &konf_);
  if (r) return gescheitert("TLS", r);
  mbedtls_ssl_set_bio(&ssl_, this, senden, empfangen, nullptr);
  bereit_ = true;
  return true;
}

int Verbindung::senden(void *ich, const unsigned char *p, size_t n) {
  Verbindung *v = (Verbindung *)ich;
  if (!v->k_ || !v->k_->schreiben(p, n)) return MBEDTLS_ERR_SSL_CONN_EOF;
  return (int)n;
}

int Verbindung::empfangen(void *ich, unsigned char *p, size_t n) {
  Verbindung *v = (Verbindung *)ich;
  const int k = v->k_ ? v->k_->lesen(p, n) : -1;
  return k > 0 ? k : k == 0 ? MBEDTLS_ERR_SSL_WANT_READ : MBEDTLS_ERR_SSL_CONN_EOF;
}

static bool warten(int r) { return r == MBEDTLS_ERR_SSL_WANT_READ || r == MBEDTLS_ERR_SSL_WANT_WRITE; }

bool Verbindung::beginnen(Kanal &k, const char *host, uint32_t hoechstens_ms) {
  if (!bereit_) return false;
  beenden();
  fehler_[0] = '\0';
  int r = mbedtls_ssl_session_reset(&ssl_);
  if (!r) r = mbedtls_ssl_set_hostname(&ssl_, host);
  if (r) return gescheitert("TLS", r);
  // Dieselbe Sitzung fortsetzen spart das Prüfen der Zertifikate. Will der Server nicht, geht es normal.
  const bool alt = sitzung_host_[0] && !strcmp(sitzung_host_, host);
  if (alt && mbedtls_ssl_set_session(&ssl_, &sitzung_)) sitzung_host_[0] = '\0';
  k_ = &k;
  const uint32_t t0 = k.ms();
  bool zertifikat = false;  // hat der Server eins geschickt? Beim Fortsetzen nicht
  while (ssl_.state != MBEDTLS_SSL_HANDSHAKE_OVER) {
    if (ssl_.state == MBEDTLS_SSL_SERVER_KEY_EXCHANGE) zertifikat = true;
    r = mbedtls_ssl_handshake_step(&ssl_);
    if (r && !warten(r)) break;
    if (k.ms() - t0 > hoechstens_ms) {
      r = MBEDTLS_ERR_SSL_TIMEOUT;
      break;
    }
    k.ruhen();
    r = 0;
  }
  if (r) {
    k_ = nullptr;
    sitzung_host_[0] = '\0';
    return gescheitert(r == MBEDTLS_ERR_SSL_TIMEOUT    ? "Der Server antwortet nicht (TLS)"
                       : r == MBEDTLS_ERR_SSL_CONN_EOF ? "Verbindung beim Verschlüsseln abgerissen"
                                                       : "Verschlüsselung gescheitert",
                       r);
  }
  fortgesetzt_ = !zertifikat;
  mbedtls_ssl_session_free(&sitzung_);
  mbedtls_ssl_session_init(&sitzung_);
  snprintf(sitzung_host_, sizeof sitzung_host_, "%s", mbedtls_ssl_get_session(&ssl_, &sitzung_) ? "" : host);
  return true;
}

int Verbindung::lesen(uint8_t *p, size_t n) {
  if (!k_) return -1;
  const int r = mbedtls_ssl_read(&ssl_, p, n);
  if (r > 0) return r;
  if (warten(r)) return 0;
  if (r && r != MBEDTLS_ERR_SSL_PEER_CLOSE_NOTIFY && r != MBEDTLS_ERR_SSL_CONN_EOF) gescheitert("Lesen", r);
  k_ = nullptr;
  return -1;
}

bool Verbindung::schreiben(const uint8_t *p, size_t n) {
  while (n) {
    if (!k_) return false;
    const int r = mbedtls_ssl_write(&ssl_, p, n);
    if (r > 0) {
      p += r;
      n -= (size_t)r;
    } else if (!warten(r)) {
      if (r != MBEDTLS_ERR_SSL_CONN_EOF) gescheitert("Senden", r);
      k_ = nullptr;
      return false;
    }
  }
  return true;
}

void Verbindung::beenden() {
  if (k_) mbedtls_ssl_close_notify(&ssl_);
  k_ = nullptr;
}

}  // namespace tls
