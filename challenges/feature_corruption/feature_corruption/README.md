# Feature corruption robustness

- Threat model: ROBUSTNESS
- Model access: Actual selected model artifacts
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