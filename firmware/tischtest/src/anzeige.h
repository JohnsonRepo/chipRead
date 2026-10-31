// anzeige.h – OLED (128 x 64) oder TFT (240 x 135), beim Start erkannt
#pragma once

#include <stdint.h>

#include "zustand.h"

class GFXcanvas1;

class Anzeige {
 public:
  enum class Typ : uint8_t { Oled, Tft };

  // Sucht ein OLED an den Kandidaten-Pins, sonst TFT. Gibt das Ergebnis per Serial aus.
  void begin();
  void zeichne(const Zustand& z, uint32_t jetzt_ms);
  Typ typ() const { return typ_; }

 private:
  bool oledSuchen();
  void tftStarten();
  void uebertragen(const Zustand& z);

  Typ typ_ = Typ::Oled;
  GFXcanvas1* leinwand_ = nullptr;
};
