import json
import sys
import time
import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.adversarial.attacks import fgsm, feature_frame

EXCLUDED = ["id", "attack_cat", "label"]
TARGETS = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]


def make_surrogate(train, seed=42):
    features = [c for c in train.columns if c not in EXCLUDED]
    cat = [c for c in ("proto", "service", "state") if c in features]
    num = [c for c in features if c not in cat]
    preprocessor = ColumnTransformer([
        ("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), cat),
        ("numerical", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), num),
    ], sparse_threshold=0.0)
    model = LogisticRegression(
        C=1.0,
        class_weight="balanced",
        max_iter=500,
        random_state=seed,
        solver="lbfgs",
    )
    pipeline = Pipeline([
        ("preprocessing", preprocessor),
        ("model", model),
    ])
    pipeline.fit(train[features], train["label"])
    return pipeline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["attacker", "coordinator"], default="attacker")
    args = parser.parse_args()
    test_a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    public_train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    test_sample = test_a.sample(n=2000, random_state=42)
    features = [c for c in test_a.columns if c not in EXCLUDED]

    rows = []
    out = ROOT / "experiment_results"
    out.mkdir(parents=True, exist_ok=True)

    surrogate = make_surrogate(public_train)
    preprocessing = surrogate.named_steps["preprocessing"]
    X = preprocessing.transform(test_sample[features])
    surrogate_pred = surrogate.named_steps["model"].predict(X)

    vector_paths = {}
    for threat in ("graybox", "b2_zero_query"):
        # Both share independent public-data surrogate training; only logging/threat
        # assumptions differ. No target model is loaded here.
        adv_rows = []
        for row, pred in zip(test_sample.to_dict("records"), surrogate_pred):
            adv_rows.append(row)
        adv_frame = pd.DataFrame(adv_rows)
        # Use the selected logistic-regression target artifacts only in a separate
        # coordinator evaluation step; here surrogate-based perturbed vectors are
        # generated in transformed space using a local temporary sklearn pipeline.
        start = time.time()
        coef = surrogate.named_steps["model"].coef_[0]
        Z = X
        delta = np.zeros_like(Z)
        numerical_names = preprocessing.get_feature_names_out()
        indices = [
            i for i, name in enumerate(numerical_names)
            if str(name).startswith("numerical__")
        ]
        eps = 0.5
        delta[:, indices] = -eps * np.sign(coef[indices])
        perturbed_X = Z + delta

        numerical_raw_names = list(preprocessing.transformers_[1][2])
        scaler = preprocessing.named_transformers_["numerical"].named_steps["scaler"]
        raw_delta = delta[:, indices] * np.asarray(scaler.scale_, dtype=float)
        adv_sample = test_sample.copy()
        for j, name in enumerate(numerical_raw_names):
            adv_sample[name] = np.asarray(
                adv_sample[name], dtype=float
            ) + raw_delta[:, j]
        runtime = time.time() - start

        name = f"{threat}_epsilon_{eps}.csv"
        adv_path = out / name
        adv_sample.to_csv(adv_path, index=False)
        vector_paths[threat] = adv_path

    if args.mode == "coordinator":
        rows = []
        for threat, adv_path in vector_paths.items():
            adv_sample = pd.read_csv(adv_path)
            for target_name in TARGETS:
                target = ModelAdapter(
                    ROOT / "artifacts" / "models" / f"{target_name}.joblib"
                )
                clean_pred = target.predict(feature_frame(test_sample))
                adv_pred = target.predict(feature_frame(adv_sample))
                y = test_sample["label"].to_numpy()
                denominator = int(np.sum((y == 1) & (clean_pred == 1)))
                successes = int(np.sum(
                    (y == 1) & (clean_pred == 1) & (adv_pred == 0)
                ))
                rows.append({
                    "experiment": threat,
                    "threat_model": "GRAY-BOX" if threat == "graybox" else "BLACK-BOX B2",
                    "surrogate_family": "logistic_regression",
                    "target_model": target_name,
                    "number_of_samples": len(test_sample),
                    "initially_detected_malicious": denominator,
                    "successful_evasions": successes,
                    "transfer_success_rate": successes / denominator if denominator else 0.0,
                    "epsilon": 0.5,
                    "random_seed": 42,
                    "target_queries": 0,
                })
        pd.DataFrame(rows).to_csv(out / "surrogate_transfer_results.csv", index=False)
        (out / "surrogate_transfer_results.json").write_text(
            json.dumps(rows, indent=2), encoding="utf-8"
        )
        print(pd.DataFrame(rows).to_string(index=False))
        return

    artifact_out = out / "surrogate_artifacts"
    artifact_out.mkdir(parents=True, exist_ok=True)
    joblib.dump(surrogate, artifact_out / "public_logistic_surrogate.joblib")
    print(json.dumps({
        "mode": "attacker",
        "surrogate_artifact": str(artifact_out / "public_logistic_surrogate.joblib"),
        "generated_vectors": {k: str(v) for k, v in vector_paths.items()},
        "target_queries": 0,
    }, indent=2))



if __name__ == "__main__":
    main()
