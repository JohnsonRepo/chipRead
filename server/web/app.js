// Web-App der Falle (server/README.md): einfache Ansichten für die Vereinsmitglieder.
// Alles, was nur zum Einrichten und Testen da ist, steht im Bereich „Service“ mit eigenem Passwort (service.js,
// technik.js). Kein Framework, keine fremden Dateien.
// Zustand per langer Abfrage (/api/zustand), Bilder per langer Abfrage der gezeigten Falle (/api/bild),
// Katzen und Verlauf (/api/buch) nur, wenn sich dort etwas geändert hat.

import {
  $, Abgemeldet, api, chipNummer, einstellung, el, fehlerZeigen, fragen, gross, jetzt, kopieren, melden, neuBauen, pause,
  setzen, tagText, uhrStellen, uhrText, vonBisText, vorText, wannText, zeichen,
} from "./basis.js";
import { serviceZeichnen } from "./service.js";
import { technikZeichnen } from "./technik.js";

const SEITEN = ["falle", "katzen", "verlauf", "hilfe", "service"];
const LIVE_DAUER_S = 120;
const ANTWORT_S = 30;              // so lange wartet die App auf eine Antwort der Falle

let version = 0;
let angemeldet = false;
let zustand = null;                // letzte Antwort von /api/zustand
let buch = null;                   // letzte Antwort von /api/buch
let gestoert = 0;                  // Date.now(), seit das Handy den Server nicht erreicht, sonst 0
let abfrage = null;                // AbortController der langen Abfrage
let weckruf = false;               // Abfrage absichtlich abgebrochen, keine Störung
let gewaehlt = einstellung.lesen("falle", "");
const bild = { falle: "", nr: 0, url: null, laeuft: false };
let warteBild = null;              // { falle, art, nr, um, befehl }: Livebild oder Foto angefordert, noch kein Bild da
let antwort = null;                // { falle, text, schlecht, nr, um }: was unter dem Bild steht

// ---- Anmelden

function loginZeigen() {
  angemeldet = false;
  zustand = buch = null;
  abfrage?.abort();
  for (const d of document.querySelectorAll("dialog[open]")) d.close();
  $("#app").hidden = true;
  $("#login").hidden = false;
}

function appZeigen() {
  $("#login").hidden = true;
  $("#app").hidden = false;
  if (!angemeldet) {
    angemeldet = true;
    zustandSchleife();
  }
  seiteZeigen();
}

document.addEventListener("abgemeldet", loginZeigen);

// Dasselbe Feld für beide Passwörter. Mit dem Service-Passwort ist man zugleich in der normalen App angemeldet.
let loginService = false;
function loginArt(service) {
  loginService = service;
  $("#login-konto").value = service ? "Service" : "Verein";
  $("#passwort-titel").textContent = service ? "Service-Passwort" : "Passwort";
  $("#login-text").hidden = service;
  $("#login-service").textContent = service ? "Zurück zur normalen Anmeldung" : "Zum Service (Betreuung der Falle)";
  $("#login-fehler").hidden = true;
  $("#passwort").value = "";
}
$("#login-service").addEventListener("click", () => { loginArt(!loginService); $("#passwort").focus(); });

$("#login-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const fehler = $("#login-fehler");
  fehler.hidden = true;
  try {
    await api(loginService ? "/api/service/login" : "/api/login", { passwort: $("#passwort").value });
    if (loginService) location.hash = "#service";
    loginArt(false);
    appZeigen();
  } catch (e) {
    fehler.textContent = e instanceof Abgemeldet
      ? "Das Passwort stimmt nicht. Achte auf große und kleine Buchstaben."
      : e.vomServer ? e.message : "Keine Verbindung. Prüfe WLAN oder Internet an deinem Handy.";
    fehler.hidden = false;
  }
});

$("#passwort-zeigen").addEventListener("change", (ev) => {
  $("#passwort").type = ev.target.checked ? "text" : "password";
});

$("#abmelden").addEventListener("click", async () => {
  if (!await fragen({ titel: "Dieses Handy abmelden?", text: "Danach brauchst du wieder das Passwort.",
                      ja: "Abmelden" })) return;
  api("/api/logout", {}).then(loginZeigen).catch(fehlerZeigen);
});

