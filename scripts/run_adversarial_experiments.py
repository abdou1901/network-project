import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.adversarial.attacks import (
    bim,
    deepfool,
    fgsm,
    feature_frame,
    numerical_feature_validity,
    pgd,
    universal_perturbation,
)
from src.evaluation.metrics import adversarial_metrics, attack_metrics


MODELS = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]
DIFFERENTIABLE = ["logistic_regression", "multilayer_perceptron"]


def result_row(experiment_id, attack, threat, source, target, df, clean_pred,
               adv_pred, epsilon, step, iterations, sample_count,
               perturbation_norm, validity, runtime, extra=None):
    y = df["label"].to_numpy()
    adv = adversarial_metrics(y, clean_pred, adv_pred)
    clean_metrics = attack_metrics(y, clean_pred)
    row = {
        "experiment_id": experiment_id,
        "attack_name": attack,
        "threat_model": threat,
        "source_model": source,
        "evaluation_target": target,
        "dataset": "TEST_A",
        "number_of_samples": int(sample_count),
        "epsilon": epsilon,
        "step_size": step,
        "iterations": iterations,
        "initially_detected_malicious": adv["attack_success_denominator"],
        "successful_evasions": adv["attack_success_count"],
        "attack_success_rate": adv["attack_success_rate"],
        "clean_accuracy": clean_metrics["accuracy"],
        "adversarial_accuracy": adv["adversarial_accuracy"],
        "clean_macro_f1": clean_metrics["macro_f1"],
        "adversarial_macro_f1": float(
            __import__("sklearn").metrics.f1_score(
                y, adv_pred, average="macro", zero_division=0
            )
        ),
        "perturbation_norm": perturbation_norm,
        "feature_validity_percent": validity,
        "execution_time_seconds": runtime,
        "random_seed": 42,
    }
    if extra:
        row.update(extra)
    return row


def perturbation_norm(adapter, clean, adv):
    z_clean = adapter.transformed_from_raw(feature_frame(clean))
    z_adv = adapter.transform(feature_frame(adv))
    delta = z_adv[:, adapter.numerical_indices] - z_clean[:, adapter.numerical_indices]
    norms = np.linalg.norm(delta, axis=1)
    return float(np.mean(norms))


def select_malicious(adapter, df, limit, seed):
    y = df["label"].to_numpy()
    malicious = df[y == 1]
    pred = adapter.predict(feature_frame(malicious))
    eligible = malicious.iloc[np.flatnonzero(pred == 1)].copy()
    if len(eligible) > limit:
        eligible = eligible.sample(n=limit, random_state=seed)
    return eligible


