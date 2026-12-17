#pragma once

// Chipleser. Jetzt: fertiges Lesemodul WL-134 / ZC-134 / FK-134H an der UART (9600 Baud, 30-Byte-
// Paket, Parser aus firmware/tischtest/lib/fdxb). Auf der Steuerplatine kommt später der EM4095
// dazu (DEMOD_OUT an demselben Pin, Auswertung im ESP32). Dann ändert sich nur leser.cpp, der Rest
// der Firmware, der Server und die Web-App bleiben.

#include <fdxb.h>
#include <stdint.h>

namespace leser {

extern const char *const NAME;

struct Zustand {
  uint32_t bytes;              // seit dem Start empfangen
  uint32_t lesungen;           // gültige Nummern
  uint32_t pruefsummenfehler;
  uint32_t letztes_byte_ms;    // millis(), nur gültig bei bytes > 0
  bool ruhe;                   // Leitung High (Ruhepegel der UART)
};

void starten();
// Empfangene Bytes auswerten. true: Eine gültige Nummer steht in *n. Oft aufrufen, bis false kommt.
bool gelesen(fdxb::Nummer *n);
Zustand zustand();
void roh(bool an);  // empfangene Bytes als Hex auf die Konsole, zur Fehlersuche
bool roh();

}  // namespace leser
