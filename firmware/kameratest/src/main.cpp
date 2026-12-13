// Kameratest für die Steuerplatine der Kastenfalle (docs/15, „Vortest auf dem Steckbrett“).
//
// Das Board öffnet ein eigenes WLAN. Im Browser unter http://192.168.4.1 stehen das Livebild
// und eine Diagnose: Sensor-ID, Pull-ups an SIOD/SIOC, Leitungstest (wechseln VSYNC, HREF,
// PCLK und D0–D7 ihren Pegel?), Testbild, Standbild als JPEG oder BMP. Bedienung in README.md,
// Pins in pins.h, Steckbrett oder Platine wählt platformio.ini.

#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <Wire.h>

#include "driver/gpio.h"
#include "driver/ledc.h"
#include "driver/pcnt.h"
#include "driver/rtc_io.h"
#include "esp_rom_gpio.h"
#include "soc/gpio_periph.h"
#include "soc/gpio_sig_map.h"
#include "soc/io_mux_reg.h"
#include "esp_camera.h"
#include "esp_http_server.h"
#include "img_converters.h"
#include "soc/gpio_reg.h"

#include "pins.h"
#include "seite.h"

// Registerzugriff des Kameratreibers. Die Funktionen sind öffentlich, ihr Header liegt dem
// Arduino-Paket nicht bei. Die Adresse ist die 7-Bit-Adresse (OV7670: 0x21). Die Linker-Option
// --wrap lenkt beide in diese Datei um (Abschnitt „SCCB“).
extern "C" {
uint8_t SCCB_Read(uint8_t slv_addr, uint8_t reg);
int SCCB_Write(uint8_t slv_addr, uint8_t reg, uint8_t data);
}

// WLAN des Boards. Name bekommt die letzten Stellen der MAC-Adresse angehängt.
// Eigenes Passwort: build_flags = ... -DAP_PASSWORT=\"...\" (mindestens 8 Zeichen)
#ifndef AP_SSID
#define AP_SSID "ChipRead-Kamera"
#endif
#ifndef AP_PASSWORT
#define AP_PASSWORT "kameratest-chipread"
#endif

// OV7670: CLKRC teilt den Takt nach der PLL, DBLV wählt die PLL (Bits 7:6: aus, ×4, ×6, ×8).
// Der Treiber stellt PLL ×4 ein und bei RGB565 CLKRC 1, bei Graustufen und YUV CLKRC 0:
// Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)), dann XCLK bzw. 2 × XCLK. Die Firmware lässt die PLL aus
// (ohne_pll(), Abschnitt „SCCB“), pclk_setzen() teilt mit CLKRC.
static const uint8_t REG_CLKRC = 0x11;
static const uint8_t REG_DBLV = 0x6B;

struct Wahl {
  const char *text;
  int wert;
};
static const Wahl FORMATE[] = {
    {"Farbe (RGB565)", PIXFORMAT_RGB565},
    {"Graustufen", PIXFORMAT_GRAYSCALE},
    {"YUV422", PIXFORMAT_YUV422},
};
static const Wahl GROESSEN[] = {
    {"640 × 480", FRAMESIZE_VGA},
    {"320 × 240", FRAMESIZE_QVGA},
    {"160 × 120", FRAMESIZE_QQVGA},
};
static const int N_FORMATE = sizeof(FORMATE) / sizeof(FORMATE[0]);
static const int N_GROESSEN = sizeof(GROESSEN) / sizeof(GROESSEN[0]);

// Einstellungen, im Flash gespeichert (Preferences „kameratest“)
struct Einstellungen {
  int format = 0;   // Index in FORMATE
  int groesse = 0;  // Index in GROESSEN
  int xclk_mhz = XCLK_START_MHZ;
  int pclk_khz = 5000;  // Soll-Pixeltakt, nur OV7670
  bool spiegeln = false;
  bool kopf = false;
};
static Einstellungen einst;
static Preferences prefs;

// Kamera, Bildpuffer und SCCB nur unter dieser Sperre benutzen (Stream, Standbild, Schalter
// und Neustart der Kamera laufen in verschiedenen Tasks).
static SemaphoreHandle_t sperre;

static bool psram = false;
static bool kamera_ok = false;
static esp_err_t init_fehler = ESP_OK;
static char sensor_text[96] = "";
static char sccb_funde[160] = "";  // nur nach einem Fehlstart: wer auf dem Bus antwortet
static bool pullup_siod = false, pullup_sioc = false;
static int clkrc = -1, dblv = -1;
static bool testbild = false, awb = true, agc = true, aec = true, tauschen = false;
static uint32_t abgerufen = 0, ohne_bild = 0, falsche_laenge = 0;
static uint16_t breite = 0, hoehe = 0;
static float bilder_s = 0;
static char ap_name[40] = "";

// ---------------------------------------------------------------- Leitungstest

struct Leitung {
  const char *name;
  int pin;
};
static const Leitung LEITUNGEN[] = {
    {"VSYNC", PIN_VSYNC}, {"HREF", PIN_HREF}, {"PCLK", PIN_PCLK}, {"D0", PIN_D0},
    {"D1", PIN_D1},       {"D2", PIN_D2},     {"D3", PIN_D3},     {"D4", PIN_D4},
    {"D5", PIN_D5},       {"D6", PIN_D6},     {"D7", PIN_D7},
};
static const int N_LEITUNGEN = sizeof(LEITUNGEN) / sizeof(LEITUNGEN[0]);

struct Leitungstest {
  bool gelaufen = false;
  bool mit_testbild = false;
  uint64_t hoch = 0, tief = 0;  // je GPIO: Pegel 1 bzw. 0 gesehen
  uint32_t vsync = 0, href = 0;  // steigende Flanken
  uint32_t dauer_ms = 0;
};
static Leitungstest lt;

static inline uint64_t pegel() {
  return (uint64_t)REG_READ(GPIO_IN_REG) | ((uint64_t)REG_READ(GPIO_IN1_REG) << 32);
}

static const char *zustand(int pin) {
  const bool h = (lt.hoch >> pin) & 1, t = (lt.tief >> pin) & 1;
  if (h && t) return "wechselt";
  return h ? "steht auf 1" : "steht auf 0";
}

// Tastet die Pegel der Leitungen ab. Pulldowns sorgen dafür, dass eine offene Leitung fest
// auf 0 steht und nicht zufällig wechselt. Läuft die Kamera, bleiben die Pins beim Treiber,
// nur die Pulls werden kurz geändert.
static void leitungen_messen(uint32_t dauer_ms, bool kamera_laeuft) {
  for (int i = 0; i < N_LEITUNGEN; i++) {
    const gpio_num_t p = (gpio_num_t)LEITUNGEN[i].pin;
    if (!kamera_laeuft) {
      gpio_reset_pin(p);
      gpio_set_direction(p, GPIO_MODE_INPUT);
    }
    gpio_set_pull_mode(p, GPIO_PULLDOWN_ONLY);
  }
  delay(5);
  const uint64_t mv = 1ULL << PIN_VSYNC, mh = 1ULL << PIN_HREF;
  uint64_t hoch = 0, tief = 0, vorher = pegel();
  uint32_t vs = 0, hr = 0;
  const uint32_t start = millis();
  do {
    for (int k = 0; k < 256; k++) {
      const uint64_t p = pegel();
      const uint64_t steigend = p & ~vorher;
      hoch |= p;
      tief |= ~p;
      if (steigend & mv) vs++;
      if (steigend & mh) hr++;
      vorher = p;
    }
  } while (millis() - start < dauer_ms);
  lt.dauer_ms = millis() - start;
  for (int i = 0; i < N_LEITUNGEN; i++) gpio_set_pull_mode((gpio_num_t)LEITUNGEN[i].pin, GPIO_FLOATING);
  lt.hoch = hoch;
  lt.tief = tief;
  lt.vsync = vs;
  lt.href = hr;
  lt.gelaufen = true;
}

// ---------------------------------------------------------------- XCLK, SCCB, Pull-ups

// Eigener XCLK für die Diagnose nach einem Fehlstart: ohne Takt antwortet der Sensor nicht.
// Gleicher Timer und Kanal wie der Kameratreiber. 10 und 20 MHz teilen sich glatt aus 80 MHz.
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

