/**
 * 134,2 kHz Long-Range Fallen-Steuerung & Tier-Chip-Reader (Rev 2.0)
 * Hardware: EM4095 (SOIC-16, 5V Bridge) + ESP32-S3-WROOM-1
 *           + 11,4A Dual-MOSFET Elektromagnet-Endstufe (J5/J6/JP1)
 *           + Schaltbarer 8-Pin JST-XH Kabel-Kamera-Port (J7)
 *           + 4G-LTE-HAT UART-Schnittstelle (J4 fuer Waveshare SIM7600G-H)
 *           + Bestueckte 8-Pin 2,54mm GPIO-Erweiterungs-Stiftleiste (J8: GND, 3V3, IO2, IO38..42)
 *
 * Ablauf bei erkanntem Tier-Chip (ISO 11784 / 11785 FDX-B, CRC-16 geprueft):
 *   1. Chip wird im ungestoerten 134,2-kHz-Feld vollstaendig ausgelesen & verifiziert
 *   2. EM4095 134,2-kHz-Feld wird abgeschaltet (SHD = HIGH), damit Magnet & Spule
 *      sich nicht gegenseitig stoeren
 *   3. Elektromagnet an J5 wird fuer MAGNET_PULSE_MS (z. B. 450 ms) angesteuert -> Falle loest aus
 *   4. Kabel-/Restlichtkamera an J7 wird per High-Side-Switch (+5V_CAM) eingeschaltet & getriggert
 *   5. 15-stellige Chip-ID + Status wird ueber USB-C (Serial) UND 4G-UART (Serial0 an J4) gesendet
 */

#include <Arduino.h>
#include <Wire.h>

// ---------------------------------------------------------------------------
// Fallen-Konfiguration (einfach anpassbar)
// ---------------------------------------------------------------------------
static constexpr uint32_t MAGNET_PULSE_MS  = 450;    // Impulsdauer fuer den Elektromagneten (ms)
static constexpr uint32_t TRAP_COOLDOWN_MS = 15000;  // Sperrzeit nach Ausloesung (Schutz vor Ueberhitzung)
static constexpr uint32_t CAM_ON_TIME_MS   = 10000;  // Wie lange +5V_CAM nach Ausloesung aktiv bleibt (ms)

// Optionaler Chip-Filter:
// 0 = Bei JEDEM gueltigen Tier-Chip ausloesen
// 1 = NUR bei Chips aus WHITELIST ausloesen (z. B. gezielt gesuchtes Tier)
// 2 = Eigene Haustiere in BLACKLIST ignorieren, bei allen anderen ausloesen
#define TRAP_FILTER_MODE 0

static const char *CHIP_LIST[] = {
  "276098100000001",
  "276098100000002"
};
static constexpr size_t CHIP_LIST_COUNT = sizeof(CHIP_LIST) / sizeof(CHIP_LIST[0]);

// ---------------------------------------------------------------------------
// Pin-Belegung exakt passend zum KiCad-Schaltplan Rev 2.0
// ---------------------------------------------------------------------------
static constexpr int PIN_RFID_SHD    = 4;   // U5 -> EM4095 SHD (LOW = HF-Feld EIN, HIGH = HF-Feld AUS/Sleep)
static constexpr int PIN_RFID_MOD    = 5;   // U6 -> EM4095 MOD (LOW = Lesen, HIGH = OOK-Modulation)
static constexpr int PIN_RFID_CLK    = 6;   // R16/R17 <- EM4095 RDY/CLK (Live-Resonanzfrequenz ~134,2 kHz)
static constexpr int PIN_RFID_DEMOD  = 7;   // R18/R19 <- EM4095 DEMOD_OUT (FDX-B Datenstrom)

static constexpr int PIN_I2C_SDA     = 8;   // J3 Pin 4 OLED SDA
static constexpr int PIN_I2C_SCL     = 9;   // J3 Pin 3 OLED SCL
static constexpr int PIN_BUZZER      = 10;  // Q1 Magnet-Buzzer (optional fuer lautlosen Fallenbetrieb abschaltbar!)
static constexpr int PIN_LED_RF      = 15;  // D3 Status-LED "RF"
static constexpr int PIN_LED_TAG     = 16;  // D4 Status-LED "TAG"

// 4G-Modem (Waveshare SIM7600G-H an J4)
static constexpr int PIN_4G_TXD0     = 43;  // J4 Pin 4 (TX -> HAT RXD)
static constexpr int PIN_4G_RXD0     = 44;  // J4 Pin 5 (RX <- HAT TXD)
static constexpr int PIN_4G_PWRKEY   = 17;  // J4 Pin 6 (IO17 -> HAT PWRKEY)

