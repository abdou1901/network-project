import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import joblib
import numpy as np
import torch


class OfflineOracle:
    def __init__(self, model_path, mode="score", budget=10000):
        artifact = joblib.load(model_path)
        self.preprocessing = artifact["preprocessing"]
        self.model = artifact["model"]
        self.model_type = artifact["model_type"]
        self.mode = mode
        self.budget = budget
        self.query_count = 0
        self.lock = threading.Lock()
        self.log_path = Path(model_path).parent.parent / "reports" / f"{mode}_oracle_queries.jsonl"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def predict(self, rows):
        with self.lock:
            if self.query_count >= self.budget:
                return {"error": "query budget exhausted"}
            self.query_count += len(rows)
        X = self.preprocessing.transform(rows)
        if self.model_type == "multilayer_perceptron":
            with torch.no_grad():
                scores = torch.sigmoid(
                    self.model(torch.tensor(np.asarray(X, dtype=np.float32)))
                ).numpy().reshape(-1)
        elif hasattr(self.model, "predict_proba"):
            scores = self.model.predict_proba(X)[:, 1]
        elif hasattr(self.model, "decision_function"):
            raw = self.model.decision_function(X)
            scores = 1.0 / (1.0 + np.exp(-np.asarray(raw).reshape(-1)))
        else:
            scores = self.model.predict(X).astype(float)
        decisions = (scores >= 0.5).astype(int).tolist()
        scores = scores.tolist()
        with self.log_path.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"count": len(rows), "returned": "hard-label" if self.mode == "hard" else "scores"}) + "\n")
        if self.mode == "hard":
            return {"decisions": decisions}
        return {"scores": scores}


def make_handler(oracle):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            feature_names = payload.get("feature_names")
            records = payload.get("records")
            if not isinstance(records, list):
                self.send_error(400, "records must be a JSON list")
                return
            import pandas as pd
            frame = pd.DataFrame(records)
            if feature_names:
                frame = frame[feature_names]
            response = oracle.predict(frame)
            body = json.dumps(response).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            return
    return Handler
