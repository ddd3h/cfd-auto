from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier

from app.utils.config import data_dir


@dataclass
class OnlineArtifacts:
    model_path: Path


def init_online_model(classes=(-1, 0, 1)) -> SGDClassifier:
    clf = SGDClassifier(random_state=42, loss="log_loss", alpha=1e-4)
    # Initialize with a tiny dummy batch to set classes
    X0 = np.zeros((len(classes), 1))
    y0 = np.array(classes)
    clf.partial_fit(X0, y0, classes=np.array(classes))
    return clf


def save_online_model(model: SGDClassifier, name: str = "online_sgd.joblib") -> Path:
    outdir = data_dir() / "models"
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / name
    joblib.dump(model, path)
    return path


def load_online_model(path: Path | None = None) -> SGDClassifier:
    if path is None:
        path = data_dir() / "models" / "online_sgd.joblib"
    return joblib.load(path)