static void xclk_aus() { ledc_stop(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0, 0); }

// Mit internem Pulldown (ca. 45 kΩ) liest ein Pin nur dann 1, wenn ein Pull-up nach 3V3 dran ist.
static void pullups_pruefen() {
  pinMode(PIN_SIOD, INPUT_PULLDOWN);
  pinMode(PIN_SIOC, INPUT_PULLDOWN);
  delay(2);
  pullup_siod = digitalRead(PIN_SIOD);
  pullup_sioc = digitalRead(PIN_SIOC);
  pinMode(PIN_SIOD, INPUT);
  pinMode(PIN_SIOC, INPUT);
}

static int wire_lesen(uint8_t adr, uint8_t reg) {
  Wire.beginTransmission(adr);
  Wire.write(reg);
  if (Wire.endTransmission(true) != 0) return -1;  // SCCB kennt keinen wiederholten Start
  if (Wire.requestFrom((int)adr, 1) != 1) return -1;
  return Wire.read();
}

// Sucht alle Adressen auf dem SCCB (nur bei laufendem XCLK sinnvoll).
static void sccb_suchen() {
  sccb_funde[0] = 0;
  if (!Wire.begin(PIN_SIOD, PIN_SIOC, 100000)) {
    strlcpy(sccb_funde, "I2C ließ sich nicht starten", sizeof sccb_funde);
    return;
  }
  Wire.setTimeOut(20);
  for (int i = 0; i < 64; i++) {  // Vorlauf wie im Abschnitt „SCCB“, nach einer Ruhepause nötig
    Wire.beginTransmission(0x08);
    Wire.endTransmission(true);
  }
  for (uint8_t a = 0x08; a < 0x78; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission(true) != 0) continue;
    char t[48];
    if (a == 0x21)
      snprintf(t, sizeof t, "0x21 (PID 0x%02X, VER 0x%02X) ", wire_lesen(a, 0x0A) & 0xFF,
               wire_lesen(a, 0x0B) & 0xFF);
    else
      snprintf(t, sizeof t, "0x%02X ", a);
    strlcat(sccb_funde, t, sizeof sccb_funde);
  }
  Wire.end();
  gpio_reset_pin((gpio_num_t)PIN_SIOD);
  gpio_reset_pin((gpio_num_t)PIN_SIOC);
  if (!sccb_funde[0]) strlcpy(sccb_funde, "keine Antwort", sizeof sccb_funde);
}

// ---------------------------------------------------------------- SCCB

// Registerzugriffe des Kameratreibers. Die Linker-Option --wrap in platformio.ini lenkt seine
// SCCB_Read und SCCB_Write hierher, sie laufen über Wire (I2C 0, 100 kHz).
//
// Grund (Messungen am Steckbrett 11.12.2026, docs/06 Schritt 26): Steht der Bus bei laufendem
// XCLK auch nur 0,2 ms still, gerät der OV7670 beim nächsten Zugriff aus dem Tritt. Das Lesen
// scheitert, danach folgen Zeitüberschreitung und NACK im Wechsel. Zugriffe ohne Pause gelingen
// (20 von 20, bei 10 bis 100 kHz gleich), mit XCLK 20 MHz gar keine. Nach einer Pause hilft es,
// vorher eine leere Adresse anzusprechen: 64 Mal reicht auch nach 200 ms, 8 Mal nur nach 1 ms.
// Steht XCLK während der Pause, passiert nichts. Ursache war ein loses GND-Kabel der Kamera am
// Steckbrett. Ob der Vorlauf mit fester Masse noch nötig ist, ist offen.
static const uint8_t SCCB_LEER = 0x08;     // Adresse, an der niemand antwortet
static const int SCCB_VORLAUF = 64;        // so oft vor einem Zugriff nach einer Pause
static const uint32_t SCCB_PAUSE_US = 50;  // ab hier gilt der Bus als still
static uint32_t sccb_ende = 0;             // micros() am Ende des letzten Zugriffs
static bool sccb_still = true;             // nächster Zugriff braucht den Vorlauf
static uint32_t sccb_vorlaeufe = 0, sccb_wiederholt = 0, sccb_gescheitert = 0, sccb_zugriffe = 0;
static char sccb_fehler[64] = "";          // zuletzt gescheiterter Zugriff

static void sccb_vorlauf() {
  if (!sccb_still && micros() - sccb_ende < SCCB_PAUSE_US) return;
  for (int i = 0; i < SCCB_VORLAUF; i++) {
    Wire.beginTransmission(SCCB_LEER);
    Wire.endTransmission(true);
  }
  sccb_vorlaeufe++;
}

extern "C" uint8_t __wrap_SCCB_Read(uint8_t adr, uint8_t reg) {
  sccb_zugriffe++;
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    const int wert = wire_lesen(adr, reg);
    sccb_ende = micros();
    sccb_still = wert < 0;
    if (wert >= 0) {
      if (versuch) sccb_wiederholt++;
      return wert;
    }
  }
  sccb_gescheitert++;
  snprintf(sccb_fehler, sizeof sccb_fehler, "Lesen 0x%02X (Zugriff %u)", reg, (unsigned)sccb_zugriffe);
  return 0xFF;
}

// Der Treiber schaltet beim Start im OV7670 die PLL auf ×4 (DBLV 0x6B = 0x4A), bevor CLKRC
// teilt. Mit XCLK 10 MHz gibt das kurz 20 MHz Pixeltakt, und am Steckbrett (mit losem GND-Kabel)
// scheiterte schon der nächste Schreibzugriff (0x15, NACK, 11.12.2026). Die PLL bleibt deshalb aus
// (Bit 7:6 = 0), pclk_setzen() teilt nur mit CLKRC. Höchster Pixeltakt ist damit XCLK / 2.
static uint8_t ohne_pll(uint8_t adr, uint8_t reg, uint8_t wert) {
  return adr == OV7670_SCCB_ADDR && reg == REG_DBLV ? wert & 0x3F : wert;
}

extern "C" int __wrap_SCCB_Write(uint8_t adr, uint8_t reg, uint8_t wert) {
  sccb_zugriffe++;
  wert = ohne_pll(adr, reg, wert);
  uint8_t e = 0;
  for (int versuch = 0; versuch < 3; versuch++) {
    sccb_vorlauf();
    Wire.beginTransmission(adr);
    Wire.write(reg);
    Wire.write(wert);
    e = Wire.endTransmission(true);  // 2 NACK, 5 Zeitüberschreitung
    const bool ok = e == 0;
    sccb_ende = micros();
    sccb_still = !ok;
    if (ok) {
      if (versuch) sccb_wiederholt++;
      return 0;
    }
  }
  sccb_gescheitert++;
  snprintf(sccb_fehler, sizeof sccb_fehler, "Schreiben 0x%02X = 0x%02X, Fehler %u (Zugriff %u)", reg, wert, e,
           (unsigned)sccb_zugriffe);
  return -1;
}

// Sensorerkennung: Der Treiber schreibt vor dem Lesen der Kennung Register 0xFF = 0x01, die
// Bankwahl des OV2640. OV7670 und OV7725 haben dieses Register nicht. --wrap lenkt die Erkennung
// beider Sensoren hierher, sie liest nur die Kennung.
static int kennung = -2;  // zuletzt gelesene Kennung, -1 = Lesen gescheitert, -2 = nicht gefragt

