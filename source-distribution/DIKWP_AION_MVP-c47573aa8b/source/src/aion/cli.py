from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .actions import evaluate_rules
from .consciousness import assess
from .engine import MODEL_VERSION, snapshot_question
from .report import write_reports
from .scenario import export_simulation, run_simulation
from .seed import load_seed
from .storage import connect
from .utils import read_json, write_json


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def snapshot_all(conn):
    ids = [r["id"] for r in conn.execute("SELECT id FROM questions WHERE status='open' ORDER BY deadline,id")]
    return {
        "generated_at": utc_now(),
        "model_version": MODEL_VERSION,
        "questions": [snapshot_question(conn, qid) for qid in ids],
    }


def run_demo(workspace: Path, n: int, seed: int) -> None:
    db = workspace / "outputs" / "aion_demo.sqlite3"
    if db.exists():
        db.unlink()
    conn = connect(db)
    load_seed(conn, workspace / "data")
    bundle = snapshot_all(conn)
    snapshots = {x["question"]["id"]: x for x in bundle["questions"]}
    scenario = run_simulation(n=n, seed=seed)
    rules = read_json(workspace / "config" / "action_rules.json")
    actions = evaluate_rules(snapshots, rules)
    for t in actions:
        conn.execute(
            """INSERT OR REPLACE INTO action_tickets(id,rule_id,question_id,probability,action,owner,due_window,
            severity,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (t["id"], t["rule_id"], t["question_id"], t["probability"], t["action"], t["owner"],
             t["due_window"], t["severity"], "open", t["created_at"]),
        )
    conn.commit()
    export_simulation(scenario, workspace / "outputs")
    write_reports(bundle, scenario, actions, workspace / "outputs")
    write_reports(bundle, scenario, actions, workspace / "dashboard")
    print(f"Demo complete: {workspace / 'outputs' / 'forecast_snapshot.md'}")
    print(f"Dashboard: {workspace / 'outputs' / 'dashboard.html'}")
    print(f"Database: {db}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="aion", description="DIKWP-AION reference forecasting system")
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="run the complete seeded demonstration")
    p_demo.add_argument("--workspace", default=".")
    p_demo.add_argument("--runs", type=int, default=5000)
    p_demo.add_argument("--seed", type=int, default=42)

    p_con = sub.add_parser("assess-consciousness", help="assess an operational consciousness indicator file")
    p_con.add_argument("indicator_json")
    p_con.add_argument("--out", default="consciousness_assessment.json")

    args = parser.parse_args()
    if args.command == "demo":
        run_demo(Path(args.workspace).resolve(), args.runs, args.seed)
    elif args.command == "assess-consciousness":
        result = assess(read_json(args.indicator_json))
        write_json(args.out, result)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
