// Livetest für die Steuerplatine der Kastenfalle (docs/15, docs/06 Schritt 28): Wie viele
// Kamerabilder pro Sekunde schafft der ESP32 über das A7670E ins Internet?
//
// Gemessen wird in drei Teilen (Bedienung in README.md):
//  - !kamera: Bild holen und als JPEG umwandeln, ohne Senden. Der OV7670 kann kein JPEG, das
//    rechnet der ESP32 selbst.
//  - !netz: Füllbytes per HTTP-POST über das Modem an einen Testserver (Standard: Cloudflares
//    Speedtest, meldet die angekommenen Byte zurück). Befehlsmodus oder transparent (lib/hochladen).
//  - !live: beides zusammen, Bild für Bild, mit Bildrate am Ende.
// Statt der Bilder gehen Füllbytes gleicher Länge hinaus: Für die Datenrate ist das gleich, und
// das Kamerabild verlässt das Board nicht.
//
// Die UART zum Modem bremst vermutlich am meisten: 115200 Baud sind höchstens 11,5 kB/s.
// !baud stellt sie mit AT+IPR schneller (laut Handbuch bis 3686400, nicht gespeichert: Nach
// einem Neustart des Modems gilt wieder 115200).

#include <Arduino.h>
#include <Wire.h>

#include "driver/ledc.h"
#include "esp_camera.h"
#include "img_converters.h"

#include <hochladen.h>

// Eine Quelle für die Pins: Kamera wie im Kameratest, Modem wie im Modemtest
#include "../../kameratest/src/pins.h"
#include "../../modemtest/src/pins.h"

using namespace hochladen;

// Registerzugriff des Kameratreibers (öffentlich, Header liegt dem Arduino-Paket nicht bei)
extern "C" {
uint8_t SCCB_Read(uint8_t slv_addr, uint8_t reg);
int SCCB_Write(uint8_t slv_addr, uint8_t reg, uint8_t data);
}

// ---------------------------------------------------------------------------------------------
// Ausgabe

