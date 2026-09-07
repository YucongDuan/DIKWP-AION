from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS questions (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  domain TEXT NOT NULL,
  deadline TEXT NOT NULL,
  prior REAL NOT NULL CHECK(prior > 0 AND prior < 1),
  resolution_criteria TEXT NOT NULL,
  resolution_sources TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence (
  id TEXT PRIMARY KEY,
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  observed_at TEXT NOT NULL,
  title TEXT NOT NULL,
  source TEXT NOT NULL,
  dikwp_layer TEXT NOT NULL,
  reliability REAL NOT NULL CHECK(reliability >= 0 AND reliability <= 1),
  likelihood_ratio REAL NOT NULL CHECK(likelihood_ratio > 0),
  dependency_group TEXT NOT NULL,
  independence_weight REAL NOT NULL CHECK(independence_weight >= 0 AND independence_weight <= 1),
  notes TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS forecasters (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  forecaster_type TEXT NOT NULL,
  domain TEXT NOT NULL,
  brier_mean REAL,
  n_resolved INTEGER NOT NULL DEFAULT 0,
  base_weight REAL NOT NULL DEFAULT 1.0
);

CREATE TABLE IF NOT EXISTS forecasts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  forecaster_id TEXT NOT NULL REFERENCES forecasters(id) ON DELETE CASCADE,
  probability REAL NOT NULL CHECK(probability > 0 AND probability < 1),
  rationale TEXT NOT NULL DEFAULT '',
  submitted_at TEXT NOT NULL,
  UNIQUE(question_id, forecaster_id, submitted_at)
);

CREATE TABLE IF NOT EXISTS resolutions (
  question_id TEXT PRIMARY KEY REFERENCES questions(id) ON DELETE CASCADE,
  outcome INTEGER NOT NULL CHECK(outcome IN (0,1)),
  resolved_at TEXT NOT NULL,
  notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS snapshots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  captured_at TEXT NOT NULL,
  evidence_probability REAL NOT NULL,
  crowd_probability REAL,
  final_probability REAL NOT NULL,
  model_version TEXT NOT NULL,
  ledger_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS action_tickets (
  id TEXT PRIMARY KEY,
  rule_id TEXT NOT NULL,
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  probability REAL NOT NULL,
  action TEXT NOT NULL,
  owner TEXT NOT NULL,
  due_window TEXT NOT NULL,
  severity TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  created_at TEXT NOT NULL
);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def execute_many(conn: sqlite3.Connection, sql: str, rows: Iterable[tuple]) -> None:
    conn.executemany(sql, rows)
    conn.commit()
