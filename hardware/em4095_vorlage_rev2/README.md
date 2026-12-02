# 134,2 kHz Long-Range Fallen-Steuerung & Tier-Chip-Reader (Rev 2.0)

Vollständiges, **ERC-, DRC- und PCBWay-PCBA-geprüftes KiCad-10-Projekt** (`96,0 × 84,0 mm` – im günstigen `≤ 100 × 100 mm` Standardformat!) für eine selektive Lebendfalle / Tier-Erkennung auf **134,2 kHz (ISO 11784 / 11785 FDX-B)** mit:
1. **EM4095 Long-Range 134,2-kHz-Frontend** (5V-Vollbrücke + 500V-C0G-Resonanzbank an Schraubklemme `J2`)
2. **Elektromagnet-Leistungsstufe (`J5`, `J6`, `JP1`)** – bis **11,4 A Dauer / 60 A Puls** (`2× AO3400A` parallel + **3A/40V-Freilaufdiode `B340A`**), wahlweise für **5V-Magnete** oder **externe 6V–24V-Zugmagnete**, mit 10-kΩ-Einschalt-Sicherung (kein Fehlauslösen beim Booten!) und sequenzieller HF-Abschaltung vor dem Auslösen.
3. **Verriegelter 8-Pin-Anschluss für Kabel-/Restlichtkamera (`J7`, JST-XH `B8B-XH-A`)** – inkl. **per Software schaltbarer `+5V_CAM`-Versorgung** (High-Side P-MOSFET `AO3401A`, `0 µA` im Standby!) sowie High-Speed-SPI (`SCK, MISO, MOSI, CS`) / zweitem Hardware-UART (`TX2, RX2`) + Trigger-Pin.
4. **4G-LTE-Modem-Schnittstelle (`J4`)** – passend für dein **Waveshare SIM7600G-H 4G HAT** (`5V, 3V3, GND, TX, RX, PWRKEY/IO17`).
5. **Bestückte 8-Pin-GPIO-Stiftleiste (`J8`, 2,54 mm)** – führt `GND`, `+3,3V`, `GPIO2` (`ADC1`) und `GPIO38–42` bequem für Tür-Endschalter, Akkumessung, Lichtschranken oder eigene Erweiterungen heraus.

---

## Anschlüsse auf der Platine (Rev 2.0)

| Stecker | Bezeichnung | Pinbelegung | Funktion |
| :--- | :--- | :--- | :--- |
| **`J1`** | `USB-C` | Standard USB-C 2.0 | 5V-Versorgung, Flashen & Diagnose |
| **`J2`** | `COIL` (Schraubklemme) | `1 = ANT_A`, `2 = ANT_HV` | Externe 400-µH-Luftspule (134,2 kHz) |
| **`J5`** | `MAGNET` (Schraubklemme) | `1 = MAG+`, `2 = MAG-` (geschaltet) | Fallen-Elektromagnet / Zugmagnet / Türöffner |
| **`J6`** | `EXT 6-24V` (Schraubklemme) | `1 = +6..24V`, `2 = GND` | Optionaler externer Akku/Netzteil für 12V/24V-Magnete |
| **`JP1`** | `5V/EXT` (3-Pin-Jumper) | Brücke `1–2` = **5V intern** · Brücke `2–3` = **EXT 6–24V (`J6`)** | Wählt die Versorgungsspannung für den Elektromagneten |
| **`J7`** | `CAM_JST_8P` (JST-XH 8P) | `1=+5V_CAM (schaltbar)`, `2=+3.3V`, `3=GND`, `4=SCK/TX2 (IO12)`, `5=MISO/RX2 (IO13)`, `6=MOSI (IO11)`, `7=CS (IO14)`, `8=TRIG (IO1)` | Verriegelter Kabel-Anschluss für Restlicht-/Starlight-Kamera (SPI oder UART) |
| **`J4`** | `4G/UART` (6-Pin) | `1=5V`, `2=3V3`, `3=GND`, `4=TX (IO43)`, `5=RX (IO44)`, `6=IO17 (PWRKEY)` | Waveshare SIM7600G-H 4G HAT |
| **`J8`** | `EXP_GPIO_8P` (8-Pin Stiftleiste) | `1=GND`, `2=3V3`, `3=IO2 (ADC1)`, `4=IO38`, `5=IO39`, `6=IO40`, `7=IO41`, `8=IO42` | Freie ESP32-S3 Erweiterungs-Stiftleiste (z. B. Tür-Endschalter, Akkuspannung, Sensoren) |
| **`J3`** | `OLED_I2C` (4-Pin) | `1=GND`, `2=3V3`, `3=SCL (IO9)`, `4=SDA (IO8)` | 0,96" / 1,3" SSD1306 I2C-OLED |

---

## PCBWay-Bestellwerte (Rev 2.0 inkl. Stiftleiste `J8`)

Upload-Dateien im Ordner `production/`:
1. **`production/pcbway_gerbers.zip`** (`Size: 96 × 84 mm`, `2 Layers`, `1.6 mm`, `Min Track/Spacing: 6/6 mil`, `Min Hole Size: 0.3 mm`)
2. **`production/pcbway_bom.csv`**
3. **`production/pcbway_centroid_cpl.csv`**

* **PCB Assembly (Turnkey, Top Side):**
  * **Number of Unique Parts:** `46`
  * **Number of SMD Parts:** `72`
  * **Number of BGA/QFN Parts:** `0`
  * **Number of Through-Hole (THT) Parts:** `10` (`J1` Schirmlaschen, `J2`, `J5`, `J6`, `JP1`, `J3`, `J4`, `J7`, `J8`, `BZ1`)
  * **Sensitive parts / China alternatives:** beides `No`
  * **Kommentarfeld (`* Pay attention`):**
    `Single-sided TOP assembly only. Please set C25 as DNP (Do Not Populate). Keep C18, C19, C21, C22, C23, C24 strictly as 500V C0G/NP0 dielectric (no X7R substitutions). Verify polarity/orientation of U1-U6, D1-D6, and Q1-Q5.`
