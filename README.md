Here's a clean, submission-ready README.md tailored to your AgriFlow repository. Copy everything inside the code block below, paste it into C:\agriflow-cpt316\README.md, and fill in your 4 team members' names.

# 🌱 AgriFlow: A Multi-Paradigm Smart Irrigation & Greenhouse Monitoring System

**Course:** CPT316 — Programming Languages & Paradigms (Assignment 2)  
**Domain:** Smart Farming & Precision Agriculture  
**Tools:** Node-RED, VS Code, GitHub  

AgriFlow is a real-time smart greenhouse monitoring and automated irrigation system that integrates **3 programming languages** and **2 programming paradigms** communicating asynchronously over HTTP/JSON.

---

## 🧠 Languages & Paradigms

| Component | Language / Framework | Paradigm | Key Concepts Demonstrated |
|---|---|---|---|
| **Edge Sensor Node** (`cpp-sensor/`) | C++17 (WinHTTP) | **Object-Oriented (OOP)** | Abstraction (`Sensor`), Inheritance (`SoilMoistureSensor`, `TemperatureSensor`, `HumiditySensor`), Runtime Polymorphism (`std::unique_ptr`), Composition (`EdgeSensorNode`) |
| **Decision Engine** (`python-engine/`) | Python 3 + Flask | **Object-Oriented (OOP)** | Encapsulation (`CropZone` properties), Abstract Base Class (`BaseAnalyzer`), Polymorphic Evaluation (`IrrigationController`, `AlertSystem`) |
| **Orchestrator & UI** (`nodered/`) | JavaScript + Node-RED (`node-red-dashboard`) | **Event-Driven** | Machine-triggered HTTP events (`/sensor-data`), asynchronous API orchestration, threshold-triggered CRITICAL toast alerts, user-triggered **Manual Pump Override** |

---

## 🏗️ System Architecture

```text
┌──────────────────────────┐    HTTP POST (JSON)    ┌──────────────────────────────┐
│   C++ Edge Sensor Node   │ ─────────────────────► │   Node-RED Orchestrator      │
│   (OOP — Port: Client)   │ ◄───────────────────── │   (JavaScript / Event-Driven │
│  Moisture, Temp, Humid   │     200 OK Decision    │    127.0.0.1:1880)           │
└──────────────────────────┘                        └──────────────┬───────────────┘
                                                                   │
                                          HTTP POST /analyze       │  Live Updates
                                                                   ▼
                                                    ┌──────────────────────────────┐
                                                    │   Python Flask Decision API  │
                                                    │   (OOP — 127.0.0.1:5000)     │
                                                    │   CropZone & Controllers     │
                                                    └──────────────────────────────┘

Data Flow

1. C++ Sensor Simulator generates soil moisture, temperature, and humidity readings every 3 seconds (triggering a drought/heat stress scenario every 3rd cycle) and sends JSON to Node-RED.
2. Node-RED validates the incoming event, forwards the telemetry to the Python Flask API, merges the decision with the Manual Pump Override state, replies 200 OK to C++, and updates the live dashboard.
3. Python Decision Engine evaluates crop thresholds (Zone A: Tomato, Zone B: Lettuce) and returns pump status (ON/OFF), watering duration, and alert severity (NORMAL, WARNING, CRITICAL).

📁 Repository Structure

agriflow-cpt316/
├── cpp-sensor/
│   └── main.cpp              # OOP C++ edge sensor simulator (WinHTTP)
├── python-engine/
│   ├── models.py             # OOP classes (CropZone, BaseAnalyzer, Controllers)
│   ├── app.py                # Flask REST API (/health, /analyze)
│   └── requirements.txt      # Python dependencies
├── nodered/
│   └── flows.json            # Exported Node-RED flow & Dashboard UI
├── .gitignore
└── README.md

🚀 Setup & Running the System (Windows / VS Code)

Prerequisites

Python 3.10+ with Flask
g++ (C++17 compiler, e.g., MSYS2 UCRT64 / MinGW-w64)
Node.js (LTS), Node-RED, and node-red-dashboard

1. Start the Python Decision Engine (Terminal 1)

cd python-engine
pip install -r requirements.txt
python app.py

Server runs on http://127.0.0.1:5000.

2. Start Node-RED & Import the Flow (Terminal 2)

node-red

1. Open http://127.0.0.1:1880 in your browser.
2. Ensure node-red-dashboard is installed (Menu → Manage palette → Install).
3. Press Ctrl + I, select nodered/flows.json, click Import, and click Deploy.
4. Open the live dashboard at http://127.0.0.1:1880/ui.

3. Compile & Run the C++ Sensor Simulator (Terminal 3)

cd cpp-sensor
g++ -std=c++17 main.cpp -o sensor_sim.exe -lwinhttp
.\sensor_sim.exe

(Optional: specify a custom port/path with .\sensor_sim.exe 1880 /sensor-data.)

🔌 API Reference

POST http://127.0.0.1:5000/analyze

Request Payload:

{
  "zone": "Zone A",
  "moisture": 28.0,
  "temperature": 34.5,
  "humidity": 36.0
}

Response Payload:

{
  "zone": "Zone A",
  "crop": "Tomato",
  "pump_status": "ON",
  "duration_sec": 8,
  "alert": "Low soil moisture & High greenhouse heat & Dry air condition detected",
  "severity": "CRITICAL"
}

👥 Team Members & Task Delegation

Member	Role & Module	Branch
[Member 1 Name]	C++ OOP Edge Sensor Simulator	feat/cpp-sensors
[Member 2 Name]	Python Flask OOP Decision Engine	feat/python-api
[Member 3 Name]	Node-RED Event-Driven Flow & Dashboard	feat/nodered-flows
[Member 4 Name]	System Integration, Testing & Documentation	docs/integration-report


---

### 💾 Push `README.md` to GitHub

After pasting and updating the team names in VS Code, push it straight to `main`:

```powershell
cd C:\agriflow-cpt316
git checkout main
git pull origin main
git add README.md
git commit -m "docs: add complete project README with architecture and setup steps"
git push origin main
