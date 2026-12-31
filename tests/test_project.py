import json
import sys
import zipfile
from pathlib import Path

import joblib
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_splits_exist_and_are_disjoint():
    a = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv")
    b = pd.read_csv(ROOT / "organizer" / "private_data" / "test_b_private.csv")
    assert len(a) == 87670
    assert len(b) == 87671
    assert set(a["id"]).isdisjoint(set(b["id"]))


def test_selected_artifacts_reload():
    for name in ["xgboost", "random_forest", "multilayer_perceptron", "decision_tree", "logistic_regression"]:
        artifact = joblib.load(ROOT / "artifacts" / "models" / f"{name}.joblib")
        assert artifact["preprocessing"] is not None
        assert artifact["model"] is not None


def test_packages_do_not_contain_test_b_or_complete_test():
    forbidden = ["test_b", "testing-set-original", "UNSW_NB15_testing-set.csv"]
    for zip_path in (ROOT / "challenge_zips").glob("*.zip"):
        with zipfile.ZipFile(zip_path) as archive:
            names = "\n".join(archive.namelist()).lower()
            assert "test_b" not in names
            assert "testing-set-original" not in names
            assert "unsw_nb15_testing-set.csv" not in names
