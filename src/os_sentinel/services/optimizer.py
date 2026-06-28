"""Optimization Engine — Generates actionable recommendations."""

from __future__ import annotations

import uuid
from datetime import datetime

from os_sentinel.models import SystemSnapshot
from os_sentinel.models.report import OptimizationRecommendation


class OptimizationEngine:
    """Analyzes system state and produces optimization recommendations."""

    def analyze(self, snapshot: SystemSnapshot) -> list[OptimizationRecommendation]:
        recs: list[OptimizationRecommendation] = []
        recs.extend(self._cpu_recs(snapshot))
        recs.extend(self._memory_recs(snapshot))
        recs.extend(self._disk_recs(snapshot))
        recs.extend(self._swap_recs(snapshot))
        return recs

    def _cpu_recs(self, snap: SystemSnapshot) -> list[OptimizationRecommendation]:
        recs = []
        if snap.cpu.percent_total > 85:
            recs.append(OptimizationRecommendation(
                id=str(uuid.uuid4())[:8], category="CPU",
                title="Reducir carga de CPU",
                description=f"CPU al {snap.cpu.percent_total:.1f}%. Se recomienda identificar procesos intensivos.",
                impact="Mejora la responsividad general del sistema.",
                priority=1, action="Identificar y reducir prioridad de procesos con alto consumo de CPU.",
                risk="Bajo — no modifica el sistema automáticamente.",
            ))
        elif snap.cpu.percent_total > 70:
            recs.append(OptimizationRecommendation(
                id=str(uuid.uuid4())[:8], category="CPU",
                title="Monitorear carga de CPU",
                description=f"CPU al {snap.cpu.percent_total:.1f}%. Cercano al umbral de advertencia.",
                impact="Previene degradación futura.", priority=3,
                action="Revisar la lista de procesos y verificar que no haya tareas innecesarias.",
                risk="Ninguno.",
            ))
        return recs

    def _memory_recs(self, snap: SystemSnapshot) -> list[OptimizationRecommendation]:
        recs = []
        if snap.memory.percent > 85:
            recs.append(OptimizationRecommendation(
                id=str(uuid.uuid4())[:8], category="Memoria",
                title="Liberar memoria RAM",
                description=f"RAM al {snap.memory.percent:.1f}%. Memoria disponible limitada.",
                impact="Evita el uso excesivo de swap y la degradación del rendimiento.",
                priority=1, action="Cerrar aplicaciones no esenciales o reiniciar servicios con fugas de memoria.",
                risk="Bajo — cerrar procesos puede interrumpir servicios.",
            ))
        return recs

    def _disk_recs(self, snap: SystemSnapshot) -> list[OptimizationRecommendation]:
        recs = []
        for disk in snap.disks:
            if disk.percent > 90:
                recs.append(OptimizationRecommendation(
                    id=str(uuid.uuid4())[:8], category="Disco",
                    title=f"Liberar espacio en {disk.mountpoint}",
                    description=f"Disco al {disk.percent:.1f}%. Solo {disk.free/(1024**3):.1f} GB libres.",
                    impact="Previene fallos por falta de espacio.",
                    priority=2, action="Eliminar archivos temporales, logs antiguos o datos innecesarios.",
                    risk="Bajo — solo eliminar archivos prescindibles.",
                ))
        return recs

    def _swap_recs(self, snap: SystemSnapshot) -> list[OptimizationRecommendation]:
        recs = []
        if snap.swap.percent > 50:
            recs.append(OptimizationRecommendation(
                id=str(uuid.uuid4())[:8], category="Swap",
                title="Reducir uso de Swap",
                description=f"Swap al {snap.swap.percent:.1f}%. Indica posible insuficiencia de RAM.",
                impact="Acceder a swap es ~100x más lento que RAM.",
                priority=2, action="Agregar más RAM física o reducir la carga de procesos.",
                risk="Medio — agregar RAM requiere intervención física.",
            ))
        return recs
