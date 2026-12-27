import unittest
from models import BaseAnalyzer, CropZone, IrrigationController, AlertSystem
from app import app


class TestAgriFlowModels(unittest.TestCase):
    """Unit tests for the OOP domain models (Encapsulation, Inheritance, Polymorphism)."""

    def setUp(self):
        self.tomato_zone = CropZone("Zone A", "Tomato", min_moisture=35.0, max_temp=32.0)
        self.lettuce_zone = CropZone("Zone B", "Lettuce", min_moisture=45.0, max_temp=28.0)
        self.irrigation = IrrigationController()
        self.alerts = AlertSystem()

    def test_polymorphism_inheritance(self):
        self.assertIsInstance(self.irrigation, BaseAnalyzer)
        self.assertIsInstance(self.alerts, BaseAnalyzer)

    def test_irrigation_off_when_moisture_optimal(self):
        result = self.irrigation.evaluate(self.tomato_zone, moisture=48.0, temperature=27.0, humidity=60.0)
        self.assertEqual(result["pump_status"], "OFF")
        self.assertEqual(result["duration_sec"], 0)

    def test_irrigation_on_and_duration_calculation(self):
        # Deficit = 35.0 - 28.0 = 7.0 -> round(7.0 * 1.2) = 8s
        result = self.irrigation.evaluate(self.tomato_zone, moisture=28.0, temperature=30.0, humidity=55.0)
        self.assertEqual(result["pump_status"], "ON")
        self.assertEqual(result["duration_sec"], 8)

    def test_irrigation_duration_min_and_max_caps(self):
        # Small deficit (1%) should floor at 5 seconds
        low_deficit = self.irrigation.evaluate(self.tomato_zone, moisture=34.0, temperature=28.0, humidity=55.0)
        self.assertEqual(low_deficit["duration_sec"], 5)

        # Extreme deficit (30%) should cap at 30 seconds
        high_deficit = self.irrigation.evaluate(self.tomato_zone, moisture=5.0, temperature=28.0, humidity=55.0)
        self.assertEqual(high_deficit["duration_sec"], 30)

    def test_alert_severity_levels(self):
        # 0 issues -> NORMAL
        normal = self.alerts.evaluate(self.tomato_zone, moisture=50.0, temperature=28.0, humidity=60.0)
        self.assertEqual(normal["severity"], "NORMAL")

        # 1 issue (heat only) -> WARNING
        warning = self.alerts.evaluate(self.tomato_zone, moisture=50.0, temperature=35.0, humidity=60.0)
        self.assertEqual(warning["severity"], "WARNING")
        self.assertIn("High greenhouse heat", warning["alert"])

        # 2+ issues (low moisture + heat + dry air) -> CRITICAL
        critical = self.alerts.evaluate(self.tomato_zone, moisture=25.0, temperature=36.0, humidity=32.0)
        self.assertEqual(critical["severity"], "CRITICAL")


class TestAgriFlowAPI(unittest.TestCase):
    """Integration tests for the Flask REST API endpoints."""

    def setUp(self):
        app.testing = True
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertIn("running", response.get_json()["status"])

    def test_analyze_multi_zone_threshold_difference(self):
        # Same reading (43% moisture, 29.5C) is NORMAL for Tomato, CRITICAL for Lettuce
        payload_a = {"zone": "Zone A", "moisture": 43.0, "temperature": 29.5, "humidity": 55.0}
        res_a = self.client.post("/analyze", json=payload_a).get_json()
        self.assertEqual(res_a["crop"], "Tomato")
        self.assertEqual(res_a["pump_status"], "OFF")
        self.assertEqual(res_a["severity"], "NORMAL")

        payload_b = {"zone": "Zone B", "moisture": 43.0, "temperature": 29.5, "humidity": 55.0}
        res_b = self.client.post("/analyze", json=payload_b).get_json()
        self.assertEqual(res_b["crop"], "Lettuce")
        self.assertEqual(res_b["pump_status"], "ON")
        self.assertEqual(res_b["severity"], "CRITICAL")

    def test_analyze_rejects_invalid_payload(self):
        # Missing JSON body -> 400
        res_empty = self.client.post("/analyze", data="not json", content_type="text/plain")
        self.assertEqual(res_empty.status_code, 400)

        # Missing required numeric field -> 400
        res_missing = self.client.post("/analyze", json={"zone": "Zone A", "moisture": "bad"})
        self.assertEqual(res_missing.status_code, 400)


if __name__ == "__main__":
    unittest.main()
