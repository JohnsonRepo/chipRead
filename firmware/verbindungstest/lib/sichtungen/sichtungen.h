// sichtungen.h – fasst Chiplesungen zu Sichtungen zusammen und merkt sich, was der Server schon weiß
//
// Eine Sichtung ist ein Chip am Leser: Sie beginnt mit der ersten Lesung und endet, wenn der Chip
// ENDE_MS lang nicht mehr gelesen wurde. Das Modul WL-134 meldet einen Chip einmal je Annäherung,
// der EM4095 auf der Steuerplatine später bis zu 30-mal je Sekunde. Beides soll den Server und die
// LTE-Verbindung nicht fluten:
//   - die erste Lesung einer Sichtung geht sofort hinaus,
//   - weitere Lesungen nur als Nachtrag (Zahl und Zeit), höchstens alle NACHTRAG_MS.
// Ohne Verbindung bleiben die letzten PLAETZE Sichtungen im Arbeitsspeicher und gehen später mit
// ihrem Alter hinaus. Ein Neustart verliert sie (Test; die Fallen-Firmware muss sie sichern).
// Ohne Arduino-Abhängigkeit, Tests: pio test -e native

#pragma once

#include <stddef.h>
#include <stdint.h>

namespace sichtungen {

constexpr uint32_t ENDE_MS = 30000;
constexpr uint32_t NACHTRAG_MS = 10000;
constexpr size_t PLAETZE = 16;

struct Sichtung {
  uint32_t nr = 0;        // fortlaufend seit dem Start, 0 = Platz frei
  char nummer[16] = "";   // 15 Ziffern
  bool tier = false;      // Tier-Flag des Chips
  bool test = false;      // über die Konsole nachgemacht, kein echter Chip
  uint32_t erste_ms = 0;
  uint32_t letzte_ms = 0;
  uint32_t lesungen = 0;
  uint32_t gemeldet = 0;  // Zahl der Lesungen, die der Server kennt, 0 = noch nichts gemeldet
  uint32_t gemeldet_ms = 0;
  bool sms = false;       // steht in einer SMS (oder braucht keine), der Server bekommt sie trotzdem noch
};

// 15 Ziffern, Ländercode und Kennnummer (38 Bit) im Bereich von ISO 11784?
bool nummer_gueltig(const char *nummer);

class Liste {
 public:
  // Eine Lesung eintragen. true: neue Sichtung, false: gehört zu einer laufenden.
  bool gelesen(const char *nummer, bool tier, bool test, uint32_t jetzt);
  // Was jetzt an den Server soll: erst neue Sichtungen (älteste zuerst), dann fällige Nachträge.
  // nullptr: nichts.
  const Sichtung *faellig(uint32_t jetzt) const;
  // Der Server hat Sichtung nr mit so vielen Lesungen angenommen.
  void angenommen(uint32_t nr, uint32_t lesungen, uint32_t jetzt);
  // Für den Ersatzweg per SMS (lib/smsweg): die nächste nach nach_nr, die weder der Server kennt noch in
  // einer SMS stand. nullptr: keine mehr.
  const Sichtung *offen_sms(uint32_t nach_nr) const;
  void sms_erledigt(uint32_t nr);
  const Sichtung *letzte() const;  // zuletzt gelesene, nullptr = noch keine
  size_t offen() const;            // noch nie gemeldete
  uint32_t verloren() const { return verloren_; }  // nie gemeldet und überschrieben

 private:
  Sichtung *platz();
  Sichtung s_[PLAETZE];
  uint32_t naechste_ = 1;
  uint32_t verloren_ = 0;
  size_t letzte_ = PLAETZE;
};

}  // namespace sichtungen
