"""
inference_service.py
Simple Flask REST API exposing prediction endpoint and health checks.
Loads preprocessor and model from the models directory.
"""
from flask import Flask, request, jsonify
from pathlib import Path
import joblib
import numpy as np
import traceback

APP = Flask(__name__)
MODEL_DIR = Path("models")

def load_latest():
    meta_path = MODEL_DIR / "model_meta.joblib"
    if not meta_path.exists():
        raise FileNotFoundError("Model metadata not found.")
    meta = joblib.load(meta_path)
    model_file = MODEL_DIR / meta["model"]
    model = joblib.load(model_file)
    preprocessor = joblib.load(MODEL_DIR / "preprocessor.joblib")
    return model, preprocessor

MODEL, PREPROCESSOR = None, None

@APP.before_first_request
def startup():
    global MODEL, PREPROCESSOR
    try:
        MODEL, PREPROCESSOR = load_latest()
        print("Model and preprocessor loaded.")
    except Exception as e:
        print("Failed to load model:", e)
        MODEL, PREPROCESSOR = None, None

@APP.route("/health", methods=["GET"])
def health():
    status = {
        "model_loaded": MODEL is not None,
    }
    return jsonify(status)

@APP.route("/predict", methods=["POST"])
def predict():
    try:
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Empty payload"}), 400
        # Expect a list of records or a single record
        records = payload if isinstance(payload, list) else [payload]
        df = []
        # Build dataframe-like structure: ensure same column order used in preprocessing
        for r in records:
            row = {
                "hour": r.get("hour"),
                "weekday": r.get("weekday"),
                "temperature": r.get("temperature"),
                "population_density": r.get("population_density"),
                "nearby_establishments": r.get("nearby_establishments"),
                "socioeconomic_index": r.get("socioeconomic_index"),
                "previous_incidents": r.get("previous_incidents"),
                "location": r.get("location"),
                "crime_type": r.get("crime_type")
            }
            df.append(row)
        import pandas as pd
        df = pd.DataFrame(df)
        X = PREPROCESSOR.transform(df)
        probs = MODEL.predict_proba(X)[:,1]
        preds = MODEL.predict(X)
        results = []
        for i, r in enumerate(records):
            results.append({
                "input": r,
                "predicted_label": int(preds[i]),
                "probability": float(probs[i])
            })
        return jsonify({"results": results})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    APP.run(host="0.0.0.0", port=5000, debug=False)
