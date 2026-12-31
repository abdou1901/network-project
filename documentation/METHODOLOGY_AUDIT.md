# METHODOLOGY_AUDIT.md

## A. Attack success rate
PASS WITH LIMITATIONS. `src/evaluation/metrics.py` sets the denominator to malicious samples whose clean prediction is 1 and the numerator to those samples subsequently predicted 0. White-box transfer rows additionally restrict the denominator to target-model correctly classified malicious samples.

## B. White-box implementation
PASS WITH LIMITATIONS. FGSM, PGD, BIM and universal perturbations operate on standardized numerical feature dimensions and convert deltas back to raw numerical units. Categorical features are preserved. However, direct epsilons are standardized perturbation magnitudes, not a domain-valid raw feature bound. PGD and BIM implementations differ mainly in random initialization and BIM lacks PGD random start.

## C. PGD and BIM
PGD initializes within the epsilon ball using seed 42, then clips each projected step. BIM starts at the clean standardized sample and applies iterative sign steps without random initialization. Both clip to standardized bounds.

## D. DeepFool
PASS WITH LIMITATIONS. The implementation uses logits/scores, per-sample gradients and an approximate linear boundary step. It does not solve a certified or exact multi-class boundary problem and should be described as an approximation. Its objective is to move positive attack predictions toward normal.

## E. Universal perturbations
PASS WITH LIMITATIONS. A single perturbation vector is initialized and iteratively averaged across currently detected samples, bounded by epsilon, and applied to all rows. However, the implementation generated and evaluated perturbations on the same development subset and no disjoint test subset is reported.

## F. Gray-box and B2 independence
PASS WITH LIMITATIONS. `run_surrogate_experiments.py` trains a logistic surrogate solely from public official training data and never loads targets in attacker mode. Gray-box and B2 use identical surrogate generation and vector files, differing only in threat-model labels. B2 therefore satisfies no-query generation in the provided implementation, but should not be presented as architecturally distinct from gray-box.

## G. B1 methodology
PASS WITH LIMITATIONS. The oracle server exposes only decisions or scores and has a budget. The B1 runner reports agreement by comparing surrogate predictions to target outputs on the same first-budget query rows used to fit preprocessing and the surrogate. It is therefore in-sample agreement, not independent held-out generalization. Query samples and attack evaluation samples overlap; this should be stated explicitly. The first-budget row is 500 of the 2,000 TEST A sample, not a disjoint oracle test set.

## H. Feature validity
PASS WITH LIMITATIONS. The strict checker compares each generated raw numerical value against training-data minimum/maximum values and finiteness. It is equivalent to observed-range validity, not domain or traffic-level validity. Categorical fields are unchanged in gradient attack code. Standardized delta conversion uses each scaler scale, and no standardized-vs-raw mismatch was found in the adapter logic.