static int erkennen(int adr, uint16_t pid_soll, sensor_id_t *id) {
  const uint32_t vorher = sccb_gescheitert;
  const uint8_t pid = SCCB_Read(adr, 0x0A);
  kennung = sccb_gescheitert == vorher ? pid : -1;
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

// Der Treiber legt seinen cam_task mit 2 KB Stack an (CONFIG_CAMERA_TASK_STACK_SIZE im
// vorkompilierten Arduino-Paket). Meldet er darin einen Fehler, etwa „FB-SIZE“ bei einem zu
// kurzen Bild, läuft der Stack über: „Stack canary watchpoint triggered (cam_task)“, Neustart
// (11.12.2026). --wrap lenkt das Anlegen aller Tasks hierher, nur cam_task bekommt mehr Stack.
static const uint32_t CAM_TASK_STACK = 6144;  // Byte

extern "C" BaseType_t __real_xTaskCreatePinnedToCore(TaskFunction_t f, const char *const name,
                                                     const uint32_t stack, void *const arg,
                                                     UBaseType_t prio, TaskHandle_t *const handle,
                                                     const BaseType_t kern);

extern "C" BaseType_t __wrap_xTaskCreatePinnedToCore(TaskFunction_t f, const char *const name,
                                                     const uint32_t stack, void *const arg,
                                                     UBaseType_t prio, TaskHandle_t *const handle,
                                                     const BaseType_t kern) {
  const bool cam = name && strcmp(name, "cam_task") == 0 && stack < CAM_TASK_STACK;
  return __real_xTaskCreatePinnedToCore(f, name, cam ? CAM_TASK_STACK : stack, arg, prio, handle, kern);
}

// ---------------------------------------------------------------- Kamera

static const char *fehler_name(esp_err_t f) {
  switch (f) {
    case ESP_OK: return "";
    case ESP_ERR_NOT_FOUND: return "0x105, kein Sensor am SCCB";
    case ESP_ERR_NOT_SUPPORTED: return "0x106, Sensor nicht unterstützt";
    case ESP_ERR_NO_MEM: return "0x101, kein Speicher";
    case ESP_ERR_CAMERA_NOT_DETECTED: return "0x20001, kein Sensor erkannt";
    case ESP_ERR_CAMERA_FAILED_TO_SET_FRAME_SIZE: return "0x20002, Bildgröße geht nicht";
    case ESP_ERR_CAMERA_FAILED_TO_SET_OUT_FORMAT: return "0x20003, Format geht nicht";
    case ESP_ERR_CAMERA_NOT_SUPPORTED: return "0x20004, Sensor nicht unterstützt";
    default: return esp_err_to_name(f);
  }
}

static int pll_faktor() {
  static const int PLL[] = {1, 4, 6, 8};
  return dblv < 0 ? 0 : PLL[(dblv >> 6) & 3];
}

// Nur OV7670: CLKRC so setzen, dass der Pixeltakt (bei 640 × 480) dem Sollwert entspricht.
// Bei 320 × 240 und 160 × 120 teilt der Sensor selbst weiter, die Bildrate bleibt gleich.
static bool pclk_gueltig(int khz) { return khz == 1250 || khz == 2500 || khz == 5000 || khz == 10000; }

// Wenig Licht (Vergleich am Steckbrett 11.12.2026): Der Treiber lässt die Verstärkung bis 128×
// laufen (COM9) und filtert kein Rauschen. Im Dunkeln wird das Bild grobkörnig (JPEG 119 KB statt
// sonst 30–60 KB), das JPEG im Stream macht Blöcke daraus. Besser: höchstens 8×, Nachtmodus (im
// Dunkeln sinkt die Bildrate bis auf ein Viertel, dafür länger belichtet) und Rauschfilter.
struct RegBits {
  uint8_t reg, maske, wert;
};
static const RegBits OV7670_WENIG_LICHT[] = {
    {0x14, 0x70, 0x20},  // COM9: Verstärkung höchstens 8×
    {0x3B, 0xE0, 0xC0},  // COM11: Nachtmodus, Bildrate bis 1/4
    {0x41, 0x10, 0x10},  // COM16: Schwelle des Rauschfilters automatisch
    {0x4C, 0xFF, 0x20},  // DNSTH: Schwelle des Rauschfilters
};

static void wenig_licht(sensor_t *s) {
  if (s->id.PID != OV7670_PID) return;
  for (const RegBits &r : OV7670_WENIG_LICHT) {
    const uint8_t alt = SCCB_Read(s->slv_addr, r.reg);
    SCCB_Write(s->slv_addr, r.reg, (alt & ~r.maske) | r.wert);
  }
}

static void pclk_setzen(sensor_t *s) {
  clkrc = dblv = -1;
  if (s->id.PID != OV7670_PID) return;
  dblv = SCCB_Read(s->slv_addr, REG_DBLV);
  // Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)), gemessen 11.12.2026: XCLK 10 MHz, PLL aus,
  // CLKRC 0 gibt PCLK 4,98 MHz und 6 Bilder/s bei 640 × 480. Teiler gerundet.
  int teiler = (einst.xclk_mhz * 1000 * pll_faktor() + einst.pclk_khz) / (2 * einst.pclk_khz);
  if (teiler < 1) teiler = 1;
  if (teiler > 64) teiler = 64;
  SCCB_Write(s->slv_addr, REG_CLKRC, (uint8_t)(teiler - 1));
  clkrc = SCCB_Read(s->slv_addr, REG_CLKRC);
}

static void kamera_starten() {
  camera_config_t c = {};
  c.pin_pwdn = PIN_PWDN;
  c.pin_reset = PIN_RESET;
  // XCLK erzeugt die Firmware selbst (LEDC, xclk_an), nicht der Treiber: Er läuft so schon vor
  // dem ersten SCCB-Zugriff und ist bei Fehlstart und Leitungstest derselbe. Mit pin_xclk = -1
  // fasst der Treiber den Pin nicht an.
  c.pin_xclk = -1;
  // SCCB über Wire (I2C 0), das auch die Zugriffe im Abschnitt „SCCB“ benutzt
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
  c.xclk_freq_hz = einst.xclk_mhz * 1000000;  // nie 16 MHz: das schaltet beim S3 den EDMA-Versuch ein
  c.pixel_format = (pixformat_t)FORMATE[einst.format].wert;
  c.frame_size = (framesize_t)GROESSEN[einst.groesse].wert;
  c.jpeg_quality = 12;  // nur für JPEG-Sensoren, der OV7670 kann kein JPEG
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  if (!psram) {  // ohne PSRAM passt nur das kleinste Bild in den internen Speicher
    c.frame_size = FRAMESIZE_QQVGA;
    c.fb_count = 1;
    c.fb_location = CAMERA_FB_IN_DRAM;
  }
  kennung = -2;
  sccb_still = true;
  sccb_vorlaeufe = sccb_wiederholt = sccb_gescheitert = sccb_zugriffe = 0;
  sccb_fehler[0] = 0;
  xclk_an(c.xclk_freq_hz);
  delay(50);  // Sensor mit Takt anlaufen lassen
  Wire.begin(PIN_SIOD, PIN_SIOC, 100000);  // läuft Wire schon, bleibt es so
  Wire.setTimeOut(20);                     // ein gestörter Zugriff soll nicht 1 s hängen
  init_fehler = esp_camera_init(&c);
  if (init_fehler != ESP_OK) return;
  kamera_ok = true;

  sensor_t *s = esp_camera_sensor_get();
  camera_sensor_info_t *info = esp_camera_sensor_get_info(&s->id);
  snprintf(sensor_text, sizeof sensor_text, "%s (PID 0x%02X, VER 0x%02X, MID 0x%02X%02X)",
           info ? info->name : "unbekannt", (unsigned)s->id.PID, (unsigned)s->id.VER,
           (unsigned)s->id.MIDH, (unsigned)s->id.MIDL);
  if (s->set_hmirror) s->set_hmirror(s, einst.spiegeln);
  if (s->set_vflip) s->set_vflip(s, einst.kopf);
  testbild = tauschen = false;
  awb = agc = aec = true;
  pclk_setzen(s);
  wenig_licht(s);
}

// Leitungstest mit Testbild (dann müssen alle Datenleitungen wechseln). Unter Sperre aufrufen.
static void leitungstest() {
  if (kamera_ok) {
    sensor_t *s = esp_camera_sensor_get();
    const bool mit = s->set_colorbar != nullptr;
    if (mit && !testbild) {
      s->set_colorbar(s, 1);
      delay(300);  // mindestens ein ganzes Bild abwarten (bei 5 MHz ca. 160 ms)
    }
    leitungen_messen(500, true);
    if (mit && !testbild) s->set_colorbar(s, 0);
    lt.mit_testbild = mit;
  } else {
    // Sensor ohne Einstellungen: er sendet nach dem Einschalten meist trotzdem Bilder
    xclk_an(einst.xclk_mhz * 1000000);
    delay(100);
    leitungen_messen(500, false);
    xclk_aus();
    lt.mit_testbild = false;
  }
}

// Kamera (neu) starten, danach Leitungstest oder Fehlersuche. Unter Sperre aufrufen.
static void kamera_einrichten() {
  if (kamera_ok) {
    esp_camera_deinit();
    kamera_ok = false;
  }
  sccb_funde[0] = 0;
  sensor_text[0] = 0;
  lt = Leitungstest();
  abgerufen = ohne_bild = falsche_laenge = 0;
  kamera_starten();
  if (kamera_ok) {
    leitungstest();
    return;
  }
  // Fehlstart: Der Treiber hat sich abgemeldet. Wire freigeben, dann sind die Pins frei.
  Wire.end();
  pullups_pruefen();
  xclk_an(einst.xclk_mhz * 1000000);
  delay(100);
  sccb_suchen();
  leitungen_messen(500, false);
  xclk_aus();
  lt.mit_testbild = false;
}

// Konsole „a“: Spannungen an D0–D3 (ADC1) bei laufendem Sensor, je kleinster,
// mittlerer und größter Wert aus 2000 Messungen. Der Sensor treibt D0–D3 zwischen seinem GND und
// seiner I/O-Spannung (2,8 oder 3,3 V): Ist der kleinste Wert deutlich über 0 oder der größte
// deutlich darunter, stimmt die Versorgung oder die Masse des Moduls nicht. Danach Neustart der Kamera.
static void spannungen_messen() {
  struct P { const char *name; int pin; };
  static const P L[] = {{"D0", PIN_D0}, {"D1", PIN_D1}, {"D2", PIN_D2}, {"D3", PIN_D3}};
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return;
  String t = "Spannungen in mV (kleinster / Mittel / größter):\n";
  for (const P &p : L) {
    if (digitalPinToAnalogChannel(p.pin) < 0) continue;
    analogSetPinAttenuation(p.pin, ADC_11db);
    int lo = 99999, hi = 0;
    long summe = 0;
    for (int i = 0; i < 2000; i++) {
      const int v = analogReadMilliVolts(p.pin);
      lo = min(lo, v);
      hi = max(hi, v);
      summe += v;
    }
    char z[64];
    snprintf(z, sizeof z, "  %-4s %4d / %4ld / %4d\n", p.name, lo, summe / 2000, hi);
    t += z;
  }
  // analogRead() übergibt den Pin an die RTC-Seite (ADC), zurück an die GPIO-Matrix
  for (const P &p : L)
    if (rtc_gpio_is_valid_gpio((gpio_num_t)p.pin)) rtc_gpio_deinit((gpio_num_t)p.pin);
  kamera_einrichten();  // Pins zurück an den Treiber
  xSemaphoreGive(sperre);
  Serial.print(t);
}

// Holt ein Bild und zählt mit. Unter Sperre aufrufen, danach esp_camera_fb_return().
static camera_fb_t *bild_holen() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) {
    ohne_bild++;
    return nullptr;
  }
  abgerufen++;
  breite = fb->width;
  hoehe = fb->height;
  const size_t bpp = fb->format == PIXFORMAT_GRAYSCALE ? 1 : 2;
  if (fb->len != fb->width * fb->height * bpp) falsche_laenge++;
  if (tauschen && bpp == 2) {  // Diagnose: Byte-Reihenfolge je Pixel tauschen
    uint16_t *p = (uint16_t *)fb->buf;
    for (size_t i = 0; i < fb->len / 2; i++) p[i] = __builtin_bswap16(p[i]);
  }
  return fb;
}

