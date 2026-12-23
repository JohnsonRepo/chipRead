"""Schaltung der Steuerplatine (docs/15): Bauteile, Werte, Gehäuse, Netze.

Einzige Quelle für Schaltplan, Platine und Stückliste. Nur Standardbibliothek.
Jedes Bauteil: Referenz, Symbol (Bibliothek:Name), Wert, Footprint, Pin -> Netz,
Hersteller und Teilenummer für PCBWay, Block (für Schaltplan und Platzierung).

Quellen der Werte:
- EM4095: Fact Sheet (Pinbelegung) und Application Note AN404 von EM (CDV2 1-2 nF,
  Teiler auf ca. 4 Vss, CDEC 100 nF, CDC2 10 nF, CAGND 220 nF-1 µF, MOD an VSS,
  höchstens 250 mA Spitze an ANT1/ANT2, DVDD-DVSS 100 nF dicht am Chip).
- AP63203/AP63205: Datenblatt DS41326 (L 3,9/4,7 µH, 10 µF ein, 2 x 22 µF aus, 100 nF BST).
- Kamera: Schaltplan ESP32-S3-EYE V2.2 (FPC 24-polig, AVDD/DOVDD 2,8 V, DVDD 1,5 V).
- Lichtschranken, Hubmagnet, Funk, Bedienung: docs/10.
"""

PROJEKT = "steuerplatine"
TITEL = "Steuerplatine Kastenfalle (EM4095, ESP32-S3, Kamera, LTE)"
REVISION = "0.1"
DATUM = "2026-12-02"

TEILE = []


def teil(ref, sym, wert, fp, pins, block, mpn="", hersteller="", beschreibung="", dnp=False):
    TEILE.append(dict(ref=ref, sym=sym, wert=wert, fp=fp, pins=dict(pins), block=block,
                      mpn=mpn, hersteller=hersteller, beschreibung=beschreibung, dnp=dnp))


# Häufige Bauformen -----------------------------------------------------------
R0603 = "Resistor_SMD:R_0603_1608Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
R2512 = "Resistor_SMD:R_2512_6332Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
XH = "Connector_JST:JST_XH_B{n}B-XH-A_1x{n:02d}_P2.50mm_Vertical"
MKDS2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
HDR = "Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"

# Standardteile (Yageo / Samsung / Murata), Teilenummer aus dem Wert
_R_MPN = {"0": "0R", "4.7": "4R7", "33": "33R", "47": "47R", "68": "68R", "100": "100R",
          "1k": "1K", "4.7k": "4K7", "5.1k": "5K1", "8.2k": "8K2", "10k": "10K",
          "330": "330R", "100k": "100K", "330k": "330K", "1M": "1M"}


def R(ref, wert, a, b, block, fp=R0603, dnp=False, beschreibung=""):
    gr = {R0603: "0603", R1206: "1206", R2512: "2512"}[fp]
    code = _R_MPN.get(wert, wert)
    # Verpackung: 0603 und 1206 auf Papiergurt (R), 2512 nur auf Blistergurt (K). RC2512FR-... gibt es nicht.
    pack = "K" if gr == "2512" else "R"
    mpn = "RC{}F{}-07{}L".format(gr, pack, code)
    teil(ref, "Device:R", wert, fp, {"1": a, "2": b}, block, mpn=mpn, hersteller="Yageo",
         beschreibung=beschreibung or "Widerstand {} 1 %".format(wert), dnp=dnp)


def C(ref, wert, a, b, block, fp=C0603, mpn="", hersteller="", beschreibung="", dnp=False):
    if not mpn:
        tab = {
            ("100nF", C0603): ("CL10B104KB8NNNC", "Samsung", "100 nF 50 V X7R"),
            ("1uF", C0603): ("CL10B105KA8NNNC", "Samsung", "1 µF 25 V X7R"),
            ("10nF", C0603): ("CL10B103KB8NNNC", "Samsung", "10 nF 50 V X7R"),
            ("1uF", C0805): ("CL21B105KBFNNNE", "Samsung", "1 µF 50 V X7R"),
            ("4.7uF", C0805): ("CL21A475KAQNNNE", "Samsung", "4,7 µF 25 V X5R"),
            ("22uF", C0805): ("CL21A226MAQNNNE", "Samsung", "22 µF 25 V X5R"),
            ("10uF", C1206): ("CL31A106KAHNNNE", "Samsung", "10 µF 25 V X5R"),
        }
        mpn, hersteller, beschreibung = tab[(wert, fp)]
    teil(ref, "Device:C", wert, fp, {"1": a, "2": b}, block, mpn=mpn, hersteller=hersteller,
         beschreibung=beschreibung, dnp=dnp)


# =============================================================================
# Versorgung: Akku, Sicherung, Verpolschutz, USB
# =============================================================================
B = "Versorgung"
teil("J1", "Connector:Screw_Terminal_01x02", "AKKU 7,2V", MKDS2,
     {"1": "VBAT_IN", "2": "GND"}, B, "1729128", "Phoenix Contact",
     "Schraubklemme 2-polig 5,08 mm, NP-F-Akkuplatte (1 = +, 2 = -)")
