# B1 score-based oracle

- Threat model: BLACK-BOX B1
- Model access: Offline oracle only; no target files
- Dataset: TEST A only (87670 rows)
- TEST B and the complete official test file are not included.
- Positive class: label=1 (attack).
- The data is a feature-space research sample, not proof of traffic realizability.

## Run

```bash
python starter.py
python evaluation.py
```

Submit generated vectors or reproducible code, configuration, preliminary metrics, and methodology.