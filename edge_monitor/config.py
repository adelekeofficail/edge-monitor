
import os

def getenv_bool(name: str, default: bool=False) -> bool:
    v = os.getenv(name)
    if v is None: 
        return default
    return v.lower() in ("1","true","yes","y","on")

class Config:
    MQTT_ENABLED = getenv_bool("EMQTT_ENABLED", True)
    MQTT_HOST = os.getenv("EMQTT_HOST", "localhost")
    MQTT_PORT = int(os.getenv("EMQTT_PORT", "8883"))
    MQTT_TOPIC = os.getenv("EMQTT_TOPIC", "protex/edge/{thing_name}/metrics")
    MQTT_CLIENT_ID = os.getenv("EMQTT_CLIENT_ID", "edge-monitor")
    MQTT_THING_NAME = os.getenv("EMQTT_THING_NAME", os.uname().nodename)
    MQTT_KEEPALIVE = int(os.getenv("EMQTT_KEEPALIVE", "60"))
    MQTT_QOS = int(os.getenv("EMQTT_QOS", "1"))
    MQTT_TLS_ENABLED = getenv_bool("EMQTT_TLS_ENABLED", True)
    MQTT_CA_PATH = os.getenv("EMQTT_CA_PATH", "/etc/ssl/certs/ca-certificates.crt")
    MQTT_CERT_PATH = os.getenv("EMQTT_CERT_PATH")
    MQTT_KEY_PATH = os.getenv("EMQTT_KEY_PATH")
    MQTT_USERNAME = os.getenv("EMQTT_USERNAME")
    MQTT_PASSWORD = os.getenv("EMQTT_PASSWORD")

    INTERVAL_SECONDS = float(os.getenv("EMON_INTERVAL_SECONDS", "5.0"))
    BATCH_SIZE = int(os.getenv("EMON_BATCH_SIZE", "1"))
    LOG_TO_FILE = getenv_bool("EMON_LOG_TO_FILE", True)
    LOG_PATH = os.getenv("EMON_LOG_PATH", "./metrics.ndjson")

    CPU_ALERT = float(os.getenv("EMON_CPU_ALERT", "90"))
    GPU_ALERT = float(os.getenv("EMON_GPU_ALERT", "90"))
    RAM_ALERT = float(os.getenv("EMON_RAM_ALERT", "90"))
    DISK_ALERT = float(os.getenv("EMON_DISK_ALERT", "90"))
