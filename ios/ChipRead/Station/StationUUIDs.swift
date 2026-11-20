// UUIDs der Teststation, gleich wie in firmware/teststation/src/ble.h

import CoreBluetooth

enum StationUUID {
    static let dienst = CBUUID(string: "b6b03b2d-402c-4c0c-a0c9-38d733c83e7b")
    static let status = CBUUID(string: "148f17e8-d497-4443-a4c0-b0036cddd692")
    static let daten = CBUUID(string: "25642039-a4f5-4db8-a1ef-b5861746d1b4")
    static let befehl = CBUUID(string: "a41a8f1c-7584-47b4-bdbf-c1bf6d4436d3")
}
