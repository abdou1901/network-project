# PACKAGE_SECURITY_AUDIT.md

## Challenge ZIP name audit

| Archive | Members | Private TEST/complete test filename check |
|---|---:|---|
| bim.zip | 15 members | PASS || deepfool.zip | 15 members | PASS || feature_corruption.zip | 21 members | PASS || fgsm.zip | 15 members | PASS || graybox_surrogate_transfer.zip | 12 members | PASS || hard_label_oracle.zip | 13 members | PASS || pgd.zip | 15 members | PASS || score_based_oracle.zip | 13 members | PASS || universal_perturbation.zip | 15 members | PASS || zero_query_transfer.zip | 12 members | PASS |

### Threat-model checks

- White-box archives include model artifacts as intended.
- Hard/score oracle archives contain oracle clients, not target model artifacts.
- Gray-box archive contains methodology and TEST A samples, no target fitted parameters.
- B2 archive contains public data methodology and TEST A samples, no target artifacts or oracle access.
- Feature-corruption archive contains selected-model artifacts, as intended.

No private TEST B or complete official testing filename was found in archive member names.

## Secret scan

No likely credential patterns found in text members.
