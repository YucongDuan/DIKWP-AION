from __future__ import annotations

if __package__:
    from ._ui_presentation import localize_html as _ui_localize_html
else:
    from _ui_presentation import localize_html as _ui_localize_html


import html
import json
from pathlib import Path
from typing import Any


def pct(p: float | None) -> str:
    return "—" if p is None else f"{p*100:.1f}%"


def render_markdown(snapshot_bundle: dict[str, Any], scenario: dict[str, Any], actions: list[dict[str, Any]]) -> str:
    lines = [
        "# DIKWP-AION 预测快照",
        "",
        f"生成时间：{snapshot_bundle['generated_at']}",
        "",
        "> 本快照是可审计预测原型输出。概率是可更新的判断，不是确定性预言；现象意识仍保留为不可由行为直接证明的残差。",
        "",
        "## 一、开放预测问题",
        "",
        "| ID | 问题 | 截止时间 | 证据模型 | 群体预测 | 综合概率 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for item in snapshot_bundle["questions"]:
        q = item["question"]
        lines.append(
            f"| {q['id']} | {q['title']} | {q['deadline']} | {pct(item['evidence_probability'])} | "
            f"{pct(item['crowd_probability'])} | **{pct(item['final_probability'])}** |"
        )
    lines += ["", "## 二、场景模拟", ""]
    for event, data in scenario["events"].items():
        lines.append(
            f"- `{event}`：到 {scenario['end_year']} 年发生概率 {pct(data['probability_by_end'])}；"
            f"若发生，平均年份 {data['mean_year_if_occurs']:.1f}。" if data["mean_year_if_occurs"] else
            f"- `{event}`：模拟期内未形成稳定发生概率。"
        )
    lines += ["", "### 场景分布", ""]
    for name, p in scenario["scenario_distribution"].items():
        lines.append(f"- {name}：{pct(p)}")
    lines += ["", "## 三、行动触发票据", ""]
    if not actions:
        lines.append("当前没有规则达到触发阈值。")
    else:
        for t in actions:
            lines.append(
                f"- **{t['severity']} / {t['owner']}**：{t['action']}（依据 {t['question_id']}={pct(t['probability'])}；窗口 {t['due_window']}）"
            )
    lines += ["", "## 四、审计说明", ""]
    lines.append("每个问题快照均保存证据贡献、群体预测权重、模型版本和 SHA-256 账本哈希；历史版本不覆盖。")
    return "\n".join(lines) + "\n"


def render_html(snapshot_bundle: dict[str, Any], scenario: dict[str, Any], actions: list[dict[str, Any]]) -> str:
    payload = json.dumps({"snapshots": snapshot_bundle, "scenario": scenario, "actions": actions}, ensure_ascii=False)
    rows = []
    for item in snapshot_bundle["questions"]:
        q = item["question"]
        rows.append(
            "<tr>"
            f"<td>{html.escape(q['id'])}</td><td>{html.escape(q['title'])}</td>"
            f"<td>{html.escape(q['deadline'])}</td><td>{pct(item['final_probability'])}</td>"
            f"<td><code>{html.escape(item['ledger_hash'][:16])}</code></td></tr>"
        )
    action_html = "".join(
        f"<li><b>{html.escape(t['severity'])}</b>：{html.escape(t['action'])}（{html.escape(t['owner'])}）</li>"
        for t in actions
    ) or "<li>当前无触发票据</li>"
    scenario_html = "".join(
        f"<li>{html.escape(name)}：{pct(p)}</li>" for name, p in scenario["scenario_distribution"].items()
    )
    return _ui_localize_html(f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DIKWP-AION 预测仪表盘</title>
<style>
body{{font-family:system-ui,-apple-system,"Noto Sans CJK SC",sans-serif;margin:0;background:#f4f6f8;color:#18212b}}
header{{padding:28px 6vw;background:white;border-bottom:1px solid #dfe4ea}}
main{{max-width:1180px;margin:24px auto;padding:0 20px}}
.card{{background:white;border:1px solid #dfe4ea;border-radius:14px;padding:20px;margin:16px 0;box-shadow:0 4px 16px rgba(0,0,0,.04)}}
table{{width:100%;border-collapse:collapse}}th,td{{padding:10px;border-bottom:1px solid #e8ecf1;text-align:left}}th{{font-size:.9rem;color:#52606d}}
.badge{{display:inline-block;padding:4px 9px;border:1px solid #bcc7d3;border-radius:999px;margin-right:8px}}code{{font-size:.85em}}
</style></head>
<body><header><h1>DIKWP-AION 人工智能—人工意识文明跃迁预测系统</h1>
<p>可结算概率问题 · DIKWP 证据账本 · 因果场景模拟 · 校准与行动触发</p></header>
<main><section class="card"><span class="badge">模型 {html.escape(snapshot_bundle['model_version'])}</span>
<span class="badge">模拟 {scenario['n']} 次</span><span class="badge">生成 {html.escape(snapshot_bundle['generated_at'])}</span></section>
<section class="card"><h2>预测问题</h2><table><thead><tr><th>ID</th><th>问题</th><th>截止</th><th>综合概率</th><th>账本哈希</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>
<section class="card"><h2>2036 场景分布</h2><ul>{scenario_html}</ul></section>
<section class="card"><h2>行动票据</h2><ul>{action_html}</ul></section>
<section class="card"><h2>边界</h2><p>本原型预测可观测、可结算的能力与制度事件，不以语言自述证明主观体验。所有初始概率与似然比均为演示先验，必须通过真实预测赛、回测与外部评审更新。</p></section></main>
<script>window.AION_DATA={payload};</script></body></html>""")


def write_reports(snapshot_bundle: dict[str, Any], scenario: dict[str, Any], actions: list[dict[str, Any]], out_dir: str | Path) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "forecast_snapshot.md").write_text(_ui_localize_html(render_markdown(snapshot_bundle, scenario, actions)), encoding="utf-8")
    (out / "dashboard.html").write_text(_ui_localize_html(render_html(snapshot_bundle, scenario, actions)), encoding="utf-8")
    (out / "forecast_snapshot.json").write_text(
        _ui_localize_html(json.dumps({"snapshots": snapshot_bundle, "scenario": scenario, "actions": actions}, ensure_ascii=False, indent=2)),
        encoding="utf-8",
    )
