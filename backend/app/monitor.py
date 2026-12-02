
import os
import time

import psutil


# Capture the initial CPU reading so subsequent readings are meaningful.
psutil.cpu_percent(interval=None)

BOOT_TIME = psutil.boot_time()


def get_temperature():
    """Return the first available CPU-related temperature."""

    try:
        temperatures = psutil.sensors_temperatures()

        for sensor_name, readings in temperatures.items():
            for reading in readings:
                label = (reading.label or sensor_name).lower()

                if any(term in label for term in ("cpu", "core", "package")):
                    if reading.current is not None:
                        return round(reading.current, 1)

        # Fall back to the first available sensor.
        for readings in temperatures.values():
            for reading in readings:
                if reading.current is not None:
                    return round(reading.current, 1)

    except (AttributeError, OSError):
        pass

    return None


def get_system_metrics():
    """Collect current Linux system metrics."""

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    network = psutil.net_io_counters()

    load_average = os.getloadavg()

    return {
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory": {
            "total": memory.total,
            "used": memory.used,
            "available": memory.available,
            "percent": memory.percent,
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        },
        "temperature": get_temperature(),
        "network": {
            "bytes_sent": network.bytes_sent,
            "bytes_received": network.bytes_recv,
            "packets_sent": network.packets_sent,
            "packets_received": network.packets_recv,
        },
        "uptime_seconds": int(time.time() - BOOT_TIME),
        "load_average": {
            "1_minute": load_average[0],
            "5_minutes": load_average[1],
            "15_minutes": load_average[2],
        },
    }


def get_running_processes(limit=10):
    """Return the top processes by CPU usage."""

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_percent", "cpu_percent"]
    ):
        try:
            info = process.info

            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "username": info["username"] or "Unknown",
                "memory_percent": round(info["memory_percent"] or 0, 2),
                "cpu_percent": round(info["cpu_percent"] or 0, 2),
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    processes.sort(
        key=lambda process: process["cpu_percent"],
        reverse=True
    )

    return processes[:limit]