teil("F1", "Device:Fuse", "5A", "Fuse:Fuse_1206_3216Metric", {"1": "VBAT_IN", "2": "VBAT_F"}, B,
     "0466005.NR", "Littelfuse", "Sicherung 5 A flink, 1206")
teil("Q1", "Transistor_FET:Q_PMOS_GDS", "AOD4185", "Package_TO_SOT_SMD:TO-252-2",
     {"1": "Q1_G", "2": "VBAT_F", "3": "VBAT"}, B, "AOD4185", "Alpha & Omega",
     "P-MOSFET -40 V -40 A, Verpolschutz")
R("R1", "10k", "Q1_G", "GND", B)
teil("D1", "Diode:SMAJ10A", "SMAJ10A", "Diode_SMD:D_SMA", {"1": "VBAT", "2": "GND"}, B,
     "SMAJ10A", "Littelfuse", "TVS-Diode 10 V unidirektional")
teil("C1", "Device:C_Polarized", "100uF 25V", "Capacitor_SMD:CP_Elec_6.3x7.7",
     {"1": "VBAT", "2": "GND"}, B, "EEE-FK1E101XP", "Panasonic", "Elko 100 µF 25 V")  # XP = 6,3 × 7,7 mm, P wäre 8 × 6,2 (PCBWay 19.12.2026)
# SMA-Schottky: das SS34 von onsemi ist SMC und passt nicht auf D_SMA (PCBWay 19.12.2026)
teil("D2", "Diode:SS34", "MBRA340T3G", "Diode_SMD:D_SMA", {"1": "VBAT", "2": "VBUS"}, B,
     "MBRA340T3G", "onsemi", "Schottky 40 V 3 A, USB speist VBAT (Tischbetrieb)")
R("R2", "1M", "VBAT", "VBAT_ADC", B, beschreibung="Akkuteiler oben")
R("R3", "330k", "VBAT_ADC", "GND", B, beschreibung="Akkuteiler unten")
C("C2", "100nF", "VBAT_ADC", "GND", B)
for i, net in enumerate(["VBAT", "+3V3", "GND", "5V_LESER", "5V_MODEM"], start=1):
    teil("TP{}".format(i), "Connector:TestPoint", net, "TestPoint:TestPoint_Pad_D1.5mm",
         {"1": net}, B, beschreibung="Messpunkt " + net)

# 3,3 V immer an (AP63203) -----------------------------------------------------
B = "3,3 V"
teil("U1", "Regulator_Switching:AP63203WU", "AP63203WU-7", "Package_TO_SOT_SMD:TSOT-23-6",
     {"1": "+3V3", "2": "VBAT", "3": "VBAT", "4": "GND", "5": "SW_3V3", "6": "BST_3V3"}, B,
     "AP63203WU-7", "Diodes Inc.", "Step-down 3,3 V 2 A, 22 µA Ruhestrom")
C("C3", "10uF", "VBAT", "GND", B, fp=C1206)
C("C4", "100nF", "VBAT", "GND", B)
C("C5", "100nF", "BST_3V3", "SW_3V3", B)
teil("L1", "Device:L", "4.7uH", "Inductor_SMD:L_Bourns-SRN4018", {"1": "SW_3V3", "2": "+3V3"}, B,
     "SRN4018-4R7M", "Bourns", "Speicherdrossel 4,7 µH (Datenblatt 3,9 µH, 2,2-10 µH zulässig)")
C("C6", "22uF", "+3V3", "GND", B, fp=C0805)
C("C7", "22uF", "+3V3", "GND", B, fp=C0805)

# 5 V für das Modem (AP63205, EN vom ESP32) -----------------------------------
B = "5 V Modem"
teil("U2", "Regulator_Switching:AP63205WU", "AP63205WU-7", "Package_TO_SOT_SMD:TSOT-23-6",
     {"1": "5V_MODEM", "2": "MODEM_EN", "3": "VBAT", "4": "GND", "5": "SW_5V", "6": "BST_5V"}, B,
     "AP63205WU-7", "Diodes Inc.", "Step-down 5 V 2 A, EN vom ESP32")
R("R4", "100k", "MODEM_EN", "GND", B, beschreibung="EN aus beim Start")
C("C8", "10uF", "VBAT", "GND", B, fp=C1206)
C("C9", "100nF", "VBAT", "GND", B)
C("C10", "100nF", "BST_5V", "SW_5V", B)
teil("L2", "Device:L", "4.7uH", "Inductor_SMD:L_Bourns_SRN6045TA", {"1": "SW_5V", "2": "5V_MODEM"}, B,
     "SRN6045TA-4R7M", "Bourns", "Speicherdrossel 4,7 µH, für Sendespitzen des Modems")
C("C11", "22uF", "5V_MODEM", "GND", B, fp=C0805)
C("C12", "22uF", "5V_MODEM", "GND", B, fp=C0805)
teil("C13", "Device:C_Polarized", "1000uF 10V", "Capacitor_SMD:CP_Elec_10x10.5",
     {"1": "5V_MODEM", "2": "GND"}, B, "EEE-FK1A102P", "Panasonic",
     "Elko 1000 µF 10 V low ESR, Sendespitzen des Modems (docs/10)")

