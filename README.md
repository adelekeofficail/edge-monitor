
# Edge Monitor

Collects CPU, GPU, RAM, Disk, and temperature metrics on Linux edge devices. Metrics can be logged locally in NDJSON format or published over MQTT (AWS IoT-ready with mutual TLS).

## Quick Run (local logging only)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export EMQTT_ENABLED=0
export EMON_LOG_PATH=./metrics.ndjson
python -m edge_monitor.monitor
```

## AWS IoT (mutual TLS)
Set `EMQTT_ENABLED=1` and provide `EMQTT_HOST`, `EMQTT_PORT=8883`, `EMQTT_TLS_ENABLED=1`, and cert/key/CA env vars.