import argparse
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, SGDRegressor
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.adversarial.attacks import feature_frame

EXCLUDED = ["id", "attack_cat", "label"]
TARGETS = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]


def make_preprocessing(train):
    features = [c for c in train.columns if c not in EXCLUDED]
    cat = [c for c in ("proto", "service", "state") if c in features]
    num = [c for c in features if c not in cat]
    preprocessing = ColumnTransformer([
        ("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), cat),
        ("numerical", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), num),
    ], sparse_threshold=0.0)
    return preprocessing, features, num


def train_surrogate(preprocessing, train, target_scores, mode, seed):
    X = preprocessing.fit_transform(train)
    if mode == "hard":
        y = (target_scores >= 0.5).astype(int)
        surrogate = LogisticRegression(
            C=1.0,
            class_weight="balanced",
            max_iter=500,
            random_state=seed,
        )
        surrogate.fit(X, y)
        coef = surrogate.coef_[0]
        agreement_pred = surrogate.predict(X)
    else:
        surrogate = SGDRegressor(
            loss="squared_error",
            random_state=seed,
            max_iter=1000,
            tol=1e-4,
        )
        surrogate.fit(X, target_scores)
        coef = surrogate.coef_
        agreement_pred = (surrogate.predict(X) >= 0.5).astype(int)
    return preprocessing, surrogate, coef, agreement_pred


def generate_vectors(test_sample, preprocessing, coef, epsilon):
    features = [c for c in test_sample.columns if c not in EXCLUDED]
    Z = preprocessing.transform(test_sample[features])
    names = preprocessing.get_feature_names_out()
    indices = [
        i for i, name in enumerate(names)
        if str(name).startswith("numerical__")
    ]
    delta = np.zeros_like(Z)
    delta[:, indices] = -epsilon * np.sign(coef[indices])
    perturbed = test_sample.copy()
    raw_names = list(preprocessing.transformers_[1][2])
    scaler = preprocessing.named_transformers_["numerical"].named_steps["scaler"]
    raw_delta = delta[:, indices] * np.asarray(scaler.scale_, dtype=float)
    for j, name in enumerate(raw_names):
        perturbed[name] = np.maximum(
            np.asarray(perturbed[name], dtype=float) + raw_delta[:, j],
            0.0,
        )
    return perturbed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["hard", "score"], default="hard")
    parser.add_argument("--target", default="logistic_regression")
    parser.add_argument("--budgets", type=int, nargs="+", default=[500, 1000, 2000])
    args = parser.parse_args()
    test_a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    test_sample = test_a.sample(n=2000, random_state=42)

    target = ModelAdapter(ROOT / "artifacts" / "models" / f"{args.target}.joblib")
    target_scores = target.predict_scores(feature_frame(test_sample))
    target_decisions = (target_scores >= 0.5).astype(int)

    rows = []
    out = ROOT / "experiment_results"
    out.mkdir(parents=True, exist_ok=True)
    for budget in args.budgets:
        if budget > len(test_sample):
            continue
        query = test_sample.iloc[:budget].copy()
        y_scores = target.predict_scores(feature_frame(query))
        preprocessing, features, num = make_preprocessing(query)
        preprocessing, surrogate, coef, surrogate_pred = train_surrogate(
            preprocessing,
            query,
            y_scores,
            args.mode,
            42,
        )
        agreement = surrogate_pred
        if args.mode == "hard":
            agreement_target = (y_scores >= 0.5).astype(int)
        else:
            agreement_target = (y_scores >= 0.5).astype(int)
        agreement_rate = float(np.mean(
            agreement == agreement_target
        ))

        adv = generate_vectors(test_sample, preprocessing, coef, epsilon=0.5)
        clean_pred = target.predict(feature_frame(test_sample))
        adv_pred = target.predict(feature_frame(adv))
        y = test_sample["label"].to_numpy()
        denominator = int(np.sum((y == 1) & (clean_pred == 1)))
        successes = int(np.sum(
            (y == 1) & (clean_pred == 1) & (adv_pred == 0)
        ))
        rows.append({
            "experiment": f"b1_{args.mode}",
            "threat_model": "BLACK-BOX B1",
            "oracle_mode": args.mode,
            "target_model": args.target,
            "query_budget": budget,
            "unique_queried_samples": budget,
            "surrogate_agreement": agreement_rate,
            "number_of_samples": len(test_sample),
            "initially_detected_malicious": denominator,
            "successful_evasions": successes,
            "transfer_success_rate": successes / denominator if denominator else 0.0,
            "epsilon": 0.5,
            "random_seed": 42,
        })

    pd.DataFrame(rows).to_csv(
        out / f"b1_{args.mode}_results.csv",
        index=False,
    )
    (out / f"b1_{args.mode}_results.json").write_text(
        json.dumps(rows, indent=2),
        encoding="utf-8",
    )
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
