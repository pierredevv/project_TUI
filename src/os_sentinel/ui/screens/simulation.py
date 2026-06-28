"""Simulation Screen — Configure and run CPU scheduling simulations."""

from __future__ import annotations

from typing import Optional

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Label, Select, Static

from os_sentinel.models.simulation import (
    SchedulingAlgorithm,
    SimulationResult,
    SimulationScenario,
)
from os_sentinel.services.simulation import SimulationEngine
from os_sentinel.ui.widgets.components import GaugeBar


class SimulationScreen(Static):
    """Simulation interface for CPU scheduling algorithms."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._engine = SimulationEngine()
        self._result: Optional[SimulationResult] = None

    def compose(self) -> ComposeResult:
        yield Label("⬢ Motor de Simulación — Planificación de CPU", classes="screen-title")

        with Horizontal(classes="hbox"):
            with Vertical(classes="section-panel"):
                yield Label("╸ Configuración", classes="section-title")
                yield Label("Algoritmo:")
                yield Select(
                    [(a.value.replace("_", " ").title(), a.value) for a in SchedulingAlgorithm],
                    value="round_robin",
                    id="algo-select",
                )
                yield Label("Procesos: 8 (aleatorios)", id="proc-count-label")
                with Horizontal(classes="hbox"):
                    yield Button("▶ Ejecutar Simulación", variant="primary", id="btn-run-sim")
                    yield Button("🎲 Regenerar Procesos", id="btn-regen")

            with Vertical(classes="section-panel"):
                yield Label("╸ Resultados", classes="section-title")
                yield Label("Ejecute una simulación para ver resultados.", id="sim-results")

        # Gantt chart
        with Vertical(classes="section-panel"):
            yield Label("╸ Diagrama de Gantt (Timeline)", classes="section-title")
            yield Label("", id="gantt-chart")

        # Process table
        with Vertical(classes="section-panel"):
            yield Label("╸ Procesos Simulados", classes="section-title")
            yield DataTable(id="sim-proc-table")

    def on_mount(self) -> None:
        table = self.query_one("#sim-proc-table", DataTable)
        for col in ["PID", "Nombre", "Llegada", "Ráfaga", "Prioridad", "Inicio", "Fin", "Espera", "Retorno", "Respuesta"]:
            table.add_column(col)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-run-sim":
            self._run_simulation()
        elif event.button.id == "btn-regen":
            self._run_simulation()

    def _run_simulation(self) -> None:
        try:
            algo_select = self.query_one("#algo-select", Select)
            algo_val = algo_select.value
            if algo_val is None or algo_val == Select.BLANK:
                algo_val = "round_robin"
            algo = SchedulingAlgorithm(algo_val)
        except Exception:
            algo = SchedulingAlgorithm.ROUND_ROBIN

        processes = self._engine.generate_random_processes(count=8)
        scenario = SimulationScenario(
            name=f"Simulación {algo.value}",
            algorithm=algo,
            time_quantum=4,
            processes=processes,
        )
        self._result = self._engine.run(scenario)
        self._display_results()

    def _display_results(self) -> None:
        if not self._result:
            return

        r = self._result
        results_text = (
            f"  Algoritmo:           {r.scenario.algorithm.value.replace('_', ' ').title()}\n"
            f"  Procesos:            {len(r.completed_processes)}\n"
            f"  Tiempo Total:        {r.total_time} unidades\n"
            f"  ────────────────────────────────\n"
            f"  Tiempo Espera Prom:  {r.avg_waiting_time:.2f}\n"
            f"  Tiempo Retorno Prom: {r.avg_turnaround_time:.2f}\n"
            f"  Tiempo Respuesta:    {r.avg_response_time:.2f}\n"
            f"  Throughput:          {r.throughput:.4f} proc/tick\n"
            f"  Uso CPU:             {r.cpu_utilization:.1f}%"
        )
        try:
            self.query_one("#sim-results", Label).update(results_text)
        except Exception:
            pass

        # Gantt chart (ASCII)
        self._render_gantt()

        # Process table
        try:
            table = self.query_one("#sim-proc-table", DataTable)
            table.clear()
            for p in r.completed_processes:
                table.add_row(
                    str(p.pid), p.name, str(p.arrival_time), str(p.burst_time),
                    str(p.priority), str(p.start_time or "-"), str(p.finish_time or "-"),
                    str(p.waiting_time), str(p.turnaround_time), str(p.response_time or "-"),
                )
        except Exception:
            pass

    def _render_gantt(self) -> None:
        if not self._result or not self._result.timeline:
            return

        timeline = self._result.timeline
        # Build ASCII Gantt
        pid_colors = {}
        colors = ["cyan", "green", "yellow", "magenta", "blue", "red", "white", "bright_cyan"]
        color_idx = 0

        lines = ["  Tiempo: " + "".join(f"{i:3}" for i in range(min(len(timeline), 50)))]
        lines.append("  CPU:    " + "".join(
            f"[{pid_colors.setdefault(t, colors[len(pid_colors) % len(colors)])}]{'█':>3}[/]"
            if t is not None else "  ·"
            for t in timeline[:50]
        ))

        # Legend
        legend_parts = []
        for pid, color in pid_colors.items():
            name = ""
            for p in self._result.completed_processes:
                if p.pid == pid:
                    name = p.name
                    break
            legend_parts.append(f"[{color}]█[/] {pid}:{name}")
        lines.append("  " + "  ".join(legend_parts))

        try:
            self.query_one("#gantt-chart", Label).update("\n".join(lines))
        except Exception:
            pass

    def get_result(self) -> Optional[SimulationResult]:
        return self._result
