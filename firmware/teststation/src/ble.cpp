#include "ble.h"

#include <Arduino.h>
#include <NimBLEDevice.h>
#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>

namespace ble {

namespace {

struct Nachricht {
  uint8_t laenge;
  char text[200];
};

NimBLEServer* server = nullptr;
NimBLECharacteristic* merkmal_status = nullptr;
NimBLECharacteristic* merkmal_daten = nullptr;
QueueHandle_t eingang = nullptr;
volatile bool ist_verbunden = false;
volatile uint16_t verbindung = 0;
volatile uint16_t mtu = 23;

class ServerRueckruf : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer* s, ble_gap_conn_desc* desc) override {
    ist_verbunden = true;
    verbindung = desc->conn_handle;
    mtu = 23;
    // Kurzes Verbindungsintervall für den Abruf des Verlaufs (7,5–30 ms)
    s->updateConnParams(desc->conn_handle, 6, 24, 0, 400);
  }
  void onDisconnect(NimBLEServer*) override {
    ist_verbunden = false;
    mtu = 23;
    // NimBLE startet die Werbung danach selbst wieder (advertiseOnDisconnect)
  }
  void onMTUChange(uint16_t neu, ble_gap_conn_desc*) override { mtu = neu; }
};

class BefehlRueckruf : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* c) override {
    std::string wert = c->getValue();
    Nachricht n{};
    n.laenge = static_cast<uint8_t>(min(wert.size(), sizeof(n.text) - 1));
    memcpy(n.text, wert.data(), n.laenge);
    xQueueSend(eingang, &n, 0);   // Warteschlange voll: Befehl verwerfen
  }
};

bool senden(NimBLECharacteristic* c, const char* json, size_t laenge) {
  if (!ist_verbunden || !c || c->getSubscribedCount() == 0) return false;
  if (laenge + 3 > mtu) {
    Serial.printf("BLE: Nachricht (%u Byte) länger als MTU %u, nicht gesendet\n",
                  static_cast<unsigned>(laenge), static_cast<unsigned>(mtu));
    return false;
  }
  c->setValue(reinterpret_cast<const uint8_t*>(json), laenge);
  c->notify();
  return true;
}

}  // namespace

void begin(const char* name) {
  eingang = xQueueCreate(4, sizeof(Nachricht));
  NimBLEDevice::init(name);
  NimBLEDevice::setMTU(185);
  NimBLEDevice::setPower(ESP_PWR_LVL_P3);
  server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerRueckruf());
  NimBLEService* dienst = server->createService(DIENST);
  merkmal_status = dienst->createCharacteristic(STATUS, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  merkmal_daten = dienst->createCharacteristic(DATEN, NIMBLE_PROPERTY::NOTIFY);
  NimBLECharacteristic* befehl = dienst->createCharacteristic(BEFEHL, NIMBLE_PROPERTY::WRITE);
  befehl->setCallbacks(new BefehlRueckruf());
  merkmal_status->setValue("{}");
  dienst->start();
  NimBLEAdvertising* werbung = NimBLEDevice::getAdvertising();
  werbung->addServiceUUID(DIENST);
  werbung->setScanResponse(true);
  werbung->start();
}

bool verbunden() { return ist_verbunden; }

void beenden() {
  if (!server) return;
  ist_verbunden = false;
  merkmal_status = merkmal_daten = nullptr;   // senden() schickt danach nichts mehr
  server = nullptr;
  NimBLEDevice::deinit(true);
}

bool daten(const char* json, size_t laenge) { return senden(merkmal_daten, json, laenge); }

bool status(const char* json, size_t laenge) {
  if (merkmal_status) merkmal_status->setValue(reinterpret_cast<const uint8_t*>(json), laenge);
  return senden(merkmal_status, json, laenge);
}

size_t befehl(char* puffer, size_t n) {
  Nachricht m;
  if (!eingang || xQueueReceive(eingang, &m, 0) != pdTRUE) return 0;
  size_t l = min(static_cast<size_t>(m.laenge), n - 1);
  memcpy(puffer, m.text, l);
  puffer[l] = '\0';
  return l;
}

}  // namespace ble
