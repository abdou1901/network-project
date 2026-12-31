# EXECUTION_EVIDENCE.md

| Experiment | Status | Evidence |
|---|---|---|
| Model loading | PASS | Existing selected-model comparison and model artifact metadata; no model binaries included in compact bundle. |
| FGSM | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | `raw_results/whitebox/whitebox_results.csv`, white-box JSON, execution log, and existing result vectors in original project. |
| PGD | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | `raw_results/whitebox/whitebox_results.csv` and execution log. |
| BIM | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | `raw_results/whitebox/whitebox_results.csv` and execution log. |
| DeepFool | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | `raw_results/whitebox/whitebox_results.csv` and execution log. |
| Universal perturbation | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | `raw_results/whitebox/whitebox_results.csv` and execution log. |
| Gray-box | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | Surrogate result CSV/JSON and public surrogate artifact in original project. |
| B1 hard-label | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | B1 CSV/JSON and oracle query log. Agreement is in-sample. |
| B1 score-based | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | B1 CSV/JSON. Score oracle server implementation exists. |
| B2 zero-query | SUCCESSFULLY EXECUTED — PASS WITH LIMITATIONS | Public-surrogate generation and coordinator transfer CSV/JSON. |
| Feature corruption | SUCCESSFULLY EXECUTED — PASS | CSV/JSON raw rows and execution log. |
| Automated tests | NOT INDEPENDENTLY VERIFIED | Test source included, but no persistent standalone pytest log was found. Existing report claimed 8 passed. |
| TEST B final evaluation | NOT EXECUTED — PASS (ISOLATION) | No audit file or script output references TEST B results. TEST B was not included or accessed in this packaging task. |
