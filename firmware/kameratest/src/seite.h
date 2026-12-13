#pragma once

// Bedienseite des Kameratests, ausgeliefert unter "/". Der Livestream kommt von Port 81,
// damit Status und Schalter auf Port 80 nicht hinter dem Stream warten.
static const char SEITE[] = R"HTML(<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChipRead Kameratest</title>
<style>
body{font:15px -apple-system,system-ui,sans-serif;margin:0;padding:10px;background:#111;color:#ddd}
h1{font-size:18px;margin:0 0 8px}
#bild{display:block;width:100%;max-width:640px;min-height:120px;background:#000}
#hinweis{white-space:pre-wrap;color:#fc6;margin:6px 0}
fieldset{border:1px solid #444;margin:8px 0;padding:4px 8px}
label{display:inline-block;margin:4px 14px 4px 0}
button,select{font-size:15px;margin:4px 6px 4px 0;padding:6px 10px}
a{color:#8cf;margin-right:14px}
table{border-collapse:collapse;margin-top:8px}
td{padding:2px 12px 2px 0;vertical-align:top}
.ok{color:#6c6}.wa{color:#fc6}.fe{color:#f66}
</style></head><body>
<h1>ChipRead Kameratest</h1>
<img id="bild" alt="">
<div id="hinweis"></div>
<fieldset><legend>Sensor, wirkt sofort</legend>
<label><input type="checkbox" id="testbild"> Testbild</label>
<label><input type="checkbox" id="spiegeln"> Spiegeln</label>
<label><input type="checkbox" id="kopf"> Kopfüber</label>
<label><input type="checkbox" id="awb"> Weißabgleich auto</label>
<label><input type="checkbox" id="agc"> Verstärkung auto</label>
<label><input type="checkbox" id="aec"> Belichtung auto</label>
<label><input type="checkbox" id="tauschen"> Bytes tauschen</label>
</fieldset>
<fieldset><legend>Kamera neu starten mit</legend>
<select id="format"><option value="0">Farbe (RGB565)</option><option value="1">Graustufen</option><option value="2">YUV422</option></select>
<select id="groesse"><option value="0">640 × 480</option><option value="1">320 × 240</option><option value="2">160 × 120</option></select>
<select id="xclk"><option value="10">XCLK 10 MHz</option><option value="20">XCLK 20 MHz</option></select>
<select id="pclk"><option value="1250">Pixeltakt 1,25 MHz</option><option value="2500">Pixeltakt 2,5 MHz</option><option value="5000">Pixeltakt 5 MHz</option><option value="10000">Pixeltakt 10 MHz (nur XCLK 20)</option></select>
<button id="uebernehmen">Übernehmen</button>
</fieldset>
<a href="/bild.jpg" target="_blank">Standbild JPEG</a><a href="/bild.bmp" target="_blank">Standbild BMP</a>
<button id="leitungen">Leitungen prüfen</button><button id="neustart">Board neu starten</button>
<table id="status"></table>
<script>
const $=i=>document.getElementById(i);
const SCHALTER=['testbild','spiegeln','kopf','awb','agc','aec','tauschen'];
const WAHL=['format','groesse','xclk','pclk'];
const zahl=(x,n)=>x.toLocaleString('de-DE',{minimumFractionDigits:n,maximumFractionDigits:n});
let geladen=false;
function stream(){$('bild').src='http://'+location.hostname+':81/stream?t='+Date.now();}
$('bild').onerror=()=>setTimeout(stream,3000);
function holen(pfad){return fetch(pfad).then(r=>r.json()).then(zeigen).catch(()=>{$('hinweis').textContent='Keine Verbindung zum Board.';});}
SCHALTER.forEach(n=>$(n).onchange=e=>holen('/regler?name='+n+'&wert='+(e.target.checked?1:0)));
$('uebernehmen').onclick=()=>{$('hinweis').textContent='Kamera startet neu …';
 holen('/einstellen?'+WAHL.map(n=>n+'='+$(n).value).join('&')).then(stream);};
$('leitungen').onclick=()=>{$('hinweis').textContent='Leitungstest läuft …';holen('/leitungen');};
$('neustart').onclick=()=>{fetch('/neustart').catch(()=>{});$('hinweis').textContent='Board startet neu …';setTimeout(()=>location.reload(),8000);};
function z(k,v,c){return '<tr><td>'+k+'</td><td'+(c?' class="'+c+'"':'')+'>'+v+'</td></tr>';}
function zeigen(s){
 let h=z('Board',s.board)+z('WLAN',s.wlan+', '+s.clients+' verbunden');
 h+=z('Kamera',s.kamera_ok?s.sensor:'nicht bereit ('+s.fehler+')',s.kamera_ok?'ok':'fe');
 if(s.kamera_ok){
  h+=z('Einstellung',s.aufloesung+', '+s.format_text+', XCLK '+s.xclk+' MHz, Pixeltakt '+s.pclk_text);
  h+=z('Bilder',s.abgerufen+' abgerufen, '+zahl(s.bilder_s,1)+' pro s, ohne Bild '+s.ohne_bild+', falsche Länge '+s.falsche_laenge,(s.ohne_bild||s.falsche_laenge)?'wa':'');}
 h+=z('Pull-ups SIOD / SIOC',(s.pullup_siod?'ja':'nein')+' / '+(s.pullup_sioc?'ja':'nein'),s.pullup_siod&&s.pullup_sioc?'ok':'wa');
 if(s.sccb)h+=z('SCCB-Suche',s.sccb);
h+=z('SCCB-Zugriffe',s.sccb_vorlaeufe+' Vorläufe, '+s.sccb_wiederholt+' wiederholt, '+s.sccb_gescheitert+' gescheitert',s.sccb_gescheitert?'wa':'ok');
if(s.sccb_fehler)h+=z('SCCB zuletzt gescheitert',s.sccb_fehler,'wa');
 if(s.lt.gelaufen){
  h+=z('Leitungstest',(s.lt.testbild?'mit':'ohne')+' Testbild: VSYNC '+zahl(s.lt.vsync_hz,1)+' Hz, HREF '+zahl(s.lt.href_hz,0)+' Hz');
  s.lt.leitungen.forEach(l=>h+=z('&nbsp;&nbsp;'+l[0]+' (GPIO '+l[1]+')',l[2],l[2]=='wechselt'?'ok':'fe'));}
 h+=z('Speicher','PSRAM '+s.psram_frei_kb+' von '+s.psram_kb+' kB frei, Heap '+s.heap_frei_kb+' kB frei');
 $('status').innerHTML=h;
 $('hinweis').textContent=s.hinweis;
 SCHALTER.forEach(n=>$(n).checked=s[n]);
 if(!geladen){WAHL.forEach(n=>$(n).value=String(s[n]));geladen=true;}
}
holen('/status');stream();setInterval(()=>holen('/status'),2000);
</script></body></html>)HTML";