// ---- Seiten

function seite() {
  const s = location.hash.slice(1).replace("technik", "service");   // so hieß der Bereich bis Dezember 2026
  return SEITEN.includes(s) ? s : "falle";
}

function seiteZeigen() {
  const s = seite();
  for (const x of SEITEN) $(`#seite-${x}`).hidden = x !== s;
  for (const a of document.querySelectorAll("nav a")) {
    const hier = a.hash === `#${s}` || (s === "service" && a.hash === "#hilfe");
    if (hier) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  }
  zeichnen();
  bildSchleife();
}

window.addEventListener("hashchange", () => {
  if (!angemeldet) return;
  seiteZeigen();
  window.scrollTo(0, 0);
});

function hilfeOeffnen(id) {
  location.hash = "#hilfe";
  for (const d of document.querySelectorAll("#seite-hilfe details")) d.open = d.id === id;
}

// ---- Zustand holen

async function zustandSchleife() {
  version = 0;
  while (angemeldet) {
    abfrage = new AbortController();
    weckruf = false;
    const frist = setTimeout(() => abfrage.abort(), 30000);   // der Server antwortet spätestens nach 20 s
    try {
      const z = await api(`/api/zustand?version=${version}`, undefined, abfrage.signal);
      gestoert = 0;
      version = z.version;
      if (z.start !== zustand?.start) bild.falle = "";   // Server neu gestartet, er zählt die Bilder wieder ab 1
      zustand = z;
      uhrStellen(z.jetzt);
      if (!buch || buch.buch !== z.buch) buch = await api("/api/buch", undefined, abfrage.signal);
      zeichnen();
      bildSchleife();
    } catch (e) {
      if (e instanceof Abgemeldet) { loginZeigen(); return; }
      version = 0;
      if (weckruf) continue;   // selbst abgebrochen, um sofort neu zu fragen
      gestoert ||= Date.now();
      zeichnen();
      if (angemeldet) await pause(1500);
    } finally {
      clearTimeout(frist);
    }
  }
}

function dieFalle() {
  const alle = zustand?.fallen || [];
  return alle.find((f) => f.id === gewaehlt) || alle.find((f) => f.lage === "fang") || alle[0];
}

// ---- Zeichnen

function zeichnen() {
  if (!angemeldet) return;
  $("#start").hidden = Boolean(zustand);
  if (!zustand) {
    setzen($("#start"), gestoert && Date.now() - gestoert > 3000
      ? "Keine Verbindung. Prüfe WLAN oder Internet an deinem Handy." : "Einen Moment …");
    return;
  }
  const s = seite(), f = dieFalle();
  alarmZeichnen(s, f);
  if (s === "falle") {
    $("#seite-falle").classList.toggle("fang-zuerst", f?.lage === "fang");
    anfragenZeichnen();
    neueFalleZeichnen();
    wahlZeichnen(f);
    $("#keine-falle").hidden = zustand.fallen.length > 0 || zustand.anfragen.length > 0;
    $("#falle").hidden = !f;
    if (f) falleZeichnen(f);
  }
  if (s === "katzen") katzenZeichnen();
  if (s === "verlauf") verlaufZeichnen();
  if (s === "service" && serviceZeichnen(zustand, zeichnen)) { neueFalleZeichnen(); technikZeichnen(zustand); }
}

function alarmZeichnen(s, f) {
  const zu = zustand.fallen.filter((x) => x.lage === "fang");
  const woanders = zu.filter((x) => s !== "falle" || x.id !== f?.id);
  document.title = zu.length ? "Falle ist zu! – Katzenfalle" : "Katzenfalle";
  $("#alarm").hidden = !woanders.length;
  if (!woanders.length) return;
  setzen($("#alarm-titel"), zustand.fallen.length > 1 ? `${woanders[0].name}: Die Falle ist zu!` : "Die Falle ist zu!");
  $("#alarm").onclick = () => { waehlen(woanders[0].id); location.hash = "#falle"; };
}

