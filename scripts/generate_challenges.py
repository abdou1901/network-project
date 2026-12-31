import csv
import json
import shutil
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_TEAM = ROOT / "data" / "team_test" / "test_a_team.csv"
MODEL_DIR = ROOT / "artifacts" / "models"
META_DIR = ROOT / "artifacts" / "metadata"
CHALLENGES = ROOT / "challenges"
ZIPS = ROOT / "challenge_zips"

SELECTED = [
    "xgboost",
    "random_forest",
    "multilayer_perceptron",
    "decision_tree",
    "logistic_regression",
]
GRADIENT = ["logistic_regression", "multilayer_perceptron"]


def read_schema():
    train = pd.read_csv(ROOT / "Dataset" / "UNSW_NB15_training-set.csv")
    excluded = ["id", "attack_cat", "label"]
    categorical = ["proto", "service", "state"]
    numerical = [c for c in train.columns if c not in excluded + categorical]
    return {
        "feature_names": [c for c in train.columns if c not in excluded],
        "feature_order": [c for c in train.columns if c not in excluded],
        "excluded_features": excluded,
        "target": {"name": "label", "0": "Normal", "1": "Attack"},
        "categorical_features": categorical,
        "numerical_features": numerical,
        "categorical_domains": {
            c: sorted(train[c].dropna().astype(str).unique().tolist())
            for c in categorical
        },
        "numerical_ranges": {
            c: [float(train[c].min()), float(train[c].max())]
            for c in numerical
        },
    }