static void zeile(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void zeile(const char *format, ...) {
  char text[240];
  va_list a;
  va_start(a, format);
  vsnprintf(text, sizeof text, format, a);
  va_end(a);
  Serial.print(text);
  Serial.print("\r\n");
}

static void leer() { Serial.print("\r\n"); }

// Protokollzeile: '>' ans Modem, '<' vom Modem, '*' Hinweis. Steuerzeichen als <1A>.
static void protokoll(char art, const char *text) {
  const unsigned long ms = millis();
  Serial.printf("[%5lu.%03lu] %c ", ms / 1000, ms % 1000, art);
  for (const uint8_t *p = (const uint8_t *)text; *p; p++) {
    if (*p < 0x20 || *p == 0x7F) Serial.printf("<%02X>", *p);
    else Serial.write(*p);
  }
  Serial.print("\r\n");
}

static void hinweis(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void hinweis(const char *format, ...) {
  char text[240];
  va_list a;
  va_start(a, format);
  vsnprintf(text, sizeof text, format, a);
  va_end(a);
  protokoll('*', text);
}

// ---------------------------------------------------------------------------------------------
// Modem an UART1

static HardwareSerial &uart = Serial1;
static uint32_t baud = 115200;
// AT+IPR laut Handbuch (10.2.3): 300 … 3686400. Hier nur die schnellen.
static const uint32_t RATEN[] = {115200, 230400, 460800, 921600, 1842000, 3686400};

class Uart : public Leitung {
 public:
  void schreiben(const uint8_t *p, size_t n) override { uart.write(p, n); }
  int lesen() override { return uart.read(); }
  void leeren() override { uart.flush(); }
  uint32_t ms() override { return millis(); }
  void ruhen(uint32_t ms) override {
    if (ms) delay(ms);
    else yield();
  }
  void zeile(const char *z, bool vom_modem) override { protokoll(vom_modem ? '<' : '>', z); }
};
static Uart leitung;
static Modem modem(leitung);
static Ziel ziel = ziel_standard();

static void uartRate(uint32_t rate) {
  uart.updateBaudRate(rate);
  baud = rate;
  delay(20);
  while (uart.read() >= 0) {
  }
}

// Antwortet das Modem auf „AT“? (ERROR zählt auch, z. B. nach Zeichenmüll)
static bool antwortet(int versuche = 2) {
  const bool z = modem.zeigen;
  modem.zeigen = false;
  bool ok = false;
  for (int i = 0; i < versuche && !ok; i++) ok = modem.at("AT", 500) != hochladen::ZEIT;
  modem.zeigen = z;
  return ok;
}

static bool baudSuchen() {
  if (antwortet(1)) return true;
  for (uint32_t r : RATEN) {
    uartRate(r);
    if (antwortet(2)) return true;
  }
  uartRate(115200);
  return false;
}

#if PIN_MODEM_PWR >= 0
static void pwrPuls(uint32_t ms) {
  digitalWrite(PIN_MODEM_PWR, HIGH);  // High = Taste gedrückt (NPN auf dem HAT)
  delay(ms);
  digitalWrite(PIN_MODEM_PWR, LOW);
}
#endif

// ---------------------------------------------------------------------------------------------
// Kamera. SCCB, PLL, Stack und wenig Licht wie im Kameratest (firmware/kameratest/src/main.cpp,
// Gründe und Messungen dort, docs/15). Die Fallen-Firmware muss das ebenso übernehmen.

static const uint8_t REG_CLKRC = 0x11;
static const uint8_t REG_DBLV = 0x6B;

struct KameraEinst {
  framesize_t groesse = FRAMESIZE_VGA;
  pixformat_t format = PIXFORMAT_RGB565;
  int qualitaet = 60;  // wie das Livebild im Kameratest
  int xclk_mhz = XCLK_START_MHZ;
  int pclk_khz = 5000;  // 6 Bilder/s bei 640 × 480 (gemessen 11.12.2026)
};
static KameraEinst kam;
static bool kamera_ok = false;
static char sensor_text[96] = "";
static uint8_t *jpeg = nullptr;
static const size_t JPEG_MAX = 256 * 1024;

// Ergebnis von !kamera je Bildgröße, für die Schätzung nach !netz
struct KameraMessung {
  bool da = false;
  float bilder_s = 0;  // Bild holen + JPEG nacheinander
  float kb = 0;        // mittlere JPEG-Größe
  int qualitaet = 0;
  pixformat_t format = PIXFORMAT_RGB565;
};
static KameraMessung messung[2];  // 0 = 640 × 480, 1 = 320 × 240

static int messIndex(framesize_t g) { return g == FRAMESIZE_QVGA ? 1 : 0; }
static const char *groesseText(framesize_t g) { return g == FRAMESIZE_QVGA ? "320 × 240" : "640 × 480"; }
static const char *formatText(pixformat_t f) { return f == PIXFORMAT_GRAYSCALE ? "grau" : "farbig"; }

static void xclk_an(uint32_t hz) {
  ledc_timer_config_t t = {};
  t.speed_mode = LEDC_LOW_SPEED_MODE;
  t.duty_resolution = LEDC_TIMER_1_BIT;
  t.timer_num = LEDC_TIMER_0;
  t.freq_hz = hz;
  t.clk_cfg = LEDC_AUTO_CLK;
  ledc_timer_config(&t);
  ledc_channel_config_t c = {};
  c.gpio_num = PIN_XCLK;
  c.speed_mode = LEDC_LOW_SPEED_MODE;
  c.channel = LEDC_CHANNEL_0;
  c.intr_type = LEDC_INTR_DISABLE;
  c.timer_sel = LEDC_TIMER_0;
  c.duty = 1;
  c.hpoint = 0;
  ledc_channel_config(&c);
}

static int wire_lesen(uint8_t adr, uint8_t reg) {
  Wire.beginTransmission(adr);
  Wire.write(reg);
  if (Wire.endTransmission(true) != 0) return -1;  // SCCB kennt keinen wiederholten Start
  if (Wire.requestFrom((int)adr, 1) != 1) return -1;
  return Wire.read();
}

// Nach einer Pause auf dem Bus vorher eine leere Adresse ansprechen (Kameratest, „SCCB“)
static const uint8_t SCCB_LEER = 0x08;
static const int SCCB_VORLAUF = 64;
static const uint32_t SCCB_PAUSE_US = 50;
static uint32_t sccb_ende = 0;
static bool sccb_still = true;
static uint32_t sccb_gescheitert = 0;

static void sccb_vorlauf() {
  if (!sccb_still && micros() - sccb_ende < SCCB_PAUSE_US) return;
  for (int i = 0; i < SCCB_VORLAUF; i++) {
    Wire.beginTransmission(SCCB_LEER);
    Wire.endTransmission(true);
  }
}

extern "C" uint8_t __wrap_SCCB_Read(uint8_t adr, uint8_t reg) {
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    const int wert = wire_lesen(adr, reg);
    sccb_ende = micros();
    sccb_still = wert < 0;
    if (wert >= 0) return wert;
  }
  sccb_gescheitert++;
  return 0xFF;
}

// PLL des OV7670 bleibt aus (Kameratest, „SCCB“), pclk_setzen() teilt nur mit CLKRC
extern "C" int __wrap_SCCB_Write(uint8_t adr, uint8_t reg, uint8_t wert) {
  if (adr == OV7670_SCCB_ADDR && reg == REG_DBLV) wert &= 0x3F;
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    Wire.beginTransmission(adr);
    Wire.write(reg);
    Wire.write(wert);
    const bool ok = Wire.endTransmission(true) == 0;
    sccb_ende = micros();
    sccb_still = !ok;
    if (ok) return 0;
  }
  sccb_gescheitert++;
  return -1;
}

// Sensorerkennung nur über die Kennung (der Treiber schriebe vorher ins Register 0xFF des OV2640)
static int erkennen(int adr, uint16_t pid_soll, sensor_id_t *id) {
  const uint8_t pid = SCCB_Read(adr, 0x0A);
  if (pid != pid_soll) return 0;
  id->PID = pid;
  id->VER = SCCB_Read(adr, 0x0B);
  id->MIDH = SCCB_Read(adr, 0x1C);
  id->MIDL = SCCB_Read(adr, 0x1D);
  return pid_soll;
}

extern "C" int __wrap_ov7725_detect(int slv_addr, sensor_id_t *id) {
  return slv_addr == OV7725_SCCB_ADDR ? erkennen(slv_addr, OV7725_PID, id) : 0;
}

extern "C" int __wrap_ov7670_detect(int slv_addr, sensor_id_t *id) {
  return slv_addr == OV7670_SCCB_ADDR ? erkennen(slv_addr, OV7670_PID, id) : 0;
}

// cam_task bekommt mehr Stack (sonst Stapelüberlauf bei Fehlermeldungen des Treibers)
static const uint32_t CAM_TASK_STACK = 6144;

