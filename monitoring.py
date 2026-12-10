#!/usr/bin/env python3
import json
import os
import time
from datetime import datetime


def get_load_average() -> dict:
    """Читает Load Average за 1, 5 и 15 минут из /proc/loadavg."""
    with open("/proc/loadavg", "r", encoding="utf-8") as f:
        parts = f.read().split()
    return {
        "load_avg_1m": float(parts[0]),
        "load_avg_5m": float(parts[1]),
        "load_avg_15m": float(parts[2]),
    }


def get_memory_metrics() -> dict:
    """Читает общую, свободную и доступную оперативную память (в МБ) из /proc/meminfo."""
    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            key, val = line.split(":", 1)
            meminfo[key] = int(val.strip().split()[0])  # значения в кБ

    mem_total_mb = round(meminfo["MemTotal"] / 1024, 2)
    mem_available_mb = round(meminfo["MemAvailable"] / 1024, 2)
    mem_used_percent = round(
        (1 - meminfo["MemAvailable"] / meminfo["MemTotal"]) * 100, 2
    )

    return {
        "mem_total_mb": mem_total_mb,
        "mem_available_mb": mem_available_mb,
        "mem_used_percent": mem_used_percent,
    }


def get_uptime_seconds() -> int:
    """Читает время непрерывной работы системы (в секундах) из /proc/uptime."""
    with open("/proc/uptime", "r", encoding="utf-8") as f:
        uptime_str = f.read().split()[0]
    return int(float(uptime_str))


def get_process_stats() -> dict:
    """Читает количество запущенных процессов и общее число переключений контекста из /proc/stat."""
    stats = {}
    with open("/proc/stat", "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("procs_running "):
                stats["procs_running"] = int(line.split()[1])
            elif line.startswith("ctxt "):
                stats["context_switches"] = int(line.split()[1])
    return stats


def collect_metrics() -> dict:
    """Собирает все метрики в единый словарь с unix timestamp."""
    metrics = {"timestamp": int(time.time())}
    metrics.update(get_load_average())
    metrics.update(get_memory_metrics())
    metrics["uptime_sec"] = get_uptime_seconds()
    metrics.update(get_process_stats())
    return metrics


def main() -> None:
    log_dir = "/var/log"
    date_prefix = datetime.now().strftime("%y-%m-%d")
    log_file = os.path.join(log_dir, f"{date_prefix}-awesome-monitoring.log")

    data = collect_metrics()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")


if __name__ == "__main__":
    main()
