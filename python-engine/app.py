from flask import Flask, request, jsonify
from models import CropZone, IrrigationController, AlertSystem

app = Flask(__name__)

# Pre-configured farm zones (easily expandable)
ZONES = {
    "Zone A": CropZone("Zone A", "Tomato", min_moisture=35.0, max_temp=32.0),
    "Zone B": CropZone("Zone B", "Lettuce", min_moisture=45.0, max_temp=28.0),
}

# Polymorphic list of analyzers
ANALYZERS = [
    IrrigationController(),
    AlertSystem(),
]


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "AgriFlow Python Engine is running"}), 200


@app.route("/analyze", methods=["POST"])
def analyze_telemetry():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    try:
        zone_name = data.get("zone", "Zone A")
        moisture = float(data["moisture"])
        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Required numeric fields: moisture, temperature, humidity"}), 400

    # Fallback to Zone A if an unknown zone is sent
    zone = ZONES.get(zone_name, ZONES["Zone A"])

    # Run every analyzer polymorphically and merge results
    result = {
        "zone": zone.zone_id,
        "crop": zone.crop_name,
    }
    for analyzer in ANALYZERS:
        result.update(analyzer.evaluate(zone, moisture, temperature, humidity))

    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
