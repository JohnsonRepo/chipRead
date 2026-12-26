"""Messwerte der Steuerplatine für den Servicebereich der Web-App: lesen, umrechnen, bewerten.

Die Falle schickt Zahlen (POST /falle/messwerte, Namen und Einheiten in WERTE), hier werden daraus Zeilen mit Text,
Bewertung und einem Hinweis, was zu tun ist. Beschreibung in server/README.md „Servicebereich“, woher die Platine
die Werte bekommt, in docs/15 „Servicebereich“.

Alle Grenzen in GRENZEN sind VORLÄUFIG: aus dem Schaltplan und aus Datenblättern abgeleitet, noch an keiner Platine
gemessen. Nach der Inbetriebnahme hier anpassen (docs/06). Verlässlicher ist der Vergleich mit den Sollwerten, die
man nach dem Einbau in der Web-App speichert.
"""

from __future__ import annotations

import math
import re

ZIEL_HZ = 134_200          # FDX-B
TELEGRAMM_BIT = 128        # ein Telegramm, 32 Perioden je Bit: 30,5 ms, also höchstens ca. 32,8 je Sekunde
TELEGRAMME_MAX = ZIEL_HZ / 32 / TELEGRAMM_BIT
TEILER_PF = 27             # CDV1 (C32) liegt mit am Schwingkreis
STREU_PF = 15              # Leiterbahnen, Klemme, Spule: geschätzt (docs/15)
CRES_PF = 2420             # bestückt: C25 2,2 nF + C26 220 pF
C26_PF = 220
CRES_MAX_PF = 20_000

GRENZEN = {                # vorläufig, siehe oben
    "frequenz_ok": 1000, "frequenz_warnung": 3000,            # Abstand zu 134,2 kHz in Hz
    "frequenz_von": 100_000, "frequenz_bis": 150_000,         # Bereich des EM4095
    "frequenz_soll": 1000,                                    # so weit darf sie sich seit dem Einbau verschieben
    "lesequote": 0.75, "pruef_fehler": 0.10,
    "stoer_faktor": 2.0, "stoer_mehr": 50,                    # gegen den Sollwert, je Sekunde
    "reserve_ok": 2.0,                                        # Signal der Lichtschranke durch Schwelle
    "licht_mv": 2500,                                         # Fremdlicht, darüber ist der Empfänger fast am Anschlag
    "signal_soll": 0.6,                                       # weniger als dieser Anteil vom Sollwert: Schmutz, verstellt
    "akku_warnung": 6800, "akku_fehler": 6400,                # mV, 2 Zellen in Reihe
    "last_warnung": 150, "last_fehler": 400,                  # mV Einbruch mit eingeschaltetem Leser
    "tief_warnung": 6300, "tief_fehler": 6000,                # mV, die Platine ist für 6,0 bis 8,4 V gebaut
    "einbruch": 30,                                           # mV beim Magnetpuls, darunter floss kein Strom
    "tuer_ms": 1000, "tuer_soll": 1.5,
    "temp_warnung": 70, "temp_fehler": 85,
}

