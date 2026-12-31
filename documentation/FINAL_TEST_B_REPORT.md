# FINAL TEST B REPORT

## Executive Summary

This report presents the independent TEST B evaluation using frozen TEST A-derived configurations. Five target models were loaded and evaluated; 80 aggregate white-box rows, 10 surrogate rows, and 25 feature-corruption rows were generated. B1 hard/score and universal perturbation could not be evaluated because no saved TEST-A-trained B1 surrogates or standalone frozen UAP perturbation artifact was available.

## Dataset and Protocol

- TEST B rows: 87,671.
- Dataset: `organizer/private_data/test_b_private.csv`.
- Random seed: 42.
- Frozen manifest: `organizer/private_data/final_results/manifest/final_evaluation_manifest.json`.
- Manifest SHA-256: `61664db8898b40ffd552b8a3e02312ec80b35db242eb8177da1cac52108e5195`.
- Target models were not retrained.
- TEST B was not used to select or tune parameters.

## Model Baselines

| Model | Accuracy | Macro-F1 | Attack recall | FPR | FNR |
|---|---:|---:|---:|---:|---:|
| xgboost | 0.8998 | 0.8916 | 0.8628 | 0.0214 | 0.1372 |
| random_forest | 0.9007 | 0.8925 | 0.8640 | 0.0212 | 0.1360 |
| multilayer_perceptron | 0.8989 | 0.8902 | 0.8662 | 0.0316 | 0.1338 |
| decision_tree | 0.8893 | 0.8810 | 0.8475 | 0.0215 | 0.1525 |
| logistic_regression | 0.8618 | 0.8532 | 0.8106 | 0.0291 | 0.1894 |


## White-Box Results

FGSM, PGD, BIM and DeepFool were regenerated directly on TEST B using the frozen standardized epsilon, step and iteration configurations. Each transfer row uses a target-specific malicious clean-prediction denominator.

### Source/epsilon aggregates

| Source | Attack | Epsilon | TEST B mean ASR |
|---|---|---:|---:|
| logistic_regression | bim | 0.25 | 0.4714 |
| logistic_regression | bim | 0.50 | 0.5953 |
| multilayer_perceptron | bim | 0.25 | 0.3668 |
| multilayer_perceptron | bim | 0.50 | 0.5942 |
| logistic_regression | deepfool | 0.02 | 0.3903 |
| multilayer_perceptron | deepfool | 0.02 | 0.4958 |
| logistic_regression | fgsm | 0.10 | 0.2879 |
| logistic_regression | fgsm | 0.25 | 0.4618 |
| logistic_regression | fgsm | 0.50 | 0.5855 |
| multilayer_perceptron | fgsm | 0.10 | 0.1696 |
| multilayer_perceptron | fgsm | 0.25 | 0.3364 |
| multilayer_perceptron | fgsm | 0.50 | 0.4995 |
| logistic_regression | pgd | 0.25 | 0.4714 |
| logistic_regression | pgd | 0.50 | 0.5953 |
| multilayer_perceptron | pgd | 0.25 | 0.3699 |
| multilayer_perceptron | pgd | 0.50 | 0.5626 |


### Cross-target averages

| Attack | Target | TEST B mean ASR |
|---|---|---:|
| bim | decision_tree | 0.6462 |
| bim | logistic_regression | 0.9582 |
| bim | multilayer_perceptron | 0.6637 |
| bim | random_forest | 0.0966 |
| bim | xgboost | 0.1700 |
| deepfool | decision_tree | 0.6367 |
| deepfool | logistic_regression | 0.9679 |
| deepfool | multilayer_perceptron | 0.5025 |
| deepfool | random_forest | 0.0026 |
| deepfool | xgboost | 0.1055 |
| fgsm | decision_tree | 0.6609 |
| fgsm | logistic_regression | 0.7512 |
| fgsm | multilayer_perceptron | 0.4217 |
| fgsm | random_forest | 0.0276 |
| fgsm | xgboost | 0.0891 |
| pgd | decision_tree | 0.6097 |
| pgd | logistic_regression | 0.9561 |
| pgd | multilayer_perceptron | 0.6692 |
| pgd | random_forest | 0.0981 |
| pgd | xgboost | 0.1660 |


A 95% Wilson interval is retained per aggregate in the white-box CSV fields `attack_success_rate_ci95_low` and `attack_success_rate_ci95_high`.

## Universal Adversarial Perturbations

NOT EVALUATED. The required standalone frozen TEST-A UAP vector/perturbation artifact was not present. Existing files are per-sample perturbed vectors rather than a reusable universal perturbation.

## Gray-Box Results

The existing public logistic surrogate was reused. TEST B surrogate/target agreement and transfer ASR are in `graybox/graybox_results.csv`.

| Threat | Target | Agreement | Transfer ASR |
|---|---|---:|---:|
| GRAY-BOX | xgboost | 0.9264 | 0.1438 |
| GRAY-BOX | random_forest | 0.9276 | 0.1179 |
| GRAY-BOX | multilayer_perceptron | 0.9343 | 0.5078 |
| GRAY-BOX | decision_tree | 0.9211 | 0.8571 |
| GRAY-BOX | logistic_regression | 1.0000 | 0.9971 |
| B2 | xgboost | 0.9264 | 0.1438 |
| B2 | random_forest | 0.9276 | 0.1179 |
| B2 | multilayer_perceptron | 0.9343 | 0.5078 |
| B2 | decision_tree | 0.9211 | 0.8571 |
| B2 | logistic_regression | 1.0000 | 0.9971 |


## B1 Results

