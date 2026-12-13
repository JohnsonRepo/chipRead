#!/usr/bin/env python3
"""Holt ein Bild vom Kameratest über USB (Konsole „b“) und speichert es als JPEG.

Aufruf: bild_usb.py PORT [DATEI.jpg] [--testbild]
  PORT        Konsole des Boards, beim Vortest der CH343 (/dev/cu.usbmodem…, 1A86:55D3)
  --testbild  vorher Farbbalken einschalten, danach wieder aus (Konsole „t“)
Das Board startet dabei nicht neu (DTR und RTS bleiben aus). Braucht pyserial, z. B. das Python
von PlatformIO. Das Bild hat volle Größe, JPEG-Qualität 90 wie das Standbild im Browser.
"""
import base64, collections, re, sys, time

import serial

# Meldungen des Kameratreibers kommen über dieselbe Schnittstelle, auch mitten in einer Zeile
MELDUNG = re.compile(r"(?:\x1b\[[0-9;]*m)?(?:[EWID] \(\d+\) [\w-]+: |cam_hal: )[^\r\n]*\r?\n")


def warten(s, muster, sekunden):
    ende, puffer = time.time() + sekunden, b""
    while time.time() < ende:
        puffer += s.read(4096)
        if muster in puffer:
            return puffer
    return puffer


def main():
    argumente = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not argumente:
        sys.exit(__doc__)
    port = argumente[0]
    datei = argumente[1] if len(argumente) > 1 else "bild.jpg"
    testbild = "--testbild" in sys.argv
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = port, 115200, 0.1
    s.dtr = s.rts = False
    s.open()
    s.reset_input_buffer()
    if testbild:
        s.write(b"t")
        print(warten(s, b"Testbild", 6).decode("utf-8", "replace").strip().splitlines()[-1])
        time.sleep(0.5)
    s.write(b"b")
    roh = warten(s, b"ENDE", 60)
    if testbild:
        s.write(b"t")
        warten(s, b"Testbild", 6)
    s.close()
    text = roh.decode("utf-8", "replace")
    if "BILD " not in text or "ENDE" not in text:
        sys.exit("Kein Bild bekommen:\n" + text[-500:])
    kopf, rest = text[text.index("BILD "):].split("\n", 1)
    laenge, w, h, rohlaenge, soll = map(int, kopf.split()[2:7])
    rest = rest[:rest.index("ENDE")]
    for m, n in collections.Counter(z.strip() for z in re.findall(MELDUNG, rest)).most_common():
        print(f"Meldung ({n}×): {m}")
    daten = base64.b64decode("".join(z.strip() for z in re.sub(MELDUNG, "", rest).splitlines() if z.strip()))
    if len(daten) != laenge:
        sys.exit(f"Bild unvollständig: {len(daten)} von {laenge} Byte")
    with open(datei, "wb") as f:
        f.write(daten)
    print(f"{datei}: {w} × {h}, JPEG {laenge} Byte, Rohbild {rohlaenge} Byte (Soll {soll})")


if __name__ == "__main__":
    main()
