"""Predictive Engine — Trend analysis and risk assessment."""

from __future__ import annotations

import uuid
from datetime import datetime

from os_sentinel.config import get_config
from os_sentinel.models import SystemSnapshot
from os_sentinel.models.report import Prediction, RiskLevel


class PredictiveEngine:
    """Analyzes trends from system snapshots and estimates future risks."""

    def analyze(self, history: list[SystemSnapshot]) -> list[Prediction]:
        """Generate predictions based on snapshot history."""
        if len(history) < 3:
            return []
        predictions: list[Prediction] = []
        cfg = get_config().thresholds

        predictions.append(self._predict_cpu(history, cfg.cpu.warning, cfg.cpu.critical))
        predictions.append(self._predict_ram(history, cfg.ram.warning, cfg.ram.critical))
        predictions.append(self._predict_swap(history, cfg.swap.warning, cfg.swap.critical))
        for disk in history[-1].disks:
            predictions.append(self._predict_disk(history, disk.mountpoint, cfg.disk.warning, cfg.disk.critical))

        return [p for p in predictions if p is not None]

    def _predict_cpu(self, history, warn, crit) -> Prediction:
        values = [s.cpu.percent_total for s in history[-10:]]
        return self._assess("CPU", values, warn, crit, "Uso de CPU")

    def _predict_ram(self, history, warn, crit) -> Prediction:
        values = [s.memory.percent for s in history[-10:]]
        return self._assess("RAM", values, warn, crit, "Uso de memoria RAM")

    def _predict_swap(self, history, warn, crit) -> Prediction:
        values = [s.swap.percent for s in history[-10:]]
        return self._assess("Swap", values, warn, crit, "Uso de Swap")

    def _predict_disk(self, history, mount, warn, crit) -> Prediction:
        values = []
        for s in history[-10:]:
            for d in s.disks:
                if d.mountpoint == mount:
                    values.append(d.percent)
                    break
        if not values:
            return Prediction(metric=f"disk_{mount}", risk_level=RiskLevel.LOW)
        return self._assess(f"Disco ({mount})", values, warn, crit, f"Uso de disco en {mount}")

    @staticmethod
    def _assess(metric: str, values: list[float], warn: int, crit: int, label: str) -> Prediction:
        current = values[-1] if values else 0
        avg = sum(values) / len(values) if values else 0
        trend = values[-1] - values[0] if len(values) > 1 else 0
        projected = min(100.0, current + trend * 0.5)

        if projected >= crit:
            risk = RiskLevel.CRITICAL
            score = 90
            desc = f"Si la tendencia continúa, {label} podría alcanzar niveles críticos ({projected:.1f}%)."
            rec = f"Se recomienda tomar acción inmediata para reducir el uso de {metric}."
        elif projected >= warn:
            risk = RiskLevel.HIGH
            score = 70
            desc = f"La tendencia actual sugiere que {label} podría superar el umbral de advertencia ({projected:.1f}%)."
            rec = f"Monitorear de cerca y considerar optimizar el uso de {metric}."
        elif trend > 5:
            risk = RiskLevel.MEDIUM
            score = 40
            desc = f"{label} muestra una tendencia ascendente ({trend:+.1f}%). Valor actual: {current:.1f}%."
            rec = f"Mantener vigilancia sobre {metric}."
        else:
            risk = RiskLevel.LOW
            score = 10
            desc = f"{label} se mantiene estable. Valor actual: {current:.1f}%."
            rec = "No se requiere acción."

        return Prediction(
            id=str(uuid.uuid4())[:8], metric=metric, current_value=current,
            projected_value=projected, risk_level=risk, risk_score=score,
            description=desc, timeframe="próximos 5-10 minutos", recommendation=rec,
            timestamp=datetime.now(),
        )
