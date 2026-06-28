"""Process Monitor Service — List, sort, search, and inspect processes."""

from __future__ import annotations

from typing import Optional

import psutil

from os_sentinel.models.process import ProcessInfo


class ProcessMonitor:
    """Retrieves and manages process information."""

    def __init__(self) -> None:
        self._cache: list[ProcessInfo] = []

    def refresh(self) -> list[ProcessInfo]:
        """Collect current process list."""
        processes: list[ProcessInfo] = []
        attrs = [
            "pid", "name", "username", "status",
            "cpu_percent", "memory_percent", "memory_info",
            "num_threads", "nice", "create_time", "cmdline",
        ]
        for proc in psutil.process_iter(attrs):
            try:
                info = proc.info
                mem_info = info.get("memory_info")
                cmdline = info.get("cmdline") or []

                processes.append(ProcessInfo(
                    pid=info.get("pid", 0),
                    name=info.get("name", ""),
                    username=info.get("username", "") or "",
                    status=info.get("status", ""),
                    cpu_percent=info.get("cpu_percent", 0.0) or 0.0,
                    memory_percent=info.get("memory_percent", 0.0) or 0.0,
                    memory_rss=mem_info.rss if mem_info else 0,
                    num_threads=info.get("num_threads", 0) or 0,
                    nice=info.get("nice"),
                    create_time=info.get("create_time", 0.0) or 0.0,
                    cmdline=" ".join(cmdline) if isinstance(cmdline, list) else str(cmdline),
                ))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        self._cache = processes
        return processes

    @property
    def cached(self) -> list[ProcessInfo]:
        """Return the last collected process list."""
        return self._cache

    def search(self, query: str) -> list[ProcessInfo]:
        """Filter cached processes by name or PID."""
        q = query.lower().strip()
        if not q:
            return self._cache
        return [
            p for p in self._cache
            if q in p.name.lower() or q in str(p.pid)
        ]

    def sort_by(
        self,
        processes: Optional[list[ProcessInfo]] = None,
        key: str = "cpu_percent",
        reverse: bool = True,
    ) -> list[ProcessInfo]:
        """Sort process list by a given attribute."""
        data = processes if processes is not None else self._cache
        try:
            return sorted(data, key=lambda p: getattr(p, key, 0) or 0, reverse=reverse)
        except (AttributeError, TypeError):
            return data

    def get_process(self, pid: int) -> Optional[ProcessInfo]:
        """Get detailed info for a specific PID."""
        for p in self._cache:
            if p.pid == pid:
                return p
        return None

    @property
    def count(self) -> int:
        return len(self._cache)
