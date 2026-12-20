import time
from pathlib import Path
import psutil


class SystemMonitor:
    def __init__(self):
        self.previous = None
        psutil.cpu_percent()

    def sample(self):
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(Path.home().anchor or '/')
        battery = psutil.sensors_battery()
        counters = psutil.net_io_counters()
        now = time.monotonic()
        upload = download = 0.0
        if self.previous and counters:
            then, sent, received = self.previous
            elapsed = max(now - then, 0.001)
            upload = max(0, counters.bytes_sent - sent) / elapsed
            download = max(0, counters.bytes_recv - received) / elapsed
        if counters:
            self.previous = now, counters.bytes_sent, counters.bytes_recv
        return dict(cpu=psutil.cpu_percent(), ram=memory.percent,
                    available=memory.available, disk=disk.percent,
                    battery=battery.percent if battery else None,
                    plugged=battery.power_plugged if battery else None,
                    upload=upload, download=download,
                    network_up=any(s.isup for s in psutil.net_if_stats().values() if s is not None))


def size_text(value):
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if value < 1024 or unit == 'TB':
            return f'{value:.1f} {unit}'
        value /= 1024

