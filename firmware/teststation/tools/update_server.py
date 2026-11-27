"""Stellt die Firmware für das Update über WLAN bereit (README „Update über WLAN“).

Startet einen kleinen HTTP-Server mit /firmware.bin und meldet ihn per Bonjour als
_chipread-update._tcp an. Öffnet die Station ihr Update-Fenster (App: Live › ⋯ › Update über
WLAN), findet sie den Dienst, lädt die Firmware, prüft die MD5-Prüfsumme und startet neu.
Die Reihenfolge ist egal: erst das Skript oder erst das Fenster.

    python3 tools/update_server.py            # .pio/build/esp32/firmware.bin bereitstellen
    python3 tools/update_server.py --bauen    # vorher pio run -e esp32

Nur Standardbibliothek und macOS (dns-sd für Bonjour). Mac und Station im selben Netz.
"""

import argparse
import hashlib
import http.server
import subprocess
import sys
import threading
import time
from pathlib import Path

ORDNER = Path(__file__).resolve().parent.parent   # firmware/teststation
STANDARD = ORDNER / ".pio" / "build" / "esp32" / "firmware.bin"
DIENST = "_chipread-update._tcp"


def main() -> None:
    ap = argparse.ArgumentParser(description="Firmware für das Update über WLAN bereitstellen")
    ap.add_argument("--datei", type=Path, default=STANDARD, help="Firmware (Standard: %(default)s)")
    ap.add_argument("--port", type=int, default=8266)
    ap.add_argument("--bauen", action="store_true", help="vorher pio run -e esp32")
    a = ap.parse_args()

    if a.bauen:
        subprocess.run(["pio", "run", "-e", "esp32"], cwd=ORDNER, check=True)
    if not a.datei.exists():
        sys.exit(f"{a.datei} fehlt. Erst bauen: pio run -e esp32 (oder mit --bauen)")
    daten = a.datei.read_bytes()
    md5 = hashlib.md5(daten).hexdigest()
    gebaut = time.strftime("%d.%m. %H:%M", time.localtime(a.datei.stat().st_mtime))
    print(f"Firmware {a.datei.name}: {len(daten) / 1024:.0f} KB, gebaut {gebaut}, MD5 {md5}")

    fertig = threading.Event()

    class Anfrage(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.0"

        def do_GET(self) -> None:
            if self.path != "/firmware.bin":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("X-MD5", md5)
            self.end_headers()
            print(f"Station {self.client_address[0]} lädt ...")
            gesendet, stufe, start = 0, -1, time.time()
            try:
                for i in range(0, len(daten), 4096):
                    self.wfile.write(daten[i:i + 4096])
                    gesendet += len(daten[i:i + 4096])
                    if gesendet * 10 // len(daten) != stufe:
                        stufe = gesendet * 10 // len(daten)
                        print(f"  {stufe * 10:3d} %")
            except (BrokenPipeError, ConnectionResetError, TimeoutError) as e:
                print(f"Abgebrochen bei {gesendet} von {len(daten)} Byte ({e}). Die Station versucht es erneut.")
                return
            print(f"Gesendet in {time.time() - start:.0f} s. Die Station prüft die Prüfsumme, flasht und startet neu.")
            fertig.set()

        def log_message(self, *args) -> None:   # kein Zugriffsprotokoll
            pass

    server = http.server.ThreadingHTTPServer(("", a.port), Anfrage)
    server.timeout = 30
    bonjour = subprocess.Popen(["dns-sd", "-R", "ChipRead Update", DIENST, "local", str(a.port)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Bereit auf Port {a.port} (Bonjour {DIENST}). Jetzt in der App: Live › ⋯ › Update über WLAN.")
    print("Strg+C beendet.")
    try:
        while not fertig.wait(1):
            pass
        time.sleep(3)   # letzte Pakete raus, bevor der Server schließt
    except KeyboardInterrupt:
        print("\nBeendet, kein Update gesendet.")
    finally:
        server.shutdown()
        bonjour.terminate()


if __name__ == "__main__":
    main()
