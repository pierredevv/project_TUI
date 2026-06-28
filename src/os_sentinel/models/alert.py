"""Pydantic data models for alerts."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class AlertLevel(str, Enum):
    """Alert severity classification."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class Alert(BaseModel):
    """A system alert."""
    id: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)
    level: AlertLevel = AlertLevel.INFO
    module: str = ""           # Which module generated this alert
    title: str = ""
    description: str = ""
    explanation: str = ""
    suggestion: str = ""
    acknowledged: bool = False
    metric_value: float = 0.0  # The value that triggered the alert
    threshold: float = 0.0     # The threshold that was exceeded
