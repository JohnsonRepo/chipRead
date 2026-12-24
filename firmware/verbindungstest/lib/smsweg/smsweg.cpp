#include "smsweg.h"

#include <stdio.h>
#include <string.h>

namespace smsweg {

bool nummer_ordnen(const char *ein, char *aus, size_t n) {
  char z[24];
  size_t l = 0;
  bool plus = false;
  for (const char *p = ein; *p; p++) {
    if (*p >= '0' && *p <= '9') {
      if (l + 1 >= sizeof z) return false;
      z[l++] = *p;
    } else if (*p == '+' && !l && !plus) {
      plus = true;
    } else if (!strchr(" -/()", *p)) {
      return false;
    }
  }
  z[l] = '\0';
  const char *rest = z, *land = "";
  if (!plus) {
    if (!strncmp(z, "00", 2)) rest = z + 2;
    else if (z[0] == '0') rest = z + 1, land = "49";
    else return false;
  }
  if (!strncmp(rest, "490", 3)) return false;  // „+49 (0)170 …“: die 0 gehört nicht dazu
  const size_t ziffern = strlen(land) + strlen(rest);
  if (rest[0] == '0' || ziffern < 10 || ziffern > 15 || ziffern + 2 > n) return false;
  snprintf(aus, n, "+%s%s", land, rest);
  return true;
}

void nummer_kurz(const char *nummer, char *aus, size_t n) {
  const size_t l = strlen(nummer);
  if (l < 8) snprintf(aus, n, "%s", l ? "?" : "keine");
  else snprintf(aus, n, "%.3s…%s", nummer, nummer + l - 3);
}

void nach_ascii(const char *ein, char *aus, size_t n) {
  size_t l = 0;
  const uint8_t *p = (const uint8_t *)ein;
  while (*p) {
    const char *ersatz = "?";
    char eins[2] = {(char)*p, '\0'};
    size_t weiter = 1;
    if (*p < 0x20 || *p == 0x7F) {
      ersatz = " ";
    } else if (*p < 0x80) {
      ersatz = eins;
    } else {
      while ((p[weiter] & 0xC0) == 0x80) weiter++;
      if (p[0] == 0xC3) {
        switch (p[1]) {
          case 0xA4: ersatz = "ae"; break;
          case 0xB6: ersatz = "oe"; break;
          case 0xBC: ersatz = "ue"; break;
          case 0x84: ersatz = "Ae"; break;
          case 0x96: ersatz = "Oe"; break;
          case 0x9C: ersatz = "Ue"; break;
          case 0x9F: ersatz = "ss"; break;
        }
      }
    }
    const size_t e = strlen(ersatz);
    if (l + e + 1 > n) break;
    memcpy(aus + l, ersatz, e);
    l += e;
    p += weiter;
  }
  if (n) aus[l] = '\0';
}

void dauer_text(char *aus, size_t n, uint32_t ms) {
  const unsigned long s = ms / 1000, min = s / 60, h = min / 60;
  if (s < 60) snprintf(aus, n, "%lu s", s);
  else if (min < 60) snprintf(aus, n, "%lu min", min);
  else if (h < 48 && min % 60) snprintf(aus, n, "%lu h %lu min", h, min % 60);
  else if (h < 48) snprintf(aus, n, "%lu h", h);
  else snprintf(aus, n, "%lu Tagen", h / 24);
}

void alter_text(char *aus, size_t n, uint32_t ms) {
  char d[24];
  dauer_text(d, sizeof d, ms);
  if (ms < 60000) snprintf(aus, n, "gerade eben");
  else snprintf(aus, n, "vor %s", d);
}

// ---------------------------------------------------------------------------------------------

bool Umschalter::takt(bool wlan, uint32_t jetzt) {
  if (!begonnen_) {  // nach dem Start gibt es noch kein WLAN
    begonnen_ = true;
    fehlt_ = true;
    fehlt_seit_ = jetzt;
  }
  if (wlan && !wlan_) da_seit_ = jetzt;
  wlan_ = wlan;
  if (wlan) {
    if (jetzt - da_seit_ >= STABIL_MS) fehlt_ = false;
  } else {
    if (!fehlt_) {
      fehlt_ = true;
      fehlt_seit_ = jetzt;
    }
    if (jetzt - fehlt_seit_ >= WARTEN_MS) an_ = true;
  }
  return an_;
}

bool Konto::darf(bool fang, uint32_t jetzt) const {
  int n = 0;
  for (int i = 0; i < n_; i++) n += jetzt - zeit_[i] < STUNDE_MS;
  return n < (fang ? SMS_JE_STUNDE_FANG : SMS_JE_STUNDE);
}

void Konto::gesendet(uint32_t jetzt) {
  zeit_[naechste_] = jetzt;
  naechste_ = (naechste_ + 1) % SMS_JE_STUNDE_FANG;
  if (n_ < SMS_JE_STUNDE_FANG) n_++;
}

// ---------------------------------------------------------------------------------------------

void Ereignisse::neu(const char *art, const char *text, uint32_t jetzt) {
  // Freier oder erledigter Platz, sonst das älteste aus einer SMS, sonst das älteste
  Ereignis *frei = nullptr, *sms = nullptr, *alt = nullptr;
  for (Ereignis &e : e_) {
    if (!e.nr || (e.server && (e.sms || !e.sms_noch))) {
      if (!frei || e.nr < frei->nr) frei = &e;
      continue;
    }
    if (e.sms && (!sms || e.nr < sms->nr)) sms = &e;
    if (!alt || e.nr < alt->nr) alt = &e;
  }
  Ereignis &e = frei ? *frei : sms ? *sms : *alt;
  e = Ereignis();
  e.nr = naechste_++;
  snprintf(e.art, sizeof e.art, "%s", art);
  snprintf(e.text, sizeof e.text, "%s", text);
  e.ms = jetzt;
}

const Ereignis *Ereignisse::offen_server() const {
  const Ereignis *n = nullptr;
  for (const Ereignis &e : e_)
    if (e.nr && !e.server && (!n || e.nr < n->nr)) n = &e;
  return n;
}

const Ereignis *Ereignisse::offen_sms(uint32_t nach_nr) const {
  const Ereignis *n = nullptr;
  for (const Ereignis &e : e_)
    if (e.nr > nach_nr && (!e.server || e.sms_noch) && !e.sms && (!n || e.nr < n->nr)) n = &e;
  return n;
}

void Ereignisse::server_hat(uint32_t nr, bool sms_noch) {
  for (Ereignis &e : e_) {
    if (!nr || e.nr != nr) continue;
    e.server = true;
    e.sms_noch = sms_noch;
  }
}

void Ereignisse::sms_vorbei() {
  for (Ereignis &e : e_) e.sms_noch = false;
}

void Ereignisse::sms_erledigt(uint32_t nr) {
  for (Ereignis &e : e_)
    if (nr && e.nr == nr) e.sms = true;
}

// ---------------------------------------------------------------------------------------------

void Meldung::beginnen(const char *name) {
  char kurz[41];
  nach_ascii(name, kurz, sizeof kurz);
  len_ = (size_t)snprintf(text_, sizeof text_, "%s:", kurz[0] ? kurz : "Falle");
  n_e_ = n_c_ = 0;
}

bool Meldung::satz(const char *text) {
  char s[SMS_MAX + 1];
  nach_ascii(text, s, sizeof s);
  const size_t l = strlen(s);
  if (len_ + 1 + l > SMS_MAX) return false;
  text_[len_] = ' ';
  memcpy(text_ + len_ + 1, s, l + 1);
  len_ += 1 + l;
  return true;
}

bool Meldung::kuerzlich(const char *nummer, uint32_t jetzt) const {
  for (int i = 0; i < n_c_; i++)
    if (!strcmp(nummer_c_[i], nummer)) return true;
  for (const auto &k : letzte_)
    if (k.nummer[0] && !strcmp(k.nummer, nummer) && jetzt - k.ms < CHIP_WIEDER_MS) return true;
  return false;
}

int Meldung::offenes(uint32_t jetzt, bool chips_auch) {
  char s[200], alter[32];
  for (const Ereignis *e = e_.offen_sms(0); e; e = e_.offen_sms(e->nr)) {
    alter_text(alter, sizeof alter, jetzt - e->ms);
    snprintf(s, sizeof s, "%s, %s.", e->text, alter);
    if (!satz(s)) {
      if (n_e_) break;
      // Der Text allein ist schon zu lang: kürzen, ein Fang muss hinaus
      snprintf(s, sizeof s, "%.40s..., %s.", e->text, alter);
      if (!satz(s)) satz("Meldung der Falle.");
    }
    nr_e_[n_e_++] = e->nr;
  }
  if (!n_e_ && !chips_auch) return 0;
  for (const sichtungen::Sichtung *c = c_.offen_sms(0); c; c = c_.offen_sms(c->nr)) {
    if (kuerzlich(c->nummer, jetzt)) {
      c_.sms_erledigt(c->nr);
      continue;
    }
    alter_text(alter, sizeof alter, jetzt - c->erste_ms);
    snprintf(s, sizeof s, "Chip %.3s %s%s, %s.", c->nummer, c->nummer + 3, c->test ? " (Test)" : "", alter);
    if (!satz(s)) break;
    nr_c_[n_c_] = c->nr;
    snprintf(nummer_c_[n_c_++], sizeof nummer_c_[0], "%s", c->nummer);
  }
  return n_e_ + n_c_;
}

void Meldung::erledigt(uint32_t jetzt) {
  for (int i = 0; i < n_e_; i++) e_.sms_erledigt(nr_e_[i]);
  for (int i = 0; i < n_c_; i++) {
    c_.sms_erledigt(nr_c_[i]);
    snprintf(letzte_[letzte_naechste_].nummer, sizeof letzte_[0].nummer, "%s", nummer_c_[i]);
    letzte_[letzte_naechste_].ms = jetzt;
    letzte_naechste_ = (letzte_naechste_ + 1) % LETZTE;
  }
  n_e_ = n_c_ = 0;
}

}  // namespace smsweg
