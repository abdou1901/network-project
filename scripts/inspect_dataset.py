import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"


def inspect_csv(path):
    try:
        df = pd.read_csv(path)
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin1")
    missing = df.isna().sum()
    report = {
        "file": str(path),
        "shape": list(df.shape),
        "columns": list(df.columns),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "missing_values": {
            c: int(v) for c, v in missing.items() if int(v) > 0
        },
        "duplicate_rows": int(df.duplicated().sum()),
    }
    for target in ("label", "attack_cat"):
        if target in df.columns:
            report[target + "_distribution"] = {
                str(k): int(v) for k, v in df[target].value_counts(dropna=False).items()
            }
    return report


def main():
    reports = [inspect_csv(p) for p in sorted(DATA.glob("*.csv"))]
    outdir = ROOT / "artifacts" / "reports"
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "dataset_inspection.json").write_text(
        json.dumps(reports, indent=2), encoding="utf-8"
    )

    train = pd.read_csv(DATA / "UNSW_NB15_training-set.csv")
    test = pd.read_csv(DATA / "UNSW_NB15_testing-set.csv")
    summary = {
        "official_training_file": str(DATA / "UNSW_NB15_training-set.csv"),
        "official_testing_file": str(DATA / "UNSW_NB15_testing-set.csv"),
        "training_shape": list(train.shape),
        "testing_shape": list(test.shape),
        "target": "label",
        "target_mapping": {"0": "Normal", "1": "Attack"},
        "excluded_features": {
            "id": "record identifier",
            "attack_cat": "target-adjacent category; excluded for binary label leakage/overlap",
            "label": "prediction target",
        },
        "categorical_features": [c for c in ("proto", "service", "state") if c in train.columns],
        "numerical_features": [
            c for c in train.columns
            if c not in ("id", "proto", "service", "state", "attack_cat", "label")
        ],
        "raw_csv_files": [
            str(p) for p in sorted(DATA.glob("UNSW-NB15_*.csv"))
            if p.name not in ("UNSW-NB15_LIST_EVENTS.csv",)
        ],
        "raw_files_warning": "Raw UNSW-NB15_1.csv through _4.csv do not have the official 45-column header and must not be combined without a separately defined schema.",
    }
    (outdir / "dataset_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    md = ["# Dataset Inspection Report", ""]
    for r in reports:
        md += [
            f"## {Path(r['file']).name}",
            f"- Shape: `{r['shape'][0]} x {r['shape'][1]}`",
            f"- Duplicate rows: {r['duplicate_rows']}",
            f"- Missing values: {r['missing_values'] or 'None'}",
        ]
        if "label_distribution" in r:
            md.append(f"- Label distribution: `{r['label_distribution']}`")
        md.append("")
    md += [
        "## Official files",
        "- Training: `UNSW_NB15_training-set.csv`",
        "- Testing: `UNSW_NB15_testing-set.csv`",
        "- Excluded: `id`, `attack_cat`, `label`",
        "- Binary target: `label` (0 = Normal, 1 = Attack)",
        "",
    ]
    (outdir / "dataset_inspection.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
