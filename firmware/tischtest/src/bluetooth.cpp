#include "bluetooth.h"

#include <Arduino.h>
#include <NimBLEDevice.h>

#include <atomic>

namespace {

NimBLECharacteristic* status_merkmal = nullptr;
NimBLECharacteristic* lesung_merkmal = nullptr;
QueueHandle_t befehle = nullptr;
std::atomic<bool> ist_verbunden{false};

class ServerRueckruf : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer*) override { ist_verbunden = true; }
  void onDisconnect(NimBLEServer*) override { ist_verbunden = false; }
};

class BefehlRueckruf : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* merkmal) override {
    NimBLEAttValue wert = merkmal->getValue();
    funk::Befehl b = funk::befehlLesen(wert.data(), wert.length());
    if (b.art != funk::Art::Unbekannt) xQueueSend(befehle, &b, 0);
  }
};

ServerRueckruf server_rueckruf;
BefehlRueckruf befehl_rueckruf;

}  // namespace

namespace bluetooth {

void starten() {
  befehle = xQueueCreate(8, sizeof(funk::Befehl));

  NimBLEDevice::init(funk::GERAETENAME);
  NimBLEServer* server = NimBLEDevice::createServer();
  server->setCallbacks(&server_rueckruf, false);
  server->advertiseOnDisconnect(true);

  NimBLEService* dienst = server->createService(funk::DIENST_UUID);
  status_merkmal = dienst->createCharacteristic(
      funk::STATUS_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  lesung_merkmal = dienst->createCharacteristic(funk::LESUNG_UUID, NIMBLE_PROPERTY::NOTIFY);
  NimBLECharacteristic* befehl =
      dienst->createCharacteristic(funk::BEFEHL_UUID, NIMBLE_PROPERTY::WRITE);
  befehl->setCallbacks(&befehl_rueckruf);
  dienst->start();

  // Die 128-Bit-UUID füllt das Werbepaket, der Name steht in der Scan-Antwort.
  NimBLEAdvertising* werbung = NimBLEDevice::getAdvertising();
  werbung->addServiceUUID(funk::DIENST_UUID);
  werbung->setScanResponse(true);
  werbung->start();
}

bool verbunden() { return ist_verbunden; }

void statusSetzen(const uint8_t* daten) {
  if (!status_merkmal) return;
  status_merkmal->setValue(daten, funk::STATUS_LAENGE);
  if (ist_verbunden) status_merkmal->notify();
}

bool lesungSenden(const uint8_t* daten) {
  if (!lesung_merkmal || !ist_verbunden) return false;
  lesung_merkmal->setValue(daten, funk::LESUNG_LAENGE);
  lesung_merkmal->notify();
  return true;
}

bool befehlHolen(funk::Befehl& b) {
  return befehle && xQueueReceive(befehle, &b, 0) == pdTRUE;
}

}  // namespace bluetooth