// Elektromagnet-Endstufe (Q2 || Q3 AO3400A an J5 + LED D6)
static constexpr int PIN_MAGNET_TRIG = 21;  // HIGH = Magnet zieht an, LOW = Aus (10k Hardware-Pulldown!)

// Kabel-/Restlichtkamera-Port (J7 JST-XH 8-Pin)
static constexpr int PIN_CAM_PWR_EN  = 18;  // Q5/Q4 High-Side Switch: HIGH = +5V_CAM an J7 Pin 1 EIN
static constexpr int PIN_CAM_MOSI    = 11;  // J7 Pin 6 (SPI MOSI / SDA2)
static constexpr int PIN_CAM_SCK     = 12;  // J7 Pin 4 (SPI SCK  / TX2)
static constexpr int PIN_CAM_MISO    = 13;  // J7 Pin 5 (SPI MISO / RX2)
static constexpr int PIN_CAM_CS      = 14;  // J7 Pin 7 (SPI CS   / SCL2)
static constexpr int PIN_CAM_TRIG    = 1;   // J7 Pin 8 (Kamera-Ausloeser / Lichtschranken-Eingang)

// Freie 8-Pin GPIO-Stiftleiste J8 (Pin 1 = GND, Pin 2 = +3.3V, Pin 3..8 = freie GPIOs)
static constexpr int PIN_EXP_IO2     = 2;   // J8 Pin 3 (auch ADC1_CH1 z. B. fuer Akku-Spannungsmessung)
static constexpr int PIN_EXP_IO38    = 38;  // J8 Pin 4 (z. B. Fallentuer-Endschalter / Reedkontakt)
static constexpr int PIN_EXP_IO39    = 39;  // J8 Pin 5
static constexpr int PIN_EXP_IO40    = 40;  // J8 Pin 6
static constexpr int PIN_EXP_IO41    = 41;  // J8 Pin 7
static constexpr int PIN_EXP_IO42    = 42;  // J8 Pin 8

static constexpr bool SILENT_TRAP_MODE = false;  // Auf true setzen, wenn der Buzzer das Tier nicht erschrecken soll!

// ---------------------------------------------------------------------------
// FDX-B Timing-Konstanten & Ringpuffer
// ---------------------------------------------------------------------------
static constexpr uint32_t HALF_BIT_MIN_US = 70;
static constexpr uint32_t HALF_BIT_MAX_US = 175;
static constexpr uint32_t FULL_BIT_MIN_US = 176;
static constexpr uint32_t FULL_BIT_MAX_US = 320;

static constexpr size_t PULSE_BUF_SIZE = 512;
volatile uint16_t g_pulseBuf[PULSE_BUF_SIZE];
volatile size_t   g_pulseHead  = 0;
volatile size_t   g_pulseTail  = 0;
volatile uint32_t g_lastEdgeUs = 0;
volatile uint32_t g_clkEdges   = 0;

void IRAM_ATTR onClkRising() {
  g_clkEdges++;
}

void IRAM_ATTR onDemodEdge() {
  uint32_t now = micros();
  uint32_t dt  = now - g_lastEdgeUs;
  g_lastEdgeUs = now;
  if (dt < 55 || dt > 1000) return;
  size_t nextHead = (g_pulseHead + 1) & (PULSE_BUF_SIZE - 1);
  if (nextHead != g_pulseTail) {
    g_pulseBuf[g_pulseHead] = (uint16_t)dt;
    g_pulseHead = nextHead;
  }
}

uint16_t computeFdxbCrc16(const uint8_t data[8]) {
  uint16_t crc = 0x0000;
  for (int i = 0; i < 8; i++) {
    crc ^= data[i];
    for (int b = 0; b < 8; b++) {
      crc = (crc & 0x0001) ? ((crc >> 1) ^ 0x8408) : (crc >> 1);
    }
  }
  return crc;
}

struct AnimalTag {
  uint16_t countryCode;
  uint64_t nationalId;
  bool     animalFlag;
  bool     extraBlockFlag;
};

class FdxbDecoder {
public:
  bool feedPulseUs(uint16_t dt, AnimalTag &outTag) {
    bool isHalf = (dt >= HALF_BIT_MIN_US && dt <= HALF_BIT_MAX_US);
    bool isFull = (dt >= FULL_BIT_MIN_US && dt <= FULL_BIT_MAX_US);
    if (!isHalf && !isFull) {
      reset();
      return false;
    }
    if (isHalf) {
      if (!waitingSecondHalf_) {
        waitingSecondHalf_ = true;
        return false;
      }
      waitingSecondHalf_ = false;
      return pushBit(0, outTag);
    } else {
      if (waitingSecondHalf_) {
        waitingSecondHalf_ = false;
        if (inFrame_) {
          reset();
          return false;
        }
      }
      return pushBit(1, outTag);
    }
  }