# 5 V für den Leser (LDO, kein Schaltregler) -----------------------------------
B = "5 V Leser"
teil("U3", "Regulator_Linear:MCP1703Ax-500xxDB", "MCP1703A-5002E/DB",
     "Package_TO_SOT_SMD:SOT-223-3_TabPin2", {"1": "VBAT", "2": "GND", "3": "5V_LESER"}, B,
     "MCP1703A-5002E/DB", "Microchip", "LDO 5 V 250 mA, 2 µA Ruhestrom, bis 16 V")
C("C14", "1uF", "VBAT", "GND", B, fp=C0805)
C("C15", "4.7uF", "5V_LESER", "GND", B, fp=C0805)
C("C16", "100nF", "5V_LESER", "GND", B)

# =============================================================================
# Leser: EM4095
# =============================================================================
B = "Leser EM4095"
teil("FB1", "Device:FerriteBead_Small", "600R", "Inductor_SMD:L_0805_2012Metric",
     {"1": "5V_LESER", "2": "+5VD"}, B, "BLM21PG601SN1D", "Murata", "Ferrit 600 Ω, DVDD des EM4095")
C("C17", "100nF", "+5VD", "GND", B, beschreibung="DVDD-DVSS, dicht am EM4095 (AN404)")
C("C18", "4.7uF", "+5VD", "GND", B, fp=C0805)
R("R6", "4.7", "5V_LESER", "+5VA", B, beschreibung="Filter VDD des EM4095")
C("C19", "100nF", "+5VA", "GND", B)
C("C20", "4.7uF", "+5VA", "GND", B, fp=C0805)
# Bestellnummer ...16B = Gurt (lieferbar), ...16A = Stange (schlecht lieferbar), gleicher Chip.
teil("U4", "Steuerplatine:EM4095", "EM4095HMSO16B", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
     {"1": "GND", "2": "EM_CLK", "3": "EM_ANT1", "4": "+5VD", "5": "GND", "6": "ANT_RET",
      "7": "+5VA", "8": "EM_DEMIN", "9": "EM_CDO", "10": "EM_CDI", "11": "EM_AGND", "12": "GND",
      "13": "EM_DEMOUT", "14": "EM_SHD", "15": "EM_FCAP", "16": "EM_DC2"}, B,
     "EM4095HMSO16B", "EM Microelectronic", "RFID-Leser 100-150 kHz, MOD fest an VSS (AN404)")
C("C21", "100nF", "EM_CDO", "EM_CDI", B, beschreibung="CDEC")
C("C22", "1uF", "EM_AGND", "GND", B, beschreibung="CAGND (AN404: 220 nF bis 1 µF)")
C("C23", "10nF", "EM_DC2", "GND", B, beschreibung="CDC2")
C("C24", "10nF", "EM_FCAP", "GND", B, beschreibung="CFCAP")
R("R7", "47", "EM_ANT1", "ANT_A", B, fp=R2512, beschreibung="Vorwiderstand Antenne (2 x 47 = 23,5 Ω)")
R("R8", "47", "EM_ANT1", "ANT_A", B, fp=R2512, beschreibung="Vorwiderstand Antenne (2 x 47 = 23,5 Ω)")
# Kein Klemmstecker für die Spule: Der Kupferlackdraht (ca. 0,3 mm, 0,07 mm²) liegt unter dem
# Mindestquerschnitt der Schraubklemme (0,14 mm²). Lötaugen mit Zugentlastungsloch, angeschlossen
# wird eine verdrillte Litze 0,25-0,5 mm² (an der Spule angelötet) oder der Draht selbst.
teil("J2", "Connector_Generic:Conn_01x02", "SPULE",
     "Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.1mm_Relief", {"1": "ANT_A", "2": "ANT_HV"}, B,
     "", "", "Lötanschluss Eingangsspule (570 µH) mit Zugentlastung, Pin 2 bis ca. 170 Vss")
# Schwingkreis: CRES zwischen heißem Ende und ANT2. Eingangsspule 570 µH (gemessen 02.12.2026):
# C = 1/((2π·134,2 kHz)²·570 µH) = 2467 pF. Davon 27 pF aus dem Teiler CDV1/CDV2 und ca. 15 pF
# Streukapazität (Leitungen, Klemme, Spule, geschätzt) -> CRES ca. 2425 pF = 2,2 nF + 220 pF.
# Ohne Streukapazität ergibt das 134,8 kHz. Feinabgleich mit C27-C31, eingebaut nachmessen.
C("C25", "2.2nF", "ANT_HV", "ANT_RET", B, fp=C1206, mpn="C1206C222JCGACTU", hersteller="KEMET",
  beschreibung="CRES 2,2 nF C0G 500 V")
C("C26", "220pF", "ANT_HV", "ANT_RET", B, fp=C1206, mpn="C1206C221JCGACTU", hersteller="KEMET",
  beschreibung="CRES 220 pF C0G 500 V")