extern "C" BaseType_t __real_xTaskCreatePinnedToCore(TaskFunction_t f, const char *const name, const uint32_t stack,
                                                     void *const arg, UBaseType_t prio, TaskHandle_t *const handle,
                                                     const BaseType_t kern);

extern "C" BaseType_t __wrap_xTaskCreatePinnedToCore(TaskFunction_t f, const char *const name, const uint32_t stack,
                                                     void *const arg, UBaseType_t prio, TaskHandle_t *const handle,
                                                     const BaseType_t kern) {
  const bool cam = name && strcmp(name, "cam_task") == 0 && stack < CAM_TASK_STACK;
  return __real_xTaskCreatePinnedToCore(f, name, cam ? CAM_TASK_STACK : stack, arg, prio, handle, kern);
}

// Wenig Licht: Verstärkung höchstens 8×, Nachtmodus, Rauschfilter (Kameratest)
struct RegBits {
  uint8_t reg, maske, wert;
};
static const RegBits OV7670_WENIG_LICHT[] = {
    {0x14, 0x70, 0x20},
    {0x3B, 0xE0, 0xC0},
    {0x41, 0x10, 0x10},
    {0x4C, 0xFF, 0x20},
};

static void kamera_einstellen(sensor_t *s) {
  if (s->id.PID != OV7670_PID) return;
  for (const RegBits &r : OV7670_WENIG_LICHT) {
    const uint8_t alt = SCCB_Read(s->slv_addr, r.reg);
    SCCB_Write(s->slv_addr, r.reg, (alt & ~r.maske) | r.wert);
  }
  // Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)), PLL aus
  int teiler = (kam.xclk_mhz * 1000 + kam.pclk_khz) / (2 * kam.pclk_khz);
  teiler = constrain(teiler, 1, 64);
  SCCB_Write(s->slv_addr, REG_CLKRC, (uint8_t)(teiler - 1));
}

static void kamera_starten() {
  if (kamera_ok) {
    esp_camera_deinit();
    kamera_ok = false;
  }
#if PIN_KAMERA_EIN >= 0
  digitalWrite(PIN_KAMERA_EIN, HIGH);
  pinMode(PIN_KAMERA_EIN, OUTPUT);
  delay(50);
#endif
  camera_config_t c = {};
  c.pin_pwdn = PIN_PWDN;
  c.pin_reset = PIN_RESET;
  c.pin_xclk = -1;  // XCLK macht xclk_an(), schon vor dem ersten SCCB-Zugriff
  c.pin_sccb_sda = -1;
  c.pin_sccb_scl = -1;
  c.sccb_i2c_port = 0;
  c.pin_d7 = PIN_D7;
  c.pin_d6 = PIN_D6;
  c.pin_d5 = PIN_D5;
  c.pin_d4 = PIN_D4;
  c.pin_d3 = PIN_D3;
  c.pin_d2 = PIN_D2;
  c.pin_d1 = PIN_D1;
  c.pin_d0 = PIN_D0;
  c.pin_vsync = PIN_VSYNC;
  c.pin_href = PIN_HREF;
  c.pin_pclk = PIN_PCLK;
  c.xclk_freq_hz = kam.xclk_mhz * 1000000;
  c.pixel_format = kam.format;
  c.frame_size = kam.groesse;
  c.jpeg_quality = 12;  // nur für JPEG-Sensoren
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  sccb_still = true;
  sccb_gescheitert = 0;
  xclk_an(c.xclk_freq_hz);
  delay(50);
  Wire.begin(PIN_SIOD, PIN_SIOC, 100000);
  Wire.setTimeOut(20);
  const esp_err_t e = esp_camera_init(&c);
  if (e != ESP_OK) {
    snprintf(sensor_text, sizeof sensor_text, "Start gescheitert: 0x%x (%s)", (unsigned)e, esp_err_to_name(e));
    hinweis("Kamera: %s. Mit dem Kameratest prüfen (Leitungstest)", sensor_text);
    return;
  }
  kamera_ok = true;
  sensor_t *s = esp_camera_sensor_get();
  camera_sensor_info_t *info = esp_camera_sensor_get_info(&s->id);
  snprintf(sensor_text, sizeof sensor_text, "%s (PID 0x%02X)", info ? info->name : "unbekannt", (unsigned)s->id.PID);
  kamera_einstellen(s);
}

struct JpegPuffer {
  uint8_t *p;
  size_t len, max;
};
static size_t in_puffer(void *arg, size_t index, const void *data, size_t len) {
  JpegPuffer *b = (JpegPuffer *)arg;
  if (b->len + len > b->max) return 0;
  memcpy(b->p + b->len, data, len);
  b->len += len;
  return len;
}

// Ein Bild holen und umwandeln. Zeiten in µs.
static bool bildJpeg(size_t &len, uint32_t &holen_us, uint32_t &jpeg_us) {
  if (!jpeg) return false;  // kein PSRAM
  const uint32_t t0 = micros();
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) return false;
  const uint32_t t1 = micros();
  JpegPuffer jp = {jpeg, 0, JPEG_MAX};
  const bool ok = frame2jpg_cb(fb, kam.qualitaet, in_puffer, &jp);
  esp_camera_fb_return(fb);
  holen_us = t1 - t0;
  jpeg_us = micros() - t1;
  len = jp.len;
  return ok && jp.len > 0;
}

// ---------------------------------------------------------------------------------------------
// Messungen

// Füllbytes: nur Kleinbuchstaben, Ziffern und „-“. Gibt das Modem sie als Echo zurück, sieht
// keine Zeile wie eine Meldung aus (kein „OK“, kein „>“, kein Zeilenende).
static uint8_t FUELL[4096];

