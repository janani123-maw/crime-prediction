"""
model_training.py
Training pipeline using scikit-learn, hyperparameter sweep, cross-validation,
and model persistence with versioning.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, train_test_split, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import joblib
from pathlib import Path
import datetime
from data_processing import load_csv, build_preprocessor, fit_preprocessor_and_save, transform_df

MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

def train_and_save(n_estimators=200, max_depth=None):
    df = load_csv("train.csv")
    X_raw = df[["hour","weekday","temperature","population_density","nearby_establishments","socioeconomic_index","previous_incidents","location","crime_type"]]
    y = df["label"].values

    preprocessor = build_preprocessor()
    X = preprocessor.fit_transform(X_raw)
    joblib.dump(preprocessor, MODEL_DIR / "preprocessor.joblib")
    print("Saved preprocessor")

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    clf = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, n_jobs=-1, random_state=42)
    param_grid = {
        "n_estimators": [100, 200, 300],
        "max_depth": [None, 10, 20]
    }
    grid = GridSearchCV(clf, param_grid, cv=3, scoring="roc_auc", verbose=2)
    grid.fit(X_train, y_train)
    best = grid.best_estimator_
    print("Best params:", grid.best_params_)

    preds = best.predict(X_val)
    proba = best.predict_proba(X_val)[:,1]
    print("Validation ROC-AUC:", roc_auc_score(y_val, proba))
    print("Classification report:\n", classification_report(y_val, preds))
    cm = confusion_matrix(y_val, preds)
    print("Confusion matrix:\n", cm)

    timestamp = datetime.datetime.utcnow().strftime("%Y%m%d%H%M%S")
    model_filename = MODEL_DIR / f"rf_model_{timestamp}.joblib"
    joblib.dump(best, model_filename)
    # also keep a symlink "latest"
    joblib.dump({"model": str(model_filename.name), "trained_at": timestamp}, MODEL_DIR / "model_meta.joblib")
    print("Model saved to:", model_filename)
    return model_filename

if __name__ == "__main__":
    train_and_save()
