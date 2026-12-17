#pragma once

// Kamera (OV7670 bzw. OV7725 ohne FIFO) mit JPEG im ESP32. Übernommen aus firmware/livetest,
// Gründe und Messungen im Kameratest (firmware/kameratest/src/main.cpp, docs/15).

#include <stddef.h>
#include <stdint.h>

namespace kamera {

// Startet die Kamera in der Größe (VGA 640 × 480 oder QVGA 320 × 240). Läuft sie schon in dieser
// Größe, passiert nichts. false: kein Sensor gefunden (Text in sensor()).
bool starten(bool vga);
bool bereit();
// Kamera anhalten, bis zum nächsten starten(). Vor einem Update: Ihr DMA soll nicht laufen, während der Flash
// gelöscht und beschrieben wird.
void anhalten();
bool vga();
const char *sensor();       // z. B. „OV7670 (PID 0x76)“ oder die Fehlermeldung
const char *sensor_kurz();  // z. B. „OV7670“, für die Statuszeile

// Testbild des Sensors. Es entsteht digital im Sensor, ohne Bildaufnahme: Fehler darin kommen aus
// der Übertragung (Kabel, Takt, DMA), Rauschen im echten Bild dagegen aus dem Sensor.
// BALKEN: 8 Farbbalken. Darin führen D5–D7, D3–D4 und D0–D2 je denselben Pegel, eine vertauschte
// oder lose Leitung innerhalb dieser Gruppen fällt nicht auf (14.12.2026).
// VERLAUF: Farbbalken mit Verlauf ins Grau (OV7670, SCALING_XSC/YSC Bit 7 = Testmuster 11), alle
// Leitungen wechseln. Bleibt bei einem Neustart der Kamera (Größe ändern) erhalten.
enum class Muster { AUS, BALKEN, VERLAUF };
bool testbild_setzen(Muster m);  // false: Sensor kann es nicht
Muster testbild();

// Prüft ein Bild auf Übertragungsfehler: Wie oft wechselt jede Datenleitung zwischen zwei
// übereinanderliegenden Pixeln (je Byte des RGB565-Pixels, in %), und wie viele Pixel springen
// gegenüber dem darüber (in %). In einem Testbild sind die Spalten glatt: Eine Leitung, die
// deutlich öfter wechselt als die anderen, hat einen Wackelkontakt oder fängt Störungen ein.
struct Pruefung {
  float wechsel[8][2];  // [Leitung D0–D7][Byte 1 (R und G oben), Byte 2 (G unten und B)]
  float spruenge;
  int breite, hoehe;
};
bool leitungen_pruefen(Pruefung *p);

// Ein Bild holen und als JPEG umwandeln. Der Puffer gehört der Kamera und gilt bis zum nächsten Bild.
// ab_us > 0: nur ein Bild nehmen, dessen Aufnahme danach begann (µs seit dem Start, esp_timer_get_time,
// dieselbe Uhr wie fb->timestamp im Kameratreiber). Ältere Bilder werden verworfen und in *verworfen
// gezählt, höchstens 3 s lang.
bool jpeg(const uint8_t **daten, size_t *len, uint32_t *holen_ms, uint32_t *umwandeln_ms, int64_t ab_us = 0,
          int *verworfen = nullptr);

}  // namespace kamera
