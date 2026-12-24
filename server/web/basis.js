// Gemeinsame Hilfen von app.js und technik.js: Server fragen, Zeiten in Worten, Nachfragen, Meldungen.

export const $ = (sel) => document.querySelector(sel);

export function el(tag, klasse, ...inhalt) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  e.append(...inhalt.filter((x) => x != null));
  return e;
}

export function zeichen(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "zeichen");
  svg.setAttribute("aria-hidden", "true");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", `#z-${name}`);
  svg.append(use);
  return svg;
}

// Nur bei Änderung schreiben: sonst verschwände jede Sekunde, was man gerade markiert oder antippt
export function setzen(e, text) {
  if (e.textContent !== text) e.textContent = text;
}

export function neuBauen(e, stand, bauen) {
  const s = JSON.stringify(stand);
  if (e.dataset.stand === s) return;
  e.dataset.stand = s;
  e.replaceChildren(...bauen());
}

export function pause(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

// ---- Server

export class Abgemeldet extends Error {}

// daten: Objekt (als JSON) oder Datei (unverändert)
export async function api(pfad, daten, signal) {
  const opt = { credentials: "same-origin", headers: {}, signal };
  if (daten !== undefined) {
    const datei = daten instanceof Blob;
    opt.method = "POST";
    opt.headers["Content-Type"] = datei ? "application/octet-stream" : "application/json";
    opt.headers["X-ChipRead"] = "1";
    opt.body = datei ? daten : JSON.stringify(daten);
  }
  const r = await fetch(pfad, opt);
  if (r.status === 401) throw new Abgemeldet();
  let antwort = {};
  try { antwort = await r.json(); } catch (e) { /* leer */ }
  if (!r.ok) {
    const e = new Error(antwort.fehler || `Fehler ${r.status}`);
    e.vomServer = true;
    throw e;
  }
  return antwort;
}

// Fehler anzeigen. Wer nicht mehr angemeldet ist, kommt zum Anmeldefeld (app.js hört auf das Ereignis).
export function fehlerZeigen(e) {
  if (e instanceof Abgemeldet) document.dispatchEvent(new Event("abgemeldet"));
  else melden(e.vomServer ? e.message : "Das ging nicht. Dein Handy hat gerade keine Verbindung.");
}

// ---- Zeiten. Der Server schickt seine Uhrzeit mit, danach richtet sich „vor 5 Minuten“.

let uhrVersatz = 0;
export function uhrStellen(serverzeit) { uhrVersatz = Date.now() / 1000 - serverzeit; }
export function jetzt() { return Date.now() / 1000 - uhrVersatz; }

export function vorText(s) {
  if (s < 60) return "gerade eben";
  const [n, eine, viele] = s < 3600 ? [s / 60, "einer Minute", "Minuten"]
    : s < 86400 ? [s / 3600, "einer Stunde", "Stunden"] : [s / 86400, "einem Tag", "Tagen"];
  return Math.floor(n) === 1 ? `vor ${eine}` : `vor ${Math.floor(n)} ${viele}`;
}

export function tagText(zeit) {
  const d = new Date(zeit * 1000), heute = new Date(jetzt() * 1000);
  const tage = Math.round((new Date(heute).setHours(12, 0, 0, 0) - new Date(d).setHours(12, 0, 0, 0)) / 864e5);
  if (tage === 0) return "heute";
  if (tage === 1) return "gestern";
  return d.toLocaleDateString("de-DE", { weekday: "long", day: "numeric", month: "long",
                                         year: d.getFullYear() === heute.getFullYear() ? undefined : "numeric" });
}

function uhr(zeit, sekunden) {
  return new Date(zeit * 1000).toLocaleTimeString("de-DE", { hour: "numeric", minute: "2-digit", second: sekunden ? "2-digit" : undefined });
}

export function uhrText(zeit) { return `${uhr(zeit)} Uhr`; }

// „4:44 bis 4:45 Uhr“, in derselben Minute nur „4:44 Uhr“
export function vonBisText(von, bis, sekunden = false) {
  const a = uhr(von, sekunden), b = uhr(bis, sekunden);
  return a === b ? `${a} Uhr` : `${a} bis ${b} Uhr`;
}

export function wannText(zeit) { return `${tagText(zeit)}, ${uhrText(zeit)}`; }

export function gross(text) { return text[0].toUpperCase() + text.slice(1); }

// ---- Chipnummer: Dreiergruppen, der Abstand kommt aus dem CSS, beim Kopieren bleiben 15 Ziffern am Stück

export function chipNummer(nummer) {
  const n = el("span", "nummer");
  for (let i = 0; i < nummer.length; i += 3) n.append(el("span", null, nummer.slice(i, i + 3)));
  return n;
}

// ---- Meldung unten und Nachfrage

let meldungZeit = null;
export function melden(text) {
  const m = $("#meldung");
  m.textContent = text;
  m.hidden = false;
  clearTimeout(meldungZeit);
  meldungZeit = setTimeout(() => { m.hidden = true; }, 4000);
}

// Nachfrage im eigenen Fenster. Antwort true nur nach einem Tipp auf „ja“.
export function fragen({ titel, text, ja, nein = "Abbrechen", gefahr = false }) {
  const d = $("#frage");
  $("#frage-titel").textContent = titel;
  $("#frage-text").textContent = text;
  $("#frage-ja").textContent = ja;
  $("#frage-ja").classList.toggle("gefahr", gefahr);
  $("#frage-nein").textContent = nein;
  return new Promise((fertig) => {
    $("#frage-ja").onclick = () => d.close("ja");
    $("#frage-nein").onclick = () => d.close("nein");
    d.returnValue = "";
    d.addEventListener("close", () => fertig(d.returnValue === "ja"), { once: true });
    d.showModal();
    $("#frage-nein").focus();
  });
}

// Über http gibt es navigator.clipboard nicht, dann über ein unsichtbares Textfeld
export async function kopieren(text) {
  try {
    if (navigator.clipboard) { await navigator.clipboard.writeText(text); return true; }
  } catch (e) { /* dann der alte Weg */ }
  const feld = el("textarea");
  feld.value = text;
  feld.readOnly = true;
  ($("dialog[open]") || document.body).append(feld);
  feld.select();
  const ok = document.execCommand("copy");
  feld.remove();
  return ok;
}

// ---- Einstellungen dieses Handys

export const einstellung = {
  lesen(name, sonst) {
    try { return localStorage.getItem(name) ?? sonst; } catch (e) { return sonst; }
  },
  merken(name, wert) {
    try { localStorage.setItem(name, wert); } catch (e) { /* privates Fenster */ }
  },
};
