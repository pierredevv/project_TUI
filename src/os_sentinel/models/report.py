"""Pydantic data models for predictions and reports."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """Prediction risk classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Prediction(BaseModel):
    """A single predictive assessment."""
    id: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)
    metric: str = ""             # cpu, ram, disk, etc.
    current_value: float = 0.0
    projected_value: float = 0.0
    risk_level: RiskLevel = RiskLevel.LOW
    risk_score: float = 0.0      # 0-100
    description: str = ""
    timeframe: str = ""          # "next 30 minutes", etc.
    recommendation: str = ""


class OptimizationRecommendation(BaseModel):
    """An optimization recommendation."""
    id: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)
    category: str = ""
    title: str = ""
    description: str = ""
    impact: str = ""
    priority: int = 5            # 1 = highest
    action: str = ""             # What to do
    risk: str = ""               # Risk of applying
    automated: bool = False      # Whether it can be auto-applied


class ReportData(BaseModel):
    """Data for a generated report."""
    timestamp: datetime = Field(default_factory=datetime.now)
    title: str = "Reporte OS Sentinel"
    system_snapshot: Optional[dict] = None
    audit_findings: list[dict] = Field(default_factory=list)
    predictions: list[dict] = Field(default_factory=list)
    simulation_results: list[dict] = Field(default_factory=list)
    recommendations: list[dict] = Field(default_factory=list)
    alerts: list[dict] = Field(default_factory=list)
