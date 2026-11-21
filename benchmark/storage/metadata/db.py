"""
RAGBench-X: SQLite Metadata Storage & Repository
Maintains transactional records for experiments, runs, and manifests with ACID guarantees.
"""

from __future__ import annotations
import sqlite3
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import time


class MetadataStore:
    """SQLite transactional database manager for RAGBench-X."""

    DEFAULT_DB_PATH = Path("data/metadata/ragbench.db")

    def __init__(self, db_path: Optional[str | Path] = None):
        self.db_path = Path(db_path) if db_path else self.DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        """Initializes relational tables and indexes."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Experiments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS experiments (
                    experiment_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    track TEXT NOT NULL,
                    description TEXT,
                    config_hash TEXT NOT NULL,
                    config_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
            """)

            # Runs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    experiment_id TEXT NOT NULL,
                    framework TEXT NOT NULL,
                    model TEXT NOT NULL,
                    dataset TEXT NOT NULL,
                    retrieval_depth INTEGER NOT NULL,
                    concurrency INTEGER NOT NULL,
                    repetition_index INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    total_requests INTEGER DEFAULT 0,
                    completed_requests INTEGER DEFAULT 0,
                    failed_requests INTEGER DEFAULT 0,
                    start_time REAL,
                    end_time REAL,
                    manifest_json TEXT,
                    created_at REAL NOT NULL,
                    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
                )
            """)

            # Run summary metrics
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS run_metrics (
                    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL UNIQUE,
                    exact_match REAL,
                    token_f1 REAL,
                    recall_at_k REAL,
                    mrr REAL,
                    ndcg REAL,
                    mean_latency_ms REAL,
                    p50_latency_ms REAL,
                    p95_latency_ms REAL,
                    p99_latency_ms REAL,
                    throughput_rps REAL,
                    output_tokens_per_sec REAL,
                    total_joules REAL,
                    joules_per_request REAL,
                    cost_usd REAL,
                    created_at REAL NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES runs(run_id)
                )
            """)

            # Indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_runs_experiment ON runs(experiment_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_runs_status ON runs(status)")
            conn.commit()

    def register_experiment(self, experiment_id: str, name: str, track: str, description: str, config_hash: str, config_data: Dict[str, Any]) -> None:
        """Registers a new experiment record."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO experiments (experiment_id, name, track, description, config_hash, config_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (experiment_id, name, track, description, config_hash, json.dumps(config_data), time.time()))
            conn.commit()

    def register_run(
        self,
        run_id: str,
        experiment_id: str,
        framework: str,
        model: str,
        dataset: str,
        retrieval_depth: int,
        concurrency: int,
        repetition_index: int,
        status: str = "QUEUED",
        total_requests: int = 0
    ) -> None:
        """Registers a new benchmark run cell."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO runs (
                    run_id, experiment_id, framework, model, dataset, retrieval_depth, concurrency,
                    repetition_index, status, total_requests, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id, experiment_id, framework, model, dataset, retrieval_depth, concurrency,
                repetition_index, status, total_requests, time.time()
            ))
            conn.commit()

    def update_run_status(
        self,
        run_id: str,
        status: str,
        completed_requests: Optional[int] = None,
        failed_requests: Optional[int] = None,
        manifest_data: Optional[Dict[str, Any]] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None
    ) -> None:
        """Updates lifecycle status and progress for a run."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            updates = ["status = ?"]
            params: List[Any] = [status]

            if completed_requests is not None:
                updates.append("completed_requests = ?")
                params.append(completed_requests)
            if failed_requests is not None:
                updates.append("failed_requests = ?")
                params.append(failed_requests)
            if manifest_data is not None:
                updates.append("manifest_json = ?")
                params.append(json.dumps(manifest_data))
            if start_time is not None:
                updates.append("start_time = ?")
                params.append(start_time)
            if end_time is not None:
                updates.append("end_time = ?")
                params.append(end_time)

            params.append(run_id)
            query = f"UPDATE runs SET {', '.join(updates)} WHERE run_id = ?"
            cursor.execute(query, tuple(params))
            conn.commit()

    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves run details."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_experiments(self) -> List[Dict[str, Any]]:
        """Lists all registered experiments."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM experiments ORDER BY created_at DESC")
            return [dict(row) for row in cursor.fetchall()]

    def list_runs_for_experiment(self, experiment_id: str) -> List[Dict[str, Any]]:
        """Lists all runs belonging to an experiment."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM runs WHERE experiment_id = ? ORDER BY created_at ASC", (experiment_id,))
            return [dict(row) for row in cursor.fetchall()]

    def record_run_metrics(self, run_id: str, metrics: Dict[str, Any]) -> None:
        """Stores computed summary metrics for a completed run."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO run_metrics (
                    run_id, exact_match, token_f1, recall_at_k, mrr, ndcg,
                    mean_latency_ms, p50_latency_ms, p95_latency_ms, p99_latency_ms,
                    throughput_rps, output_tokens_per_sec, total_joules,
                    joules_per_request, cost_usd, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                metrics.get("exact_match"),
                metrics.get("token_f1"),
                metrics.get("recall_at_k"),
                metrics.get("mrr"),
                metrics.get("ndcg"),
                metrics.get("mean_latency_ms"),
                metrics.get("p50_latency_ms"),
                metrics.get("p95_latency_ms"),
                metrics.get("p99_latency_ms"),
                metrics.get("throughput_rps"),
                metrics.get("output_tokens_per_sec"),
                metrics.get("total_joules"),
                metrics.get("joules_per_request"),
                metrics.get("cost_usd"),
                time.time()
            ))
            conn.commit()
