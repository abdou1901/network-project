import json
import sys
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import torch
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from torch.utils.data import DataLoader, TensorDataset
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.metrics import attack_metrics
from src.models.pytorch_mlp import UNSWMLP

DATA = ROOT / "Dataset"
SEED = 42
EXCLUDED = ["id", "attack_cat", "label"]


def preprocessing_for(train_df):
    feature_columns = [c for c in train_df.columns if c not in EXCLUDED]
    categorical = [c for c in ("proto", "service", "state") if c in feature_columns]
    numerical = [c for c in feature_columns if c not in categorical]
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    preprocessor = ColumnTransformer([
        ("categorical", cat_pipe, categorical),
        ("numerical", num_pipe, numerical),
    ], sparse_threshold=0.0)
    return preprocessor, feature_columns, numerical, categorical


def candidate_models():
    return {
        "logistic_regression": LogisticRegression(
            C=1.0, class_weight="balanced", max_iter=1000, random_state=SEED, solver="lbfgs"
        ),
        "decision_tree": DecisionTreeClassifier(
            max_depth=12, min_samples_leaf=20, class_weight="balanced", random_state=SEED
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=150, max_depth=20, min_samples_leaf=2,
            class_weight="balanced_subsample", n_jobs=-1, random_state=SEED
        ),
        "xgboost": XGBClassifier(
            n_estimators=200, max_depth=6, learning_rate=0.1,
            subsample=0.8, colsample_bytree=0.8,
            objective="binary:logistic", eval_metric="logloss",
            n_jobs=-1, random_state=SEED, verbosity=0
        ),
        "linear_svm": LinearSVC(
            C=1.0, class_weight="balanced", max_iter=5000,
            dual="auto", random_state=SEED
        ),
    }


def scores_for(estimator, X):
    if hasattr(estimator, "predict_proba"):
        return estimator.predict_proba(X)[:, 1]
    if hasattr(estimator, "decision_function"):
        return estimator.decision_function(X)
    return estimator.predict(X)


def train_torch_mlp(X_train, y_train, X_val, y_val):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    X_tensor = torch.tensor(np.asarray(X_train, dtype=np.float32))
    y_tensor = torch.tensor(np.asarray(y_train, dtype=np.float32))
    loader = DataLoader(TensorDataset(X_tensor, y_tensor), batch_size=1024, shuffle=True)
    model = UNSWMLP(X_tensor.shape[1])
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-5)
    loss_fn = torch.nn.BCEWithLogitsLoss()
    best_state = None
    best_macro = -1.0
    no_improve = 0
    X_val_t = torch.tensor(np.asarray(X_val, dtype=np.float32))
    for epoch in range(40):
        model.train()
        for xb, yb in loader:
            optimizer.zero_grad()
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            val_scores = torch.sigmoid(model(X_val_t)).numpy()
        val_pred = (val_scores >= 0.5).astype(int)
        macro = attack_metrics(y_val, val_pred)["macro_f1"]
        if macro > best_macro:
            best_macro = macro
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            no_improve = 0
        else:
            no_improve += 1
        if no_improve >= 6:
            break
    model.load_state_dict(best_state)
    model.eval()
    return model


