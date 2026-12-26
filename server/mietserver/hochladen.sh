#!/bin/bash
# Vom Mac aus: Fallenserver auf den Mietserver bringen und dort einrichten bzw. aktualisieren.
#
#   bash server/mietserver/hochladen.sh root@<Server> <Adresse>    beim ersten Mal
#   bash server/mietserver/hochladen.sh root@<Server>              neue Fassung
set -euo pipefail
if [ $# -lt 1 ]; then sed -n '2,5p' "$0"; exit 1; fi
cd "$(dirname "$0")/.."
# COPYFILE_DISABLE: sonst packt macOS zu jeder Datei eine zweite „._…“ ein
COPYFILE_DISABLE=1 tar czf - fallenserver.py firmware_paket.py messwerte.py web mietserver |
  ssh "$1" 'rm -rf /root/chipread-neu && mkdir /root/chipread-neu && tar xzf - -C /root/chipread-neu'
ssh "$1" bash /root/chipread-neu/mietserver/einrichten.sh "${2:-}"
