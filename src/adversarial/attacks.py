import time

import numpy as np
import pandas as pd

from src.evaluation.metrics import adversarial_metrics, attack_metrics


EXCLUDED = {"id", "attack_cat", "label"}


def feature_frame(df):
    return df[[c for c in df.columns if c not in EXCLUDED]]


def numerical_feature_validity(raw_clean, raw_adv, bounds):
    clean = raw_clean.copy()
    adv = raw_adv.copy()
    valid = np.ones(len(adv), dtype=bool)
    for name in bounds:
        low, high = bounds[name]
        values = adv[name].to_numpy(dtype=float)
        valid &= np.isfinite(values)
        valid &= values >= low
        valid &= values <= high
    return float(valid.mean()), valid


def fgsm(adapter, raw_frame, epsilon):
    clean = feature_frame(raw_frame)
    Z = adapter.transformed_from_raw(clean)
    grad = adapter.gradient(clean)
    delta_z = np.zeros_like(Z)
    delta_z[:, adapter.numerical_indices] = (
        -epsilon
        * np.sign(
            grad[:, adapter.numerical_indices]
        )
    )
    return adapter.raw_from_transformed_delta(clean, delta_z)


def pgd(adapter, raw_frame, epsilon, alpha, iterations, seed=42):
    rng = np.random.default_rng(seed)
    clean = feature_frame(raw_frame)
    Z0 = adapter.transformed_from_raw(clean)
    Z = Z0.copy()
    idx = adapter.numerical_indices
    Z[:, idx] += rng.uniform(-epsilon, epsilon, Z[:, idx].shape)
    Z[:, idx] = np.clip(Z[:, idx], Z0[:, idx] - epsilon, Z0[:, idx] + epsilon)
    for _ in range(iterations):
        perturbed = adapter.raw_from_transformed_delta(clean, Z - Z0)
        grad = adapter.gradient(perturbed)
        Z[:, idx] -= alpha * np.sign(grad[:, idx])
        Z[:, idx] = np.clip(Z[:, idx], Z0[:, idx] - epsilon, Z0[:, idx] + epsilon)
    return adapter.raw_from_transformed_delta(clean, Z - Z0)


def bim(adapter, raw_frame, epsilon, alpha, iterations):
    clean = feature_frame(raw_frame)
    Z0 = adapter.transformed_from_raw(clean)
    Z = Z0.copy()
    idx = adapter.numerical_indices
    for _ in range(iterations):
        perturbed = adapter.raw_from_transformed_delta(clean, Z - Z0)
        grad = adapter.gradient(perturbed)
        Z[:, idx] -= alpha * np.sign(grad[:, idx])
        Z[:, idx] = np.clip(Z[:, idx], Z0[:, idx] - epsilon, Z0[:, idx] + epsilon)
    return adapter.raw_from_transformed_delta(clean, Z - Z0)


def deepfool(adapter, raw_frame, max_iterations=50, overshoot=0.02, tolerance=1e-4):
    clean = feature_frame(raw_frame)
    Z0 = adapter.transformed_from_raw(clean)
    Z = Z0.copy()
    idx = adapter.numerical_indices
    for _ in range(max_iterations):
        perturbed = adapter.raw_from_transformed_delta(clean, Z - Z0)
        pred = adapter.predict(perturbed)
        already_normal = pred == 0
        if np.all(already_normal):
            break
        grad = adapter.gradient(perturbed)
        scores = adapter.decision_scores(perturbed)
        perturbation = np.zeros_like(Z)
        for i in range(len(Z)):
            if already_normal[i]:
                continue
            g = grad[i, idx]
            norm = float(np.linalg.norm(g) + tolerance)
            perturbation[i, idx] = -(overshoot + 1.0) * (
                scores[i] / (norm * norm)
            ) * g
        Z[:, idx] += perturbation[:, idx]
    delta_z = Z - Z0
    return adapter.raw_from_transformed_delta(clean, delta_z)


def universal_perturbation(adapter, raw_frame, epsilon, iterations=20, alpha=None, seed=42):
    if alpha is None:
        alpha = epsilon / 10.0
    clean = feature_frame(raw_frame)
    Z0 = adapter.transformed_from_raw(clean)
    idx = adapter.numerical_indices
    perturbation = np.zeros((1, Z0.shape[1]), dtype=np.float32)
    rng = np.random.default_rng(seed)
    perturbation[:, idx] = rng.uniform(
        -alpha, alpha, (1, len(idx))
    ).astype(np.float32)
    perturbation[:, idx] = np.clip(
        perturbation[:, idx], -epsilon, epsilon
    )
    for _ in range(iterations):
        Z = Z0 + perturbation
        perturbed = adapter.raw_from_transformed_delta(clean, Z - Z0)
        pred = adapter.predict(perturbed)
        eligible = pred == 1
        if not np.any(eligible):
            break
        grad = adapter.gradient(perturbed[eligible])
        mean_grad = grad.mean(axis=0)
        perturbation[:, idx] -= alpha * np.sign(mean_grad[idx]).reshape(1, -1)
        perturbation[:, idx] = np.clip(
            perturbation[:, idx], -epsilon, epsilon
        )
    perturbed = adapter.raw_from_transformed_delta(clean, perturbation)
    perturbed.attrs["universal_norm"] = float(
        np.linalg.norm(perturbation[:, idx])
    )
    return perturbed
