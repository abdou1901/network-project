# FINAL_RESEARCH_REPORT.md

## Abstract

This study evaluated adversarial and robustness experiments against five UNSW-NB15 binary IDS classifiers using TEST A only. FGSM, PGD, BIM, DeepFool, universal perturbations, independent surrogate transfer, hard/score oracle experiments, and Gaussian feature corruption were executed. Direct gradient attacks were limited to Logistic Regression and the PyTorch MLP. Actual ASR and transfer results show substantial source/target-dependent differences and no evidence that success implies traffic-level evasion.

## Dataset

UNSW-NB15 official training and test files were used. TEST A contained 87,670 records and was the only test portion executed. TEST B remained private and untouched. `id`, `attack_cat`, and `label` were excluded from model inputs. Three categorical features were one-hot encoded and numerical features were median-imputed and standardized.

## Model architectures

The selected targets were XGBoost, Random Forest, PyTorch MLP, Decision Tree, and Logistic Regression. Historical validation macro-F1 scores were XGBoost 97.72%, Random Forest 97.00%, MLP 96.27%, Decision Tree 95.84%, and Logistic Regression 92.13%.

## Threat models

The report covers white-box gradient access, gray-box independent surrogate transfer, B1 hard-label and score access, B2 zero-query transfer, and feature corruption robustness.

## Attack methodology

The implementation operates in standardized numerical feature dimensions and preserves categorical values. FGSM and iterative methods apply sign-based or gradient-based updates with standardized epsilon bounds. DeepFool estimates an approximate boundary step. Universal perturbation learns a shared bounded perturbation on the development subset.

## Experimental setup

All runs used seed 42. FGSM used 2,000 eligible malicious TEST A samples per source. PGD and BIM used 500 samples, DeepFool used 200, universal perturbations used 500, corruption used 10,000, surrogate transfer used 2,000, and B1 used 500/1,000/2,000 query budgets.

## Results

### White-box attacks

Mean transfer ASR across target models at epsilon 0.50 was:

- Logistic source: FGSM 58.75%, PGD 58.25%, BIM 58.25%.
- MLP source: BIM 60.49%, PGD 57.19%, FGSM 49.37%.

At epsilon 0.50, mean target ASR was high for Logistic Regression and substantial for MLP and Decision Tree, but lower for XGBoost and Random Forest.

Representative target averages:

| Attack | Logistic | MLP | Decision Tree | Random Forest | XGBoost |
|---|---:|---:|---:|---:|---:|
| FGSM | 99.67% | 77.66% | 77.23% | 6.83% | 8.91% |
| PGD | 99.78% | 87.92% | 67.72% | 15.17% | 18.00% |
| BIM | 99.56% | 88.32% | 74.85% | 15.80% | 18.31% |

DeepFool produced mean ASR of 37.81% from Logistic Regression and 49.91% from MLP. Universal perturbation produced 54.51% and 46.29% mean transfer ASR for Logistic and MLP sources.

### Transfer and surrogate experiments

The public-data logistic surrogate achieved 100% transfer ASR against the Logistic target, 79.86% against MLP, 87.34% against Decision Tree, 14.49% against XGBoost, and 11.53% against Random Forest. Gray-box and B2 produced the same transfer vector set in this implementation because both used the same independently trained public-data surrogate and epsilon.

### B1 results

Against the Logistic target:

| Oracle | Budget | Surrogate agreement | Transfer ASR |
|---|---:|---:|---:|
| Hard-label | 500 | 96.40% | 99.91% |
| Hard-label | 1,000 | 96.50% | 99.91% |
| Hard-label | 2,000 | 95.75% | 99.91% |
| Score | 500 | 94.40% | 99.82% |
| Score | 1,000 | 93.40% | 99.91% |
| Score | 2,000 | 93.85% | 99.91% |

In this limited logistic-target experiment, hard and score surrogate agreement and transfer ASR were similar.

### Feature corruption

With Gaussian corruption intensity 0.50:

| Model | Accuracy | Macro-F1 | Attack recall | FPR | FNR |
|---|---:|---:|---:|---:|---:|
| XGBoost | 79.88% | 74.79% | 91.42% | 44.93% | 8.58% |
| Random Forest | 86.63% | 84.14% | 92.48% | 25.96% | 7.52% |
| MLP | 85.17% | 83.61% | 84.95% | 14.37% | 15.05% |
| Decision Tree | 57.08% | 53.92% | 60.99% | 51.32% | 39.01% |
| Logistic | 76.29% | 75.34% | 70.25% | 10.71% | 29.75% |

Feature corruption is a robustness measurement, not classified here as a successful adversarial evasion attack.

## Comparative analysis

Gradient access materially affected source effectiveness, but transfer varied more strongly by evaluation target. Logistic and MLP perturbations were commonly effective against Logistic/MLP/Decision Tree targets, while XGBoost and Random Forest were comparatively resistant to the implemented transfer vectors. The public surrogate transferred strongly to its known logistic family and MLP/Decision Tree, but less strongly to tree ensembles. Hard-label and score oracle experiments showed similar target transfer in the measured logistic-target setting.

## Feature-validity findings

The white-box runner reported 0% raw feature-space validity under strict training-minimum/maximum bounds for the tested epsilon runs. This is evidence that some perturbations left observed numerical ranges. Categorical features remained unchanged. Domain validity and traffic-level realizability were not established.

## Limitations

- TEST A subset limits and not the full TEST A were used for several attacks.
- Real attack behavior may differ with domain-constrained or traffic-realizable transformations.
- The B1 experiment was executed against one target model.
- Gray/B2 comparison used the same independent logistic surrogate and is not an architecture diversity study.
- Statistical significance was not claimed.
- TEST B was not used.

## Conclusion

Measured TEST A results demonstrate real classifier vulnerability to feature-space perturbations, especially direct gradient attacks and public-surrogate transfer to Logistic, MLP and Decision Tree targets. XGBoost and Random Forest showed lower transfer susceptibility. Hard and score access were both effective in the logistic-target setup, and feature corruption caused measurable degradation. These observations do not establish actual network traffic evasion.