function anfragenZeichnen() {
  neuBauen($("#anfragen"), zustand.anfragen.map((a) => [a.id, a.name]), () => zustand.anfragen.map((a) => {
    const ja = el("button", "gross", "Ja, hinzufügen"), nein = el("button", "gross zweit", "Nein");
    const antworten = (zulassen) => () => api("/api/kopplung", { id: a.id, zulassen })
      .then(() => melden(zulassen ? "Die Falle wird hinzugefügt, einen Moment …" : "Die Falle wurde abgelehnt."))
      .catch(fehlerZeigen);
    ja.addEventListener("click", antworten(true));
    nein.addEventListener("click", antworten(false));
    return el("section", "karte",
              el("h2", null, "Neue Falle gefunden"),
              el("p", null, el("b", null, a.name), " möchte sich mit der App verbinden."),
              el("p", null, "Sag nur Ja, wenn ihr gerade eine Falle einrichtet."),
              el("div", "knoepfe", ja, nein),
              el("p", "klein", `Kennung: ${a.id}`));
  }));
}

// Im Internet dürfen sich neue Fallen nur kurz nach diesem Tipp melden, sonst könnte das jeder. Im WLAN immer.
function neueFalleZeichnen() {
  const k = zustand.kopplung, rest = k.rest_s - (jetzt() - zustand.jetzt);
  $("#technik-neu").hidden = !k.noetig;
  $("#keine-falle-text").hidden = k.noetig;
  for (const feld of document.querySelectorAll(".neue-falle")) {
    feld.hidden = !k.noetig;
    neuBauen(feld, [k.noetig, rest > 0], () => {
      if (rest > 0) {
        return [el("p", null, el("b", null, "Die App wartet jetzt auf die neue Falle. "),
                   "Lege einen geladenen Akku in die Falle. Nach etwa einer Minute erscheint sie unter „Falle“.")];
      }
      const knopf = el("button", "gross", "Neue Falle hinzufügen");
      knopf.addEventListener("click", () => {
        api("/api/kopplung-oeffnen", {}).then(() => melden("Lege jetzt den Akku in die neue Falle.")).catch(fehlerZeigen);
      });
      return [el("p", null, "Tippe zuerst hier. Lege danach einen geladenen Akku in die neue Falle."), knopf];
    });
  }
}

const LAGE_KURZ = {
  fang: "Falle ist zu!", update: "wird aktualisiert", getrennt: "keine Verbindung", bereit: "bereit",
  startet: "gleich bereit", aus: "nicht bereit", unbekannt: "verbunden",
};

function waehlen(id) {
  gewaehlt = id;
  einstellung.merken("falle", id);
  zeichnen();
  bildSchleife();
}

function wahlZeichnen(f) {
  const alle = zustand.fallen;
  $("#wahl").hidden = alle.length < 2;
  if (alle.length < 2) return;
  neuBauen($("#wahl"), [f.id, alle.map((x) => [x.id, x.name, x.lage])], () => alle.map((x) => {
    const b = el("button", x.lage, x.name, el("small", null, LAGE_KURZ[x.lage]));
    b.setAttribute("aria-pressed", String(x.id === f.id));
    b.addEventListener("click", () => waehlen(x.id));
    return b;
  }));
}

