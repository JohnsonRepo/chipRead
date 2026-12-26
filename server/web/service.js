// Bereich „Service“ der Web-App: eigene Anmeldung und die Messwerte der Steuerplatine je Falle.
// Bewertung und Texte kommen fertig vom Server (server/messwerte.py), hier wird nur gezeichnet.
// Ping, Updates, Name und Protokoll stehen in technik.js, auch das sieht nur, wer im Service angemeldet ist.

import { $, api, el, fehlerZeigen, fragen, jetzt, melden, neuBauen, setzen, uhrText, wannText, zeichen } from "./basis.js";

let daten = null;       // letzte Antwort von /api/service
let holt = false;

// ---- Anmelden im Service (im Fenster der normalen Anmeldung geht es auch, siehe app.js)

$("#service-login").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fehler = $("#service-fehler");
  fehler.hidden = true;
  try {
    await api("/api/service/login", { passwort: $("#service-passwort").value });
    $("#service-passwort").value = "";
  } catch (e) {
    if (!e.vomServer) { fehlerZeigen(e); return; }
    fehler.textContent = e.message;
    fehler.hidden = false;
  }
});

$("#service-ende").addEventListener("click", () => {
  daten = null;
  api("/api/service/logout", {}).then(() => melden("Service beendet")).catch(fehlerZeigen);
});

// ---- Messwerte holen, wenn sich dort etwas geändert hat. Rückgabe von serviceZeichnen: Ist jemand angemeldet?

export function serviceZeichnen(z, neuZeichnen) {
  const s = z.service, rest = s.rest_s - (jetzt() - z.jetzt), an = s.an && rest > 0;
  $("#service-anmelden").hidden = an;
  $("#service-inhalt").hidden = !an;
  if (!an) {
    daten = null;
    $("#service-login").hidden = !s.passwort;
    $("#service-ohne").hidden = s.passwort;
    return false;
  }
  setzen($("#service-rest"), `Angemeldet bis ${uhrText(z.jetzt + s.rest_s)}.`);
  if (!holt && !(daten?.stand >= s.stand)) {
    holt = true;
    api("/api/service").then((d) => { daten = d; neuZeichnen(); }).catch(() => { /* gleich noch einmal */ })
      .finally(() => { holt = false; });
  }
  return true;
}

// ---- Messwerte einer Falle, eingesetzt in die Karte von technik.js

const STAND = { ok: ["haken", "in Ordnung"], warnung: ["achtung", "auffällig"], fehler: ["achtung", "Fehler"], leer: ["warten", "noch offen"] };

