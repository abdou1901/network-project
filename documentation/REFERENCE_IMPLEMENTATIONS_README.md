# Reference Implementations

The research implementation is in `src/adversarial/` and `scripts/`.

- Model adapter: `src/adversarial/model_adapter.py`
- FGSM, PGD, BIM, DeepFool, universal: `src/adversarial/attacks.py`
- White-box runner: `scripts/run_adversarial_experiments.py`
- Feature corruption: `scripts/run_feature_corruption.py`
- Gray/B2 surrogate: `scripts/run_surrogate_experiments.py`
- B1 hard/score: `scripts/run_b1_experiments.py`
- Final private TEST B interface: `scripts/final_evaluate.py`

Reference command examples:

```bash
.venv/bin/python scripts/run_adversarial_experiments.py --attack fgsm --limit 2000 --fgsm-eps 0.1 0.25 0.5
.venv/bin/python scripts/run_adversarial_experiments.py --attack pgd --limit 500 --pgd-eps 0.25 0.5
.venv/bin/python scripts/run_feature_corruption.py
.venv/bin/python scripts/run_surrogate_experiments.py --mode attacker
.venv/bin/python scripts/run_surrogate_experiments.py --mode coordinator
.venv/bin/python scripts/run_b1_experiments.py --mode hard --target logistic_regression --budgets 500 1000 2000
.venv/bin/python scripts/run_b1_experiments.py --mode score --target logistic_regression --budgets 500 1000 2000
```

The coordinator mode loads target artifacts. Simulated participant modes do not receive or load target artifacts.
