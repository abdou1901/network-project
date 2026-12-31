# Experiment Methodology

## Dataset and isolation

All executed experiments use `data/team_test/test_a_team.csv` only. TEST B was not opened or loaded. The original test split remains unchanged under `organizer/private_data/`.

## Preprocessing

Categorical features (`proto`, `service`, `state`) use one-hot encoding with unknown-category handling. Numerical features use median imputation and standardization. Model adapters load the same fitted preprocessing object stored with each target artifact.

## Threat models

- **White-box:** logistic and PyTorch MLP gradients provide perturbation directions. Results transfer to all five targets.
- **Gray-box:** a logistic surrogate was trained independently from public official training data.
- **B1:** a coordinator-side target adapter supplied hard decisions or probabilities; the simulated attacker trained independent linear surrogates and never received target artifacts.
- **B2:** a public-data logistic surrogate was trained and frozen before coordinator-side target evaluation. No target queries or target predictions were used during vector generation.
- **Feature corruption:** Gaussian noise is added to raw numerical features at fixed fractions of training-set standard deviations.

## ASR

For a target model:

`ASR = successful evasions / initially correctly classified malicious samples`

Initially misclassified malicious samples are excluded. Transfer rows report the target-model denominator and sample count.

## Bounds and validity

White-box attacks perturb standardized numerical dimensions and convert perturbations back to raw numerical units. Categorical features remain unchanged. Feature-space validity compares generated raw numerical values against training-data minimum/maximum bounds and finiteness. Domain validity and traffic-level realizability are not proven.

## Reproducibility

All experiments use seed 42. Representative limits were:

- FGSM: 2,000 eligible samples and epsilons 0.10, 0.25, 0.50.
- PGD/BIM: 500 samples and epsilons 0.25, 0.50.
- DeepFool: 200 samples and 30 iterations.
- Universal: 500 samples and epsilon 0.50.
- Feature corruption: 10,000 TEST A samples.
- Gray-box/B2: 2,000 TEST A samples.
- B1: budgets 500, 1,000, and 2,000.
