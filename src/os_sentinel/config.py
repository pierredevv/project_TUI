"""Configuration management for OS Sentinel using Pydantic models."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic configuration models
# ---------------------------------------------------------------------------

class AppConfig(BaseModel):
    """Top-level application identity."""
    name: str = "OS Sentinel"
    version: str = "1.0.0"
    language: str = "es"


class MonitorConfig(BaseModel):
    """Real-time monitoring settings."""
    refresh_interval: float = 2.0
    history_points: int = 60


class ThresholdLevel(BaseModel):
    """Warning / critical threshold pair."""
    warning: int = 70
    critical: int = 90


class ThresholdsConfig(BaseModel):
    """Alert thresholds for each subsystem."""
    cpu: ThresholdLevel = ThresholdLevel(warning=70, critical=90)
    ram: ThresholdLevel = ThresholdLevel(warning=75, critical=90)
    swap: ThresholdLevel = ThresholdLevel(warning=50, critical=80)
    disk: ThresholdLevel = ThresholdLevel(warning=80, critical=95)
    network: ThresholdLevel = ThresholdLevel(warning=80, critical=95)


class SimulationConfig(BaseModel):
    """Simulation engine settings."""
    default_algorithm: str = "round_robin"
    time_quantum: int = 4
    max_processes: int = 50
    simulation_ticks: int = 100


class AuditConfig(BaseModel):
    """Operational audit settings."""
    check_open_ports: bool = True
    check_large_files: bool = True
    check_temp_files: bool = True
    check_high_privilege: bool = True
    check_idle_services: bool = True
    temp_threshold_mb: int = 500
    large_file_threshold_mb: int = 1000


class AIConfig(BaseModel):
    """AI engine settings."""
    enabled: bool = False
    provider: str = "openai"
    model: str = "gpt-4o-mini"
    api_key: str = ""
    base_url: str = ""
    max_tokens: int = 1024
    temperature: float = 0.7


class ReportsConfig(BaseModel):
    """Report generation settings."""
    output_dir: str = "./reports"
    formats: list[str] = Field(default_factory=lambda: ["markdown", "html"])


class DatabaseConfig(BaseModel):
    """Database settings."""
    path: str = "./os_sentinel.db"


class ThemeConfig(BaseModel):
    """UI theme settings."""
    style: str = "dark"


class SentinelConfig(BaseModel):
    """Root configuration object aggregating all sub-configs."""
    app: AppConfig = AppConfig()
    monitor: MonitorConfig = MonitorConfig()
    thresholds: ThresholdsConfig = ThresholdsConfig()
    simulation: SimulationConfig = SimulationConfig()
    audit: AuditConfig = AuditConfig()
    ai: AIConfig = AIConfig()
    reports: ReportsConfig = ReportsConfig()
    database: DatabaseConfig = DatabaseConfig()
    theme: ThemeConfig = ThemeConfig()


# ---------------------------------------------------------------------------
# Global config loader
# ---------------------------------------------------------------------------

_CONFIG: Optional[SentinelConfig] = None
_CONFIG_PATH: Optional[Path] = None


def _find_config_file() -> Path:
    """Locate config.yaml walking up from the working directory."""
    candidates = [
        Path.cwd() / "config.yaml",
        Path(__file__).resolve().parent.parent.parent / "config.yaml",
    ]
    env_path = os.environ.get("OS_SENTINEL_CONFIG")
    if env_path:
        candidates.insert(0, Path(env_path))

    for path in candidates:
        if path.exists():
            return path
    # Return default location even if it doesn't exist yet
    return candidates[0]


def load_config(path: Optional[Path] = None) -> SentinelConfig:
    """Load configuration from YAML, falling back to defaults."""
    global _CONFIG, _CONFIG_PATH
    config_path = path or _find_config_file()
    _CONFIG_PATH = config_path

    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
        # Override AI API key from env if not set in file
        ai_key = os.environ.get("OS_SENTINEL_AI_KEY", "")
        if ai_key and not raw.get("ai", {}).get("api_key"):
            raw.setdefault("ai", {})["api_key"] = ai_key
        _CONFIG = SentinelConfig(**raw)
    else:
        _CONFIG = SentinelConfig()

    return _CONFIG


def get_config() -> SentinelConfig:
    """Return the current configuration, loading if necessary."""
    global _CONFIG
    if _CONFIG is None:
        return load_config()
    return _CONFIG


def save_config(config: Optional[SentinelConfig] = None) -> None:
    """Persist current configuration back to YAML."""
    global _CONFIG, _CONFIG_PATH
    cfg = config or _CONFIG or get_config()
    path = _CONFIG_PATH or _find_config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.dump(cfg.model_dump(), fh, default_flow_style=False, allow_unicode=True)
    _CONFIG = cfg