// Lage der Falle: Zeichen, Überschrift, ein bis zwei Sätze
function lageText(f) {
  const s = f.status;
  if (gestoert && Date.now() - gestoert > 5000) {
    return ["getrennt", "getrennt", "Dein Handy ist nicht verbunden",
            "Prüfe WLAN oder Internet an deinem Handy. Was du hier siehst, kann veraltet sein."];
  }
  switch (f.lage) {
    case "fang":
      return ["fang", "achtung", "Die Falle ist zu!",
              `Seit ${tagText(f.fang.zeit) === "heute" ? uhrText(f.fang.zeit) : wannText(f.fang.zeit)} (${vorText(jetzt() - f.fang.zeit)}). Wahrscheinlich sitzt eine Katze darin.`];
    case "update":
      return ["update", "warten", "Falle wird aktualisiert",
              "Das dauert ein paar Minuten. So lange fängt sie nichts. Lass den Akku in der Falle."];
    case "getrennt": {
      const weg = f.zuletzt_s == null ? null : f.zuletzt_s + jetzt() - zustand.jetzt;
      if (weg == null) return ["getrennt", "getrennt", "Keine Verbindung zur Falle", "Sie hat sich noch nicht gemeldet."];
      return ["getrennt", "getrennt", "Keine Verbindung zur Falle",
              `Zuletzt gemeldet: ${wannText(jetzt() - weg)}. ` + (weg < 300 ? "Warte kurz, oft meldet sie sich von selbst wieder."
                : "Bitte fahr hin und sieh nach. Es kann eine Katze darin sitzen.")];
    }
    case "bereit":
      return ["bereit", "haken", "Falle ist bereit",
              s.betrieb === "funk" ? "Die Tür ist offen. Du schließt sie mit der Fernbedienung, wenn eine Katze drin ist."
                : "Die Tür ist offen. Sie geht von selbst zu, wenn eine Katze am Futter ist."];
    case "startet":
      return ["startet", "warten", "Falle ist gleich bereit", "Geh jetzt ein Stück weg. In etwa einer Minute ist sie eingeschaltet."];
    case "aus":
      return ["aus", "aus", "Falle ist nicht bereit",
              s.hinweis ? `Sie fängt gerade keine Katze. Grund: ${s.hinweis}.`
                : s.tuer === "zu" ? "Die Tür ist zu. Öffne sie und drücke dann den Knopf an der Falle."
                  : "Sie fängt gerade keine Katze. Drücke zum Einschalten den Knopf an der Falle."];
    default:
      return ["unbekannt", "funk", "Falle ist verbunden",
              "Testversion: Sie meldet noch nicht, ob die Tür offen ist und ob sie fängt."];
  }
}

function falleZeichnen(f) {
  $("#falle-name").hidden = zustand.fallen.length > 1;   // steht sonst schon in der Auswahl
  setzen($("#falle-name"), f.name);

  const [klasse, bildchen, titel, text] = lageText(f);
  $("#lage").className = `lage ${klasse}`;
  $("#lage-zeichen").setAttribute("href", `#z-${bildchen}`);
  setzen($("#lage-titel"), titel);
  setzen($("#lage-text"), text);
  const hilfe = { aus: ["So stellst du die Falle auf", "hilfe-aufstellen"],
                  getrennt: ["Was kann ich tun?", "hilfe-verbindung"] }[!gestoert && klasse];
  $("#lage-hilfe").hidden = !hilfe;
  if (hilfe) {
    setzen($("#lage-hilfe"), hilfe[0]);
    $("#lage-hilfe").onclick = () => hilfeOeffnen(hilfe[1]);
  }

  fangZeichnen(f);
  bildZeichnen(f);
  erkanntZeichnen(f);
  zustandZeichnen(f);
}

function fangZeichnen(f) {
  $("#fang").hidden = f.lage !== "fang";
  if (f.lage !== "fang") return;
  $("#fang-getrennt").hidden = f.online;
  $("#fang-live").hidden = !f.online;
  neuBauen($("#fang-chips"), [f.fang.chips, f.fang.text], () => {
    const teile = f.fang.chips.map((c) => katzenReihe(c, "Chip gelesen"));
    if (!f.fang.chips.length) {
      teile.push(el("p", null, el("b", null, "Noch kein Chip gelesen."),
                    " Die Katze kann trotzdem einen haben. Lass das beim Tierarzt prüfen."));
    } else if (f.fang.chips.some((c) => !c.name)) {
      teile.push(el("p", null, "Eine Katze mit Chip gehört vermutlich jemandem. Tippe auf die Katze, dann kannst du die Nummer kopieren."));
    }
    if (meldungText(f.fang.text)) teile.push(el("p", "klein", `Meldung der Falle: ${f.fang.text}`));
    return teile;
  });
}

// „Tür zu“ sagt die App schon selbst, alles andere (z. B. „Test“) ist wichtig
function meldungText(text) { return text === "Tür zu" || text === "fang" ? "" : text; }

$("#fang-live").addEventListener("click", () => {
  if (!dieFalle().live.aktiv) bildAnfordern("live");
  $("#blick").scrollIntoView({ behavior: "smooth", block: "start" });
});

$("#fang-ende").addEventListener("click", async () => {
  const f = dieFalle();
  if (!await fragen({ titel: "Ist die Falle wirklich leer?", text: "Die Warnung verschwindet dann bei allen.",
                      ja: "Ja, sie ist leer", nein: "Nein, noch nicht" })) return;
  api("/api/fang-ende", { falle: f.id }).then(() => melden("Danke! Die Warnung ist weg.")).catch(fehlerZeigen);
});

