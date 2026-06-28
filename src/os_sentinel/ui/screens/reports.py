"""Reports Screen — Generate and export reports."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Label, Static

from os_sentinel.models.report import ReportData
from os_sentinel.services.reporter import ReportGenerator


class ReportsScreen(Static):
    """Interface for generating system reports."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._generator = ReportGenerator()

    def compose(self) -> ComposeResult:
        yield Label("⬢ Generación de Reportes", classes="screen-title")

        with Vertical(classes="section-panel"):
            yield Label("╸ Generar Reporte del Estado Actual", classes="section-title")
            yield Label(
                "  El reporte incluirá:\n"
                "  • Estado actual del servidor\n"
                "  • Resultados de auditoría (si disponible)\n"
                "  • Predicciones de riesgo\n"
                "  • Recomendaciones de optimización\n"
                "  • Alertas recientes",
                id="report-desc",
            )
            with Horizontal(classes="hbox"):
                yield Button("📄 Generar Reporte", variant="primary", id="btn-gen-report")

        with Vertical(classes="section-panel"):
            yield Label("╸ Reportes Generados", classes="section-title")
            yield Label("  No se han generado reportes aún.", id="report-output")

    def generate_report(self, data: ReportData) -> None:
        """Generate reports from provided data."""
        try:
            results = self._generator.generate(data)
            lines = ["  ✅ Reportes generados exitosamente:\n"]
            for fmt, path in results.items():
                lines.append(f"  📁 {fmt.upper()}: {path}")
            self.query_one("#report-output", Label).update("\n".join(lines))
        except Exception as e:
            try:
                self.query_one("#report-output", Label).update(f"  ❌ Error: {e}")
            except Exception:
                pass
