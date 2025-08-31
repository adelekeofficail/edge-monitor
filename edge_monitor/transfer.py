
from typing import List, Dict, Any
from .config import Config
import json
import logging

def format_topic(topic: str) -> str:
    return topic.format(thing_name=Config.MQTT_THING_NAME)

def publish_batch(samples: List[Dict[str, Any]]) -> None:
    if not Config.MQTT_ENABLED:
        logging.debug("MQTT disabled; skipping publish")
        return
    try:
        import paho.mqtt.client as mqtt
    except Exception as e:
        logging.error("paho-mqtt not installed: %s", e)
        return

    client = mqtt.Client(client_id=Config.MQTT_CLIENT_ID, clean_session=True)
    if Config.MQTT_USERNAME:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)

    if Config.MQTT_TLS_ENABLED:
        import ssl
        if Config.MQTT_CERT_PATH and Config.MQTT_KEY_PATH:
            client.tls_set(ca_certs=Config.MQTT_CA_PATH,
                           certfile=Config.MQTT_CERT_PATH,
                           keyfile=Config.MQTT_KEY_PATH,
                           cert_reqs=ssl.CERT_REQUIRED,
                           tls_version=ssl.PROTOCOL_TLS_CLIENT)
        else:
            client.tls_set(ca_certs=Config.MQTT_CA_PATH, tls_version=ssl.PROTOCOL_TLS_CLIENT)

    client.connect(Config.MQTT_HOST, Config.MQTT_PORT, keepalive=Config.MQTT_KEEPALIVE)
    payload = json.dumps({"thing": Config.MQTT_THING_NAME, "samples": samples})
    topic = format_topic(Config.MQTT_TOPIC)
    info = client.publish(topic, payload=payload, qos=Config.MQTT_QOS)
    info.wait_for_publish()
    client.disconnect()
