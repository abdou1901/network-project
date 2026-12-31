# Submission Inventory

## Included directories

- `datasets/` — official training, TEST A and TEST B data.
- `src/` — implementation modules.
- `scripts/` — preparation, training, experiment and visualization scripts.
- `tests/` — unit and integration tests.
- `organizer/` — offline oracle implementation.
- `artifacts/` — models, metadata and reports.
- `experiment_results/` — TEST A evidence and existing vectors/results.
- `final_evaluation/` — coordinator-only TEST B outputs.
- `reference_implementations/` — reference implementation index.
- `challenges/` — original challenge folders.
- `challenge_zips/` — ten original challenge ZIP archives.
- `documentation/` — reports, audit documents and study PDFs.

## Datasets

- Official training: `datasets/training/UNSW_NB15_training-set.csv`
- TEST A: `datasets/development/TEST_A.csv`
- TEST B: `datasets/final_evaluation/TEST_B.csv`

TEST B original SHA-256: `01e2b3054583893728b76160fc235af4700bc7c4c12080b037e297f22ccd99c0`
TEST B copied SHA-256: `01e2b3054583893728b76160fc235af4700bc7c4c12080b037e297f22ccd99c0`
TEST B hash match: `PASS`

## Trained models

- XGBoost
- Random Forest
- PyTorch MLP
- Decision Tree
- Logistic Regression

Each is present under `artifacts/models/` with corresponding metadata.

## Results and evidence

TEST A result directories and files, all ten challenge ZIPs, and the complete existing TEST B coordinator output directory are included.

## Challenge ZIP verification

- `bim.zip`: `PASS` (15 members)
- `deepfool.zip`: `PASS` (15 members)
- `feature_corruption.zip`: `PASS` (21 members)
- `fgsm.zip`: `PASS` (15 members)
- `graybox_surrogate_transfer.zip`: `PASS` (12 members)
- `hard_label_oracle.zip`: `PASS` (13 members)
- `pgd.zip`: `PASS` (15 members)
- `score_based_oracle.zip`: `PASS` (13 members)
- `universal_perturbation.zip`: `PASS` (15 members)
- `zero_query_transfer.zip`: `PASS` (12 members)

## Missing research artifacts

- No independent TEST B UAP perturbation artifact was available.
- No budget-specific saved B1 hard-label surrogate artifacts were available.
- No budget-specific saved B1 score-based surrogate artifacts were available.

## Deliberately excluded

- `.venv/`, caches and temporary/development directories.
- Original personal environment and editor configuration.
- Duplicate original testing data. TEST B is retained as the professor-only independent test dataset.

## Reproducibility limitations

Missing artifacts above prevent the corresponding final TEST B reproductions. Existing available experiments remain reproducible as documented.

## Inventory totals

- Included files: 409
- Uncompressed submission size: 399789323 bytes
- Final ZIP size: 153420135 bytes
