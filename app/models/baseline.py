from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier

from app.utils.config import data_dir


@dataclass
class ModelArtifacts:
    model_path: Path


def train_baseline(X: pd.DataFrame, y: pd.Series) -> ModelArtifacts:
    model = GradientBoostingClassifier(random_state=42)
    model.fit(X, y)
    outdir = data_dir() / "models"
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "baseline_gb.joblib"
    joblib.dump(model, path)
    return ModelArtifacts(model_path=path)


def load_model(path: Path | None = None):
    if path is None:
        path = data_dir() / "models" / "baseline_gb.joblib"
    return joblib.load(path)


def predict_proba(model, X: pd.DataFrame) -> pd.Series:
    """Backward-compatible: return probability of positive class (1 or last)."""
    proba = model.predict_proba(X)
    classes = list(model.classes_)
    if 1 in classes:
        idx = classes.index(1)
    else:
        idx = int(np.argmax(classes))
    col = proba[:, idx]
    return pd.Series(col, index=X.index)


def predict_proba_all(model, X: pd.DataFrame) -> pd.DataFrame:
    """Return probability DataFrame with columns as model.classes_."""
    arr = model.predict_proba(X)
    classes = list(model.classes_)
    df = pd.DataFrame(arr, index=X.index, columns=classes)
    return df
