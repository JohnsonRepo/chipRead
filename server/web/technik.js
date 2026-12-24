// Bereich „Technik“ der Web-App: Messwerte, Ping, Auslösen zum Test, Updates, Name und Kopplung der Fallen, Protokoll,
// Firmware-Pakete. Für die Person, die die Falle betreut. Die einfachen Ansichten stehen in app.js.

import {
  $, api, chipNummer, einstellung, el, fehlerZeigen, fragen, jetzt, melden, neuBauen, setzen, tagText, vonBisText,
} from "./basis.js";

const ansichten = new Map();   // Falle-ID → Elemente
let letzter = null;            // letzter Zustand, für die Knöpfe

const BEFEHL_TEXT = { live: "Livebild", stopp: "Stopp", foto: "Foto", ping: "Ping", ausloesen: "Auslösen", update: "Update" };

function zahl(x, stellen = 1) {
  return Number(x).toLocaleString("de-DE", { maximumFractionDigits: stellen });
}

function dauerText(s) {
  s = Math.max(0, Math.round(s));
  if (s < 60) return `${s} s`;
  if (s < 3600) return `${Math.floor(s / 60)} min`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min`;
  return `${Math.floor(s / 86400)} d`;
}

function zeitText(s) {
  return s < 1 ? `${Math.round(s * 1000)} ms` : `${zahl(s, 2)} s`;
}

// „2026-12-17 10:30“ → „17.12.2026 10:30“
function datumText(d) {
  return d.replace(/^(\d{4})-(\d\d)-(\d\d)/, "$3.$2.$1");
}

function befehl(a, art) {
  api("/api/befehl", { falle: a.id, befehl: art }).then(() => melden(`${BEFEHL_TEXT[art]} gesendet`)).catch(fehlerZeigen);
}

// ---- Eine Karte je Falle

function anlegen(id) {
  const a = { id };
  a.titel = el("h2");
  a.info = el("p", "klein");

  a.updateTitel = el("h3");
  a.updateText = el("p", "klein");
  a.updateBalken = el("progress");
  a.updateStart = el("button", null, "Update starten");
  a.updateStopp = el("button", "zweit", "Abbrechen");
  a.update = el("div", "updatefeld", a.updateTitel, a.updateText, a.updateBalken, a.updateStart, a.updateStopp);

  a.ping = el("button", "zweit", "Ping");
  a.ausloesen = el("button", "gefahr", "Auslösen");
  a.name = el("button", "zweit", "Name ändern");
  a.entfernen = el("button", "zweit", "Falle entfernen");

  a.chips = el("ul", "liste");
  a.befehle = el("ul", "liste");
  a.werte = el("p", "klein");
  a.nameFeld = el("input");
  a.nameFeld.maxLength = 40;
  a.nameFeld.setAttribute("aria-label", "Name der Falle");
  a.nameForm = el("form", null, a.nameFeld, el("button", null, "Name speichern"));
  a.nameForm.hidden = true;
  a.karte = el("section", "karte", a.titel, a.info, a.update,
               el("div", "knoepfe", a.ping, a.ausloesen, a.name, a.entfernen), a.nameForm,
               el("details", null, el("summary", null, "Letzte Chiplesungen"), a.chips),
               el("details", null, el("summary", null, "Letzte Befehle"), a.befehle),
               el("details", null, el("summary", null, "Meldung der Falle"), a.werte));

  a.ping.addEventListener("click", () => befehl(a, "ping"));
  a.ausloesen.addEventListener("click", async () => {
    if (await fragen({ titel: `${a.f.name} auslösen?`, gefahr: true, ja: "Auslösen",
                       text: "Ohne Blick ins Bild. Nur zum Testen, wenn niemand und kein Tier an der Tür ist.\n\n"
                         + "Die Testfirmware meldet nur, dass sie ausgelöst hätte." })) befehl(a, "ausloesen");
  });
  a.name.addEventListener("click", () => {
    a.nameForm.hidden = !a.nameForm.hidden;
    a.nameFeld.value = a.f.name;
    if (!a.nameForm.hidden) a.nameFeld.focus();
  });
  a.nameForm.addEventListener("submit", (ev) => {
    ev.preventDefault();
    api("/api/falle-name", { id: a.id, name: a.nameFeld.value })
      .then(() => { a.nameForm.hidden = true; melden("Name gespeichert"); }).catch(fehlerZeigen);
  });
  a.entfernen.addEventListener("click", async () => {
    if (await fragen({ titel: `${a.f.name} entfernen?`, gefahr: true, ja: "Entfernen",
                       text: "Sie muss sich danach neu anmelden und wieder hinzugefügt werden." })) {
      api("/api/entkoppeln", { id: a.id }).catch(fehlerZeigen);
    }
  });
  a.updateStart.addEventListener("click", async () => {
    const v = a.f.update.verfuegbar.version;
    if (await fragen({ titel: `${a.f.name} auf Firmware ${v} aktualisieren?`, ja: "Update starten",
                       text: "Nur starten, wenn die Falle nicht scharf und leer ist. Sie lädt das Update und startet neu, "
                         + "solange liest und meldet sie nichts." })) {
      api("/api/update", { falle: a.id, version: v }).then(() => melden("Update freigegeben")).catch(fehlerZeigen);
    }
  });
  a.updateStopp.addEventListener("click", () => {
    api("/api/update-abbrechen", { falle: a.id }).then(() => melden("Update abgebrochen")).catch(fehlerZeigen);
  });
  return a;
}

// Bereitliegendes Paket, laufendes Update oder das Ergebnis des letzten. Rückgabe: Läuft gerade eines?
function updateZeichnen(a, vergangen) {
  const u = a.f.update, s = u.stand;
  const alter = s ? s.alter_s + vergangen : 0;
  const laeuft = Boolean(s) && ["freigegeben", "laedt", "neustart"].includes(s.zustand);
  const ergebnis = Boolean(s) && !laeuft && (s.zustand !== "fertig" || alter < 600);
  a.update.hidden = !laeuft && !ergebnis && !u.verfuegbar;
  if (a.update.hidden) return laeuft;

  setzen(a.updateTitel, laeuft || ergebnis ? `Update auf ${s.version}` : `Update ${u.verfuegbar.version} liegt bereit`);
  const zeilen = [];
  if (laeuft || ergebnis) {
    zeilen.push({
      freigegeben: a.f.online ? "Freigegeben, die Falle holt es gleich."
        : "Freigegeben. Die Falle holt es, sobald sie wieder verbunden ist.",
      laedt: `Die Falle lädt, ${Math.round((s.anteil || 0) * 100)} %.`,
      neustart: alter < 360 ? "Geladen und geprüft, die Falle startet neu. Meldet sie sich nicht, kehrt sie nach 5 min von "
        + "selbst zur alten Firmware zurück." : "Die Falle hat sich nach dem Neustart noch nicht gemeldet. Hat sie Strom und Netz?",
      fertig: "Fertig, die neue Firmware läuft.",
      fehler: `Abgebrochen: ${s.text}. Die bisherige Firmware läuft weiter.`,
      zurueck: `Gescheitert: ${s.text}. Die alte Firmware läuft wieder.`,
    }[s.zustand]);
  }
  if (!laeuft && u.verfuegbar) {
    zeilen.push(u.annahme ? `${u.verfuegbar.programm} ${u.verfuegbar.version}, ${zahl(u.verfuegbar.kb)} kB, gebaut ${datumText(u.verfuegbar.gebaut)}.`
      : "Diese Firmware nimmt keine Updates an (Schlüssel fehlt). Einmal per USB flashen.");
  }
  setzen(a.updateText, zeilen.join(" "));
  a.updateBalken.hidden = !(laeuft && s.zustand === "laedt");
  a.updateBalken.value = s?.anteil || 0;
  a.update.classList.toggle("gescheitert", ergebnis && s.zustand !== "fertig");
  a.update.classList.toggle("fertig", ergebnis && s.zustand === "fertig");
  a.updateStart.hidden = laeuft || !u.verfuegbar || !u.annahme;
  a.updateStart.disabled = !a.f.online;
  setzen(a.updateStart, ergebnis && s.zustand !== "fertig" && s.version === u.verfuegbar?.version ? "Noch einmal versuchen" : "Update starten");
  a.updateStopp.hidden = !(laeuft && s.zustand !== "neustart");
  return laeuft;
}

function falleZeichnen(a) {
  const f = a.f, s = f.status, vergangen = jetzt() - letzter.jetzt;
  setzen(a.titel, f.name);
  const teile = [f.online ? "verbunden" : f.zuletzt_s == null ? "noch nie verbunden"
    : `getrennt, zuletzt vor ${dauerText(f.zuletzt_s + vergangen)}`];
  if (s.netz) teile.push(s.rssi ? `${s.netz} ${s.rssi} dBm` : s.netz);
  if (s.laufzeit) teile.push(`läuft seit ${dauerText(Number(s.laufzeit) + vergangen)}`);
  if (s.version) teile.push(`Firmware ${s.version}`);
  setzen(a.info, teile.join(" · "));

  const update = updateZeichnen(a, vergangen);
  a.ping.disabled = a.ausloesen.disabled = !f.online || update;

  // Mit weniger als 30 s Pause zählen Lesungen desselben Chips als ein Besuch (lib/sichtungen der Firmware)
  neuBauen(a.chips, f.chips.map((c) => [c.nummer, c.name, c.zeit, c.lesungen, tagText(c.erste)]), () => f.chips.length ? f.chips.map((c) => el("li", null,
    `${tagText(c.erste)}, ${vonBisText(c.erste, c.zeit, true)}: ${c.name ? `${c.name}, ` : ""}`, chipNummer(c.nummer),
    `, ${c.lesungen}-mal gelesen${c.test ? " (Test)" : ""}`)) : [el("li", "leise", "Noch keine Lesungen.")]);

  neuBauen(a.befehle, f.befehle, () => f.befehle.length ? f.befehle.map((b) => el("li", null,
    `${BEFEHL_TEXT[b.befehl] || b.befehl}: ${b.zustand}`
      + (b.dauer_s != null ? ` nach ${zeitText(b.dauer_s)}` : "")
      + (b.ergebnis ? ` (${b.ergebnis})` : "") + (b.text ? `, ${b.text}` : ""))) : [el("li", "leise", "Noch keine Befehle.")]);
  setzen(a.werte, [f.id, ...Object.entries(s).map(([k, v]) => `${k} ${v}`)].join(" · "));
}

// ---- Alles zusammen, von app.js aufgerufen, solange der Bereich offen ist

export function technikZeichnen(z) {
  letzter = z;
  const ids = new Set(z.fallen.map((f) => f.id));
  for (const [id, a] of ansichten) {
    if (!ids.has(id)) { a.karte.remove(); ansichten.delete(id); }
  }
  for (const f of z.fallen) {
    let a = ansichten.get(f.id);
    if (!a) {
      a = anlegen(f.id);
      ansichten.set(f.id, a);
      $("#technik-fallen").append(a.karte);
    }
    a.f = f;
    falleZeichnen(a);
  }

  neuBauen($("#pakete"), z.firmware, () => z.firmware.length ? z.firmware.map((p) => {
    const weg = el("button", "flach", "Entfernen");
    weg.addEventListener("click", () => {
      api("/api/firmware-entfernen", { geraet: p.geraet }).then(() => melden("Paket entfernt")).catch(fehlerZeigen);
    });
    return el("li", "paket", el("span", null, `${p.programm} ${p.version} für ${p.geraet}, ${zahl(p.kb)} kB, gebaut ${datumText(p.gebaut)}`), weg);
  }) : [el("li", "leise", "Kein Paket da.")]);

  neuBauen($("#ereignisse"), z.ereignisse, () => z.ereignisse.length ? z.ereignisse.map((e) => el(
    "li", e.art === "fang" ? "alarm-zeile" : null,
    el("time", null, new Date(e.zeit * 1000).toLocaleTimeString("de-DE")), el("b", null, `${e.name}: `), e.text))
    : [el("li", "leise", "Noch keine Ereignisse seit dem Start des Servers.")]);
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

// ---- Einstellungen dieses Handys (app.js liest sie)

$("#groesse").value = einstellung.lesen("groesse", "vga");
$("#groesse").addEventListener("change", (ev) => einstellung.merken("groesse", ev.target.value));
$("#messwerte").checked = einstellung.lesen("messwerte", "nein") === "ja";
$("#messwerte").addEventListener("change", (ev) => einstellung.merken("messwerte", ev.target.checked ? "ja" : "nein"));
