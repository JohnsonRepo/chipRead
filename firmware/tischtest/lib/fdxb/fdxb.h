// fdxb.h – Auswertung der UART-Ausgabe von 134,2-kHz-FDX-B-Lesemodulen
//
// Der Parser bekommt den Bytestrom des Moduls Byte für Byte und erkennt zwei
// Formate:
//
//  1. WL-134-Paket, 30 Byte (Aufbau nach der Bibliothek Makuna/Rfid134):
//       0       0x02
//       1–10    Kennnummer, 10 ASCII-Hexziffern, niederwertigste zuerst
//       11–14   Ländercode, 4 ASCII-Hexziffern, niederwertigste zuerst
//       15      Daten-Flag '0'/'1'
//       16      Tier-Flag '0'/'1'
//       17–26   reserviert, ASCII-Hex
//       27      XOR über Byte 1–26 (binär)
//       28      invertierte Prüfsumme
//       29      0x03 oder 0x07
//  2. Textzeile mit genau 15 Ziffern (Trennzeichen " _-.:" erlaubt), Ende CR
//     oder LF. So geben manche Module die Nummer direkt aus.
//
// Alles andere ignoriert der Parser. Die Rohbytes zeigt main.cpp zur Diagnose.
// Reine C++-Datei ohne Arduino-Abhängigkeit, damit sie nativ testbar ist.

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace fdxb {

constexpr size_t PAKET_LAENGE = 30;
constexpr uint64_t ID_MAX = 274877906943ULL;   // 38 Bit nach ISO 11784
constexpr uint16_t LAND_MAX = 999;

struct Nummer {
  uint16_t land = 0;         // ISO 3166 numerisch, 900–998 Hersteller, 999 Test
  uint64_t id = 0;           // nationale Kennnummer, 12 Stellen
  bool tier = false;         // Tier-Flag (nur im WL-134-Format)
  bool zusatzdaten = false;  // Daten-Flag (nur im WL-134-Format)
  char text[16] = {0};       // 15 Ziffern, wie auf dem Etikett gedruckt
};

enum class Ergebnis : uint8_t {
  Nichts,
  Nummer,             // gültige Nummer, steht in nummer()
  Pruefsummenfehler,  // WL-134-Paket erkannt, Prüfsumme falsch
};

class Parser {
 public:
  Ergebnis verarbeite(uint8_t b);
  const Nummer& nummer() const { return nummer_; }
  void zuruecksetzen();

 private:
  Ergebnis pruefePaket();
  bool pruefeZeile();

  uint8_t fenster_[PAKET_LAENGE] = {0};  // die letzten 30 Byte
  size_t gefuellt_ = 0;
  char zeile_[40] = {0};
  size_t zeilen_laenge_ = 0;
  bool zeile_ungueltig_ = false;
  Nummer nummer_;
};

// Setzt n.text aus n.land und n.id ("276098100123456").
void textSetzen(Nummer& n);

// Baut ein WL-134-Paket, z. B. für den Selbsttest. puffer fasst PAKET_LAENGE Byte.
void paketBauen(uint16_t land, uint64_t id, bool tier, uint8_t* puffer);

}  // namespace fdxb
