"""Pydantic data models for process monitoring."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ProcessInfo(BaseModel):
    """Information about a single running process."""
    pid: int = 0
    name: str = ""
    username: str = ""
    status: str = ""
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    memory_rss: int = 0         # bytes
    num_threads: int = 0
    nice: Optional[int] = None  # priority
    create_time: float = 0.0    # timestamp
    cmdline: str = ""
