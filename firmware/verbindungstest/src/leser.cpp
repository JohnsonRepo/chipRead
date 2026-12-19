// Chipleser über die UART, siehe leser.h

#include "leser.h"

#include <Arduino.h>

#include "pins_leser.h"

namespace leser {

const char *const NAME = "WL-134";

static const uint32_t BAUD = 9600;
static const size_t PUFFER = 1024;  // reicht bei 9600 Baud gut 1 s, so lange kann ein Bild dauern

static HardwareSerial &uart = Serial1;
static fdxb::Parser parser;
static Zustand z = {};
static bool roh_an = false;

void starten() {
#if PIN_LESER_EIN >= 0
  digitalWrite(PIN_LESER_EIN, LOW);  // EM4095 aus, sonst stören sich zwei Leser
  pinMode(PIN_LESER_EIN, OUTPUT);
#endif
  uart.setRxBufferSize(PUFFER);
  uart.begin(BAUD, SERIAL_8N1, PIN_LESER_RX, -1);
}

bool gelesen(fdxb::Nummer *n) {
  while (uart.available()) {
    const uint8_t b = (uint8_t)uart.read();
    // Lange Pause: ein neues Paket, Reste davor vergessen
    if (z.bytes && millis() - z.letztes_byte_ms > 2000) parser.zuruecksetzen();
    z.bytes++;
    z.letztes_byte_ms = millis();
    if (roh_an) Serial.printf("%02X%s", b, b == 0x03 || b == 0x07 || b == '\n' ? "\r\n" : " ");
    const fdxb::Ergebnis e = parser.verarbeite(b);
    if (e == fdxb::Ergebnis::Nummer) {
      z.lesungen++;
      *n = parser.nummer();
      return true;
    }
    if (e == fdxb::Ergebnis::Pruefsummenfehler) z.pruefsummenfehler++;
  }
  return false;
}

Zustand zustand() {
  Zustand k = z;
  k.ruhe = digitalRead(PIN_LESER_RX) == HIGH;
  return k;
}

void roh(bool an) { roh_an = an; }
bool roh() { return roh_an; }

}  // namespace leser
