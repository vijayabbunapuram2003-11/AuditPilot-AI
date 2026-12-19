import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[1] / "auditpilot.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT, task TEXT, tool TEXT, action_json TEXT,
            decision TEXT, risk_score INTEGER, verification TEXT,
            output_status TEXT, message TEXT, created_at TEXT
        )
        """)
        con.execute("""
        CREATE TABLE IF NOT EXISTS task_runs (
            run_id TEXT PRIMARY KEY, task TEXT, mode TEXT,
            success INTEGER, started_at TEXT, duration_ms REAL
        )
        """)

def log_event(run_id, task, tool, action_json, decision, risk_score,
              verification, output_status, message):
    import json
    with connect() as con:
        con.execute("""INSERT INTO audit_events
        (run_id,task,tool,action_json,decision,risk_score,verification,
         output_status,message,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (run_id, task, tool, json.dumps(action_json, default=str), decision,
         risk_score, verification, output_status, message,
         datetime.now(timezone.utc).isoformat()))

def log_run(run_id, task, mode, success, started_at, duration_ms):
    with connect() as con:
        con.execute("""INSERT OR REPLACE INTO task_runs
        VALUES (?,?,?,?,?,?)""",
        (run_id, task, mode, int(success), started_at, duration_ms))

def fetch_events(limit=500):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM audit_events ORDER BY id DESC LIMIT ?", (limit,))]
def fetch_runs(limit=500):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM task_runs ORDER BY started_at DESC LIMIT ?", (limit,))]