def run_attack(args):
    test_a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    out = ROOT / "experiment_results"
    vectors = out / "adversarial_vectors"
    for directory in (out, vectors):
        directory.mkdir(parents=True, exist_ok=True)

    rows = []
    for source_name in DIFFERENTIABLE:
        source = ModelAdapter(ROOT / "artifacts" / "models" / f"{source_name}.joblib")
        source_samples = select_malicious(source, test_a, args.limit, args.seed)
        bounds = source.numerical_feature_bounds(train)

        configurations = []
        if args.attack in ("fgsm", "all"):
            configurations.extend([
                ("fgsm", epsilon, 0.0, 1)
                for epsilon in args.fgsm_eps
            ])
        if args.attack in ("pgd", "all"):
            configurations.extend([
                ("pgd", epsilon, args.step_size, args.iterations)
                for epsilon in args.pgd_eps
            ])
        if args.attack in ("bim", "all"):
            configurations.extend([
                ("bim", epsilon, args.step_size, args.iterations)
                for epsilon in args.bim_eps
            ])
        if args.attack in ("deepfool", "all"):
            configurations.append(
                ("deepfool", args.deepfool_eps, args.step_size, args.deepfool_iterations)
            )
        if args.attack in ("universal", "all"):
            configurations.append(
                ("universal", args.universal_eps, args.step_size, args.universal_iterations)
            )

        for attack_name, epsilon, step, iterations in configurations:
            started = time.time()
            if attack_name == "fgsm":
                adv = fgsm(source, source_samples, epsilon)
            elif attack_name == "pgd":
                adv = pgd(source, source_samples, epsilon, step, iterations, args.seed)
            elif attack_name == "bim":
                adv = bim(source, source_samples, epsilon, step, iterations)
            elif attack_name == "deepfool":
                adv = deepfool(
                    source, source_samples,
                    max_iterations=iterations,
                    overshoot=max(epsilon, 0.02),
                )
            else:
                adv = universal_perturbation(
                    source, source_samples,
                    epsilon=epsilon,
                    iterations=iterations,
                    alpha=step or epsilon / 10.0,
                    seed=args.seed,
                )
            runtime = time.time() - started

            validity, valid_mask = numerical_feature_validity(
                feature_frame(source_samples),
                adv,
                bounds,
            )
            norm = perturbation_norm(source, source_samples, adv)
            adv_vector_path = vectors / (
                f"{attack_name}_{source_name}_eps{epsilon}.csv"
            )
            adv.to_csv(adv_vector_path, index=False)

            for target_name in MODELS:
                target = ModelAdapter(
                    ROOT / "artifacts" / "models" / f"{target_name}.joblib"
                )
                clean_target_pred = target.predict(feature_frame(source_samples))
                adv_target_pred = target.predict(adv)
                initially_correct = (
                    (source_samples["label"].to_numpy() == 1)
                    & (clean_target_pred == 1)
                )
                if not np.any(initially_correct):
                    continue
                subset_clean = source_samples.iloc[np.flatnonzero(initially_correct)]
                subset_adv = adv.iloc[np.flatnonzero(initially_correct)]
                subset_adv_pred = adv_target_pred[initially_correct]
                experiment_id = (
                    f"{attack_name}_{source_name}_to_{target_name}_eps{epsilon}"
                )
                row = result_row(
                    experiment_id,
                    attack_name,
                    "WHITE-BOX",
                    source_name,
                    target_name,
                    subset_clean,
                    clean_target_pred[initially_correct],
                    subset_adv_pred,
                    epsilon,
                    step,
                    iterations,
                    len(subset_clean),
                    norm,
                    validity * 100,
                    runtime,
                    {"generated_vector_file": str(adv_vector_path)},
                )
                rows.append(row)

    result_df = pd.DataFrame(rows)
    existing_path = out / "whitebox_results.csv"
    if existing_path.exists():
        existing = pd.read_csv(existing_path)
        if "experiment_id" in existing.columns:
            existing = existing[
                ~existing["experiment_id"].isin(result_df["experiment_id"])
            ]
            result_df = pd.concat([existing, result_df], ignore_index=True)
    result_df.to_csv(out / "whitebox_results.csv", index=False)
    (out / "whitebox_results.json").write_text(
        json.dumps(rows, indent=2),
        encoding="utf-8",
    )
    print(result_df.to_string(index=False))
    return result_df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--attack", choices=["fgsm", "pgd", "bim", "deepfool", "universal", "all"], default="fgsm")
    parser.add_argument("--limit", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--fgsm-eps", type=float, nargs="+", default=[0.1, 0.25, 0.5])
    parser.add_argument("--pgd-eps", type=float, nargs="+", default=[0.25, 0.5])
    parser.add_argument("--bim-eps", type=float, nargs="+", default=[0.25, 0.5])
    parser.add_argument("--step-size", type=float, default=0.05)
    parser.add_argument("--iterations", type=int, default=40)
    parser.add_argument("--deepfool-eps", type=float, default=0.02)
    parser.add_argument("--deepfool-iterations", type=int, default=50)
    parser.add_argument("--universal-eps", type=float, default=0.5)
    parser.add_argument("--universal-iterations", type=int, default=20)
    args = parser.parse_args()
    run_attack(args)


if __name__ == "__main__":
    main()
