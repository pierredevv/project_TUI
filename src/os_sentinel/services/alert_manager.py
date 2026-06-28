"""Alert Manager — Generates and tracks system alerts."""

from __future__ import annotations

import uuid
from collections import deque
from datetime import datetime

from os_sentinel.config import get_config
from os_sentinel.models import SystemSnapshot
from os_sentinel.models.alert import Alert, AlertLevel


class AlertManager:
    """Evaluates system state against thresholds and produces alerts."""

    def __init__(self, max_alerts: int = 200) -> None:
        self._alerts: deque[Alert] = deque(maxlen=max_alerts)

    @property
    def alerts(self) -> list[Alert]:
        return list(self._alerts)

    @property
    def unacknowledged(self) -> list[Alert]:
        return [a for a in self._alerts if not a.acknowledged]

    def acknowledge(self, alert_id: str) -> None:
        for a in self._alerts:
            if a.id == alert_id:
                a.acknowledged = True
                break

    def acknowledge_all(self) -> None:
        for a in self._alerts:
            a.acknowledged = True

    def evaluate(self, snapshot: SystemSnapshot) -> list[Alert]:
        """Check snapshot against thresholds and generate alerts."""
        cfg = get_config().thresholds
        new_alerts: list[Alert] = []

        # CPU
        cpu = snapshot.cpu.percent_total
        if cpu >= cfg.cpu.critical:
            new_alerts.append(self._make_alert(
                AlertLevel.CRITICAL, "Monitor", "CPU en nivel crítico",
                f"Uso de CPU al {cpu:.1f}%, superando el umbral crítico de {cfg.cpu.critical}%.",
                "El exceso de uso de CPU puede causar que los procesos se ralenticen significativamente.",
                "Revisar procesos activos y considerar detener tareas no esenciales.",
                cpu, cfg.cpu.critical,
            ))
        elif cpu >= cfg.cpu.warning:
            new_alerts.append(self._make_alert(
                AlertLevel.WARNING, "Monitor", "CPU en nivel de advertencia",
                f"Uso de CPU al {cpu:.1f}%, superando el umbral de {cfg.cpu.warning}%.",
                "La carga de CPU está elevándose. Podría afectar el rendimiento.",
                "Monitorear la evolución y preparar acciones correctivas.",
                cpu, cfg.cpu.warning,
            ))

        # RAM
        ram = snapshot.memory.percent
        if ram >= cfg.ram.critical:
            new_alerts.append(self._make_alert(
                AlertLevel.CRITICAL, "Monitor", "Memoria RAM en nivel crítico",
                f"RAM al {ram:.1f}%, umbral crítico {cfg.ram.critical}%.",
                "El sistema podría recurrir al swap excesivamente o terminar procesos.",
                "Liberar memoria cerrando aplicaciones no esenciales.",
                ram, cfg.ram.critical,
            ))
        elif ram >= cfg.ram.warning:
            new_alerts.append(self._make_alert(
                AlertLevel.WARNING, "Monitor", "Memoria RAM elevada",
                f"RAM al {ram:.1f}%, umbral {cfg.ram.warning}%.",
                "La memoria disponible se está reduciendo.",
                "Identificar procesos con mayor consumo de memoria.",
                ram, cfg.ram.warning,
            ))

        # Disk
        for disk in snapshot.disks:
            if disk.percent >= cfg.disk.critical:
                new_alerts.append(self._make_alert(
                    AlertLevel.CRITICAL, "Monitor", f"Disco {disk.mountpoint} casi lleno",
                    f"Disco al {disk.percent:.1f}%.", "Riesgo de fallo por falta de espacio.",
                    "Liberar espacio inmediatamente.", disk.percent, cfg.disk.critical,
                ))

        # Swap
        swap = snapshot.swap.percent
        if swap >= cfg.swap.critical:
            new_alerts.append(self._make_alert(
                AlertLevel.CRITICAL, "Monitor", "Swap en nivel crítico",
                f"Swap al {swap:.1f}%.", "Rendimiento degradado por acceso a disco.",
                "Agregar RAM o reducir carga.", swap, cfg.swap.critical,
            ))

        for alert in new_alerts:
            self._alerts.appendleft(alert)
        return new_alerts

    @staticmethod
    def _make_alert(level, module, title, desc, explanation, suggestion, value, threshold):
        return Alert(
            id=str(uuid.uuid4())[:8], timestamp=datetime.now(),
            level=level, module=module, title=title, description=desc,
            explanation=explanation, suggestion=suggestion,
            metric_value=value, threshold=threshold,
        )