// frame2jpg() hat einen festen Puffer von 128 KB und schneidet ein verrauschtes VGA-Bild unten
// ab (11.12.2026). frame2jpg_cb() schreibt hierher, der Puffer liegt im PSRAM.
struct JpegPuffer {
  uint8_t *p;
  size_t len, max;
};
static size_t in_puffer(void *arg, size_t index, const void *data, size_t len) {
  JpegPuffer *b = (JpegPuffer *)arg;
  if (b->len + len > b->max) return 0;  // zu groß: abbrechen
  memcpy(b->p + b->len, data, len);
  b->len += len;
  return len;
}

// Konsole „b“: ein Bild über USB, ohne WLAN. JPEG in voller Größe (Qualität 90, wie das
// Standbild), Base64 zwischen „BILD JPEG Länge Breite Höhe Rohlänge Soll“ und „ENDE“.
// bild_usb.py speichert es als .jpg.
static void bild_senden() {
  static const char B64[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) {
    Serial.println("Kamera beschäftigt");
    return;
  }
  camera_fb_t *fb = kamera_ok ? bild_holen() : nullptr;
  if (fb) {  // das erste kann alt sein
    esp_camera_fb_return(fb);
    fb = bild_holen();
  }
  JpegPuffer jp = {fb ? (uint8_t *)ps_malloc(fb->len) : nullptr, 0, fb ? fb->len : 0};
  const bool ok = jp.p && frame2jpg_cb(fb, 90, in_puffer, &jp);
  uint8_t *jpg = jp.p;
  const size_t len = jp.len;
  size_t roh = 0, soll = 0;
  int w = 0, h = 0;
  if (fb) {
    w = fb->width;
    h = fb->height;
    roh = fb->len;
    soll = (size_t)w * h * (fb->format == PIXFORMAT_GRAYSCALE ? 1 : 2);
    esp_camera_fb_return(fb);
  }
  xSemaphoreGive(sperre);
  if (!ok) {
    Serial.printf("Kein Bild (%s)\n", fb ? "JPEG gescheitert" : "keins geliefert");
    free(jpg);
    return;
  }
  Serial.printf("BILD JPEG %u %d %d %u %u\n", (unsigned)len, w, h, (unsigned)roh, (unsigned)soll);
  char zeile[80];
  for (size_t i = 0; i < len; i += 57) {  // 57 Byte = 76 Zeichen je Zeile
    size_t k = 0;
    for (size_t j = i; j < i + 57 && j < len; j += 3) {
      const uint32_t v = (uint32_t)jpg[j] << 16 | (j + 1 < len ? jpg[j + 1] << 8 : 0) | (j + 2 < len ? jpg[j + 2] : 0);
      zeile[k++] = B64[v >> 18 & 63];
      zeile[k++] = B64[v >> 12 & 63];
      zeile[k++] = j + 1 < len ? B64[v >> 6 & 63] : '=';
      zeile[k++] = j + 2 < len ? B64[v & 63] : '=';
    }
    zeile[k] = 0;
    Serial.println(zeile);
  }
  Serial.println("ENDE");
  free(jpg);
}


// Zählt steigende Flanken an einem Pin mit dem Pulszähler (PCNT), Filter in APB-Takten (12,5 ns,
// 0 = aus). PCNT liest über die GPIO-Matrix nur mit, Richtung und Pulls des Pins bleiben (auch
// XCLK läuft als Ausgang weiter). Liefert Hz.
static float flanken_hz(int pin, uint32_t dauer_us, uint16_t filter) {
  pcnt_config_t k = {};
  k.pulse_gpio_num = PCNT_PIN_NOT_USED;  // Pin unten von Hand anschließen
  k.ctrl_gpio_num = PCNT_PIN_NOT_USED;
  k.lctrl_mode = PCNT_MODE_KEEP;
  k.hctrl_mode = PCNT_MODE_KEEP;
  k.pos_mode = PCNT_COUNT_INC;
  k.neg_mode = PCNT_COUNT_DIS;
  k.counter_h_lim = 32767;
  k.counter_l_lim = -32768;
  k.unit = PCNT_UNIT_0;
  k.channel = PCNT_CHANNEL_0;
  if (pcnt_unit_config(&k) != ESP_OK) return -1;
  PIN_INPUT_ENABLE(GPIO_PIN_MUX_REG[pin]);
  esp_rom_gpio_connect_in_signal(pin, PCNT_SIG_CH0_IN0_IDX, false);
  if (filter) {
    pcnt_set_filter_value(PCNT_UNIT_0, filter);
    pcnt_filter_enable(PCNT_UNIT_0);
  } else {
    pcnt_filter_disable(PCNT_UNIT_0);
  }
  pcnt_counter_pause(PCNT_UNIT_0);
  pcnt_counter_clear(PCNT_UNIT_0);
  int16_t vorher = 0, n = 0;
  int64_t summe = 0;
  const int64_t start = esp_timer_get_time();
  pcnt_counter_resume(PCNT_UNIT_0);
  int64_t jetzt = start;
  while (jetzt - start < dauer_us) {  // oft genug lesen, der Zähler springt bei 32767 auf 0
    if (dauer_us > 20000) delay(1);
    pcnt_get_counter_value(PCNT_UNIT_0, &n);
    jetzt = esp_timer_get_time();
    summe += n >= vorher ? n - vorher : n + 32767 - vorher;
    vorher = n;
  }
  pcnt_counter_pause(PCNT_UNIT_0);  // bleibt am Pin angeschlossen, liest nur mit
  return summe * 1e6f / (float)(jetzt - start);
}

