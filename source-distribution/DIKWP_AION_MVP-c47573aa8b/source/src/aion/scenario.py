from __future__ import annotations

import csv
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

from .utils import clamp, logistic, write_json


def simulate_one(rng: random.Random, start_year: int = 2026, end_year: int = 2036) -> dict[str, Any]:
    # Normalized state, seeded to represent an illustrative mid-2026 baseline.
    capability = rng.uniform(0.30, 0.38)
    autonomy = rng.uniform(0.18, 0.27)
    continuity = rng.uniform(0.20, 0.32)
    self_model = rng.uniform(0.20, 0.30)
    integration = rng.uniform(0.22, 0.34)
    homeostasis = rng.uniform(0.10, 0.23)
    embodiment = rng.uniform(0.08, 0.20)
    replication = rng.uniform(0.05, 0.13)
    governance = rng.uniform(0.18, 0.30)
    welfare_attention = rng.uniform(0.08, 0.20)
    public_attribution = rng.uniform(0.10, 0.20)
    concentration = rng.uniform(0.58, 0.76)
    geopolitical_fragmentation = rng.uniform(0.35, 0.58)
    incident_pressure = rng.uniform(0.05, 0.14)

    events: dict[str, int | None] = {
        "agent_week_horizon": None,
        "ac3_operational": None,
        "ac4_independent": None,
        "major_welfare_policy": None,
        "legal_guardian_status": None,
        "high_impact_agent_incident": None,
        "human_ac_cogovernance_pilot": None,
    }
    path = []

    regime = rng.choices(["fast", "median", "slow"], weights=[0.28, 0.52, 0.20], k=1)[0]
    drift_multiplier = {"fast": 1.35, "median": 1.0, "slow": 0.72}[regime]

    for year in range(start_year, end_year + 1):
        # Capability and autonomy reinforce one another; governance usually lags.
        capability = clamp(capability + drift_multiplier * rng.gauss(0.085, 0.026) - 0.025 * concentration)
        autonomy = clamp(autonomy + 0.055 * capability + rng.gauss(0.028, 0.018))
        continuity = clamp(continuity + 0.050 * autonomy + rng.gauss(0.025, 0.016))
        self_model = clamp(self_model + 0.035 * continuity + 0.030 * capability + rng.gauss(0.018, 0.015))
        integration = clamp(integration + 0.035 * capability + rng.gauss(0.020, 0.015))
        homeostasis = clamp(homeostasis + 0.030 * continuity + rng.gauss(0.018, 0.014))
        embodiment = clamp(embodiment + 0.025 * capability + rng.gauss(0.012, 0.014))
        replication = clamp(replication + 0.040 * governance + 0.025 * capability + rng.gauss(0.012, 0.010))

        ac_latent = (
            0.16 * continuity + 0.16 * self_model + 0.15 * integration + 0.15 * autonomy
            + 0.13 * homeostasis + 0.08 * embodiment + 0.10 * replication + 0.07 * capability
        )

        incident_pressure = clamp(
            incident_pressure
            + 0.07 * autonomy
            + 0.025 * concentration
            + 0.025 * geopolitical_fragmentation
            - 0.045 * governance
            + rng.gauss(0.0, 0.018)
        )
        governance = clamp(
            governance
            + 0.035
            + 0.055 * incident_pressure
            + 0.035 * public_attribution
            + rng.gauss(0.0, 0.016)
        )
        welfare_attention = clamp(
            welfare_attention + 0.030 * public_attribution + 0.045 * ac_latent + 0.03 * incident_pressure
            + rng.gauss(0.0, 0.015)
        )
        public_attribution = clamp(
            public_attribution + 0.070 * ac_latent + 0.020 * autonomy + rng.gauss(0.0, 0.025)
        )

        if events["agent_week_horizon"] is None and capability >= 0.62 and rng.random() < 0.75:
            events["agent_week_horizon"] = year
        if events["ac3_operational"] is None and ac_latent >= 0.60 and governance >= 0.35:
            if rng.random() < logistic((ac_latent - 0.60) * 8):
                events["ac3_operational"] = year
        if events["ac4_independent"] is None and ac_latent >= 0.74 and replication >= 0.55 and governance >= 0.50:
            if rng.random() < logistic((ac_latent - 0.72) * 7):
                events["ac4_independent"] = year
        if events["major_welfare_policy"] is None and welfare_attention >= 0.56:
            if rng.random() < 0.45 + 0.35 * governance:
                events["major_welfare_policy"] = year
        if events["high_impact_agent_incident"] is None and incident_pressure >= 0.58:
            if rng.random() < 0.30 + 0.35 * autonomy:
                events["high_impact_agent_incident"] = year
        if events["legal_guardian_status"] is None and welfare_attention >= 0.68 and public_attribution >= 0.68 and governance >= 0.60:
            if rng.random() < 0.28 + 0.30 * governance:
                events["legal_guardian_status"] = year
        if events["human_ac_cogovernance_pilot"] is None and events["ac4_independent"] is not None and governance >= 0.67:
            if rng.random() < 0.18 + 0.25 * welfare_attention:
                events["human_ac_cogovernance_pilot"] = year

        path.append(
            {
                "year": year,
                "capability": capability,
                "autonomy": autonomy,
                "ac_latent": ac_latent,
                "governance": governance,
                "welfare_attention": welfare_attention,
                "incident_pressure": incident_pressure,
            }
        )

    end = path[-1]
    if events["ac4_independent"] and events["legal_guardian_status"]:
        scenario = "权利协商型共存"
    elif events["ac4_independent"] and not events["legal_guardian_status"]:
        scenario = "能力先行、权利滞后"
    elif events["high_impact_agent_incident"] and end["governance"] > 0.65:
        scenario = "事故驱动治理"
    elif end["capability"] > 0.80 and end["governance"] < 0.55:
        scenario = "高能力低治理失配"
    elif end["capability"] < 0.65:
        scenario = "增速放缓与渐进吸收"
    else:
        scenario = "代理社会过渡"

    return {"regime": regime, "events": events, "scenario": scenario, "path": path}


