# DIKWP-AION

Created by Yucong Duan (段玉聪).

Auditable forecasting for AI and artificial-consciousness research.

[Chinese reference](README.zh-CN.md) · [Browse the published source](SOURCE_INDEX.md) · [DIKWP research hub](https://github.com/YucongDuan/YucongDuan)

AION turns statements about the future into probability questions that can be resolved, updated, scored and audited. The reference prototype combines evidence updates, forecaster aggregation, scenario simulation and reviewable action tickets.

## What the prototype does

1. Records forecast questions with deadlines, resolution criteria and sources.
2. Maps evidence into D/I/K/W/P/R semantic objects, including provenance, reliability, likelihood ratios and correlation groups.
3. Updates probabilities through Bayesian log odds while limiting repeated contributions from correlated evidence.
4. Aggregates expert, opposing and statistical forecasts, with weights informed by historical Brier scores.
5. Runs causal Monte Carlo scenarios over the original 2026–2036 horizon for capability, autonomy, continuity, consciousness-related candidates, welfare, law and incidents.
6. Generates reviewable action tickets for Yucong Duan, WAAC and the DIKWP engineering team when stated probability thresholds are reached.
7. Uses bottleneck-sensitive AC-0 through AC-5 operational levels while retaining unresolved questions about phenomenal consciousness.
8. Records model versions and SHA-256 hashes for each snapshot.

## Source layout and quick start

The expanded source is inside the directory below. Start there after cloning this repository; running the commands from the repository root will not locate the package. The [original ZIP](DIKWP_AION_MVP.zip) is also retained.

```bash
cd source-distribution/DIKWP_AION_MVP-c47573aa8b/source
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
aion demo --workspace . --runs 5000 --seed 42
```

On Windows, activate the virtual environment using the command appropriate for your shell. Without installing the package, the original Python entry point is:

```bash
PYTHONPATH=src python -m aion.cli demo --workspace . --runs 5000 --seed 42
```

## Outputs

| File under `outputs/` | Contents |
|---|---|
| `aion_demo.sqlite3` | Questions, evidence, forecasts, snapshots, resolutions and action tickets |
| `forecast_snapshot.md` | Human-readable forecast report |
| `forecast_snapshot.json` | Machine-readable snapshot and ledger |
| `dashboard.html` | Self-contained offline dashboard |
| `scenario_summary.json` | Scenario simulation summary |
| `scenario_event_probabilities.csv` | Scenario event probabilities |

## Operational consciousness assessment

From the same source directory:

```bash
PYTHONPATH=src python -m aion.cli assess-consciousness config/indicator_template.json --out outputs/ac_assessment.json
```

This assessment does not establish subjective experience. AC-4 or AC-5 candidate classifications still require external reproduction, welfare review and an explicit statement of unresolved phenomenal-consciousness questions.

## Before operational use

Backtest the priors, evidence likelihoods and model weights using historical questions. Use verifiable evidence sources, preregister resolution rules, separate question-setting and resolution responsibilities, and track forecasting performance over time. Integrations with networks, external models or real actions need their own engineering and governance review.

The reference prototype operates without a network client, external model calls or real-world tool execution. Demonstration scenarios and initial probabilities are not official forecasts by Yucong Duan, WAAC or another institution.

## Language and verification

This README is the English entry point. Packaged reports, examples and interface strings retain their original release languages. The prior source-publication record marks runtime tests NOT_RUN; this documentation translation does not add a new runtime verification claim.

## Related research

[AION Collapse Memory](https://github.com/YucongDuan/AION-DIKWP-Collapse-Memory-OS-v3.0-) · [DIKWP-ARK](https://github.com/YucongDuan/DIKWP-ARK) · [Coevolution Commons](https://github.com/YucongDuan/DIKWP-Coevolution-Commons-OS) · [Human Agency Exoskeleton](https://github.com/YucongDuan/DIKWP-Human-Agency-Exoskeleton-OS) · [Human Continuity Studio](https://github.com/YucongDuan/DIKWP-HumanContinuity-Studio-OS)

These links indicate related research, not verified software dependencies. See [LICENSE](LICENSE) for reuse terms.

## Current interface presentation

[Open the interface source](source-distribution/DIKWP_AION_MVP-c47573aa8b/source/outputs/dashboard.html) from the current repository download. See [interface and authorship notes](INTERFACE_NOTES.md) for English coverage, report generation and validation scope.