export function messungAnlegen(a) {
  const m = {};
  m.start = el("button", "gross", "Messung starten");
  m.text = el("p", "klein");
  m.bilanz = el("p", "bilanz");
  m.gruppen = el("div", "messgruppen");
  m.probe = el("button", "zweit", "Probeauslösung");
  m.soll = el("button", "zweit", "Als Sollwerte speichern");
  m.sollText = el("p", "klein");
  m.sollWeg = el("button", "flach", "Sollwerte löschen");
  m.antwort = el("p", "antwort");
  m.antwort.setAttribute("role", "status");
  m.verlauf = el("ul", "liste");
  m.name = el("input");
  m.name.maxLength = 40;
  m.name.placeholder = "zum Beispiel Platine 2";
  m.cres = el("input");
  m.cres.type = "number";
  m.cres.inputMode = "numeric";
  m.cres.min = 1;
  m.cres.max = 20000;
  m.platine = el("form", null, el("label", null, "Beschriftung der Platine", m.name),
                 el("label", null, "Kondensatoren C25 bis C31 zusammen, in pF", m.cres),
                 el("p", "klein", "Ab Werk 2420 (2,2 nF und 220 pF). Nach dem Löten hier ändern, sonst stimmen Induktivität und "
                   + "Vorschlag nicht."), el("button", null, "Speichern"));
  m.platineFeld = el("details", null, el("summary", null, "Platine"), m.platine);
  m.fertig = el("div", null, m.bilanz, m.start, m.text, m.gruppen,
                el("div", "knoepfe", m.probe, m.soll), m.antwort, m.sollText, m.sollWeg,
                el("details", null, el("summary", null, "Verlauf der Messwerte"), m.verlauf), m.platineFeld);
  m.ohne = el("p", "klein", "Diese Firmware liefert keine Messwerte. Das kann erst die Steuerplatine.");
  m.feld = el("div", "messung", m.fertig, m.ohne);

  const senden = (pfad, werte) => api(`/api/service/${pfad}`, { falle: a.id, ...werte });
  m.start.addEventListener("click", () => senden("messen", { an: !m.d.misst }).catch(fehlerZeigen));
  m.probe.addEventListener("click", async () => {
    if (await fragen({ titel: "Probeauslösung starten?", gefahr: true, ja: "Starten",
                       text: "Die Tür fällt wirklich. Die Falle muss leer sein, und niemand darf in die Tür greifen.\n\n"
                         + "Ausgelöst wird erst, wenn jemand innerhalb von 60 s vor Ort den Taster drückt." })) {
      senden("probe").catch(fehlerZeigen);
    }
  });
  m.soll.addEventListener("click", async () => {
    if (await fragen({ titel: "Als Sollwerte speichern?", ja: "Speichern",
                       text: "Nur, wenn gerade alles stimmt: Spule abgeglichen, Lichtschranken ausgerichtet, Tür läuft frei. "
                         + "Spätere Messungen vergleicht die App damit." })) {
      senden("soll", { speichern: true }).then((r) => melden(`${r.werte} Sollwerte gespeichert`)).catch(fehlerZeigen);
    }
  });
  m.sollWeg.addEventListener("click", async () => {
    if (await fragen({ titel: "Sollwerte löschen?", ja: "Löschen", gefahr: true,
                       text: "Danach bewertet die App nur noch mit den allgemeinen Grenzen." })) {
      senden("soll", { speichern: false }).catch(fehlerZeigen);
    }
  });
  m.platineFeld.firstChild.addEventListener("click", () => {   // „toggle“ käme erst nach den ersten Tasten
    if (m.platineFeld.open) return;
    m.name.value = m.d.platine;
    m.cres.value = m.d.cres_pf;
  });
  m.platine.addEventListener("submit", (ev) => {
    ev.preventDefault();
    senden("platine", { platine: m.name.value, cres_pf: Number(m.cres.value) })
      .then(() => { m.platineFeld.open = false; melden("Gespeichert"); }).catch(fehlerZeigen);
  });
  return m;
}

function zeileBauen(z, neueste) {
  const [bild, wort] = STAND[z.stand] || [];
  const marke = bild ? zeichen(bild) : el("span", "zeichen");
  if (bild) {   // Farbe allein reicht nicht: Vorleser bekommen das Wort
    marke.removeAttribute("aria-hidden");
    marke.setAttribute("role", "img");
    marke.setAttribute("aria-label", wort);
  }
  let balken = null;
  if (z.anteil != null) {
    balken = el("progress");
    balken.max = 1;
    balken.value = z.anteil;
    balken.setAttribute("aria-hidden", "true");
  }
  const alt = z.zeit && neueste - z.zeit > 120 ? `Gemessen: ${wannText(z.zeit)}` : "";
  return el("div", `messzeile ${z.stand ? `st-${z.stand}` : ""}${z.haupt ? " haupt" : ""}`, marke,
            el("div", null, el("div", "messkopf", el("span", null, z.titel), el("b", null, z.wert)), balken,
               z.hinweis ? el("p", "klein", z.hinweis) : null, alt ? el("p", "klein", alt) : null));
}

const PROBE = {
  ok: ["Probeauslösung geklappt", false], belegt: ["Etwas steht in der Tür, sie blieb offen", true],
  abgelaufen: ["Niemand hat den Taster gedrückt, die Tür blieb offen", true],
  abgebrochen: ["Probeauslösung abgebrochen, die Tür blieb offen", true],
  verfallen: ["Die Falle war nicht erreichbar", true],
};

const letzter = (f, art) => f.befehle.find((x) => x.befehl === art && jetzt() - x.zeit < 600);   // Älteres steht im Verlauf

