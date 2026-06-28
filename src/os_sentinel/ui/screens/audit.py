"""Audit Screen — Run and display operational audits."""

from __future__ import annotations

from typing import Optional

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Label, Static

from os_sentinel.models.audit import AuditReport, AuditSeverity
from os_sentinel.services.auditor import AuditEngine
from os_sentinel.ui.widgets.components import GaugeBar


class AuditScreen(Static):
    """Audit interface showing system health findings."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._engine = AuditEngine()
        self._report: Optional[AuditReport] = None

    def compose(self) -> ComposeResult:
        yield Label("⬢ Auditoría Operativa", classes="screen-title")

        with Horizontal(classes="hbox"):
            yield Button("🔍 Ejecutar Auditoría Completa", variant="primary", id="btn-audit")
            yield Label("  Estado: Listo", id="audit-status")

        with Horizontal(classes="hbox"):
            with Vertical(classes="section-panel"):
                yield Label("╸ Puntuación de Salud", classes="section-title")
                yield Label("──", id="audit-score")
                yield GaugeBar(100, id="audit-gauge")
            with Vertical(classes="section-panel"):
                yield Label("╸ Resumen", classes="section-title")
                yield Label("Ejecute una auditoría para ver resultados.", id="audit-summary")

        with Vertical(classes="section-panel"):
            yield Label("╸ Hallazgos", classes="section-title")
            yield DataTable(id="audit-table")

        with Vertical(classes="section-panel"):
            yield Label("╸ Detalle del Hallazgo Seleccionado", classes="section-title")
            yield Label("Seleccione un hallazgo para ver detalles.", id="audit-detail")

    def on_mount(self) -> None:
        table = self.query_one("#audit-table", DataTable)
        table.cursor_type = "row"
        for col in ["#", "Severidad", "Categoría", "Título", "Estado"]:
            table.add_column(col)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-audit":
            self._run_audit()

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if not self._report:
            return
        idx = event.cursor_row
        if 0 <= idx < len(self._report.findings):
            f = self._report.findings[idx]
            detail = (
                f"  Título:         {f.title}\n"
                f"  Categoría:      {f.category.value}\n"
                f"  Severidad:      {f.severity.value.upper()}\n"
                f"  ────────────────────────────────\n"
                f"  Descripción:    {f.description}\n"
                f"  Impacto:        {f.impact}\n"
                f"  Recomendación:  {f.recommendation}\n"
                f"  Estado:         {f.status}"
            )
            try:
                self.query_one("#audit-detail", Label).update(detail)
            except Exception:
                pass

    def _run_audit(self) -> None:
        try:
            self.query_one("#audit-status", Label).update("  Estado: Ejecutando auditoría...")
        except Exception:
            pass

        self._report = self._engine.run_full_audit()
        self._display_results()

    def _display_results(self) -> None:
        if not self._report:
            return

        r = self._report
        sev_icons = {
            AuditSeverity.CRITICAL: "🔴",
            AuditSeverity.HIGH: "🟠",
            AuditSeverity.MEDIUM: "🟡",
            AuditSeverity.LOW: "🟢",
            AuditSeverity.INFO: "🔵",
        }

        try:
            self.query_one("#audit-score", Label).update(
                f"  {'🛡️'} Puntuación: {r.score:.0f}/100  |  Duración: {r.duration_seconds:.2f}s"
            )
            self.query_one("#audit-gauge", GaugeBar).update_value(r.score)
            self.query_one("#audit-status", Label).update("  Estado: Completada ✅")

            summary = (
                f"  Total hallazgos: {len(r.findings)}\n"
                f"  🔴 Críticos: {r.critical_count}  |  🟠 Altos: {r.high_count}\n"
                f"  🟡 Medios:   {r.medium_count}   |  🟢 Bajos: {r.low_count}"
            )
            self.query_one("#audit-summary", Label).update(summary)
        except Exception:
            pass

        try:
            table = self.query_one("#audit-table", DataTable)
            table.clear()
            for i, f in enumerate(r.findings):
                icon = sev_icons.get(f.severity, "❓")
                table.add_row(
                    str(i + 1),
                    f"{icon} {f.severity.value.upper()}",
                    f.category.value.title(),
                    f.title[:50],
                    f.status,
                )
        except Exception:
            pass

    def get_report(self) -> Optional[AuditReport]:
        return self._report
