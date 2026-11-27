// fernupdate.h – Firmware-Update über WLAN (HTTP-Download vom Mac)
//
// Das WLAN ist normalerweise aus. Der Befehl update (App oder Konsole) öffnet ein
// Fenster: Die Station verbindet sich mit dem gespeicherten WLAN, sucht per Bonjour
// den Dienst _chipread-update._tcp (tools/update_server.py auf dem Mac) und lädt
// /firmware.bin. FERNUPDATE_FENSTER_MS ohne Update: WLAN wieder aus.
// Ablauf in README.md, „Update über WLAN“.
#pragma once

#include <protokoll.h>
#include <stdint.h>

namespace fernupdate {

using Rueckruf = void (*)();

// vor_neustart läuft vor dem Neustart nach einem gelungenen Update (offene Besuche sichern),
// bei_meldung, wenn sich der Zustand ändert, während die Hauptschleife steht (beim Laden).
void begin(Rueckruf vor_neustart, Rueckruf bei_meldung);

// Öffnet das Fenster bzw. verlängert ein offenes. Ohne gespeichertes WLAN: KeineDaten.
protokoll::WlanZustand starten(uint32_t jetzt_ms);
// Schließt das Fenster sofort, WLAN aus.
void beenden();
// Listet die sichtbaren Netze mit Signalstärke (Konsole: wlan suchen), blockiert ca. 2–4 s.
void suchen();
// In jedem loop() aufrufen. Die Suche nach dem Mac blockiert bis FERNUPDATE_MDNS_MS,
// das Laden bis zum Ende (ca. 1 min).
void schleife(uint32_t jetzt_ms);

protokoll::WlanZustand zustand();
const char* ip();          // "" = nicht verbunden
uint32_t restSekunden(uint32_t jetzt_ms);   // bis das Fenster schließt, 0 = zu
// true, wenn sich der Zustand seit dem letzten Aufruf geändert hat (dann an die App melden).
bool geaendert();

}  // namespace fernupdate
