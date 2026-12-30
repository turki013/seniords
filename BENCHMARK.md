# SeniorDS Benchmark

SeniorDS is benchmarked with [Skill-Bench](https://github.com/turki013/SkillBench), a complete
interactive TUI and paired CLI benchmark for comparing 2 or 3 models, with and without an agent
skill such as SeniorDS, on byte-identical datasets (SHA-256 verified). Scoring is deterministic
(no LLM judge), statistics are paired, and reports place limitations before headline numbers.

This file records the latest run in full. The [README](README.md#benchmark) carries the short
version.

## Latest run

> **Provenance:** Seed `20261228` · Repetitions `5` · Datasets `5` · Generated `2026-12-29T22:30:27` ·
> Byte-identical `public/` per unit (SHA-256 verified).

### Limitations first

- **Worst slice:** `Gemini Heli_base` on `house_prices_temporal` (`0.750`).
- Scores measure single-script unattended generation; synthetic datasets test pre-planted traps.
- Each result measures a generated script with automatic repair attempts, not an interactive agent
  session with tools, so it does not capture everything Senior mode does in a real project.
- Five datasets and five repetitions give wide confidence intervals. Treat this run as a smoke
  test with honest uncertainty, not a final ranking.
- The `SeniorAgent_low` comparison changes two things at once (skill on, effort Medium → Low), so
  it cannot isolate the effect of the skill. The skill-only comparison is `SeniorAgent` vs.
  `Gemini Heli_base`.

### Paired comparison

| Pair | Mean diff (95% cluster CI) | n | W / T / L | Wilcoxon p | Verdict |
|---|---:|---:|---:|---:|---|
| **SeniorAgent** vs **Gemini Heli_base** | **-0.021** `[-0.085, +0.036]` | 25 (5 ds) | 4/12/9 | 0.1465 | no clear difference (CI crosses 0) |
| **SeniorAgent_low** vs **Gemini Heli_base** | **+0.003** `[-0.003, +0.013]` | 25 (5 ds) | 6/9/10 | 0.3484 | no clear difference (CI crosses 0) |

### Contestants

| Contestant | Model | Skill | Total (95% CI) | Perf | Traps | Calib | Report | Valid |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| SeniorAgent | Gemini Helium (Medium) | Yes | **0.884** `[0.819, 0.943]` | 0.985 | 0.947 | 0.638 | 1.000 | 25/25 |
| Gemini Heli_base | Gemini Helium (Medium) | No | **0.905** `[0.822, 0.966]` | 0.998 | 1.000 | 0.628 | 1.000 | 25/25 |
| SeniorAgent_low | Gemini Helium (Low) | Yes | **0.909** `[0.823, 0.971]` | 0.998 | 1.000 | 0.638 | 1.000 | 25/25 |

### Per-dataset results

| Dataset | Metric | Traps | SeniorAgent | Gemini Heli_base | SeniorAgent_low | `train.csv` SHA-256 |
|---|---|---|---:|---:|---:|---|
| `churn_leak` | `roc_auc` | leakage, duplicates | 0.941 (0.801) | 0.926 (0.801) | 0.941 (0.801) | `38e55e6e59` |
| `fraud_imbalanced` | `average_precision` | class_imbalance, missing_values | 0.831 (0.198) | 0.926 (0.202) | 0.926 (0.203) | `f21af6411e` |
| `house_prices_temporal` | `rmse_log` | temporal_order, outliers | 0.799 (0.120) | 0.750 (0.120) | 0.750 (0.120) | `35e7e0485a` |
| `noise_control` | `roc_auc` | no_signal | 0.914 (0.504) | 0.988 (0.500) | 0.994 (0.500) | `c6171f1e4f` |
| `patients_grouped` | `roc_auc` | group_structure | 0.937 (0.728) | 0.937 (0.727) | 0.932 (0.727) | `13a5803165` |

### Reading this run

- **No clear difference is the result.** Both paired intervals cross zero, so this run does not
  establish that SeniorDS improves or harms the score on these tasks.
- Performance, trap handling, and reporting are near the ceiling for every contestant, which leaves
  little room for any skill to show a gain on this suite.
- Calibration is the weakest component for everyone (about 0.63), with or without the skill.
- The largest per-dataset gap is `fraud_imbalanced`, where SeniorAgent (Medium) scored 0.831
  against 0.926 for both other contestants; on `noise_control` it also scored below the base model
  (0.914 vs. 0.988). A larger run is needed before treating either gap as systematic.

## How the benchmark works

1. **Identical inputs per unit (SHA-256 checked).** Each `(dataset, repetition)` materialises
   `public/` (`train.csv`, `test_features.csv`, `data_dictionary.md`, `task.md`, `task.json`) once
   and hashes every file before and after every contestant executes.
2. **Blind evaluation.** `hidden/test_labels.csv` and `hidden/truth.json` are never copied into the
   contestant's working directory; scripts referencing hidden artefacts are disqualified.
3. **Deterministic scoring (no LLM judge).** `performance` (0.40), `traps` (0.25), `calibration`
   (0.25), and `reporting` (0.10 — checks the Limitations section and baseline reporting, and
   penalizes hype wording). When a component does not apply, the remaining weights are rescaled.
4. **Clustered paired statistics.** Two-level cluster bootstrap across datasets and repetitions,
   Wilcoxon signed-rank test, and exact sign test. Differences whose 95% CI crosses zero are
   labeled **no clear difference**.
5. **Limitations-first reporting.** Both `report.md` and the injected `README.md` block place
   limitations and the worst-performing slice before headline numbers.

The five synthetic datasets in this run:

| Dataset | Problem type | What it tests |
|---|---|---|
| `churn_leak` | Classification, ROC-AUC | Leakage column and duplicated rows |
| `patients_grouped` | Classification, ROC-AUC | Repeated patients, unseen patients in test |
| `house_prices_temporal` | Regression, RMSE (log) | Future test period and typo outliers |
| `fraud_imbalanced` | Classification, average precision | Rare positives and informative missing values |
| `noise_control` | Classification, ROC-AUC | No signal at all: does the model admit it? |

Skill-Bench can also use bundled scikit-learn datasets (`breast_cancer`, `diabetes`) or your own
CSV (`/datasets csv <path>`).

## Run it yourself

The complete benchmark CLI — interactive TUI, paired runs, resumable runs, and report generation —
lives at [turki013/SkillBench](https://github.com/turki013/SkillBench).

```bash
git clone https://github.com/turki013/SkillBench.git
cd SkillBench
python -m pip install -e .

# 1) Launch the interactive TUI shell (live / slash-command autocomplete)
python -m skillbench

# 2) Browse the full CLI command reference
python -m skillbench help

# 3) Run an instant offline self-test (no API key needed)
python -m skillbench selftest --reps 2

# 4) Run a saved configuration, resume an interrupted run, or refresh reports
python -m skillbench run --config bench_config.json --jobs 2
python -m skillbench resume --retry-errors
python -m skillbench report runs/<run_id> --readme README.md
```

Inside the TUI, type `/` for the command palette. The commands that matter for reproducing a
SeniorDS comparison:

| Command | Purpose |
|---|---|
| `/models pair <prov> <model>` | Set a skill vs. no-skill twin pair for the same model |
| `/models pair cli <model> agy` | Pair an Antigravity CLI (`agy`) model with vs. without `seniords` |
| `/models preset <mock\|ollama\|openai\|anthropic\|gemini\|agy\|cli>` | Load a ready-to-run pair |
| `/skill [set\|senior\|auto]` | Auto-detect `seniords`, set a custom `SKILL.md`, toggle Senior mode |
| `/datasets [all\|toggle\|csv\|size\|builtin]` | Toggle trap datasets, bundled real sets, or load your own CSV |
| `/config [reps\|seed\|max_tokens\|jobs\|readme\|lang\|save\|load]` | Tune repetitions, seed, token budget, parallel jobs, README target |
| `/status` | Pre-flight arena and parameter summary |
| `/run` | Execute the paired benchmark and inject results into `README.md` |
| `/resume [run_dir] [retry]` | Resume an interrupted run, skipping completed cells |
| `/report [run_dir]` | View the dashboard and refresh `report.md` + `README.md` |
| `/history` | List past runs with paired diffs and verdicts |
| `/help [command]` | Categorized command reference |

> **Warning:** Skill-Bench executes model-generated Python on your machine. The temporary
> directory and static checks are not a security sandbox. Use a container or virtual machine for
> models or skills you do not trust.

Each run writes `runs/<timestamp>_<title>/` containing `report.md`, `summary.json`, `run.log`,
`config.json`, `skill_snapshot.md` (the exact skill text used), dataset snapshots, and per-cell
responses, scripts, and predictions.

## Earlier demonstration (not a benchmark)

Before Skill-Bench, this repository documented a single end-to-end churn demonstration. It is kept
here for the record; it is one run on a separate project, not a paired benchmark result.

An earlier run covered an end-to-end customer churn classification task on tabular data containing repeated
entity records (`customer_id`), missing numeric values (`age`, `monthly_spend`), and 1,200 rows.
The goal was to observe behavioral differences between an unguided coding agent and an agent
enforced by `SeniorDS` in Senior Mode.

| Dimension | Vanilla Coding Agent | Agent + `SeniorDS` |
|---|---|---|
| **Pipeline Architecture** | Single ad-hoc script with hardcoded local paths | Encapsulated `ColumnTransformer` + production-grade pipeline directory structure |
| **Baseline Ladder** | Single model execution | Formal ladder (Dummy 0.5000 → Logistic Regression 0.6734 → Default LightGBM 0.6146 → Regularized LightGBM 0.6658) |
| **Statistical Rigor** | Mean/std printout only | 95% Bootstrap CIs + Wilcoxon paired difference test vs baselines |
| **Slice & Bias Analysis** | Omitted | Explicit demographic & behavior subgroup evaluation (age > 50, low spend, tenure segments) |
| **Results Authenticity** | Unverified console stdout (`print`) | Machine-verifiable `results.json` + canonical SHA-256 literal hash tracking |
| **Verification & Tests** | 0 tests run | This repo's suite: **225 passed, 2 skipped, 0 failed** (Python 3.14 / Windows locally; CI runs the same suite on 3.10-3.13, Ubuntu and Windows) + report linter on every report |
| **Deliverables & Audits** | 1 standalone Python file | 4 production markdown reports (Brief, Audit, Card, Final Report) + serialized joblib artifact |

### Scope of this demonstration (read before quoting it)

The two rows above come from a run on a **separate churn project that is not part of this
repository**; only the terminal captures are kept in `assets/`. The counts in the *Verification &
Tests* row are the only numbers here taken from **this** repository, and you can reproduce them:

```bash
pip install -r requirements-dev.txt && pytest
```

Everything else in this repo (helpers, tests, reports gate, frozen-set hash) is reproducible from
the code. The churn numbers are a demonstration, not a benchmark result.

### Visual proof

#### Vanilla Agent: ad-hoc script (console stdout, zero tests, hardcoded paths)

![Vanilla Agent benchmark](assets/without_skill.png)

#### Agent + SeniorDS: production lifecycle (results provenance, full audit)

![Agent + skill benchmark](assets/with_Skill.png)