static char netz_text[100] = "";
static int csq = -1;

static void netzLesen() {
  const bool z = modem.zeigen;
  modem.zeigen = false;
  netz_text[0] = 0;
  csq = -1;
  char f[100];
  if (modem.at("AT+CPSI?") == hochladen::OK && modem.feld("+CPSI:", f, sizeof f)) snprintf(netz_text, sizeof netz_text, "%s", f);
  if (modem.at("AT+CSQ") == hochladen::OK && modem.feld("+CSQ:", f, sizeof f)) csq = atoi(f);
  modem.zeigen = z;
}

static bool modusLesen(const char *wort, Modus &m) {
  if (!strcmp(wort, "befehl") || !strcmp(wort, "b")) m = Modus::BEFEHL;
  else if (!strcmp(wort, "transparent") || !strcmp(wort, "t")) m = Modus::TRANSPARENT;
  else return false;
  return true;
}

// Bytes/s bis zum Server (Antwort da), 0 = unbekannt
static float rateBisServer(const Bericht &b) {
  if (!b.ok || b.antwort_ms <= b.start_ms) return 0;
  return b.nutz * 1000.0f / (b.antwort_ms - b.start_ms);
}

static void berichtAusgeben(const Bericht &b, Modus m) {
  leer();
  zeile("---- Ergebnis ----");
  zeile("Netz:         %s", netz_text[0] ? netz_text : "unbekannt (AT+CPSI?)");
  if (csq >= 0 && csq < 99) zeile("Empfang:      %d dBm (AT+CSQ %d)", -113 + 2 * csq, csq);
  zeile("Art:          %s", modus_text(m));
  zeile("UART:         %lu Baud, höchstens %.1f kB/s", (unsigned long)baud, baud / 10 / 1000.0f);
  if (b.netopen_ms || b.cipopen_ms)
    zeile("Aufbau:       Datenverbindung %.1f s, TCP-Verbindung %.1f s", b.netopen_ms / 1000.0f, b.cipopen_ms / 1000.0f);
  if (b.ende_ms > b.start_ms) {
    const float s = (b.ende_ms - b.start_ms) / 1000.0f;
    zeile("Ans Modem:    %llu Byte in %.1f s = %.1f kB/s", (unsigned long long)b.bytes, s, b.bytes / s / 1000);
  }
  if (b.pakete) zeile("Pakete:       %lu, längstes %lu ms", (unsigned long)b.pakete, (unsigned long)b.paket_max_ms);
  if (b.http >= 0) {
    if (b.server_bytes >= 0)
      zeile("Server:       HTTP %d, hat %ld von %llu Byte bekommen", b.http, b.server_bytes, (unsigned long long)b.nutz);
    else
      zeile("Server:       HTTP %d, meldet keine Byte-Zahl", b.http);
  }
  const float r = rateBisServer(b);
  if (r > 0)
    zeile("Bis Server:   %.1f kB/s = %.2f Mbit/s (Antwort %.1f s nach dem letzten Byte)", r / 1000, r * 8 / 1e6f,
          b.antwort_ms >= b.ende_ms ? (b.antwort_ms - b.ende_ms) / 1000.0f : 0.0f);
  if (!b.ok && b.fehler[0]) zeile("Fehler:       %s", b.fehler);
}

static void schaetzungAusgeben(float rate) {
  bool eine = false;
  for (int i = 0; i < 2; i++) {
    const KameraMessung &k = messung[i];
    if (!k.da || k.kb <= 0) continue;
    const float senden = rate / (k.kb * 1000);
    zeile("Livebild:     %s %s Q%d, %.1f kB je Bild: Senden schafft %.1f Bilder/s, Kamera und JPEG %.1f",
          groesseText(i ? FRAMESIZE_QVGA : FRAMESIZE_VGA), formatText(k.format), k.qualitaet, k.kb, senden, k.bilder_s);
    eine = true;
  }
  if (!eine) zeile("Livebild:     erst !kamera messen (JPEG-Größe), dann rechnet !netz die Bildrate aus");
}

