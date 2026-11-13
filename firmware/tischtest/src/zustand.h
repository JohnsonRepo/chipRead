// zustand.h – was main.cpp sammelt und anzeige.cpp darstellt
#pragma once

#include <fdxb.h>
#include <stdint.h>

struct Eintrag {
  fdxb::Nummer nummer;
  uint32_t anzahl = 0;       // Lesungen dieser Nummer im Fenster
};

struct Zustand {
  static constexpr uint8_t LISTE_MAX = 4;
  static constexpr uint8_t ROH_MAX = 14;

  bool lesen = false;            // Lesefenster offen
  bool ohne_limit = false;       // das Fenster läuft bis zum Stopp
  bool app_verbunden = false;    // die iOS-App ist per Bluetooth verbunden
  uint32_t rest_s = 0;           // Restzeit des Fensters
  uint32_t fenster_s = 0;        // eingestellte Fensterlänge, 0 = ohne Zeitlimit
  uint32_t lesungen = 0;         // gültige Lesungen im Fenster
  uint32_t fehler = 0;           // Prüfsummenfehler im Fenster
  uint32_t rohbytes = 0;         // empfangene Bytes im Fenster
  uint32_t letzte_lesung_ms = 0;

  Eintrag liste[LISTE_MAX];      // gelesene Nummern, neueste zuerst
  uint8_t liste_n = 0;

  uint8_t roh[ROH_MAX];          // die letzten Rohbytes, falls das Format unbekannt ist
  uint8_t roh_n = 0;

  char hinweis[16] = {0};        // ersetzt kurz die Statuszeile, z. B. "TEST OK"
  uint32_t hinweis_bis_ms = 0;
};
