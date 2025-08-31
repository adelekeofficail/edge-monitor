
import time
from typing import Dict, Any, Optional

def now_ms() -> int:
    return int(time.time() * 1000)

def safe_float(x, default=None):
    try:
        return float(x)
    except Exception:
        return default

def gather_metrics() -> Dict[str, Any]:
    import psutil
    metrics: Dict[str, Any] = {
        "ts": now_ms(),
        "cpu": {},
        "ram": {},
        "disk": {},
        "gpu": {},
        "temps": {},
        "proc": {
            "load_avg": list(psutil.getloadavg()) if hasattr(psutil, "getloadavg") else None,
            "boot_time": psutil.boot_time(),
        }
    }

    # CPU
    metrics["cpu"]["percent"] = psutil.cpu_percent(interval=None)
    metrics["cpu"]["count_logical"] = psutil.cpu_count()
    metrics["cpu"]["count_physical"] = psutil.cpu_count(logical=False)

    # RAM
    vm = psutil.virtual_memory()
    metrics["ram"] = {
        "total": vm.total, "available": vm.available, "used": vm.used, "free": vm.free, "percent": vm.percent
    }

    # Disk
    du = psutil.disk_usage("/")
    metrics["disk"] = {"total": du.total, "used": du.used, "free": du.free, "percent": du.percent}

    # Temperatures best-effort
    try:
        t = psutil.sensors_temperatures(fahrenheit=False)
        temps = {}
        for name, entries in t.items():
            temps[name] = [{"label": e.label, "current": e.current, "high": e.high, "critical": e.critical} for e in entries]
        metrics["temps"] = temps or None
    except Exception:
        metrics["temps"] = None

    # GPU via pynvml if present; otherwise try nvidia-smi
    gpu_info = {}
    try:
        import pynvml
        pynvml.nvmlInit()
        count = pynvml.nvmlDeviceGetCount()
        gpus = []
        for i in range(count):
            h = pynvml.nvmlDeviceGetHandleByIndex(i)
            util = pynvml.nvmlDeviceGetUtilizationRates(h)
            mem = pynvml.nvmlDeviceGetMemoryInfo(h)
            temp = None
            try:
                temp = pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU)
            except Exception:
                pass
            name = pynvml.nvmlDeviceGetName(h)
            if hasattr(name, "decode"): name = name.decode("utf-8")
            gpus.append({
                "index": i, "name": str(name),
                "utilization_gpu": getattr(util,"gpu",None),
                "utilization_mem": getattr(util,"memory",None),
                "memory_total": getattr(mem,"total",None),
                "memory_used": getattr(mem,"used",None),
                "memory_free": getattr(mem,"free",None),
                "temperature": temp
            })
        gpu_info["adapters"] = gpus
        pynvml.nvmlShutdown()
    except Exception:
        try:
            import subprocess
            fmt = "--query-gpu=index,name,utilization.gpu,utilization.memory,memory.total,memory.used,temperature.gpu --format=csv,noheader,nounits"
            out = subprocess.check_output(["nvidia-smi"] + fmt.split()).decode()
            gpus = []
            for line in out.strip().splitlines():
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 7:
                    gpus.append({
                        "index": int(parts[0]), "name": parts[1],
                        "utilization_gpu": safe_float(parts[2]), "utilization_mem": safe_float(parts[3]),
                        "memory_total": int(float(parts[4])) * 1024 * 1024,
                        "memory_used": int(float(parts[5])) * 1024 * 1024,
                        "temperature": safe_float(parts[6]),
                    })
            gpu_info["adapters"] = gpus
        except Exception:
            gpu_info["adapters"] = None

    metrics["gpu"] = gpu_info
    return metrics

def evaluate_alerts(metrics: Dict[str, Any], thresholds: Dict[str, float]) -> Optional[Dict[str, Any]]:
    alerts = []
    cpu = metrics.get("cpu", {}).get("percent")
    if cpu is not None and cpu >= thresholds.get("cpu", 101):
        alerts.append({"metric":"cpu.percent", "value": cpu})
    ram = metrics.get("ram", {}).get("percent")
    if ram is not None and ram >= thresholds.get("ram", 101):
        alerts.append({"metric":"ram.percent", "value": ram})
    disk = metrics.get("disk", {}).get("percent")
    if disk is not None and disk >= thresholds.get("disk", 101):
        alerts.append({"metric":"disk.percent", "value": disk})
    adapters = (metrics.get("gpu") or {}).get("adapters") or []
    for g in adapters:
        ug = g.get("utilization_gpu")
        if ug is not None and ug >= thresholds.get("gpu", 101):
            alerts.append({"metric": f"gpu[{g.get('index')}].utilization_gpu", "value": ug})
    if alerts:
        return {"ts": now_ms(), "alerts": alerts}
    return None
