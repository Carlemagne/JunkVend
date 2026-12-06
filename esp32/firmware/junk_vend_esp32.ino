// =============================================================================
// junk_vend_esp32.ino — JunkVend ESP32 Hardware Sub-Controller Firmware
// =============================================================================
// This runs on the ESP32 NodeMCU and manages all low-level hardware:
//   - Load Cell (HX711) weight reading
//   - IR Sensor (E18-D80NK) bottle presence detection
//   - Ultrasonic Sensor (JSN-SR04T) bin fill level
//   - Servo Motor (MG996R) diverter gate control
//
// It communicates with the Raspberry Pi 5 via UART (USB Serial at 115200 baud).
// Commands from RPi → ESP32 are JSON strings.
// Events from ESP32 → RPi are JSON strings.
//
// Required Libraries (install via Arduino Library Manager):
//   - HX711 by Bogdan Necula (search "HX711 Arduino Library")
//   - ESP32Servo by Kevin Harrington
// =============================================================================

#include <Arduino.h>
#include <ArduinoJson.h>   // Install: Arduino Library Manager → "ArduinoJson"
#include "HX711.h"         // Install: Arduino Library Manager → "HX711 Arduino Library"
#include <ESP32Servo.h>    // Install: Arduino Library Manager → "ESP32Servo"

// ─────────────────────────────────────────────
// PIN DEFINITIONS
// ─────────────────────────────────────────────
#define LOADCELL_DOUT_PIN   4     // HX711 Data Out
#define LOADCELL_CLK_PIN    5     // HX711 Clock
#define IR_SENSOR_PIN       14    // E18-D80NK — LOW when object detected
#define ULTRASONIC_TRIG_PIN 25    // JSN-SR04T Trigger
#define ULTRASONIC_ECHO_PIN 26    // JSN-SR04T Echo
#define SERVO_PIN           18    // MG996R Diverter Gate Servo

// ─────────────────────────────────────────────
// HARDWARE OBJECTS
// ─────────────────────────────────────────────
HX711  scale;
Servo  diverterServo;

// ─────────────────────────────────────────────
// CALIBRATION
// Adjust CALIBRATION_FACTOR by:
//   1. Place a known weight (e.g., 100g coin roll).
//   2. Read the raw value and divide by actual weight.
// ─────────────────────────────────────────────
const float CALIBRATION_FACTOR = 420.0;   // Tune this for your specific load cell

// Servo angles for diverter gate positions
const int SERVO_NEUTRAL = 90;   // Closed / Ready
const int SERVO_ACCEPT  = 135;  // Route to storage bin (+45° from neutral)
const int SERVO_REJECT  = 45;   // Return to user   (-45° from neutral)

// ─────────────────────────────────────────────
// SETUP
// ─────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  delay(500);

  // Load Cell
  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_CLK_PIN);
  scale.set_scale(CALIBRATION_FACTOR);
  scale.tare();   // Zero the scale at startup
  Serial.println("{\"event\":\"STARTUP\",\"msg\":\"HX711 initialized and tared\"}");

  // IR Sensor
  pinMode(IR_SENSOR_PIN, INPUT);

  // Ultrasonic Sensor
  pinMode(ULTRASONIC_TRIG_PIN, OUTPUT);
  pinMode(ULTRASONIC_ECHO_PIN, INPUT);

  // Servo Motor
  diverterServo.attach(SERVO_PIN);
  diverterServo.write(SERVO_NEUTRAL);
  delay(500);

  sendEvent("READY", "ESP32 initialized. Awaiting commands from RPi.");
}

// ─────────────────────────────────────────────
// MAIN LOOP
// ─────────────────────────────────────────────
void loop() {
  // ── Check for incoming serial commands from Raspberry Pi ──
  if (Serial.available()) {
    String raw = Serial.readStringUntil('\n');
    raw.trim();
    handleCommand(raw);
  }

  // ── Periodic IR Bottle Presence Polling (every 200ms) ──
  static unsigned long lastIRCheck = 0;
  if (millis() - lastIRCheck > 200) {
    lastIRCheck = millis();
    bool bottlePresent = (digitalRead(IR_SENSOR_PIN) == LOW);
    if (bottlePresent) {
      // Only report on state change to avoid spamming RPi
      static bool lastState = false;
      if (!lastState) {
        StaticJsonDocument<128> doc;
        doc["event"] = "BOTTLE_IN_CRADLE";
        doc["present"] = true;
        serializeJson(doc, Serial);
        Serial.println();
        lastState = true;
      }
    } else {
      static bool lastState = false;
      if (lastState) {
        sendEvent("BOTTLE_REMOVED", "Cradle is empty");
        lastState = false;
      }
    }
  }

  // ── Periodic Ultrasonic Bin Level (every 5 seconds) ──
  static unsigned long lastUltraCheck = 0;
  if (millis() - lastUltraCheck > 5000) {
    lastUltraCheck = millis();
    float distance = readUltrasonicCm();
    StaticJsonDocument<128> doc;
    doc["event"]       = "BIN_LEVEL";
    doc["distance_cm"] = distance;
    serializeJson(doc, Serial);
    Serial.println();
  }
}

