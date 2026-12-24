// Internet über das Modem: eine TCP-Verbindung (Socket 0) mit den Befehlen aus Kapitel 15 des Handbuchs
//
//   AT+NETOPEN                        Datenverbindung (Kontext 1 mit dem APN)       → +NETOPEN: 0
//   AT+CIPOPEN=0,"TCP","name",443     verbinden                                     → +CIPOPEN: 0,0
//   AT+CIPSEND=0,n                    „>“, dann n Bytes                             → +CIPSEND: 0,n,angenommen
//   +CIPRXGET: 1,0                    Meldung: Es liegen Daten im Modem
//   AT+CIPRXGET=2,0,n                 → +CIPRXGET: 2,0,gelesen,rest, dann die Bytes, dann OK
//   +IPCLOSE: 0,…                     Meldung: Verbindung zu
//
// Holt der ESP32 die Daten selbst ab (AT+CIPRXGET=1), kann nichts verloren gehen, während er rechnet.

#include "modemsms.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

namespace modemsms {

// Meldungen zur Verbindung, sie kommen jederzeit. true: verarbeitet
bool Modem::netzmeldung(const char *z) {
  const auto ab = [z](const char *praefix) -> const char * {
    const size_t n = strlen(praefix);
    return strncasecmp(z, praefix, n) ? nullptr : z + n;
  };
  const char *r;
  if ((r = ab("+CIPRXGET: 1,0"))) {
    da_ = true;
  } else if (ziel_ && (r = ab("+CIPRXGET: 2,0,"))) {
    int n = 0, rest = 0;
    if (sscanf(r, "%d,%d", &n, &rest) == 2 && n > 0 && n <= (int)PAKET) {
      roh_ = (size_t)n;
      roh_lf_ = true;
      rest_ = rest;
    }
  } else if ((r = ab("+CIPSEND: 0,"))) {
    const char *k = strchr(r, ',');
    bestaetigt_ = k ? atoi(k + 1) : -1;
  } else if ((r = ab("+IPCLOSE: 0"))) {
    offen_ = false;
  } else if ((r = ab("+CIPEVENT"))) {  // NETWORK CLOSED UNEXPECTEDLY
    netz_ = offen_ = false;
  } else if (netopen_ == OFFEN && (r = ab("+NETOPEN:"))) {
    netopen_ = atoi(r);
  } else if (netclose_ == OFFEN && (r = ab("+NETCLOSE:"))) {
    netclose_ = atoi(r);
  } else if (cipopen_ == OFFEN && (r = ab("+CIPOPEN: 0,"))) {
    cipopen_ = atoi(r);
  } else if (cipclose_ == OFFEN && (r = ab("+CIPCLOSE: 0,"))) {
    cipclose_ = atoi(r);
  } else {
    return false;
  }
  return true;
}

// Beim Warten auf eine Meldung ab und zu fragen, ob das Modem noch da ist: Startet es gerade jetzt neu, kommt
// sie nie. false: Es ist weg oder hat neu gestartet
bool Modem::nachfragen(uint32_t &zuletzt) {
  if (l.ms() - zuletzt < NACHFRAGEN_MS) return true;
  if (!antwortet(3)) {
    scheitern("Modem antwortet nicht mehr");
    return false;
  }
  zuletzt = l.ms();
  return !neustart_;
}

bool Modem::code_abwarten(const int &code, uint32_t wartezeit_ms) {
  const uint32_t t0 = l.ms();
  for (uint32_t gefragt = t0;; l.ruhen(2)) {
    pruefen();
    if (code != OFFEN) return true;
    if (l.ms() - t0 >= wartezeit_ms || neustart_ || !nachfragen(gefragt)) return code != OFFEN;
  }
}

bool Modem::netz_gescheitert(const char *grund) {
  snprintf(netz_fehler_, sizeof netz_fehler_, "%s", grund);
  return false;
}

// ---- Geschwindigkeit der UART

void Modem::rate(bool schnell) {
  l.baud(schnell ? BAUD_NETZ : BAUD_START);
  schnell_ = schnell;
}

// Einmal je Start versuchen. Klappt es nicht, geht es mit 115200 Baud langsamer weiter.
// false: Das Modem versteht nichts mehr und startet neu, danach bleibt es langsam.
bool Modem::schneller() {
  if (schnell_ || schnell_versucht_ || nie_schnell_) return true;
  schnell_versucht_ = true;
  if (!l.baud(BAUD_START)) return true;
  char b[24];
  snprintf(b, sizeof b, "AT+IPR=%lu", (unsigned long)BAUD_NETZ);
  if (at(b, 500) == A_FEHLER) return true;  // das OK kommt noch mit der alten Rate oder schon mit der neuen
  rate(true);
  l.ruhen(100);
  int gut = 0;
  for (int i = 0; i < 4; i++) gut += at("AT", 500) == A_OK;
  if (gut >= 3) return true;
  l.hinweis("Modem: 921600 Baud gehen nicht (Kabel zu lang?), es bleibt bei 115200");
  nie_schnell_ = true;
  snprintf(b, sizeof b, "AT+IPR=%lu", (unsigned long)BAUD_START);
  for (int i = 0; i < 3; i++) at(b, 200);
  rate(false);
  l.ruhen(100);
  for (int i = 0; i < 3; i++)
    if (at("AT", 700) == A_OK) return true;
  l.pwr(PWR_AUS_MS);  // die Taste hilft auch, wenn die UART nicht mehr geht
  l.ruhen(5000);
  wechseln(Zustand::AUS);
  return false;
}

// ---- Verbinden und trennen

void Modem::netz_schliessen() {
  netclose_ = OFFEN;
  if (at("AT+NETCLOSE", 10000) == A_OK) code_abwarten(netclose_, 10000);
  netclose_ = 0;
  netz_ = offen_ = da_ = benutzt_ = false;
}

bool Modem::netz_oeffnen() {
  char w[24];
  // Noch offen von vorher, z. B. weil der ESP32 neu gestartet hat? Dann gilt dort nichts mehr
  netopen_ = 0;  // die Antwort auf die Frage ist keine Meldung
  if (at("AT+NETOPEN?") == A_OK && feld("+NETOPEN:", w, sizeof w) && atoi(w) == 1) netz_schliessen();
  if (at("AT+CIPMODE=0") != A_OK || at("AT+CIPRXGET=1") != A_OK)
    return netz_gescheitert("das Modem nimmt die Einstellungen fürs Internet nicht an");
  netopen_ = OFFEN;
  const Antwort a = at("AT+NETOPEN", 10000);
  const bool gut = a == A_OK && code_abwarten(netopen_, 30000) && netopen_ == 0;
  netopen_ = 0;
  if (!gut) {
    if (a == A_ZEIT) antwortet(3);
    return netz_gescheitert("keine Datenverbindung (APN, Guthaben, Empfang?)");
  }
  netz_ = true;
  return true;
}

bool Modem::verbinden(const char *host, uint16_t port) {
  if (z_ != Zustand::BEREIT || neustart_) return netz_gescheitert("Modem noch nicht im Netz");
  trennen();
  if (!schneller()) return netz_gescheitert("Modem startet neu");
  if (!netz_ && !netz_oeffnen()) return false;
  char b[120];
  if (snprintf(b, sizeof b, "AT+CIPOPEN=0,\"TCP\",\"%s\",%u", host, (unsigned)port) >= (int)sizeof b)
    return netz_gescheitert("Adresse des Servers zu lang");
  da_ = false;
  cipopen_ = OFFEN;
  benutzt_ = true;
  const Antwort a = at(b, 10000);
  if (a == A_ZEIT && !antwortet(3)) scheitern("Modem antwortet nicht mehr");
  else if (a != A_FEHLER) code_abwarten(cipopen_, 30000);
  const int code = cipopen_;
  cipopen_ = 0;
  if (code != 0) {
    char g[64];
    if (code == OFFEN) snprintf(g, sizeof g, "Server über das Handynetz nicht erreichbar");
    else snprintf(g, sizeof g, "Server über das Handynetz nicht erreichbar (Fehler %d)", code);
    if (z_ == Zustand::BEREIT && !neustart_) netz_schliessen();  // beim nächsten Mal ganz von vorn
    return netz_gescheitert(g);
  }
  offen_ = true;
  netz_fehler_[0] = '\0';
  geprueft_ = l.ms();
  return true;
}

void Modem::trennen() {
  if (benutzt_ && z_ == Zustand::BEREIT && netz_) {
    const bool noch_offen = offen_;
    cipclose_ = OFFEN;
    if (at("AT+CIPCLOSE=0", 5000) == A_OK && noch_offen) code_abwarten(cipclose_, 5000);
    cipclose_ = 0;
  }
  benutzt_ = offen_ = da_ = false;
}

// ---- Daten

int Modem::holen(uint8_t *p, size_t n) {
  if (z_ != Zustand::BEREIT || !n) return -1;
  pruefen();
  if (!da_) {
    if (!offen_) return -1;
    if (l.ms() - geprueft_ < NACHSEHEN_MS) return 0;
    char w[24];
    const Antwort a = at("AT+CIPRXGET=4,0");
    geprueft_ = l.ms();
    if (a == A_OK && feld("+CIPRXGET: 4,0,", w, sizeof w)) da_ = da_ || atoi(w) > 0;
    else if (a == A_FEHLER) offen_ = false;
    else if (!antwortet(3)) scheitern("Modem antwortet nicht mehr");
    if (!da_) return offen_ ? 0 : -1;
  }
  char b[32];
  ziel_ = p;
  ziel_max_ = n < PAKET ? n : PAKET;
  geholt_ = 0;
  rest_ = 0;
  da_ = false;  // kommt währenddessen eine neue Meldung, bleibt sie gemerkt
  snprintf(b, sizeof b, "AT+CIPRXGET=2,0,%u", (unsigned)ziel_max_);
  const Antwort a = at(b, 5000, false);
  ziel_ = nullptr;
  geprueft_ = l.ms();
  if (a == A_OK && geholt_ && !roh_) {
    da_ = da_ || rest_ > 0;
    return (int)geholt_;
  }
  roh_ = 0;
  if (a == A_FEHLER) return offen_ ? 0 : -1;  // „+IP ERROR: No data“
  offen_ = false;  // unterwegs etwas verloren, damit ist die ganze Verbindung unbrauchbar
  if (a == A_ZEIT && !antwortet(3)) scheitern("Modem antwortet nicht mehr");
  return -1;
}

bool Modem::schicken(const uint8_t *p, size_t n) {
  int voll = 0;
  while (n) {
    pruefen();
    if (z_ != Zustand::BEREIT || !offen_) return false;
    const size_t k = n < PAKET ? n : PAKET;
    char b[32];
    snprintf(b, sizeof b, "AT+CIPSEND=0,%u", (unsigned)k);
    prompt_ = false;
    prompt_suchen_ = true;
    bestaetigt_ = OFFEN;
    senden_roh(b, false);
    const bool prompt = prompt_abwarten(10000);
    prompt_suchen_ = false;
    gesendet_[0] = '\0';
    if (!prompt) {
      wartet_ = false;
      offen_ = false;
      if (ergebnis_ < 0) {  // wartet das Modem doch auf die Bytes, bekommt es sie, sonst verstünde es nichts mehr
        l.schreiben((const char *)p, k);
        l.ruhen(200);
        if (!antwortet(3)) scheitern("Modem antwortet nicht mehr");
      }
      netz_gescheitert("das Modem nimmt keine Daten an");
      return false;
    }
    l.schreiben((const char *)p, k);
    // Erst „OK“, dann „+CIPSEND: 0,<Länge>,<angenommen>“
    const uint32_t t0 = l.ms();
    for (uint32_t seit = 0, gefragt = t0; l.ms() - t0 < 30000; l.ruhen(1)) {
      pruefen();
      if (ergebnis_ == A_FEHLER) break;
      if (bestaetigt_ == OFFEN) {
        if (neustart_ || !nachfragen(gefragt)) break;
        continue;
      }
      if (ergebnis_ >= 0) break;
      if (!seit) seit = l.ms() | 1;
      if (l.ms() - seit > 500) {  // ohne „OK“: Käme es noch, gälte es sonst als Antwort auf das Nächste
        ruhe_abwarten();
        break;
      }
    }
    wartet_ = false;
    if (bestaetigt_ < 0 || ergebnis_ == A_FEHLER || bestaetigt_ > (int)k) {
      offen_ = false;
      netz_gescheitert("Verbindung über das Handynetz abgerissen");
      return false;
    }
    if (!bestaetigt_) {  // Puffer des Modems voll, das Netz ist gerade langsam
      if (++voll > 100) {
        offen_ = false;
        netz_gescheitert("das Handynetz nimmt keine Daten mehr an");
        return false;
      }
      l.ruhen(200);
      continue;
    }
    voll = 0;
    p += bestaetigt_;
    n -= (size_t)bestaetigt_;
  }
  return true;
}

}  // namespace modemsms
