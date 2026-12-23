#pragma once

// Ersatzweg: Findet die Falle kein WLAN, startet das Modem, und Fang und Chipnummern gehen per SMS an
// eine gespeicherte Handynummer (docs/15 „Ersatzweg über das Modem“).
//
//   60 s ohne WLAN        → Modem ein (ca. 20–40 s bis zur ersten SMS)
//   SMS „status“          → Antwort mit dem Zustand der Falle. Nur von der gespeicherten Nummer.
//   Server wieder erreicht → Modem mit AT+CPOF aus. Fänge und Chips bekommt der Server dann auch noch.
//
// Auslösen geht per SMS nicht. Ohne Handynummer bleibt das Modem aus.
// Wann und was: lib/smsweg. Das Modem selbst: lib/modemsms. Hier nur UART, Pins, NVS und Konsole.

#include <sichtungen.h>
#include <smsweg.h>

namespace notweg {

// bedienen läuft, während auf das Modem gewartet wird (Konsole, Taster, Chipleser, WLAN, LED)
void starten(smsweg::Ereignisse *ereignisse, sichtungen::Liste *chips, const char *falle_name, void (*bedienen)());
void takt(bool wlan);     // in jedem Durchlauf der Hauptschleife
void server_antwortet();  // der Fallenserver hat über das WLAN geantwortet

bool testet();     // „modem test“ läuft: so lange nicht mit dem Server reden
bool modem_aus();  // sonst nicht neu starten: Auf der Platine verlöre das Modem hart den Strom

enum class Anzeige { KEINE, STARTET, BEREIT, FEHLER };
Anzeige anzeige();

void zeigen();                // für „status“
void befehl(const char *a);   // Konsole, alles nach „modem “

}  // namespace notweg