static void befehlKamera(const char *arg) {
  if (!kamera_ok) {
    hinweis("Kamera läuft nicht: %s", sensor_text);
    return;
  }
  int n = *arg ? atoi(arg) : 20;
  n = constrain(n, 3, 200);
  hinweis("Kamera: %d Bilder %s %s, JPEG-Qualität %d …", n, groesseText(kam.groesse), formatText(kam.format), kam.qualitaet);
  camera_fb_t *fb = esp_camera_fb_get();  // das erste kann alt sein
  if (fb) esp_camera_fb_return(fb);

  // Wie schnell liefert die Kamera ohne JPEG?
  uint32_t t0 = millis();
  int roh = 0;
  for (; roh < 10; roh++) {
    fb = esp_camera_fb_get();
    if (!fb) break;
    esp_camera_fb_return(fb);
  }
  const float kamera_s = roh ? roh * 1000.0f / (millis() - t0) : 0;

  uint64_t summe_len = 0, summe_holen = 0, summe_jpeg = 0;
  size_t min_len = SIZE_MAX, max_len = 0;
  uint32_t max_jpeg = 0;
  int gut = 0;
  t0 = millis();
  for (int i = 0; i < n; i++) {
    size_t len;
    uint32_t th, tj;
    if (!bildJpeg(len, th, tj)) continue;
    gut++;
    summe_len += len;
    summe_holen += th;
    summe_jpeg += tj;
    min_len = min(min_len, len);
    max_len = max(max_len, len);
    max_jpeg = max(max_jpeg, tj);
  }
  const uint32_t dauer = millis() - t0;
  if (!gut) {
    hinweis("kein Bild bekommen (JPEG-Puffer zu klein oder Kamera hängt)");
    return;
  }
  const float kb = summe_len / 1000.0f / gut;
  const float bilder_s = gut * 1000.0f / dauer;
  leer();
  zeile("---- Kamera: %s %s, JPEG-Qualität %d ----", groesseText(kam.groesse), formatText(kam.format), kam.qualitaet);
  zeile("Kamera:       %.1f Bilder/s ohne JPEG (Pixeltakt %d kHz)", kamera_s, kam.pclk_khz);
  zeile("Bild holen:   Mittel %.0f ms", summe_holen / 1000.0f / gut);
  zeile("JPEG:         Mittel %.0f ms, längstes %.0f ms", summe_jpeg / 1000.0f / gut, max_jpeg / 1000.0f);
  zeile("Größe:        Mittel %.1f kB (%.1f–%.1f kB)", kb, min_len / 1000.0f, max_len / 1000.0f);
  zeile("Ohne Senden:  %.1f Bilder/s (%d von %d Bildern)", bilder_s, gut, n);
  zeile("-------------------");
  KameraMessung &k = messung[messIndex(kam.groesse)];
  k.da = true;
  k.bilder_s = bilder_s;
  k.kb = kb;
  k.qualitaet = kam.qualitaet;
  k.format = kam.format;
}

static void befehlNetz(char *arg) {
  uint32_t kb = 200;
  Modus m = Modus::BEFEHL;
  for (char *w = strtok(arg, " "); w; w = strtok(nullptr, " ")) {
    if (isdigit((unsigned char)*w)) kb = constrain(atol(w), 1, 20000);
    else if (!modusLesen(w, m)) {
      hinweis("So: !netz [kB] [befehl|transparent], z. B. !netz 200 transparent");
      return;
    }
  }
  if (!antwortet()) {
    hinweis("Modem antwortet nicht (bei %lu Baud). !suche oder !ein", (unsigned long)baud);
    return;
  }
  netzLesen();
  const uint32_t laenge = kb * 1000;
  hinweis("Upload %lu kB an %s:%u%s, %s, %lu Baud …", (unsigned long)kb, ziel.host, (unsigned)ziel.port, ziel.pfad,
          m == Modus::TRANSPARENT ? "transparent" : "Befehlsmodus", (unsigned long)baud);
  modem.zeigen = false;
  Upload u(modem);
  bool ok = u.beginnen(ziel, m, laenge);
  uint32_t gesendet = 0, gemeldet = millis();
  while (ok && gesendet < laenge) {
    const uint32_t k = min<uint32_t>(sizeof FUELL, laenge - gesendet);
    ok = u.daten(FUELL, k);
    gesendet += k;
    if (millis() - gemeldet >= 2000) {
      gemeldet = millis();
      const float s = (gemeldet - u.bericht().start_ms) / 1000.0f;
      hinweis("… %lu kB, %.1f kB/s", (unsigned long)(gesendet / 1000), s > 0 ? gesendet / s / 1000 : 0);
    }
  }
  if (ok) u.beenden();
  modem.zeigen = true;
  berichtAusgeben(u.bericht(), m);
  if (u.bericht().ok) schaetzungAusgeben(rateBisServer(u.bericht()));
  zeile("------------------");
}

static void befehlLive(char *arg) {
  uint32_t dauer_s = 20;
  Modus m = Modus::BEFEHL;
  for (char *w = strtok(arg, " "); w; w = strtok(nullptr, " ")) {
    if (isdigit((unsigned char)*w)) dauer_s = constrain(atol(w), 3, 600);
    else if (!modusLesen(w, m)) {
      hinweis("So: !live [Sekunden] [befehl|transparent], z. B. !live 20 transparent");
      return;
    }
  }
  if (!kamera_ok) {
    hinweis("Kamera läuft nicht: %s", sensor_text);
    return;
  }
  if (!antwortet()) {
    hinweis("Modem antwortet nicht (bei %lu Baud). !suche oder !ein", (unsigned long)baud);
    return;
  }
  netzLesen();
  hinweis("Livebild %lu s, %s %s Q%d, %s, %lu Baud …", (unsigned long)dauer_s, groesseText(kam.groesse),
          formatText(kam.format), kam.qualitaet, m == Modus::TRANSPARENT ? "transparent" : "Befehlsmodus",
          (unsigned long)baud);
  modem.zeigen = false;
  Upload u(modem);
  bool ok = u.beginnen(ziel, m, 0);
  int bilder = 0;
  uint64_t summe_len = 0, summe_holen = 0, summe_jpeg = 0, summe_senden = 0;
  uint32_t max_senden = 0, gemeldet = millis();
  bool kamera_fehler = false;
  const uint32_t ende = millis() + dauer_s * 1000;
  while (ok && (int32_t)(ende - millis()) > 0) {
    size_t len;
    uint32_t th, tj;
    if (!bildJpeg(len, th, tj)) {
      kamera_fehler = true;
      break;
    }
    const uint32_t t = micros();
    for (size_t i = 0; ok && i < len;) {
      const size_t k = min(sizeof FUELL, len - i);
      ok = u.daten(FUELL, k);
      i += k;
    }
    if (!ok) break;
    const uint32_t ts = micros() - t;
    bilder++;
    summe_len += len;
    summe_holen += th;
    summe_jpeg += tj;
    summe_senden += ts;
    max_senden = max(max_senden, ts);
    if (millis() - gemeldet >= 2000) {
      gemeldet = millis();
      hinweis("… %d Bilder, %.1f Bilder/s", bilder, bilder * 1000.0f / (gemeldet - u.bericht().start_ms));
    }
  }
  const uint32_t letztes = millis();
  if (kamera_fehler) u.aufraeumen();
  else if (ok) u.beenden();
  modem.zeigen = true;
  const Bericht &b = u.bericht();
  berichtAusgeben(b, m);
  if (kamera_fehler) zeile("Fehler:       Kamera lieferte kein Bild");
  if (bilder) {
    const float s = (letztes - b.start_ms) / 1000.0f;
    const float holen = summe_holen / 1000.0f / bilder, jp = summe_jpeg / 1000.0f / bilder,
                senden = summe_senden / 1000.0f / bilder;
    zeile("Livebild:     %d Bilder in %.1f s = %.2f Bilder/s (%s %s, Q%d, Mittel %.1f kB)", bilder, s, bilder / s,
          groesseText(kam.groesse), formatText(kam.format), kam.qualitaet, summe_len / 1000.0f / bilder);
    zeile("Je Bild:      holen %.0f ms, JPEG %.0f ms, senden %.0f ms (längstes %.0f ms)", holen, jp, senden,
          max_senden / 1000.0f);
    zeile("Gleichzeitig: JPEG und Senden auf beiden Kernen gäbe ca. %.1f Bilder/s", 1000 / max(holen + jp, senden));
  }
  zeile("------------------");
}

