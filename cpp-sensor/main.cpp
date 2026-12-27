#include <windows.h>
#include <winhttp.h>

#include <chrono>
#include <iomanip>
#include <iostream>
#include <memory>
#include <random>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

// ==========================================
// 1. ABSTRACT BASE CLASS (Abstraction & Encapsulation)
// ==========================================
class Sensor {
protected:
    std::string name_;
    std::string unit_;
    double minNormal_;
    double maxNormal_;
    std::mt19937 rng_;

public:
    Sensor(std::string name, std::string unit, double minNormal, double maxNormal)
        : name_(std::move(name)),
          unit_(std::move(unit)),
          minNormal_(minNormal),
          maxNormal_(maxNormal),
          rng_(std::random_device{}()) {}

    virtual ~Sensor() = default;

    std::string getName() const { return name_; }
    std::string getUnit() const { return unit_; }

    // Pure virtual method -> forces Polymorphism in child classes
    virtual double readValue(bool simulateStress) = 0;

protected:
    double randomBetween(double low, double high) {
        std::uniform_real_distribution<double> dist(low, high);
        return dist(rng_);
    }
};

// ==========================================
// 2. DERIVED SENSOR CLASSES (Inheritance & Polymorphism)
// ==========================================
class SoilMoistureSensor : public Sensor {
public:
    SoilMoistureSensor() : Sensor("moisture", "%", 42.0, 62.0) {}

    double readValue(bool simulateStress) override {
        // Drop moisture below 35% threshold during stress cycle
        return simulateStress ? randomBetween(20.0, 30.0)
                              : randomBetween(minNormal_, maxNormal_);
    }
};

class TemperatureSensor : public Sensor {
public:
    TemperatureSensor() : Sensor("temperature", "C", 24.0, 30.0) {}

    double readValue(bool simulateStress) override {
        // Spike temperature above 32C threshold during stress cycle
        return simulateStress ? randomBetween(33.5, 38.0)
                              : randomBetween(minNormal_, maxNormal_);
    }
};

class HumiditySensor : public Sensor {
public:
    HumiditySensor() : Sensor("humidity", "%", 50.0, 70.0) {}

    double readValue(bool simulateStress) override {
        return simulateStress ? randomBetween(30.0, 38.0)
                              : randomBetween(minNormal_, maxNormal_);
    }
};

// ==========================================
// 3. HTTP CLIENT CLASS (Encapsulates WinHTTP POST)
// ==========================================
class HttpClient {
private:
    std::wstring host_;
    INTERNET_PORT port_;
    std::wstring path_;

public:
    HttpClient(const std::string& host, int port, const std::string& path)
        : host_(host.begin(), host.end()),
          port_(static_cast<INTERNET_PORT>(port)),
          path_(path.begin(), path.end()) {}

    bool postJson(const std::string& jsonBody, std::string& responseOut) const {
        HINTERNET hSession = WinHttpOpen(
            L"AgriFlow-Cpp-Sensor/1.0",
            WINHTTP_ACCESS_TYPE_NO_PROXY,
            WINHTTP_NO_PROXY_NAME,
            WINHTTP_NO_PROXY_BYPASS, 0);
        if (!hSession) return false;

        HINTERNET hConnect = WinHttpConnect(hSession, host_.c_str(), port_, 0);
        if (!hConnect) {
            WinHttpCloseHandle(hSession);
            return false;
        }

        HINTERNET hRequest = WinHttpOpenRequest(
            hConnect, L"POST", path_.c_str(),
            nullptr, WINHTTP_NO_REFERER,
            WINHTTP_DEFAULT_ACCEPT_TYPES, 0);
        if (!hRequest) {
            WinHttpCloseHandle(hConnect);
            WinHttpCloseHandle(hSession);
            return false;
        }

        std::wstring headers = L"Content-Type: application/json\r\n";
        BOOL sent = WinHttpSendRequest(
            hRequest,
            headers.c_str(), static_cast<DWORD>(-1L),
            (LPVOID)jsonBody.c_str(), static_cast<DWORD>(jsonBody.size()),
            static_cast<DWORD>(jsonBody.size()), 0);

        bool success = false;
        if (sent && WinHttpReceiveResponse(hRequest, nullptr)) {
            success = true;
            DWORD bytesAvailable = 0;
            responseOut.clear();
            while (WinHttpQueryDataAvailable(hRequest, &bytesAvailable) && bytesAvailable > 0) {
                std::string buffer(bytesAvailable, '\0');
                DWORD bytesRead = 0;
                if (WinHttpReadData(hRequest, &buffer[0], bytesAvailable, &bytesRead)) {
                    responseOut.append(buffer, 0, bytesRead);
                }
            }
        }

        WinHttpCloseHandle(hRequest);
        WinHttpCloseHandle(hConnect);
        WinHttpCloseHandle(hSession);
        return success;
    }
};

// ==========================================
// 4. EDGE NODE CONTROLLER (Composition)
// ==========================================
class EdgeSensorNode {
private:
    std::string zoneName_;
    std::vector<std::unique_ptr<Sensor>> sensors_;
    HttpClient client_;

public:
    EdgeSensorNode(std::string zoneName, int port, const std::string& path)
        : zoneName_(std::move(zoneName)), client_("127.0.0.1", port, path) {
        sensors_.push_back(std::make_unique<SoilMoistureSensor>());
        sensors_.push_back(std::make_unique<TemperatureSensor>());
        sensors_.push_back(std::make_unique<HumiditySensor>());
    }

    std::string buildPayload(bool simulateStress) {
        std::ostringstream oss;
        oss << std::fixed << std::setprecision(1);
        oss << "{\"zone\":\"" << zoneName_ << "\"";

        // Polymorphic call to each Sensor's readValue()
        for (const auto& sensor : sensors_) {
            oss << ",\"" << sensor->getName() << "\":" << sensor->readValue(simulateStress);
        }
        oss << "}";
        return oss.str();
    }

    void startStreaming(int intervalSeconds) {
        int cycle = 1;
        std::cout << "[AgriFlow C++ Node] Streaming telemetry every "
                  << intervalSeconds << "s (Press Ctrl+C to stop)...\n\n";

        while (true) {
            // Every 3rd cycle triggers a drought/heat alert for live demo visibility
            bool stressMode = (cycle % 3 == 0);
            std::string payload = buildPayload(stressMode);
            std::string response;

            std::cout << "Cycle #" << cycle << (stressMode ? " [STRESS DEMO]" : " [NORMAL]")
                      << "\n  -> Sending: " << payload << "\n";

            if (client_.postJson(payload, response)) {
                std::cout << "  <- Reply:   " << response << "\n\n";
            } else {
                std::cout << "  !! Failed to connect. Is the target server running?\n\n";
            }

            cycle++;
            std::this_thread::sleep_for(std::chrono::seconds(intervalSeconds));
        }
    }
};

int main(int argc, char* argv[]) {
    // Defaults to Node-RED (port 1880, /sensor-data)
    // Optional args: sensor_sim.exe <port> <path>
    int port = (argc >= 2) ? std::stoi(argv[1]) : 1880;
    std::string path = (argc >= 3) ? argv[2] : "/sensor-data";

    EdgeSensorNode node("Zone A", port, path);
    node.startStreaming(3);
    return 0;
}
