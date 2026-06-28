"""Alerts Screen — View and manage system alerts."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Label, Static

from os_sentinel.models.alert import Alert, AlertLevel


class AlertsScreen(Static):
    """Display and manage system alerts."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        yield Label("⬢ Sistema de Alertas", classes="screen-title")

        with Horizontal(classes="hbox"):
            yield Button("✅ Reconocer Todas", id="btn-ack-all")
            yield Label("  Alertas activas: 0", id="alert-count")

        with Vertical(classes="section-panel"):
            yield Label("╸ Historial de Alertas", classes="section-title")
            yield DataTable(id="alerts-table")

        with Vertical(classes="section-panel"):
            yield Label("╸ Detalle de Alerta", classes="section-title")
            yield Label("Seleccione una alerta para ver detalles.", id="alert-detail")

    def on_mount(self) -> None:
        table = self.query_one("#alerts-table", DataTable)
        table.cursor_type = "row"
        for col in ["Hora", "Nivel", "Módulo", "Título", "Estado"]:
            table.add_column(col)

    def update_alerts(self, alerts: list[Alert]) -> None:
        """Refresh the alerts display."""
        level_icons = {
            AlertLevel.INFO: "🔵",
            AlertLevel.WARNING: "🟡",
            AlertLevel.CRITICAL: "🔴",
        }

        unack = sum(1 for a in alerts if not a.acknowledged)
        try:
            self.query_one("#alert-count", Label).update(f"  Alertas sin reconocer: {unack}")
        except Exception:
            pass

        try:
            table = self.query_one("#alerts-table", DataTable)
            table.clear()
            for a in alerts[:100]:
                icon = level_icons.get(a.level, "❓")
                status = "✅ Reconocida" if a.acknowledged else "⚠️ Activa"
                table.add_row(
                    a.timestamp.strftime("%H:%M:%S"),
                    f"{icon} {a.level.value.upper()}",
                    a.module,
                    a.title[:40],
                    status,
                )
        except Exception:
            pass

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        # This will be connected to alert data in app.py
        pass

    def show_alert_detail(self, alert: Alert) -> None:
        detail = (
            f"  Hora:          {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"  Nivel:         {alert.level.value.upper()}\n"
            f"  Módulo:        {alert.module}\n"
            f"  ────────────────────────────────\n"
            f"  Título:        {alert.title}\n"
            f"  Descripción:   {alert.description}\n"
            f"  Explicación:   {alert.explanation}\n"
            f"  Sugerencia:    {alert.suggestion}\n"
            f"  Valor:         {alert.metric_value:.1f}\n"
            f"  Umbral:        {alert.threshold:.1f}"
        )
        try:
            self.query_one("#alert-detail", Label).update(detail)
        except Exception:
            pass
