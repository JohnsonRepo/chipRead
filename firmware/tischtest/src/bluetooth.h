// bluetooth.h – GATT-Dienst für die iOS-App (Protokoll in lib/funk/funk.h)
//
// Die Rückrufe des Bluetooth-Stacks laufen in einer eigenen Task. Sie legen
// Befehle nur in eine Warteschlange, ausgeführt werden sie in loop().
#pragma once

#include <funk.h>
#include <stdint.h>

namespace bluetooth {

// Dienst anlegen und werben. Der Name erscheint in der App.
void starten();

// Ist gerade ein Telefon verbunden?
bool verbunden();

// Setzt den Wert des STATUS-Merkmals (funk::STATUS_LAENGE Byte) und
// benachrichtigt die App.
void statusSetzen(const uint8_t* daten);

// Sendet eine LESUNG (funk::LESUNG_LAENGE Byte). false: niemand verbunden.
bool lesungSenden(const uint8_t* daten);

// Nächster Befehl der App. false: keiner da.
bool befehlHolen(funk::Befehl& b);

}  // namespace bluetooth
