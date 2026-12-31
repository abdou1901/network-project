# University Research Submission

## Project overview

This repository studies adversarial feature-space manipulation of machine-learning-based network intrusion detection systems using UNSW-NB15. It includes five trained target models, white-box and transfer experiments, offline oracle infrastructure, surrogate experiments, feature corruption, TEST A development results, and authorized TEST B final evaluation outputs.

## Research scope

The system operates on pre-extracted network-flow CSV features. It does not prove packet-level or traffic-level evasion.

## Datasets

- Training: `datasets/training/UNSW_NB15_training-set.csv`
- TEST A: `datasets/development/TEST_A.csv`
- TEST B: `datasets/final_evaluation/TEST_B.csv`

TEST B is intentionally included for professor evaluation and is excluded from participant challenge ZIPs.

## Models

XGBoost, Random Forest, PyTorch MLP, Decision Tree and Logistic Regression. Artifacts and metadata are under `artifacts/`.

## Experiments

- FGSM, PGD, BIM, DeepFool and Universal Adversarial Perturbations
- Gray-box surrogate transfer
- B1 hard-label oracle
- B1 score-based oracle
- B2 zero-query transfer
- Gaussian feature corruption

## Threat models

White-box, gray-box, black-box decision-based, black-box score-based and zero-query transfer assumptions are documented in `documentation/` and `final_evaluation/`.

## Important limitations

- Independent TEST B UAP evaluation was not possible because no standalone frozen TEST-A perturbation artifact was saved.
- Independent TEST B hard-label and score-based evaluations were not possible because budget-specific B1 surrogate artifacts were not saved.
- Exploratory B1 TEST A surrogate agreement was measured on queried training samples, not held-out samples.
- Gray-box and B2 used the same public Logistic Regression surrogate and identical vectors.
- Feature validity was observed-range checking, not protocol or traffic realizability.

## Installation

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Reproduction

```bash
.venv/bin/python scripts/inspect_dataset.py
.venv/bin/python scripts/prepare_splits.py
.venv/bin/python scripts/train_models.py
.venv/bin/python scripts/run_adversarial_experiments.py --attack fgsm --limit 2000 --fgsm-eps 0.1 0.25 0.5
.venv/bin/python scripts/run_feature_corruption.py
.venv/bin/python scripts/run_surrogate_experiments.py --mode coordinator
.venv/bin/python scripts/run_b1_experiments.py --mode hard --target logistic_regression --budgets 500 1000 2000
.venv/bin/python scripts/run_b1_experiments.py --mode score --target logistic_regression --budgets 500 1000 2000
```

The final TEST B evaluation requires the included private file and target artifacts. It is coordinator-controlled.

## Key documentation

- `documentation/FINAL_RESEARCH_REPORT.md`
- `documentation/FINAL_TEST_B_REPORT.md`
- `documentation/FINAL_COMPLETION_SUMMARY.md`
- `documentation/TEAM_RESEARCH_STUDY_BOOK.pdf`
- `documentation/TEAM_PRESENTATION_QUICK_REFERENCE.pdf`

## Repository structure

See `SUBMISSION_INVENTORY.md` for the complete inventory and `SHA256_MANIFEST.csv` for hashes.
