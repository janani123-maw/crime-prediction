"""
data_processing.py
Preprocessing utilities: ingestion, feature engineering, encoding, scaling.
Designed to be imported by model_training.py and inference_service.py.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from pathlib import Path
import joblib

DATA_DIR = Path("data")
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

NUMERIC_COLS = ["hour", "weekday", "temperature", "population_density",
                "nearby_establishments", "socioeconomic_index", "previous_incidents"]
CATEGORICAL_COLS = ["location", "crime_type"]

def load_csv(name="train.csv"):
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Data file {path} not found.")
    return pd.read_csv(path)

def build_preprocessor():
    numeric_transformer = Pipeline(steps=[
        ("scaler", StandardScaler())
    ])
    categorical_transformer = Pipeline(steps=[
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse=False))
    ])
    preprocessor = ColumnTransformer(transformers=[
        ("num", numeric_transformer, NUMERIC_COLS),
        ("cat", categorical_transformer, CATEGORICAL_COLS)
    ], remainder="drop")
    return preprocessor

def fit_preprocessor_and_save(df, filename="preprocessor.joblib"):
    preprocessor = build_preprocessor()
    X = df[NUMERIC_COLS + CATEGORICAL_COLS]
    preprocessor.fit(X)
    joblib.dump(preprocessor, MODEL_DIR / filename)
    return preprocessor

def load_preprocessor(filename="preprocessor.joblib"):
    return joblib.load(MODEL_DIR / filename)

def transform_df(df, preprocessor=None):
    if preprocessor is None:
        preprocessor = load_preprocessor()
    X = df[NUMERIC_COLS + CATEGORICAL_COLS]
    features = preprocessor.transform(X)
    return features

def split_features_labels(df):
    X = df[NUMERIC_COLS + CATEGORICAL_COLS]
    y = df["label"].values
    return X, y

if __name__ == "__main__":
    df = load_csv("train.csv")
    prep = fit_preprocessor_and_save(df)
    print("Preprocessor saved.")