// Konsole „m“: Frequenzen messen, je ohne und mit Filter (APB-Takte à 12,5 ns). Ein sauberes
// Signal zählt mit kurzem Filter gleich wie ohne; zählt es nur ohne Filter, sind es Störspitzen.
// Soll bei 640 × 480, RGB565, Pixeltakt 10 MHz: HREF ca. 6000 Hz, VSYNC ca. 12,5 Hz.
static void frequenzen_messen() {
  struct Messung { const char *name; int pin; uint32_t us; uint16_t filter[5]; float teiler; const char *einheit; };
  static const Messung M[] = {
      {"XCLK", PIN_XCLK, 500, {0, 1, 2, 3, 0}, 1e6f, "MHz"},  // Gegenprobe: sauberer Takt vom ESP
      {"PCLK", PIN_PCLK, 500, {0, 1, 2, 3, 0}, 1e6f, "MHz"},
      {"HREF", PIN_HREF, 100000, {0, 4, 8, 16, 40}, 1, "Hz"},
      {"VSYNC", PIN_VSYNC, 500000, {0, 4, 16, 40, 400}, 1, "Hz"},
  };
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return;
  String t;
  for (const Messung &m : M) {
    t += m.name;
    for (int i = 0; i < 5; i++) {
      if (i && !m.filter[i]) break;
      char z[48];
      snprintf(z, sizeof z, "  %u ns: %.*f", m.filter[i] * 25 / 2, m.teiler > 1 ? 3 : 1,
               flanken_hz(m.pin, m.us, m.filter[i]) / m.teiler);
      t += z;
    }
    t += String(" ") + m.einheit + "\n";
  }
  xSemaphoreGive(sperre);
  Serial.print(t);
}

// Konsole „g RR“ liest, „w RR WW“ schreibt ein Register des Sensors (hex)
static void register_befehl(char c) {
  char zeile[24] = "";
  Serial.readBytesUntil('\n', zeile, sizeof zeile - 1);
  unsigned reg = 0, wert = 0;
  const int n = sscanf(zeile, "%x %x", &reg, &wert);
  if (n < 1 || reg > 0xFF || (c == 'w' && (n < 2 || wert > 0xFF))) {
    Serial.println(c == 'w' ? "w RR WW (hex)" : "g RR (hex)");
    return;
  }
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return;
  sensor_t *s = kamera_ok ? esp_camera_sensor_get() : nullptr;
  const uint8_t adr = s ? s->slv_addr : OV7670_SCCB_ADDR;
  int e = 0;
  if (c == 'w') e = SCCB_Write(adr, reg, wert);
  const uint8_t v = SCCB_Read(adr, reg);
  xSemaphoreGive(sperre);
  Serial.printf("Register 0x%02X = 0x%02X%s\n", reg, v, e ? " (Schreiben gescheitert)" : "");
}

// Konsole „t“: Testbild (Farbbalken) an oder aus
static void testbild_umschalten() {
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return;
  sensor_t *s = kamera_ok ? esp_camera_sensor_get() : nullptr;
  if (s && s->set_colorbar) {
    testbild = !testbild;
    s->set_colorbar(s, testbild);
  }
  xSemaphoreGive(sperre);
  Serial.printf("Testbild %s\n", !s ? "geht nicht, Kamera aus" : testbild ? "an" : "aus");
}

// ---------------------------------------------------------------- Einstellungen

static void einstellungen_laden() {
  prefs.begin("kameratest", false);
  einst.format = prefs.getInt("format", 0);
  einst.groesse = prefs.getInt("groesse", 0);
  einst.xclk_mhz = prefs.getInt("xclk", XCLK_START_MHZ);
  einst.pclk_khz = prefs.getInt("pclk_khz", 5000);
  einst.spiegeln = prefs.getBool("spiegeln", false);
  einst.kopf = prefs.getBool("kopf", false);
  prefs.end();
  if (einst.format < 0 || einst.format >= N_FORMATE) einst.format = 0;
  if (einst.groesse < 0 || einst.groesse >= N_GROESSEN) einst.groesse = 0;
  if (einst.xclk_mhz != 10 && einst.xclk_mhz != 20) einst.xclk_mhz = XCLK_START_MHZ;
  if (!pclk_gueltig(einst.pclk_khz)) einst.pclk_khz = 5000;
}

static void einstellungen_speichern() {
  prefs.begin("kameratest", false);
  prefs.putInt("format", einst.format);
  prefs.putInt("groesse", einst.groesse);
  prefs.putInt("xclk", einst.xclk_mhz);
  prefs.putInt("pclk_khz", einst.pclk_khz);
  prefs.putBool("spiegeln", einst.spiegeln);
  prefs.putBool("kopf", einst.kopf);
  prefs.end();
}

// ---------------------------------------------------------------- Hinweise und Status

static String hinweis() {
  String h;
  char t[240];
  if (!kamera_ok) {
    switch (init_fehler) {
      case ESP_ERR_NOT_FOUND:
      case ESP_ERR_CAMERA_NOT_DETECTED:
        snprintf(t, sizeof t,
                 "Kein Sensor am SCCB. Prüfen: 3V3 und GND am Modul, SIOD an GPIO %d und SIOC an "
                 "GPIO %d (nicht vertauscht), XCLK an GPIO %d, RESET an 3V3, PWDN an GND.",
                 PIN_SIOD, PIN_SIOC, PIN_XCLK);
        h += t;
        break;
      case ESP_ERR_NOT_SUPPORTED:
      case ESP_ERR_CAMERA_NOT_SUPPORTED:
        h += "Ein Sensor antwortet, der Treiber kennt ihn aber nicht (SCCB-Suche unten).";
        if (kennung >= 0) {
          snprintf(t, sizeof t, " Die Erkennung las die Kennung 0x%02X (OV7670: 0x76, OV7725: 0x77).",
                   kennung);
          h += t;
        } else if (kennung == -1) {
          h += " Die Erkennung bekam keine Kennung: SCCB gestört? Kabel kurz halten, SIOD und SIOC "
               "nicht neben XCLK und PCLK führen.";
        }
        break;
      case ESP_ERR_CAMERA_FAILED_TO_SET_FRAME_SIZE:
      case ESP_ERR_CAMERA_FAILED_TO_SET_OUT_FORMAT:
        h += "Diese Bildgröße oder dieses Format kann der Sensor nicht. Andere Einstellung wählen.";
        break;
      case ESP_ERR_NO_MEM:
        h += "Zu wenig Speicher. Läuft das PSRAM (memory_type in platformio.ini)?";
        break;
      default:
        snprintf(t, sizeof t, "Kamera-Start fehlgeschlagen (%s). Board neu starten.",
                 fehler_name(init_fehler));
        h += t;
    }
    if (!pullup_siod || !pullup_sioc) h += "\nAn SIOD oder SIOC fehlt der Pull-up (4,7 kΩ von der Leitung zur 3V3-Schiene, nicht in Reihe).";
    return h;
  }
  if (lt.gelaufen) {
    String stehen;
    for (int i = 0; i < N_LEITUNGEN; i++)
      if (strcmp(zustand(LEITUNGEN[i].pin), "wechselt") != 0) {
        stehen += ' ';
        stehen += LEITUNGEN[i].name;
      }
    if (stehen.length()) {
      h += "Ohne Pegelwechsel:" + stehen;
      h += lt.mit_testbild ? ". Beim Test lief das Testbild, alle müssten wechseln: Kabel prüfen."
                           : ". Kabel prüfen.";
    }
  }
  if (abgerufen == 0 && ohne_bild > 0) {
    if (h.length()) h += '\n';
    h += "Der Sensor antwortet, liefert aber keine Bilder: PCLK, VSYNC und HREF prüfen, Pixeltakt senken.";
  }
  if (falsche_laenge > 0) {
    if (h.length()) h += '\n';
    h += "Bilder mit falscher Länge: Pixeltakt senken, Kabel kürzen, zweite GND-Leitung.";
  }
  if (!psram) {
    if (h.length()) h += '\n';
    h += "Kein PSRAM gefunden, deshalb nur 160 × 120. memory_type in platformio.ini prüfen.";
  }
  return h;
}

