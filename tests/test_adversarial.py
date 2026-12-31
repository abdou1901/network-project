import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adversarial.model_adapter import ModelAdapter
from src.adversarial.attacks import fgsm, feature_frame
from src.evaluation.metrics import adversarial_metrics


def test_all_saved_models_load_and_predict():
    test = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv").head(20)
    for name in [
        "xgboost",
        "random_forest",
        "multilayer_perceptron",
        "decision_tree",
        "logistic_regression",
    ]:
        adapter = ModelAdapter(ROOT / "artifacts" / "models" / f"{name}.joblib")
        pred = adapter.predict(feature_frame(test))
        assert pred.shape == (20,)


def test_fgsm_changes_numerics_and_preserves_categoricals():
    test = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv").head(100)
    adapter = ModelAdapter(
        ROOT / "artifacts" / "models" / "logistic_regression.joblib"
    )
    adv = fgsm(adapter, test, epsilon=0.25)
    for name in ("proto", "service", "state"):
        assert adv[name].tolist() == test[name].tolist()
    delta = np.abs(
        adv[adapter.numerical_raw_names].to_numpy(dtype=float)
        - test[adapter.numerical_raw_names].to_numpy(dtype=float)
    )
    assert np.any(delta > 0)


def test_logistic_gradient_finite_difference():
    test = pd.read_csv(ROOT / "data" / "team_test" / "test_a_team.csv").head(3)
    adapter = ModelAdapter(
        ROOT / "artifacts" / "models" / "logistic_regression.joblib"
    )
    X = adapter.transform(feature_frame(test))
    grad = adapter.gradient(feature_frame(test))
    coef_grad = np.asarray(adapter.model.coef_, dtype=float)[0]
    assert np.max(np.abs(grad - coef_grad)) < 1e-6


def test_asr_uses_initially_correct_malicious_only():
    y = np.array([1, 1, 1, 0])
    clean = np.array([1, 0, 1, 0])
    adv = np.array([0, 0, 1, 1])
    metrics = adversarial_metrics(y, clean, adv)
    assert metrics["attack_success_denominator"] == 2
    assert metrics["attack_success_count"] == 1
    assert metrics["attack_success_rate"] == 0.5


def test_challenge_zips_have_no_private_test_names():
    forbidden = ("test_b", "testing-set-original", "unsw_nb15_testing-set.csv")
    for path in (ROOT / "challenge_zips").glob("*.zip"):
        with zipfile.ZipFile(path) as archive:
            names = "\n".join(archive.namelist()).lower()
            assert not any(value in names for value in forbidden)
