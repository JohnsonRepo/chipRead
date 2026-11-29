// funk.h – Protokoll zwischen ESP32 und der iOS-App (Bluetooth LE)
//
// Ein GATT-Dienst mit drei Merkmalen. Alle Zahlen little-endian, jedes Paket
// passt in 20 Byte und damit in eine Benachrichtigung ohne MTU-Aushandlung.
//
//   STATUS (lesen, benachrichtigen), 16 Byte:
//     0      Protokollversion (1)
//     1      Flags: Bit 0 Lesefenster offen, Bit 1 ohne Zeitlimit,
//            Bit 2 im Fenster kamen Daten vom Modul, Bit 3 Modulschalter vorhanden
//     2–3    Start-Kennung, bei jedem Einschalten neu gewürfelt
//     4–5    Restzeit des Fensters in s (0 = zu oder ohne Limit, höchstens 65535)
//     6–7    eingestellte Fensterlänge für den Taster in s
//     8–9    älteste Sequenznummer im Verlauf
//     10–11  nächste Sequenznummer (Verlauf enthält erste … nächste − 1)
//     12–13  Prüfsummenfehler im Fenster (höchstens 65535)
//     14     Verlaufs-Generation, zählt bei jedem Leeren hoch
//     15     reserviert (0)
//
//   LESUNG (benachrichtigen), 17 Byte, eine je gelesener Nummer:
//     0–1    Sequenznummer
//     2–5    Alter der Lesung beim Senden in ms (0 = gerade eben)
//     6–7    Ländercode
//     8–15   nationale Kennnummer
//     16     Flags: Bit 0 Wiederholung aus dem Verlauf, Bit 1 Tier-Flag,
//            Bit 2 Daten-Flag
//
//   BEFEHL (schreiben), 1 bis 3 Byte:
//     0x01 [Dauer u16]   Lesefenster öffnen. Dauer in s, 0 = ohne Zeitlimit,
//                        ohne Wert = eingestellte Fensterlänge
//     0x02               Lesefenster schließen
//     0x03 [ab u16]      Verlauf ab dieser Sequenznummer noch einmal senden
//     0x04               Verlauf leeren
//     0x05               Selbsttest: Die Firmware erzeugt die Testnummer
//                        999 000000123456, auch ohne Modul und ohne Chip
//
// Die App fragt nach dem Verbinden den Verlauf ab und holt damit alles nach,
// was gelesen wurde, während das Telefon weg war. Über die Start-Kennung und
// die Generation erkennt sie, ob ihr Stand noch zum Gerät passt.
//
// Reine C++-Datei ohne Arduino-Abhängigkeit, damit sie nativ testbar ist.
// Dieselben Testvektoren prüft die App (ios/ChipLeser/ChipLeserTests).

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace funk {

constexpr uint8_t VERSION = 1;
constexpr size_t STATUS_LAENGE = 16;
constexpr size_t LESUNG_LAENGE = 17;

constexpr char GERAETENAME[] = "ChipLeser";
constexpr char DIENST_UUID[] = "C41F0001-D8B2-4A35-8B76-5B32A22B7CBD";
constexpr char STATUS_UUID[] = "C41F0002-D8B2-4A35-8B76-5B32A22B7CBD";
constexpr char LESUNG_UUID[] = "C41F0003-D8B2-4A35-8B76-5B32A22B7CBD";
constexpr char BEFEHL_UUID[] = "C41F0004-D8B2-4A35-8B76-5B32A22B7CBD";

struct Status {
  bool lesen = false;          // Lesefenster offen
  bool ohne_limit = false;     // Fenster läuft bis zum Stopp
  bool daten = false;          // im Fenster kamen Bytes vom Modul
  bool modulschalter = false;  // die Firmware schaltet die Versorgung des Moduls
  uint16_t start_kennung = 0;
  uint32_t rest_s = 0;
  uint32_t fenster_s = 0;
  uint16_t erste_seq = 0;
  uint16_t naechste_seq = 0;
  uint32_t fehler = 0;
  uint8_t generation = 0;
};

// Schreibt STATUS_LAENGE Byte nach puffer. Zu große Werte werden auf 65535 begrenzt.
void statusPacken(const Status& s, uint8_t* puffer);

struct Lesung {
  uint16_t seq = 0;
  uint32_t ms = 0;             // millis() bei der Lesung
  uint16_t land = 0;
  uint64_t id = 0;
  bool tier = false;
  bool zusatzdaten = false;
};

// Schreibt LESUNG_LAENGE Byte nach puffer. jetzt_ms = millis() beim Senden.
void lesungPacken(const Lesung& l, uint32_t jetzt_ms, bool wiederholung, uint8_t* puffer);

enum class Art : uint8_t { Unbekannt, Start, Stopp, Verlauf, Leeren, Selbsttest };

struct Befehl {
  Art art = Art::Unbekannt;
  bool hat_wert = false;
  uint16_t wert = 0;           // Start: Dauer in s. Verlauf: ab dieser Sequenznummer
};

// Wertet ein geschriebenes BEFEHL-Paket aus. Unbekanntes ergibt Art::Unbekannt.
Befehl befehlLesen(const uint8_t* daten, size_t n);

// Die letzten Lesungen mit fortlaufender Sequenznummer. Läuft der Puffer über,
// fällt die älteste heraus. Die Sequenznummer zählt auch nach dem Leeren weiter.
class Verlauf {
 public:
  static constexpr uint16_t MAX = 100;

  // Vergibt die Sequenznummer, legt die Lesung ab und gibt sie zurück.
  const Lesung& anhaengen(Lesung l);
  void leeren();

  uint16_t anzahl() const { return anzahl_; }
  uint16_t naechsteSeq() const { return naechste_; }
  uint16_t ersteSeq() const { return static_cast<uint16_t>(naechste_ - anzahl_); }
  uint8_t generation() const { return generation_; }

  // true, wenn die Sequenznummer (noch) im Verlauf steht.
  bool hole(uint16_t seq, Lesung& l) const;

  // Erste Sequenznummer ab `ab`, die im Verlauf steht. Liegt `ab` vor dem
  // Verlauf, ist das die älteste; liegt es dahinter, naechsteSeq().
  uint16_t abSeq(uint16_t ab) const;

 private:
  Lesung eintraege_[MAX];
  uint16_t anfang_ = 0;        // Index der ältesten Lesung
  uint16_t anzahl_ = 0;
  uint16_t naechste_ = 0;
  uint8_t generation_ = 0;
};

}  // namespace funk
