from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .utils import stable_hash


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def evaluate_rules(snapshots: dict[str, dict[str, Any]], rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tickets = []
    for rule in rules:
        qid = rule["question_id"]
        snapshot = snapshots.get(qid)
        if not snapshot:
            continue
        p = float(snapshot["final_probability"])
        op = rule.get("operator", ">=")
        threshold = float(rule["threshold"])
        triggered = (p >= threshold) if op == ">=" else (p <= threshold)
        if not triggered:
            continue
        payload = {
            "rule_id": rule["id"],
            "question_id": qid,
            "probability": round(p, 4),
            "action": rule["action"],
            "owner": rule["owner"],
            "due_window": rule["due_window"],
            "severity": rule["severity"],
            "created_at": utc_now(),
        }
        payload["id"] = "AT-" + stable_hash(payload)[:12]
        tickets.append(payload)
    return tickets
