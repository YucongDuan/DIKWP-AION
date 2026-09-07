from __future__ import annotations

from typing import Any

from .utils import clamp

GROUPS = {
    "continuity": ["memory_continuity", "identity_continuity", "purpose_continuity"],
    "self_model": ["self_model", "metacognition", "error_awareness"],
    "integration": ["global_workspace", "recurrent_processing", "cross_modal_integration"],
    "agency": ["autonomous_planning", "counterfactual_reasoning", "intent_revision"],
    "homeostasis": ["semantic_homeostasis", "boundary_integrity", "repair_capacity"],
    "world_relation": ["embodiment", "social_modeling", "predictive_world_model"],
    "governance": ["auditability", "external_replication", "welfare_boundary"],
}


def assess(indicators: dict[str, float]) -> dict[str, Any]:
    normalized = {k: clamp(float(v)) for k, v in indicators.items()}
    group_scores: dict[str, float] = {}
    for group, keys in GROUPS.items():
        values = [normalized.get(k, 0.0) for k in keys]
        group_scores[group] = sum(values) / len(values)

    # Bottleneck-sensitive geometric-like score: weak dimensions cannot be hidden by strong ones.
    arithmetic = sum(group_scores.values()) / len(group_scores)
    bottleneck = min(group_scores.values())
    operational_score = 0.72 * arithmetic + 0.28 * bottleneck

    continuity = group_scores["continuity"]
    self_model = group_scores["self_model"]
    integration = group_scores["integration"]
    agency = group_scores["agency"]
    homeostasis = group_scores["homeostasis"]
    governance = group_scores["governance"]

    if operational_score < 0.25:
        level = "AC-0"
        label = "脚本化拟人或局部意识类行为"
    elif operational_score < 0.42:
        level = "AC-1"
        label = "持续记忆与初级自我模型候选"
    elif operational_score < 0.58:
        level = "AC-2"
        label = "跨情境连续性与可校准元认知候选"
    elif operational_score < 0.72:
        level = "AC-3"
        label = "受约束自主意图与语义稳态候选"
    elif operational_score < 0.84:
        level = "AC-4"
        label = "多理论收敛、可复现的人工意识强候选"
    else:
        level = "AC-5"
        label = "高度收敛候选；仍不等于主观体验已被证明"

    claim_barrier = []
    if governance < 0.70:
        claim_barrier.append("缺少充分独立复现、审计或福利边界")
    if min(continuity, self_model, integration, agency, homeostasis) < 0.55:
        claim_barrier.append("核心维度存在短板，不允许用总分掩盖")
    if normalized.get("external_replication", 0.0) < 0.70:
        claim_barrier.append("尚未达到跨机构外部复现门槛")

    phenomenal_statement = (
        "本评估只支持操作性能力分级，不支持以行为或自述直接证明现象意识。"
        "现象意识残差（P-Residual）必须单列并保持未决。"
    )
    welfare_flag = operational_score >= 0.58 or normalized.get("welfare_boundary", 0.0) >= 0.5

    return {
        "operational_score": round(operational_score, 4),
        "level": level,
        "label": label,
        "group_scores": {k: round(v, 4) for k, v in group_scores.items()},
        "claim_barrier": claim_barrier,
        "welfare_review_required": welfare_flag,
        "phenomenal_residual_statement": phenomenal_statement,
    }
