"""Process Screen — Real-time process monitor with sorting, search, and process actions."""

from __future__ import annotations

import psutil
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Input, Label, Static, Button

from os_sentinel.models.process import ProcessInfo


def _fmt_bytes(b: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(b) < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} TB"


class ProcessScreen(Static):
    """Process list with search, sort, and process termination capabilities."""

    COLUMNS = [
        ("PID", 8),
        ("Nombre", 20),
        ("CPU%", 8),
        ("RAM%", 8),
        ("RAM", 12),
        ("Hilos", 7),
        ("Estado", 10),
        ("Usuario", 15),
    ]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._sort_key = "cpu_percent"
        self._sort_reverse = True
        self._search_query = ""
        self._selected_pid: int | None = None

    def compose(self) -> ComposeResult:
        yield Label("⬢ Monitor de Procesos en Tiempo Real", classes="screen-title")

        with Horizontal(classes="proc-toolbar"):
            yield Input(placeholder="🔍 Buscar por nombre o PID...", id="proc-search")
            yield Button("⛔ Finalizar Proceso (Kill)", id="btn-kill-proc", variant="error", disabled=True)
            yield Label(" Ordenar: CPU% ↓", id="sort-label")

        yield DataTable(id="proc-table")

    def on_mount(self) -> None:
        table = self.query_one("#proc-table", DataTable)
        table.cursor_type = "row"
        table.zebra_stripes = True
        for col_name, _ in self.COLUMNS:
            table.add_column(col_name, key=col_name.lower().replace("%", "pct").replace(" ", "_"))

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "proc-search":
            self._search_query = event.value

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle process selection."""
        try:
            row_data = event.data_table.get_row(event.row_key)
            if row_data:
                self._selected_pid = int(row_data[0])
                btn = self.query_one("#btn-kill-proc", Button)
                btn.disabled = False
                btn.label = f"⛔ Kill PID {self._selected_pid}"
        except Exception:
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-kill-proc" and self._selected_pid is not None:
            self._kill_selected_process()

    def _kill_selected_process(self) -> None:
        if self._selected_pid is None:
            return
        try:
            proc = psutil.Process(self._selected_pid)
            proc.terminate()
            self.notify(f"Proceso {self._selected_pid} ({proc.name()}) finalizado con éxito.", title="Acción de Proceso", severity="information")
            self._selected_pid = None
            btn = self.query_one("#btn-kill-proc", Button)
            btn.disabled = True
            btn.label = "⛔ Finalizar Proceso (Kill)"
        except psutil.NoSuchProcess:
            self.notify(f"El proceso {self._selected_pid} ya no existe.", severity="warning")
        except psutil.AccessDenied:
            self.notify(f"Permiso denegado para finalizar el PID {self._selected_pid}.", severity="error")
        except Exception as e:
            self.notify(f"Error al finalizar proceso: {e}", severity="error")

    def update_processes(self, processes: list[ProcessInfo]) -> None:
        """Update the process table safely without destroying user scroll state unnecessarily."""
        if self._search_query:
            q = self._search_query.lower()
            processes = [p for p in processes if q in p.name.lower() or q in str(p.pid)]

        try:
            processes = sorted(
                processes,
                key=lambda p: getattr(p, self._sort_key, 0) or 0,
                reverse=self._sort_reverse,
            )
        except Exception:
            pass

        try:
            table = self.query_one("#proc-table", DataTable)
            
            # If search or first load, rebuild cleanly
            # To prevent scrolling glitches during hover, preserve scroll offset if possible
            scroll_y = table.scroll_y
            table.clear()
            for proc in processes[:150]:
                table.add_row(
                    str(proc.pid),
                    proc.name[:20],
                    f"{proc.cpu_percent:.1f}",
                    f"{proc.memory_percent:.1f}",
                    _fmt_bytes(proc.memory_rss),
                    str(proc.num_threads),
                    proc.status,
                    proc.username[:15] if proc.username else "",
                )
            table.scroll_y = scroll_y
        except Exception:
            pass
