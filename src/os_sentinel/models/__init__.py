"""Pydantic data models for system monitoring."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CPUInfo(BaseModel):
    """CPU usage snapshot."""
    percent_total: float = 0.0
    percent_per_core: list[float] = Field(default_factory=list)
    count_logical: int = 0
    count_physical: int = 0
    frequency_current: float = 0.0  # MHz
    frequency_max: float = 0.0
    load_avg_1: float = 0.0
    load_avg_5: float = 0.0
    load_avg_15: float = 0.0


class MemoryInfo(BaseModel):
    """RAM usage snapshot."""
    total: int = 0       # bytes
    available: int = 0
    used: int = 0
    percent: float = 0.0


class SwapInfo(BaseModel):
    """Swap usage snapshot."""
    total: int = 0
    used: int = 0
    free: int = 0
    percent: float = 0.0


class DiskInfo(BaseModel):
    """Disk usage for a single partition."""
    device: str = ""
    mountpoint: str = ""
    fstype: str = ""
    total: int = 0
    used: int = 0
    free: int = 0
    percent: float = 0.0


class NetworkInfo(BaseModel):
    """Network I/O snapshot."""
    bytes_sent: int = 0
    bytes_recv: int = 0
    packets_sent: int = 0
    packets_recv: int = 0
    # Rates (bytes/sec) – calculated from deltas
    send_rate: float = 0.0
    recv_rate: float = 0.0


class SystemInfo(BaseModel):
    """Static system information."""
    hostname: str = ""
    os_name: str = ""
    os_version: str = ""
    architecture: str = ""
    boot_time: Optional[datetime] = None
    uptime_seconds: float = 0.0
    users_count: int = 0
    python_version: str = ""


class SystemSnapshot(BaseModel):
    """Complete system state at a point in time."""
    timestamp: datetime = Field(default_factory=datetime.now)
    cpu: CPUInfo = CPUInfo()
    memory: MemoryInfo = MemoryInfo()
    swap: SwapInfo = SwapInfo()
    disks: list[DiskInfo] = Field(default_factory=list)
    network: NetworkInfo = NetworkInfo()
    system: SystemInfo = SystemInfo()
    process_count: int = 0
    thread_count: int = 0
