from __future__ import annotations

import json
import math
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from .utils import clamp, logit, logistic, stable_hash

MODEL_VERSION = "aion-bayes-logit-pool-0.1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def evidence_posterior(conn: sqlite3.Connection, question_id: str) -> tuple[float, dict[str, Any]]:
    q = conn.execute("SELECT * FROM questions WHERE id=?", (question_id,)).fetchone()
    if q is None:
        raise KeyError(f"Unknown question: {question_id}")
    rows = conn.execute(
        "SELECT * FROM evidence WHERE question_id=? ORDER BY observed_at, id", (question_id,)
    ).fetchall()

    groups: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        groups[row["dependency_group"]].append(row)

    group_effects: dict[str, float] = {}
    contributions: list[dict[str, Any]] = []
    for group, items in groups.items():
        raw = 0.0
        for item in items:
            effect = (
                float(item["reliability"])
                * float(item["independence_weight"])
                * math.log(float(item["likelihood_ratio"]))
            )
            raw += effect
            contributions.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "group": group,
                    "effective_log_lr": effect,
                    "source": item["source"],
                    "dikwp_layer": item["dikwp_layer"],
                }
            )
        # Correlated evidence saturates rather than multiplying without bound.
        saturation = 1.0 / math.sqrt(max(1, len(items)))
        group_effects[group] = clamp(raw * saturation, -math.log(10), math.log(10))

    total_effect = sum(group_effects.values())
    posterior = logistic(logit(float(q["prior"])) + total_effect)
    audit = {
        "question_id": question_id,
        "prior": float(q["prior"]),
        "group_effects": group_effects,
        "contributions": contributions,
        "posterior": posterior,
    }
    return posterior, audit


def forecaster_weight(row: sqlite3.Row) -> float:
    base = float(row["base_weight"])
    if row["brier_mean"] is None or int(row["n_resolved"]) < 5:
        return base * 0.65
    brier = clamp(float(row["brier_mean"]), 0.0, 1.0)
    experience = min(1.5, 0.7 + math.log1p(int(row["n_resolved"])) / 4.0)
    skill = max(0.15, 1.0 - brier)
    return base * experience * skill


def crowd_probability(conn: sqlite3.Connection, question_id: str) -> tuple[float | None, list[dict[str, Any]]]:
    rows = conn.execute(
        """
        SELECT f.*, r.name, r.forecaster_type, r.domain, r.brier_mean, r.n_resolved, r.base_weight
        FROM forecasts f JOIN forecasters r ON f.forecaster_id=r.id
        WHERE f.question_id=?
        AND f.submitted_at=(SELECT MAX(f2.submitted_at) FROM forecasts f2
                            WHERE f2.question_id=f.question_id AND f2.forecaster_id=f.forecaster_id)
        """,
        (question_id,),
    ).fetchall()
    if not rows:
        return None, []
    weighted = 0.0
    total = 0.0
    details = []
    for row in rows:
        w = forecaster_weight(row)
        p = float(row["probability"])
        weighted += w * logit(p)
        total += w
        details.append(
            {
                "forecaster_id": row["forecaster_id"],
                "name": row["name"],
                "type": row["forecaster_type"],
                "probability": p,
                "weight": w,
                "submitted_at": row["submitted_at"],
            }
        )
    return logistic(weighted / total), details


def combined_probability(evidence_p: float, crowd_p: float | None) -> float:
    if crowd_p is None:
        return evidence_p
    # Evidence engine is slightly dominant at launch; weights can be learned later.
    return logistic(0.58 * logit(evidence_p) + 0.42 * logit(crowd_p))


def snapshot_question(conn: sqlite3.Connection, question_id: str) -> dict[str, Any]:
    evidence_p, audit = evidence_posterior(conn, question_id)
    crowd_p, crowd = crowd_probability(conn, question_id)
    final_p = combined_probability(evidence_p, crowd_p)
    captured_at = utc_now()
    ledger_payload = {
        "captured_at": captured_at,
        "audit": audit,
        "crowd": crowd,
        "final_probability": final_p,
        "model_version": MODEL_VERSION,
    }
    ledger_hash = stable_hash(ledger_payload)
    conn.execute(
        """INSERT INTO snapshots(question_id,captured_at,evidence_probability,crowd_probability,
        final_probability,model_version,ledger_hash) VALUES(?,?,?,?,?,?,?)""",
        (question_id, captured_at, evidence_p, crowd_p, final_p, MODEL_VERSION, ledger_hash),
    )
    conn.commit()
    q = conn.execute("SELECT * FROM questions WHERE id=?", (question_id,)).fetchone()
    return {
        "question": dict(q),
        "evidence_probability": evidence_p,
        "crowd_probability": crowd_p,
        "final_probability": final_p,
        "evidence_audit": audit,
        "crowd": crowd,
        "captured_at": captured_at,
        "model_version": MODEL_VERSION,
        "ledger_hash": ledger_hash,
    }


def resolve_question(conn: sqlite3.Connection, question_id: str, outcome: int, notes: str = "") -> None:
    resolved_at = utc_now()
    conn.execute(
        "INSERT OR REPLACE INTO resolutions(question_id,outcome,resolved_at,notes) VALUES(?,?,?,?)",
        (question_id, int(outcome), resolved_at, notes),
    )
    conn.execute("UPDATE questions SET status='resolved', updated_at=? WHERE id=?", (resolved_at, question_id))
    forecasts = conn.execute(
        """SELECT f.forecaster_id, f.probability FROM forecasts f
        WHERE f.question_id=? AND f.submitted_at=(SELECT MAX(f2.submitted_at) FROM forecasts f2
        WHERE f2.question_id=f.question_id AND f2.forecaster_id=f.forecaster_id)""",
        (question_id,),
    ).fetchall()
    for f in forecasts:
        brier = (float(f["probability"]) - int(outcome)) ** 2
        r = conn.execute("SELECT brier_mean,n_resolved FROM forecasters WHERE id=?", (f["forecaster_id"],)).fetchone()
        n = int(r["n_resolved"])
        old = float(r["brier_mean"]) if r["brier_mean"] is not None else 0.0
        new_mean = (old * n + brier) / (n + 1)
        conn.execute(
            "UPDATE forecasters SET brier_mean=?, n_resolved=? WHERE id=?",
            (new_mean, n + 1, f["forecaster_id"]),
        )
    conn.commit()
