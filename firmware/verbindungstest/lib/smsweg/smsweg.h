// smsweg.h – wann die Falle auf SMS umschaltet und was darin steht
//
//   Umschalter  WLAN 60 s lang weg → Ersatzweg an. Aus erst, wenn der Fallenserver über das WLAN wieder
//               antwortet: Bis dahin käme eine Meldung auf keinem anderen Weg an.
//   Ereignisse  Fänge und andere Meldungen, bis der Server sie hat. Der Weg per SMS ersetzt ihn nicht,
//               sonst fehlte der Fang später in der Web-App.
//   Konto       Grenze für die Zahl der SMS je Stunde, sie kosten Geld.
//   Meldung     der Text einer SMS aus allem, was offen ist, höchstens 160 Zeichen
//
// Ohne Arduino, Tests: pio test -e native (test/test_smsweg)

#pragma once

#include <stddef.h>
#include <stdint.h>

#include <sichtungen.h>

namespace smsweg {

constexpr uint32_t WARTEN_MS = 60000;           // so lange ohne WLAN, dann das Modem
constexpr uint32_t STABIL_MS = 10000;           // kürzer verbunden zählt nicht als „WLAN wieder da“
constexpr uint32_t STUNDE_MS = 3600000;
constexpr int SMS_JE_STUNDE = 12;               // Chips, Antworten, Hinweise
constexpr int SMS_JE_STUNDE_FANG = 20;          // ein Fang darf darüber hinaus
constexpr uint32_t CHIP_WIEDER_MS = STUNDE_MS;  // derselbe Chip höchstens einmal je Stunde
constexpr size_t SMS_MAX = 160;

// Handynummer nach +<Land><Nummer>: „0170 1234567“ und „0049 170/1234567“ werden +491701234567.
// false: keine Handynummer (zu kurz, zu lang, Buchstaben).
bool nummer_ordnen(const char *ein, char *aus, size_t n);

// Für die Konsole: „+49…567“. Die ganze Nummer soll nicht im Protokoll stehen.
void nummer_kurz(const char *nummer, char *aus, size_t n);

// UTF-8 nach ASCII: Umlaute ausgeschrieben, Steuerzeichen als Leerzeichen, Unbekanntes als „?“
void nach_ascii(const char *ein, char *aus, size_t n);

// „gerade eben“, „vor 5 min“, „vor 2 h 10 min“
void alter_text(char *aus, size_t n, uint32_t ms);
// nach „vor“ und „seit“: „45 s“, „5 min“, „2 h 10 min“, „3 Tagen“
void dauer_text(char *aus, size_t n, uint32_t ms);

class Umschalter {
 public:
  // In jedem Durchlauf. true: Ersatzweg an
  bool takt(bool wlan, uint32_t jetzt);
  void server_antwortet() { an_ = false; }  // über das WLAN
  bool an() const { return an_; }

 private:
  bool an_ = false;
  bool wlan_ = false;
  bool begonnen_ = false;
  bool fehlt_ = false;
  uint32_t fehlt_seit_ = 0;
  uint32_t da_seit_ = 0;
};

class Konto {
 public:
  bool darf(bool fang, uint32_t jetzt) const;
  void gesendet(uint32_t jetzt);

 private:
  uint32_t zeit_[SMS_JE_STUNDE_FANG] = {};
  int n_ = 0;
  int naechste_ = 0;
};

struct Ereignis {
  uint32_t nr = 0;  // 0 = Platz frei
  char art[16] = "";
  char text[100] = "";
  uint32_t ms = 0;
  bool server = false;  // der Server hat es
  bool sms = false;     // stand in einer SMS
  bool sms_noch = false;  // der Server hat es über das Handynetz bekommen, der Alarm geht trotzdem per SMS
};

class Ereignisse {
 public:
  static constexpr size_t PLAETZE = 8;
  void neu(const char *art, const char *text, uint32_t jetzt);
  const Ereignis *offen_server() const;                  // ältestes, nullptr = keins
  const Ereignis *offen_sms(uint32_t nach_nr) const;     // wie sichtungen::Liste::offen_sms
  void server_hat(uint32_t nr, bool sms_noch = false);
  void sms_erledigt(uint32_t nr);
  void sms_vorbei();  // das WLAN ist wieder da: Was der Server hat, braucht keine SMS mehr

 private:
  Ereignis e_[PLAETZE];
  uint32_t naechste_ = 1;
};

// Baut eine SMS „<Name>: Satz. Satz.“ und merkt sich, was darin steht. Nach dem Senden erledigt() rufen.
class Meldung {
 public:
  Meldung(Ereignisse &e, sichtungen::Liste &c) : e_(e), c_(c) {}

  void beginnen(const char *name);
  // Alle offenen Ereignisse, dann die offenen Chips, soweit der Platz reicht (der Rest kommt in der
  // nächsten SMS). Rückgabe: wie viele. Chips aus den letzten 60 min fallen weg. chips_auch = false: nur
  // zusammen mit einem Ereignis, sonst bekommt sie der Server gleich über das Handynetz.
  int offenes(uint32_t jetzt, bool chips_auch = true);
  bool satz(const char *text);  // hängt an, wenn es passt
  bool fang() const { return n_e_ > 0; }
  const char *text() const { return text_; }
  void erledigt(uint32_t jetzt);

 private:
  bool kuerzlich(const char *nummer, uint32_t jetzt) const;

  Ereignisse &e_;
  sichtungen::Liste &c_;
  char text_[SMS_MAX + 1] = "";
  size_t len_ = 0;
  uint32_t nr_e_[Ereignisse::PLAETZE];
  uint32_t nr_c_[sichtungen::PLAETZE];
  char nummer_c_[sichtungen::PLAETZE][16];
  int n_e_ = 0, n_c_ = 0;

  static constexpr int LETZTE = 16;
  struct {
    char nummer[16] = "";
    uint32_t ms = 0;
  } letzte_[LETZTE];
  int letzte_naechste_ = 0;
};

}  // namespace smsweg