// ---- Bild, Livebild und Tür

function bildZeichnen(f) {
  const alter = f.bild.zeit ? jetzt() - f.bild.zeit : null;
  const live = f.live.aktiv && f.live.rest_s - (jetzt() - zustand.jetzt) > 0;
  const liveBild = live && f.bild.art === "live" && alter < 10;
  if (warteBild && (warteBild.falle !== f.id || f.bild.nr > warteBild.nr || !f.online)) warteBild = null;
  const befehl = warteBild?.befehl && f.befehle.find((b) => b.nr === warteBild.befehl);
  if (befehl && befehl.zustand === "erledigt" && befehl.ergebnis !== "ok") {
    warteBild = null;
    antwort = { falle: f.id, schlecht: true, um: Date.now(),
                text: "Die Kamera in der Falle geht gerade nicht. Versuche es in einer Minute noch einmal." };
  }
  if (warteBild && Date.now() - warteBild.um > ANTWORT_S * 1000) {
    warteBild = null;
    antwort = { falle: f.id, schlecht: true, um: Date.now(),
                text: "Die Kamera antwortet nicht. Versuche es in einer Minute noch einmal." };
  }

  const da = bild.falle === f.id && bild.url;
  $("#bild").hidden = !da;
  $("#bild").classList.toggle("alt", Boolean(da) && !liveBild && alter > 600);
  $("#bild-live").hidden = !liveBild;
  const leer = $("#bild-leer");
  setzen(leer, warteBild ? (warteBild.art === "live" ? "Kamera startet …" : "Foto wird gemacht …")
    : live && !liveBild ? "Warte auf das nächste Bild …" : da ? "" : f.bild.nr ? "Bild wird geladen …" : "Noch kein Bild");
  leer.hidden = !leer.textContent;
  $("#bildrahmen").hidden = !da && !warteBild && !live && !f.bild.nr;   // keine leere schwarze Fläche
  leer.classList.toggle("ueber-bild", Boolean(da));
  setzen($("#bild-text"), liveBild ? "So sieht es gerade in der Falle aus. Das Bild ruckelt, das ist normal."
    : f.bild.zeit ? `Bild von ${wannText(f.bild.zeit)} (${vorText(alter)})`
      : warteBild ? "Das dauert ein paar Sekunden."
        : !f.online ? "Ein neues Bild gibt es erst, wenn die Falle wieder verbunden ist." : "Tippe auf „Live ansehen“, um in die Falle zu schauen.");

  const technik = $("#bild-technik");
  technik.hidden = einstellung.lesen("messwerte", "nein") !== "ja" || !f.bild.nr;
  if (!technik.hidden) {
    const zahl = (x) => x.toLocaleString("de-DE", { maximumFractionDigits: 1 });
    setzen(technik, `Bild ${f.bild.nr}, ${zahl(f.bild.kb)} kB`
      + (f.live.aktiv ? `, ${zahl(f.live.fps)} Bilder/s, ${zahl(f.live.kbs)} kB/s, noch ${f.live.rest_s} s` : ""));
  }

  const geht = f.online && f.lage !== "update" && !gestoert;
  setzen($("#live"), live ? "Beenden" : "Live ansehen");
  $("#live").classList.toggle("zweit", live);
  $("#live").disabled = !live && (!geht || Boolean(warteBild));
  $("#foto").hidden = live;
  $("#foto").disabled = !geht || Boolean(warteBild);

  // Die Tür lässt sich nur schließen, solange man die Falle live sieht
  const offen = f.lage !== "fang" && f.lage !== "aus" && f.lage !== "update" && f.status.tuer !== "zu" && geht;
  $("#tuer").hidden = !offen;
  $("#tuer-zu").hidden = !liveBild;
  $("#tuer-zu").disabled = Boolean(antwort?.nr);
  setzen($("#tuer-hinweis"), liveBild ? "Nur schließen, wenn du die Katze ganz in der Falle siehst."
    : "Du willst die Tür von hier aus schließen? Tippe zuerst auf „Live ansehen“.");

  antwortZeichnen(f);
}

