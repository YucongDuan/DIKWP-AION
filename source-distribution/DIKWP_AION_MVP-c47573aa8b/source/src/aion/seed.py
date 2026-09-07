from __future__ import annotations

import json
import sqlite3
from pathlib import Path


def load_seed(conn: sqlite3.Connection, data_dir: str | Path) -> None:
    data = Path(data_dir)
    questions = json.loads((data / "seed_questions.json").read_text(encoding="utf-8"))
    evidence = json.loads((data / "seed_evidence.json").read_text(encoding="utf-8"))
    forecasters = json.loads((data / "seed_forecasters.json").read_text(encoding="utf-8"))
    forecasts = json.loads((data / "seed_forecasts.json").read_text(encoding="utf-8"))

    for q in questions:
        conn.execute(
            """INSERT OR REPLACE INTO questions(id,title,description,domain,deadline,prior,resolution_criteria,
            resolution_sources,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (q["id"], q["title"], q["description"], q["domain"], q["deadline"], q["prior"],
             q["resolution_criteria"], json.dumps(q["resolution_sources"], ensure_ascii=False), "open",
             q["created_at"], q["created_at"]),
        )
    for e in evidence:
        conn.execute(
            """INSERT OR REPLACE INTO evidence(id,question_id,observed_at,title,source,dikwp_layer,
            reliability,likelihood_ratio,dependency_group,independence_weight,notes,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (e["id"], e["question_id"], e["observed_at"], e["title"], e["source"], e["dikwp_layer"],
             e["reliability"], e["likelihood_ratio"], e["dependency_group"], e["independence_weight"],
             e.get("notes", ""), e["created_at"]),
        )
    for r in forecasters:
        conn.execute(
            """INSERT OR REPLACE INTO forecasters(id,name,forecaster_type,domain,brier_mean,n_resolved,base_weight)
            VALUES(?,?,?,?,?,?,?)""",
            (r["id"], r["name"], r["forecaster_type"], r["domain"], r.get("brier_mean"), r.get("n_resolved", 0), r.get("base_weight", 1.0)),
        )
    for f in forecasts:
        conn.execute(
            """INSERT OR IGNORE INTO forecasts(question_id,forecaster_id,probability,rationale,submitted_at)
            VALUES(?,?,?,?,?)""",
            (f["question_id"], f["forecaster_id"], f["probability"], f.get("rationale", ""), f["submitted_at"]),
        )
    conn.commit()
