"""Audit Engine — Operational security and performance auditing."""

from __future__ import annotations

import os
import platform
import socket
import time
import uuid
from datetime import datetime
from pathlib import Path

import psutil

from os_sentinel.config import get_config
from os_sentinel.models.audit import AuditCategory, AuditFinding, AuditReport, AuditSeverity


class AuditEngine:
    """Performs operational audits on the system."""

    def run_full_audit(self) -> AuditReport:
        """Execute all configured audit checks."""
        start = time.time()
        cfg = get_config().audit
        findings: list[AuditFinding] = []

        findings.extend(self._check_high_cpu_processes())
        findings.extend(self._check_high_memory_processes())
        findings.extend(self._check_disk_space())
        if cfg.check_temp_files:
            findings.extend(self._check_temp_files())
        if cfg.check_open_ports:
            findings.extend(self._check_open_ports())
        if cfg.check_high_privilege:
            findings.extend(self._check_privileged_users())
        findings.extend(self._check_swap_usage())
        findings.extend(self._check_uptime())
        findings.extend(self._check_zombie_processes())

        score = self._calculate_score(findings)
        return AuditReport(
            timestamp=datetime.now(), findings=findings,
            score=score, duration_seconds=round(time.time() - start, 2),
        )

    def _check_high_cpu_processes(self) -> list[AuditFinding]:
        findings = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent"]):
            try:
                cpu = proc.info.get("cpu_percent", 0) or 0
                if cpu > 50:
                    findings.append(AuditFinding(
                        id=str(uuid.uuid4())[:8], title=f"Proceso con alto uso de CPU: {proc.info['name']}",
                        category=AuditCategory.PERFORMANCE, severity=AuditSeverity.HIGH if cpu > 80 else AuditSeverity.MEDIUM,
                        description=f"PID {proc.info['pid']} ({proc.info['name']}) usa {cpu:.1f}% CPU.",
                        impact="Puede causar degradación del rendimiento general.",
                        recommendation="Evaluar si el proceso es necesario o reducir su prioridad.",
                        details=f"CPU: {cpu:.1f}%",
                    ))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return findings

    def _check_high_memory_processes(self) -> list[AuditFinding]:
        findings = []
        for proc in psutil.process_iter(["pid", "name", "memory_percent"]):
            try:
                mem = proc.info.get("memory_percent", 0) or 0
                if mem > 15:
                    findings.append(AuditFinding(
                        id=str(uuid.uuid4())[:8], title=f"Proceso con alto uso de RAM: {proc.info['name']}",
                        category=AuditCategory.PERFORMANCE, severity=AuditSeverity.MEDIUM,
                        description=f"PID {proc.info['pid']} ({proc.info['name']}) usa {mem:.1f}% RAM.",
                        impact="Reduce la memoria disponible para otros procesos.",
                        recommendation="Verificar si hay fugas de memoria o considerar reiniciar el servicio.",
                    ))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return findings

    def _check_disk_space(self) -> list[AuditFinding]:
        findings = []
        cfg = get_config().thresholds
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                if usage.percent >= cfg.disk.critical:
                    sev = AuditSeverity.CRITICAL
                elif usage.percent >= cfg.disk.warning:
                    sev = AuditSeverity.HIGH
                else:
                    continue
                findings.append(AuditFinding(
                    id=str(uuid.uuid4())[:8], title=f"Espacio en disco bajo: {part.mountpoint}",
                    category=AuditCategory.RESOURCES, severity=sev,
                    description=f"Disco {part.mountpoint} al {usage.percent}% de capacidad.",
                    impact="Riesgo de fallo del sistema por falta de espacio.",
                    recommendation="Liberar espacio eliminando archivos innecesarios o ampliar el disco.",
                    details=f"Libre: {usage.free / (1024**3):.1f} GB",
                ))
            except (PermissionError, OSError):
                continue
        return findings

    def _check_temp_files(self) -> list[AuditFinding]:
        findings = []
        temp_dirs = [os.environ.get("TEMP", "/tmp"), os.environ.get("TMP", "/tmp")]
        for td in set(temp_dirs):
            try:
                p = Path(td)
                if not p.exists():
                    continue
                total = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
                mb = total / (1024 * 1024)
                threshold = get_config().audit.temp_threshold_mb
                if mb > threshold:
                    findings.append(AuditFinding(
                        id=str(uuid.uuid4())[:8], title="Archivos temporales excesivos",
                        category=AuditCategory.RESOURCES, severity=AuditSeverity.MEDIUM,
                        description=f"Directorio temporal {td} contiene {mb:.0f} MB.",
                        impact="Ocupa espacio innecesariamente.",
                        recommendation="Limpiar archivos temporales antiguos.",
                    ))
            except (PermissionError, OSError):
                continue
        return findings

    def _check_open_ports(self) -> list[AuditFinding]:
        findings = []
        connections = psutil.net_connections(kind="inet")
        listening = [c for c in connections if c.status == "LISTEN"]
        well_known_risky = {21: "FTP", 23: "Telnet", 3389: "RDP", 5900: "VNC"}
        for conn in listening:
            port = conn.laddr.port
            if port in well_known_risky:
                findings.append(AuditFinding(
                    id=str(uuid.uuid4())[:8], title=f"Puerto potencialmente inseguro abierto: {port} ({well_known_risky[port]})",
                    category=AuditCategory.SECURITY, severity=AuditSeverity.HIGH,
                    description=f"Se detectó el servicio {well_known_risky[port]} escuchando en puerto {port}.",
                    impact="Puede representar un riesgo de seguridad.",
                    recommendation=f"Verificar si {well_known_risky[port]} es necesario. Considerar deshabilitarlo.",
                ))
        if len(listening) > 20:
            findings.append(AuditFinding(
                id=str(uuid.uuid4())[:8], title="Cantidad elevada de puertos abiertos",
                category=AuditCategory.SECURITY, severity=AuditSeverity.MEDIUM,
                description=f"Se detectaron {len(listening)} puertos en estado LISTEN.",
                impact="Aumenta la superficie de ataque.", recommendation="Revisar y cerrar servicios innecesarios.",
            ))
        return findings

    def _check_privileged_users(self) -> list[AuditFinding]:
        findings = []
        users = psutil.users()
        if len(users) > 3:
            findings.append(AuditFinding(
                id=str(uuid.uuid4())[:8], title="Múltiples usuarios conectados",
                category=AuditCategory.SECURITY, severity=AuditSeverity.LOW,
                description=f"Hay {len(users)} usuarios conectados al sistema.",
                impact="Cada sesión activa consume recursos.", recommendation="Verificar que todas las sesiones sean legítimas.",
            ))
        return findings

    def _check_swap_usage(self) -> list[AuditFinding]:
        findings = []
        try:
            swap = psutil.swap_memory()
        except (RuntimeError, OSError):
            return findings
        if swap.percent > 50:
            sev = AuditSeverity.HIGH if swap.percent > 80 else AuditSeverity.MEDIUM
            findings.append(AuditFinding(
                id=str(uuid.uuid4())[:8], title="Uso elevado de Swap",
                category=AuditCategory.PERFORMANCE, severity=sev,
                description=f"Swap al {swap.percent}%. Puede indicar memoria RAM insuficiente.",
                impact="El acceso a swap es significativamente más lento que RAM.",
                recommendation="Considerar agregar más RAM o reducir la carga de procesos.",
            ))
        return findings

    def _check_uptime(self) -> list[AuditFinding]:
        findings = []
        uptime = time.time() - psutil.boot_time()
        days = uptime / 86400
        if days > 30:
            findings.append(AuditFinding(
                id=str(uuid.uuid4())[:8], title="Sistema sin reiniciar por tiempo prolongado",
                category=AuditCategory.CONFIGURATION, severity=AuditSeverity.LOW,
                description=f"El sistema lleva {days:.0f} días sin reiniciar.",
                impact="Puede haber actualizaciones pendientes que requieren reinicio.",
                recommendation="Planificar un reinicio para aplicar actualizaciones.",
            ))
        return findings

    def _check_zombie_processes(self) -> list[AuditFinding]:
        findings = []
        zombies = [p for p in psutil.process_iter(["pid", "name", "status"]) if p.info.get("status") == "zombie"]
        if zombies:
            findings.append(AuditFinding(
                id=str(uuid.uuid4())[:8], title=f"{len(zombies)} procesos zombie detectados",
                category=AuditCategory.PROCESSES, severity=AuditSeverity.MEDIUM,
                description="Procesos zombie consumen entradas en la tabla de procesos.",
                impact="Pueden acumularse y agotar recursos del kernel.",
                recommendation="Identificar el proceso padre y reiniciarlo.",
            ))
        return findings

    @staticmethod
    def _calculate_score(findings: list[AuditFinding]) -> float:
        score = 100.0
        for f in findings:
            if f.severity == AuditSeverity.CRITICAL: score -= 20
            elif f.severity == AuditSeverity.HIGH: score -= 10
            elif f.severity == AuditSeverity.MEDIUM: score -= 5
            elif f.severity == AuditSeverity.LOW: score -= 2
        return max(0.0, score)
