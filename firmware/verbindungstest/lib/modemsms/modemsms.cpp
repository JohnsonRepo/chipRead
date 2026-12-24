#include "modemsms.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include <smsweg.h>

namespace modemsms {

namespace {

bool beginnt(const char *z, const char *praefix) { return strncasecmp(z, praefix, strlen(praefix)) == 0; }

// <stat> aus dem Rest von „+CREG: <n>,<stat>…“
int reg_status(const char *p) {
  const char *k = strchr(p, ',');
  return k ? atoi(k + 1) : -1;
}

// 1 Heimnetz, 5 Roaming, 6 und 7 nur SMS
bool reg_ok(int stat) { return stat == 1 || (stat >= 5 && stat <= 7); }

// Text im nr-ten Paar Anführungszeichen (ab 0)
bool in_anfuehrung(const char *s, int nr, char *aus, size_t n) {
  for (;; nr--) {
    const char *a = strchr(s, '"');
    const char *e = a ? strchr(a + 1, '"') : nullptr;
    if (!e) return false;
    if (nr == 0) {
      snprintf(aus, n, "%.*s", (int)(e - a - 1), a + 1);
      return true;
    }
    s = e + 1;
  }
}

}  // namespace

const char *zustand_text(Zustand z) {
  switch (z) {
    case Zustand::AUS: return "aus";
    case Zustand::STARTET: return "startet";
    case Zustand::EINRICHTEN: return "wird eingerichtet";
    case Zustand::SUCHT_NETZ: return "sucht ein Mobilfunknetz";
    case Zustand::BEREIT: return "im Netz";
    case Zustand::FEHLER: return "Fehler";
  }
  return "?";
}

const char *empfang_text(int csq) {
  if (csq < 0 || csq > 31) return "";
  if (csq < 10) return "schwach";
  if (csq < 15) return "mittel";
  if (csq < 20) return "gut";
  return "sehr gut";
}

void Modem::nummer(const char *n) { snprintf(nummer_, sizeof nummer_, "%s", n); }

void Modem::apn(const char *a, bool fest) {
  snprintf(apn_, sizeof apn_, "%s", a);
  apn_fest_ = fest;
  apn_ok_ = false;
}

// ---------------------------------------------------------------------------------------------
// Zeilen lesen, Befehle senden

void Modem::futtern(int c) {
  letztes_byte_ = l.ms();
  if (roh_) {  // Daten aus dem Internet, beginnen nach dem Zeilenende der Kopfzeile
    if (roh_lf_) {
      roh_lf_ = false;
      if (c == '\n') return;
    }
    if (ziel_ && geholt_ < ziel_max_) ziel_[geholt_++] = (uint8_t)c;
    roh_--;
    return;
  }
  if (c == '\r' || c == '\n') {
    if (len_) zeile_fertig();
    return;
  }
  if (c == 0) return;
  if (c == '>' && !len_ && prompt_suchen_) {  // Prompt, mit oder ohne Zeilenende danach
    prompt_ = true;
    return;
  }
  if (c == ' ' && !len_) return;  // Rest des Prompts, sonst beginnt keine Zeile so
  zeile_[len_++] = (char)c;
  if (len_ == sizeof zeile_ - 1) zeile_fertig();  // überlange Zeile teilen
}

void Modem::zeile_fertig() {
  zeile_[len_] = '\0';
  len_ = 0;
  const char *z = zeile_;
  if (gesendet_[0] && !strcmp(z, gesendet_)) {  // Echo, bis ATE0 gilt
    gesendet_[0] = '\0';
    return;
  }
  l.zeile(z, true);
  if (beginnt(z, "+CMTI:")) {
    neue_sms_ = true;
    return;
  }
  // Im Text einer SMS steht vielleicht dasselbe, dort gilt es nicht
  if (!liste_ && (beginnt(z, "*ATREADY") || !strcmp(z, "RDY"))) {
    neustart_ = true;
    netz_ = offen_ = da_ = false;
    return;
  }
  if (!liste_ && netzmeldung(z)) return;
  if (liste_ && beginnt(z, "+CMGL:")) {  // <Platz>,"<Stand>","<Absender>",…
    char von[24] = "", form[24] = "";
    in_anfuehrung(z, 1, von, sizeof von);
    liste_platz_ = atoi(z + 6);
    liste_eigene_ = nummer_[0] && smsweg::nummer_ordnen(von, form, sizeof form) && !strcmp(form, nummer_);
    if (!liste_eigene_) fremde_++;
    else if (post_n_ < POST) {
      post_platz_[post_n_] = liste_platz_;
      post_[post_n_++].text[0] = '\0';
    } else {
      liste_eigene_ = false;  // der Rest kommt bei der nächsten Abfrage dran
    }
    return;
  }
  const bool ok = !strcmp(z, "OK");
  const bool fehler = !strcmp(z, "ERROR") || beginnt(z, "+CME ERROR") || beginnt(z, "+CMS ERROR");
  if (liste_ && liste_platz_ >= 0 && !fehler) {  // erste Zeile des Textes, auch wenn dort „OK“ steht
    if (liste_eigene_) snprintf(post_[post_n_ - 1].text, sizeof post_[0].text, "%.39s", z);
    liste_platz_ = -1;
    ok_als_text_ = ok;  // oder die SMS war leer, und das war schon das Ende der Liste
    return;
  }
  if (ok || fehler) {
    if (wartet_ && ergebnis_ < 0) {
      ergebnis_ = ok ? A_OK : A_FEHLER;
      snprintf(endzeile_, sizeof endzeile_, "%.63s", z);
    }
    return;
  }
  const size_t n = strlen(z);
  if (wartet_ && !liste_ && alen_ + n + 2 <= sizeof antwort_) {
    memcpy(antwort_ + alen_, z, n);
    alen_ += n;
    antwort_[alen_++] = '\n';
    antwort_[alen_] = '\0';
  }
}

void Modem::pruefen() {
  for (int c; (c = l.lesen()) >= 0;) futtern(c);
}

// Vor jedem Befehl: Was noch hereinkommt, gehört zum vorigen (z. B. eine SMS, in der eine Zeile „OK“
// lautet) und darf nicht als Antwort auf den neuen gelten.
void Modem::ruhe_abwarten() {
  const uint32_t t0 = l.ms();
  pruefen();
  while (l.ms() - letztes_byte_ < 50 && l.ms() - t0 < 1000) {
    l.ruhen(5);
    pruefen();
  }
  len_ = 0;
}

void Modem::senden_roh(const char *befehl, bool ruhe) {
  if (ruhe) ruhe_abwarten();
  else pruefen();
  alen_ = 0;
  antwort_[0] = endzeile_[0] = '\0';
  ergebnis_ = -1;
  wartet_ = true;
  snprintf(gesendet_, sizeof gesendet_, "%s", befehl);
  l.zeile(befehl, false);
  l.schreiben(befehl, strlen(befehl));
  l.schreiben("\r", 1);
}

Modem::Antwort Modem::ende_abwarten(uint32_t wartezeit_ms) {
  const uint32_t t0 = l.ms();
  for (;;) {
    pruefen();
    if (ergebnis_ >= 0 || l.ms() - t0 >= wartezeit_ms) break;
    l.ruhen(2);
  }
  wartet_ = false;
  gesendet_[0] = '\0';
  return ergebnis_ < 0 ? A_ZEIT : (Antwort)ergebnis_;
}

Modem::Antwort Modem::at(const char *befehl, uint32_t wartezeit_ms, bool ruhe) {
  senden_roh(befehl, ruhe);
  return ende_abwarten(wartezeit_ms);
}

bool Modem::prompt_abwarten(uint32_t wartezeit_ms) {
  const uint32_t t0 = l.ms();
  for (;;) {
    pruefen();
    if (prompt_ || ergebnis_ >= 0 || l.ms() - t0 >= wartezeit_ms) break;
    l.ruhen(2);
  }
  return prompt_;
}

bool Modem::antwortet(int versuche) {
  while (versuche-- > 0)
    if (at("AT", 700) != A_ZEIT) return true;
  if (z_ == Zustand::STARTET) return false;  // gerade eingeschaltet: es kommt mit BAUD_START
  // Vielleicht redet es mit der anderen Geschwindigkeit: Der ESP32 oder das Modem hat neu gestartet
  if (!l.baud(schnell_ ? BAUD_START : BAUD_NETZ)) return false;
  schnell_ = !schnell_;
  for (int i = 0; i < 2; i++) {
    if (at("AT", 700) == A_ZEIT) continue;
    if (!schnell_) neustart_ = true;
    netz_ = offen_ = da_ = false;
    return true;
  }
  rate(!schnell_);
  return false;
}

// Zeile der letzten Antwort, die mit praefix beginnt: der Rest dahinter, ohne Leerzeichen vorn
bool Modem::feld(const char *praefix, char *rest, size_t n) const {
  const size_t lp = strlen(praefix);
  for (const char *z = antwort_; *z;) {
    const char *e = strchr(z, '\n');
    if (!e) break;
    if ((size_t)(e - z) >= lp && !strncasecmp(z, praefix, lp)) {
      const char *r = z + lp;
      while (*r == ' ') r++;
      snprintf(rest, n, "%.*s", (int)(e - r), r);
      return true;
    }
    z = e + 1;
  }
  return false;
}

// ---------------------------------------------------------------------------------------------
// Ablauf

void Modem::wechseln(Zustand z, uint32_t nach_ms) {
  if (z != Zustand::BEREIT) netz_ = offen_ = da_ = false;
  z_ = z;
  faellig_ = l.ms() + nach_ms;
}

void Modem::soll(bool an) {
  if (an == soll_) return;
  soll_ = an;
  faellig_ = l.ms();  // Pausen gelten nicht mehr
  if (an) pause_ = PAUSE_MS;
}

void Modem::scheitern(const char *grund) {
  if (grund != fehler_) snprintf(fehler_, sizeof fehler_, "%s", grund);
  char t[160];
  if (z_ == Zustand::BEREIT) {  // es ging gerade noch, vermutlich startet es neu
    snprintf(t, sizeof t, "%s. Neuer Versuch in %lu s", fehler_, (unsigned long)(PAUSE_KURZ_MS / 1000));
    l.hinweis(t);
    return wechseln(Zustand::FEHLER, PAUSE_KURZ_MS);
  }
  snprintf(t, sizeof t, "%s. Nächster Versuch in %lu min", fehler_, (unsigned long)(pause_ / 60000));
  l.hinweis(t);
  wechseln(Zustand::FEHLER, pause_);
  pause_ = pause_ * 2 < PAUSE_MAX_MS ? pause_ * 2 : PAUSE_MAX_MS;
}

void Modem::schritt() {
  if (z_ != Zustand::AUS) pruefen();
  if ((int32_t)(l.ms() - faellig_) < 0 && !(z_ == Zustand::BEREIT && (neue_sms_ || neustart_))) return;
  if (!soll_) {
    // Startet es gerade, versteht es AT+CPOF noch nicht: erst antworten lassen
    if (z_ == Zustand::STARTET) starten();
    else if (z_ != Zustand::AUS) herunterfahren();
    return;
  }
  switch (z_) {
    case Zustand::AUS:
    case Zustand::FEHLER: return beginnen();
    case Zustand::STARTET: return starten();
    case Zustand::EINRICHTEN: return einrichten();
    case Zustand::SUCHT_NETZ: return netz_suchen();
    case Zustand::BEREIT: return abfragen();
  }
}

void Modem::beginnen() {
  const bool frisch = l.strom(true);
  pwr_ = false;
  neustart_ = false;
  apn_ok_ = false;
  versuche_ = 0;
  csq_ = -1;
  if (frisch) rate(false);
  start_ms_ = l.ms();
  // Mit dem Strom startet das HAT das Modem laut Schaltplan von selbst. Die Taste erst drücken, wenn
  // das nicht klappt. War der Strom schon an, läuft es entweder, oder es braucht die Taste gleich.
  pwr_nach_ms_ = frisch ? START_MAX_MS : 0;
  if (!frisch && antwortet(2)) {
    l.hinweis("Modem läuft schon");
    return wechseln(Zustand::EINRICHTEN);
  }
  l.hinweis("Modem startet, das dauert ca. 10 s");
  wechseln(Zustand::STARTET);
}

void Modem::starten() {
  if (antwortet(1)) return wechseln(Zustand::EINRICHTEN);
  if (!soll_ && !pwr_ && !pwr_nach_ms_) return wechseln(Zustand::AUS);  // war aus und bleibt aus
  const uint32_t seit = l.ms() - start_ms_;
  if (!pwr_ && soll_ && seit >= pwr_nach_ms_) {
    rate(false);
    l.pwr(PWR_EIN_MS);
    pwr_ = true;
    start_ms_ = l.ms();
  } else if (seit >= START_MAX_MS) {
    if (!soll_) {
      l.hinweis("Modem antwortet nicht, der Strom bleibt an");  // läuft es doch, schadet hartes Abschalten
      return wechseln(Zustand::AUS);
    }
    return scheitern("Modem antwortet nicht (Strom am HAT, RX und TX, PWR prüfen)");
  }
  wechseln(Zustand::STARTET, 300);
}

void Modem::einrichten() {
  at("ATE0");
  at("AT+CMEE=2");  // Fehler als Text
  char w[80] = "";
  const Antwort a = at("AT+CPIN?", 5000);
  if (a == A_OK) feld("+CPIN:", w, sizeof w);
  if (strcmp(w, "READY") != 0) {
    if (strstr(w, "PIN") || strstr(w, "PUK"))
      return scheitern("Die SIM will die PIN. Im Handy abschalten (docs/15)");
    if (a == A_ZEIT && !antwortet(2)) return scheitern("Modem antwortet nicht mehr");
    if (++versuche_ < SIM_VERSUCHE) return wechseln(Zustand::EINRICHTEN, 2000);
    return scheitern("SIM nicht erkannt (Sitz und Richtung, nur stromlos stecken)");
  }
  if (!apn_ok_) {
    apn_ok_ = apn_einrichten();
    if (!apn_ok_) l.hinweis("APN ließ sich nicht setzen, SMS gehen meist trotzdem");
    apn_ok_ = true;  // für SMS nicht nötig, deshalb nicht daran hängen bleiben
  }
  // Direkt nach dem Start ist der SMS-Teil noch nicht bereit („SMS DONE“ nach ca. 11 s)
  if (at("AT+CMGF=1") != A_OK || at("AT+CSCS=\"IRA\"") != A_OK || at("AT+CNMI=2,1") != A_OK) {
    if (++versuche_ < SIM_VERSUCHE) return wechseln(Zustand::EINRICHTEN, 2000);
    return scheitern("Modem nimmt die SMS-Einstellungen nicht an");
  }
  versuche_ = 0;
  neustart_ = false;
  schnell_versucht_ = false;
  netz_gemeldet_ = false;
  start_ms_ = l.ms();
  wechseln(Zustand::SUCHT_NETZ);
}

// Kontext 1 braucht einen APN, sonst bleibt das Modem im 2G-Netz (docs/06 Schritt 27). Das Modem
// merkt ihn sich, gesetzt wird er deshalb nur beim ersten Mal.
bool Modem::apn_einrichten() {
  if (!apn_[0]) return true;
  char w[120] = "", da[40] = "";
  if (at("AT+CGDCONT?") != A_OK) return false;
  if (feld("+CGDCONT: 1,", w, sizeof w)) in_anfuehrung(w, 1, da, sizeof da);
  if (!strcmp(da, apn_) || (da[0] && !apn_fest_)) return true;
  char b[80];
  snprintf(b, sizeof b, "APN %s wird gesetzt", apn_);
  l.hinweis(b);
  snprintf(b, sizeof b, "AT+CGDCONT=1,\"IP\",\"%s\"", apn_);
  if (at(b) != A_OK) return false;
  // Gilt erst nach neuem Einbuchen
  if (at("AT+CFUN=4", 15000) != A_OK) return false;
  bool ok = false;
  for (int i = 0; i < 3 && !ok; i++) ok = at("AT+CFUN=1", 15000) == A_OK;  // nie im Flugmodus lassen
  return ok;
}

bool Modem::eingebucht() {
  char w[80];
  bool ok = false;
  if (at("AT+CREG?") == A_OK && feld("+CREG:", w, sizeof w)) ok = reg_ok(reg_status(w));
  if (at("AT+CEREG?") == A_OK && feld("+CEREG:", w, sizeof w)) ok = ok || reg_ok(reg_status(w));
  if (at("AT+CSQ") == A_OK && feld("+CSQ:", w, sizeof w)) {
    csq_ = atoi(w);
    if (csq_ < 0 || csq_ > 31) csq_ = -1;
  }
  return ok;
}

void Modem::netz_suchen() {
  if (neustart_) return wechseln(Zustand::EINRICHTEN, 2000);
  if (eingebucht()) {
    versuche_ = 0;
    pause_ = PAUSE_MS;
    fehler_[0] = '\0';
    char t[80];
    snprintf(t, sizeof t, "Modem im Netz, Empfang %s", csq_ < 0 ? "unbekannt" : empfang_text(csq_));
    l.hinweis(t);
    neue_sms_ = true;  // was schon auf der SIM liegt
    return wechseln(Zustand::BEREIT);
  }
  if (ergebnis_ < 0 && !antwortet(3)) return scheitern("Modem antwortet nicht mehr");
  if (!netz_gemeldet_ && l.ms() - start_ms_ > 120000) {
    netz_gemeldet_ = true;
    l.hinweis("Noch kein Mobilfunknetz (Antenne am LTE-Anschluss? Empfang?), suche weiter");
  }
  wechseln(Zustand::SUCHT_NETZ, NETZ_TAKT_MS);
}

// Im Zustand BEREIT: neue SMS lesen, Netz prüfen
void Modem::abfragen() {
  if (neustart_) {
    l.hinweis("Das Modem hat neu gestartet, richte es wieder ein");
    versuche_ = 0;
    return wechseln(Zustand::EINRICHTEN, 2000);
  }
  if (!eingebucht()) {
    if (ergebnis_ < 0 && !antwortet(3)) return scheitern("Modem antwortet nicht mehr");
    l.hinweis("Mobilfunknetz verloren, suche wieder");
    netz_gemeldet_ = false;
    start_ms_ = l.ms();
    return wechseln(Zustand::SUCHT_NETZ, NETZ_TAKT_MS);
  }
  neue_sms_ = false;
  post_n_ = fremde_ = 0;
  liste_ = true;
  liste_platz_ = -1;
  ok_als_text_ = false;
  senden_roh("AT+CMGL=\"ALL\"");
  for (const uint32_t t0 = l.ms(); ergebnis_ < 0 && l.ms() - t0 < 20000; l.ruhen(2)) {
    pruefen();
    if (ok_als_text_ && l.ms() - letztes_byte_ > 1000) break;
  }
  wartet_ = false;
  ruhe_abwarten();
  liste_ = false;
  geprueft_ = l.ms() - NACHSEHEN_MS;  // eine Meldung zur Verbindung ging dabei vielleicht unter
  // Erst löschen, dann weitergeben: Stürzt die Falle dabei ab, führt sie den Befehl nicht endlos aus.
  // SMS anderer Absender (Anbieter) bleiben auf der SIM.
  for (int i = 0; i < post_n_; i++) {
    char b[24];
    snprintf(b, sizeof b, "AT+CMGD=%d", post_platz_[i]);
    if (at(b, 5000) == A_OK && eingang_n_ < POST) eingang_[eingang_n_++] = post_[i];
  }
  wechseln(Zustand::BEREIT, ABFRAGE_MS);
}

bool Modem::eingang(char *text, size_t n) {
  if (!eingang_n_) return false;
  snprintf(text, n, "%s", eingang_[0].text);
  eingang_n_--;
  for (int i = 0; i < eingang_n_; i++) eingang_[i] = eingang_[i + 1];
  return true;
}

Senden Modem::senden(const char *text) {
  const auto weg = [this](const char *grund) {
    snprintf(fehler_, sizeof fehler_, "%s", grund);
    return Senden::FEHLER;
  };
  if (z_ != Zustand::BEREIT) return weg("Modem noch nicht bereit");
  if (!nummer_[0]) return weg("keine Handynummer gespeichert");
  const size_t n = strlen(text);
  if (!n || n > 160) return weg("Text leer oder zu lang");
  for (const char *p = text; *p; p++)
    if ((uint8_t)*p < 0x20 || (uint8_t)*p > 0x7E) return weg("Text enthält Sonderzeichen");
  char b[40];
  snprintf(b, sizeof b, "AT+CMGS=\"%s\"", nummer_);
  prompt_ = false;
  prompt_suchen_ = true;
  senden_roh(b);
  const bool prompt = prompt_abwarten(10000);
  prompt_suchen_ = false;
  if (!prompt) {
    wartet_ = false;
    gesendet_[0] = '\0';
    if (ergebnis_ < 0) {
      l.schreiben("\x1B", 1);  // ESC: Falls der Prompt doch noch kommt, keinen Befehl als Text senden
      l.ruhen(200);
      if (!antwortet(3)) scheitern("Modem antwortet nicht mehr");
      return weg("kein Prompt vom Modem");
    }
    return weg(endzeile_);
  }
  gesendet_[0] = '\0';
  l.zeile(text, false);
  l.schreiben(text, n);
  l.schreiben("\x1A", 1);  // Strg+Z sendet
  char nr[16];
  switch (ende_abwarten(60000)) {
    case A_OK:
      if (feld("+CMGS:", nr, sizeof nr)) {
        fehler_[0] = '\0';
        return Senden::OK;
      }
      weg("Senden nicht bestätigt");
      return Senden::UNKLAR;
    case A_FEHLER: return weg(endzeile_);
    default:
      weg("keine Antwort auf die SMS");
      if (!antwortet(3)) scheitern("Modem antwortet nicht mehr");
      return Senden::UNKLAR;
  }
}

// Der Strom geht erst weg, wenn das Modem AT+CPOF bestätigt hat und danach schweigt. Antwortet es gar
// nicht, läuft es vielleicht trotzdem: dann bleibt der Strom an.
void Modem::herunterfahren() {
  const bool bestaetigt = at("AT+CPOF", 9000) == A_OK;
  if (bestaetigt) l.ruhen(3000);
  if (antwortet(2)) {
    l.hinweis("Modem noch nicht aus, versuche es gleich noch einmal");
    return wechseln(z_, 10000);
  }
  if (bestaetigt) {
    rate(false);
    l.strom(false);
  }
  eingang_n_ = 0;
  neue_sms_ = neustart_ = false;
  l.hinweis(bestaetigt ? "Modem ist aus" : "Modem antwortet nicht, der Strom bleibt an");
  wechseln(Zustand::AUS);
}

}  // namespace modemsms
