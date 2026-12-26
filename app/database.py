"""Save every finished run in one SQLite file, so the page can show it again without the GA."""

import json
import sqlite3
from contextlib import closing

RUNS_FILE = "data/processed/runs.db"

# plan and history are JSON. The greedy method has no history.
TABLES = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    created_at TEXT,
    day TEXT,
    grid_safety REAL,
    essential_services REAL,
    fairness REAL,
    seed INTEGER
);
CREATE TABLE IF NOT EXISTS results (
    run_id INTEGER REFERENCES runs(id),
    method TEXT,
    not_covered REAL,
    essential_hours REAL,
    unfairness REAL,
    fitness REAL,
    plan TEXT,
    history TEXT,
    PRIMARY KEY (run_id, method)
);
"""


def connect():
    db = sqlite3.connect(RUNS_FILE)
    db.row_factory = sqlite3.Row  # read columns by name
    db.executescript(TABLES)
    return db


def save_run(day, weights, seed, results):
    """Save one run and the result of every method. Return the id of the run."""
    with closing(connect()) as db, db:  # the second db saves all rows, or none after an error
        run_id = db.execute(
            "INSERT INTO runs VALUES (NULL, datetime('now', 'localtime'), ?, ?, ?, ?, ?)",
            (day, *weights, seed),
        ).lastrowid
        for method, result in results.items():
            history = json.dumps(result["history"]) if result["history"] else None
            db.execute(
                "INSERT INTO results VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    run_id,
                    method,
                    result["not_covered"],
                    result["essential_hours"],
                    result["unfairness"],
                    result["fitness"],
                    json.dumps(result["plan"]),
                    history,
                ),
            )
    return run_id


def list_runs():
    """All runs, newest first, with the fitness of every method."""
    with closing(connect()) as db:
        rows = db.execute(
            """SELECT runs.*, json_group_object(method, fitness) AS fitness
            FROM runs JOIN results ON run_id = id GROUP BY id ORDER BY id DESC"""
        ).fetchall()
    return [{**row, "fitness": json.loads(row["fitness"])} for row in rows]


def load_run(run_id):
    """One whole run, or None if there is no run with this id."""
    with closing(connect()) as db:
        run = db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        rows = db.execute("SELECT * FROM results WHERE run_id = ?", (run_id,)).fetchall()
    if run is None:
        return None
    results = {}
    for row in rows:
        result = dict(row)
        del result["run_id"]
        result["plan"] = json.loads(result["plan"])
        result["history"] = json.loads(result["history"]) if result["history"] else None
        results[result.pop("method")] = result
    return {**run, "results": results}
