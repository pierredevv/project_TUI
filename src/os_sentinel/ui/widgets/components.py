"""Custom reusable widgets for OS Sentinel TUI."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ProgressBar, Static


class MetricCard(Static):
    """A card displaying a metric with label, value, and optional bar."""

    value = reactive(0.0)
    label_text = reactive("")

    def __init__(
        self,
        label: str = "",
        value: float = 0.0,
        suffix: str = "%",
        show_bar: bool = True,
        bar_color: str = "#58a6ff",
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.label_text = label
        self.value = value
        self._suffix = suffix
        self._show_bar = show_bar
        self._bar_color = bar_color
        self.add_class("metric-card")

    def compose(self) -> ComposeResult:
        yield Label(self.label_text, classes="card-title")
        yield Label(f"{self.value:.1f}{self._suffix}", id="metric-value", classes="card-value")
        if self._show_bar:
            yield GaugeBar(self.value, color=self._bar_color)

    def update_value(self, new_value: float, label: str | None = None) -> None:
        self.value = new_value
        try:
            val_label = self.query_one("#metric-value", Label)
            val_label.update(f"{new_value:.1f}{self._suffix}")
        except Exception:
            pass
        if label:
            self.label_text = label
            try:
                title = self.query_one(".card-title", Label)
                title.update(label)
            except Exception:
                pass
        if self._show_bar:
            try:
                bar = self.query_one(GaugeBar)
                bar.update_value(new_value)
            except Exception:
                pass


class GaugeBar(Static):
    """A colored progress bar with percentage."""

    BAR_CHARS = "━"
    EMPTY_CHAR = "─"

    def __init__(self, value: float = 0.0, width: int = 20, color: str = "#58a6ff", **kwargs) -> None:
        super().__init__(**kwargs)
        self._value = value
        self._width = width
        self._color = color
        self.add_class("gauge-bar")

    def render(self) -> str:
        pct = max(0.0, min(100.0, self._value))
        filled = int((pct / 100) * self._width)
        empty = self._width - filled

        # Color based on value
        if pct >= 90:
            color = "red"
        elif pct >= 70:
            color = "yellow"
        elif pct >= 50:
            color = "dark_orange"
        else:
            color = "green"

        bar = f"[{color}]{self.BAR_CHARS * filled}[/]{self.EMPTY_CHAR * empty} {pct:5.1f}%"
        return bar

    def update_value(self, value: float) -> None:
        self._value = value
        self.refresh()


class RiskBadge(Static):
    """Displays a risk level badge with color coding."""

    RISK_STYLES = {
        "low": ("🟢 Bajo", "risk-low"),
        "medium": ("🟡 Medio", "risk-medium"),
        "high": ("🟠 Alto", "risk-high"),
        "critical": ("🔴 Crítico", "risk-critical"),
    }

    def __init__(self, risk_level: str = "low", **kwargs) -> None:
        super().__init__(**kwargs)
        self._risk = risk_level

    def render(self) -> str:
        text, _ = self.RISK_STYLES.get(self._risk, ("❓ Desconocido", ""))
        return text

    def on_mount(self) -> None:
        _, css_class = self.RISK_STYLES.get(self._risk, ("", ""))
        if css_class:
            self.add_class(css_class)

    def update_risk(self, level: str) -> None:
        # Remove old risk classes
        for _, cls in self.RISK_STYLES.values():
            if cls:
                self.remove_class(cls)
        self._risk = level
        _, css_class = self.RISK_STYLES.get(level, ("", ""))
        if css_class:
            self.add_class(css_class)
        self.refresh()


class SectionPanel(Static):
    """A titled panel for grouping content."""

    def __init__(self, title: str = "", **kwargs) -> None:
        super().__init__(**kwargs)
        self._title = title
        self.add_class("section-panel")

    def compose(self) -> ComposeResult:
        if self._title:
            yield Label(f"╸ {self._title}", classes="section-title")
