import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("polygen_history.db")


def _conn():
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            modality TEXT NOT NULL,
            task TEXT NOT NULL,
            provider TEXT NOT NULL,
            model TEXT NOT NULL,
            prompt TEXT NOT NULL,
            output TEXT NOT NULL,
            latency_ms INTEGER DEFAULT 0,
            tokens_or_units INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0.0
        )
        """
    )
    return con


def save_run(modality: str, task: str, res, prompt: str) -> None:
    if getattr(res, "error", None):
        return
    with _conn() as con:
        con.execute(
            """
            INSERT INTO runs (timestamp, modality, task, provider, model, prompt, output, latency_ms, tokens_or_units, cost_usd)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                modality,
                task,
                res.provider,
                res.model,
                prompt,
                res.text or "",
                int(getattr(res, "latency_ms", 0) or 0),
                int(getattr(res, "tokens_or_units", 0) or 0),
                float(getattr(res, "estimated_cost_usd", 0.0) or 0.0),
            ),
        )


def load_runs(limit: int = 50) -> list[dict]:
    with _conn() as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def clear_runs() -> None:
    with _conn() as con:
        con.execute("DELETE FROM runs")
