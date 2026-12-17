"""WLAN auf dem ESP32 einrichten: Teststation (README „Update über WLAN“) oder
Verbindungstest der Falle (firmware/verbindungstest/README.md).

Fragt WLAN-Name und Passwort ab (das Passwort verdeckt) und schickt beides über USB an
die Station. Das Passwort steht danach nur im NVS des ESP32, nicht im Terminal, nicht in
der Shell-History und nicht im Repo.

    /opt/homebrew/opt/platformio/libexec/bin/python tools/wlan_einrichten.py [Port]

Braucht pyserial, das Python von PlatformIO hat es. Der serielle Monitor darf nicht laufen.
"""

import getpass
import glob
import sys
import time

import serial


def port_finden() -> str:
    if len(sys.argv) > 1:
        return sys.argv[1]
    ports = sorted(glob.glob("/dev/cu.usbserial*") + glob.glob("/dev/cu.wchusbserial*"))
    if not ports:
        sys.exit("Kein ESP32 gefunden (/dev/cu.usbserial-…). USB-Kabel vom Mac anstecken.")
    return ports[0]


def senden(s: serial.Serial, befehl: str, warten: float = 1.5) -> str:
    s.reset_input_buffer()
    s.write((befehl + "\r\n").encode("utf-8"))
    ende = time.time() + warten
    antwort = b""
    while time.time() < ende:
        antwort += s.read(1024)
    # Nur die Zeilen zum WLAN zeigen, nicht das übrige Protokoll der Station
    zeilen = antwort.decode("utf-8", "replace").splitlines()
    return "\n".join(z for z in zeilen if "WLAN" in z)


def main() -> None:
    port = port_finden()
    name = input("WLAN-Name (SSID, 2,4 GHz): ").strip()
    if not name or len(name) > 32:
        sys.exit("Der Name muss 1 bis 32 Zeichen lang sein.")
    passwort = getpass.getpass("WLAN-Passwort (wird nicht angezeigt): ")
    if len(passwort) > 64:
        sys.exit("Das Passwort darf höchstens 64 Zeichen lang sein.")

    s = serial.Serial()
    s.port = port
    s.baudrate = 115200
    s.timeout = 0.2
    s.dtr = False
    s.rts = False
    try:
        s.open()
    except serial.SerialException as e:
        sys.exit(f"{port} lässt sich nicht öffnen ({e}). Läuft noch ein serieller Monitor?")
    time.sleep(3)   # falls das Öffnen den ESP32 neu gestartet hat
    print(senden(s, f"wlan name {name}"))
    print(senden(s, f"wlan passwort {passwort}"))
    print(senden(s, "wlan"))
    s.close()
    print("Fertig. Teststation: in der App Live › ⋯ › Update über WLAN, oder update in der Konsole.")
    print("Verbindungstest: verbindet sich jetzt selbst, Zustand mit status im seriellen Monitor.")


if __name__ == "__main__":
    main()
