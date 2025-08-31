
import os, time, json, threading, queue, logging
from typing import Dict, Any, List
from .config import Config
from .metrics import gather_metrics, evaluate_alerts
from .transfer import publish_batch

def ensure_log_dir(path: str):
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

def writer_thread_fn(q: "queue.Queue", stop: threading.Event):
    fh = None
    if Config.LOG_TO_FILE:
        ensure_log_dir(Config.LOG_PATH)
        fh = open(Config.LOG_PATH, "a", buffering=1)
    batch: List[Dict[str, Any]] = []
    last_publish = time.time()
    while not stop.is_set():
        try:
            item = q.get(timeout=0.2)
            if item is None:
                continue
            if Config.LOG_TO_FILE and fh:
                fh.write(json.dumps(item) + "\n")
            batch.append(item["metrics"])
        except Exception:
            pass
        now = time.time()
        if len(batch) >= Config.BATCH_SIZE or (now - last_publish) >= max(1.0, Config.INTERVAL_SECONDS * Config.BATCH_SIZE):
            if batch:
                try:
                    publish_batch(batch)
                except Exception as e:
                    logging.exception("Publish failed: %s", e)
                batch = []
                last_publish = now
    if fh:
        fh.close()

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    q: "queue.Queue" = queue.Queue(maxsize=1000)
    stop = threading.Event()
    t = threading.Thread(target=writer_thread_fn, args=(q, stop), daemon=True)
    t.start()
    thresholds = {"cpu": Config.CPU_ALERT, "gpu": Config.GPU_ALERT, "ram": Config.RAM_ALERT, "disk": Config.DISK_ALERT}
    try:
        while True:
            m = gather_metrics()
            alert = evaluate_alerts(m, thresholds)
            try:
                q.put_nowait({"metrics": m, "alert": alert})
            except queue.Full:
                logging.warning("Queue full; dropping metrics sample")
            if alert:
                logging.warning("Threshold exceeded: %s", alert)
            time.sleep(Config.INTERVAL_SECONDS)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        t.join(timeout=2.0)

if __name__ == "__main__":
    main()
