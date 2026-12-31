import json
from pathlib import Path

import joblib
import numpy as np
import torch


class ModelAdapter:
    def __init__(self, model_path):
        artifact = joblib.load(model_path)
        self.model_path = str(model_path)
        self.model_type = artifact["model_type"]
        self.model = artifact["model"]
        self.preprocessing = artifact["preprocessing"]
        names = list(self.preprocessing.get_feature_names_out())
        self.transformed_names = names
        self.numerical_indices = [
            i for i, name in enumerate(names) if str(name).startswith("numerical__")
        ]
        numerical_transformer = self.preprocessing.named_transformers_["numerical"]
        scaler = numerical_transformer.named_steps["scaler"]
        self.numerical_raw_names = list(
            self.preprocessing.transformers_[1][2]
        )
        self.scaler_mean = np.asarray(scaler.mean_, dtype=np.float32)
        self.scaler_scale = np.asarray(scaler.scale_, dtype=np.float32)

    def transform(self, raw_frame):
        return np.asarray(
            self.preprocessing.transform(raw_frame), dtype=np.float32
        )

    def predict(self, raw_frame):
        X = self.transform(raw_frame)
        if self.model_type == "pytorch_mlp":
            with torch.no_grad():
                scores = torch.sigmoid(
                    self.model(torch.tensor(X, dtype=torch.float32))
                ).numpy().reshape(-1)
            return (scores >= 0.5).astype(int)
        return self.model.predict(X).astype(int)

    def predict_scores(self, raw_frame):
        X = self.transform(raw_frame)
        if self.model_type == "pytorch_mlp":
            with torch.no_grad():
                return torch.sigmoid(
                    self.model(torch.tensor(X, dtype=torch.float32))
                ).numpy().reshape(-1)
        if hasattr(self.model, "predict_proba"):
            return self.model.predict_proba(X)[:, 1]
        if hasattr(self.model, "decision_function"):
            return self.model.decision_function(X)
        return self.model.predict(X).astype(float)

    def decision_scores(self, raw_frame):
        X = self.transform(raw_frame)
        if self.model_type == "pytorch_mlp":
            with torch.no_grad():
                return self.model(torch.tensor(X, dtype=torch.float32)).numpy().reshape(-1)
        if hasattr(self.model, "decision_function"):
            return np.asarray(self.model.decision_function(X), dtype=np.float32).reshape(-1)
        if hasattr(self.model, "predict_proba"):
            scores = self.model.predict_proba(X)[:, 1]
            return np.asarray(scores - 0.5, dtype=np.float32)
        return np.asarray(self.model.predict(X), dtype=np.float32).reshape(-1)

    def gradient(self, raw_frame):
        X = self.transform(raw_frame)
        if self.model_type == "pytorch_mlp":
            tensor = torch.tensor(X, dtype=torch.float32, requires_grad=True)
            logits = self.model(tensor)
            gradients = torch.autograd.grad(
                outputs=logits.sum(),
                inputs=tensor,
                create_graph=False,
            )[0].detach().numpy()
            return gradients
        if self.model_type == "logistic_regression":
            coef = np.asarray(self.model.coef_, dtype=np.float32)
            if coef.shape[0] == 1:
                coef = coef[0]
            else:
                coef = coef[-1]
            return np.repeat(coef.reshape(1, -1), len(raw_frame), axis=0)
        raise NotImplementedError(
            f"Standard gradients are not implemented for {self.model_type}"
        )

    def transformed_from_raw(self, raw_frame):
        return self.transform(raw_frame)

    def raw_from_transformed_delta(self, raw_frame, delta_z):
        perturbed = raw_frame.copy()
        delta_z = np.asarray(delta_z, dtype=np.float32)
        raw_delta = delta_z[:, self.numerical_indices] * self.scaler_scale
        for j, name in enumerate(self.numerical_raw_names):
            perturbed[name] = (
                np.asarray(perturbed[name], dtype=np.float32)
                + raw_delta[:, j]
            )
        return perturbed

    def numerical_feature_bounds(self, training_frame):
        bounds = {}
        for name in self.numerical_raw_names:
            values = training_frame[name].to_numpy(dtype=float)
            bounds[name] = (
                float(np.nanmin(values)),
                float(np.nanmax(values)),
            )
        return bounds