function bildAnfordern(art) {
  const f = dieFalle();
  antwort = null;
  const warte = warteBild = { falle: f.id, art, nr: f.bild.nr, um: Date.now(), befehl: null };
  zeichnen();
  // Über das Handynetz ruckelt das große Bild stark (gemessen 0,6 statt 1,5 Bilder/s), ein Foto darf groß sein
  const groesse = art === "live" && f.status.netz === "LTE" ? "qvga" : einstellung.lesen("groesse", "vga");
  api("/api/befehl", { falle: f.id, befehl: art, groesse, dauer: LIVE_DAUER_S })
    .then((r) => { warte.befehl = r.nr; zeichnen(); })
    .catch((e) => { warteBild = null; zeichnen(); fehlerZeigen(e); });
}

$("#live").addEventListener("click", () => {
  const f = dieFalle();
  if (!f.live.aktiv) { bildAnfordern("live"); return; }
  warteBild = null;
  api("/api/befehl", { falle: f.id, befehl: "stopp" }).catch(fehlerZeigen);
});
$("#foto").addEventListener("click", () => bildAnfordern("foto"));

$("#tuer-zu").addEventListener("click", async () => {
  const f = dieFalle();
  const test = f.lage === "unbekannt" ? "\n\nTestversion: Die Tür bewegt sich noch nicht. Die Falle meldet nur, dass der Befehl ankam." : "";
  if (!await fragen({ titel: "Tür jetzt schließen?", gefahr: true, ja: "Ja, Tür schließen",
                      text: `Siehst du die Katze ganz in der Falle? Steht etwas in der Tür, bleibt sie offen.${test}` })) return;
  try {
    const { nr } = await api("/api/befehl", { falle: f.id, befehl: "ausloesen" });
    antwort = { falle: f.id, nr, um: Date.now(), text: "Die Falle bekommt gerade den Befehl …" };
  } catch (e) { fehlerZeigen(e); }
  zeichnen();
});

const TUER_ANTWORT = {
  ok: ["Die Tür ist zu."],
  belegt: ["Die Tür ist offen geblieben, weil etwas in der Tür steht. Warte kurz und versuche es noch einmal.", true],
  simuliert: ["Test erfolgreich: Der Befehl kam an. Die Tür bewegt sich in der Testversion noch nicht."],
  verfallen: ["Die Falle war nicht erreichbar. Die Tür ist offen geblieben.", true],
};

function antwortZeichnen(f) {
  if (antwort?.nr && antwort.falle === f.id) {
    const b = f.befehle.find((x) => x.nr === antwort.nr);
    if (b?.zustand === "erledigt") {
      const [text, schlecht] = TUER_ANTWORT[b.ergebnis] || [`Die Tür wurde nicht geschlossen: ${b.text || b.ergebnis}.`, true];
      antwort = { falle: f.id, text, schlecht, um: Date.now() };
    } else if (Date.now() - antwort.um > ANTWORT_S * 1000) {
      antwort = { falle: f.id, schlecht: true, um: Date.now(),
                  text: "Die Falle hat nicht geantwortet. Sieh im Bild nach, ob die Tür zu ist." };
    }
  }
  if (antwort && !antwort.nr && Date.now() - antwort.um > 60000) antwort = null;
  const e = $("#antwort");
  e.hidden = antwort?.falle !== f.id;
  if (e.hidden) return;
  setzen(e, antwort.text);
  e.classList.toggle("schlecht", Boolean(antwort.schlecht));
}

