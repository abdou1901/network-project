# Dataset Instructions

- Official training: `datasets/training/UNSW_NB15_training-set.csv`.
- Development TEST A: `datasets/development/TEST_A.csv`, copied exactly from the existing project split.
- Independent final TEST B: `datasets/final_evaluation/TEST_B.csv`, copied exactly from `organizer/private_data/test_b_private.csv`.
- TEST B is included here for professor evaluation. It must not be copied into participant challenge ZIPs.
- `id` and `attack_cat` are excluded from model inputs; `label` is the binary target.
- Official training split: 82,332 records; training 69,982 and validation 12,350, seed 42.
- TEST A: 87,670 records; TEST B: 87,671 records.

## Dataset provenance and redistribution

UNSW-NB15 is a public research dataset. Redistribution terms should be checked against the authoritative UNSW-NB15 dataset provider. No additional redistribution license text was available in the project; this submission records the source files and hashes without claiming a license beyond the dataset provider's terms.
