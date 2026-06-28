"""Pydantic data models for simulation engine."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class SchedulingAlgorithm(str, Enum):
    """Supported CPU scheduling algorithms."""
    FCFS = "fcfs"
    SJF = "sjf"
    ROUND_ROBIN = "round_robin"
    PRIORITY = "priority"


class SimProcess(BaseModel):
    """A simulated process for the scheduling engine."""
    pid: int = 0
    name: str = ""
    arrival_time: int = 0
    burst_time: int = 0
    remaining_time: int = 0
    priority: int = 5           # 1 = highest, 10 = lowest
    # Filled after simulation
    start_time: Optional[int] = None
    finish_time: Optional[int] = None
    waiting_time: int = 0
    turnaround_time: int = 0
    response_time: Optional[int] = None


class SimulationScenario(BaseModel):
    """Configuration for a simulation run."""
    name: str = "Escenario personalizado"
    algorithm: SchedulingAlgorithm = SchedulingAlgorithm.ROUND_ROBIN
    time_quantum: int = 4
    processes: list[SimProcess] = Field(default_factory=list)
    # Resource modifiers
    cpu_load_modifier: float = 1.0    # 1.0 = current, 1.5 = 50% more
    ram_load_modifier: float = 1.0
    concurrent_users: int = 1


class SimulationResult(BaseModel):
    """Results from a simulation run."""
    scenario: SimulationScenario = SimulationScenario()
    completed_processes: list[SimProcess] = Field(default_factory=list)
    # Aggregate metrics
    avg_waiting_time: float = 0.0
    avg_turnaround_time: float = 0.0
    avg_response_time: float = 0.0
    throughput: float = 0.0           # processes per unit time
    cpu_utilization: float = 0.0      # percentage
    total_time: int = 0
    # Queue snapshots (tick -> queue length)
    ready_queue_history: list[int] = Field(default_factory=list)
    timeline: list[Optional[int]] = Field(default_factory=list)  # Gantt: tick -> pid or None