for ref in ("C27", "C28", "C29"):
    C(ref, "DNP", "ANT_HV", "ANT_RET", B, fp=C1206, mpn="C0G 500 V nach Abgleich", hersteller="-",
      beschreibung="Abgleich, frei (C0G 1206 500 V)", dnp=True)
for ref in ("C30", "C31"):
    teil(ref, "Device:C", "DNP", "Capacitor_THT:C_Rect_L7.2mm_W3.0mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
         {"1": "ANT_HV", "2": "ANT_RET"}, B, "FKP2 630 V nach Abgleich", "WIMA",
         "Abgleich, frei (Folie, von Hand lötbar)", dnp=True)
# CDV1: DEMOD_IN darf höchstens ca. 4 Vss haben (VSS+0,5 bis VDD-0,5 V, AN403/AN404). Der
# Vorwiderstand begrenzt die Spannung an der Spule auf höchstens ca. 210 Vss (auch bei sehr kleinem
# Spulenwiderstand), mit 27 pF / 1,5 nF (Teiler 1:57) kommen dann 3,7 Vss an, bei 170 Vss 3,0 Vss.
C("C32", "27pF", "ANT_HV", "EM_DEMIN", B, fp=C1206, mpn="CC1206JRNPOBBN270", hersteller="Yageo",
  beschreibung="CDV1 27 pF C0G 500 V (bis ca. 210 Vss -> 3,7 Vss)")
C("C33", "1.5nF", "EM_DEMIN", "GND", B, mpn="GRM1885C1H152JA01D", hersteller="Murata",
  beschreibung="CDV2 1,5 nF C0G 50 V")
# SHD: Inverter, damit das Feld bei Reset und im Tiefschlaf aus ist
teil("Q2", "Transistor_FET:2N7002", "2N7002", SOT23, {"1": "LESER_EIN", "2": "GND", "3": "EM_SHD"}, B,
     "2N7002LT1G", "onsemi", "SHD-Treiber: GPIO 11 High = Feld an")
R("R9", "10k", "EM_SHD", "5V_LESER", B, beschreibung="SHD hoch = Schlaf (Feld aus)")
R("R10", "100k", "LESER_EIN", "GND", B)
# 5-V-Ausgänge auf 3,3 V teilen
R("R11", "4.7k", "EM_DEMOUT", "DEMOD_3V3", B)
R("R12", "8.2k", "DEMOD_3V3", "GND", B)
R("R13", "4.7k", "EM_CLK", "CLK_3V3", B)
R("R14", "8.2k", "CLK_3V3", "GND", B)
teil("JP1", "Jumper:SolderJumper_3_Bridged12", "EM/MODUL",
     "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm",
     {"1": "DEMOD_3V3", "2": "LESER_RX", "3": "MODUL_RX"}, B,
     beschreibung="Lötbrücke: 1-2 EM4095 (Standard), 2-3 fertiges Lesemodul")
teil("J10", "Connector_Generic:Conn_01x03", "LESEMODUL", HDR.format(n=3),
     {"1": "5V_LESER", "2": "GND", "3": "MODUL_TX"}, B, "61300311121", "Würth",
     "Rückfallebene: fertiges Lesemodul (5 V, GND, TX)", dnp=True)
R("R15", "4.7k", "MODUL_TX", "MODUL_RX", B)
R("R16", "8.2k", "MODUL_RX", "GND", B)
teil("TP6", "Connector:TestPoint", "EM_CLK", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "EM_CLK"}, B,
     beschreibung="Messpunkt RDY/CLK")
teil("TP7", "Connector:TestPoint", "EM_DEMOUT", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "EM_DEMOUT"}, B,
     beschreibung="Messpunkt DEMOD_OUT")

# =============================================================================
# ESP32-S3
# =============================================================================
B = "ESP32-S3"
teil("U5", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8R2", "RF_Module:ESP32-S3-WROOM-1",
     {"1": "GND", "2": "+3V3", "3": "ESP_EN", "4": "VBAT_ADC", "5": "LS_PULS", "6": "MAG_EIN",
      "7": "TASTER", "8": "I2C_SCL", "9": "MODEM_TX", "10": "MODEM_RX", "11": "CAM_HREF",
      "12": "CAM_EIN", "13": "USB_DN", "14": "USB_DP", "15": "LS_HINTEN", "16": "FUNK_D0",
      "17": "MODEM_RI", "18": "MODEM_EN", "19": "LESER_EIN", "20": "LESER_RX", "21": "CLK_3V3",
      "22": "I2C_SDA", "23": "CAM_XCLK_MCU", "24": "CAM_PCLK", "25": "CAM_VSYNC", "26": None,
      "27": "BOOT", "28": "CAM_Y2", "29": "CAM_Y3", "30": "CAM_Y4", "31": "CAM_Y5", "32": "CAM_Y6",
      "33": "CAM_Y7", "34": "CAM_Y8", "35": "CAM_Y9", "36": "CAM_SIOC", "37": "CAM_SIOD",
      "38": "LS_EINGANG", "39": "LS_TUER", "40": "GND", "41": "GND"}, B,
     "ESP32-S3-WROOM-1-N8R2", "Espressif",
     "WLAN/BLE-Modul, 8 MB Flash, 2 MB Quad-PSRAM (GPIO 35-37 frei)")
