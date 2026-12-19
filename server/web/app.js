// Web-App des ChipRead-Fallenservers (server/README.md). Kein Framework, keine fremden Dateien.
// Zustand per langer Abfrage (/api/zustand), Bilder per langer Abfrage je Falle (/api/bild).
"use strict";

const $ = (sel) => document.querySelector(sel);
const ansichten = new Map();       // Falle-ID → Elemente und Bildschleife
let version = 0;
let schleifeLaeuft = false;
let letzterZustand = null;
let zustandUm = 0;                  // Date.now() beim Empfang von letzterZustand

const BEFEHL_TEXT = {
  live: "Livebild", stopp: "Stopp", foto: "Foto", ping: "Ping", ausloesen: "Auslösen",
  update: "Update",
};

// Die ersten drei Ziffern der Chipnummer: Land (ISO 3166) oder Hersteller (900–998)
const CHIP_LAND = {
  "040": "Österreich", "056": "Belgien", 100: "Bulgarien", 191: "Kroatien", 203: "Tschechien", 208: "Dänemark",
  250: "Frankreich", 276: "Deutschland", 300: "Griechenland", 348: "Ungarn", 380: "Italien", 442: "Luxemburg",
  528: "Niederlande", 616: "Polen", 620: "Portugal", 642: "Rumänien", 703: "Slowakei", 705: "Slowenien",
  724: "Spanien", 756: "Schweiz", 792: "Türkei", 826: "Großbritannien",
};

function chipHerkunft(nummer) {
  const code = nummer.slice(0, 3);
  if (code === "999") return "Testcode";
  if (code >= "900") return `Herstellercode ${code}`;
  return CHIP_LAND[code] || `Ländercode ${code}`;
}

