"""Pydantic data models for auditing."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class AuditSeverity(str, Enum):
    """Severity levels for audit findings."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AuditCategory(str, Enum):
    """Categories of audit checks."""
    SECURITY = "security"
    PERFORMANCE = "performance"
    CONFIGURATION = "configuration"
    RESOURCES = "resources"
    PROCESSES = "processes"


class AuditFinding(BaseModel):
    """A single audit finding / recommendation."""
    id: str = ""
    title: str = ""
    category: AuditCategory = AuditCategory.CONFIGURATION
    severity: AuditSeverity = AuditSeverity.INFO
    description: str = ""
    impact: str = ""
    recommendation: str = ""
    status: str = "detected"  # detected | resolved | ignored
    details: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)


class AuditReport(BaseModel):
    """Complete audit run results."""
    timestamp: datetime = Field(default_factory=datetime.now)
    findings: list[AuditFinding] = Field(default_factory=list)
    score: float = 100.0  # 0-100 health score
    duration_seconds: float = 0.0

    @property
    def critical_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == AuditSeverity.CRITICAL)

    @property
    def high_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == AuditSeverity.HIGH)

    @property
    def medium_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == AuditSeverity.MEDIUM)

    @property
    def low_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == AuditSeverity.LOW)