C("C34", "22uF", "+3V3", "GND", B, fp=C0805)
C("C35", "100nF", "+3V3", "GND", B)
R("R17", "10k", "ESP_EN", "+3V3", B)
C("C36", "1uF", "ESP_EN", "GND", B)
teil("SW1", "Switch:SW_Push", "RESET", "Button_Switch_SMD:SW_SPST_B3U-1000P",
     {"1": "ESP_EN", "2": "GND"}, B, "B3U-1000P", "Omron", "Taster Reset")
R("R18", "10k", "BOOT", "+3V3", B)
teil("SW2", "Switch:SW_Push", "BOOT", "Button_Switch_SMD:SW_SPST_B3U-1000P",
     {"1": "BOOT", "2": "GND"}, B, "B3U-1000P", "Omron", "Taster Boot")
teil("J4", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C",
     "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
     {"A1": "GND", "B1": "GND", "A12": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS",
      "B4": "VBUS", "B9": "VBUS", "A5": "USB_CC1", "B5": "USB_CC2", "A6": "USB_DP", "B6": "USB_DP",
      "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None, "SH": "GND"}, B,
     "TYPE-C-31-M-12", "Korean Hroparts", "USB-C zum Flashen und für den Tischbetrieb")
R("R19", "5.1k", "USB_CC1", "GND", B)
R("R20", "5.1k", "USB_CC2", "GND", B)
teil("U6", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "USB_DN", "2": "GND", "3": "USB_DP", "4": "USB_DP", "5": "VBUS", "6": "USB_DN"}, B,
     "USBLC6-2SC6", "STMicroelectronics", "ESD-Schutz USB")
C("C37", "1uF", "VBUS", "GND", B)

# =============================================================================
# Kamera (DVP, FPC 24-polig wie ESP32-S3-EYE)
# =============================================================================
B = "Kamera"
teil("U7", "Regulator_Linear:TLV75528PDBV", "TLV75528PDBVR", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": "+3V3", "2": "GND", "3": "CAM_EIN", "4": None, "5": "CAM_2V8"}, B,
     "TLV75528PDBVR", "Texas Instruments", "LDO 2,8 V für AVDD und DOVDD der Kamera")
teil("U8", "Regulator_Linear:TLV75515PDBV", "TLV75515PDBVR", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": "+3V3", "2": "GND", "3": "CAM_EIN", "4": None, "5": "CAM_DVDD"}, B,
     "TLV75515PDBVR", "Texas Instruments", "LDO 1,5 V für DVDD der Kamera")
R("R21", "100k", "CAM_EIN", "GND", B, beschreibung="Kamera aus bei Reset")
C("C38", "1uF", "+3V3", "GND", B)
C("C39", "1uF", "CAM_2V8", "GND", B)
C("C40", "1uF", "+3V3", "GND", B)
C("C41", "4.7uF", "CAM_DVDD", "GND", B, fp=C0805)
C("C42", "100nF", "CAM_DVDD", "GND", B)
R("R22", "0", "CAM_2V8", "CAM_AVDD", B)
C("C43", "4.7uF", "CAM_AVDD", "GND", B, fp=C0805)
C("C44", "100nF", "CAM_AVDD", "GND", B)
R("R23", "0", "CAM_2V8", "CAM_DOVDD", B)
C("C45", "4.7uF", "CAM_DOVDD", "GND", B, fp=C0805)
C("C46", "100nF", "CAM_DOVDD", "GND", B)
teil("J7", "Connector_Generic_MountingPin:Conn_01x24_MountingPin", "KAMERA FPC24",
     "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal",
     {"1": None, "2": "GND", "3": "CAM_SIOD", "4": "CAM_AVDD", "5": "CAM_SIOC", "6": "CAM_RESET",
      "7": "CAM_VSYNC", "8": "CAM_PWDN", "9": "CAM_HREF", "10": "CAM_DVDD", "11": "CAM_DOVDD",
      "12": "CAM_Y9", "13": "CAM_XCLK", "14": "CAM_Y8", "15": "GND", "16": "CAM_Y7",
      "17": "CAM_PCLK", "18": "CAM_Y6", "19": "CAM_Y2", "20": "CAM_Y5", "21": "CAM_Y3",
      "22": "CAM_Y4", "23": None, "24": None, "MP": "GND"}, B,
     "FH12-24S-0.5SH(55)", "Hirose",
     "FPC 24-polig 0,5 mm, Belegung wie ESP32-S3-EYE (OV2640/OV5640)")