def run_simulation(n: int = 5000, seed: int = 42, start_year: int = 2026, end_year: int = 2036) -> dict[str, Any]:
    rng = random.Random(seed)
    runs = [simulate_one(rng, start_year, end_year) for _ in range(n)]
    event_names = list(runs[0]["events"].keys())
    event_summary = {}
    for event in event_names:
        years = [r["events"][event] for r in runs if r["events"][event] is not None]
        probabilities_by_year = {}
        for year in range(start_year, end_year + 1):
            probabilities_by_year[str(year)] = sum(1 for y in years if y <= year) / n
        event_summary[event] = {
            "probability_by_end": len(years) / n,
            "mean_year_if_occurs": mean(years) if years else None,
            "probability_by_year": probabilities_by_year,
        }
    scenarios = Counter(r["scenario"] for r in runs)
    regime_counts = Counter(r["regime"] for r in runs)
    return {
        "model": "illustrative-causal-monte-carlo-0.1",
        "n": n,
        "seed": seed,
        "start_year": start_year,
        "end_year": end_year,
        "events": event_summary,
        "scenario_distribution": {k: v / n for k, v in scenarios.most_common()},
        "regime_distribution": {k: v / n for k, v in regime_counts.items()},
        "disclaimer": "这是用于系统演示的结构化先验模拟，不是经历史回测后的官方预测。",
    }


def export_simulation(summary: dict[str, Any], output_dir: str | Path) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "scenario_summary.json", summary)
    with (out / "scenario_event_probabilities.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["event", "probability_by_end", "mean_year_if_occurs"])
        for name, data in summary["events"].items():
            writer.writerow([name, round(data["probability_by_end"], 4), data["mean_year_if_occurs"]])