# Name: kleinster und größter Wert. Alles andere nimmt der Server nicht an.
WERTE = {
    # Leser und Antenne
    "feld": (0, 1),                      # 1 = Leser an (GPIO 11)
    "frequenz": (0, 500_000),            # Hz an RDY/CLK (Zähler, 1 s)
    "telegramme": (0, 40),               # gültige Telegramme je Sekunde
    "pruef_fehler": (0, 1000),           # Telegramme mit falscher Prüfsumme je Sekunde
    "stoer": (0, 1_000_000),             # Flanken an DEMOD_OUT je Sekunde, nur ohne Chip im Feld
    # Lichtschranken, mV am ADC: Signal = LED an minus LED aus
    "ls_tuer": (-3300, 3300), "ls_tuer_licht": (0, 3300), "ls_tuer_schwelle": (1, 3300),
    "ls_eingang": (-3300, 3300), "ls_eingang_licht": (0, 3300), "ls_eingang_schwelle": (1, 3300),
    "ls_hinten": (-3300, 3300), "ls_hinten_licht": (0, 3300), "ls_hinten_schwelle": (1, 3300),
    # Akku, mV
    "akku": (0, 20_000), "akku_last": (0, 20_000), "akku_tief": (0, 20_000),
    # letzte Auslösung, nur in der Meldung direkt danach
    "ausl_einbruch": (0, 20_000),        # mV beim Magnetpuls
    "ausl_tuer_ms": (-1, 60_000),        # Puls bis Türkontakt, -1 = Tür nicht zu
    "ausl_zahl": (0, 10_000_000),
    # Schalter und Eingänge
    "tuer_zu": (0, 1), "schalter_funk": (0, 1), "taster": (0, 1), "funk_d0": (0, 1),
    "expander": (0, 1),                  # TCA9535 antwortet am I²C
    # System
    "starts": (0, 10_000_000), "brownouts": (0, 10_000_000), "laufzeit": (0, 10 ** 10),
    "temp": (-60, 200), "frei_kb": (0, 100_000),
}
GRUENDE = {
    "strom": ("Strom eingeschaltet", "ok"), "update": ("Update der Firmware", "ok"),
    "software": ("von der Firmware ausgelöst", "ok"), "schlaf": ("aus dem Schlaf aufgewacht", "ok"),
    "taste": ("Taste RESET oder Flashen", "ok"),
    "brownout": ("Spannungseinbruch", "fehler"), "watchdog": ("hing fest (Watchdog)", "fehler"),
    "absturz": ("Absturz der Firmware", "fehler"),
}
ANLAESSE = ("live", "start", "taeglich", "ausloesung", "probe")
CHIP_MUSTER = re.compile(r"[0-9]{15}")

# Diese Werte lassen sich als Sollwerte speichern
SOLL = ("frequenz", "stoer", "ls_tuer", "ls_eingang", "ls_hinten", "ausl_einbruch", "ausl_tuer_ms")
SOLL_ALTER_S = 3600        # ältere Messwerte nicht mehr übernehmen, außer die der letzten Auslösung
VERLAUF = ("frequenz", "akku", "akku_tief", "ausl_einbruch", "ausl_tuer_ms", "starts", "temp")
VERLAUF_MAX = 200
EINGAENGE = ("schalter_funk", "tuer_zu", "taster", "funk_d0")   # beim Prüfen sollen beide Stellungen vorkommen


def werte_lesen(kv: dict[str, str]) -> dict:
    """Zahlen aus der Meldung der Falle. Unbekannte Namen und unmögliche Werte fallen weg."""
    werte = {}
    for name, (klein, gross) in WERTE.items():
        try:
            zahl = float(kv[name])
        except (KeyError, ValueError):
            continue
        if math.isfinite(zahl) and klein <= zahl <= gross:
            werte[name] = round(zahl, 2)
    if "chip" in kv and (not kv["chip"] or CHIP_MUSTER.fullmatch(kv["chip"])):
        werte["chip"] = kv["chip"]
    if kv.get("grund") in GRUENDE:
        werte["grund"] = kv["grund"]
    return werte


def soll_aus(werte: dict[str, list], jetzt: float) -> dict:
    """Sollwerte aus den Messwerten {name: [wert, zeit]}. Nur, was frisch ist und gerade etwas taugt."""
    soll = {}
    for name in SOLL:
        wert, zeit = werte.get(name, (None, 0))
        if wert is None or (jetzt - zeit > SOLL_ALTER_S and not name.startswith("ausl_")):
            continue
        if name == "frequenz" and not (GRENZEN["frequenz_von"] <= wert <= GRENZEN["frequenz_bis"]):
            continue
        if name != "stoer" and wert <= 0:
            continue
        soll[name] = wert
    return soll


# --------------------------------------------------------------------------------------------
# Schwingkreis


def induktivitaet_uh(frequenz: float, cres_pf: float) -> float:
    c = (cres_pf + TEILER_PF + STREU_PF) * 1e-12
    return 1 / ((2 * math.pi * frequenz) ** 2 * c) * 1e6


def abgleich_pf(frequenz: float, cres_pf: float) -> float:
    """So viel Kapazität fehlt bis 134,2 kHz (negativ: zu viel). Braucht die Induktivität nicht."""
    return (cres_pf + TEILER_PF + STREU_PF) * ((frequenz / ZIEL_HZ) ** 2 - 1)


