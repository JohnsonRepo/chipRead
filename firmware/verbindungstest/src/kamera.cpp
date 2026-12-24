// Kamera: SCCB, PLL, Stack und wenig Licht wie im Kameratest (firmware/kameratest/src/main.cpp,
// Gründe und Messungen dort, docs/15), übernommen aus firmware/livetest/src/main.cpp.
// Die Fallen-Firmware muss das ebenso übernehmen.

#include "kamera.h"

#include <Arduino.h>
#include <Wire.h>

#include "driver/ledc.h"
#include "esp_camera.h"
#include "esp_timer.h"
#include "img_converters.h"

#include "../../kameratest/src/pins.h"

#if PIN_XCLK < 0

// Board ohne Kamera (ideaspark, kein PSRAM): Livebild und Foto melden das, alles andere läuft.
namespace kamera {
bool starten(bool) { return false; }
bool bereit() { return false; }
void anhalten() {}
bool vga() { return false; }
const char *sensor() { return "an diesem Board nicht vorhanden"; }
const char *sensor_kurz() { return "keine"; }
bool testbild_setzen(Muster) { return false; }
Muster testbild() { return Muster::AUS; }
bool leitungen_pruefen(Pruefung *) { return false; }
bool jpeg(const uint8_t **, size_t *, uint32_t *, uint32_t *, int64_t, int *) { return false; }
}  // namespace kamera

#else

// Registerzugriff des Kameratreibers (öffentlich, Header liegt dem Arduino-Paket nicht bei)
extern "C" {
uint8_t SCCB_Read(uint8_t slv_addr, uint8_t reg);
int SCCB_Write(uint8_t slv_addr, uint8_t reg, uint8_t data);
}

namespace {

const uint8_t REG_CLKRC = 0x11;
const uint8_t REG_DBLV = 0x6B;
const int QUALITAET = 60;     // wie das Livebild im Kameratest und im Livetest
const int PCLK_KHZ = 5000;    // 6 Bilder/s bei 640 × 480 (gemessen 11.12.2026)
const size_t JPEG_MAX = 256 * 1024;

bool ok = false;
bool vga_ = false;
kamera::Muster testbild_ = kamera::Muster::AUS;
char sensor_text[96] = "noch nicht gestartet";
char sensor_kurz_[16] = "keine";
uint8_t *puffer = nullptr;

void xclk_an(uint32_t hz) {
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

int wire_lesen(uint8_t adr, uint8_t reg) {
  Wire.beginTransmission(adr);
  Wire.write(reg);
  if (Wire.endTransmission(true) != 0) return -1;  // SCCB kennt keinen wiederholten Start
  if (Wire.requestFrom((int)adr, 1) != 1) return -1;
  return Wire.read();
}

// Nach einer Pause auf dem Bus vorher eine leere Adresse ansprechen (Kameratest, „SCCB“)
const uint8_t SCCB_LEER = 0x08;
const int SCCB_VORLAUF = 64;
const uint32_t SCCB_PAUSE_US = 50;
uint32_t sccb_ende = 0;
bool sccb_still = true;

void sccb_vorlauf() {
  if (!sccb_still && micros() - sccb_ende < SCCB_PAUSE_US) return;
  for (int i = 0; i < SCCB_VORLAUF; i++) {
    Wire.beginTransmission(SCCB_LEER);
    Wire.endTransmission(true);
  }
}

// Sensorerkennung nur über die Kennung (der Treiber schriebe vorher ins Register 0xFF des OV2640)
int erkennen(int adr, uint16_t pid_soll, sensor_id_t *id) {
  const uint8_t pid = SCCB_Read(adr, 0x0A);
  if (pid != pid_soll) return 0;
  id->PID = pid;
  id->VER = SCCB_Read(adr, 0x0B);
  id->MIDH = SCCB_Read(adr, 0x1C);
  id->MIDL = SCCB_Read(adr, 0x1D);
  return pid_soll;
}

// Wenig Licht: Verstärkung höchstens 8×, Nachtmodus, Rauschfilter (Kameratest)
struct RegBits {
  uint8_t reg, maske, wert;
};
const RegBits OV7670_WENIG_LICHT[] = {
    {0x14, 0x70, 0x20},
    {0x3B, 0xE0, 0xC0},
    {0x41, 0x10, 0x10},
    {0x4C, 0xFF, 0x20},
};

void einstellen(sensor_t *s) {
  if (s->id.PID != OV7670_PID) return;
  for (const RegBits &r : OV7670_WENIG_LICHT) {
    const uint8_t alt = SCCB_Read(s->slv_addr, r.reg);
    SCCB_Write(s->slv_addr, r.reg, (alt & ~r.maske) | r.wert);
  }
  // Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)), PLL aus
  int teiler = (XCLK_START_MHZ * 1000 + PCLK_KHZ) / (2 * PCLK_KHZ);
  teiler = constrain(teiler, 1, 64);
  SCCB_Write(s->slv_addr, REG_CLKRC, (uint8_t)(teiler - 1));
}

// Testbild schreiben. BALKEN über den Treiber (COM7), VERLAUF beim OV7670 über Bit 7 von
// SCALING_XSC (0x70) und SCALING_YSC (0x71): beide gesetzt = Farbbalken mit Verlauf ins Grau
// (Datenblatt OV7670, wie der Linux-Treiber ov7670_s_test_pattern)
bool muster_schreiben(sensor_t *s, kamera::Muster m) {
  if (m == kamera::Muster::BALKEN && !s->set_colorbar) return false;
  if (m == kamera::Muster::VERLAUF && s->id.PID != OV7670_PID) return false;
  if (s->set_colorbar) s->set_colorbar(s, m == kamera::Muster::BALKEN ? 1 : 0);
  if (s->id.PID == OV7670_PID) {
    const bool v = m == kamera::Muster::VERLAUF;
    for (uint8_t reg : {(uint8_t)0x70, (uint8_t)0x71}) {
      const uint8_t alt = SCCB_Read(s->slv_addr, reg);
      SCCB_Write(s->slv_addr, reg, v ? (alt | 0x80) : (alt & 0x7F));
    }
  }
  return true;
}

struct JpegPuffer {
  uint8_t *p;
  size_t len, max;
};

size_t in_puffer(void *arg, size_t index, const void *data, size_t len) {
  JpegPuffer *b = (JpegPuffer *)arg;
  if (b->len + len > b->max) return 0;
  memcpy(b->p + b->len, data, len);
  b->len += len;
  return len;
}

}  // namespace

// ---- Umlenkungen für den Kameratreiber (-Wl,--wrap in platformio.ini)

extern "C" uint8_t __wrap_SCCB_Read(uint8_t adr, uint8_t reg) {
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    const int wert = wire_lesen(adr, reg);
    sccb_ende = micros();
    sccb_still = wert < 0;
    if (wert >= 0) return wert;
  }
  return 0xFF;
}