// ─────────────────────────────────────────────
// COMMAND HANDLER
// Receives JSON from Raspberry Pi and dispatches actions.
// ─────────────────────────────────────────────
void handleCommand(String raw) {
  StaticJsonDocument<256> doc;
  DeserializationError err = deserializeJson(doc, raw);

  if (err) {
    sendError("JSON parse error: " + String(err.c_str()));
    return;
  }

  String cmd = doc["cmd"].as<String>();

  // ── TARE_LOADCELL: Zero the scale ──
  if (cmd == "TARE_LOADCELL") {
    scale.tare();
    sendEvent("TARE_COMPLETE", "Load cell tared");
  }

  // ── READ_WEIGHT: Measure and report bottle weight ──
  else if (cmd == "READ_WEIGHT") {
    delay(400);  // Wait for vibration to settle
    float weight = 0.0;
    int samples = 8;
    for (int i = 0; i < samples; i++) {
      weight += scale.get_units();
      delay(50);
    }
    weight = weight / samples;
    weight = max(0.0f, weight);  // Clamp negatives to zero

    StaticJsonDocument<128> doc_out;
    doc_out["event"]    = "WEIGHT_READING";
    doc_out["weight_g"] = weight;
    serializeJson(doc_out, Serial);
    Serial.println();
  }

  // ── SORT ACCEPT: Route bottle to storage bin ──
  else if (cmd == "SORT" && String(doc["action"].as<String>()) == "ACCEPT") {
    diverterServo.write(SERVO_ACCEPT);
    delay(1000);
    diverterServo.write(SERVO_NEUTRAL);
    sendEvent("SORT_DONE", "Bottle routed to ACCEPT");
  }

  // ── SORT REJECT: Return bottle to user ──
  else if (cmd == "SORT" && String(doc["action"].as<String>()) == "REJECT") {
    diverterServo.write(SERVO_REJECT);
    delay(1000);
    diverterServo.write(SERVO_NEUTRAL);
    sendEvent("SORT_DONE", "Bottle routed to REJECT");
  }

  // ── READ_ULTRASONIC: Read bin fill level on demand ──
  else if (cmd == "READ_ULTRASONIC") {
    float distance = readUltrasonicCm();
    StaticJsonDocument<128> doc_out;
    doc_out["event"]       = "BIN_LEVEL";
    doc_out["distance_cm"] = distance;
    serializeJson(doc_out, Serial);
    Serial.println();
  }

  // ── Unknown command ──
  else {
    sendError("Unknown command: " + cmd);
  }
}

// ─────────────────────────────────────────────
// UTILITY FUNCTIONS
// ─────────────────────────────────────────────

float readUltrasonicCm() {
  // Send 10μs trigger pulse
  digitalWrite(ULTRASONIC_TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(ULTRASONIC_TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(ULTRASONIC_TRIG_PIN, LOW);

  // Measure echo duration (timeout after 30ms = ~5m range max)
  long duration = pulseIn(ULTRASONIC_ECHO_PIN, HIGH, 30000);
  float distance = (duration * 0.034) / 2.0;

  // Apply simple moving average (crude noise filter)
  static float readings[5] = {30, 30, 30, 30, 30};
  static int idx = 0;
  readings[idx % 5] = distance;
  idx++;
  float avg = 0;
  for (int i = 0; i < 5; i++) avg += readings[i];
  return avg / 5.0;
}

void sendEvent(String event, String msg) {
  StaticJsonDocument<256> doc;
  doc["event"] = event;
  doc["msg"]   = msg;
  serializeJson(doc, Serial);
  Serial.println();
}

void sendError(String msg) {
  StaticJsonDocument<256> doc;
  doc["event"] = "ERROR";
  doc["msg"]   = msg;
  serializeJson(doc, Serial);
  Serial.println();
}
