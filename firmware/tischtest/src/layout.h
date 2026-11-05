// layout.h – Bildschirmaufbau, unabhängig von der Display-Hardware
#pragma once

#include <stdint.h>

#include "zustand.h"

class GFXcanvas1;

// OLED 128 x 64: Statuszeile oben (bei zweifarbigen OLEDs gelb), darunter
// Land und Nummer in 3 + 6 + 6 Ziffern.
void layoutKlein(GFXcanvas1& c, const Zustand& z, uint32_t jetzt_ms);

// TFT 240 x 135: Status, Land, Nummer in einer Zeile, darunter frühere Nummern.
void layoutGross(GFXcanvas1& c, const Zustand& z, uint32_t jetzt_ms);
