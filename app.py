
from flask import Flask, render_template, jsonify, request
import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion
import threading

app = Flask(__name__)

# MQTT configuration
BROKER = "localhost"
PORT = 1883

DATA_TOPIC = "home/sensor"
CONTROL_TOPIC = "home/device/control"

# Store latest sensor value
sensor_data = {"temperature": "--"}

# MQTT callbacks
def on_connect(client, userdata, flags, reason_code, properties):
    print("MQTT Connected:", reason_code)
    client.subscribe(DATA_TOPIC)

def on_message(client, userdata, msg):
    value = msg.payload.decode()
    with data_lock:
        sensor_data["temperature"] = value
    print("Received:", value)

data_lock = threading.Lock()

# Create MQTT client
mqtt_client = mqtt.Client(
    callback_api_version=CallbackAPIVersion.VERSION2
)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect(BROKER, PORT, 60)
mqtt_client.loop_start()

# Home webpage
@app.route("/")
def home():
    return render_template("index.html")

# Send sensor data to webpage
@app.route("/sensor")
def sensor():
    with data_lock:
        return jsonify(sensor_data.copy())

# Send device control command
@app.route("/control", methods=["POST"])
def control():
    command = request.json.get("command")

    if command not in ["ON", "OFF"]:
        return jsonify({"error": "Invalid command"}), 400

    mqtt_client.publish(CONTROL_TOPIC, command)
    return jsonify({"status": "Command sent", "command": command})

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
