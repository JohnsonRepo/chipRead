#include "fernupdate.h"

#include <Arduino.h>
#include <Preferences.h>
#include <esp_ota_ops.h>
#include <firmwarepaket.h>
#include <mbedtls/md.h>
#include <mbedtls/pk.h>
#include <mbedtls/sha256.h>

#include <atomic>

#include "update_schluessel.h"
#include "version.h"

// Der Arduino-Kern erklärt eine neue Firmware sonst gleich beim Start für gut (esp32-hal-misc.c,
// schwaches Symbol in C). Dann gäbe es keinen Rückfall, wenn sie den Server nicht erreicht.
extern "C" bool verifyRollbackLater() { return true; }

namespace fernupdate {

static const char *KEIN_KONTAKT = "kein Kontakt zum Server im Probelauf";

static Preferences nvs;  // Namensraum „update“: ziel = Version, die zuletzt geladen wurde, grund = Text
static std::atomic<bool> probe{false};
static bool bereit = false;
static const char *warum_nicht = "";
static Meldung offen;

static esp_ota_handle_t schreiber = 0;
static const esp_partition_t *ziel = nullptr;
static bool laedt = false;
static firmwarepaket::Kopf kopf;
static uint32_t geschrieben = 0;
static mbedtls_sha256_context summe;

static bool schluessel_lesen(mbedtls_pk_context *pk) {
  static const char PEM[] = UPDATE_SCHLUESSEL;
  return sizeof PEM > 1 && mbedtls_pk_parse_public_key(pk, (const uint8_t *)PEM, sizeof PEM) == 0 &&
         mbedtls_pk_can_do(pk, MBEDTLS_PK_ECDSA) && mbedtls_pk_get_bitlen(pk) == 256;
}

static bool signatur_stimmt(const void *daten, size_t len, const uint8_t *sig, size_t sig_len) {
  uint8_t hash[32];
  mbedtls_pk_context pk;
  mbedtls_pk_init(&pk);
  const bool ok = schluessel_lesen(&pk) && mbedtls_sha256_ret((const uint8_t *)daten, len, hash, 0) == 0 &&
                  mbedtls_pk_verify(&pk, MBEDTLS_MD_SHA256, hash, sizeof hash, sig, sig_len) == 0;
  mbedtls_pk_free(&pk);
  return ok;
}

// Eigene Task, damit der Rückfall auch kommt, wenn die Hauptschleife der neuen Firmware hängt.
// Stürzt sie ab oder verliert sie den Strom, wählt der Bootloader von selbst wieder die alte.
static void waechter(void *) {
  while (probe && millis() < PROBE_MS) vTaskDelay(pdMS_TO_TICKS(500));
  if (probe.exchange(false)) {  // niemand hat sie inzwischen bestätigt
    Serial.print("\r\nUpdate: kein Kontakt zum Server, zurück zur alten Firmware\r\n");
    nvs.putString("grund", KEIN_KONTAKT);
    Serial.flush();
    esp_ota_mark_app_invalid_rollback_and_reboot();
    nvs.putString("grund", "Rückfall ging nicht, keine alte Firmware da");  // nur wenn der zweite Platz leer ist
  }
  vTaskDelete(nullptr);
}

void starten() {
  nvs.begin("update", false);
  esp_ota_img_states_t stand;
  if (esp_ota_get_state_partition(esp_ota_get_running_partition(), &stand) == ESP_OK &&
      stand == ESP_OTA_IMG_PENDING_VERIFY) {
    probe = true;
    // Ohne Wächter kein Probelauf: gleich zurück zur alten
    if (xTaskCreatePinnedToCore(waechter, "probelauf", 4096, nullptr, 2, nullptr, 0) != pdPASS)
      esp_ota_mark_app_invalid_rollback_and_reboot();
  }
  if (nvs.isKey("ziel")) {  // der Neustart nach einem Update
    nvs.getString("ziel", offen.version, sizeof offen.version);
    offen.ok = !strcmp(offen.version, FW_VERSION);
    if (!offen.ok) {
      if (nvs.isKey("grund")) nvs.getString("grund", offen.text, sizeof offen.text);
      else snprintf(offen.text, sizeof offen.text, "Absturz oder Neustart im Probelauf");
    }
    offen.offen = true;
  }

  mbedtls_pk_context pk;
  mbedtls_pk_init(&pk);
  if (sizeof UPDATE_SCHLUESSEL <= 1) warum_nicht = "kein Schlüssel eingebaut";
  else if (!schluessel_lesen(&pk)) warum_nicht = "Schlüssel unlesbar";
  else if (!esp_ota_get_next_update_partition(nullptr)) warum_nicht = "kein zweiter Programmplatz";
  else bereit = true;
  mbedtls_pk_free(&pk);
}

bool moeglich() { return bereit; }
const char *grund() { return warum_nicht; }
bool probelauf() { return probe; }
const Meldung &meldung() { return offen; }
const char *platz() { return esp_ota_get_running_partition()->label; }

void bestaetigen() {
  if (probe.exchange(false)) esp_ota_mark_app_valid_cancel_rollback();
}

void gemeldet() {
  offen = Meldung();
  nvs.remove("ziel");
  nvs.remove("grund");
}

// ---------------------------------------------------------------------------------------------

const char *beginnen(const char *daten, size_t len, const char *version, size_t *ab, size_t *gesamt) {
  if (!bereit) return warum_nicht;
  if (probe) return "die laufende Firmware ist noch auf Probe";
  if (const char *f = firmwarepaket::lesen(daten, len, &kopf)) return f;
  // Zuerst die Signatur: Alles Weitere gilt nur, wenn der Kopf echt ist
  if (!signatur_stimmt(daten, kopf.signiert_len, kopf.signatur, kopf.signatur_len))
    return "Signatur falsch, nicht mit deinem Schlüssel signiert";
  ziel = esp_ota_get_next_update_partition(nullptr);
  if (const char *f = firmwarepaket::pruefen(kopf, FW_GERAET, FW_VERSION, ziel->size)) return f;
  if (strcmp(kopf.version, version) != 0) return "der Server schickt eine andere Version als freigegeben";
  if (esp_ota_begin(ziel, OTA_WITH_SEQUENTIAL_WRITES, &schreiber) != ESP_OK) return "Speicherplatz lässt sich nicht öffnen";
  mbedtls_sha256_init(&summe);
  mbedtls_sha256_starts_ret(&summe, 0);
  geschrieben = 0;
  laedt = true;
  *ab = kopf.beginn;
  *gesamt = kopf.beginn + kopf.groesse;
  return nullptr;
}

const char *schreiben(const void *daten, size_t len) {
  if (!laedt) return "nicht begonnen";
  if (len > kopf.groesse - geschrieben) return "mehr Daten als angekündigt";
  if (esp_ota_write(schreiber, daten, len) != ESP_OK) return "Schreiben in den Flash gescheitert";
  mbedtls_sha256_update_ret(&summe, (const uint8_t *)daten, len);
  geschrieben += len;
  return nullptr;
}

const char *abschliessen() {
  if (!laedt || geschrieben != kopf.groesse) return "Firmware unvollständig";
  uint8_t hash[32];
  mbedtls_sha256_finish_ret(&summe, hash);
  if (memcmp(hash, kopf.sha256, sizeof hash) != 0) return "Prüfsumme falsch, unterwegs verfälscht";
  laedt = false;
  mbedtls_sha256_free(&summe);
  // Liest alles aus dem Flash zurück und prüft die Prüfsumme, die der Compiler angehängt hat
  if (esp_ota_end(schreiber) != ESP_OK) return "im Flash steht etwas anderes als geladen";
  nvs.remove("grund");
  nvs.putString("ziel", kopf.version);
  if (esp_ota_set_boot_partition(ziel) != ESP_OK) {
    nvs.remove("ziel");
    return "neuer Programmplatz lässt sich nicht wählen";
  }
  return nullptr;
}

void abbrechen() {
  if (!laedt) return;
  laedt = false;
  mbedtls_sha256_free(&summe);
  esp_ota_abort(schreiber);
}

}  // namespace fernupdate
