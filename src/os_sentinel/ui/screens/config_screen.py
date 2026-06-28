"""Config Screen — View and modify application settings."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Input, Label, Static

from os_sentinel.config import get_config, save_config


class ConfigScreen(Static):
    """Configuration viewer and editor."""

    def compose(self) -> ComposeResult:
        cfg = get_config()
        yield Label("⬢ Configuración", classes="screen-title")

        with Vertical(classes="section-panel"):
            yield Label("╸ Aplicación", classes="section-title")
            yield Label(f"  Nombre:    {cfg.app.name}")
            yield Label(f"  Versión:   {cfg.app.version}")
            yield Label(f"  Idioma:    {cfg.app.language}")

        with Vertical(classes="section-panel"):
            yield Label("╸ Monitoreo", classes="section-title")
            yield Label(f"  Intervalo de actualización: {cfg.monitor.refresh_interval}s")
            yield Label(f"  Puntos de historial:        {cfg.monitor.history_points}")

        with Vertical(classes="section-panel"):
            yield Label("╸ Umbrales de Alerta", classes="section-title")
            yield Label(
                f"  CPU:    ⚠️ {cfg.thresholds.cpu.warning}%  |  🔴 {cfg.thresholds.cpu.critical}%\n"
                f"  RAM:    ⚠️ {cfg.thresholds.ram.warning}%  |  🔴 {cfg.thresholds.ram.critical}%\n"
                f"  Swap:   ⚠️ {cfg.thresholds.swap.warning}%  |  🔴 {cfg.thresholds.swap.critical}%\n"
                f"  Disco:  ⚠️ {cfg.thresholds.disk.warning}%  |  🔴 {cfg.thresholds.disk.critical}%"
            )

        with Vertical(classes="section-panel"):
            yield Label("╸ Simulación", classes="section-title")
            yield Label(
                f"  Algoritmo por defecto: {cfg.simulation.default_algorithm}\n"
                f"  Quantum:               {cfg.simulation.time_quantum}\n"
                f"  Max procesos:          {cfg.simulation.max_processes}"
            )

        with Vertical(classes="section-panel"):
            yield Label("╸ Motor IA", classes="section-title")
            status = "Habilitado" if cfg.ai.enabled else "Deshabilitado (Modo Mock)"
            yield Label(
                f"  Estado:     {status}\n"
                f"  Proveedor:  {cfg.ai.provider}\n"
                f"  Modelo:     {cfg.ai.model}"
            )

        with Vertical(classes="section-panel"):
            yield Label("╸ Base de Datos y Reportes", classes="section-title")
            yield Label(
                f"  DB:       {cfg.database.path}\n"
                f"  Reportes: {cfg.reports.output_dir}\n"
                f"  Formatos: {', '.join(cfg.reports.formats)}"
            )
