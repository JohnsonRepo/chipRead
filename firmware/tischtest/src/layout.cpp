#include "layout.h"

#include <Adafruit_GFX.h>
#include <stdio.h>
#include <string.h>

// Schrift: Adafruit-GFX-Standard mit CP437, also ä = \x84, ö = \x94, ü = \x81,
// Ö = \x99. Bei "\x81" + Hexziffer den String trennen ("dr\x81" "cken").

namespace {

struct Land {
  uint16_t code;
  const char* name;
};
const Land LAENDER[] = {
    {276, "Deutschland"}, {40, "\x99sterreich"}, {756, "Schweiz"},   {250, "Frankreich"},
    {528, "Niederlande"}, {56, "Belgien"},       {442, "Luxemburg"}, {208, "D\x84nemark"},
    {616, "Polen"},       {203, "Tschechien"},   {380, "Italien"},   {724, "Spanien"},
    {826, "UK"},          {752, "Schweden"},     {578, "Norwegen"},  {348, "Ungarn"},
};

const char* landName(uint16_t land) {
  if (land == 999) return "Testchip";
  if (land >= 900) return "Hersteller";
  for (const Land& l : LAENDER)
    if (l.code == land) return l.name;
  return "";
}

// Leuchtpunkt: in den letzten 0,7 s wurde gelesen (zum Abtasten der Reichweite)
bool live(const Zustand& z, uint32_t jetzt) {
  return z.lesungen > 0 && jetzt - z.letzte_lesung_ms < 700;
}

void status(const Zustand& z, uint32_t jetzt, char* text, size_t n) {
  if (z.hinweis[0] && static_cast<int32_t>(z.hinweis_bis_ms - jetzt) > 0)
    snprintf(text, n, "%s", z.hinweis);
  else if (z.lesen && z.ohne_limit)
    snprintf(text, n, "LESEN \xEC");  // CP437: Unendlich-Zeichen
  else if (z.lesen)
    snprintf(text, n, "LESEN %lus", static_cast<unsigned long>(z.rest_s));
  else
    snprintf(text, n, "BEREIT");
}

// Zeile unter "Taster drücken": was ein Druck auslöst
void fensterText(const Zustand& z, char* text, size_t n) {
  if (z.fenster_s == 0)
    snprintf(text, n, "-> ohne Zeitlimit");
  else
    snprintf(text, n, "-> %lu s lesen", static_cast<unsigned long>(z.fenster_s));
}

// Text rechtsbündig bis x_rechts
void rechts(GFXcanvas1& c, const char* text, int16_t x_rechts, int16_t y, uint8_t groesse) {
  c.setTextSize(groesse);
  c.setCursor(x_rechts - static_cast<int16_t>(strlen(text)) * 6 * groesse, y);
  c.print(text);
}

void hexZeilen(GFXcanvas1& c, const Zustand& z, int16_t x, int16_t y, uint8_t groesse,
               uint8_t pro_zeile, uint8_t zeilen) {
  c.setTextSize(groesse);
  uint8_t start = z.roh_n > pro_zeile * zeilen ? z.roh_n - pro_zeile * zeilen : 0;
  char hex[4];
  for (uint8_t i = start; i < z.roh_n; i++) {
    uint8_t k = i - start;
    if (k % pro_zeile == 0) c.setCursor(x, y + (k / pro_zeile) * 10 * groesse);
    snprintf(hex, sizeof(hex), "%02X ", z.roh[i]);
    c.print(hex);
  }
}

}  // namespace

