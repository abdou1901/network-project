# Final Completion Report

## Dataset

- Official training file: `Dataset/UNSW_NB15_training-set.csv`, 82,332 rows.
- Official testing file: `Dataset/UNSW_NB15_testing-set.csv`, 175,341 rows.
- Target: `label`; 0 = Normal, 1 = Attack.
- Excluded: `id` (identifier), `attack_cat` (category/target leakage), `label` (target).
- Categorical features: `proto`, `service`, `state`.
- Numerical features: 39 remaining model features.
- Missing values: none in official training/testing CSVs.
- Raw `UNSW-NB15_1.csv` through `_4.csv` are headerless/legacy files and were not combined with the official sets.
- Preprocessing: median imputation and StandardScaler for numerical features; most-frequent imputation and one-hot encoding with unknown-category handling for categorical features.
- Training/validation: official training split, 69,982 / 12,350 rows, stratified, seed 42.
- TEST A: 87,670 rows, `data/team_test/test_a_team.csv`.
- TEST B: 87,671 rows, `organizer/private_data/test_b_private.csv`.
- Split metadata: `artifacts/reports/split_metadata.json`.

## Model training

Actual 15% validation metrics:

| Model | Accuracy | Macro F1 | Attack Recall | FPR | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost | 0.977409 | 0.977207 | 0.973088 | 0.017297 | 0.997559 | 0.998131 |
| Random Forest | 0.970283 | 0.970044 | 0.962206 | 0.019820 | 0.996243 | 0.997103 |
| PyTorch MLP | 0.962996 | 0.962651 | 0.961765 | 0.035495 | 0.993742 | 0.995324 |
| Decision Tree | 0.958785 | 0.958445 | 0.952794 | 0.033874 | 0.991361 | 0.991538 |
| Logistic Regression | 0.921781 | 0.921302 | 0.907941 | 0.061261 | 0.978481 | 0.984005 |
| Linear SVM | 0.915789 | 0.915328 | 0.898676 | 0.063243 | 0.978222 | 0.983810 |

Selected for retraining on the complete official training file:

1. XGBoost
2. Random Forest
3. PyTorch MLP
4. Decision Tree
5. Logistic Regression

Excluded: Linear SVM, lowest validation macro-F1 among the executed candidates.

Artifacts:

- `artifacts/models/*.joblib`
- `artifacts/metadata/*.json`
- `artifacts/metadata/model_registry.json`
- Reload and prediction integration tests passed.

## Experiments

Supported white-box gradient attacks: FGSM, PGD, BIM, DeepFool, and universal perturbations for Logistic Regression and PyTorch MLP.

Unsupported standard gradient attacks:

- Decision Tree
- Random Forest
- XGBoost

Those unsupported combinations are documented rather than forced. Transfer, B1 oracle, B2 transfer, and feature-corruption workflows support the relevant selected model families.

Compatibility and catalog:

- `artifacts/reports/experiment_compatibility.csv`
- `artifacts/reports/challenge_catalog.csv`
- `artifacts/reports/challenge_catalog.md`

## Team packages

Ten ZIP packages are present in `challenge_zips/`:

- FGSM
- PGD
- BIM
- DeepFool
- Universal perturbation
- Gray-box surrogate transfer
- Hard-label oracle
- Score-based oracle
- B2 zero-query transfer
- Feature corruption

The hard-label oracle smoke test returned only binary decisions. The score-based interface is implemented separately and exposes permitted scores only.

## Security and isolation

- TEST B was not included in participant packages.
- The complete official test file was not included in participant packages.
- B1 packages contain no target model files.
- Gray-box and B2 packages contain no target fitted parameters or target-specific predictions.
- TEST B remains in `organizer/private_data/`.

## Final evaluation

- `scripts/final_evaluate.py` computes clean metrics and correct adversarial ASR.
- ASR denominator is malicious samples initially correctly classified as malicious.
- TEST A smoke evaluation for XGBoost completed and passed.
- TEST B independent evaluation remains coordinator-controlled and must not run until participant submissions are finalized.
