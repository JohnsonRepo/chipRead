#!/usr/bin/env python3
"""Signierte Firmware für Updates über den Fallenserver (server/README.md, docs/15 „Updates über den Server“).

    python3 server/firmware_paket.py schluessel        # einmal: Schlüsselpaar anlegen
    python3 server/firmware_paket.py packen --bauen    # Firmware bauen, signieren, als .chipfw ablegen
    python3 server/firmware_paket.py zeigen DATEI      # was steht in einem Paket?

Der private Schlüssel bleibt auf diesem Mac (~/.chipread/firmware-schluessel), der öffentliche wird in die
Firmware eingebaut (firmware/verbindungstest/src/update_schluessel.h). Die Falle nimmt nur Pakete an, deren
Signatur dazu passt. Der Server verteilt sie nur, er kennt den privaten Schlüssel nicht.

Aufbau eines Pakets: Kopf als Text, Leerzeile, Firmware wie von PlatformIO gebaut.
    format=chipread-firmware-1
    programm=verbindungstest
    geraet=vortest              (vortest, platine oder ideaspark: andere Pins, anderer Speicher)
    version=1.2.1
    groesse=880000
    sha256=<64 Hex>             (der Firmware)
    gebaut=2026-12-17 10:30
    signatur=<Hex>              (ECDSA P-256 mit SHA-256 über alle Zeilen davor)

Standardbibliothek und das Programm openssl (bei macOS dabei).
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROJEKT = REPO / "firmware" / "verbindungstest"
SCHLUESSEL_ORDNER = Path.home() / ".chipread" / "firmware-schluessel"

FORMAT = "chipread-firmware-1"
KOPF_MAX = 1000                  # die Falle liest ihn in einen Puffer von 1024 Byte
FIRMWARE_MAX = 0x330000          # ein Programmplatz in default_8MB.csv
DATEI_MAX = KOPF_MAX + 1 + FIRMWARE_MAX
GERAET_MUSTER = re.compile(r"[a-z][a-z0-9-]{0,14}")
VERSION_MUSTER = re.compile(r"(0|[1-9][0-9]{0,2})(\.(0|[1-9][0-9]{0,2})){2}")
FELDER = ("format", "programm", "geraet", "version", "groesse", "sha256", "gebaut")
# Steht so in der Firmware (src/main.cpp, KENNUNG). Gerät und Version kommen damit aus der Datei selbst.
# Chipnummer im Kopf der firmware.bin (Byte 12 und 13), Geräte ohne Eintrag haben den ESP32-S3
CHIP_STANDARD = (9, "ESP32-S3")
CHIPS = {"ideaspark": (0, "ESP32")}
KENNUNG = re.compile(rb"CHIPREAD-FW\|programm=([a-z0-9-]{1,31})\|geraet=([a-z0-9-]{1,15})\|version=([0-9.]{5,11})\|")


class PaketFehler(ValueError):
    pass


def version_tupel(version: str) -> tuple[int, ...]:
    """„1.2.0“ → (1, 2, 0). Unlesbares zählt als älteste Version."""
    return tuple(int(x) for x in version.split(".")) if VERSION_MUSTER.fullmatch(version) else (-1, 0, 0)


# --------------------------------------------------------------------------------------------
# Format


def kopf_text(programm: str, geraet: str, version: str, firmware: bytes, gebaut: str) -> bytes:
    """Der signierte Teil des Kopfs."""
    werte = (FORMAT, programm, geraet, version, len(firmware), hashlib.sha256(firmware).hexdigest(), gebaut)
    return "".join(f"{name}={wert}\n" for name, wert in zip(FELDER, werte)).encode("ascii")


def paket_bauen(signiert: bytes, signatur: bytes, firmware: bytes) -> bytes:
    return signiert + b"signatur=" + signatur.hex().encode() + b"\n\n" + firmware


def paket_lesen(daten: bytes) -> dict:
    """Prüft Aufbau, Größe und SHA-256 (nicht die Signatur, das macht die Falle). Ergebnis: Felder des Kopfs, dazu
    kopf (Bytes mit Signatur, ohne Leerzeile), signiert, signatur und ab (Beginn der Firmware in der Datei)."""
    ende = daten.find(b"\n\n", 0, KOPF_MAX + 2)
    if not daten.startswith(f"format={FORMAT}\n".encode()) or ende < 0:
        raise PaketFehler("Das ist kein Firmware-Paket (.chipfw)")
    kopf = daten[:ende + 1]
    signiert, marke, hexsig = kopf.partition(b"signatur=")
    if not marke or not re.fullmatch(rb"(?:[0-9a-f]{2}){8,80}\n", hexsig):
        raise PaketFehler("Im Paket fehlt die Signatur")
    try:
        zeilen = [z.split("=", 1) for z in signiert.decode("ascii").splitlines()]
        werte = dict(zeilen)
    except ValueError:
        raise PaketFehler("Kopf des Pakets unlesbar")
    if tuple(z[0] for z in zeilen) != FELDER:
        raise PaketFehler("Kopf des Pakets unvollständig")
    if not GERAET_MUSTER.fullmatch(werte["geraet"]) or not VERSION_MUSTER.fullmatch(werte["version"]):
        raise PaketFehler("Gerät oder Version im Paket ungültig")
    firmware = daten[ende + 2:]
    if werte["groesse"] != str(len(firmware)) or not 0 < len(firmware) <= FIRMWARE_MAX:
        raise PaketFehler("Das Paket ist unvollständig (Größe stimmt nicht)")
    if hashlib.sha256(firmware).hexdigest() != werte["sha256"]:
        raise PaketFehler("Das Paket ist beschädigt (Prüfsumme stimmt nicht)")
    return {**werte, "groesse": len(firmware), "kopf": kopf, "signiert": signiert,
            "signatur": bytes.fromhex(hexsig.strip().decode()), "ab": ende + 2}


# --------------------------------------------------------------------------------------------
# Schlüssel und Signatur (Programm openssl)


def openssl(*argumente, passphrase: str = "") -> bytes:
    """Ruft openssl auf. Eine Passphrase geht über stdin, nie über die Befehlszeile (sonst in ps sichtbar)."""
    programm = shutil.which("openssl")
    if not programm:
        raise PaketFehler("Das Programm openssl fehlt")
    r = subprocess.run([programm, *map(str, argumente)], input=(passphrase + "\n").encode(), capture_output=True)
    if r.returncode:
        meldung = r.stderr.decode(errors="replace").strip().splitlines()
        raise PaketFehler("openssl: " + (meldung[0] if meldung else f"Fehler {r.returncode}"))
    return r.stdout


def schluessel_anlegen(ordner: Path, passphrase: str) -> str:
    """Legt privat.pem (nur für den Besitzer lesbar) und oeffentlich.pem an. Rückgabe: öffentlicher Schlüssel."""
    ordner.mkdir(parents=True, exist_ok=True)
    os.chmod(ordner, 0o700)
    privat, oeffentlich = ordner / "privat.pem", ordner / "oeffentlich.pem"
    if privat.exists():
        raise PaketFehler(f"Es gibt schon einen Schlüssel: {privat}")
    schutz = ["-aes-256-cbc", "-pass", "stdin"] if passphrase else []
    alt = os.umask(0o077)
    try:
        openssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-pkeyopt",
                "ec_param_enc:named_curve", *schutz, "-out", privat, passphrase=passphrase)
        openssl("pkey", "-in", privat, "-passin", "stdin", "-pubout", "-out", oeffentlich, passphrase=passphrase)
    finally:
        os.umask(alt)
    return oeffentlich.read_text()


def verschluesselt(ordner: Path) -> bool:
    return "ENCRYPTED" in (ordner / "privat.pem").read_text()


def signieren(ordner: Path, daten: bytes, passphrase: str = "") -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        kopf, sig = Path(tmp) / "kopf", Path(tmp) / "sig"
        kopf.write_bytes(daten)
        openssl("dgst", "-sha256", "-sign", ordner / "privat.pem", "-passin", "stdin", "-out", sig, kopf,
                passphrase=passphrase)
        return sig.read_bytes()


def signatur_stimmt(oeffentlich: Path, daten: bytes, signatur: bytes) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        kopf, sig = Path(tmp) / "kopf", Path(tmp) / "sig"
        kopf.write_bytes(daten)
        sig.write_bytes(signatur)
        try:
            openssl("dgst", "-sha256", "-verify", oeffentlich, "-signature", sig, kopf)
        except PaketFehler:
            return False
        return True


def c_kopf(pem: str) -> str:
    zeilen = "\n".join(f'  "{z}\\n" \\' for z in pem.strip().splitlines())
    return f"""#pragma once

