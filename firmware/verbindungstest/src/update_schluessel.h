#pragma once

// Öffentlicher Schlüssel für Updates über den Server, angelegt mit
//   python3 server/firmware_paket.py schluessel
// Er ist nicht geheim. Nur Pakete, die mit dem privaten Schlüssel dazu signiert sind, nimmt die Falle an.
// Leer ("") heißt: Diese Firmware nimmt keine Updates an.
#define UPDATE_SCHLUESSEL \
  "-----BEGIN PUBLIC KEY-----\n" \
  "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEqX3vhwdeRSnBLBWyHspUyqwRI2H9\n" \
  "G3o77tJO768Dry9rI3BF51lqHPY84fxqlONjQjMDwaWvdv2IKap0CHIyxg==\n" \
  "-----END PUBLIC KEY-----\n" \
  ""
