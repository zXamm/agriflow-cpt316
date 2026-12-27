from abc import ABC, abstractmethod


class CropZone:
    """Models a physical farm zone with encapsulated crop thresholds."""

    def __init__(self, zone_id: str, crop_name: str, min_moisture: float, max_temp: float):
        self._zone_id = zone_id
        self._crop_name = crop_name
        self._min_moisture = min_moisture
        self._max_temp = max_temp

    @property
    def zone_id(self) -> str:
        return self._zone_id

    @property
    def crop_name(self) -> str:
        return self._crop_name

    @property
    def min_moisture(self) -> float:
        return self._min_moisture

    @property
    def max_temp(self) -> float:
        return self._max_temp


class BaseAnalyzer(ABC):
    """Abstract base class enforcing a consistent OOP interface (Polymorphism)."""

    @abstractmethod
    def evaluate(self, zone: CropZone, moisture: float, temperature: float, humidity: float) -> dict:
        pass


class IrrigationController(BaseAnalyzer):
    """Decides pump state and watering duration based on soil moisture deficit."""

    def evaluate(self, zone: CropZone, moisture: float, temperature: float, humidity: float) -> dict:
        if moisture < zone.min_moisture:
            deficit = zone.min_moisture - moisture
            # 1 second of watering per 1% deficit, capped between 5 and 30 seconds
            duration = int(max(5, min(30, round(deficit * 1.2))))
            return {"pump_status": "ON", "duration_sec": duration}

        return {"pump_status": "OFF", "duration_sec": 0}


class AlertSystem(BaseAnalyzer):
    """Generates agronomic alerts and severity levels from sensor readings."""

    def evaluate(self, zone: CropZone, moisture: float, temperature: float, humidity: float) -> dict:
        alerts = []

        if moisture < zone.min_moisture:
            alerts.append("Low soil moisture")
        if temperature > zone.max_temp:
            alerts.append("High greenhouse heat")
        if humidity < 40:
            alerts.append("Dry air condition")

        if len(alerts) >= 2:
            severity = "CRITICAL"
        elif len(alerts) == 1:
            severity = "WARNING"
        else:
            severity = "NORMAL"

        message = " & ".join(alerts) + " detected" if alerts else "All conditions optimal"
        return {"alert": message, "severity": severity}