static String esc(const String &s) {
  String r;
  r.reserve(s.length() + 8);
  for (unsigned i = 0; i < s.length(); i++) {
    const char c = s[i];
    if (c == '"' || c == '\\') {
      r += '\\';
      r += c;
    } else if (c == '\n') {
      r += "\\n";
    } else if ((uint8_t)c >= 0x20) {
      r += c;
    }
  }
  return r;
}

static void feld(String &j, const char *k) {
  if (j.length() > 1 && j[j.length() - 1] != '{') j += ',';
  j += '"';
  j += k;
  j += "\":";
}
static void feld_text(String &j, const char *k, const String &v) {
  feld(j, k);
  j += '"';
  j += esc(v);
  j += '"';
}
static void feld_zahl(String &j, const char *k, long v) {
  feld(j, k);
  j += String(v);
}
static void feld_komma(String &j, const char *k, double v) {
  feld(j, k);
  j += String(v, 2);
}
static void feld_bool(String &j, const char *k, bool v) {
  feld(j, k);
  j += v ? "true" : "false";
}

static String pclk_text() {
  if (clkrc < 0) return "vom Treiber";
  const float mhz = (float)einst.xclk_mhz * pll_faktor() / (2 * ((clkrc & 0x3F) + 1));
  char t[64];
  snprintf(t, sizeof t, "%.2f MHz (PLL ×%d, CLKRC 0x%02X)", mhz, pll_faktor(), clkrc);
  return t;
}

static String status_json() {
  String j = "{";
  j.reserve(2000);
  feld_text(j, "board", PINS_NAME);
  feld_text(j, "wlan", ap_name);
  feld_zahl(j, "clients", WiFi.softAPgetStationNum());
  feld_bool(j, "kamera_ok", kamera_ok);
  feld_text(j, "sensor", sensor_text);
  feld_text(j, "fehler", fehler_name(init_fehler));
  feld_text(j, "hinweis", hinweis());
  feld_zahl(j, "format", einst.format);
  feld_zahl(j, "groesse", einst.groesse);
  feld_zahl(j, "xclk", einst.xclk_mhz);
  feld_zahl(j, "pclk", einst.pclk_khz);
  feld_text(j, "format_text", FORMATE[einst.format].text);
  char aufl[24];
  if (breite)
    snprintf(aufl, sizeof aufl, "%u × %u", (unsigned)breite, (unsigned)hoehe);
  else
    strlcpy(aufl, GROESSEN[einst.groesse].text, sizeof aufl);
  feld_text(j, "aufloesung", aufl);
  feld_text(j, "pclk_text", pclk_text());
  feld_bool(j, "testbild", testbild);
  feld_bool(j, "spiegeln", einst.spiegeln);
  feld_bool(j, "kopf", einst.kopf);
  feld_bool(j, "awb", awb);
  feld_bool(j, "agc", agc);
  feld_bool(j, "aec", aec);
  feld_bool(j, "tauschen", tauschen);
  feld_bool(j, "pullup_siod", pullup_siod);
  feld_bool(j, "pullup_sioc", pullup_sioc);
  feld_text(j, "sccb", sccb_funde);
  feld_zahl(j, "sccb_vorlaeufe", sccb_vorlaeufe);
  feld_zahl(j, "sccb_wiederholt", sccb_wiederholt);
  feld_zahl(j, "sccb_gescheitert", sccb_gescheitert);
  feld_text(j, "sccb_fehler", sccb_fehler);
  feld_zahl(j, "abgerufen", abgerufen);
  feld_komma(j, "bilder_s", bilder_s);
  feld_zahl(j, "ohne_bild", ohne_bild);
  feld_zahl(j, "falsche_laenge", falsche_laenge);
  feld_zahl(j, "psram_kb", ESP.getPsramSize() / 1024);
  feld_zahl(j, "psram_frei_kb", ESP.getFreePsram() / 1024);
  feld_zahl(j, "heap_frei_kb", ESP.getFreeHeap() / 1024);
  feld(j, "lt");
  j += '{';
  feld_bool(j, "gelaufen", lt.gelaufen);
  feld_bool(j, "testbild", lt.mit_testbild);
  const float s = lt.dauer_ms ? lt.dauer_ms / 1000.0f : 1;
  feld_komma(j, "vsync_hz", lt.vsync / s);
  feld_komma(j, "href_hz", lt.href / s);
  feld(j, "leitungen");
  j += '[';
  for (int i = 0; i < N_LEITUNGEN; i++) {
    if (i) j += ',';
    j += "[\"";
    j += LEITUNGEN[i].name;
    j += "\",";
    j += LEITUNGEN[i].pin;
    j += ",\"";
    j += lt.gelaufen ? zustand(LEITUNGEN[i].pin) : "";
    j += "\"]";
  }
  j += "]}}";
  return j;
}

static void bericht() {
  Serial.printf("\nChipRead Kameratest – %s\n", PINS_NAME);
  Serial.printf("PSRAM: %s, %u kB\n", psram ? "ja" : "nein", (unsigned)(ESP.getPsramSize() / 1024));
  Serial.printf("Pull-ups: SIOD %s, SIOC %s\n", pullup_siod ? "ja" : "nein", pullup_sioc ? "ja" : "nein");
  if (kamera_ok) {
    Serial.printf("Kamera: %s\n", sensor_text);
    Serial.printf("Bild: %s, %s, XCLK %d MHz, Pixeltakt %s\n", GROESSEN[einst.groesse].text,
                  FORMATE[einst.format].text, einst.xclk_mhz, pclk_text().c_str());
  } else {
    Serial.printf("Kamera: Start fehlgeschlagen (%s)\n", fehler_name(init_fehler));
  }
  Serial.printf("SCCB: %u Zugriffe, %u Vorläufe, %u wiederholt, %u gescheitert\n", (unsigned)sccb_zugriffe,
                (unsigned)sccb_vorlaeufe, (unsigned)sccb_wiederholt, (unsigned)sccb_gescheitert);
  if (sccb_fehler[0]) Serial.printf("SCCB zuletzt gescheitert: %s\n", sccb_fehler);
  if (sccb_funde[0]) Serial.printf("SCCB-Suche: %s\n", sccb_funde);
  if (lt.gelaufen) {
    const float s = lt.dauer_ms / 1000.0f;
    Serial.printf("Leitungstest %s Testbild: VSYNC %.1f Hz, HREF %.0f Hz\n",
                  lt.mit_testbild ? "mit" : "ohne", lt.vsync / s, lt.href / s);
    for (int i = 0; i < N_LEITUNGEN; i++)
      Serial.printf("  %-5s GPIO %2d  %s\n", LEITUNGEN[i].name, LEITUNGEN[i].pin, zustand(LEITUNGEN[i].pin));
  }
  const String h = hinweis();
  if (h.length()) Serial.printf("Hinweis: %s\n", h.c_str());
  Serial.printf("WLAN: %s, im Browser http://%s\n", ap_name, WiFi.softAPIP().toString().c_str());
  Serial.println("Konsole: s = Bericht, l = Leitungstest, m = Frequenzen, a = Spannungen, t = Testbild an/aus,");
  Serial.println("         b = Bild über USB,");
  Serial.println("         g RR = Register lesen, w RR WW = schreiben (hex), r = Neustart");
}