// Bilder holen, solange die Falle auf dem Bildschirm ist. Schaut niemand zu, beendet der Server das Livebild nach 30 s.
async function bildSchleife() {
  if (bild.laeuft) return;
  bild.laeuft = true;
  while (angemeldet && zustand && seite() === "falle" && !document.hidden) {
    const f = dieFalle();
    if (!f) break;
    if (bild.falle !== f.id) {
      if (bild.url) URL.revokeObjectURL(bild.url);
      Object.assign(bild, { falle: f.id, nr: 0, url: null });
    }
    const nr = bild.nr;
    try {
      const r = await fetch(`/api/bild?falle=${encodeURIComponent(f.id)}&nach=${nr}`,
                            { credentials: "same-origin", cache: "no-store" });
      if (r.status === 401) { loginZeigen(); break; }
      if (r.status === 200) {
        const daten = await r.blob();
        if (bild.falle !== dieFalle()?.id) continue;   // inzwischen eine andere Falle gewählt
        const alt = bild.url;
        bild.nr = parseInt(r.headers.get("X-Bild-Nr"), 10) || nr + 1;
        bild.url = URL.createObjectURL(daten);
        $("#bild").src = bild.url;
        if (alt) setTimeout(() => URL.revokeObjectURL(alt), 2000);
        zeichnen();
      } else if (r.status !== 204) {
        await pause(2000);
      }
    } catch (e) {
      await pause(2000);
    }
  }
  bild.laeuft = false;
}

// ---- Katzen

function katzenName(k) {
  return k.name || (k.nummer.startsWith("999") ? "Testchip" : "Katze ohne Namen");
}

function katzenReihe(k, zusatz, anhang = "") {
  const b = el("button", "reihe", zeichen("katze"),
               el("span", null, el("b", null, katzenName(k) + anhang), el("small", null, zusatz), el("small", null, chipNummer(k.nummer))),
               el("span", "pfeil", "›"));
  b.type = "button";
  b.addEventListener("click", () => katzeOeffnen(k));
  return b;
}

function erkanntZeichnen(f) {
  const c = f.chips[0];
  $("#erkannt").hidden = !c || f.lage === "fang";   // beim Fang steht der Chip oben
  if (!c) return;
  const wann = gross(vorText(c.alter_s + jetzt() - zustand.jetzt) === "gerade eben" ? "gerade eben" : wannText(c.zeit));
  neuBauen($("#erkannt-katze"), [c.nummer, c.name, wann], () => [katzenReihe(c, wann)]);
}

function katzenZeichnen() {
  if (!buch) return;
  neuBauen($("#katzen"), [buch.buch, zustand.fallen.length, tagText(jetzt())], () => {
    if (!buch.katzen.length) {
      return [el("p", "karte", "Noch keine. Sobald die Falle einen Chip liest, erscheint die Katze hier.")];
    }
    return buch.katzen.map((k) => katzenReihe(k, k.zuletzt
      ? `${gross(wannText(k.zuletzt))}${zustand.fallen.length > 1 ? `, ${k.ort}` : ""}` : "Schon länger nicht da gewesen"));
  });
}

// Die ersten drei Ziffern der Chipnummer: Land (ISO 3166) oder Hersteller (900–998, sagt Laien nichts)
const CHIP_LAND = {
  "040": "Österreich", "056": "Belgien", 100: "Bulgarien", 191: "Kroatien", 203: "Tschechien", 208: "Dänemark",
  250: "Frankreich", 276: "Deutschland", 300: "Griechenland", 348: "Ungarn", 380: "Italien", 442: "Luxemburg",
  528: "den Niederlanden", 616: "Polen", 620: "Portugal", 642: "Rumänien", 703: "der Slowakei", 705: "Slowenien",
  724: "Spanien", 756: "der Schweiz", 792: "der Türkei", 826: "Großbritannien",
};

let offeneKatze = null;
function katzeOeffnen(k) {
  offeneKatze = k;
  const code = k.nummer.slice(0, 3), test = code === "999";
  $("#katze-titel").textContent = katzenName(k);
  $("#katze-nummer").replaceChildren(chipNummer(k.nummer));
  $("#katze-herkunft").textContent = test ? "Das ist ein Testchip, keine echte Katze."
    : CHIP_LAND[code] ? `Der Chip kommt aus ${CHIP_LAND[code]}.` : "";
  $("#katze-herkunft").hidden = !$("#katze-herkunft").textContent;
  $("#katze-register").hidden = test;
  $("#katze-kopieren").textContent = "Nummer kopieren";
  $("#katze-name").value = k.name;
  $("#katze").showModal();
  $("#katze-zu").focus();   // sonst springt gleich die Tastatur auf
}

