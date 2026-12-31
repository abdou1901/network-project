# Final TEST B Completion Summary

## Executed

- TEST A preflight for all five target artifacts.
- Frozen manifest creation and SHA-256 verification.
- TEST B white-box FGSM, PGD, BIM and DeepFool evaluation.
- TEST B gray-box and B2 surrogate transfer evaluation.
- TEST B Gaussian feature-corruption evaluation.
- TEST B clean model baselines.
- TEST A versus TEST B aggregate comparisons.
- Private per-sample hash audit records and perturbation vectors.
- Private comparison visualizations.

## Not executed

- Universal perturbation: no standalone frozen TEST-A perturbation artifact exists.
- B1 hard-label: no saved TEST-A-trained surrogate exists for 500, 1,000 or 2,000 queries.
- B1 score-based: no saved TEST-A-trained surrogate exists for 500, 1,000 or 2,000 queries.

## Isolation

- Participant ZIPs were not modified.
- TEST B remains in `organizer/private_data/test_b_private.csv`.
- Raw TEST B-dependent vectors and predictions are stored only under `organizer/private_data/final_results/`.
- No TEST B data was copied into participant directories.
