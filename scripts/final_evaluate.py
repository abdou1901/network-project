import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.metrics import adversarial_metrics, attack_metrics


def predict_artifact(artifact, frame):
    X = artifact["preprocessing"].transform(frame)
    model = artifact["model"]
    if artifact["model_type"] in ("pytorch_mlp", "multilayer_perceptron"):
        with torch.no_grad():
            scores = torch.sigmoid(model(torch.tensor(np.asarray(X, dtype=np.float32)))).numpy().reshape(-1)
        return (scores >= 0.5).astype(int), scores
    if hasattr(model, "predict_proba"):
        scores = model.predict_proba(X)[:, 1]
    elif hasattr(model, "decision_function"):
        scores = model.decision_function(X)
    else:
        scores = model.predict(X)
    pred = (np.asarray(scores) >= 0.5).astype(int)
    return pred, np.asarray(scores)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-csv", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--adversarial-csv", default=None)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.test_csv)
    y = df["label"].to_numpy()
    excluded = {"id", "attack_cat", "label"}
    frame = df[[c for c in df.columns if c not in excluded]]
    artifact = joblib.load(args.model)
    clean_pred, clean_scores = predict_artifact(artifact, frame)
    metrics = attack_metrics(y, clean_pred, clean_scores)

    if args.adversarial_csv:
        adv = pd.read_csv(args.adversarial_csv)
        adv_pred, _ = predict_artifact(artifact, adv)
        metrics.update(adversarial_metrics(y, clean_pred, adv_pred))

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
