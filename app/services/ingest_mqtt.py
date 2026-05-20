import os, json, datetime as dt
import paho.mqtt.client as mqtt
import requests

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_TOKEN = os.getenv("API_TOKEN")  # set a JWT here

BROKER = os.getenv("MQTT_BROKER_HOST", "localhost")
PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC", "sensors/#")

def on_connect(client, userdata, flags, rc, properties=None):
    print("Connected with result code", rc)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        # expected payload: {machine_id, sensor_type, value, time?, meta?}
        if "time" not in payload:
            payload["time"] = dt.datetime.utcnow().isoformat()
        headers = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}
        r = requests.post(f"{API_URL}/ingest/measurement", json=payload, headers=headers, timeout=5)
        print("POST /ingest/measurement", r.status_code)
    except Exception as e:
        print("Error processing message:", e)

def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

if __name__ == "__main__":
    main()
