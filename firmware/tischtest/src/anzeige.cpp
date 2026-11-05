#include "anzeige.h"

#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_ST7789.h>
#include <Arduino.h>
#include <SPI.h>
#include <Wire.h>

#include "config.h"
#include "layout.h"

// Gezeichnet wird immer in eine 1-Bit-Leinwand (layout.cpp), die dann komplett
// aufs Display geht. Das flackert nicht und hält die Layouts frei von
// Display-Details.

namespace {

Adafruit_SSD1306 oled(128, 64, &Wire, -1);
Adafruit_ST7789 tft(&SPI, TFT_CS, TFT_DC, TFT_RST);

const uint8_t OLED_ADRESSEN[] = {0x3C, 0x3D};

}  // namespace

void Anzeige::begin() {
  if (oledSuchen()) {
    typ_ = Typ::Oled;
    leinwand_ = new GFXcanvas1(128, 64);
  } else {
    tftStarten();
    typ_ = Typ::Tft;
    leinwand_ = new GFXcanvas1(240, 135);
  }
  leinwand_->cp437(true);
  leinwand_->setTextWrap(false);
}

bool Anzeige::oledSuchen() {
  for (const OledPins& p : OLED_KANDIDATEN) {
    if (p.rst >= 0) {
      pinMode(p.rst, OUTPUT);
      digitalWrite(p.rst, LOW);
      delay(10);
      digitalWrite(p.rst, HIGH);
      delay(10);
    }
    Wire.begin(p.sda, p.scl, 400000);
    for (uint8_t adresse : OLED_ADRESSEN) {
      Wire.beginTransmission(adresse);
      if (Wire.endTransmission() == 0 && oled.begin(SSD1306_SWITCHCAPVCC, adresse, false, false)) {
        oled.setRotation(OLED_DREHUNG);
        Serial.printf("Display: OLED SSD1306 an SDA %d, SCL %d, Adresse 0x%02X\n", p.sda, p.scl,
                      adresse);
        return true;
      }
    }
    Wire.end();
  }
  Serial.println("Display: kein OLED gefunden, nehme das 1,14\"-TFT (ST7789) an");
  return false;
}

void Anzeige::tftStarten() {
  pinMode(TFT_BL, OUTPUT);
  digitalWrite(TFT_BL, HIGH);
  SPI.begin(TFT_SCLK, -1, TFT_MOSI, TFT_CS);
  tft.init(135, 240);
  tft.setRotation(TFT_DREHUNG);
  tft.fillScreen(ST77XX_BLACK);
}

void Anzeige::zeichne(const Zustand& z, uint32_t jetzt_ms) {
  if (!leinwand_) return;
  leinwand_->fillScreen(0);
  leinwand_->setTextColor(1);
  if (typ_ == Typ::Oled)
    layoutKlein(*leinwand_, z, jetzt_ms);
  else
    layoutGross(*leinwand_, z, jetzt_ms);
  uebertragen(z);
}

void Anzeige::uebertragen(const Zustand& z) {
  GFXcanvas1& c = *leinwand_;
  if (typ_ == Typ::Oled) {
    oled.clearDisplay();
    oled.drawBitmap(0, 0, c.getBuffer(), c.width(), c.height(), SSD1306_WHITE);
    oled.display();
    return;
  }
  // TFT: Farbe je Bildzeile, Status grün beim Lesen, sonst grau
  static uint16_t zeile[240];
  const uint16_t farbe_status = z.lesen ? ST77XX_GREEN : 0x8410;
  tft.startWrite();
  tft.setAddrWindow(0, 0, c.width(), c.height());
  for (int16_t y = 0; y < c.height(); y++) {
    uint16_t farbe = y < 23 ? farbe_status : (y < 88 ? ST77XX_WHITE : 0xBDF7);
    for (int16_t x = 0; x < c.width(); x++) zeile[x] = c.getPixel(x, y) ? farbe : ST77XX_BLACK;
    tft.writePixels(zeile, c.width());
  }
  tft.endWrite();
}