// Öffentlicher Schlüssel für Updates über den Server, angelegt mit
//   python3 server/firmware_paket.py schluessel
// Er ist nicht geheim. Nur Pakete, die mit dem privaten Schlüssel dazu signiert sind, nimmt die Falle an.
// Leer ("") heißt: Diese Firmware nimmt keine Updates an.
#define UPDATE_SCHLUESSEL \\
{zeilen}
  ""
"""


# --------------------------------------------------------------------------------------------
# Firmware von PlatformIO


def firmware_pruefen(firmware: bytes, pem: str) -> tuple[str, str, str]:
    """Ist das eine Firmware für den Chip des Geräts, mit Kennung und unserem Schlüssel? Rückgabe: programm, geraet, version."""
    if len(firmware) < 64 or firmware[0] != 0xE9:
        raise PaketFehler("Das ist keine ESP32-Firmware")
    if len(firmware) > FIRMWARE_MAX:
        raise PaketFehler(f"Zu groß: {len(firmware)} Byte, Platz ist für {FIRMWARE_MAX}")
    if firmware[23] == 1 and hashlib.sha256(firmware[:-32]).digest() != firmware[-32:]:
        raise PaketFehler("Die Firmware-Datei ist beschädigt, noch einmal bauen")
    treffer = set(KENNUNG.findall(firmware))
    if len(treffer) != 1:
        raise PaketFehler("In der Firmware fehlt die Kennung mit Gerät und Version (src/main.cpp)")
    programm, geraet, version = (x.decode() for x in treffer.pop())
    nummer, chip = CHIPS.get(geraet, CHIP_STANDARD)
    if int.from_bytes(firmware[12:14], "little") != nummer:
        raise PaketFehler(f"Die Firmware ist nicht für den {chip} gebaut")
    if not VERSION_MUSTER.fullmatch(version):
        raise PaketFehler(f"Version „{version}“ in src/version.h ungültig, Form: 1.2.3")
    if pem.strip().encode() not in firmware:
        raise PaketFehler("In der Firmware steckt nicht dein öffentlicher Schlüssel. Nach diesem Update nähme die "
                          "Falle keine weiteren mehr an. Neu bauen (--bauen), dann noch einmal packen.")
    return programm, geraet, version


def packen(firmware_datei: Path, ordner: Path, ausgabe: Path, passphrase: str = "") -> Path:
    firmware = firmware_datei.read_bytes()
    oeffentlich = ordner / "oeffentlich.pem"
    programm, geraet, version = firmware_pruefen(firmware, oeffentlich.read_text())
    gebaut = time.strftime("%Y-%m-%d %H:%M", time.localtime(firmware_datei.stat().st_mtime))
    signiert = kopf_text(programm, geraet, version, firmware, gebaut)
    signatur = signieren(ordner, signiert, passphrase)
    if not signatur_stimmt(oeffentlich, signiert, signatur):
        raise PaketFehler("privat.pem und oeffentlich.pem gehören nicht zusammen")
    paket = paket_bauen(signiert, signatur, firmware)
    paket_lesen(paket)
    ausgabe.mkdir(parents=True, exist_ok=True)
    ziel = ausgabe / f"{programm}-{geraet}-{version}.chipfw"
    ziel.write_bytes(paket)
    return ziel


# --------------------------------------------------------------------------------------------


def befehl_schluessel(a) -> None:
    ziel = a.projekt / "src" / "update_schluessel.h"
    if (a.ordner / "privat.pem").exists():
        pem = (a.ordner / "oeffentlich.pem").read_text()
        if ziel.exists() and ziel.read_text() == c_kopf(pem):
            print(f"Schlüssel ist schon da ({a.ordner}) und in {ziel} eingetragen.")
            return
        print(f"Schlüssel ist schon da ({a.ordner}), trage nur den öffentlichen ein.")
    else:
        if not sys.stdin.isatty():
            raise PaketFehler("Bitte im Terminal starten, es fragt nach einer Passphrase.")
        print("Passphrase für den privaten Schlüssel (wird nicht angezeigt). Du brauchst sie bei jedem „packen“.\n"
              "Leer lassen: Schlüssel ohne Passphrase, dann kann jedes Programm auf diesem Mac Updates signieren.")
        passphrase = getpass.getpass("Passphrase: ")
        if passphrase != getpass.getpass("Noch einmal: "):
            raise PaketFehler("Die beiden Eingaben sind verschieden.")
        if 0 < len(passphrase) < 8:
            raise PaketFehler("Die Passphrase braucht mindestens 8 Zeichen (oder leer lassen).")
        pem = schluessel_anlegen(a.ordner, passphrase)
        print(f"Schlüssel angelegt in {a.ordner}.")
        print("Sichere diesen Ordner und merke dir die Passphrase. Ohne sie gehen Updates nur noch per USB.")
    ziel.write_text(c_kopf(pem))
    print(f"Öffentlicher Schlüssel eingetragen in {ziel}.")
    print("Jetzt die Firmware einmal per USB flashen, danach nimmt die Falle Updates vom Server an.")


def befehl_packen(a) -> None:
    if not (a.ordner / "privat.pem").exists():
        raise PaketFehler("Noch kein Schlüssel. Erst: python3 server/firmware_paket.py schluessel")
    if a.bauen:
        if subprocess.run(["pio", "run", "-e", a.env], cwd=a.projekt).returncode:
            raise PaketFehler("Bauen fehlgeschlagen")
    datei = a.datei or a.projekt / ".pio" / "build" / a.env / "firmware.bin"
    if not datei.exists():
        raise PaketFehler(f"{datei} fehlt. Mit --bauen erst bauen.")
    firmware_pruefen(datei.read_bytes(), (a.ordner / "oeffentlich.pem").read_text())   # vor der Passphrase
    passphrase = getpass.getpass("Passphrase des Schlüssels: ") if verschluesselt(a.ordner) else ""
    ziel = packen(datei, a.ordner, a.ausgabe or a.projekt / "updates", passphrase)
    zeigen(ziel)
    print(f"Fertig: {ziel}\nJetzt in der Web-App unter „Firmware“ hochladen und bei der Falle freigeben.")


def zeigen(datei: Path) -> None:
    p = paket_lesen(datei.read_bytes())
    print(f"{p['programm']} {p['version']} für {p['geraet']}, {p['groesse'] / 1000:.0f} kB, gebaut {p['gebaut']}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Signierte Firmware-Pakete für den ChipRead-Fallenserver")
    ap.add_argument("--ordner", type=Path, default=SCHLUESSEL_ORDNER, help="Ordner des Schlüssels (%(default)s)")
    ap.add_argument("--projekt", type=Path, default=PROJEKT, help="PlatformIO-Projekt (%(default)s)")
    unter = ap.add_subparsers(dest="befehl", required=True)
    unter.add_parser("schluessel", help="Schlüsselpaar anlegen und in die Firmware eintragen")
    p = unter.add_parser("packen", help="Firmware signieren")
    p.add_argument("--env", default="vortest", help="vortest, platine oder ideaspark (Standard vortest)")
    p.add_argument("--bauen", action="store_true", help="vorher pio run")
    p.add_argument("--datei", type=Path, help="andere firmware.bin")
    p.add_argument("--ausgabe", type=Path, help="Ordner für das Paket (Standard: updates im Projekt)")
    z = unter.add_parser("zeigen", help="Kopf eines Pakets anzeigen")
    z.add_argument("datei", type=Path)
    a = ap.parse_args()
    a.projekt = a.projekt.resolve()
    try:
        {"schluessel": befehl_schluessel, "packen": befehl_packen, "zeigen": lambda a: zeigen(a.datei)}[a.befehl](a)
    except (PaketFehler, OSError) as e:
        sys.exit(str(e))
    except KeyboardInterrupt:
        sys.exit("\nAbgebrochen.")


if __name__ == "__main__":
    main()