// ---------------------------------------------------------------- Webserver

#define GRENZE "chipreadbild"
static const char *STREAM_TYP = "multipart/x-mixed-replace;boundary=" GRENZE;
static const char *STREAM_TRENNER = "\r\n--" GRENZE "\r\n";
static const char *STREAM_KOPF = "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

static esp_err_t json_senden(httpd_req_t *req, const String &j) {
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  return httpd_resp_send(req, j.c_str(), j.length());
}

static esp_err_t nicht_bereit(httpd_req_t *req, const char *text) {
  httpd_resp_set_status(req, "503 Service Unavailable");
  httpd_resp_set_type(req, "text/plain; charset=utf-8");
  return httpd_resp_sendstr(req, text);
}

static bool param(httpd_req_t *req, const char *name, char *wert, size_t n) {
  char q[128];
  if (httpd_req_get_url_query_str(req, q, sizeof q) != ESP_OK) return false;
  return httpd_query_key_value(q, name, wert, n) == ESP_OK;
}

static int param_zahl(httpd_req_t *req, const char *name, int vorgabe) {
  char w[16];
  return param(req, name, w, sizeof w) ? atoi(w) : vorgabe;
}

static esp_err_t seite_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html; charset=utf-8");
  return httpd_resp_send(req, SEITE, HTTPD_RESP_USE_STRLEN);
}

static esp_err_t status_handler(httpd_req_t *req) { return json_senden(req, status_json()); }

static esp_err_t regler_handler(httpd_req_t *req) {
  char name[16] = "";
  param(req, "name", name, sizeof name);
  const int wert = param_zahl(req, "wert", 0) ? 1 : 0;
  if (!strcmp(name, "tauschen")) {
    tauschen = wert;
    return json_senden(req, status_json());
  }
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) == pdTRUE) {
    if (kamera_ok) {
      sensor_t *s = esp_camera_sensor_get();
      struct Regler {
        const char *name;
        int (*f)(sensor_t *, int);
        bool *ziel;
      };
      const Regler regler[] = {
          {"testbild", s->set_colorbar, &testbild},  {"spiegeln", s->set_hmirror, &einst.spiegeln},
          {"kopf", s->set_vflip, &einst.kopf},        {"awb", s->set_whitebal, &awb},
          {"agc", s->set_gain_ctrl, &agc},            {"aec", s->set_exposure_ctrl, &aec},
      };
      int (*f)(sensor_t *, int) = nullptr;  // fehlt beim Sensor, bleibt nullptr
      bool *ziel = nullptr;
      for (const Regler &r : regler)
        if (!strcmp(name, r.name)) {
          f = r.f;
          ziel = r.ziel;
        }
      if (f && f(s, wert) == 0) {
        *ziel = wert;
        if (ziel == &einst.spiegeln || ziel == &einst.kopf) einstellungen_speichern();
      }
    }
    xSemaphoreGive(sperre);
  }
  return json_senden(req, status_json());
}

static esp_err_t einstellen_handler(httpd_req_t *req) {
  Einstellungen neu = einst;
  neu.format = param_zahl(req, "format", einst.format);
  neu.groesse = param_zahl(req, "groesse", einst.groesse);
  neu.xclk_mhz = param_zahl(req, "xclk", einst.xclk_mhz);
  neu.pclk_khz = param_zahl(req, "pclk", einst.pclk_khz);
  if (neu.format < 0 || neu.format >= N_FORMATE || neu.groesse < 0 || neu.groesse >= N_GROESSEN ||
      (neu.xclk_mhz != 10 && neu.xclk_mhz != 20) ||
      !pclk_gueltig(neu.pclk_khz)) {
    httpd_resp_set_status(req, "400 Bad Request");
    return httpd_resp_sendstr(req, "ungültige Einstellung");
  }
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(10000)) == pdTRUE) {
    einst = neu;
    einstellungen_speichern();
    kamera_einrichten();
    xSemaphoreGive(sperre);
    bericht();
  }
  return json_senden(req, status_json());
}

static esp_err_t leitungen_handler(httpd_req_t *req) {
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) == pdTRUE) {
    leitungstest();
    xSemaphoreGive(sperre);
  }
  return json_senden(req, status_json());
}

static esp_err_t neustart_handler(httpd_req_t *req) {
  json_senden(req, "{\"neustart\":true}");
  delay(300);
  ESP.restart();
  return ESP_OK;
}

// Standbild als JPEG (Qualität 90), beim Umwandeln stückweise gesendet: keine Größengrenze.
struct JpegZiel {
  httpd_req_t *req;
};
static size_t jpeg_senden(void *arg, size_t index, const void *data, size_t len) {
  JpegZiel *z = (JpegZiel *)arg;
  return httpd_resp_send_chunk(z->req, (const char *)data, len) == ESP_OK ? len : 0;
}

static esp_err_t bild_jpg_handler(httpd_req_t *req) {
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return nicht_bereit(req, "Kamera beschäftigt");
  camera_fb_t *fb = kamera_ok ? bild_holen() : nullptr;
  if (!fb) {
    xSemaphoreGive(sperre);
    return nicht_bereit(req, kamera_ok ? "Kein Bild vom Sensor" : "Kamera nicht bereit");
  }
  httpd_resp_set_type(req, "image/jpeg");
  httpd_resp_set_hdr(req, "Content-Disposition", "inline; filename=kameratest.jpg");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  JpegZiel z = {req};
  const bool ok = frame2jpg_cb(fb, 90, jpeg_senden, &z);
  esp_camera_fb_return(fb);
  xSemaphoreGive(sperre);
  if (!ok) return ESP_FAIL;
  return httpd_resp_send_chunk(req, nullptr, 0);
}

static inline uint8_t begrenzen(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

// Eine Bildzeile als BGR (BMP-Reihenfolge). RGB565 wie im Treiber: erstes Byte RRRRRGGG.
static void zeile_umwandeln(const camera_fb_t *fb, uint32_t y, uint8_t *bgr) {
  const uint32_t w = fb->width;
  if (fb->format == PIXFORMAT_GRAYSCALE) {
    const uint8_t *p = fb->buf + y * w;
    for (uint32_t x = 0; x < w; x++, bgr += 3) bgr[0] = bgr[1] = bgr[2] = p[x];
  } else if (fb->format == PIXFORMAT_YUV422) {
    const uint8_t *p = fb->buf + y * w * 2;
    for (uint32_t x = 0; x < w; x += 2, p += 4) {  // Y0 U Y1 V
      const int u = p[1] - 128, v = p[3] - 128;
      for (int k = 0; k < 2; k++, bgr += 3) {
        const int yy = p[k * 2];
        bgr[0] = begrenzen(yy + ((454 * u) >> 8));
        bgr[1] = begrenzen(yy - ((88 * u + 183 * v) >> 8));
        bgr[2] = begrenzen(yy + ((359 * v) >> 8));
      }
    }
  } else {
    const uint8_t *p = fb->buf + y * w * 2;
    for (uint32_t x = 0; x < w; x++, p += 2, bgr += 3) {
      const uint8_t hb = p[0], lb = p[1];
      bgr[0] = (lb & 0x1F) << 3;
      bgr[1] = ((hb & 0x07) << 5) | ((lb & 0xE0) >> 3);
      bgr[2] = hb & 0xF8;
    }
  }
}

static void le32(uint8_t *p, uint32_t v) {
  p[0] = v;
  p[1] = v >> 8;
  p[2] = v >> 16;
  p[3] = v >> 24;
}

// Standbild als BMP (verlustfrei), zeilenweise umgewandelt: braucht kein zweites Bild im Speicher.
static esp_err_t bild_bmp_handler(httpd_req_t *req) {
  static uint8_t puffer[8 * 640 * 3];
  if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) != pdTRUE) return nicht_bereit(req, "Kamera beschäftigt");
  camera_fb_t *fb = kamera_ok ? bild_holen() : nullptr;
  if (!fb || fb->width > 640) {
    if (fb) esp_camera_fb_return(fb);
    xSemaphoreGive(sperre);
    return nicht_bereit(req, kamera_ok ? "Kein Bild vom Sensor" : "Kamera nicht bereit");
  }
  const uint32_t w = fb->width, h = fb->height, zeile = w * 3;  // 160, 320, 640: durch 4 teilbar
  uint8_t kopf[54] = {'B', 'M'};
  le32(kopf + 2, 54 + zeile * h);
  le32(kopf + 10, 54);
  le32(kopf + 14, 40);
  le32(kopf + 18, w);
  le32(kopf + 22, h);
  kopf[26] = 1;
  kopf[28] = 24;
  le32(kopf + 34, zeile * h);
  le32(kopf + 38, 2835);
  le32(kopf + 42, 2835);
  httpd_resp_set_type(req, "image/bmp");
  httpd_resp_set_hdr(req, "Content-Disposition", "inline; filename=kameratest.bmp");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  esp_err_t r = httpd_resp_send_chunk(req, (const char *)kopf, sizeof kopf);
  const uint32_t je_block = sizeof puffer / zeile;
  int32_t y = h - 1;  // BMP beginnt mit der untersten Zeile
  while (r == ESP_OK && y >= 0) {
    uint32_t n = 0;
    for (; n < je_block && y >= 0; n++, y--) zeile_umwandeln(fb, y, puffer + n * zeile);
    r = httpd_resp_send_chunk(req, (const char *)puffer, n * zeile);
  }
  esp_camera_fb_return(fb);
  xSemaphoreGive(sperre);
  if (r != ESP_OK) return r;
  return httpd_resp_send_chunk(req, nullptr, 0);
}

