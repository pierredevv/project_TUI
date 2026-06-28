"""System Monitor Service — Real-time system metrics via psutil."""

from __future__ import annotations

import platform
import sys
import time
from collections import deque
from datetime import datetime
from typing import Optional

import psutil

from os_sentinel.config import get_config
from os_sentinel.models import (
    CPUInfo,
    DiskInfo,
    MemoryInfo,
    NetworkInfo,
    SwapInfo,
    SystemInfo,
    SystemSnapshot,
)


class SystemMonitor:
    """Collects real-time system metrics using psutil.

    Maintains a rolling history of snapshots for sparkline / trend display.
    """

    def __init__(self) -> None:
        cfg = get_config()
        self._history_len = cfg.monitor.history_points
        self._history: deque[SystemSnapshot] = deque(maxlen=self._history_len)

        # For network rate calculation
        self._prev_net: Optional[psutil._common.snetio] = None
        self._prev_net_time: Optional[float] = None

        # Pre-read static info once
        self._system_info = self._read_system_info()

        # Warm up cpu_percent (first call is always 0)
        psutil.cpu_percent(interval=None, percpu=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def snapshot(self) -> SystemSnapshot:
        """Collect a full system snapshot and append to history."""
        snap = SystemSnapshot(
            timestamp=datetime.now(),
            cpu=self._read_cpu(),
            memory=self._read_memory(),
            swap=self._read_swap(),
            disks=self._read_disks(),
            network=self._read_network(),
            system=self._system_info,
            process_count=len(psutil.pids()),
            thread_count=self._count_threads(),
        )
        # Refresh uptime
        snap.system.uptime_seconds = time.time() - psutil.boot_time()
        snap.system.users_count = len(psutil.users())
        self._history.append(snap)
        return snap

    @property
    def history(self) -> list[SystemSnapshot]:
        """Return the snapshot history as a list."""
        return list(self._history)

    def cpu_history(self) -> list[float]:
        """Return CPU percent history for sparkline."""
        return [s.cpu.percent_total for s in self._history]

    def ram_history(self) -> list[float]:
        """Return RAM percent history."""
        return [s.memory.percent for s in self._history]

    def net_sent_history(self) -> list[float]:
        """Return network send rate history."""
        return [s.network.send_rate for s in self._history]

    def net_recv_history(self) -> list[float]:
        """Return network receive rate history."""
        return [s.network.recv_rate for s in self._history]

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _read_cpu(self) -> CPUInfo:
        freq = psutil.cpu_freq()
        per_core = psutil.cpu_percent(interval=None, percpu=True)

        # Load average: available on Unix, not on Windows
        try:
            load = psutil.getloadavg()
        except (AttributeError, OSError, RuntimeError):
            load = (0.0, 0.0, 0.0)

        return CPUInfo(
            percent_total=psutil.cpu_percent(interval=None),
            percent_per_core=per_core,
            count_logical=psutil.cpu_count(logical=True) or 1,
            count_physical=psutil.cpu_count(logical=False) or 1,
            frequency_current=freq.current if freq else 0.0,
            frequency_max=freq.max if freq else 0.0,
            load_avg_1=load[0],
            load_avg_5=load[1],
            load_avg_15=load[2],
        )

    @staticmethod
    def _read_memory() -> MemoryInfo:
        vm = psutil.virtual_memory()
        return MemoryInfo(
            total=vm.total,
            available=vm.available,
            used=vm.used,
            percent=vm.percent,
        )

    @staticmethod
    def _read_swap() -> SwapInfo:
        try:
            sw = psutil.swap_memory()
            return SwapInfo(
                total=sw.total,
                used=sw.used,
                free=sw.free,
                percent=sw.percent,
            )
        except (RuntimeError, OSError):
            return SwapInfo()

    @staticmethod
    def _read_disks() -> list[DiskInfo]:
        result: list[DiskInfo] = []
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                result.append(DiskInfo(
                    device=part.device,
                    mountpoint=part.mountpoint,
                    fstype=part.fstype,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent,
                ))
            except (PermissionError, OSError):
                continue
        return result

    def _read_network(self) -> NetworkInfo:
        counters = psutil.net_io_counters()
        now = time.time()
        send_rate = 0.0
        recv_rate = 0.0

        if self._prev_net is not None and self._prev_net_time is not None:
            dt = now - self._prev_net_time
            if dt > 0:
                send_rate = (counters.bytes_sent - self._prev_net.bytes_sent) / dt
                recv_rate = (counters.bytes_recv - self._prev_net.bytes_recv) / dt

        self._prev_net = counters
        self._prev_net_time = now

        return NetworkInfo(
            bytes_sent=counters.bytes_sent,
            bytes_recv=counters.bytes_recv,
            packets_sent=counters.packets_sent,
            packets_recv=counters.packets_recv,
            send_rate=max(0.0, send_rate),
            recv_rate=max(0.0, recv_rate),
        )

    def _read_system_info(self) -> SystemInfo:
        uname = platform.uname()
        return SystemInfo(
            hostname=uname.node,
            os_name=uname.system,
            os_version=uname.version,
            architecture=uname.machine,
            boot_time=datetime.fromtimestamp(psutil.boot_time()),
            uptime_seconds=time.time() - psutil.boot_time(),
            users_count=len(psutil.users()),
            python_version=sys.version.split()[0],
        )

    @staticmethod
    def _count_threads() -> int:
        total = 0
        for proc in psutil.process_iter(["num_threads"]):
            try:
                nt = proc.info.get("num_threads", 0)
                if nt:
                    total += nt
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return total