$("#katze-zu").addEventListener("click", () => $("#katze").close());
$("#katze-kopieren").addEventListener("click", async () => {
  $("#katze-kopieren").textContent = await kopieren(offeneKatze.nummer) ? "Kopiert ✓" : "Bitte die Nummer oben antippen und kopieren";
});
$("#katze-form").addEventListener("submit", (ev) => {
  ev.preventDefault();
  const name = $("#katze-name").value.trim();
  $("#katze").close();
  if (name === offeneKatze.name) return;
  api("/api/katze", { nummer: offeneKatze.nummer, name })
    .then(() => melden(name ? `„${name}“ ist gespeichert.` : "Der Name ist gelöscht."))
    .catch(fehlerZeigen);
});

// ---- Verlauf

function verlaufZeichnen() {
  if (!buch) return;
  const mehrere = zustand.fallen.length > 1;
  neuBauen($("#verlauf"), [buch.buch, mehrere, tagText(jetzt())], () => {
    if (!buch.verlauf.length) return [el("p", "karte", "Noch nichts passiert.")];
    const teile = [];
    let tag = "";
    for (const v of buch.verlauf) {
      const t = tagText(v.zeit);
      if (t !== tag) teile.push(el("h2", "tag", gross(tag = t)));
      const ort = mehrere ? `, ${v.ort}` : "";
      if (v.art === "chip") {
        teile.push(katzenReihe(v, `${vonBisText(v.zeit, v.bis)}${ort}${v.test ? " (Test)" : ""}`, " war da"));
      } else {
        const ende = !v.ende ? "noch nicht geleert" : `leer seit ${tagText(v.ende) === t ? "" : `${tagText(v.ende)}, `}${uhrText(v.ende)}`;
        teile.push(el("div", "reihe fang", zeichen("falle"),
                      el("span", null, el("b", null, "Die Falle ging zu"), el("small", null, `${uhrText(v.zeit)}${ort}, ${ende}`),
                         meldungText(v.text) ? el("small", null, v.text) : null)));
      }
    }
    return teile;
  });
}

// ---- Zustand der Falle in Worten

function akkuText(prozent) {
  const wort = prozent > 60 ? "gut" : prozent > 25 ? "reicht noch" : prozent > 10 ? "bald wechseln" : "jetzt wechseln";
  return `${wort} (${prozent}\u00a0%)`;
}

function empfangText(s) {
  const dbm = Number(s.rssi);
  if (!dbm) return "";
  const [gut, mittel] = s.netz === "LTE" ? [-83, -93] : [-67, -77];
  return dbm >= gut ? "gut" : dbm >= mittel ? "mittel" : "schwach";
}

function zustandZeichnen(f) {
  const s = f.status, akku = s.akku === undefined || s.akku === "" ? NaN : Number(s.akku);
  const warnung = $("#akku-warnung");
  warnung.hidden = !(akku <= 25) || !f.online;
  if (!warnung.hidden) {
    setzen(warnung, akku > 10 ? "Der Akku ist bald leer. Bring beim nächsten Besuch einen geladenen mit."
      : "Der Akku ist fast leer. Tausche ihn möglichst gleich, sonst fängt und meldet die Falle nichts mehr.");
  }
  const werte = [];
  if (f.online) {
    if (!Number.isNaN(akku)) werte.push(["Akku", akkuText(akku)]);
    if (s.tuer) werte.push(["Tür", s.tuer === "zu" ? "zu" : "offen"]);
    if (s.betrieb) werte.push(["Schalter", s.betrieb === "funk" ? "FUNK (Fernbedienung)" : "AUTO (von selbst)"]);
    if (empfangText(s)) werte.push(["Empfang", empfangText(s)]);
  }
  $("#zustand").hidden = !werte.length;
  neuBauen($("#zustand-liste"), werte, () => werte.map(([k, w]) => el("div", null, el("dt", null, k), el("dd", null, w))));
}

// ---- Start

document.addEventListener("visibilitychange", () => {
  if (document.hidden || !angemeldet) return;
  weckruf = true;     // im Hintergrund eingeschlafen: sofort neu fragen statt auf die alte Antwort zu warten
  abfrage?.abort();
  bildSchleife();
});

setInterval(zeichnen, 1000);   // Zeiten weiterzählen, ohne den Server zu fragen

api("/api/zustand?version=-1").then(appZeigen).catch((e) => (e instanceof Abgemeldet ? loginZeigen() : appZeigen()));