def abgleich_text(frequenz: float, cres_pf: float) -> str:
    pf = round(abgleich_pf(frequenz, cres_pf) / 10) * 10
    if not pf:
        return ""
    if pf > 0:
        return f"Zu hoch: ca. {zahl(pf)} pF in C30 oder C31 dazulöten (Folie, 630 V)."
    if cres_pf == CRES_PF and -pf <= C26_PF:
        rest = C26_PF + pf
        return "Zu niedrig: C26 (220 pF) auslöten" + (f", dafür ca. {zahl(rest)} pF in C30." if rest >= 20 else ".")
    return (f"Zu niedrig: ca. {zahl(-pf)} pF weniger bestücken."
            + (" Das ist viel: Hat die Spule zu viele Windungen?" if -pf > C26_PF else ""))


# --------------------------------------------------------------------------------------------
# Texte


def zahl(x: float, stellen: int = 0) -> str:
    text = f"{x:,.{stellen}f}"
    return text.replace(",", "\u00a0").replace(".", ",")   # 12 345,6


def volt(mv: float) -> str:
    return f"{zahl(mv / 1000, 2)} V"


def zeile(titel: str, wert: str, stand: str = "", hinweis: str = "", anteil: float | None = None,
          zeit: float | None = None, haupt: bool = False) -> dict:
    """stand: ok, warnung, fehler oder leer (nur eine Angabe, oder es fehlt noch etwas)."""
    z = {"titel": titel, "wert": wert, "stand": stand, "hinweis": hinweis, "zeit": zeit}
    if anteil is not None:
        z["anteil"] = round(max(0.0, min(1.0, anteil)), 3)
    if haupt:
        z["haupt"] = True
    return z


