import json
import shutil
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"
SEED = 42


def main():
    train_full = pd.read_csv(DATA / "UNSW_NB15_training-set.csv")
    test_full = pd.read_csv(DATA / "UNSW_NB15_testing-set.csv")

    train_df, val_df = train_test_split(
        train_full, test_size=0.15, stratify=train_full["label"], random_state=SEED
    )
    test_a, test_b = train_test_split(
        test_full, test_size=0.50, stratify=test_full["label"], random_state=SEED
    )

    original_dir = ROOT / "data" / "original"
    processed_dir = ROOT / "data" / "processed"
    team_dir = ROOT / "data" / "team_test"
    private_dir = ROOT / "organizer" / "private_data"
    for d in (original_dir, processed_dir, team_dir, private_dir):
        d.mkdir(parents=True, exist_ok=True)

    shutil.copy2(DATA / "UNSW_NB15_training-set.csv", original_dir / "UNSW_NB15_training-set.csv")
    shutil.copy2(DATA / "UNSW_NB15_testing-set.csv", original_dir / "UNSW_NB15_testing-set.csv")
    train_df.to_csv(processed_dir / "training_85.csv", index=False)
    val_df.to_csv(processed_dir / "validation_15.csv", index=False)
    test_full.to_csv(original_dir / "UNSW_NB15_testing-set-original.csv", index=False)
    test_a.to_csv(team_dir / "test_a_team.csv", index=False)
    test_b.to_csv(private_dir / "test_b_private.csv", index=False)

    def distribution(df):
        counts = df["label"].value_counts().sort_index()
        return {
            "0_normal": int(counts.get(0, 0)),
            "1_attack": int(counts.get(1, 0)),
            "total": int(len(df)),
        }

    metadata = {
        "random_seed": SEED,
        "training_full": {
            "rows": len(train_full),
            "label_distribution": distribution(train_full),
        },
        "training_85": {
            "rows": len(train_df),
            "label_distribution": distribution(train_df),
        },
        "validation_15": {
            "rows": len(val_df),
            "label_distribution": distribution(val_df),
        },
        "test_a_team": {
            "rows": len(test_a),
            "label_distribution": distribution(test_a),
            "allocation": "50%",
            "path": str(team_dir / "test_a_team.csv"),
        },
        "test_b_private": {
            "rows": len(test_b),
            "label_distribution": distribution(test_b),
            "allocation": "50%",
            "path": str(private_dir / "test_b_private.csv"),
        },
        "complete_official_test": {
            "rows": len(test_full),
            "label_distribution": distribution(test_full),
            "private_copy_path": str(original_dir / "UNSW_NB15_testing-set-original.csv"),
        },
        "excluded_features": ["id", "attack_cat", "label"],
        "split_method": "stratified train_test_split",
    }
    (ROOT / "artifacts" / "reports").mkdir(parents=True, exist_ok=True)
    (ROOT / "artifacts" / "reports" / "split_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
