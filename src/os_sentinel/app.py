"""OS Sentinel — Main Textual Application.

Orchestrates all screens, services, background workers, and ContentSwitcher navigation.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Button, ContentSwitcher, Footer, Label, Static

from os_sentinel.config import get_config, load_config
from os_sentinel.models import SystemSnapshot
from os_sentinel.models.report import ReportData
from os_sentinel.services.alert_manager import AlertManager
from os_sentinel.services.monitor import SystemMonitor
from os_sentinel.services.optimizer import OptimizationEngine
from os_sentinel.services.predictor import PredictiveEngine
from os_sentinel.services.process_monitor import ProcessMonitor
from os_sentinel.services.history import HistoryService

from os_sentinel.ui.screens.dashboard import DashboardScreen
from os_sentinel.ui.screens.processes import ProcessScreen
from os_sentinel.ui.screens.simulation import SimulationScreen
from os_sentinel.ui.screens.audit import AuditScreen
from os_sentinel.ui.screens.ai_assistant import AIAssistantScreen
from os_sentinel.ui.screens.alerts import AlertsScreen
from os_sentinel.ui.screens.predictions import PredictionsScreen
from os_sentinel.ui.screens.reports import ReportsScreen
from os_sentinel.ui.screens.config_screen import ConfigScreen


# ── Navigation items ──────────────────────────────────────────

NAV_ITEMS = [
    ("1", "dashboard", "📊 Dashboard"),
    ("2", "processes", "📋 Procesos"),
    ("3", "simulation", "⚙️  Simulación"),
    ("4", "predictions", "🔮 Predicciones"),
    ("5", "audit", "🛡️  Auditoría"),
    ("6", "ai", "🤖 Asistente IA"),
    ("7", "alerts", "🔔 Alertas"),
    ("8", "reports", "📄 Reportes"),
    ("9", "config", "⚙️  Configuración"),
]


class Sidebar(Static):
    """Modern Navigation sidebar."""

    def compose(self) -> ComposeResult:
        yield Label("┌───────────────────────┐", id="sidebar-border-top")
        yield Label("│   ⬢  OS SENTINEL     │", id="sidebar-title")
        yield Label("└───────────────────────┘", id="sidebar-border-bot")
        yield Label("", classes="spacer")
        for key, nav_id, label in NAV_ITEMS:
            yield Button(f"[{key}] {label}", id=f"nav-{nav_id}", classes="nav-btn")


class HeaderBar(Static):
    """Top header with clock, status and breadcrumb."""

    def compose(self) -> ComposeResult:
        cfg = get_config()
        yield Label(f"⚡ {cfg.app.name} [dim]v{cfg.app.version}[/dim]", id="header-title")
        yield Label("📍 Dashboard", id="header-status")
        yield Label("", id="header-clock")

    def update_clock(self) -> None:
        try:
            now = datetime.now().strftime("%H:%M:%S")
            self.query_one("#header-clock", Label).update(f"🕒 {now}")
        except Exception:
            pass

    def update_status(self, text: str) -> None:
        try:
            self.query_one("#header-status", Label).update(text)
        except Exception:
            pass


class FooterBar(Static):
    """Bottom status bar with quick guide."""

    def compose(self) -> ComposeResult:
        yield Label(
            " [dim][1-9][/dim] Navegar  │  [dim][Tab/Shift+Tab][/dim] Enfoque  │  [dim][q][/dim] Salir  │  [bold cyan]OS Sentinel[/bold cyan] Pro"
        )


# ── Main Application ─────────────────────────────────────────

class OSSentinelApp(App):
    """OS Sentinel TUI Application — Next-Gen TUI."""

    TITLE = "OS Sentinel"
    CSS_PATH = Path(__file__).parent / "ui" / "styles" / "app.tcss"

    BINDINGS = [
        Binding("1", "switch_tab('dashboard')", "Dashboard", show=False),
        Binding("2", "switch_tab('processes')", "Procesos", show=False),
        Binding("3", "switch_tab('simulation')", "Simulación", show=False),
        Binding("4", "switch_tab('predictions')", "Predicciones", show=False),
        Binding("5", "switch_tab('audit')", "Auditoría", show=False),
        Binding("6", "switch_tab('ai')", "IA", show=False),
        Binding("7", "switch_tab('alerts')", "Alertas", show=False),
        Binding("8", "switch_tab('reports')", "Reportes", show=False),
        Binding("9", "switch_tab('config')", "Config", show=False),
        Binding("q", "quit", "Salir", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        load_config()
        self._current_tab = "dashboard"

        # Services
        self._monitor = SystemMonitor()
        self._process_monitor = ProcessMonitor()
        self._alert_manager = AlertManager()
        self._predictor = PredictiveEngine()
        self._optimizer = OptimizationEngine()
        self._history = HistoryService()
        self._latest_snapshot: SystemSnapshot | None = None

    def compose(self) -> ComposeResult:
        yield HeaderBar(id="app-header")
        with Horizontal(id="main-container"):
            yield Sidebar(id="sidebar")
            with Vertical(id="content-area"):
                with ContentSwitcher(initial="screen-dashboard", id="switcher"):
                    yield DashboardScreen(id="screen-dashboard")
                    yield ProcessScreen(id="screen-processes")
                    yield SimulationScreen(id="screen-simulation")
                    yield PredictionsScreen(id="screen-predictions")
                    yield AuditScreen(id="screen-audit")
                    yield AIAssistantScreen(id="screen-ai")
                    yield AlertsScreen(id="screen-alerts")
                    yield ReportsScreen(id="screen-reports")
                    yield ConfigScreen(id="screen-config")
        yield FooterBar(id="app-footer")

    def on_mount(self) -> None:
        """Initialize the app after mounting."""
        self._show_tab("dashboard")
        self.set_interval(get_config().monitor.refresh_interval, self._trigger_background_refresh)
        # Initial data load
        self._trigger_background_refresh()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle navigation and action buttons."""
        btn_id = event.button.id or ""
        if btn_id.startswith("nav-"):
            tab_name = btn_id.replace("nav-", "")
            self._show_tab(tab_name)
        elif btn_id == "btn-predict":
            self._run_predictions()
        elif btn_id == "btn-gen-report":
            self._generate_report()
        elif btn_id == "btn-ack-all":
            self._alert_manager.acknowledge_all()
            self._update_alerts_screen()

    def action_switch_tab(self, name: str) -> None:
        """Handle keyboard shortcuts."""
        self._show_tab(name)

    def _show_tab(self, name: str) -> None:
        """Switch active tab using ContentSwitcher."""
        self._current_tab = name
        target_id = f"screen-{name}"

        try:
            switcher = self.query_one("#switcher", ContentSwitcher)
            switcher.current = target_id
        except Exception:
            pass

        # Update sidebar active styling
        for _, nav_id, _ in NAV_ITEMS:
            try:
                btn = self.query_one(f"#nav-{nav_id}", Button)
                if nav_id == name:
                    btn.add_class("-active")
                else:
                    btn.remove_class("-active")
            except Exception:
                pass

        # Update header status
        try:
            header = self.query_one("#app-header", HeaderBar)
            labels = {n: l for _, n, l in NAV_ITEMS}
            header.update_status(f"📍 {labels.get(name, name)}")
        except Exception:
            pass

        # Trigger immediate view update for the newly selected tab
        if self._latest_snapshot:
            self._update_active_view(self._latest_snapshot)

    def _trigger_background_refresh(self) -> None:
        """Schedule background worker to fetch system data without blocking UI."""
        self._fetch_system_metrics()

    @work(thread=True, exclusive=True)
    def _fetch_system_metrics(self) -> None:
        """Background worker thread collecting metrics."""
        snapshot = self._monitor.snapshot()
        procs = None
        if self._current_tab == "processes":
            procs = self._process_monitor.refresh()
            procs = self._process_monitor.sort_by(procs, "cpu_percent", True)
        
        # Post back to main thread for UI updates
        self.call_from_thread(self._on_metrics_fetched, snapshot, procs)

    def _on_metrics_fetched(self, snapshot: SystemSnapshot, procs: list | None) -> None:
        """Main thread callback to update UI with fresh metrics."""
        self._latest_snapshot = snapshot

        # Evaluate alerts
        new_alerts = self._alert_manager.evaluate(snapshot)
        for alert in new_alerts:
            self._history.save_alert(alert.model_dump())

        # Update header clock
        try:
            self.query_one("#app-header", HeaderBar).update_clock()
        except Exception:
            pass

        # Update active screen content
        self._update_active_view(snapshot, procs)

    def _update_active_view(self, snapshot: SystemSnapshot, procs: list | None = None) -> None:
        """Update only the currently visible screen."""
        if self._current_tab == "dashboard":
            try:
                dash = self.query_one("#screen-dashboard", DashboardScreen)
                dash.update_snapshot(snapshot, len(self._alert_manager.unacknowledged))
                dash.update_sparklines(
                    self._monitor.cpu_history(),
                    self._monitor.ram_history(),
                )
            except Exception:
                pass
        elif self._current_tab == "processes" and procs is not None:
            try:
                self.query_one("#screen-processes", ProcessScreen).update_processes(procs)
            except Exception:
                pass
        elif self._current_tab == "alerts":
            self._update_alerts_screen()

    def _update_alerts_screen(self) -> None:
        try:
            self.query_one("#screen-alerts", AlertsScreen).update_alerts(
                self._alert_manager.alerts
            )
        except Exception:
            pass

    @work(thread=True)
    def _run_predictions(self) -> None:
        """Run predictive analysis in background worker."""
        history = self._monitor.history
        predictions = self._predictor.analyze(history)

        snapshot = history[-1] if history else self._monitor.snapshot()
        recommendations = self._optimizer.analyze(snapshot)

        self.call_from_thread(self._on_predictions_done, predictions, recommendations)

    def _on_predictions_done(self, predictions: list, recommendations: list) -> None:
        try:
            pred_screen = self.query_one("#screen-predictions", PredictionsScreen)
            pred_screen.update_predictions(predictions)
            pred_screen.update_recommendations(recommendations)
        except Exception:
            pass
        self._history.save_predictions([p.model_dump() for p in predictions])

    @work(thread=True)
    def _generate_report(self) -> None:
        """Generate report in background worker."""
        history = self._monitor.history
        snapshot = history[-1] if history else self._monitor.snapshot()
        predictions = self._predictor.analyze(history)
        recommendations = self._optimizer.analyze(snapshot)

        audit_findings = []
        try:
            audit_screen = self.query_one("#screen-audit", AuditScreen)
            report = audit_screen.get_report()
            if report:
                audit_findings = [f.model_dump() for f in report.findings]
        except Exception:
            pass

        data = ReportData(
            title=f"Reporte OS Sentinel — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            system_snapshot=snapshot.model_dump(),
            audit_findings=audit_findings,
            predictions=[p.model_dump() for p in predictions],
            recommendations=[r.model_dump() for r in recommendations],
            alerts=[a.model_dump() for a in self._alert_manager.alerts[:20]],
        )

        self.call_from_thread(self._on_report_done, data)

    def _on_report_done(self, data: ReportData) -> None:
        try:
            self.query_one("#screen-reports", ReportsScreen).generate_report(data)
        except Exception:
            pass
