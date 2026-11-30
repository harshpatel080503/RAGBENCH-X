"""
RAGBench-X: DuckDB In-Process OLAP Analytical Query Engine
Executes zero-copy vectorized SQL aggregations across Parquet partitions (Prompt §18.3).
"""

from __future__ import annotations
try:
    import duckdb
except ImportError:
    duckdb = None

try:
    import pandas as pd
except ImportError:
    pd = None

from pathlib import Path
from typing import Any, Dict, List, Optional


class DuckDBAnalytics:
    """In-process DuckDB analytical query layer for Parquet benchmark datasets."""

    def __init__(self, runs_dir: str | Path = "results/runs"):
        self.runs_dir = Path(runs_dir)
        self.conn = duckdb.connect(database=":memory:") if duckdb else None

    def query_responses(self, run_id: Optional[str] = None):
        """Queries responses across one or all runs."""
        if not self.conn or pd is None:
            return pd.DataFrame() if pd else None
        path_pattern = str(self.runs_dir / "**" / "responses.parquet").replace("\\", "/")
        if run_id:
            query = f"SELECT * FROM read_parquet('{path_pattern}') WHERE run_id = '{run_id}'"
        else:
            query = f"SELECT * FROM read_parquet('{path_pattern}')"
        try:
            return self.conn.execute(query).df()
        except Exception:
            return pd.DataFrame()

    def query_latency_percentiles(self, run_id: str) -> Dict[str, float]:
        """Calculates p50, p95, p99 end-to-end latency via DuckDB."""
        path = str(self.runs_dir / run_id / "responses.parquet").replace("\\", "/")
        query = f"""
            SELECT
                avg(end_to_end_latency_ms) as mean_latency,
                percentile_cont(0.50) WITHIN GROUP (ORDER BY end_to_end_latency_ms) as p50,
                percentile_cont(0.95) WITHIN GROUP (ORDER BY end_to_end_latency_ms) as p95,
                percentile_cont(0.99) WITHIN GROUP (ORDER BY end_to_end_latency_ms) as p99,
                count(*) as total_requests
            FROM read_parquet('{path}')
            WHERE response_status = 'success'
        """
        try:
            row = self.conn.execute(query).fetchone()
            if row:
                return {
                    "mean_latency": round(row[0] or 0.0, 2),
                    "p50": round(row[1] or 0.0, 2),
                    "p95": round(row[2] or 0.0, 2),
                    "p99": round(row[3] or 0.0, 2),
                    "total_requests": int(row[4] or 0),
                }
        except Exception:
            pass
        return {"mean_latency": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0, "total_requests": 0}

    def query_framework_comparison(self, experiment_id: str):
        """Aggregates metrics grouped by framework across an experiment."""
        if not self.conn or pd is None:
            return pd.DataFrame() if pd else []
        path_pattern = str(self.runs_dir / "**" / "responses.parquet").replace("\\", "/")
        query = f"""
            SELECT
                framework,
                count(*) as requests_evaluated,
                avg(end_to_end_latency_ms) as mean_latency_ms,
                percentile_cont(0.95) WITHIN GROUP (ORDER BY end_to_end_latency_ms) as p95_latency_ms,
                avg(input_token_count) as avg_input_tokens,
                avg(output_token_count) as avg_output_tokens
            FROM read_parquet('{path_pattern}')
            GROUP BY framework
            ORDER BY mean_latency_ms ASC
        """
        try:
            return self.conn.execute(query).df()
        except Exception:
            return pd.DataFrame()
