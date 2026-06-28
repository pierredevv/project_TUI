"""Dashboard Screen — Main system overview with real-time metrics."""

from __future__ import annotations

from datetime import datetime

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical, Grid
from textual.widgets import Label, Sparkline, Static

from os_sentinel.models import SystemSnapshot
from os_sentinel.ui.widgets.components import GaugeBar, MetricCard


def _fmt_bytes(b: int) -> str:
    """Format bytes to human-readable string."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(b) < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"


def _fmt_rate(bps: float) -> str:
    """Format bytes/sec to human-readable rate."""
    return _fmt_bytes(int(bps)) + "/s"


def _fmt_uptime(seconds: float) -> str:
    """Format seconds to days/hours/minutes."""
    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    mins = int((seconds % 3600) // 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    parts.append(f"{mins}m")
    return " ".join(parts)


class DashboardScreen(Static):
    """The main dashboard showing system overview."""

    def compose(self) -> ComposeResult:
        yield Label("⬢ Dashboard — Vista General del Sistema", classes="screen-title")

        # Top row: CPU, RAM, Swap, Disk
        with Horizontal(classes="hbox"):
            yield MetricCard(label="🖥️  CPU", value=0, id="dash-cpu")
            yield MetricCard(label="🧠 RAM", value=0, id="dash-ram")
            yield MetricCard(label="💾 Swap", value=0, id="dash-swap")
            yield MetricCard(label="📀 Disco", value=0, id="dash-disk")

        # Sparklines row
        with Horizontal(classes="hbox"):
            with Vertical(classes="section-panel"):
                yield Label("╸ CPU ─ Historial", classes="section-title")
                yield Sparkline([], id="spark-cpu")
            with Vertical(classes="section-panel"):
                yield Label("╸ RAM ─ Historial", classes="section-title")
                yield Sparkline([], id="spark-ram")

        # System info + Network
        with Horizontal(classes="hbox"):
            with Vertical(classes="section-panel"):
                yield Label("╸ Información del Sistema", classes="section-title")
                yield Label("", id="sys-info")
            with Vertical(classes="section-panel"):
                yield Label("╸ Red", classes="section-title")
                yield Label("", id="net-info")

        # Processes and alerts summary
        with Horizontal(classes="hbox"):
            with Vertical(classes="section-panel"):
                yield Label("╸ Resumen", classes="section-title")
                yield Label("", id="summary-info")
            with Vertical(classes="section-panel"):
                yield Label("╸ Alertas Recientes", classes="section-title")
                yield Label("Sin alertas", id="alerts-summary")

    def update_snapshot(self, snap: SystemSnapshot, alerts_count: int = 0) -> None:
        """Update all dashboard widgets with new data."""
        try:
            self.query_one("#dash-cpu", MetricCard).update_value(snap.cpu.percent_total)
            self.query_one("#dash-ram", MetricCard).update_value(snap.memory.percent)
            self.query_one("#dash-swap", MetricCard).update_value(snap.swap.percent)
            if snap.disks:
                self.query_one("#dash-disk", MetricCard).update_value(snap.disks[0].percent)
        except Exception:
            pass

        # System info
        try:
            info_lines = [
                f"  Hostname:      {snap.system.hostname}",
                f"  OS:            {snap.system.os_name} {snap.system.architecture}",
                f"  Uptime:        {_fmt_uptime(snap.system.uptime_seconds)}",
                f"  Usuarios:      {snap.system.users_count}",
                f"  Python:        {snap.system.python_version}",
                f"  CPU Cores:     {snap.cpu.count_physical}P / {snap.cpu.count_logical}L",
                f"  Frecuencia:    {snap.cpu.frequency_current:.0f} MHz",
            ]
            self.query_one("#sys-info", Label).update("\n".join(info_lines))
        except Exception:
            pass

        # Network
        try:
            net_lines = [
                f"  ↑ Enviado:     {_fmt_bytes(snap.network.bytes_sent)}",
                f"  ↓ Recibido:    {_fmt_bytes(snap.network.bytes_recv)}",
                f"  ↑ Tasa envío:  {_fmt_rate(snap.network.send_rate)}",
                f"  ↓ Tasa recep:  {_fmt_rate(snap.network.recv_rate)}",
                f"  📦 Paquetes ↑: {snap.network.packets_sent:,}",
                f"  📦 Paquetes ↓: {snap.network.packets_recv:,}",
            ]
            self.query_one("#net-info", Label).update("\n".join(net_lines))
        except Exception:
            pass

        # Summary
        try:
            mem_used = _fmt_bytes(snap.memory.used)
            mem_total = _fmt_bytes(snap.memory.total)
            summary_lines = [
                f"  Procesos:      {snap.process_count}",
                f"  Hilos:         {snap.thread_count}",
                f"  RAM:           {mem_used} / {mem_total}",
                f"  CPU Promedio:  {snap.cpu.percent_total:.1f}%",
            ]
            if snap.cpu.percent_per_core:
                core_str = " ".join(f"{c:.0f}%" for c in snap.cpu.percent_per_core[:8])
                summary_lines.append(f"  Cores:         {core_str}")
            self.query_one("#summary-info", Label).update("\n".join(summary_lines))
        except Exception:
            pass

        # Alerts summary
        try:
            if alerts_count > 0:
                self.query_one("#alerts-summary", Label).update(
                    f"  ⚠️  {alerts_count} alerta(s) activa(s)\n  Presione [6] para ver detalles"
                )
            else:
                self.query_one("#alerts-summary", Label).update("  ✅ Sin alertas activas")
        except Exception:
            pass

    def update_sparklines(self, cpu_hist: list[float], ram_hist: list[float]) -> None:
        """Update sparkline charts with history data."""
        try:
            if cpu_hist:
                self.query_one("#spark-cpu", Sparkline).data = cpu_hist
            if ram_hist:
                self.query_one("#spark-ram", Sparkline).data = ram_hist
        except Exception:
            pass
