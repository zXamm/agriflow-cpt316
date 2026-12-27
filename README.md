# 🌱 AgriFlow: Multi-Paradigm Smart Irrigation & Greenhouse Monitoring System

**AgriFlow** is a multi-language, multi-paradigm IoT smart farming platform built for **CPT316 (Programming Languages & Paradigms — Assignment 2)**. It simulates edge greenhouse sensors, orchestrates real-time telemetry and operator overrides, computes crop-specific irrigation decisions, logs historical data to CSV, and dispatches live critical alerts to Telegram.

---

## 🏗️ Architecture & Paradigm Alignment

AgriFlow integrates **3 programming languages** across **2 distinct programming paradigms**:

| Component | Language | Paradigm | Responsibility |
|---|---|---|---|
| **Edge Sensor Simulator** (`cpp-sensor/`) | **C++17** (WinHTTP) | **Object-Oriented (OOP)** | Models physical greenhouse sensors and streams JSON telemetry every 3 seconds over IPv4 (`127.0.0.1:1880`), including periodic stress-test cycles. |
| **Orchestrator & Dashboard** (`nodered/`) | **JavaScript** (Node-RED) | **Event-Driven** | Handles asynchronous HTTP ingestion, live UI gauges/charts, manual pump override, multi-zone switching, CSV file logging, and rate-limited Telegram alerts. |
| **Agronomic Decision Engine** (`python-engine/`) | **Python 3** (Flask) | **Object-Oriented (OOP)** | Implements `BaseAnalyzer`, `CropZone`, `IrrigationController`, and `AlertSystem` (encapsulation, inheritance, polymorphism) behind `/health` and `/analyze` REST endpoints. |

### End-to-End Data Flow
```text
[C++ Edge Sensors] ──(HTTP POST :1880)──► [Node-RED Event Orchestrator] ──(HTTP POST :5000)──► [Python OOP Flask API]
                                                     │  ▲                                                 │
                                                     │  └───────────(JSON Decision & Severity)────────────┘
                                                     ├──► Live Dashboard UI (Gauges, Charts, Override, Zone Selector)
                                                     ├──► Automated CSV Logger (logs/telemetry_log.csv)
                                                     └──► Rate-Limited Telegram Bot (CRITICAL Alerts)
```

---

## ✨ Key Features

* **🚀 One-Click Demo Launcher (`start_agriflow.ps1` / `start_agriflow.bat`):** Automatically compiles `sensor_sim.exe` if missing, launches Python Flask, Node-RED, and the C++ simulator in 3 labeled terminal windows, and opens the live dashboard.
* **🌿 Live Multi-Zone Crop Switching:** Switch on the fly between **Zone A — Tomato** (`Min 35% moisture`, `Max 32°C`) and **Zone B — Lettuce** (`Min 45% moisture`, `Max 28°C`) from the dashboard with zero backend restarts.
* **🎛️ Manual Pump Override:** Operator toggle on the Node-RED dashboard overrides automated pump decisions in real time.
* **📊 Automated CSV Telemetry Logging:** Every 3-second cycle (timestamp, zone, crop, readings, pump state, duration, severity, and alert text) is automatically appended to `logs/telemetry_log.csv` for auditing and Excel analysis.
* **🚨 Live Telegram Critical Alert Bot:** Sends formatted push notifications to Telegram on `CRITICAL` events, rate-limited to **1 message per 20 seconds** to prevent alert fatigue.
* **🧪 Automated Unit & API Testing:** Built-in Python `unittest` suite (`test_agriflow.py`) verifying OOP inheritance/polymorphism, irrigation duration caps (`5s`–`30s`), severity classification, multi-zone thresholds, and HTTP `400` error handling.

---

## 📂 Repository Structure

```text
agriflow-cpt316/
├── cpp-sensor/
│   └── main.cpp                 # C++17 OOP edge sensor simulator (WinHTTP)
├── python-engine/
│   ├── models.py                # OOP domain models (BaseAnalyzer, CropZone, Controllers)
│   ├── app.py                   # Flask REST API (/health, /analyze)
│   └── test_agriflow.py         # 8 automated unit & integration tests (unittest)
├── nodered/
│   └── flows.json               # Sanitized Node-RED flow (Dashboard, CSV, Telegram)
├── logs/                        # Auto-created at runtime (telemetry_log.csv gitignored)
├── start_agriflow.ps1           # PowerShell one-click launcher
├── start_agriflow.bat           # Windows double-click wrapper
└── README.md
```

---

## ⚡ Quick Start (Recommended — Windows)

### Prerequisites
* **Python 3.10+** with `flask` installed
* **Node.js & Node-RED** (`node-red` + `node-red-dashboard`)
* **G++ (MinGW / MSYS2 UCRT64)** with `winhttp` library

### 1. Import the Node-RED Flow (First-Time Setup)
1. Start Node-RED (`node-red`) and open **`http://127.0.0.1:1880`**.
2. Open the menu (`☰`) → **Import** → select **`nodered/flows.json`** → click **Deploy**.
3. *(Optional — Telegram Alerts)* Double-click **`Build Telegram Alert`** and **`Send Telegram`** to replace `YOUR_CHAT_ID` and `YOUR_TELEGRAM_BOT_TOKEN` with your bot credentials, then click **Deploy**.

### 2. Launch Everything in One Click
Double-click **`start_agriflow.bat`** in File Explorer, or run in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\start_agriflow.ps1
```

This launches all 3 services in labeled terminals and opens the live dashboard at **`http://127.0.0.1:1880/ui`**.

---

## 🛠️ Manual Startup (Component by Component)

If you prefer running each service individually:

1. **Python OOP Decision Engine (Port 5000):**
   ```powershell
   cd python-engine
   python app.py
   ```
2. **Node-RED Orchestrator (Port 1880):**
   ```powershell
   node-red
   ```
3. **C++ Edge Sensor Simulator:**
   ```powershell
   cd cpp-sensor
   g++ -std=c++17 main.cpp -o sensor_sim.exe -lwinhttp
   .\sensor_sim.exe
   ```

---

## 🧪 Running Automated Tests

Run the Python unit and API integration test suite (no running server required):

```powershell
cd python-engine
python -m unittest test_agriflow.py -v
```

Expected output: **`Ran 8 tests ... OK`**

---

## 👥 Team Roles & Branch Strategy (CLO4)

| Role | Branch | Focus Area | Member |
|---|---|---|---|
| **Edge IoT Lead** | `feat/cpp-sensors` | C++17 OOP sensor simulator & WinHTTP telemetry | *(Add Name)* |
| **Backend OOP Lead** | `feat/python-api` | Python OOP models, Flask API & `unittest` suite | *(Add Name)* |
| **Event-Driven Lead** | `feat/nodered-flows` | Node-RED dashboard, multi-zone, CSV logger & Telegram bot | *(Add Name)* |
| **Integration & Docs** | `docs/integration-report` | One-click launcher, repo integration, report & demo | *(Add Name)* |