static void befehlBild(char *arg) {
  KameraEinst neu = kam;
  for (char *w = strtok(arg, " "); w; w = strtok(nullptr, " ")) {
    if (!strcmp(w, "vga")) neu.groesse = FRAMESIZE_VGA;
    else if (!strcmp(w, "qvga")) neu.groesse = FRAMESIZE_QVGA;
    else if (!strcmp(w, "farbe")) neu.format = PIXFORMAT_RGB565;
    else if (!strcmp(w, "grau")) neu.format = PIXFORMAT_GRAYSCALE;
    else if (isdigit((unsigned char)*w)) neu.qualitaet = constrain(atoi(w), 5, 95);
    else {
      hinweis("So: !bild [vga|qvga] [farbe|grau] [Qualität 5–95], z. B. !bild qvga grau 40");
      return;
    }
  }
  const bool neustart = neu.groesse != kam.groesse || neu.format != kam.format;
  kam = neu;
  if (neustart) kamera_starten();
  hinweis("Bild: %s %s, JPEG-Qualität %d%s", groesseText(kam.groesse), formatText(kam.format), kam.qualitaet,
          kamera_ok ? "" : ", Kamera läuft nicht");
}

static void befehlPclk(const char *arg) {
  const int khz = atoi(arg);
  if (khz != 1250 && khz != 2500 && khz != 5000 && khz != 10000) {
    hinweis("So: !pclk 1250|2500|5000|10000 (kHz, jetzt %d). 10000 heißt 12 Bilder/s bei 640 × 480,", kam.pclk_khz);
    hinweis("am Steckbrett lief bisher nur 5000 sicher (docs/06 Schritt 26)");
    return;
  }
  kam.pclk_khz = khz;
  kamera_starten();
  hinweis("Pixeltakt %d kHz%s", khz, kamera_ok ? "" : ", Kamera läuft nicht");
}

static void befehlBaud(const char *arg) {
  const uint32_t r = strtoul(arg, nullptr, 10);
  bool erlaubt = false;
  for (uint32_t x : RATEN) erlaubt = erlaubt || x == r;
  if (!erlaubt) {
    hinweis("So: !baud 115200|230400|460800|921600|1842000|3686400 (jetzt %lu)", (unsigned long)baud);
    return;
  }
  if (!antwortet()) {
    hinweis("Modem antwortet nicht (bei %lu Baud). !suche oder !ein", (unsigned long)baud);
    return;
  }
  const uint32_t alt = baud;
  char befehl[24];
  snprintf(befehl, sizeof befehl, "AT+IPR=%lu", (unsigned long)r);
  modem.senden(befehl);
  modem.lauschen(200);  // das OK kommt noch mit der alten Rate oder schon mit der neuen
  uartRate(r);
  if (antwortet(3)) {
    hinweis("Modem und ESP32 jetzt mit %lu Baud. Gilt bis zum Neustart des Modems (AT+IPR wird nicht gespeichert).",
            (unsigned long)r);
    return;
  }
  // Keine Antwort mit der neuen Rate: Vielleicht kommt nur die Antwort nicht durch. Blind zurück.
  for (int i = 0; i < 3; i++) {
    uart.print("AT+IPR=115200\r");
    delay(100);
  }
  uartRate(115200);
  if (antwortet(3)) {
    hinweis("Bei %lu Baud keine Antwort, Modem und ESP32 wieder auf 115200 Baud", (unsigned long)r);
    return;
  }
  uartRate(alt);
  if (antwortet(3)) {
    hinweis("Modem blieb bei %lu Baud", (unsigned long)alt);
    return;
  }
  if (baudSuchen()) {
    hinweis("Modem antwortet bei %lu Baud", (unsigned long)baud);
    return;
  }
  hinweis("Modem antwortet bei keiner Rate. Ausschalten: !pwr 3000, dann !ein (startet mit 115200 Baud)");
}