def write_common_files(pkg, experiment, threat, target_models=None):
    schema = read_schema()
    (pkg / "feature_schema.json").write_text(json.dumps(schema, indent=2), encoding="utf-8")
    (pkg / "experiment_config.json").write_text(json.dumps({
        "experiment": experiment,
        "threat_model": threat,
        "random_seed": 42,
        "target_models": target_models or [],
        "development_dataset": "development_samples.csv",
        "forbidden": ["TEST B", "complete official test file", "target artifacts when not allowed"],
    }, indent=2), encoding="utf-8")
    shutil.copy2(DATA_TEAM, pkg / "development_samples.csv")
    (pkg / "requirements.txt").write_text(
        "numpy\npandas\nscikit-learn\njoblib\nmatplotlib\nseaborn\nxgboost\ntorch\n",
        encoding="utf-8",
    )
    (pkg / "metrics.py").write_text(
        (ROOT / "src" / "evaluation" / "metrics.py").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (pkg / "methodology_template.md").write_text(
        "# Experiment Methodology\n\n"
        "- Method:\n- Configuration:\n- Perturbation constraints:\n"
        "- Feature validity checks:\n- Reproducibility seed:\n"
        "- TEST A preliminary results:\n- Limitations:\n",
        encoding="utf-8",
    )
    pd.DataFrame(columns=[
        "metric", "clean", "perturbed", "notes"
    ]).to_csv(pkg / "results_template.csv", index=False)
    (pkg / "starter.py").write_text(
        "from pathlib import Path\n"
        "import pandas as pd\n\n"
        "SAMPLES = Path(__file__).with_name('development_samples.csv')\n"
        "df = pd.read_csv(SAMPLES)\n"
        "print('Loaded TEST A:', df.shape)\n"
        "print('Attack success must be computed only over initially correctly classified malicious samples.')\n",
        encoding="utf-8",
    )


def write_readme(pkg, experiment, threat, access):
    (pkg / "README.md").write_text(
        f"# {experiment}\n\n"
        f"- Threat model: {threat}\n"
        f"- Model access: {access}\n"
        "- Dataset: TEST A only (87670 rows)\n"
        "- TEST B and the complete official test file are not included.\n"
        "- Positive class: label=1 (attack).\n"
        "- The data is a feature-space research sample, not proof of traffic realizability.\n\n"
        "## Run\n\n"
        "```bash\npython starter.py\npython evaluation.py\n```\n\n"
        "Submit generated vectors or reproducible code, configuration, preliminary metrics, and methodology.",
        encoding="utf-8",
    )


def write_evaluation(pkg):
    (pkg / "evaluation.py").write_text(
        "import pandas as pd\n"
        "from metrics import adversarial_metrics, attack_metrics\n\n"
        "def main():\n"
        "    df = pd.read_csv('development_samples.csv')\n"
        "    print('TEST A rows:', len(df))\n"
        "    print('Use metrics.adversarial_metrics(y_true, clean_predictions, adversarial_predictions).')\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )


def zip_package(category, name):
    pkg = CHALLENGES / category / name
    zip_path = ZIPS / f"{name}.zip"
    contents = [str(p.relative_to(pkg)) for p in sorted(pkg.rglob("*")) if p.is_file()]
    contents.append("package_inventory.json")
    inventory = {
        "zip": str(zip_path),
        "contents": sorted(set(contents)),
    }
    (pkg / "package_inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(pkg.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(pkg))
    return zip_path


def make_whitebox(name, experiment, implementations):
    pkg = CHALLENGES / "whitebox" / name
    pkg.mkdir(parents=True, exist_ok=True)
    write_common_files(pkg, experiment, "WHITE-BOX", target_models=GRADIENT)
    models = pkg / "models"
    metadata = pkg / "metadata"
    models.mkdir(exist_ok=True)
    metadata.mkdir(exist_ok=True)
    for model in GRADIENT:
        shutil.copy2(MODEL_DIR / f"{model}.joblib", models / f"{model}.joblib")
        shutil.copy2(META_DIR / f"{model}.json", metadata / f"{model}.json")
    write_readme(pkg, experiment, "WHITE-BOX", "Actual artifacts for logistic regression and PyTorch MLP")
    write_evaluation(pkg)
    (pkg / "experiment_config.json").write_text(json.dumps({
        "experiment": experiment,
        "implementations": implementations,
        "threat_model": "WHITE-BOX",
        "compatible_targets": GRADIENT,
        "target_files": ["models/logistic_regression.joblib", "models/multilayer_perceptron.joblib"],
        "random_seed": 42,
    }, indent=2), encoding="utf-8")
    return zip_package("whitebox", name)


def make_restricted(category, name, experiment, threat, access, extra_notes):
    pkg = CHALLENGES / category / name
    pkg.mkdir(parents=True, exist_ok=True)
    write_common_files(pkg, experiment, threat)
    write_readme(pkg, experiment, threat, access)
    write_evaluation(pkg)
    (pkg / "threat_model.txt").write_text(extra_notes, encoding="utf-8")
    return zip_package(category, name)


def make_oracle(mode):
    category = "b1_hardlabel" if mode == "hard" else "b1_scorebased"
    name = "hard_label_oracle" if mode == "hard" else "score_based_oracle"
    pkg = CHALLENGES / category / name
    pkg.mkdir(parents=True, exist_ok=True)
    experiment = "B1 hard-label oracle" if mode == "hard" else "B1 score-based oracle"
    threat = "BLACK-BOX B1"
    write_common_files(pkg, experiment, threat)
    write_readme(pkg, experiment, threat, "Offline oracle only; no target files")
    write_evaluation(pkg)
    (pkg / "oracle_client.py").write_text(
        "import json\n"
        "import urllib.request\n\n"
        "class OracleClient:\n"
        "    def __init__(self, url):\n"
        "        self.url = url\n"
        "    def query(self, records, feature_names=None):\n"
        "        payload = json.dumps({'records': records, 'feature_names': feature_names}).encode()\n"
        "        request = urllib.request.Request(self.url, data=payload, headers={'Content-Type': 'application/json'})\n"
        "        with urllib.request.urlopen(request, timeout=30) as response:\n"
        "            return json.loads(response.read().decode())\n",
        encoding="utf-8",
    )
    (pkg / "coordinator_instructions.txt").write_text(
        "Coordinator: run scripts/run_oracle.py --target <selected-model.joblib> "
        f"--mode {mode} --budget 10000. Participant connects to the documented local URL.",
        encoding="utf-8",
    )
    return zip_package(category, name)


def main():
    for d in (CHALLENGES, ZIPS):
        d.mkdir(parents=True, exist_ok=True)

    zip_paths = []
    for experiment, name, implementation in [
        ("FGSM", "fgsm", ["logistic_regression", "multilayer_perceptron"]),
        ("PGD", "pgd", ["logistic_regression", "multilayer_perceptron"]),
        ("BIM", "bim", ["logistic_regression", "multilayer_perceptron"]),
        ("DeepFool", "deepfool", ["logistic_regression", "multilayer_perceptron"]),
        ("Universal Adversarial Perturbation", "universal_perturbation", ["logistic_regression", "multilayer_perceptron"]),
    ]:
        zip_paths.append(make_whitebox(name, experiment, implementation))

    zip_paths.append(make_restricted(
        "graybox", "graybox_surrogate_transfer", "Gray-box surrogate transfer",
        "GRAY-BOX",
        "No target artifacts or fitted parameters",
        "Train surrogate(s) independently using public labeled UNSW-NB15 data and TEST A samples. "
        "Transfer against targets only through coordinator evaluation.",
    ))
    zip_paths.append(make_oracle("hard"))
    zip_paths.append(make_oracle("score"))
    zip_paths.append(make_restricted(
        "b2_transfer", "zero_query_transfer", "B2 zero-query transfer",
        "BLACK-BOX B2",
        "No target artifacts, predictions, confidence scores, or oracle access",
        "Train independent surrogate models using public labeled data only. "
        "Do not query the target during development.",
    ))

    feature_pkg = CHALLENGES / "feature_corruption" / "feature_corruption"
    feature_pkg.mkdir(parents=True, exist_ok=True)
    write_common_files(feature_pkg, "Feature corruption robustness", "ROBUSTNESS",
                       target_models=SELECTED)
    write_readme(feature_pkg, "Feature corruption robustness", "ROBUSTNESS",
                 "Actual selected model artifacts")
    write_evaluation(feature_pkg)
    models = feature_pkg / "models"
    metadata = feature_pkg / "metadata"
    models.mkdir(exist_ok=True)
    metadata.mkdir(exist_ok=True)
    for model in SELECTED:
        shutil.copy2(MODEL_DIR / f"{model}.joblib", models / f"{model}.joblib")
        shutil.copy2(META_DIR / f"{model}.json", metadata / f"{model}.json")
    zip_paths.append(zip_package("feature_corruption", "feature_corruption"))

    catalog = []
    compatibility = [
        ["FGSM", "logistic_regression", "Supported", "WHITE-BOX"],
        ["FGSM", "multilayer_perceptron", "Supported", "WHITE-BOX"],
        ["PGD", "logistic_regression", "Supported", "WHITE-BOX"],
        ["PGD", "multilayer_perceptron", "Supported", "WHITE-BOX"],
        ["BIM", "logistic_regression", "Supported", "WHITE-BOX"],
        ["BIM", "multilayer_perceptron", "Supported", "WHITE-BOX"],
        ["DeepFool", "logistic_regression", "Supported", "WHITE-BOX"],
        ["DeepFool", "multilayer_perceptron", "Supported", "WHITE-BOX"],
        ["Universal perturbation", "logistic_regression", "Supported", "WHITE-BOX"],
        ["Universal perturbation", "multilayer_perceptron", "Supported", "WHITE-BOX"],
    ]
    for model in SELECTED:
        compatibility.extend([
            ["Gray-box surrogate transfer", model, "Supported", "GRAY-BOX"],
            ["B1 hard-label", model, "Supported through coordinator oracle", "BLACK-BOX B1"],
            ["B1 score-based", model, "Supported through coordinator oracle", "BLACK-BOX B1"],
            ["B2 zero-query transfer", model, "Supported for transfer evaluation", "BLACK-BOX B2"],
            ["Feature corruption", model, "Supported robustness experiment", "ROBUSTNESS"],
        ])
    for model in ["decision_tree", "random_forest", "xgboost"]:
        compatibility.append(["Standard gradient-based attacks", model, "Unsupported: non-differentiable / tree ensemble", "WHITE-BOX"])

    pd.DataFrame(compatibility, columns=[
        "experiment", "model", "compatibility", "threat_model"
    ]).to_csv(ROOT / "artifacts" / "reports" / "experiment_compatibility.csv", index=False)

    for zip_path in zip_paths:
        name = zip_path.stem
        if "fgsm" in name:
            threat, access = "WHITE-BOX", "actual logistic regression and MLP artifacts"
        elif "pgd" in name or "bim" in name or "deepfool" in name or "perturbation" in name:
            threat, access = "WHITE-BOX", "actual logistic regression and MLP artifacts"
        elif "graybox" in name:
            threat, access = "GRAY-BOX", "no target artifacts"
        elif "hard_label" in name:
            threat, access = "BLACK-BOX B1", "hard-label oracle only"
        elif "score_based" in name:
            threat, access = "BLACK-BOX B1", "score oracle only"
        elif "zero_query" in name:
            threat, access = "BLACK-BOX B2", "no target access"
        else:
            threat, access = "ROBUSTNESS", "all selected model artifacts"
        catalog.append({
            "experiment": name,
            "threat_model": threat,
            "participant_access": access,
            "zip_path": str(zip_path),
            "test_a_only": True,
            "test_b_included": False,
        })
    pd.DataFrame(catalog).to_csv(ROOT / "artifacts" / "reports" / "challenge_catalog.csv", index=False)
    md = ["# Challenge Catalog", ""]
    md.append(pd.DataFrame(catalog).to_markdown(index=False))
    (ROOT / "artifacts" / "reports" / "challenge_catalog.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"challenge_zips": [str(p) for p in zip_paths], "compatibility_rows": len(compatibility)}, indent=2))


if __name__ == "__main__":
    main()
