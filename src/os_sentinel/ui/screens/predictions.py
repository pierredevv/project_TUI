"""Predictions Screen — Show predictive analysis and risk assessment."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Label, Static

from os_sentinel.models.report import Prediction, RiskLevel, OptimizationRecommendation
from os_sentinel.ui.widgets.components import RiskBadge


class PredictionsScreen(Static):
    """Display predictions and optimization recommendations."""

    def compose(self) -> ComposeResult:
        yield Label("⬢ Motor Predictivo y Optimización", classes="screen-title")

        with Horizontal(classes="hbox"):
            yield Button("🔮 Ejecutar Análisis Predictivo", variant="primary", id="btn-predict")
            yield Label("  Estado: Esperando datos...", id="predict-status")

        with Vertical(classes="section-panel"):
            yield Label("╸ Predicciones de Riesgo", classes="section-title")
            yield DataTable(id="predict-table")

        with Vertical(classes="section-panel"):
            yield Label("╸ Recomendaciones de Optimización", classes="section-title")
            yield Label("Ejecute el análisis para ver recomendaciones.", id="optim-results")

    def on_mount(self) -> None:
        table = self.query_one("#predict-table", DataTable)
        for col in ["Métrica", "Actual", "Proyectado", "Riesgo", "Descripción"]:
            table.add_column(col)

    def update_predictions(self, predictions: list[Prediction]) -> None:
        risk_icons = {
            RiskLevel.LOW: "🟢 Bajo",
            RiskLevel.MEDIUM: "🟡 Medio",
            RiskLevel.HIGH: "🟠 Alto",
            RiskLevel.CRITICAL: "🔴 Crítico",
        }
        try:
            table = self.query_one("#predict-table", DataTable)
            table.clear()
            for p in predictions:
                table.add_row(
                    p.metric,
                    f"{p.current_value:.1f}%",
                    f"{p.projected_value:.1f}%",
                    risk_icons.get(p.risk_level, "❓"),
                    p.description[:60],
                )
            self.query_one("#predict-status", Label).update(
                f"  Estado: {len(predictions)} predicciones generadas ✅"
            )
        except Exception:
            pass

    def update_recommendations(self, recs: list[OptimizationRecommendation]) -> None:
        if not recs:
            try:
                self.query_one("#optim-results", Label).update(
                    "  ✅ No se detectaron optimizaciones necesarias. El sistema funciona correctamente."
                )
            except Exception:
                pass
            return

        lines = []
        for r in recs:
            lines.append(
                f"  {'🔧'} [{r.priority}] {r.title}\n"
                f"     {r.description}\n"
                f"     Acción: {r.action}\n"
                f"     Riesgo: {r.risk}\n"
            )
        try:
            self.query_one("#optim-results", Label).update("\n".join(lines))
        except Exception:
            pass
