# INDEPENDENT_AUDIT_SUMMARY.md

## 1. Project components inspected

Source adapters, white-box attacks, surrogate, B1/B2, corruption, metrics, test sources, existing result CSV/JSON, charts, execution report and challenge ZIP structure.

## 2. Experiments with verified execution evidence

FGSM, PGD, BIM, DeepFool, universal perturbation, feature corruption, gray-box/B2 transfer and B1 hard/score are supported by existing result files and an execution log. Validation is PASS WITH LIMITATIONS where no persistent run log or independent held-out metric is available.

## 3. Experiments implemented but not independently verified

Automated pytest execution lacks a persistent standalone log. Oracle HTTP score/hard smoke output is not accompanied by a timestamped server log in this bundle; existing JSONL contains only query counts/return classes.

## 4. Actual metrics that match source outputs

White-box, B1, surrogate and feature-corruption aggregate rows are present in source CSV/JSON. The detailed recalculation table is in `audits/RESULTS_VERIFICATION.md`.

## 5. Metrics that could not be verified

Independent held-out B1 surrogate agreement and a disjoint universal development/evaluation split cannot be verified from the existing aggregate records.

## 6. Methodological problems discovered

- B1 agreement is measured on the same query rows used to train the surrogate.
- Gray-box and B2 generated identical vectors because they share the same public logistic surrogate.
- Raw strict bounds report 0% validity but actual-domain and traffic validity remain unknown.
- DeepFool is an approximate linear boundary implementation, not a certified exact implementation.

## 7. Threat-model violations

NOT FOUND in static package-name audit. B2 generated no target-specific vectors in its attacker mode. However, target evaluation of submitted vectors is correctly separated into coordinator mode.

## 8. Feature-validity concerns

PASS WITH LIMITATIONS. Only observed training bounds and finiteness are checked.

## 9. Reproducibility issues

PASS WITH LIMITATIONS. Seeds and commands are documented. No standalone test log or complete package-lock environment is included. Model binaries are excluded for compactness.

## 10. Security or packaging issues

PASS. Static challenge ZIP audit found no TEST B or complete official test filename in member names.

## 11. Remaining work

- Independent TEST B evaluation.
- Disjoint held-out B1 agreement analysis.
- Separate gray-box/B2 surrogate architectures if comparative distinction is desired.
- Domain/traffic realizability validation.

## 12. Original artifact locations

- Source: original project `src/`, `scripts/`, `organizer/`
- Results: original project `experiment_results/`
- Reports: original project `artifacts/reports/`
- Test B: original project `organizer/private_data/test_b_private.csv` (not inspected or bundled)
