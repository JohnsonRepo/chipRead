#pragma once

// Ersatzweg: Findet die Falle kein WLAN, startet das Modem, und Fang und Chipnummern gehen per SMS an
// eine gespeicherte Handynummer (docs/15 „Ersatzweg über das Modem“).
//
// Steht der Fallenserver im Internet (server/mietserver), läuft die Web-App dann über das Handynetz weiter,
// den Alarm gibt es zusätzlich per SMS. „Kein WLAN“ heißt dann auch: WLAN da, aber der Server ist darüber nicht
// zu erreichen (Internet zu Hause ausgefallen).
//
//   60 s ohne WLAN        → Modem ein (ca. 20–40 s bis zur ersten SMS)
//   SMS „status“          → Antwort mit dem Zustand der Falle. Nur von der gespeicherten Nummer.
//   Server wieder erreicht → Modem mit AT+CPOF aus. Fänge und Chips bekommt der Server dann auch noch.
//
// Auslösen geht per SMS nicht. Ohne Handynummer gibt es keine SMS, mit dem Fallenserver auf dem Mac bleibt das
// Modem dann aus.
// Wann und was: lib/smsweg. Das Modem selbst: lib/modemsms. Hier nur UART, Pins, NVS und Konsole.

#include <modemsms.h>
#include <sichtungen.h>
#include <smsweg.h>

namespace notweg {

// bedienen läuft, während auf das Modem gewartet wird (Konsole, Taster, Chipleser, WLAN, LED)
void starten(smsweg::Ereignisse *ereignisse, sichtungen::Liste *chips, const char *falle_name, void (*bedienen)());
void internet(bool an);   // der Fallenserver steht im Internet
void takt(bool wlan);     // in jedem Durchlauf der Hauptschleife. wlan: Es ist da und taugt
void server_antwortet();  // der Fallenserver hat über das WLAN geantwortet
void server_ueber_lte();  // … über das Modem

bool lte();               // Ersatzweg an und Modem im Netz: Die Falle soll den Server über das Modem erreichen
int rssi();               // Empfang im Handynetz in dBm, 0 = unbekannt
bool sms_geht();          // Handynummer gespeichert
modemsms::Modem &modem();

bool testet();     // „modem test“ läuft: so lange nicht mit dem Server reden
bool modem_aus();  // sonst nicht neu starten: Auf der Platine verlöre das Modem hart den Strom

enum class Anzeige { KEINE, STARTET, BEREIT, FEHLER };
Anzeige anzeige();

void zeigen();                // für „status“
void befehl(const char *a);   // Konsole, alles nach „modem “

}  // namespace notweg