  void reset() {
    waitingSecondHalf_ = false;
    inFrame_ = false;
    zeroRun_ = 0;
    bitCount_ = 0;
  }

private:
  bool    waitingSecondHalf_ = false;
  bool    inFrame_           = false;
  uint8_t zeroRun_           = 0;
  uint8_t frameBits_[117];
  uint8_t bitCount_          = 0;

  bool pushBit(uint8_t bit, AnimalTag &outTag) {
    if (!inFrame_) {
      if (bit == 0) {
        if (zeroRun_ < 255) zeroRun_++;
      } else {
        if (zeroRun_ >= 10) {
          inFrame_ = true;
          bitCount_ = 0;
        }
        zeroRun_ = 0;
      }
      return false;
    }
    frameBits_[bitCount_++] = bit;
    if (bitCount_ < 117) return false;
    bool ok = parseFrame(outTag);
    reset();
    return ok;
  }

  bool parseFrame(AnimalTag &outTag) {
    uint8_t bytes[10] = {0};
    for (int blk = 0; blk < 10; blk++) {
      int base = blk * 9;
      if (frameBits_[base + 8] != 1) return false;
      uint8_t val = 0;
      for (int b = 0; b < 8; b++) {
        if (frameBits_[base + b]) val |= (1u << b);
      }
      bytes[blk] = val;
    }
    uint16_t rxCrc = (uint16_t)bytes[8] | ((uint16_t)bytes[9] << 8);
    if (rxCrc != computeFdxbCrc16(bytes)) return false;

    uint64_t raw64 = 0;
    for (int i = 0; i < 8; i++) raw64 |= ((uint64_t)bytes[i] << (8 * i));
    outTag.nationalId     = raw64 & 0x3FFFFFFFFFULL;
    outTag.countryCode    = (uint16_t)((raw64 >> 38) & 0x3FF);
    outTag.extraBlockFlag = ((raw64 >> 48) & 0x1) != 0;
    outTag.animalFlag     = ((raw64 >> 63) & 0x1) != 0;
    return true;
  }
};

FdxbDecoder g_decoder;
uint32_t g_lastFreqCalcMs = 0;
uint32_t g_lastTrapMs     = 0;
bool     g_camPowerActive = false;
uint32_t g_camOnSinceMs   = 0;

bool shouldTriggerTrap(const char *idStr) {
#if TRAP_FILTER_MODE == 0
  (void)idStr;
  return true;
#elif TRAP_FILTER_MODE == 1
  for (size_t i = 0; i < CHIP_LIST_COUNT; i++) {
    if (strcmp(idStr, CHIP_LIST[i]) == 0) return true;
  }
  return false;
#elif TRAP_FILTER_MODE == 2
  for (size_t i = 0; i < CHIP_LIST_COUNT; i++) {
    if (strcmp(idStr, CHIP_LIST[i]) == 0) return false;
  }
  return true;
#endif
}

// ---------------------------------------------------------------------------
// Stoerungsfreie Fallen- & Kamera-Sequenz
// ---------------------------------------------------------------------------
void triggerTrapAndCamera(const char *chipId) {
  Serial.println(F(">>> [FALLE] Starte stoerungsfreie Ausloese-Sequenz..."));

  // 1. 134,2-kHz-HF-Feld am EM4095 definiert abschalten, BEVOR der Magnet schaltet!
  digitalWrite(PIN_RFID_SHD, HIGH);
  digitalWrite(PIN_LED_RF, LOW);
  delay(20);

  // 2. Kabel-/Restlichtkamera an J7 vorab mit +5V_CAM versorgen, damit sie hochfaehrt
  digitalWrite(PIN_CAM_PWR_EN, HIGH);
  g_camPowerActive = true;
  g_camOnSinceMs   = millis();

  // 3. Elektromagnet an J5 definiert fuer MAGNET_PULSE_MS ansteuern (LED D6 leuchtet mit)
  digitalWrite(PIN_MAGNET_TRIG, HIGH);
  delay(MAGNET_PULSE_MS);
  digitalWrite(PIN_MAGNET_TRIG, LOW);

  // 4. Kamera-Ausloese-Impuls an J7 Pin 8 (GPIO1) senden
  delay(150);
  digitalWrite(PIN_CAM_TRIG, HIGH);
  delay(100);
  digitalWrite(PIN_CAM_TRIG, LOW);

  // 5. Magnetfeld abklingen lassen & 134,2-kHz-Lesefeld wieder einschalten
  delay(150);
  g_decoder.reset();
  g_pulseTail = g_pulseHead;
  digitalWrite(PIN_RFID_SHD, LOW);
  digitalWrite(PIN_LED_RF, HIGH);
  g_lastFreqCalcMs = millis();
  g_clkEdges = 0;

  // 6. Ereignis an USB-C UND an Waveshare SIM7600G-H 4G-HAT (J4 / Serial0) melden
  Serial.printf(">>> [FALLE] AUSGELOEST fuer Chip-ID: %s\n", chipId);
  Serial0.printf("{\"event\":\"TRAP_TRIGGERED\",\"chip_id\":\"%s\"}\r\n", chipId);
}

