# JunkVend — Smart Reverse Vending Machine

IoT Capstone Project for **MATA Compound, Barangay Culiat, Quezon City**.

---

## Project Structure

```text
JunkVend/
├── rpi/                              # Raspberry Pi 5 — Central Controller
│   ├── main.py                       # Application entry point (FSM loop)
│   ├── config.py                     # Global config, payout rates & hardware toggle
│   ├── state_machine.py              # Core transaction finite state machine
│   ├── test_mock.py                  # End-to-end mock hardware smoke test
│   ├── test_ai.py                    # AI model tester (images & live webcam)
│   ├── requirements.txt              # Python dependencies
│   ├── hardware/
│   │   ├── controller.py             # Hardware Abstraction Layer (HAL)
│   │   └── mock_hardware.py          # Mock simulators for development
│   ├── ai/
│   │   ├── classifier.py             # YOLOv8n-cls ONNX inference engine
│   │   └── models/
│   │       └── best.onnx             # Trained 5-class bottle classifier (224x224)
│   └── cloud/
│       ├── supabase_client.py        # Supabase DB client (with mock fallback)
│       └── offline_store.py          # SQLite local cache for offline mode
│
├── esp32/
│   └── firmware/
│       └── junk_vend_esp32.ino       # ESP32 Arduino firmware (sensors & servo)
│
├── test_images/                      # Sample bottle images for AI testing
├── diagrams/                         # System architecture & flowchart diagrams
├── .env.example                      # Template for Supabase & Semaphore credentials
├── .gitignore
└── README.md
```

---

## Quick Start (Development Mode — No Hardware Needed)

### 1. Install Python dependencies
```bash
pip install -r rpi/requirements.txt
```

### 2. Run the mock hardware smoke test
```bash
python rpi/test_mock.py
```

### 3. Test the AI model (`best.onnx`)
Test on sample images:
```bash
python rpi/test_ai.py --image test_images
```
Or test live with your webcam:
```bash
python rpi/test_ai.py --webcam
```

### 4. Run the full state-machine loop
```bash
python rpi/main.py
```

---

## Configuration & Credentials

Copy `.env.example` to `.env` (or export environment variables) before enabling cloud/SMS features:
* `SUPABASE_URL`, `SUPABASE_ANON_KEY`
* `SEMAPHORE_API_KEY`, `BARANGAY_CONTACT_NUMBER`

In [`rpi/config.py`](rpi/config.py), toggle hardware mode:
```python
USE_MOCK_HARDWARE = True   # Development on laptop
USE_MOCK_HARDWARE = False  # Production on Raspberry Pi 5
```

---

## Hardware Components

| Component | Model | Role |
| :--- | :--- | :--- |
| Microcomputer | Raspberry Pi 5 (4GB) | AI inference, FSM, cloud sync |
| Microcontroller | ESP32 NodeMCU | Load cell, IR, ultrasonic, servo |
| Camera | RPi Cam Module 3 / USB Webcam | Bottle vision capture |
| Weight Sensor | Load Cell + HX711 | Anti-fraud liquid/object check |
| Presence Sensor | E18-D80NK IR Sensor | Bottle detection in cradle |
| Fill Sensor | JSN-SR04T Ultrasonic | Storage bin fill monitoring |
| QR Scanner | GM65 Module | QCitizen ID QR verification |
| Receipt Printer | 58mm Thermal CSN-A2 | Transaction receipts |
| Sorter Actuator | MG996R Servo | Accept / reject diverter gate |

---

## AI Pipeline

* **Model:** YOLOv8n-cls exported to ONNX (`224×224`, ~5.8 MB)
* **Trained Classes (`best.onnx`):** `pb_250ml`, `pb_350ml`, `pb_500ml`, `pb_1L`, `pb_1.5L`
* **Mapped Categories & Payouts:**
  * `pb_250ml`, `pb_350ml` $\to$ `pet_small` (₱0.50, `10g–20g`)
  * `pb_500ml` $\to$ `pet_medium` (₱1.00, `16g–30g`)
  * `pb_1L`, `pb_1.5L` $\to$ `pet_large` (₱1.50, `28g–50g`)
* **Confidence Threshold:** $\ge 85\%$ over 3 consecutive frames