// Livebild als MJPEG. Der OV7670 liefert kein JPEG, jedes Bild wird hier umgewandelt
// (Qualität 60), das begrenzt die Bildrate im Browser auf wenige Bilder pro Sekunde.
static esp_err_t stream_handler(httpd_req_t *req) {
  if (!kamera_ok) return nicht_bereit(req, "Kamera nicht bereit");
  httpd_resp_set_type(req, STREAM_TYP);
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  char kopf[80];
  int fehlversuche = 0;
  while (true) {
    uint8_t *jpg = nullptr;
    size_t len = 0;
    bool ok = false;
    if (xSemaphoreTake(sperre, pdMS_TO_TICKS(10000)) == pdTRUE) {
      const bool laeuft = kamera_ok;
      if (laeuft) {
        camera_fb_t *fb = bild_holen();
        if (fb) {
          ok = frame2jpg(fb, 60, &jpg, &len);
          esp_camera_fb_return(fb);
        }
      }
      xSemaphoreGive(sperre);
      if (!laeuft) return ESP_FAIL;
    }
    if (!ok) {
      free(jpg);
      if (++fehlversuche >= 3) return ESP_FAIL;
      continue;
    }
    fehlversuche = 0;
    esp_err_t r = httpd_resp_send_chunk(req, STREAM_TRENNER, strlen(STREAM_TRENNER));
    if (r == ESP_OK) {
      const int n = snprintf(kopf, sizeof kopf, STREAM_KOPF, (unsigned)len);
      r = httpd_resp_send_chunk(req, kopf, n);
    }
    if (r == ESP_OK) r = httpd_resp_send_chunk(req, (const char *)jpg, len);
    free(jpg);
    if (r != ESP_OK) return ESP_OK;  // Browser hat die Verbindung geschlossen
  }
}

static void registrieren(httpd_handle_t h, const char *uri, esp_err_t (*f)(httpd_req_t *)) {
  httpd_uri_t u = {};
  u.uri = uri;
  u.method = HTTP_GET;
  u.handler = f;
  httpd_register_uri_handler(h, &u);
}

static void server_starten() {
  httpd_handle_t web = nullptr, stream = nullptr;
  httpd_config_t k = HTTPD_DEFAULT_CONFIG();
  k.stack_size = 8192;  // der JPEG-Kodierer braucht Stack
  k.lru_purge_enable = true;
  k.max_open_sockets = 5;
  k.server_port = 80;
  k.ctrl_port = 32768;
  if (httpd_start(&web, &k) == ESP_OK) {
    registrieren(web, "/", seite_handler);
    registrieren(web, "/status", status_handler);
    registrieren(web, "/regler", regler_handler);
    registrieren(web, "/einstellen", einstellen_handler);
    registrieren(web, "/leitungen", leitungen_handler);
    registrieren(web, "/neustart", neustart_handler);
    registrieren(web, "/bild.jpg", bild_jpg_handler);
    registrieren(web, "/bild.bmp", bild_bmp_handler);
  } else {
    Serial.println("Webserver auf Port 80 startet nicht");
  }
  k.server_port = 81;
  k.ctrl_port = 32769;
  k.max_open_sockets = 3;
  if (httpd_start(&stream, &k) == ESP_OK)
    registrieren(stream, "/stream", stream_handler);
  else
    Serial.println("Stream-Server auf Port 81 startet nicht");
}

static void wlan_starten() {
  WiFi.mode(WIFI_AP);
  uint8_t mac[6];
  WiFi.softAPmacAddress(mac);
  snprintf(ap_name, sizeof ap_name, "%s-%02X%02X", AP_SSID, mac[4], mac[5]);
  if (!WiFi.softAP(ap_name, AP_PASSWORT, 6, 0, 2)) Serial.println("WLAN startet nicht");
}

static void led(uint8_t r, uint8_t g, uint8_t b) {
#if PIN_LED_RGB >= 0
  neopixelWrite(PIN_LED_RGB, r, g, b);
#endif
}

// ---------------------------------------------------------------- Ablauf

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  while (!Serial && millis() < 3000) delay(10);  // USB-CDC: kurz auf den Monitor warten
#endif
  delay(300);
  led(16, 8, 0);  // gelb: startet
  sperre = xSemaphoreCreateMutex();
  einstellungen_laden();
  psram = psramFound();

#if PIN_KAMERA_EIN >= 0
  pinMode(PIN_KAMERA_EIN, OUTPUT);
  digitalWrite(PIN_KAMERA_EIN, HIGH);  // Kameraschiene ein, Pull-ups hängen daran
  delay(100);
#endif
  pullups_pruefen();
  xSemaphoreTake(sperre, portMAX_DELAY);
  kamera_einrichten();
  xSemaphoreGive(sperre);

  wlan_starten();
  server_starten();
  bericht();
}

void loop() {
  static uint32_t zuletzt = 0, vorher = 0, blink = 0;
  const uint32_t jetzt = millis();

  if (jetzt - zuletzt >= 5000) {
    bilder_s = (abgerufen - vorher) * 1000.0f / (jetzt - zuletzt);
    vorher = abgerufen;
    zuletzt = jetzt;
    Serial.printf("[%lu s] %s, abgerufen %u (%.1f/s), ohne Bild %u, falsche Länge %u, verbunden %d\n",
                  (unsigned long)(jetzt / 1000), kamera_ok ? "Kamera läuft" : "Kamera aus",
                  (unsigned)abgerufen, bilder_s, (unsigned)ohne_bild, (unsigned)falsche_laenge,
                  WiFi.softAPgetStationNum());
  }

  // LED: blau = Kamera läuft, blinkt rot = Kamera nicht bereit
  if (jetzt - blink >= 250) {
    blink = jetzt;
    static bool an = false;
    an = !an;
    if (kamera_ok)
      led(0, 0, 12);
    else
      led(an ? 32 : 0, 0, 0);
  }

  while (Serial.available()) {
    const char c = Serial.read();
    if (c == 's') {
      bericht();
    } else if (c == 'l') {
      if (xSemaphoreTake(sperre, pdMS_TO_TICKS(5000)) == pdTRUE) {
        leitungstest();
        xSemaphoreGive(sperre);
      }
      bericht();
    } else if (c == 't') {
      testbild_umschalten();
    } else if (c == 'm') {
      frequenzen_messen();
    } else if (c == 'a') {
      spannungen_messen();
    } else if (c == 'g' || c == 'w') {
      register_befehl(c);
    } else if (c == 'b') {
      bild_senden();
    } else if (c == 'r') {
      ESP.restart();
    }
  }
  delay(20);
}