function probeText(f) {
  const b = letzter(f, "probe");
  if (!b) return null;
  if (b.zustand === "keine Antwort") return ["Die Falle hat auf die Probeauslösung nicht geantwortet.", true];
  if (b.zustand !== "erledigt") return ["Jetzt vor Ort den Taster drücken. Dann fällt die Tür.", false, true];
  const [text, schlecht] = PROBE[b.ergebnis] || ["Probeauslösung gescheitert", true];
  return [`${text}${b.text && b.ergebnis !== "abgelaufen" && b.ergebnis !== "abgebrochen" ? `: ${b.text}` : ""}.`, schlecht];
}

export function messungZeichnen(m, f, vergangen) {
  const d = m.d = daten?.fallen.find((x) => x.id === f.id);
  m.feld.hidden = !d;
  if (!d) return;
  const etwas = d.gruppen.length > 0, geht = f.online && d.kann && f.lage !== "update";
  m.fertig.hidden = !d.kann && !etwas;
  m.ohne.hidden = !m.fertig.hidden || !f.online;
  if (m.fertig.hidden) return;

  setzen(m.start, d.misst ? "Messung beenden" : "Messung starten");
  m.start.classList.toggle("zweit", d.misst);
  m.start.disabled = !d.misst && (!geht || f.live.aktiv);
  const abgelehnt = letzter(f, "messen");
  setzen(m.text, abgelehnt?.ergebnis && abgelehnt.ergebnis !== "ok" ? `Die Falle misst nicht: ${abgelehnt.text || abgelehnt.ergebnis}`
    : d.misst ? "Die Falle misst jede Sekunde neu. Der Leser ist dabei an. Schließt du diese Seite, endet die Messung nach 30 s."
    : !f.online ? "Messen geht erst, wenn die Falle wieder verbunden ist."
      : f.live.aktiv ? "Gerade läuft das Livebild. Messen geht danach."
        : d.gemessen ? `Zuletzt gemessen: ${wannText(d.gemessen)}` : "Noch nichts gemessen.");

  const b = d.bilanz, teile = [];
  if (b.fehler) teile.push(b.fehler === 1 ? "1 Fehler" : `${b.fehler} Fehler`);
  if (b.warnung) teile.push(b.warnung === 1 ? "1 Wert ist auffällig" : `${b.warnung} Werte sind auffällig`);
  m.bilanz.hidden = !etwas;
  m.bilanz.className = `bilanz ${b.fehler ? "fehler" : b.warnung ? "warnung" : "ok"}`;
  setzen(m.bilanz, (d.platine ? `${d.platine}: ` : "") + (teile.join(", ") || "Alle Werte in Ordnung")
    + (b.offen ? `, ${b.offen} noch offen` : ""));

  neuBauen(m.gruppen, d.gruppen, () => d.gruppen.map((g) => el("section", null, el("h3", null, g.titel),
    ...g.zeilen.map((z) => zeileBauen(z, d.gemessen)))));

  const p = probeText(f);
  m.antwort.hidden = !p;
  if (p) {
    setzen(m.antwort, p[0]);
    m.antwort.classList.toggle("schlecht", p[1]);
  }
  m.probe.hidden = m.soll.hidden = !d.kann;
  m.probe.disabled = !geht || f.lage !== "aus" || Boolean(p?.[2]) || f.live.aktiv;
  m.soll.disabled = !d.gemessen || jetzt() - d.gemessen > 3600;
  setzen(m.sollText, [d.soll_zeit ? `Sollwerte vom ${new Date(d.soll_zeit * 1000).toLocaleDateString("de-DE")}, ${uhrText(d.soll_zeit)}.`
    : "Noch keine Sollwerte. Speichere sie nach dem Einbau, wenn alles stimmt.",
  "Die allgemeinen Grenzen sind vorläufig, bis eine Platine gemessen ist.",
  f.lage === "bereit" || f.lage === "startet" ? "Die Probeauslösung geht nur, wenn die Falle nicht scharf ist." : ""].filter(Boolean).join(" "));
  m.sollWeg.hidden = !d.soll_zeit;

  neuBauen(m.verlauf, d.verlauf, () => d.verlauf.length ? d.verlauf.map((x) => el("li", null,
    el("time", null, wannText(x.zeit)), el("b", null, `${x.anlass}: `), x.text)) : [el("li", "leise", "Noch keine Einträge.")]);
}
