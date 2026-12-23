#!/bin/bash
# Richtet den Fallenserver auf einem Mietserver ein oder bringt ihn auf den neuen Stand (Ubuntu, als root).
# Vom Mac aus startet ihn hochladen.sh, Beschreibung in server/README.md „Auf dem Mietserver“.
#
#   bash einrichten.sh <Adresse>     z. B. falle.example.org, beim nächsten Mal ohne Adresse
#
# Danach laufen: Caddy (HTTPS, holt und erneuert das Zertifikat selbst) → fallenserver.py an 127.0.0.1:8090
# unter dem Benutzer „chipread“ ohne root-Rechte. Firewall: nur SSH, HTTP und HTTPS.
# Daten (Passwort-Hash, Kopplungen, Katzen, Fänge) in /var/lib/chipread, sie bleiben bei jedem Lauf erhalten.
set -euo pipefail

QUELLE="$(cd "$(dirname "$0")/.." && pwd)"
ZIEL=/opt/chipread
DATEN=/var/lib/chipread
DIENST=chipread-fallenserver

sagen() { printf '\n== %s\n' "$*"; }
[ "$(id -u)" = 0 ] || { echo "Bitte als root starten."; exit 1; }

mkdir -p /etc/chipread
adresse="${1:-$(cat /etc/chipread/adresse 2>/dev/null || true)}"
if ! printf '%s' "$adresse" | grep -Eq '^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*$'; then
  echo "Adresse fehlt oder ist kein Name, z. B.: bash einrichten.sh falle.example.org"
  exit 1
fi

sagen "Programme"
export DEBIAN_FRONTEND=noninteractive
# Ein frischer Server holt gerade selbst Updates: warten, bis er fertig ist
apt-get() { command apt-get -o DPkg::Lock::Timeout=600 "$@"; }
apt-get update -q
if ! command -v caddy >/dev/null; then
  apt-get -y -q -o Dpkg::Options::=--force-confold upgrade   # beim ersten Mal, danach macht es unattended-upgrades
fi
apt-get install -y -q caddy ufw python3 curl

sagen "Firewall"
# Zuerst SSH erlauben, dann einschalten: sonst sperrt man sich aus
for port in $(sshd -T | awk '$1 == "port" { print $2 }'); do ufw allow "$port/tcp" comment SSH; done
ufw allow 80/tcp comment "HTTP (Zertifikat, Umleitung)"
ufw allow 443 comment HTTPS
ufw --force enable

sagen "Fallenserver"
id chipread >/dev/null 2>&1 || useradd --system --home-dir "$DATEN" --no-create-home --shell /usr/sbin/nologin chipread
install -d -m 700 -o chipread -g chipread "$DATEN"
rm -rf "$ZIEL.neu"
install -d -m 755 "$ZIEL.neu/web"
install -m 644 "$QUELLE/fallenserver.py" "$QUELLE/firmware_paket.py" "$ZIEL.neu/"
install -m 644 "$QUELLE"/web/* "$ZIEL.neu/web/"
python3 -B "$ZIEL.neu/fallenserver.py" --help >/dev/null   # läuft es mit diesem Python? Sonst bleibt der alte Stand
rm -rf "$ZIEL.alt"
[ ! -d "$ZIEL" ] || mv "$ZIEL" "$ZIEL.alt"
mv "$ZIEL.neu" "$ZIEL"
install -m 755 "$QUELLE/mietserver/chipread-passwort" /usr/local/sbin/chipread-passwort
install -m 644 "$QUELLE/mietserver/$DIENST.service" "/etc/systemd/system/$DIENST.service"
systemctl daemon-reload
systemctl enable -q "$DIENST"
systemctl restart "$DIENST"

sagen "Caddy (HTTPS)"
[ -e /etc/caddy/Caddyfile.vorher ] || cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.vorher
sed "s/ADRESSE/$adresse/" "$QUELLE/mietserver/Caddyfile" > /etc/caddy/Caddyfile.neu
caddy validate --adapter caddyfile --config /etc/caddy/Caddyfile.neu 2>&1 | tail -1
mv /etc/caddy/Caddyfile.neu /etc/caddy/Caddyfile
printf '%s\n' "$adresse" > /etc/chipread/adresse
systemctl enable -q caddy
systemctl reload-or-restart caddy

sagen "Prüfung"
for i in $(seq 1 30); do
  curl -fsS -m 5 -o /dev/null "https://$adresse/" 2>/dev/null && gut=ja && break
  sleep 2
done
systemctl is-active "$DIENST" caddy
if [ "${gut:-nein}" = ja ]; then
  echo "Die Web-App ist da: https://$adresse"
else
  echo "https://$adresse antwortet noch nicht. Zeigt der Name auf diesen Server? Mehr mit: journalctl -u caddy -n 50"
  exit 1
fi
if ! grep -q '"hash"' "$DATEN/fallenserver.json" 2>/dev/null; then
  echo "Es fehlt noch das Passwort. Vom Mac aus: ssh -t root@<Server> chipread-passwort"
fi
