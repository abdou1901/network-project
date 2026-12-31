# REPRODUCIBILITY_AUDIT.md

## Environment

- Python: 3.12
- Dependency manifest: `../configurations/requirements.txt`
- Random seed: 42 for experimental runners where defined.
- Required model artifact class: joblib serialization containing preprocessing, estimator/model, model type and metadata.

## Required existing artifacts

- Five selected model `.joblib` artifacts under the original `artifacts/models/` directory.
- TEST A only at `data/team_test/test_a_team.csv`.
- Official public training CSV at `Dataset/UNSW_NB15_training-set.csv` for surrogate training.
- Model/feature metadata under `artifacts/metadata/`.

## Reproduction commands

```bash
.venv/bin/python scripts/run_adversarial_experiments.py --attack fgsm --limit 2000 --fgsm-eps 0.1 0.25 0.5
.venv/bin/python scripts/run_adversarial_experiments.py --attack pgd --limit 500 --pgd-eps 0.25 0.5
.venv/bin/python scripts/run_adversarial_experiments.py --attack bim --limit 500 --bim-eps 0.25 0.5
.venv/bin/python scripts/run_adversarial_experiments.py --attack deepfool --limit 200
.venv/bin/python scripts/run_adversarial_experiments.py --attack universal --limit 500
.venv/bin/python scripts/run_feature_corruption.py
.venv/bin/python scripts/run_surrogate_experiments.py --mode coordinator
.venv/bin/python scripts/run_b1_experiments.py --mode hard --target logistic_regression --budgets 500 1000 2000
.venv/bin/python scripts/run_b1_experiments.py --mode score --target logistic_regression --budgets 500 1000 2000
```

TEST B must not be supplied to these commands.
