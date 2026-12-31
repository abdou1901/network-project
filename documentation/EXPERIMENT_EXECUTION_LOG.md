# Experiment Execution Log

- `2026-12-25`: FGSM executed on TEST A, 2,000 eligible samples per source, epsilons 0.10/0.25/0.50.
- `2026-12-25`: PGD executed on TEST A, 500 eligible samples, epsilons 0.25/0.50.
- `2026-12-25`: BIM executed on TEST A, 500 eligible samples, epsilons 0.25/0.50.
- `2026-12-25`: DeepFool executed on TEST A, 200 eligible samples, 30 iterations.
- `2026-12-25`: Universal perturbation executed on TEST A, 500 samples, epsilon 0.50.
- `2026-12-25`: Gaussian feature corruption executed on 10,000 TEST A samples.
- `2026-12-25`: Independent gray/B2 logistic surrogate vectors generated and coordinator-evaluated on 2,000 TEST A samples.
- `2026-12-25`: B1 hard-label and score experiments executed for Logistic Regression target with budgets 500/1,000/2,000.
- All result rows, JSON reports, plots and generated adversarial vectors are retained under `experiment_results/` and `artifacts/reports/plots/`.
