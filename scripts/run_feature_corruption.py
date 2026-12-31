import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.evaluation.metrics import attack_metrics

MODELS = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]
EXCLUDED = {"id", "attack_cat", "label"}


def main():
    test = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    test = test.sample(n=10000, random_state=42)
    numerical = [
        c for c in test.columns
        if c not in EXCLUDED and c not in {"proto", "service", "state"}
    ]
    std = train[numerical].std(numeric_only=True).replace(0, 1).to_dict()
    rng = np.random.default_rng(42)
    rows = []
    for intensity in [0.01, 0.05, 0.10, 0.25, 0.50]:
        corrupted = test.copy()
        for name in numerical:
            corrupted[name] = (
                corrupted[name].to_numpy(dtype=float)
                + rng.normal(0.0, intensity * std[name], len(corrupted))
            )
            corrupted[name] = np.maximum(corrupted[name], 0.0)
        for name in MODELS:
            adapter = ModelAdapter(ROOT / "artifacts" / "models" / f"{name}.joblib")
            pred = adapter.predict(corrupted)
            y = corrupted["label"].to_numpy()
            metrics = attack_metrics(y, pred)
            row = {
                "experiment": "feature_corruption",
                "method": "gaussian_numerical_noise",
                "intensity": intensity,
                "model": name,
                "number_of_samples": len(corrupted),
                "random_seed": 42,
            }
            row.update(metrics)
            rows.append(row)

    out = ROOT / "experiment_results"
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "feature_corruption_results.csv", index=False)
    (out / "feature_corruption_results.json").write_text(
        json.dumps(rows, indent=2), encoding="utf-8"
    )
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