static void befehlEin() {
#if PIN_MODEM_EN >= 0
  digitalWrite(PIN_MODEM_EN, HIGH);
  hinweis("5V_MODEM an, das HAT startet das Modem selbst (antwortet nach ca. 8 s)");
#else
  if (baudSuchen()) {
    hinweis("Modem läuft schon (%lu Baud)", (unsigned long)baud);
    return;
  }
  hinweis("PWR 1 s drücken");
  pwrPuls(1000);
#endif
  uartRate(115200);
  for (uint32_t t0 = millis(); millis() - t0 < 20000; delay(500)) {
    if (antwortet(1)) {
      hinweis("Modem antwortet nach %.1f s", (millis() - t0) / 1000.0f);
      return;
    }
  }
  hinweis("Modem antwortet nicht. Kabel nach docs/15, Modemtest !test");
}

static void befehlPwr(const char *arg) {
#if PIN_MODEM_PWR >= 0
  const unsigned long ms = strtoul(arg, nullptr, 10);
  if (ms < 10 || ms > 10000) {
    hinweis("So: !pwr <ms>, 1000 schaltet ein, 3000 schaltet aus (ab 2500 ms, fährt das Modem sauber herunter)");
    return;
  }
  hinweis("PWR %lu ms gedrückt", ms);
  pwrPuls(ms);
  hinweis("PWR losgelassen");
#else
  (void)arg;
  hinweis("PWR hängt auf der Platine am Port-Expander: Modemtest benutzen");
#endif
}

static void befehlZiel(char *arg) {
  char *host = strtok(arg, " ");
  if (!host) {
    hinweis("Ziel: %s:%u%s. Ändern: !ziel <Host> [Port] [Pfad], zurück: !ziel standard", ziel.host,
            (unsigned)ziel.port, ziel.pfad);
    return;
  }
  if (!strcmp(host, "standard")) {
    ziel = ziel_standard();
  } else {
    char *port = strtok(nullptr, " ");
    char *pfad = strtok(nullptr, " ");
    snprintf(ziel.host, sizeof ziel.host, "%s", host);
    ziel.port = port ? atoi(port) : 80;
    snprintf(ziel.pfad, sizeof ziel.pfad, "%s", pfad ? pfad : "/");
  }
  hinweis("Ziel: http://%s:%u%s (nur http, der Server muss einen POST annehmen)", ziel.host, (unsigned)ziel.port,
          ziel.pfad);
}

static void befehlStatus() {
  hinweis("%s", PINS_NAME);
  hinweis("Modem an UART1 (TX GPIO %d, RX GPIO %d): %lu Baud, %s", PIN_MODEM_TX, PIN_MODEM_RX, (unsigned long)baud,
          antwortet() ? "antwortet" : "antwortet nicht");
  hinweis("Kamera: %s; %s %s, JPEG-Qualität %d, Pixeltakt %d kHz, XCLK %d MHz", kamera_ok ? sensor_text : "läuft nicht",
          groesseText(kam.groesse), formatText(kam.format), kam.qualitaet, kam.pclk_khz, kam.xclk_mhz);
  if (sccb_gescheitert) hinweis("SCCB: %lu Zugriffe gescheitert", (unsigned long)sccb_gescheitert);
  hinweis("Ziel: http://%s:%u%s", ziel.host, (unsigned)ziel.port, ziel.pfad);
  for (int i = 0; i < 2; i++)
    if (messung[i].da)
      hinweis("Gemessen %s %s Q%d: %.1f kB je Bild, %.1f Bilder/s ohne Senden", groesseText(i ? FRAMESIZE_QVGA : FRAMESIZE_VGA),
              formatText(messung[i].format), messung[i].qualitaet, messung[i].kb, messung[i].bilder_s);
}

static void hilfe() {
  leer();
  zeile("Livetest, %s", PINS_NAME);
  zeile("  AT...                 Zeile mit Enter geht ans Modem, z. B. AT+CSQ");
  zeile("  !kamera [n]           n Bilder holen und als JPEG umwandeln, ohne Senden (Standard 20)");
  zeile("  !netz [kB] [b|t]      Füllbytes hochladen (Standard 200 kB), b = Befehlsmodus, t = transparent");
  zeile("  !live [s] [b|t]       Bilder holen, umwandeln und gleich lange Füllbytes senden (Standard 20 s)");
  zeile("  !bild [vga|qvga] [farbe|grau] [5–95]   Bildgröße, Farbe, JPEG-Qualität (jetzt %s %s %d)",
        kam.groesse == FRAMESIZE_QVGA ? "qvga" : "vga", kam.format == PIXFORMAT_GRAYSCALE ? "grau" : "farbe", kam.qualitaet);
  zeile("  !pclk <kHz>           Pixeltakt der Kamera: 1250, 2500, 5000 (Start), 10000");
  zeile("  !baud <Rate>          UART zum Modem umstellen (AT+IPR, bis zum Neustart des Modems)");
  zeile("  !suche                Baudrate des Modems suchen");
  zeile("  !ziel [Host [Port [Pfad]]]   Testserver (Start: speed.cloudflare.com 80 /__up)");
  zeile("  !ein / !pwr <ms>      Modem einschalten / PWR drücken (3000 schaltet aus)");
  zeile("  !status               Pins, Baudrate, Kamera, Messwerte");
  zeile("Reihenfolge: !kamera, !netz, !baud 921600, !netz, !netz 200 t, !live. Jeder Upload kostet");
  zeile("Datenvolumen (200 kB je !netz, !live 20 s mit 2 Bildern/s à 40 kB ca. 1,6 MB).");
  leer();
}

