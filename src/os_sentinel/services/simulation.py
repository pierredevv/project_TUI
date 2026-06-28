"""Simulation Engine — CPU Scheduling Algorithms."""

from __future__ import annotations

import random
from copy import deepcopy
from typing import Optional

from os_sentinel.models.simulation import (
    SchedulingAlgorithm,
    SimProcess,
    SimulationResult,
    SimulationScenario,
)


class SimulationEngine:
    """Runs CPU scheduling simulations."""

    def run(self, scenario: SimulationScenario) -> SimulationResult:
        processes = deepcopy(scenario.processes)
        for p in processes:
            p.remaining_time = p.burst_time

        dispatch = {
            SchedulingAlgorithm.FCFS: self._fcfs,
            SchedulingAlgorithm.SJF: self._sjf,
            SchedulingAlgorithm.ROUND_ROBIN: self._round_robin,
            SchedulingAlgorithm.PRIORITY: self._priority,
        }
        func = dispatch.get(scenario.algorithm, self._fcfs)
        return func(scenario, processes)

    @staticmethod
    def generate_random_processes(count: int = 8, max_burst: int = 20, max_arrival: int = 15) -> list[SimProcess]:
        names = ["chrome","vscode","python","node","docker","postgres","nginx","redis","java","gcc",
                 "systemd","ssh","bash","vim","cargo","mysql","apache","mongod","elastic","kafka"]
        return [
            SimProcess(pid=1000+i, name=random.choice(names),
                       arrival_time=random.randint(0,max_arrival),
                       burst_time=random.randint(1,max_burst),
                       priority=random.randint(1,10))
            for i in range(count)
        ]

    def _fcfs(self, scenario, processes):
        processes.sort(key=lambda p: p.arrival_time)
        timeline, rqh, t = [], [], 0
        for proc in processes:
            if t < proc.arrival_time:
                for _ in range(proc.arrival_time - t):
                    timeline.append(None); rqh.append(0)
                t = proc.arrival_time
            proc.start_time = t
            proc.response_time = t - proc.arrival_time
            proc.waiting_time = t - proc.arrival_time
            for _ in range(proc.burst_time):
                timeline.append(proc.pid)
                rqh.append(sum(1 for p in processes if p.arrival_time<=t and p.finish_time is None and p.pid!=proc.pid))
                t += 1
            proc.finish_time = t
            proc.turnaround_time = proc.finish_time - proc.arrival_time
            proc.remaining_time = 0
        return self._build_result(scenario, processes, timeline, rqh)

    def _sjf(self, scenario, processes):
        remaining = list(processes); completed = []; timeline = []; rqh = []; t = 0
        while remaining:
            avail = [p for p in remaining if p.arrival_time <= t]
            if not avail:
                timeline.append(None); rqh.append(0); t += 1; continue
            proc = min(avail, key=lambda p: p.burst_time)
            remaining.remove(proc)
            proc.start_time = t; proc.response_time = t - proc.arrival_time; proc.waiting_time = t - proc.arrival_time
            for _ in range(proc.burst_time):
                timeline.append(proc.pid); rqh.append(sum(1 for p in remaining if p.arrival_time<=t)); t += 1
            proc.finish_time = t; proc.turnaround_time = proc.finish_time - proc.arrival_time; proc.remaining_time = 0
            completed.append(proc)
        return self._build_result(scenario, completed, timeline, rqh)

    def _round_robin(self, scenario, processes):
        quantum = scenario.time_quantum
        queue = []; all_procs = sorted(processes, key=lambda p: p.arrival_time)
        timeline = []; rqh = []; t = 0; completed = []; idx = 0
        total_procs = len(all_procs)
        while len(completed) < total_procs:
            while idx < len(all_procs) and all_procs[idx].arrival_time <= t:
                queue.append(all_procs[idx]); idx += 1
            if not queue:
                timeline.append(None); rqh.append(0); t += 1; continue
            proc = queue.pop(0)
            if proc.start_time is None:
                proc.start_time = t; proc.response_time = t - proc.arrival_time
            ex = min(quantum, proc.remaining_time)
            for _ in range(ex):
                timeline.append(proc.pid); rqh.append(len(queue)); t += 1
                while idx < len(all_procs) and all_procs[idx].arrival_time <= t:
                    queue.append(all_procs[idx]); idx += 1
            proc.remaining_time -= ex
            if proc.remaining_time <= 0:
                proc.finish_time = t; proc.turnaround_time = proc.finish_time - proc.arrival_time
                proc.waiting_time = proc.turnaround_time - proc.burst_time; completed.append(proc)
            else:
                queue.append(proc)
        return self._build_result(scenario, completed, timeline, rqh)

    def _priority(self, scenario, processes):
        remaining = list(processes); completed = []; timeline = []; rqh = []; t = 0
        while remaining:
            avail = [p for p in remaining if p.arrival_time <= t]
            if not avail:
                timeline.append(None); rqh.append(0); t += 1; continue
            proc = min(avail, key=lambda p: p.priority)
            remaining.remove(proc)
            proc.start_time = t; proc.response_time = t - proc.arrival_time; proc.waiting_time = t - proc.arrival_time
            for _ in range(proc.burst_time):
                timeline.append(proc.pid); rqh.append(sum(1 for p in remaining if p.arrival_time<=t)); t += 1
            proc.finish_time = t; proc.turnaround_time = proc.finish_time - proc.arrival_time; proc.remaining_time = 0
            completed.append(proc)
        return self._build_result(scenario, completed, timeline, rqh)

    @staticmethod
    def _build_result(scenario, processes, timeline, rqh):
        if not processes:
            return SimulationResult(scenario=scenario)
        total = len(timeline) or 1
        busy = sum(1 for t in timeline if t is not None)
        n = len(processes)
        return SimulationResult(
            scenario=scenario, completed_processes=processes,
            avg_waiting_time=round(sum(p.waiting_time for p in processes)/n, 2),
            avg_turnaround_time=round(sum(p.turnaround_time for p in processes)/n, 2),
            avg_response_time=round(sum((p.response_time or 0) for p in processes)/n, 2),
            throughput=round(n/total, 4), cpu_utilization=round((busy/total)*100, 2),
            total_time=total, ready_queue_history=rqh, timeline=timeline,
        )