// PLL des OV7670 bleibt aus (Kameratest, „SCCB“), einstellen() teilt nur mit CLKRC
extern "C" int __wrap_SCCB_Write(uint8_t adr, uint8_t reg, uint8_t wert) {
  if (adr == OV7670_SCCB_ADDR && reg == REG_DBLV) wert &= 0x3F;
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    Wire.beginTransmission(adr);
    Wire.write(reg);
    Wire.write(wert);
    const bool gut = Wire.endTransmission(true) == 0;
    sccb_ende = micros();
    sccb_still = !gut;
    if (gut) return 0;
  }
  return -1;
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

// ---------------------------------------------------------------------------------------------

namespace kamera {

void anhalten() {
  if (!ok) return;
  esp_camera_deinit();
  ok = false;
}

bool starten(bool vga) {
  if (ok && vga == vga_) return true;
  if (!puffer) puffer = (uint8_t *)ps_malloc(JPEG_MAX);
  if (!puffer) {
    snprintf(sensor_text, sizeof sensor_text, "kein PSRAM (Env in platformio.ini prüfen)");
    return false;
  }
  if (ok) {
    esp_camera_deinit();
    ok = false;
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
  c.xclk_freq_hz = XCLK_START_MHZ * 1000000;
  c.pixel_format = PIXFORMAT_RGB565;
  c.frame_size = vga ? FRAMESIZE_VGA : FRAMESIZE_QVGA;
  c.jpeg_quality = 12;  // nur für JPEG-Sensoren
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  sccb_still = true;
  xclk_an(c.xclk_freq_hz);
  delay(50);
  Wire.begin(PIN_SIOD, PIN_SIOC, 100000);
  Wire.setTimeOut(20);
  const esp_err_t e = esp_camera_init(&c);
  if (e != ESP_OK) {
    snprintf(sensor_text, sizeof sensor_text, "Start gescheitert: 0x%x (%s)", (unsigned)e, esp_err_to_name(e));
    snprintf(sensor_kurz_, sizeof sensor_kurz_, "Fehler");
    return false;
  }
  ok = true;
  vga_ = vga;
  sensor_t *s = esp_camera_sensor_get();
  camera_sensor_info_t *info = esp_camera_sensor_get_info(&s->id);
  snprintf(sensor_text, sizeof sensor_text, "%s (PID 0x%02X)", info ? info->name : "unbekannt", (unsigned)s->id.PID);
  snprintf(sensor_kurz_, sizeof sensor_kurz_, "%s", info ? info->name : "unbekannt");
  einstellen(s);
  if (testbild_ != Muster::AUS) muster_schreiben(s, testbild_);
  return true;
}

bool testbild_setzen(Muster m) {
  if (!ok) {  // gilt beim nächsten Start
    testbild_ = m;
    return true;
  }
  sensor_t *s = esp_camera_sensor_get();
  if (!s || !muster_schreiben(s, m)) return false;
  testbild_ = m;
  return true;
}

Muster testbild() { return testbild_; }

bool leitungen_pruefen(Pruefung *p) {
  if (!ok) return false;
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) return false;
  const int w = fb->width, h = fb->height;
  if (fb->format != PIXFORMAT_RGB565 || h < 2 || fb->len < (size_t)w * h * 2) {
    esp_camera_fb_return(fb);
    return false;
  }
  uint32_t wechsel[8][2] = {};
  uint32_t spruenge = 0;
  for (int y = 0; y + 1 < h; y++) {
    const uint8_t *a = fb->buf + (size_t)y * w * 2;
    const uint8_t *b = a + (size_t)w * 2;
    for (int x = 0; x < w; x++, a += 2, b += 2) {
      for (int k = 0; k < 2; k++) {
        const uint8_t d = a[k] ^ b[k];
        if (!d) continue;
        for (int i = 0; i < 8; i++)
          if (d & (1 << i)) wechsel[i][k]++;
      }
      // RGB565 wie empfangen: erstes Byte RRRRRGGG, zweites GGGBBBBB
      const uint16_t pa = (uint16_t)(a[0] << 8 | a[1]), pb = (uint16_t)(b[0] << 8 | b[1]);
      if (abs((pa >> 11) - (pb >> 11)) > 3 || abs(((pa >> 5) & 0x3F) - ((pb >> 5) & 0x3F)) > 6 ||
          abs((pa & 0x1F) - (pb & 0x1F)) > 3)
        spruenge++;
    }
  }
  const float paare = (float)w * (h - 1);
  for (int i = 0; i < 8; i++)
    for (int k = 0; k < 2; k++) p->wechsel[i][k] = 100.0f * wechsel[i][k] / paare;
  p->spruenge = 100.0f * spruenge / paare;
  p->breite = w;
  p->hoehe = h;
  esp_camera_fb_return(fb);
  return true;
}

bool bereit() { return ok; }
bool vga() { return vga_; }
const char *sensor() { return sensor_text; }
const char *sensor_kurz() { return sensor_kurz_; }

// Beginn der Aufnahme in µs seit dem Start (erster DMA-Puffer des Bildes, esp_camera.h; der Treiber
// stempelt mit esp_timer_get_time)
static int64_t aufnahme_us(const camera_fb_t *fb) {
  return (int64_t)fb->timestamp.tv_sec * 1000000 + fb->timestamp.tv_usec;
}

bool jpeg(const uint8_t **daten, size_t *len, uint32_t *holen_ms, uint32_t *umwandeln_ms, int64_t ab_us,
          int *verworfen) {
  if (!ok || !puffer) return false;
  const uint32_t t0 = millis();
  camera_fb_t *fb = esp_camera_fb_get();
  while (fb && ab_us > 0 && aufnahme_us(fb) < ab_us && millis() - t0 < 3000) {
    esp_camera_fb_return(fb);
    if (verworfen) (*verworfen)++;
    fb = esp_camera_fb_get();
  }
  if (!fb) return false;
  const uint32_t t1 = millis();
  JpegPuffer jp = {puffer, 0, JPEG_MAX};
  const bool gut = frame2jpg_cb(fb, QUALITAET, in_puffer, &jp);
  esp_camera_fb_return(fb);
  *holen_ms = t1 - t0;
  *umwandeln_ms = millis() - t1;
  *daten = puffer;
  *len = jp.len;
  return gut && jp.len > 0;
}

}  // namespace kamera

#endif  // PIN_XCLK