// ---------------------------------------------------------------------------------------------
// Konsole

static char eingabe[200];
static size_t eingabeLaenge = 0;
static bool nachCR = false;

static void eigenerBefehl(char *z) {
  char *name = z + 1, *arg = name;
  while (*arg && *arg != ' ') {
    *arg = tolower((unsigned char)*arg);
    arg++;
  }
  if (*arg) *arg++ = 0;
  while (*arg == ' ') arg++;
  for (char *p = arg; *p; p++) *p = tolower((unsigned char)*p);  // Argumente sind Wörter und Zahlen
  if (!strcmp(name, "hilfe") || !strcmp(name, "h") || !strcmp(name, "?") || !*name) hilfe();
  else if (!strcmp(name, "kamera")) befehlKamera(arg);
  else if (!strcmp(name, "netz")) befehlNetz(arg);
  else if (!strcmp(name, "live")) befehlLive(arg);
  else if (!strcmp(name, "bild")) befehlBild(arg);
  else if (!strcmp(name, "pclk")) befehlPclk(arg);
  else if (!strcmp(name, "baud")) befehlBaud(arg);
  else if (!strcmp(name, "suche")) {
    if (baudSuchen()) hinweis("Modem antwortet bei %lu Baud", (unsigned long)baud);
    else hinweis("Modem antwortet bei keiner Rate. Läuft es (NET-LED)? Sonst !ein");
  } else if (!strcmp(name, "ziel")) befehlZiel(arg);
  else if (!strcmp(name, "ein")) befehlEin();
  else if (!strcmp(name, "pwr")) befehlPwr(arg);
  else if (!strcmp(name, "status")) befehlStatus();
  else hinweis("unbekannt: !%s, siehe !hilfe", name);
}

static void zeileAbschicken() {
  eingabe[eingabeLaenge] = 0;
  eingabeLaenge = 0;
  Serial.print("\r\n");
  char *z = eingabe;
  while (*z == ' ') z++;
  size_t n = strlen(z);
  while (n && z[n - 1] == ' ') z[--n] = 0;
  if (!*z) return;
  if (*z == '!') {
    if (strncasecmp(z, "!ziel ", 6) == 0) {  // Host und Pfad nicht klein schreiben
      befehlZiel(z + 6);
      return;
    }
    eigenerBefehl(z);
    return;
  }
  modem.zeigen = true;
  modem.senden(z);  // die Antwort zeigt loop()
}

static void konsoleLesen() {
  while (Serial.available()) {
    const int c = Serial.read();
    if (c == '\n' && nachCR) {
      nachCR = false;
      continue;
    }
    nachCR = c == '\r';
    if (c == '\r' || c == '\n') {
      zeileAbschicken();
    } else if (c == 0x08 || c == 0x7F) {
      if (eingabeLaenge) {
        eingabeLaenge--;
        Serial.print("\b \b");
      }
    } else if (c >= 0x20 && eingabeLaenge < sizeof eingabe - 1) {
      eingabe[eingabeLaenge++] = (char)c;
      Serial.write((uint8_t)c);
    }
  }
}

// ---------------------------------------------------------------------------------------------

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  for (uint32_t t0 = millis(); !Serial && millis() - t0 < 3000;) delay(10);
#endif
#if PIN_MODEM_PWR >= 0
  digitalWrite(PIN_MODEM_PWR, LOW);  // nicht gedrückt
  pinMode(PIN_MODEM_PWR, OUTPUT);
#endif
#if PIN_MODEM_DTR >= 0
  digitalWrite(PIN_MODEM_DTR, LOW);  // wach
  pinMode(PIN_MODEM_DTR, OUTPUT);
#endif
#if PIN_MODEM_EN >= 0
  digitalWrite(PIN_MODEM_EN, LOW);  // 5V_MODEM aus wie nach jedem Neustart (R4)
  pinMode(PIN_MODEM_EN, OUTPUT);
#endif
  pinMode(PIN_MODEM_RI, PIN_MODEM_RI_MODUS);

  static const char MUSTER[] = "chipread-livetest-0123456789abcdefghijklmnopqrstuvwxyz-";
  for (size_t i = 0; i < sizeof FUELL; i++) FUELL[i] = (uint8_t)MUSTER[i % (sizeof MUSTER - 1)];

  uart.setRxBufferSize(4096);
  uart.begin(baud, SERIAL_8N1, PIN_MODEM_RX, PIN_MODEM_TX);

  leer();
  zeile("Livetest (docs/15, docs/06 Schritt 28), %s. !hilfe zeigt die Befehle.", PINS_NAME);
  if (!psramFound()) zeile("Kein PSRAM gefunden: Kamera und JPEG brauchen es. Env in platformio.ini prüfen.");
  jpeg = (uint8_t *)ps_malloc(JPEG_MAX);
  kamera_starten();
  if (kamera_ok) hinweis("Kamera: %s, %s %s", sensor_text, groesseText(kam.groesse), formatText(kam.format));
#if PIN_MODEM_EN >= 0
  hinweis("5V_MODEM ist aus. Einschalten mit !ein");
#else
  if (baudSuchen()) hinweis("Modem antwortet bei %lu Baud", (unsigned long)baud);
  else hinweis("Modem antwortet nicht. Läuft es (NET-LED blinkt)? Sonst !ein");
#endif
}

void loop() {
  konsoleLesen();
  modem.pruefen();  // Antworten auf getippte AT-Befehle und Meldungen des Modems
  delay(1);
}
