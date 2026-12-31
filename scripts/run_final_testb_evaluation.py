import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.adversarial.attacks import (
    bim,
    deepfool,
    fgsm,
    feature_frame,
    pgd,
)
from src.evaluation.metrics import attack_metrics

TARGETS = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]
DIFFERENTIABLE = ["logistic_regression", "multilayer_perceptron"]
EXCLUDED = {"id", "attack_cat", "label"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def wilson_ci(successes, total, z=1.96):
    if total <= 0:
        return [0.0, 0.0]
    p = successes / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return [max(0.0, center - margin), min(1.0, center + margin)]


def validity_metrics(raw_clean, raw_adv, bounds):
    values_valid = np.ones(len(raw_adv), dtype=bool)
    categorical_changes = {}
    for name in ("proto", "service", "state"):
        if name in raw_clean.columns:
            categorical_changes[name] = int(
                np.sum(raw_clean[name].astype(str).to_numpy()
                        != raw_adv[name].astype(str).to_numpy())
            )
    individual_values = 0
    individual_total = 0
    complete_valid = np.ones(len(raw_adv), dtype=bool)
    nonfinite = 0
    negative = 0
    for name, (low, high) in bounds.items():
        vals = raw_adv[name].to_numpy(dtype=float)
        finite = np.isfinite(vals)
        within = finite & (vals >= low) & (vals <= high)
        individual_values += int(within.sum())
        individual_total += len(vals)
        complete_valid &= within
        nonfinite += int((~finite).sum())
        negative += int(np.sum(vals[finite] < 0))
    return {
        "individual_numeric_value_validity_percent":
            100.0 * individual_values / individual_total if individual_total else 0.0,
        "complete_sample_validity_percent":
            100.0 * complete_valid.mean() if len(complete_valid) else 0.0,
        "nonfinite_numeric_values": nonfinite,
        "negative_numeric_values": negative,
        "categorical_changes": categorical_changes,
    }


def perturbation_norm(adapter, clean, adv):
    z_clean = adapter.transform(feature_frame(clean))
    z_adv = adapter.transform(feature_frame(adv))
    delta = z_adv[:, adapter.numerical_indices] - z_clean[:, adapter.numerical_indices]
    return float(np.mean(np.linalg.norm(delta, axis=1)))


def select_malicious(adapter, df, limit, seed):
    malignant = df[df["label"] == 1].copy()
    pred = adapter.predict(feature_frame(malignant))
    eligible = malignant.iloc[np.flatnonzero(pred == 1)].copy()
    if len(eligible) > limit:
        eligible = eligible.sample(n=limit, random_state=seed)
    return eligible


def add_row_adversarial(row, y, clean_pred, adv_pred):
    denom = int(np.sum((y == 1) & (clean_pred == 1)))
    successes = int(np.sum((y == 1) & (clean_pred == 1) & (adv_pred == 0)))
    ci = wilson_ci(successes, denom)
    row.update({
        "total_samples": int(len(y)),
        "malicious_samples": int(np.sum(y == 1)),
        "initially_detected_malicious": denom,
        "successful_evasions": successes,
        "attack_success_rate": successes / denom if denom else 0.0,
        "attack_success_rate_ci95_low": ci[0],
        "attack_success_rate_ci95_high": ci[1],
    })
    clean = attack_metrics(y, clean_pred)
    adv = attack_metrics(y, adv_pred)
    row.update({
        "clean_accuracy": clean["accuracy"],
        "adversarial_accuracy": adv["accuracy"],
        "clean_macro_f1": clean["macro_f1"],
        "adversarial_macro_f1": adv["macro_f1"],
        "clean_false_positive_rate": clean["false_positive_rate"],
        "adversarial_false_positive_rate": adv["false_positive_rate"],
        "clean_false_negative_rate": clean["false_negative_rate"],
        "adversarial_false_negative_rate": adv["false_negative_rate"],
    })


def preflight(test_a):
    sample = test_a.head(100)
    loaded = []
    for name in TARGETS:
        adapter = ModelAdapter(ROOT / "artifacts" / "models" / f"{name}.joblib")
        pred = adapter.predict(feature_frame(sample))
        if len(pred) != len(sample):
            raise RuntimeError(f"{name}: prediction length mismatch")
        loaded.append(name)
    return loaded


def execute_whitebox(test_b):
    train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    out = ROOT / "organizer" / "private_data" / "final_results"
    vector_dir = out / "whitebox" / "per_sample"
    vector_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    configs = [
        ("fgsm", 0.1, 0.0, 1, 2000),
        ("fgsm", 0.25, 0.0, 1, 2000),
        ("fgsm", 0.5, 0.0, 1, 2000),
        ("pgd", 0.25, 0.05, 20, 500),
        ("pgd", 0.5, 0.05, 20, 500),
        ("bim", 0.25, 0.05, 20, 500),
        ("bim", 0.5, 0.05, 20, 500),
        ("deepfool", 0.02, 0.05, 30, 200),
    ]
    for source_name in DIFFERENTIABLE:
        source = ModelAdapter(ROOT / "artifacts" / "models" / f"{source_name}.joblib")
        bounds = source.numerical_feature_bounds(train)
        for attack, epsilon, step, iterations, limit in configs:
            started = time.time()
            samples = select_malicious(source, test_b, limit, 42)
            if len(samples) == 0:
                continue
            if attack == "fgsm":
                adv = fgsm(source, samples, epsilon)
            elif attack == "pgd":
                adv = pgd(source, samples, epsilon, step, iterations, 42)
            elif attack == "bim":
                adv = bim(source, samples, epsilon, step, iterations)
            else:
                adv = deepfool(
                    source,
                    samples,
                    max_iterations=iterations,
                    overshoot=0.02,
                )
            runtime = time.time() - started
            norm = perturbation_norm(source, samples, adv)
            valid = validity_metrics(samples, adv, bounds)

            adv.to_csv(
                vector_dir / f"{attack}_{source_name}_eps{epsilon}_perturbed.csv",
                index=False,
            )
            z_clean = source.transform(feature_frame(samples))
            z_adv = source.transform(feature_frame(adv))
            per_sample_norm = np.linalg.norm(
                z_adv[:, source.numerical_indices]
                - z_clean[:, source.numerical_indices],
                axis=1,
            )

            stable = pd.DataFrame({
                "sample_hash": [
                    hashlib.sha256(
                        (str(row.get("id", i)) + "|TEST_B").encode("utf-8")
                    ).hexdigest()
                    for i, row in enumerate(samples.to_dict("records"))
                ]
            })
            stable.to_csv(
                vector_dir / f"{attack}_{source_name}_eps{epsilon}.ids.csv",
                index=False,
            )

            for target_name in TARGETS:
                target = ModelAdapter(
                    ROOT / "artifacts" / "models" / f"{target_name}.joblib"
                )
                clean_pred = target.predict(feature_frame(samples))
                adv_pred = target.predict(feature_frame(adv))
                y = samples["label"].to_numpy()
                audit = pd.DataFrame({
                    "sample_hash": stable["sample_hash"],
                    "true_label": y,
                    "clean_prediction": clean_pred,
                    "adversarial_prediction": adv_pred,
                    "source_model": source_name,
                    "evaluation_target": target_name,
                    "attack_name": attack,
                    "epsilon": epsilon,
                    "initially_correctly_classified":
                        ((y == 1) & (clean_pred == 1)).astype(int),
                    "attack_succeeded":
                        ((y == 1) & (clean_pred == 1) & (adv_pred == 0)).astype(int),
                    "perturbation_norm": per_sample_norm,
                })
                audit.to_csv(
                    vector_dir / (
                        f"{attack}_{source_name}_eps{epsilon}_to_{target_name}_audit.csv"
                    ),
                    index=False,
                )
                row = {
                    "experiment_id":
                        f"{attack}_{source_name}_to_{target_name}_eps{epsilon}",
                    "attack_name": attack,
                    "threat_model": "WHITE-BOX",
                    "source_model": source_name,
                    "evaluation_target": target_name,
                    "dataset": "TEST_B",
                    "epsilon": epsilon,
                    "step_size": step,
                    "iteration_count": iterations,
                    "number_of_samples": len(samples),
                    "perturbation_norm": norm,
                    "execution_time_seconds": runtime,
                    "random_seed": 42,
                }
                row.update(valid)
                add_row_adversarial(row, y, clean_pred, adv_pred)
                rows.append(row)
    df = pd.DataFrame(rows)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "whitebox" / "whitebox_results.csv", index=False)
    (out / "whitebox" / "whitebox_results.json").write_text(
        json.dumps(rows, indent=2),
        encoding="utf-8",
    )
    return df


