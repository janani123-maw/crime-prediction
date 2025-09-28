"""
utils.py
Miscellaneous utilities: evaluation, serialization helpers, logging helpers.
"""
import json
import joblib
from pathlib import Path
from sklearn.metrics import classification_report, roc_auc_score
import numpy as np
import logging
import datetime

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "app.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

def save_json(obj, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)

def load_joblib(path):
    return joblib.load(path)

def evaluate_model(model, X, y):
    preds = model.predict(X)
    probs = model.predict_proba(X)[:,1] if hasattr(model, "predict_proba") else None
    report = classification_report(y, preds, output_dict=True)
    auc = roc_auc_score(y, probs) if probs is not None else None
    return {"report": report, "roc_auc": auc}

def log_info(msg, **kwargs):
    logging.info(msg + " " + json.dumps(kwargs, default=str))

def pretty_print_report(report):
    import pprint
    pprint.pprint(report)

def timestamp():
    return datetime.datetime.utcnow().isoformat()