class Bericht:
    """Zeilen für die Web-App aus den Messwerten {name: [wert, zeit]} einer Falle."""

    def __init__(self, werte: dict[str, list], soll: dict | None = None, cres_pf: float = CRES_PF,
                 gesehen: dict[str, set] | None = None):
        self.roh = werte
        self.soll = soll or {}
        self.cres_pf = cres_pf
        self.gesehen = gesehen or {}

    def w(self, name: str):
        return self.roh[name][0] if name in self.roh else None

    def zeit(self, *namen: str) -> float | None:
        zeiten = [self.roh[n][1] for n in namen if n in self.roh]
        return max(zeiten) if zeiten else None

    def gruppen(self) -> list[dict]:
        alle = [("Antenne und Leser", self.leser()), ("Lichtschranken", self.lichtschranken()),
                ("Akku", self.akku()), ("Letzte Auslösung", self.ausloesung()),
                ("Schalter und Taster", self.eingaenge()), ("Steuerung", self.system())]
        return [{"titel": titel, "zeilen": zeilen} for titel, zeilen in alle if zeilen]

    # ---- Leser

    def leser(self) -> list[dict]:
        f, feld = self.w("frequenz"), self.w("feld")
        if f is None and feld is None:
            return []
        if feld == 0:
            return [zeile("Resonanz", "Leser ist aus", "", "Während einer Messung schaltet die Falle ihn ein.",
                          zeit=self.zeit("feld"), haupt=True)]
        zeilen = [self.frequenz(f)] if f is not None else []
        if f and GRENZEN["frequenz_von"] <= f <= GRENZEN["frequenz_bis"]:
            zeilen.append(zeile("Spule (gerechnet)", f"ca. {zahl(induktivitaet_uh(f, self.cres_pf))} µH", "",
                                zeit=self.zeit("frequenz")))
        zeilen += self.lesequote() + self.stoerung()
        return zeilen

    def frequenz(self, f: float) -> dict:
        g, zeit = GRENZEN, self.zeit("frequenz")
        if not g["frequenz_von"] <= f <= g["frequenz_bis"]:
            return zeile("Resonanz", f"{zahl(f / 1000, 1)} kHz" if f else "kein Takt", "fehler",
                         "Kein Schwingkreis: Spule, Lötstellen an J2 und die Zuleitung prüfen.", zeit=zeit, haupt=True)
        ab = abs(f - ZIEL_HZ)
        stand = "ok" if ab <= g["frequenz_ok"] else "warnung" if ab <= g["frequenz_warnung"] else "fehler"
        hinweise = [] if stand == "ok" else [abgleich_text(f, self.cres_pf)]
        soll = self.soll.get("frequenz")
        if soll and abs(f - soll) > g["frequenz_soll"]:
            stand = "fehler" if abs(f - soll) > g["frequenz_warnung"] else "warnung" if stand == "ok" else stand
            hinweise.insert(0, f"Seit dem Einbau um {zahl(abs(f - soll) / 1000, 1)} kHz "
                               f"{'gestiegen' if f > soll else 'gesunken'} (war {zahl(soll / 1000, 1)}). "
                               "Spule, Lötstellen und Feuchtigkeit prüfen.")
        elif not hinweise:
            hinweise = ["Ziel 134,2 kHz."]
        return zeile("Resonanz", f"{zahl(f / 1000, 2)} kHz", stand, " ".join(h for h in hinweise if h), zeit=zeit,
                     haupt=True)

    def lesequote(self) -> list[dict]:
        t = self.w("telegramme")
        if t is None:
            return []
        zeit, chip, falsch = self.zeit("telegramme"), self.w("chip"), self.w("pruef_fehler")
        if not t and not falsch:
            return [zeile("Lesequote", "kein Chip im Feld", "leer", "Testchip an die Antenne halten.", 0, zeit)]
        quote = min(1.0, t / TELEGRAMME_MAX)
        zeilen = [zeile("Lesequote", f"{zahl(quote * 100)} % ({zahl(t, 1)} je Sekunde)",
                        "ok" if quote >= GRENZEN["lesequote"] else "warnung",
                        f"Chip {chip[:3]}\u00a0{chip[3:]}" if chip else "", quote, zeit)]
        if falsch is not None:
            anteil = falsch / (falsch + t)
            schlecht = anteil > GRENZEN["pruef_fehler"]
            zeilen.append(zeile("Prüfsummenfehler", f"{zahl(anteil * 100)} %", "warnung" if schlecht else "ok",
                                "Der Chip liegt am Rand des Feldes, oder etwas stört." if schlecht else "",
                                zeit=self.zeit("pruef_fehler")))
        return zeilen

    def stoerung(self) -> list[dict]:
        s = self.w("stoer")
        if s is None:
            return []
        soll, zeit = self.soll.get("stoer"), self.zeit("stoer")
        if soll is None:
            return [zeile("Störungen ohne Chip", f"{zahl(s)} je Sekunde", "",
                          "Erst der Vergleich zählt: Sollwert speichern, dann Modem oder Netzteil dazuschalten.",
                          zeit=zeit)]
        mehr = s > soll * GRENZEN["stoer_faktor"] and s - soll > GRENZEN["stoer_mehr"]
        return [zeile("Störungen ohne Chip", f"{zahl(s)} je Sekunde", "warnung" if mehr else "ok",
                      f"Beim Einbau {zahl(soll)}." + (" Modem, Netzteil oder Metall in der Nähe?" if mehr else ""),
                      zeit=zeit)]

    # ---- Lichtschranken

    def lichtschranken(self) -> list[dict]:
        zeilen = []
        for name, titel in (("ls_tuer", "Tür"), ("ls_eingang", "Eingang"), ("ls_hinten", "hinten")):
            signal = self.w(name)
            if signal is None:
                continue
            licht, schwelle, soll = self.w(f"{name}_licht"), self.w(f"{name}_schwelle"), self.soll.get(name)
            text, stand, hinweis, anteil = f"{zahl(max(0, signal))} mV", "", "", None
            if schwelle:
                reserve = max(0.0, signal / schwelle)
                text += f", {zahl(reserve, 1)}-fach"
                anteil = reserve / 4   # Balken voll bei vierfacher Reserve, die Schwelle liegt bei einem Viertel
                if reserve < 1:
                    stand, hinweis = "fehler", "Unterbrochen: Weg frei machen, ausrichten, sonst LED und Kabel prüfen."
                elif reserve < GRENZEN["reserve_ok"]:
                    stand, hinweis = "warnung", "Wenig Reserve: ausrichten oder putzen."
                else:
                    stand = "ok"
            if soll and stand in ("ok", "") and signal < soll * GRENZEN["signal_soll"]:
                stand, hinweis = "warnung", f"Beim Einbau {zahl(soll)} mV: putzen oder neu ausrichten."
            if licht is not None and licht > GRENZEN["licht_mv"]:
                stand, hinweis = "fehler", f"Geblendet: Fremdlicht {zahl(licht)} mV. Sonne oder Lampe abschatten."
            elif licht is not None and not hinweis:
                hinweis = f"Fremdlicht {zahl(licht)} mV"
            zeilen.append(zeile(titel, text, stand, hinweis, anteil, self.zeit(name)))
        return zeilen

    # ---- Akku

    def akku(self) -> list[dict]:
        g, ruhe, last, tief = GRENZEN, self.w("akku"), self.w("akku_last"), self.w("akku_tief")
        zeilen = []
        if ruhe is not None:
            stand = "fehler" if ruhe < g["akku_fehler"] else "warnung" if ruhe < g["akku_warnung"] else "ok"
            zeilen.append(zeile("In Ruhe", volt(ruhe), stand, "Akku laden." if stand != "ok" else "",
                                zeit=self.zeit("akku")))
        if last is not None:
            weg = max(0.0, ruhe - last) if ruhe is not None else 0
            stand = "fehler" if weg > g["last_fehler"] else "warnung" if weg > g["last_warnung"] else "ok"
            zeilen.append(zeile("Mit Leser", volt(last), stand, f"{zahl(weg)} mV weniger als in Ruhe."
                                + (" Schwacher Akku oder schlechter Kontakt." if stand != "ok" else ""),
                                zeit=self.zeit("akku_last")))
        if tief is not None:
            stand = "fehler" if tief < g["tief_fehler"] else "warnung" if tief < g["tief_warnung"] else "ok"
            zeilen.append(zeile("Tiefster Wert", volt(tief), stand, "Seit dem letzten Start."
                                + (" Zu niedrig, die Platine braucht mindestens 6,0 V." if stand != "ok" else ""),
                                zeit=self.zeit("akku_tief")))
        return zeilen

    # ---- Auslösung

    def ausloesung(self) -> list[dict]:
        g, weg, ms, wie_oft = GRENZEN, self.w("ausl_einbruch"), self.w("ausl_tuer_ms"), self.w("ausl_zahl")
        zeilen = []
        if weg is not None:
            soll, stand, hinweis = self.soll.get("ausl_einbruch"), "ok", "Der Magnet zog Strom."
            if weg < g["einbruch"]:
                stand, hinweis = "fehler", "Kein Strom geflossen: Magnet, Kabel und Klemme J3 prüfen."
            elif soll and not 0.5 <= weg / soll <= 2:
                stand, hinweis = "warnung", f"Beim Einbau {zahl(soll)} mV: Akku, Kabel und Magnet prüfen."
            zeilen.append(zeile("Spannungseinbruch", f"{zahl(weg)} mV", stand, hinweis,
                                zeit=self.zeit("ausl_einbruch")))
        if ms is not None:
            soll, stand, hinweis = self.soll.get("ausl_tuer_ms"), "ok", ""
            if ms < 0:
                ohne_strom = weg is not None and weg < g["einbruch"]
                stand, hinweis = "fehler", ("Die Tür fiel nicht: Magnet zuerst prüfen." if ohne_strom else
                                            "Der Magnet zog, aber die Tür fiel nicht: Riegel, Führung und Türkontakt "
                                            "prüfen.")
            elif soll and ms > soll * g["tuer_soll"]:
                stand, hinweis = "warnung", f"Beim Einbau {zahl(soll)} ms: Führung putzen, Tür klemmt."
            elif ms > g["tuer_ms"]:
                stand, hinweis = "warnung", "Ungewöhnlich lang: Läuft die Tür frei?"
            zeilen.append(zeile("Bis die Tür zu ist", f"{zahl(ms)} ms" if ms >= 0 else "nicht zu", stand, hinweis,
                                zeit=self.zeit("ausl_tuer_ms")))
        if wie_oft is not None:
            zeilen.append(zeile("Auslösungen", zahl(wie_oft), "", "", zeit=self.zeit("ausl_zahl")))
        return zeilen

    # ---- Schalter

    def eingaenge(self) -> list[dict]:
        zeilen = []
        if self.w("expander") == 0:
            zeilen.append(zeile("Port-Expander", "antwortet nicht", "fehler",
                                "U9 und I²C prüfen. Schalter und Türkontakt gelten so lange nicht.",
                                zeit=self.zeit("expander")))
        for name, titel, aus, an, tun in (
                ("schalter_funk", "Schalter", "AUTO", "FUNK", "umlegen"),
                ("tuer_zu", "Türkontakt", "Tür offen", "Tür zu", "Tür öffnen und schließen"),
                ("taster", "Taster", "nicht gedrückt", "gedrückt", "einmal drücken"),
                ("funk_d0", "Fernbedienung", "kein Signal", "Signal",
                 "Schalter auf FUNK, Knopf an der Fernbedienung drücken")):
            wert = self.w(name)
            if wert is None or (self.w("expander") == 0 and name in ("schalter_funk", "tuer_zu")):
                continue
            beide = len(self.gesehen.get(name, ())) > 1
            zeilen.append(zeile(titel, an if wert else aus, "ok" if beide else "leer",
                                "Beide Stellungen kamen an." if beide else f"Zum Prüfen: {tun}.",
                                zeit=self.zeit(name)))
        return zeilen

    # ---- System

    def system(self) -> list[dict]:
        zeilen = []
        if self.w("grund"):
            text, stand = GRUENDE[self.w("grund")]
            hinweis = {"brownout": "Akku, Stecker und Leitungen prüfen.",
                       "watchdog": "Firmware melden, Protokoll ansehen.",
                       "absturz": "Firmware melden, Protokoll ansehen."}.get(self.w("grund"), "")
            zeilen.append(zeile("Letzter Neustart", text, stand, hinweis, zeit=self.zeit("grund")))
        if self.w("starts") is not None:
            zeilen.append(zeile("Neustarts", zahl(self.w("starts")), "", zeit=self.zeit("starts")))
        n = self.w("brownouts")
        if n is not None:
            zeilen.append(zeile("Spannungseinbrüche", zahl(n), "warnung" if n else "ok",
                                "So oft startete die Platine deshalb neu." if n else "", zeit=self.zeit("brownouts")))
        t = self.w("temp")
        if t is not None:
            stand = "fehler" if t > GRENZEN["temp_fehler"] else "warnung" if t > GRENZEN["temp_warnung"] else "ok"
            zeilen.append(zeile("Temperatur im Chip", f"{zahl(t)} °C", stand, "Zu warm: Steht die Box in der Sonne?"
                                if stand != "ok" else "", zeit=self.zeit("temp")))
        if self.w("frei_kb") is not None:
            zeilen.append(zeile("Freier Speicher", f"{zahl(self.w('frei_kb'))} kB", "", zeit=self.zeit("frei_kb")))
        return zeilen