NOT EVALUATED. No saved TEST-A-trained hard-label or score-based surrogate exists for query budgets 500, 1,000 and 2,000. The final manifest documents this limitation. No TEST B oracle queries were made.

## B2 Results

The existing public logistic surrogate was reused with zero target queries. Coordinator-side transfer was evaluated against all five targets.

| Threat | Target | Agreement | Transfer ASR |
|---|---|---:|---:|
| GRAY-BOX | xgboost | 0.9264 | 0.1438 |
| GRAY-BOX | random_forest | 0.9276 | 0.1179 |
| GRAY-BOX | multilayer_perceptron | 0.9343 | 0.5078 |
| GRAY-BOX | decision_tree | 0.9211 | 0.8571 |
| GRAY-BOX | logistic_regression | 1.0000 | 0.9971 |
| B2 | xgboost | 0.9264 | 0.1438 |
| B2 | random_forest | 0.9276 | 0.1179 |
| B2 | multilayer_perceptron | 0.9343 | 0.5078 |
| B2 | decision_tree | 0.9211 | 0.8571 |
| B2 | logistic_regression | 1.0000 | 0.9971 |


## Robustness Results

Feature corruption used the same 87,671 TEST B samples for clean and corrupted predictions at intensities 0.01, 0.05, 0.10, 0.25 and 0.50.

| Model | Clean Accuracy | Corrupted Accuracy | Clean Macro-F1 | Corrupted Macro-F1 | Clean Recall | Corrupted Recall |
|---|---:|---:|---:|---:|---:|---:|
| xgboost | 0.8998 | 0.7984 | 0.8916 | 0.7498 | 0.8628 | 0.9103 |
| random_forest | 0.9007 | 0.8616 | 0.8925 | 0.8368 | 0.8640 | 0.9190 |
| multilayer_perceptron | 0.8989 | 0.8505 | 0.8902 | 0.8358 | 0.8662 | 0.8448 |
| decision_tree | 0.8893 | 0.5656 | 0.8810 | 0.5350 | 0.8475 | 0.6039 |
| logistic_regression | 0.8618 | 0.7627 | 0.8532 | 0.7538 | 0.8106 | 0.7004 |


## Feature Validity

- Mean individual numeric value observed-range validity across white-box rows: 64.0190%.
- Mean complete-sample observed-range validity across white-box rows: 0.0000%.
- Categorical changes and non-finite/negative-value counts are retained in white-box result rows.
- These values measure observed training-range feature-space validity only.
- Domain validity and traffic-level realizability are not established.

## TEST A vs TEST B

The table below compares existing TEST A aggregates with the independent TEST B aggregates. TEST A and TEST B are not averaged.

| Attack | Source | Epsilon | TEST A ASR | TEST B ASR | Difference |
|---|---|---:|---:|---:|---:|
| bim | logistic_regression | 0.25 | 0.4624 | 0.4714 | 0.0090 |
| bim | logistic_regression | 0.50 | 0.5825 | 0.5953 | 0.0129 |
| bim | multilayer_perceptron | 0.25 | 0.3727 | 0.3668 | -0.0059 |
| bim | multilayer_perceptron | 0.50 | 0.6049 | 0.5942 | -0.0107 |
| deepfool | logistic_regression | 0.02 | 0.3781 | 0.3903 | 0.0122 |
| deepfool | multilayer_perceptron | 0.02 | 0.4991 | 0.4958 | -0.0033 |
| fgsm | logistic_regression | 0.10 | 0.2895 | 0.2879 | -0.0017 |
| fgsm | logistic_regression | 0.25 | 0.4642 | 0.4618 | -0.0025 |
| fgsm | logistic_regression | 0.50 | 0.5875 | 0.5855 | -0.0020 |
| fgsm | multilayer_perceptron | 0.10 | 0.1572 | 0.1696 | 0.0124 |
| fgsm | multilayer_perceptron | 0.25 | 0.3322 | 0.3364 | 0.0042 |
| fgsm | multilayer_perceptron | 0.50 | 0.4937 | 0.4995 | 0.0059 |
| pgd | logistic_regression | 0.25 | 0.4624 | 0.4714 | 0.0090 |
| pgd | logistic_regression | 0.50 | 0.5825 | 0.5953 | 0.0129 |
| pgd | multilayer_perceptron | 0.25 | 0.3770 | 0.3699 | -0.0071 |
| pgd | multilayer_perceptron | 0.50 | 0.5719 | 0.5626 | -0.0093 |
| universal | logistic_regression | 0.50 | 0.5451 | nan | nan |
| universal | multilayer_perceptron | 0.50 | 0.4629 | nan | nan |


A dedicated surrogate TEST A/B comparison is in `aggregate_results/surrogate_testa_vs_testb.csv`. A feature-corruption comparison is in `aggregate_results/corruption_testa_vs_testb.csv`.

## Limitations

- TEST B sample-specific results remain coordinator-private.
- UAP cannot be independently evaluated without a frozen standalone perturbation.
- B1 cannot be held-out evaluated without saved budget-specific surrogates.
- Gray-box and B2 currently reuse the same public logistic surrogate.
- Strict observed-range validity does not establish protocol or traffic realizability.
- CIs are provided for white-box ASR where denominator counts support them.

## Conclusion

TEST B results reproduce the strongest qualitative pattern: direct gradient perturbations generally remain effective against Logistic Regression and often transfer to MLP/Decision Tree, while XGBoost and Random Forest remain less susceptible. Public-surrogate transfer also remains strongest against Logistic, MLP and Decision Tree. Feature corruption produces measurable degradation across all five models. UAP and B1 results remain unavailable rather than being invented.