// OLED 128 x 64. Die Statuszeile liegt in den oberen 16 Pixeln, die bei
// zweifarbigen OLEDs gelb sind. Darunter Land und Nummer in 3 + 6 + 6 Ziffern.
void layoutKlein(GFXcanvas1& c, const Zustand& z, uint32_t jetzt) {
  char text[24];

  c.setTextSize(1);
  c.setCursor(0, 4);
  status(z, jetzt, text, sizeof(text));
  c.print(text);
  if (z.lesungen > 0) {
    snprintf(text, sizeof(text), "#%lu", static_cast<unsigned long>(z.lesungen));
    rechts(c, text, 116, 4, 1);
  }
  if (live(z, jetzt)) c.fillCircle(123, 7, 3, 1);

  if (z.liste_n > 0) {
    const Eintrag& e = z.liste[0];
    c.setTextSize(2);
    c.setCursor(0, 17);
    c.write(e.nummer.text[0]);
    c.write(e.nummer.text[1]);
    c.write(e.nummer.text[2]);
    c.setTextSize(1);
    c.setCursor(42, 21);
    c.print(landName(e.nummer.land));
    c.setTextSize(2);
    for (uint8_t zeile = 0; zeile < 2; zeile++) {
      c.setCursor(0, 33 + zeile * 16);
      for (uint8_t i = 0; i < 6; i++) c.write(e.nummer.text[3 + zeile * 6 + i]);
    }
    snprintf(text, sizeof(text), "%lux", static_cast<unsigned long>(e.anzahl));
    rechts(c, text, 128, 37, 1);
    if (z.fehler > 0) {
      snprintf(text, sizeof(text), "F%lu", static_cast<unsigned long>(z.fehler));
      rechts(c, text, 128, 53, 1);
    }
  } else if (z.lesen) {
    c.setTextSize(1);
    c.setCursor(0, 20);
    c.print("Warte auf Chip ...");
    if (z.fehler > 0) {
      c.setCursor(0, 32);
      snprintf(text, sizeof(text), "Pr\x81" "fsummenfehler %lu", static_cast<unsigned long>(z.fehler));
      c.print(text);
    } else if (z.rohbytes > 0) {
      c.setCursor(0, 32);
      c.print("Daten, Format?");
      hexZeilen(c, z, 0, 44, 1, 7, 2);
    }
  } else {
    c.setTextSize(1);
    c.setCursor(0, 24);
    c.print("Taster dr\x81" "cken");
    c.setCursor(0, 36);
    fensterText(z, text, sizeof(text));
    c.print(text);
    if (z.app_verbunden) {
      c.setCursor(0, 52);
      c.print("App verbunden");
    }
  }
}

// TFT 240 x 135: Status, Land, Nummer in einer Zeile, darunter frühere Nummern.
void layoutGross(GFXcanvas1& c, const Zustand& z, uint32_t jetzt) {
  char text[32];

  c.setTextSize(2);
  c.setCursor(4, 3);
  status(z, jetzt, text, sizeof(text));
  c.print(text);
  if (z.lesungen > 0) {
    snprintf(text, sizeof(text), "#%lu", static_cast<unsigned long>(z.lesungen));
    rechts(c, text, 218, 3, 2);
  }
  if (live(z, jetzt)) c.fillCircle(230, 10, 6, 1);
  c.drawFastHLine(0, 22, 240, 1);

  if (z.liste_n > 0) {
    const Eintrag& e = z.liste[0];
    c.setTextSize(3);
    c.setCursor(4, 28);
    c.write(e.nummer.text[0]);
    c.write(e.nummer.text[1]);
    c.write(e.nummer.text[2]);
    c.setTextSize(2);
    c.setCursor(66, 33);
    c.print(landName(e.nummer.land));
    c.setTextSize(3);
    c.setCursor(4, 58);
    c.print(e.nummer.text + 3);
    c.drawFastHLine(0, 86, 240, 1);

    c.setTextSize(2);
    if (z.liste_n > 1) {
      for (uint8_t i = 1; i < z.liste_n && i < 3; i++) {
        snprintf(text, sizeof(text), "%s %lux", z.liste[i].nummer.text,
                 static_cast<unsigned long>(z.liste[i].anzahl));
        c.setCursor(4, 92 + (i - 1) * 22);
        c.print(text);
      }
    } else {
      snprintf(text, sizeof(text), "%lux gelesen", static_cast<unsigned long>(e.anzahl));
      c.setCursor(4, 92);
      c.print(text);
      if (z.fehler > 0) {
        snprintf(text, sizeof(text), "Pr\x81" "fsummenfehler %lu",
                 static_cast<unsigned long>(z.fehler));
        c.setCursor(4, 114);
        c.print(text);
      }
    }
  } else if (z.lesen) {
    c.setTextSize(2);
    c.setCursor(4, 36);
    c.print("Warte auf Chip ...");
    if (z.fehler > 0) {
      snprintf(text, sizeof(text), "Pr\x81" "fsummenfehler %lu", static_cast<unsigned long>(z.fehler));
      c.setCursor(4, 64);
      c.print(text);
    } else if (z.rohbytes > 0) {
      c.setCursor(4, 64);
      c.print("Daten, Format?");
      hexZeilen(c, z, 4, 92, 2, 6, 2);
    }
  } else {
    c.setTextSize(2);
    c.setCursor(4, 50);
    c.print("Taster dr\x81" "cken");
    fensterText(z, text, sizeof(text));
    c.setCursor(4, 76);
    c.print(text);
    if (z.app_verbunden) {
      c.setCursor(4, 106);
      c.print("App verbunden");
    }
  }
}