def execute_surrogates(test_b):
    out = ROOT / "organizer" / "private_data" / "final_results"
    surrogate_path = (
        ROOT / "experiment_results" / "surrogate_artifacts"
        / "public_logistic_surrogate.joblib"
    )
    rows = []
    if surrogate_path.exists():
        surrogate = joblib.load(surrogate_path)
        preprocessing = surrogate.named_steps["preprocessing"]
        features = [
            c for c in test_b.columns
            if c not in EXCLUDED
        ]
        X = preprocessing.transform(test_b[features])
        surrogate_pred = surrogate.named_steps["model"].predict(X)
        names = preprocessing.get_feature_names_out()
        indices = [
            i for i, name in enumerate(names)
            if str(name).startswith("numerical__")
        ]
        coef = surrogate.named_steps["model"].coef_[0]
        delta = np.zeros_like(X)
        delta[:, indices] = -0.5 * np.sign(coef[indices])
        perturbed_X = X + delta
        adv = test_b.copy()
        raw_names = list(preprocessing.transformers_[1][2])
        scaler = preprocessing.named_transformers_["numerical"].named_steps["scaler"]
        raw_delta = delta[:, indices] * np.asarray(scaler.scale_, dtype=float)
        for j, name in enumerate(raw_names):
            adv[name] = np.maximum(
                np.asarray(adv[name], dtype=float) + raw_delta[:, j],
                0.0,
            )
        bounds = {}
        train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
        for name in raw_names:
            vals = train[name].to_numpy(dtype=float)
            bounds[name] = (float(np.nanmin(vals)), float(np.nanmax(vals)))

        for threat in ("GRAY-BOX", "B2"):
            category = "graybox" if threat == "GRAY-BOX" else "b2_transfer"
            for target_name in TARGETS:
                target = ModelAdapter(
                    ROOT / "artifacts" / "models" / f"{target_name}.joblib"
                )
                clean_pred = target.predict(feature_frame(test_b))
                adv_pred = target.predict(feature_frame(adv))
                agreement = float(np.mean(surrogate_pred == clean_pred))
                y = test_b["label"].to_numpy()
                row = {
                    "experiment": "frozen_public_logistic_surrogate",
                    "threat_model": threat,
                    "surrogate_family": "logistic_regression",
                    "source_model": "public_logistic_surrogate",
                    "evaluation_target": target_name,
                    "dataset": "TEST_B",
                    "surrogate_target_agreement": agreement,
                    "target_queries": 0,
                    "epsilon": 0.5,
                    "random_seed": 42,
                }
                valid = validity_metrics(test_b, adv, bounds)
                row.update(valid)
                add_row_adversarial(row, y, clean_pred, adv_pred)
                rows.append(row)
    df = pd.DataFrame(rows)
    (out / "graybox").mkdir(parents=True, exist_ok=True)
    (out / "b2_transfer").mkdir(parents=True, exist_ok=True)
    df[df["threat_model"] == "GRAY-BOX"].to_csv(
        out / "graybox" / "graybox_results.csv", index=False
    )
    df[df["threat_model"] == "B2"].to_csv(
        out / "b2_transfer" / "b2_results.csv", index=False
    )
    (out / "graybox" / "graybox_results.json").write_text(
        json.dumps([r for r in rows if r["threat_model"] == "GRAY-BOX"], indent=2),
        encoding="utf-8",
    )
    (out / "b2_transfer" / "b2_results.json").write_text(
        json.dumps([r for r in rows if r["threat_model"] == "B2"], indent=2),
        encoding="utf-8",
    )
    return df