function pause(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function zahl(x, stellen = 1) {
  return Number(x).toLocaleString("de-DE", { maximumFractionDigits: stellen });
}

function dauerText(s) {
  if (s == null) return "–";
  s = Math.max(0, Math.round(s));
  if (s < 60) return `${s} s`;
  if (s < 3600) return `${Math.floor(s / 60)} min`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min`;
  return `${Math.floor(s / 86400)} d`;
}

// „2026-12-17 10:30“ → „17.12.2026 10:30“
function datumText(d) {
  return d.replace(/^(\d{4})-(\d\d)-(\d\d)/, "$3.$2.$1");
}

function zeitText(s) {
  return s < 1 ? `${Math.round(s * 1000)} ms` : `${zahl(s, 2)} s`;
}

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text != null) e.textContent = text;
  return e;
}

let meldungZeit = null;
function melden(text) {
  const m = $("#meldung");
  m.textContent = text;
  m.hidden = false;
  clearTimeout(meldungZeit);
  meldungZeit = setTimeout(() => { m.hidden = true; }, 3000);
}

class Abgemeldet extends Error {}

// daten: Objekt (als JSON) oder Datei (unverändert)
async function api(pfad, daten) {
  const opt = { credentials: "same-origin", headers: {} };
  if (daten instanceof Blob) {
    opt.method = "POST";
    opt.headers["Content-Type"] = "application/octet-stream";
    opt.headers["X-ChipRead"] = "1";
    opt.body = daten;
  } else if (daten !== undefined) {
    opt.method = "POST";
    opt.headers["Content-Type"] = "application/json";
    opt.headers["X-ChipRead"] = "1";
    opt.body = JSON.stringify(daten);
  }
  const r = await fetch(pfad, opt);
  if (r.status === 401) throw new Abgemeldet();
  let antwort = {};
  try { antwort = await r.json(); } catch (e) { /* leer */ }
  if (!r.ok) throw new Error(antwort.fehler || `Fehler ${r.status}`);
  return antwort;
}

// ---- Anmelden

function zeigeLogin() {
  schleifeLaeuft = false;
  for (const a of ansichten.values()) a.schleife = false;
  $("#app").hidden = true;
  $("#abmelden").hidden = true;
  $("#login").hidden = false;
  $("#passwort").focus();
}

function zeigeApp() {
  $("#login").hidden = true;
  $("#app").hidden = false;
  $("#abmelden").hidden = false;
  zustandSchleife();
}

$("#login-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fehler = $("#login-fehler");
  fehler.hidden = true;
  try {
    await api("/api/login", { passwort: $("#passwort").value });
    $("#passwort").value = "";
    zeigeApp();
  } catch (e) {
    fehler.textContent = e instanceof Abgemeldet ? "Passwort falsch." : e.message;
    fehler.hidden = false;
  }
});

$("#abmelden").addEventListener("click", async () => {
  try { await api("/api/logout", {}); } catch (e) { /* egal */ }
  zeigeLogin();
});

// ---- Zustand

async function zustandSchleife() {
  if (schleifeLaeuft) return;
  schleifeLaeuft = true;
  version = 0;
  while (schleifeLaeuft) {
    try {
      const z = await api(`/api/zustand?version=${version}`);
      $("#verbindung").hidden = true;
      version = z.version;
      letzterZustand = z;
      zustandUm = Date.now();
      zeichnen(z);
    } catch (e) {
      if (e instanceof Abgemeldet) { zeigeLogin(); return; }
      $("#verbindung").hidden = false;
      await pause(2000);
    }
  }
}

function befehl(falle, art, extra = {}) {
  return api("/api/befehl", { falle, befehl: art, ...extra })
    .then(() => melden(`${BEFEHL_TEXT[art]} gesendet`))
    .catch((e) => {
      if (e instanceof Abgemeldet) zeigeLogin();
      else melden(`${BEFEHL_TEXT[art]}: ${e.message}`);
    });
}

function zeichnen(z) {
  // Kopplungsanfragen
  const anfragen = $("#anfragen");
  anfragen.replaceChildren();
  for (const a of z.anfragen) {
    const k = el("section", "karte anfrage");
    k.append(el("h2", null, "Neue Falle möchte sich verbinden"));
    k.append(el("p", null, `${a.name} (${a.id})`));
    k.append(el("p", "klein", `von ${a.ip}, ${a.firmware || "Firmware unbekannt"}, seit ${dauerText(a.seit_s)}`));
    const kn = el("div", "knoepfe");
    const ja = el("button", null, "Zulassen");
    const nein = el("button", "zweit", "Ablehnen");
    ja.addEventListener("click", () => koppeln(a.id, true));
    nein.addEventListener("click", () => koppeln(a.id, false));
    kn.append(ja, nein);
    k.append(kn);
    anfragen.append(k);
  }

  // Fallen
  const ids = new Set(z.fallen.map((f) => f.id));
  for (const [id, a] of ansichten) {
    if (!ids.has(id)) {
      a.schleife = false;
      a.karte.remove();
      ansichten.delete(id);
    }
  }
  for (const f of z.fallen) {
    let a = ansichten.get(f.id);
    if (!a) {
      a = falleAnlegen(f);
      ansichten.set(f.id, a);
      $("#fallen").append(a.karte);
    }
    a.f = f;
    falleZeichnen(a);
    if (!document.hidden) bildSchleife(a);
  }
  $("#keine-falle").hidden = z.fallen.length > 0 || z.anfragen.length > 0;

  // Firmware-Pakete
  const pakete = $("#pakete");
  pakete.replaceChildren();
  for (const p of z.firmware) {
    const li = el("li", "paket");
    li.append(el("span", null, `${p.programm} ${p.version} für ${p.geraet}, ${zahl(p.kb)} kB, gebaut ${datumText(p.gebaut)}`));
    const weg = el("button", "flach", "Entfernen");
    weg.addEventListener("click", () => {
      api("/api/firmware-entfernen", { geraet: p.geraet }).then(() => melden("Paket entfernt")).catch(fehlerZeigen);
    });
    li.append(weg);
    pakete.append(li);
  }
  if (!z.firmware.length) pakete.append(el("li", "leise", "Kein Paket da."));

  // Ereignisse
  const liste = $("#ereignisse");
  liste.replaceChildren();
  for (const e of z.ereignisse) {
    const li = el("li", e.art === "fang" ? "alarm" : e.art === "chip" ? "chip" : null);
    const zeit = new Date(e.zeit * 1000);
    li.append(el("time", null, zeit.toLocaleTimeString("de-DE")));
    li.append(el("b", null, `${e.name}: `));
    li.append(document.createTextNode(e.text));
    liste.append(li);
  }
  if (!z.ereignisse.length) liste.append(el("li", "leise", "Noch keine."));
}

function fehlerZeigen(e) {
  if (e instanceof Abgemeldet) zeigeLogin();
  else melden(e.message);
}

$("#paket-hochladen").addEventListener("click", () => $("#paket-datei").click());
$("#paket-datei").addEventListener("change", async () => {
  const feld = $("#paket-datei"), knopf = $("#paket-hochladen");
  const datei = feld.files[0];
  if (!datei) return;
  knopf.disabled = true;
  knopf.textContent = "Lade hoch …";
  try {
    const p = await api("/api/firmware", datei);
    melden(`Firmware ${p.version} für ${p.geraet} liegt bereit`);
  } catch (e) {
    fehlerZeigen(e);
  }
  feld.value = "";   // dieselbe Datei noch einmal wählen können
  knopf.disabled = false;
  knopf.textContent = "Paket hochladen";
});

function koppeln(id, zulassen) {
  api("/api/kopplung", { id, zulassen })
    .then(() => melden(zulassen ? "Zugelassen, die Falle holt sich jetzt ihren Schlüssel" : "Abgelehnt"))
    .catch((e) => melden(e.message));
}

// Die Nummer in Dreiergruppen. Der Abstand kommt aus dem CSS, beim Kopieren bleiben 15 Ziffern am Stück.
function chipNummer(nummer) {
  const n = el("span", "nummer");
  for (let i = 0; i < nummer.length; i += 3) n.append(el("span", null, nummer.slice(i, i + 3)));
  return n;
}

function benennen(nummer, name) {
  const neu = prompt(`Name zur Chipnummer ${nummer.slice(0, 3)} ${nummer.slice(3)}\n(leer lassen löscht den Namen)`, name);
  if (neu === null || neu.trim() === name) return;
  api("/api/katze", { nummer, name: neu.trim() })
    .then(() => melden(neu.trim() ? `${neu.trim()} gespeichert` : "Name gelöscht"))
    .catch((e) => {
      if (e instanceof Abgemeldet) zeigeLogin();
      else melden(e.message);
    });
}

function chipZeichnen(a, vergangen) {
  const chips = a.f.chips || [];
  const leser = (a.f.status || {}).leser;
  a.chip.hidden = !chips.length && !leser;
  if (a.chip.hidden) return;

  // Nur bei Änderungen neu aufbauen: sonst verschwände jede Sekunde, was man gerade markiert hat
  const stand = JSON.stringify(chips.map((c) => [c.nummer, c.name, c.zeit, c.tier, c.test]));
  if (stand !== a.chipStand) {
    a.chipStand = stand;
    a.chipJetzt.replaceChildren();
    a.chipListe.replaceChildren();
    a.chipZeiten = [];
    if (!chips.length) {
      a.chipJetzt.append(el("p", "leise", "Noch kein Chip gelesen."));
    } else {
      const c = chips[0];
      a.chipJetzt.append(el("p", c.name ? "katze" : "katze leise", c.name || "Unbekannter Chip"));
      a.chipJetzt.append(chipNummer(c.nummer));
      a.chipInfo = el("p", "klein");
      const name = el("button", "flach", c.name ? "Name ändern" : "Name geben");
      name.addEventListener("click", () => benennen(c.nummer, c.name));
      a.chipJetzt.append(a.chipInfo, name);
    }
    for (const c of chips) {
      const li = el("li");
      const zeit = el("time");
      li.append(zeit, el("b", null, c.name ? `${c.name} ` : ""), chipNummer(c.nummer));
      if (c.test) li.append(el("span", "leise", " Test"));
      a.chipListe.append(li);
      a.chipZeiten.push(zeit);
    }
    a.chipMehr.hidden = chips.length < 2;
    a.chipMehr.firstChild.textContent = chips.length < 10 ? `Letzte ${chips.length} Lesungen` : "Letzte 10 Lesungen";
  }
  if (!chips.length) return;

  const c = chips[0];
  const alter = c.alter_s + vergangen;
  a.chip.classList.toggle("neu", alter < 15);
  const teile = [`vor ${dauerText(alter)}`, chipHerkunft(c.nummer)];
  if (!c.tier) teile.push("ohne Tier-Kennung");
  if (c.test) teile.push("Test, keine echte Lesung");
  a.chipInfo.textContent = teile.join(" · ");
  chips.forEach((x, i) => {
    const d = new Date(x.zeit * 1000);
    const heute = d.toDateString() === new Date().toDateString();
    a.chipZeiten[i].textContent = heute ? d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })
      : d.toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  });
}

// Update der Falle: bereitliegendes Paket, laufendes Update oder das Ergebnis des letzten
function updateZeichnen(a, vergangen) {
  const u = a.f.update;
  const s = u.stand;
  const alter = s ? s.alter_s + vergangen : 0;
  const laeuft = s && ["freigegeben", "laedt", "neustart"].includes(s.zustand);
  const ergebnis = s && !laeuft && (s.zustand !== "fertig" || alter < 600);
  a.update.hidden = !laeuft && !ergebnis && !u.verfuegbar;
  if (a.update.hidden) return;

  a.updateTitel.textContent = laeuft || ergebnis ? `Update auf ${s.version}` : `Update ${u.verfuegbar.version} liegt bereit`;
  const texte = {
    freigegeben: a.f.online ? "Freigegeben, die Falle holt es gleich." : "Freigegeben. Die Falle holt es, sobald sie wieder verbunden ist.",
    laedt: `Die Falle lädt, ${Math.round((s && s.anteil || 0) * 100)} %.`,
    neustart: alter < 360 ? "Geladen und geprüft, die Falle startet neu. Meldet sie sich nicht, kehrt sie nach 5 min von selbst zur alten Firmware zurück."
      : "Die Falle hat sich nach dem Neustart noch nicht gemeldet. Hat sie Strom und Netz?",
    fertig: "Fertig, die neue Firmware läuft.",
    fehler: `Abgebrochen: ${s && s.text}. Die bisherige Firmware läuft weiter.`,
    zurueck: `Gescheitert: ${s && s.text}. Die alte Firmware läuft wieder.`,
  };
  const zeilen = [];
  if (laeuft || ergebnis) zeilen.push(texte[s.zustand]);
  if (!laeuft && u.verfuegbar) {
    zeilen.push(u.annahme ? `${u.verfuegbar.programm} ${u.verfuegbar.version}, ${zahl(u.verfuegbar.kb)} kB, gebaut ${datumText(u.verfuegbar.gebaut)}.`
      : "Diese Firmware nimmt keine Updates an (Schlüssel fehlt). Einmal per USB flashen.");
  }
  a.updateText.textContent = zeilen.join(" ");
  a.updateBalken.hidden = !(laeuft && s.zustand === "laedt");
  a.updateBalken.value = s && s.anteil || 0;
  a.update.classList.toggle("gescheitert", Boolean(ergebnis && s.zustand !== "fertig"));
  a.update.classList.toggle("fertig", Boolean(ergebnis && s.zustand === "fertig"));
  a.updateStart.hidden = laeuft || !u.verfuegbar || !u.annahme;
  a.updateStart.disabled = !a.f.online;
  a.updateStart.textContent = ergebnis && s.zustand !== "fertig" && s.version === u.verfuegbar?.version ? "Noch einmal versuchen" : "Update starten";
  a.updateStopp.hidden = !(laeuft && s.zustand !== "neustart");
}

function falleAnlegen(f) {
  const a = { id: f.id, bildNr: 0, schleife: false, url: null };
  a.karte = el("section", "karte falle");
  const kopf = el("div", "kopf");
  a.titel = el("h2");
  a.punkt = el("span", "punkt");
  kopf.append(a.titel, a.punkt);
  a.info = el("p", "klein");

  a.chip = el("div", "chipfeld");
  a.chip.append(el("h3", null, "Chip"));
  a.chipJetzt = el("div");
  a.chipMehr = el("details");
  a.chipListe = el("ul", "liste");
  a.chipMehr.append(el("summary"), a.chipListe);
  a.chip.append(a.chipJetzt, a.chipMehr);

  a.update = el("div", "updatefeld");
  a.updateTitel = el("h3");
  a.updateText = el("p", "klein");
  a.updateBalken = el("progress");
  a.updateStart = el("button", null, "Update starten");
  a.updateStopp = el("button", "zweit", "Abbrechen");
  a.update.append(a.updateTitel, a.updateText, a.updateBalken, a.updateStart, a.updateStopp);

  const rahmen = el("div", "bildrahmen");
  a.img = el("img");
  a.img.alt = "Bild der Falle";
  a.img.hidden = true;   // bis zum ersten Bild, sonst zeigt der Browser ein kaputtes Bild
  a.leer = el("div", "leer", "Noch kein Bild");
  a.marke = el("div", "live-marke", "LIVE");
  rahmen.append(a.img, a.leer, a.marke);
  a.bildinfo = el("div", "bildinfo");

  const kn = el("div", "knoepfe");
  a.live = el("button", null, "Livebild");
  a.groesse = el("select");
  for (const [wert, text] of [["qvga", "320 × 240"], ["vga", "640 × 480"]]) {
    const o = el("option", null, text);
    o.value = wert;
    a.groesse.append(o);
  }
  a.foto = el("button", "zweit", "Foto");
  a.ping = el("button", "zweit", "Ping");
  a.ausloesen = el("button", "warnung breit", "Auslösen (Test)");
  kn.append(a.live, a.groesse, a.foto, a.ping, a.ausloesen);

  const details = el("details");
  details.append(el("summary", null, "Befehle und Verbindung"));
  a.befehle = el("ul", "liste");
  a.technik = el("p", "klein");
  a.entkoppeln = el("button", "flach", "Falle entkoppeln");
  details.append(a.befehle, a.technik, a.entkoppeln);

  a.karte.append(kopf, a.info, a.update, a.chip, rahmen, a.bildinfo, kn, details);

  a.live.addEventListener("click", () => {
    if (a.f.live.aktiv) befehl(a.id, "stopp");
    else befehl(a.id, "live", { dauer: 60, groesse: a.groesse.value });
  });
  a.groesse.addEventListener("change", () => {
    if (a.f.live.aktiv) befehl(a.id, "live", { dauer: 60, groesse: a.groesse.value });
  });
  a.foto.addEventListener("click", () => befehl(a.id, "foto", { groesse: a.groesse.value }));
  a.ping.addEventListener("click", () => befehl(a.id, "ping"));
  a.ausloesen.addEventListener("click", () => {
    if (confirm("Falle auslösen?\n\nIm Test hängt kein Hubmagnet an der Falle, sie meldet nur, dass sie ausgelöst hätte.")) {
      befehl(a.id, "ausloesen");
    }
  });
  a.updateStart.addEventListener("click", () => {
    const v = a.f.update.verfuegbar.version;
    if (confirm(`${a.f.name} auf Firmware ${v} aktualisieren?\n\nNur starten, wenn die Falle nicht scharf und leer ist. Sie lädt das Update und startet neu, solange liest und meldet sie nichts.`)) {
      api("/api/update", { falle: a.id, version: v }).then(() => melden("Update freigegeben")).catch(fehlerZeigen);
    }
  });
  a.updateStopp.addEventListener("click", () => {
    api("/api/update-abbrechen", { falle: a.id }).then(() => melden("Update abgebrochen")).catch(fehlerZeigen);
  });
  a.entkoppeln.addEventListener("click", () => {
    if (confirm(`${a.f.name} entkoppeln? Sie muss sich danach neu anmelden und zugelassen werden.`)) {
      api("/api/entkoppeln", { id: a.id }).catch((e) => melden(e.message));
    }
  });
  return a;
}

function falleZeichnen(a) {
  const f = a.f;
  const vergangen = (Date.now() - zustandUm) / 1000;
  a.titel.textContent = f.name;
  a.punkt.textContent = f.online ? "verbunden" : "getrennt";
  a.punkt.className = `punkt ${f.online ? "an" : "aus"}`;
  const s = f.status || {};
  const teile = [];
  if (s.netz) teile.push(s.rssi ? `${s.netz} ${s.rssi} dBm` : s.netz);
  if (s.laufzeit) teile.push(`läuft seit ${dauerText(Number(s.laufzeit) + vergangen)}`);
  if (!f.online && f.zuletzt_s != null) teile.push(`zuletzt vor ${dauerText(f.zuletzt_s + vergangen)}`);
  if (!f.online && f.zuletzt_s == null) teile.push("noch nie verbunden");
  a.info.textContent = teile.join(" · ") || f.id;

  updateZeichnen(a, vergangen);
  chipZeichnen(a, vergangen);

  a.live.textContent = f.live.aktiv ? `Stoppen (${dauerText(Math.max(0, f.live.rest_s - vergangen))})` : "Livebild";
  a.marke.hidden = !(f.live.aktiv && f.bild.art === "live");
  const update = f.update.stand && ["freigegeben", "laedt", "neustart"].includes(f.update.stand.zustand);
  for (const b of [a.live, a.foto, a.ping, a.ausloesen]) b.disabled = !f.online || update;
  a.live.disabled = (!f.online || update) && !f.live.aktiv;
  // Während eines Livebilds zeigt die Auswahl dessen Größe, sonst bleibt die eigene Wahl stehen
  if (f.live.aktiv && document.activeElement !== a.groesse) a.groesse.value = f.live.groesse;

  const bi = [];
  if (f.bild.nr) {
    bi.push(`${f.bild.art === "foto" ? "Foto" : "Bild"} ${f.bild.nr}`);
    if (f.bild.alter_s != null) bi.push(`vor ${dauerText(f.bild.alter_s + vergangen)}`);
    bi.push(`${zahl(f.bild.kb)} kB`);
  }
  if (f.live.aktiv && f.live.fps) bi.push(`${zahl(f.live.fps)} Bilder/s, ${zahl(f.live.kbs)} kB/s`);
  a.bildinfo.textContent = bi.join(" · ");

  a.befehle.replaceChildren();
  for (const b of f.befehle) {
    const dauer = b.dauer_s != null ? ` nach ${zeitText(b.dauer_s)}` : "";
    const text = b.text ? `: ${b.text}` : "";
    a.befehle.append(el("li", null, `${BEFEHL_TEXT[b.befehl] || b.befehl} ${b.zustand}${dauer}${text}`));
  }
  if (!f.befehle.length) a.befehle.append(el("li", "leise", "Noch keine Befehle."));
  const tech = Object.entries(s).map(([k, v]) => `${k} ${v}`).join(" · ");
  a.technik.textContent = `${f.id}${tech ? " · " + tech : ""}`;
}

// ---- Bilder: lange Abfrage je Falle, solange die Seite sichtbar ist.
// Solange jemand zuschaut, läuft ein Livebild weiter; ohne Zuschauer beendet der Server es nach 30 s.

async function bildSchleife(a) {
  if (a.schleife) return;
  a.schleife = true;
  while (a.schleife && !document.hidden && ansichten.get(a.id) === a) {
    try {
      const r = await fetch(`/api/bild?falle=${encodeURIComponent(a.id)}&nach=${a.bildNr}`,
                            { credentials: "same-origin", cache: "no-store" });
      if (r.status === 401) { zeigeLogin(); break; }
      if (r.status === 200) {
        a.bildNr = parseInt(r.headers.get("X-Bild-Nr"), 10) || a.bildNr + 1;
        const url = URL.createObjectURL(await r.blob());
        const alt = a.url;
        a.url = url;
        a.img.src = url;
        a.img.hidden = false;
        a.leer.hidden = true;
        if (alt) setTimeout(() => URL.revokeObjectURL(alt), 2000);
      } else if (r.status !== 204) {
        await pause(2000);
      }
    } catch (e) {
      await pause(2000);
    }
  }
  a.schleife = false;
}

document.addEventListener("visibilitychange", () => {
  if (!document.hidden) for (const a of ansichten.values()) bildSchleife(a);
});

// Zeiten jede Sekunde weiterzählen, ohne den Server zu fragen
setInterval(() => {
  if (!letzterZustand) return;
  for (const a of ansichten.values()) if (a.f) falleZeichnen(a);
}, 1000);

// Start: angemeldet? Dann gleich die App, sonst das Anmeldefeld
api("/api/zustand?version=-1")
  .then(() => zeigeApp())
  .catch((e) => (e instanceof Abgemeldet ? zeigeLogin() : zeigeApp()));
