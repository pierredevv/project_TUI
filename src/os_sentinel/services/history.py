"""History Service — SQLite persistence for alerts, audits, simulations."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from os_sentinel.config import get_config


class HistoryService:
    """Persists historical data to SQLite."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        path = db_path or get_config().database.path
        self._db_path = Path(path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                level TEXT,
                module TEXT,
                title TEXT,
                description TEXT,
                data TEXT
            );
            CREATE TABLE IF NOT EXISTS audits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                score REAL,
                findings_count INTEGER,
                data TEXT
            );
            CREATE TABLE IF NOT EXISTS simulations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                algorithm TEXT,
                process_count INTEGER,
                data TEXT
            );
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                data TEXT
            );
        """)
        self._conn.commit()

    def save_alert(self, alert_data: dict) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO alerts (id, timestamp, level, module, title, description, data) VALUES (?,?,?,?,?,?,?)",
            (alert_data.get("id",""), datetime.now().isoformat(), alert_data.get("level",""),
             alert_data.get("module",""), alert_data.get("title",""), alert_data.get("description",""),
             json.dumps(alert_data, default=str)),
        )
        self._conn.commit()

    def save_audit(self, audit_data: dict) -> None:
        self._conn.execute(
            "INSERT INTO audits (timestamp, score, findings_count, data) VALUES (?,?,?,?)",
            (datetime.now().isoformat(), audit_data.get("score",0),
             len(audit_data.get("findings",[])), json.dumps(audit_data, default=str)),
        )
        self._conn.commit()

    def save_simulation(self, sim_data: dict) -> None:
        self._conn.execute(
            "INSERT INTO simulations (timestamp, algorithm, process_count, data) VALUES (?,?,?,?)",
            (datetime.now().isoformat(), sim_data.get("scenario",{}).get("algorithm",""),
             len(sim_data.get("completed_processes",[])), json.dumps(sim_data, default=str)),
        )
        self._conn.commit()

    def save_predictions(self, predictions: list[dict]) -> None:
        self._conn.execute(
            "INSERT INTO predictions (timestamp, data) VALUES (?,?)",
            (datetime.now().isoformat(), json.dumps(predictions, default=str)),
        )
        self._conn.commit()

    def get_alerts(self, limit: int = 50) -> list[dict]:
        rows = self._conn.execute("SELECT data FROM alerts ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
        return [json.loads(r["data"]) for r in rows]

    def get_audits(self, limit: int = 10) -> list[dict]:
        rows = self._conn.execute("SELECT data FROM audits ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
        return [json.loads(r["data"]) for r in rows]

    def get_simulations(self, limit: int = 10) -> list[dict]:
        rows = self._conn.execute("SELECT data FROM simulations ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
        return [json.loads(r["data"]) for r in rows]

    def close(self) -> None:
        self._conn.close()
