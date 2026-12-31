# Experimental Completion Report

## 1. Implemented

- Model adapter for all five selected targets.
- FGSM, PGD, BIM, DeepFool and universal perturbations.
- Independent gray-box/B2 logistic surrogate training.
- Coordinator-side target evaluation for surrogate vectors.
- B1 hard-label and score-based surrogate budget sweeps.
- Gaussian feature corruption.
- ASR and macro-F1/accuracy/transfer metrics.
- Result JSON/CSV serialization and adversarial vector saving.
- TEST A/TEST B isolation documentation.
- Automated tests and visualizations.

## 2. Executed successfully

- FGSM: 2 sources, 3 epsilons, 30 source/target result rows.
- PGD: 2 sources, 2 epsilons, 20 result rows.
- BIM: 2 sources, 2 epsilons, 20 result rows.
- DeepFool: 2 sources, 10 result rows.
- Universal perturbation: 2 sources, 10 result rows.
- Feature corruption: 5 intensities, 5 models.
- Gray-box/B2: 2 threat modes, 5 targets.
- B1: 2 oracle modes, 3 budgets, Logistic target.
- Automated suite: 8 tests passed.

## 3. Executed unsuccessfully

No experiment remains in an executable fail state. Earlier implementation runs encountered adapter/pipeline issues, which were corrected and rerun.

## 4. Measured attack success

- Highest mean FGSM source result: Logistic at epsilon 0.50, 58.75%.
- Highest mean PGD source result: Logistic at epsilon 0.50, 58.25%.
- Highest mean BIM source result: MLP at epsilon 0.50, 60.49%.
- DeepFool: Logistic 37.81%, MLP 49.91%.
- Universal: Logistic 54.51%, MLP 46.29%.

## 5. Transfer and surrogate results

The public logistic surrogate measured 100% transfer ASR against Logistic, 79.86% against MLP, 87.34% against Decision Tree, 14.49% against XGBoost, and 11.53% against Random Forest.

Hard-label and score-based experiments against Logistic showed transfer ASR approximately 99.82-99.91% across budgets 500-2,000.

## 6. Feature corruption

At intensity 0.50, macro-F1 was lowest for Decision Tree (53.92%) and Logistic (75.34%), followed by XGBoost (74.79%), MLP (83.61%), and Random Forest (84.14%). These are robustness measurements, not ASR measurements.

## 7. Limitations

- Strict raw bounds produced 0% feature-space validity in white-box rows.
- B1 was exercised against Logistic Regression only.
- Representative rather than full TEST A subsets were used for expensive attacks.
- Gray-box and B2 used the same public surrogate, so their implementation currently differs by threat-model logging rather than surrogate architecture.
- TEST B was not executed.

## 8. Deliverables

- Research report: `FINAL_RESEARCH_REPORT.md`
- Methodology: `EXPERIMENT_METHODOLOGY.md`
- Compatibility: `EXPERIMENT_COMPATIBILITY.md`
- Reference instructions: `REFERENCE_IMPLEMENTATIONS_README.md`
- Isolation audit: `DATASET_ISOLATION_AUDIT.md`
- Execution log: `EXPERIMENT_EXECUTION_LOG.md`
- Result directory: `experiment_results/`
- Charts: `artifacts/reports/plots/`

## 9. Remaining manual tasks

- Independently evaluate submitted perturbations against TEST B.
- Add deeper B1 coverage across every target.
- Add gray/B2 surrogate architecture comparisons.
- Perform domain-valid/traffic-realizable validation outside this CSV-only project.