def bilanz(gruppen: list[dict]) -> dict:
    alle = [z["stand"] for g in gruppen for z in g["zeilen"]]
    return {"fehler": alle.count("fehler"), "warnung": alle.count("warnung"), "offen": alle.count("leer")}


def verlauf_eintrag(neu: dict, zeit: float, anlass: str) -> dict | None:
    werte = {n: neu[n] for n in VERLAUF if n in neu}
    return {"zeit": zeit, "anlass": anlass, **werte} if werte else None


def verlauf_zeile(e: dict) -> dict:
    teile = []
    if "frequenz" in e:
        teile.append(f"{zahl(e['frequenz'] / 1000, 2)} kHz" if e["frequenz"] else "kein Takt")
    if "akku" in e:
        teile.append(f"Akku {volt(e['akku'])}")
    if "ausl_einbruch" in e:
        teile.append(f"Einbruch {zahl(e['ausl_einbruch'])} mV")
    if "ausl_tuer_ms" in e:
        teile.append(f"Tür zu nach {zahl(e['ausl_tuer_ms'])} ms" if e["ausl_tuer_ms"] >= 0 else "Tür nicht zu")
    if "temp" in e:
        teile.append(f"{zahl(e['temp'])} °C")
    namen = {"live": "Messung", "start": "Start", "taeglich": "Täglich", "ausloesung": "Auslösung",
             "probe": "Probeauslösung"}
    return {"zeit": e["zeit"], "anlass": namen.get(e["anlass"], e["anlass"]), "text": ", ".join(teile)}