R("R24", "4.7k", "CAM_SIOD", "CAM_DOVDD", B)
R("R25", "4.7k", "CAM_SIOC", "CAM_DOVDD", B)
R("R26", "10k", "CAM_RESET", "CAM_DOVDD", B)
R("R27", "10k", "CAM_PWDN", "GND", B)
R("R28", "33", "CAM_XCLK_MCU", "CAM_XCLK", B)
# Hauptkamera: OV7725-Modul mit M12-Objektiv an einer 2x9-Stiftleiste (Belegung der üblichen
# OV7670/OV7725-Module, Paar 1/2 = 3,3 V/GND). Der FPC-Stecker J7 bleibt als Reserve für
# ESP32-Kameramodule (OV2640/OV5640); immer nur eine Kamera stecken.
teil("J15", "Connector_Generic:Conn_02x09_Odd_Even", "KAMERA OV7725",
     "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Vertical",
     {"1": "CAM_3V3", "2": "GND", "3": "CAM_SIOC", "4": "CAM_SIOD", "5": "CAM_VSYNC", "6": "CAM_HREF",
      "7": "CAM_PCLK", "8": "CAM_XCLK", "9": "CAM_Y9", "10": "CAM_Y8", "11": "CAM_Y7", "12": "CAM_Y6",
      "13": "CAM_Y5", "14": "CAM_Y4", "15": "CAM_Y3", "16": "CAM_Y2", "17": "CAM_RESET", "18": "CAM_PWDN"},
     B, "61301821121", "Würth",
     "Kamera OV7725 (2x9, 3V3 GND SIOC SIOD VSYNC HREF PCLK XCLK D7..D0 RESET PWDN)")
# 3,3 V für das OV7725-Modul, mit GPIO 8 (CAM_EIN) geschaltet, Anlauf ca. 1 ms
teil("Q9", "Transistor_FET:AO3401A", "AO3401A", SOT23, {"1": "CAM_3V3_G", "2": "+3V3", "3": "CAM_3V3"}, B,
     "AO3401A", "Alpha & Omega", "Schalter 3,3 V für das Kameramodul")
teil("Q10", "Transistor_FET:2N7002", "2N7002", SOT23, {"1": "CAM_EIN", "2": "GND", "3": "CAM_3V3_N"}, B,
     "2N7002LT1G", "onsemi", "Treiber für Q9")
R("R65", "100k", "CAM_3V3_G", "+3V3", B, beschreibung="Kamera-3,3 V aus beim Start")
R("R66", "10k", "CAM_3V3_N", "CAM_3V3_G", B)
C("C54", "100nF", "CAM_3V3_G", "+3V3", B, beschreibung="Sanfter Anlauf (ca. 1 ms)")
C("C55", "4.7uF", "CAM_3V3", "GND", B, fp=C0805)
teil("J8", "Connector_Generic:Conn_01x02", "IR-STRAHLER", XH.format(n=2),
     {"1": "VBAT", "2": "IR_K"}, B, "B2B-XH-A(LF)(SN)", "JST", "IR-Strahler 940 nm (VBAT, geschaltet nach GND)")
teil("Q3", "Transistor_FET:AO3400A", "AO3400A", SOT23, {"1": "IR_G", "2": "GND", "3": "IR_K"}, B,
     "AO3400A", "Alpha & Omega", "Schalter IR-Strahler")
R("R29", "100", "IR_EIN", "IR_G", B)
R("R30", "100k", "IR_G", "GND", B)

# =============================================================================
# Modem: SIM7600G-H-HAT direkt am ESP32
# =============================================================================
B = "Modem"
teil("J5", "Connector_Generic:Conn_01x10", "MODEM", XH.format(n=10),
     {"1": "5V_MODEM", "2": "5V_MODEM", "3": "GND", "4": "GND", "5": "HAT_RXD", "6": "HAT_TXD",
      "7": "HAT_RI", "8": "HAT_PWR", "9": "HAT_DTR", "10": "+3V3"}, B,
     "B10B-XH-A(LF)(SN)", "JST", "SIM7600G-H-HAT: 5 V, GND, UART, RI, PWR, DTR, 3,3 V")
R("R31", "1k", "MODEM_TX", "HAT_RXD", B)
R("R32", "1k", "HAT_TXD", "MODEM_RX", B)
R("R33", "1k", "HAT_RI", "MODEM_RI", B)
R("R34", "100k", "MODEM_RI", "+3V3", B)
R("R35", "1k", "MODEM_PWR", "HAT_PWR", B)
R("R36", "100k", "HAT_PWR", "GND", B)
R("R37", "1k", "MODEM_DTR", "HAT_DTR", B)

# =============================================================================
# Lichtschranken T (Tür), A (Eingang), hinten
# =============================================================================
B = "Lichtschranken"
teil("J6", "Connector_Generic:Conn_01x04", "LS SENDER", XH.format(n=4),
     {"1": "LED_T", "2": "LED_A", "3": "LED_H", "4": "LS_K"}, B, "B4B-XH-A(LF)(SN)", "JST",
     "IR-LEDs T, A, hinten (Anoden), 4 = gemeinsame Kathoden")
R("R38", "68", "VBAT", "LED_T", B, fp=R1206)
R("R39", "68", "VBAT", "LED_A", B, fp=R1206)
R("R40", "68", "VBAT", "LED_H", B, fp=R1206)
teil("Q4", "Transistor_FET:AO3400A", "AO3400A", SOT23, {"1": "LS_G", "2": "GND", "3": "LS_K"}, B,
     "AO3400A", "Alpha & Omega", "Pulsschalter IR-LEDs")