def execute_feature_corruption(test_b):
    out = ROOT / "organizer" / "private_data" / "final_results"
    train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    numerical = [
        c for c in test_b.columns
        if c not in EXCLUDED and c not in {"proto", "service", "state"}
    ]
    std = train[numerical].std(numeric_only=True).replace(0, 1).to_dict()
    rng = np.random.default_rng(42)
    rows = []
    for intensity in [0.01, 0.05, 0.10, 0.25, 0.50]:
        corrupted = test_b.copy()
        for name in numerical:
            vals = corrupted[name].to_numpy(dtype=float)
            corrupted[name] = np.maximum(
                vals + rng.normal(0.0, intensity * std[name], len(vals)),
                0.0,
            )
        for name in TARGETS:
            adapter = ModelAdapter(
                ROOT / "artifacts" / "models" / f"{name}.joblib"
            )
            y = test_b["label"].to_numpy()
            clean_pred = adapter.predict(feature_frame(test_b))
            corrupt_pred = adapter.predict(feature_frame(corrupted))
            clean = attack_metrics(y, clean_pred)
            corrupt = attack_metrics(y, corrupt_pred)
            matched = int(np.sum(clean_pred != corrupt_pred))
            row = {
                "experiment": "feature_corruption",
                "threat_model": "ROBUSTNESS",
                "model": name,
                "dataset": "TEST_B",
                "intensity": intensity,
                "number_of_samples": len(test_b),
                "random_seed": 42,
                "clean_accuracy": clean["accuracy"],
                "corrupted_accuracy": corrupt["accuracy"],
                "clean_macro_f1": clean["macro_f1"],
                "corrupted_macro_f1": corrupt["macro_f1"],
                "clean_attack_recall": clean["recall"],
                "corrupted_attack_recall": corrupt["recall"],
                "clean_false_positive_rate": clean["false_positive_rate"],
                "corrupted_false_positive_rate": corrupt["false_positive_rate"],
                "clean_false_negative_rate": clean["false_negative_rate"],
                "corrupted_false_negative_rate": corrupt["false_negative_rate"],
                "matched_prediction_changes": matched,
            }
            rows.append(row)
    df = pd.DataFrame(rows)
    (out / "feature_corruption").mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "feature_corruption" / "feature_corruption_results.csv", index=False)
    (out / "feature_corruption" / "feature_corruption_results.json").write_text(
        json.dumps(rows, indent=2),
        encoding="utf-8",
    )
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--skip-preflight", action="store_true")
    args = parser.parse_args()

    test_a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    loaded = preflight(test_a)

    out = ROOT / "organizer" / "private_data" / "final_results"
    manifest_dir = out / "manifest"
    manifest_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "random_seed": 42,
        "dataset": "TEST_B",
        "dataset_path": "organizer/private_data/test_b_private.csv",
        "target_models": TARGETS,
        "whitebox": {
            "fgsm_eps": [0.1, 0.25, 0.5],
            "pgd_eps": [0.25, 0.5],
            "pgd_step_size": 0.05,
            "pgd_iterations": 20,
            "bim_eps": [0.25, 0.5],
            "bim_step_size": 0.05,
            "bim_iterations": 20,
            "deepfool_iterations": 30,
            "deepfool_tolerance": "existing implementation tolerance 1e-4",
            "fgsm_limit": 2000,
            "pgd_bim_limit": 500,
            "deepfool_limit": 200,
        },
        "universal_perturbation": {
            "status": "NOT EVALUATED",
            "reason":
                "No standalone frozen TEST-A universal perturbation artifact exists; only per-sample vectors.",
        },
        "graybox": {
            "surrogate_artifact":
                "experiment_results/surrogate_artifacts/public_logistic_surrogate.joblib",
            "epsilon": 0.5,
            "training_source": "official public training file",
        },
        "b1_hardlabel": {
            "status": "NOT EVALUATED",
            "reason":
                "No saved TEST-A-trained hard-label surrogate artifacts for budgets 500/1000/2000.",
            "query_budgets": [500, 1000, 2000],
        },
        "b1_scorebased": {
            "status": "NOT EVALUATED",
            "reason":
                "No saved TEST-A-trained score-based surrogate artifacts for budgets 500/1000/2000.",
            "query_budgets": [500, 1000, 2000],
        },
        "b2": {
            "surrogate_artifact":
                "experiment_results/surrogate_artifacts/public_logistic_surrogate.joblib",
            "target_queries": 0,
        },
        "feature_corruption": {
            "intensities": [0.01, 0.05, 0.10, 0.25, 0.50],
            "method": "gaussian numerical noise",
        },
        "preflight_loaded_models": loaded,
    }
    manifest_path = manifest_dir / "final_evaluation_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest_hash = sha256(manifest_path)
    (manifest_dir / "final_evaluation_manifest.sha256").write_text(
        manifest_hash + "\n",
        encoding="utf-8",
    )

    (out / "execution_logs").mkdir(parents=True, exist_ok=True)
    (out / "execution_logs" / "preflight.txt").write_text(
        "TEST A preflight passed for models: " + ", ".join(loaded),
        encoding="utf-8",
    )

    if args.preflight_only:
        print(json.dumps({"preflight": "passed", "manifest": str(manifest_path),
                          "manifest_sha256": manifest_hash}, indent=2))
        return

    test_b = pd.read_csv(ROOT / "organizer" / "private_data" / "test_b_private.csv")
    print("TEST_B_SHAPE", test_b.shape)

    white = execute_whitebox(test_b)
    surrogate = execute_surrogates(test_b)
    corruption = execute_feature_corruption(test_b)

    aggregate = {
        "whitebox_rows": len(white),
        "surrogate_rows": len(surrogate),
        "feature_corruption_rows": len(corruption),
    }
    (out / "aggregate_results").mkdir(parents=True, exist_ok=True)
    (out / "aggregate_results" / "result_counts.json").write_text(
        json.dumps(aggregate, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(aggregate, indent=2))


if __name__ == "__main__":
    main()