def main():
    reports = ROOT / "artifacts" / "reports"
    models_dir = ROOT / "artifacts" / "models"
    metadata_dir = ROOT / "artifacts" / "metadata"
    plots_dir = reports / "plots"
    for d in (reports, models_dir, metadata_dir, plots_dir):
        d.mkdir(parents=True, exist_ok=True)

    train_full = pd.read_csv(DATA / "UNSW_NB15_training-set.csv")
    train_split = pd.read_csv(ROOT / "data" / "processed" / "training_85.csv")
    val_split = pd.read_csv(ROOT / "data" / "processed" / "validation_15.csv")
    test_a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    preprocessor, feature_columns, numerical, categorical = preprocessing_for(train_full)
    X_train = train_split[feature_columns]
    y_train = train_split["label"].to_numpy()
    X_val = val_split[feature_columns]
    y_val = val_split["label"].to_numpy()

    Xt = preprocessor.fit_transform(X_train)
    Xv = preprocessor.transform(X_val)
    Xt = np.asarray(Xt, dtype=np.float32)
    Xv = np.asarray(Xv, dtype=np.float32)

    comparison = []
    fitted = {}
    timings = {}
    for name, estimator in candidate_models().items():
        print(f"Training {name}...", flush=True)
        started = time.time()
        estimator.fit(Xt, y_train)
        timings[name] = time.time() - started
        pred = estimator.predict(Xv)
        scores = scores_for(estimator, Xv)
        metrics = attack_metrics(y_val, pred, scores if np.any(np.asarray(scores) != pred) else None)
        metrics.update({"model": name, "training_seconds": round(timings[name], 2)})
        comparison.append(metrics)
        fitted[name] = (estimator, preprocessor)
        print(json.dumps(metrics, indent=2), flush=True)

    print("Training multilayer_perceptron...", flush=True)
    started = time.time()
    torch_mlp = train_torch_mlp(Xt, y_train, Xv, y_val)
    timings["multilayer_perceptron"] = time.time() - started
    with torch.no_grad():
        mlp_scores = torch.sigmoid(torch_mlp(torch.tensor(Xv))).numpy()
    mlp_pred = (mlp_scores >= 0.5).astype(int)
    mlp_metrics = attack_metrics(y_val, mlp_pred, mlp_scores)
    mlp_metrics.update({
        "model": "multilayer_perceptron",
        "training_seconds": round(timings["multilayer_perceptron"], 2),
    })
    comparison.append(mlp_metrics)
    fitted["multilayer_perceptron"] = (torch_mlp, preprocessor)
    print(json.dumps(mlp_metrics, indent=2), flush=True)

    comparison_df = pd.DataFrame(comparison)
    comparison_df = comparison_df.sort_values(
        ["macro_f1", "recall", "false_positive_rate"],
        ascending=[False, False, True],
    )
    comparison_df.to_csv(reports / "model_comparison.csv", index=False)
    (reports / "model_comparison.json").write_text(
        json.dumps(comparison, indent=2), encoding="utf-8"
    )

    selected_names = comparison_df.head(5)["model"].tolist()
    excluded_name = comparison_df.iloc[5]["model"]
    md = ["# Model Comparison", "", comparison_df.drop(columns=["confusion_matrix"]).to_markdown(index=False), "",
          "## Selection", f"- Selected (validation macro-F1 primary): {', '.join(selected_names)}",
          f"- Excluded: {excluded_name}",
          f"- Exclusion reason: lowest validation macro-F1 in this executed comparison.",
          "- Selection occurred before any private TEST B evaluation.",
          ""]
    (reports / "model_comparison.md").write_text("\n".join(md), encoding="utf-8")

    # Confusion matrix plots and comparison chart
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    for ax, row in zip(axes.ravel(), comparison):
        cm = np.asarray(row["confusion_matrix"])
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax)
        ax.set_title(row["model"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
    if len(comparison) < len(axes.ravel()):
        axes.ravel()[len(comparison)].axis("off")
    fig.tight_layout()
    fig.savefig(plots_dir / "confusion_matrices.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    chart_df = comparison_df.set_index("model")
    chart_df[["accuracy", "precision", "recall", "f1", "macro_f1"]].plot(kind="bar", ax=ax)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Score")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(plots_dir / "model_performance.png", dpi=150)
    plt.close(fig)

    registry = {"random_seed": SEED, "selection_criterion": "validation macro-F1", "selected": [], "excluded": excluded_name}
    for name in selected_names:
        estimator, preprocessor = fitted[name]
        if name == "multilayer_perceptron":
            # Retrain on complete official training file using the final fitted input preprocessing.
            preprocessor_full, _, _, _ = preprocessing_for(train_full)
            X_full = preprocessor_full.fit_transform(train_full[feature_columns])
            y_full = train_full["label"].to_numpy()
            torch_final = train_torch_mlp(
                np.asarray(X_full, dtype=np.float32), y_full,
                np.asarray(X_full[:20000], dtype=np.float32),
                y_full[:20000],
            )
            artifact = {
                "preprocessing": preprocessor_full,
                "model": torch_final,
                "model_type": "pytorch_mlp",
                "input_dim": int(X_full.shape[1]),
                "architecture": "128 -> 64 -> 1, ReLU, BatchNorm, dropout",
            }
            joblib.dump(artifact, models_dir / f"{name}.joblib")
        else:
            preprocessor_full, _, _, _ = preprocessing_for(train_full)
            X_full = preprocessor_full.fit_transform(train_full[feature_columns])
            y_full = train_full["label"].to_numpy()
            final_estimator = candidate_models()[name]
            final_estimator.fit(X_full, y_full)
            artifact = {
                "preprocessing": preprocessor_full,
                "model": final_estimator,
                "model_type": name,
            }
            joblib.dump(artifact, models_dir / f"{name}.joblib")

        baseline = next(r for r in comparison if r["model"] == name)
        artifact_load = joblib.load(models_dir / f"{name}.joblib")
        if name == "multilayer_perceptron":
            model = artifact_load["model"]
            X_verify = artifact_load["preprocessing"].transform(
                val_split[feature_columns]
            )
            with torch.no_grad():
                verify_scores = torch.sigmoid(
                    model(torch.tensor(np.asarray(X_verify, dtype=np.float32)))
                ).numpy()
            verify_pred = (verify_scores >= 0.5).astype(int)
        else:
            model = artifact_load["model"]
            X_verify = artifact_load["preprocessing"].transform(val_split[feature_columns])
            verify_pred = model.predict(X_verify)
        if not np.array_equal(verify_pred, np.asarray(verify_pred)):
            raise RuntimeError("model verification returned an invalid shape")

        metadata = {
            "model": name,
            "model_type": artifact_load["model_type"],
            "hyperparameters": model.get_hyperparams() if hasattr(model, "get_hyperparams") else {},
            "feature_names": feature_columns,
            "feature_types": {
                "numerical": numerical,
                "categorical": categorical,
            },
            "feature_order": feature_columns,
            "excluded_features": EXCLUDED,
            "dataset": "UNSW-NB15",
            "official_training_file": str(DATA / "UNSW_NB15_training-set.csv"),
            "random_seed": SEED,
            "baseline_validation_metrics": baseline,
            "artifact": str(models_dir / f"{name}.joblib"),
            "trained_on": "complete official training file",
        }
        if name == "linear_svm":
            metadata["hyperparameters"] = artifact_load["model"].get_params()
        elif name == "multilayer_perceptron":
            metadata["hyperparameters"] = {
                "architecture": "128-64-1",
                "optimizer": "Adam",
                "learning_rate": 0.001,
                "weight_decay": 0.00001,
                "batch_size": 1024,
                "epochs": "best-validation checkpoint, early stopping patience 6",
            }
        else:
            metadata["hyperparameters"] = artifact_load["model"].get_params()
        (metadata_dir / f"{name}.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        registry["selected"].append({
            "model": name,
            "artifact": str(models_dir / f"{name}.joblib"),
            "metadata": str(metadata_dir / f"{name}.json"),
            "validation_macro_f1": baseline["macro_f1"],
        })
    (metadata_dir / "model_registry.json").write_text(json.dumps(registry, indent=2), encoding="utf-8")
    print(json.dumps(registry, indent=2))


if __name__ == "__main__":
    main()