C("C47", "100nF", "LS_PULS", "LS_G", B, beschreibung="Kopplung: LEDs höchstens ca. 1 ms an, auch wenn GPIO 5 hängt")
R("R41", "10k", "LS_G", "GND", B)
teil("J13", "Connector_Generic:Conn_01x05", "LS EMPFAENGER", XH.format(n=5),
     {"1": "V_SENS", "2": "RX_T", "3": "RX_A", "4": "RX_H", "5": "GND"}, B, "B5B-XH-A(LF)(SN)", "JST",
     "Fototransistoren: Kollektor an V_SENS, Emitter an RX_x")
R("R42", "4.7k", "RX_T", "GND", B, beschreibung="Lastwiderstand (im Versuch 2,2-10 kΩ)")
R("R43", "4.7k", "RX_A", "GND", B, beschreibung="Lastwiderstand (im Versuch 2,2-10 kΩ)")
R("R44", "4.7k", "RX_H", "GND", B, beschreibung="Lastwiderstand (im Versuch 2,2-10 kΩ)")
R("R45", "1k", "RX_T", "LS_TUER", B)
R("R46", "1k", "RX_A", "LS_EINGANG", B)
R("R47", "1k", "RX_H", "LS_HINTEN", B)
C("C48", "10nF", "LS_TUER", "GND", B)
C("C49", "10nF", "LS_EINGANG", "GND", B)
C("C50", "10nF", "LS_HINTEN", "GND", B)
teil("Q5", "Transistor_FET:AO3401A", "AO3401A", SOT23, {"1": "SENS_G", "2": "+3V3", "3": "V_SENS"}, B,
     "AO3401A", "Alpha & Omega", "Sensorschiene ein (Empfänger)")
R("R48", "100k", "SENS_G", "+3V3", B, beschreibung="Sensorschiene aus beim Start")

# =============================================================================
# Bedienung: Taster mit Leuchtring, AUTO/FUNK, Türkontakt, 433 MHz, Status-LED
# =============================================================================
B = "Bedienung"
teil("J9", "Connector_Generic:Conn_01x04", "TASTER", XH.format(n=4),
     {"1": "+3V3", "2": "TASTER_IN", "3": "RING_A", "4": "RING_K"}, B, "B4B-XH-A(LF)(SN)", "JST",
     "Taster Scharf (1-2) und Leuchtring (3 +, 4 -)")
R("R49", "1k", "TASTER_IN", "TASTER", B)
R("R50", "100k", "TASTER", "GND", B)
C("C51", "100nF", "TASTER", "GND", B)
# 330 Ω: Ring ohne eigenen Vorwiderstand höchstens ca. 20 mA (8,4 V), Ring für 3-6 V ca. 9 mA.
R("R51", "330", "VBAT", "RING_A", B, fp=R1206,
  beschreibung="Vorwiderstand Leuchtring (für LED mit und ohne eigenen Vorwiderstand)")
teil("Q6", "Transistor_FET:2N7002", "2N7002", SOT23, {"1": "RING_EIN", "2": "GND", "3": "RING_K"}, B,
     "2N7002LT1G", "onsemi", "Schalter Leuchtring")
R("R52", "100k", "RING_EIN", "GND", B)
teil("J11", "Connector_Generic:Conn_01x04", "SCHALTER", XH.format(n=4),
     {"1": "+3V3", "2": "FUNK_3V3", "3": "TUER_KONTAKT", "4": "GND"}, B, "B4B-XH-A(LF)(SN)", "JST",
     "Kippschalter AUTO/FUNK (1-2 zu = FUNK), Türkontakt (3-4 zu = Tür zu)")
R("R53", "100k", "FUNK_3V3", "GND", B)
R("R54", "10k", "FUNK_3V3", "EXP_FUNK", B)
R("R55", "1k", "TUER_KONTAKT", "EXP_TUER", B)
R("R56", "100k", "EXP_TUER", "+3V3", B)
teil("J12", "Connector_Generic:Conn_01x03", "433MHZ", HDR.format(n=3),
     {"1": "FUNK_3V3", "2": "FUNK_D0_RAW", "3": "GND"}, B, "61300311121", "Würth",
     "433-MHz-Empfänger (RX480E): VCC nur in FUNK, D0, GND")
R("R57", "1k", "FUNK_D0_RAW", "FUNK_D0", B)
R("R58", "100k", "FUNK_D0", "GND", B)
teil("D3", "Device:LED", "GRUEN", "LED_SMD:LED_0805_2012Metric", {"1": "GND", "2": "LED_STAT_A"}, B,
     "LTST-C170KGKT", "Lite-On", "Status-LED im Gehäuse")
R("R59", "1k", "STATUS_EIN", "LED_STAT_A", B)

# =============================================================================
# Port-Expander
# =============================================================================
B = "Port-Expander"
teil("U9", "Interface_Expansion:TCA9535PWR", "TCA9535PWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm",
     {"1": "EXP_INT", "2": "GND", "3": "GND", "4": "RING_EIN", "5": "IR_EIN", "6": "MODEM_PWR",
      "7": "MODEM_DTR", "8": "SENS_G", "9": "STATUS_EIN", "10": "EXP_P06", "11": "EXP_P07",
      "12": "GND", "13": "EXP_FUNK", "14": "EXP_TUER", "15": "EXP_P12", "16": "EXP_P13",
      "17": None, "18": None, "19": None, "20": None, "21": "GND", "22": "I2C_SCL", "23": "I2C_SDA",
      "24": "+3V3"}, B, "TCA9535PWR", "Texas Instruments", "I²C-Port-Expander 16 Bit, Adresse 0x20")
