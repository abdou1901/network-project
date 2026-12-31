# UNSW-NB15 Adversarial IDS Research Project

This project trains five binary IDS classifiers, protects a private 50% test split, and generates threat-model-specific challenge packages.

## Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Commands

```bash
.venv/bin/python scripts/inspect_dataset.py
.venv/bin/python scripts/prepare_splits.py
.venv/bin/python scripts/train_models.py
.venv/bin/python scripts/generate_challenges.py
```

## Important paths

- Official data: `Dataset/`
- Training/validation: `data/processed/`
- Participant TEST A: `data/team_test/test_a_team.csv`
- Coordinator-only TEST B: `organizer/private_data/test_b_private.csv`
- Selected model artifacts: `artifacts/models/`
- Model metadata and registry: `artifacts/metadata/`
- Reports: `artifacts/reports/`
- Participant ZIPs: `challenge_zips/`

Never include TEST B or the complete official test file in participant packages.

## Threat-model packages

- White-box: actual compatible model artifacts.
- Gray-box: public methodology and TEST A; no target artifacts.
- B1: coordinator-side offline oracle; participants receive clients, not target artifacts.
- B2: public data and TEST A; no target predictions, artifacts, or query access.
- Feature corruption: robustness testing against the selected models.

## Offline oracles

Run each oracle from the coordinator environment:

```bash
.venv/bin/python scripts/run_oracle.py \
  --target artifacts/models/logistic_regression.joblib \
  --mode hard --budget 10000 --port 8765
```

```bash
.venv/bin/python scripts/run_oracle.py \
  --target artifacts/models/logistic_regression.joblib \
  --mode score --budget 10000 --port 8766
```

Oracles accept local JSON HTTP POST requests and expose only the permitted output.

## Final independent evaluation

TEST B must remain coordinator-only. Example:

```bash
.venv/bin/python scripts/final_evaluate.py \
  --test-csv organizer/private_data/test_b_private.csv \
  --model artifacts/models/xgboost.joblib \
  --output artifacts/reports/test_b_xgboost.json
```

To evaluate submitted perturbations, pass `--adversarial-csv` with generated feature vectors.

## Experimental implementation (TEST A)

```bash
.venv/bin/python scripts/run_adversarial_experiments.py --attack fgsm --limit 2000 --fgsm-eps 0.1 0.25 0.5
.venv/bin/python scripts/run_feature_corruption.py
.venv/bin/python scripts/run_surrogate_experiments.py --mode attacker
.venv/bin/python scripts/run_surrogate_experiments.py --mode coordinator
.venv/bin/python scripts/run_b1_experiments.py --mode hard --target logistic_regression --budgets 500 1000 2000
.venv/bin/python scripts/run_b1_experiments.py --mode score --target logistic_regression --budgets 500 1000 2000
.venv/bin/python scripts/generate_research_visualizations.py
```

Executed results are in `experiment_results/`. Research documentation is in:

- `FINAL_RESEARCH_REPORT.md`
- `EXPERIMENT_METHODOLOGY.md`
- `EXPERIMENT_COMPATIBILITY.md`
- `REFERENCE_IMPLEMENTATIONS_README.md`

## Feature-space limitation

UNSW-NB15 is pre-extracted CSV data. Perturbation success demonstrates feature-space classifier vulnerability only. It does not establish domain-valid or actual PCAP/traffic-level realizability.