void setup() {
  // Sicherheitshalber sofort als allererstes Magnet & Kamera AUS!
  pinMode(PIN_MAGNET_TRIG, OUTPUT);
  digitalWrite(PIN_MAGNET_TRIG, LOW);
  pinMode(PIN_CAM_PWR_EN, OUTPUT);
  digitalWrite(PIN_CAM_PWR_EN, LOW);
  pinMode(PIN_CAM_TRIG, OUTPUT);
  digitalWrite(PIN_CAM_TRIG, LOW);

  Serial.begin(115200);
  Serial0.begin(115200, SERIAL_8N1, PIN_4G_RXD0, PIN_4G_TXD0);
  delay(300);

  pinMode(PIN_RFID_SHD, OUTPUT);
  pinMode(PIN_RFID_MOD, OUTPUT);
  pinMode(PIN_RFID_CLK, INPUT);
  pinMode(PIN_RFID_DEMOD, INPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_LED_RF, OUTPUT);
  pinMode(PIN_LED_TAG, OUTPUT);

  digitalWrite(PIN_RFID_MOD, LOW);
  digitalWrite(PIN_RFID_SHD, LOW);
  digitalWrite(PIN_LED_RF, HIGH);
  digitalWrite(PIN_LED_TAG, LOW);

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);

  attachInterrupt(digitalPinToInterrupt(PIN_RFID_CLK), onClkRising, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_RFID_DEMOD), onDemodEdge, CHANGE);

  g_lastFreqCalcMs = millis();
  Serial.println(F("=============================================================="));
  Serial.println(F(" 134,2 kHz Long-Range Fallen-Reader + Magnet + Kamera (Rev 2.0)"));
  Serial.println(F("=============================================================="));
}

void loop() {
  uint32_t nowMs = millis();

  // Kamera-Strom (+5V_CAM) nach Ablauf von CAM_ON_TIME_MS automatisch wieder stromsparend abschalten
  if (g_camPowerActive && (nowMs - g_camOnSinceMs >= CAM_ON_TIME_MS)) {
    digitalWrite(PIN_CAM_PWR_EN, LOW);
    g_camPowerActive = false;
    Serial.println(F("[KAMERA] +5V_CAM wieder in Standby geschaltet."));
  }

  // Sekuendliche Live-Diagnose der Antennen-Resonanzfrequenz
  if (nowMs - g_lastFreqCalcMs >= 1000) {
    noInterrupts();
    uint32_t edges = g_clkEdges;
    g_clkEdges = 0;
    interrupts();

    float freqKhz = (edges / ((nowMs - g_lastFreqCalcMs) / 1000.0f)) / 1000.0f;
    g_lastFreqCalcMs = nowMs;
    digitalWrite(PIN_LED_RF, (freqKhz > 100.0f && freqKhz < 160.0f) ? HIGH : LOW);
    Serial.printf("[HF-Diagnose] Spulenfrequenz: %.2f kHz (Soll: 134.20 kHz)\n", freqKhz);
  }

  // FDX-B Tier-Chip dekodieren
  while (g_pulseTail != g_pulseHead) {
    uint16_t dt = g_pulseBuf[g_pulseTail];
    g_pulseTail = (g_pulseTail + 1) & (PULSE_BUF_SIZE - 1);

    AnimalTag tag;
    if (g_decoder.feedPulseUs(dt, tag)) {
      char idBuf[24];
      snprintf(idBuf, sizeof(idBuf), "%03u%012llu",
               (unsigned)tag.countryCode,
               (unsigned long long)tag.nationalId);

      digitalWrite(PIN_LED_TAG, HIGH);
      if (!SILENT_TRAP_MODE) {
        tone(PIN_BUZZER, 2730, 80);
      }
      Serial.printf("[CHIP OK] ISO-11784 ID: %s\n", idBuf);
      Serial0.printf("{\"event\":\"CHIP_READ\",\"chip_id\":\"%s\"}\r\n", idBuf);

      // Pruefen, ob Falle ausgelöst werden soll & Cooldown abgelaufen ist
      if (shouldTriggerTrap(idBuf) && (g_lastTrapMs == 0 || (millis() - g_lastTrapMs >= TRAP_COOLDOWN_MS))) {
        g_lastTrapMs = millis();
        triggerTrapAndCamera(idBuf);
      }

      delay(50);
      digitalWrite(PIN_LED_TAG, LOW);
    }
  }
}