R("R60", "10k", "EXP_INT", "+3V3", B)
R("R61", "4.7k", "I2C_SDA", "+3V3", B)
R("R62", "4.7k", "I2C_SCL", "+3V3", B)
C("C52", "100nF", "+3V3", "GND", B)
teil("J14", "Connector_Generic:Conn_01x06", "RESERVE", HDR.format(n=6),
     {"1": "+3V3", "2": "GND", "3": "EXP_P06", "4": "EXP_P07", "5": "EXP_P12", "6": "EXP_P13"}, B,
     "61300611121", "Würth", "Freie Pins des Expanders", dnp=True)

# =============================================================================
# Hubmagnet
# =============================================================================
B = "Hubmagnet"
teil("J3", "Connector:Screw_Terminal_01x02", "HUBMAGNET", MKDS2, {"1": "VBAT", "2": "MAG_K"}, B,
     "1729128", "Phoenix Contact", "Hubmagnet 6 V (1 = +, 2 = geschaltet)")
teil("D4", "Diode:SS34", "MBRA340T3G", "Diode_SMD:D_SMA", {"1": "VBAT", "2": "MAG_K"}, B,
     "MBRA340T3G", "onsemi", "Freilaufdiode")
teil("Q7", "Transistor_FET:AO3400A", "AO3400A", SOT23, {"1": "MAG_G", "2": "GND", "3": "MAG_K"}, B,
     "AO3400A", "Alpha & Omega", "Hubmagnet (zwei parallel)")
teil("Q8", "Transistor_FET:AO3400A", "AO3400A", SOT23, {"1": "MAG_G", "2": "GND", "3": "MAG_K"}, B,
     "AO3400A", "Alpha & Omega", "Hubmagnet (zwei parallel)")
R("R63", "100", "MAG_EIN", "MAG_G", B)
R("R64", "100k", "MAG_G", "GND", B, beschreibung="Magnet aus beim Start, Schlafen, Neustart")
teil("C53", "Device:C_Polarized", "470uF 16V", "Capacitor_SMD:CP_Elec_8x10.5",
     {"1": "VBAT", "2": "GND"}, B, "EEE-FK1C471P", "Panasonic", "Elko 470 µF 16 V am Hubmagneten")

# =============================================================================
# Mechanik
# =============================================================================
B = "Mechanik"
for i in range(1, 5):
    teil("H{}".format(i), "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, B,
         beschreibung="Befestigung M3")
for i in range(1, 4):
    teil("FID{}".format(i), "Mechanical:Fiducial", "Fiducial", "Fiducial:Fiducial_1mm_Mask2mm", {}, B,
         beschreibung="Passermarke für die Bestückung")

# Netzklassen (Breite in mm) ---------------------------------------------------
NETZKLASSEN = {
    "Strom": dict(breite=1.0, abstand=0.2, netze=["VBAT_IN", "VBAT_F", "VBAT", "MAG_K", "5V_MODEM",
                                                   "SW_5V", "IR_K"]),
    "Versorgung": dict(breite=0.5, abstand=0.2, netze=["VBUS", "+3V3", "SW_3V3", "5V_LESER", "+5VD", "+5VA",
                                                        "CAM_2V8", "CAM_AVDD", "CAM_DOVDD", "CAM_DVDD", "CAM_3V3",
                                                        "LS_K", "LED_T", "LED_A", "LED_H", "V_SENS"]),
    "Antenne": dict(breite=0.6, abstand=0.5, netze=["ANT_A", "ANT_HV", "ANT_RET", "EM_ANT1"]),
}


def ohne_bestueckung(t):
    """Teile, die PCBWay nicht bestückt und die nicht in die Stückliste gehören (nur Kupfer/Bohrung)."""
    return (t["sym"].startswith(("Mechanical:", "Jumper:")) or t["sym"] == "Connector:TestPoint"
            or t["fp"].startswith("Connector_Wire:"))


def netze():
    """Netz -> Liste (Referenz, Pin)."""
    n = {}
    for t in TEILE:
        for pin, net in t["pins"].items():
            if net:
                n.setdefault(net, []).append((t["ref"], pin))
    return n


def pruefen():
    """Einfache Prüfungen ohne KiCad: doppelte Referenzen, Netze mit nur einem Pin."""
    refs = [t["ref"] for t in TEILE]
    doppelt = {r for r in refs if refs.count(r) > 1}
    assert not doppelt, doppelt
    allein = {k: v for k, v in netze().items() if len(v) < 2}
    return allein


if __name__ == "__main__":
    allein = pruefen()
    print(len(TEILE), "Teile,", len(netze()), "Netze")
    for k, v in sorted(allein.items()):
        print("Netz mit nur einem Pin:", k, v)
