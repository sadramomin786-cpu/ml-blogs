"""Linear Regression utilities for StudyFlow.

The bundled starter dataset is synthetic and explicitly labelled as such.
It is intended to demonstrate the workflow, not establish real study-time laws.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES = ["pages", "difficulty", "familiarity", "complexity"]
TARGET = "actual_hours"
DATA_PATH = Path(__file__).parent / "data" / "demo_study_sessions.csv"


def load_training_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    frame = pd.read_csv(path)
    required = FEATURES + [TARGET, "data_origin"]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Training data is missing columns: {', '.join(missing)}")
    frame = frame[required].copy()
    for column in FEATURES + [TARGET]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=FEATURES + [TARGET])
    frame = frame[(frame[TARGET] > 0) & (frame["pages"] > 0)]
    if len(frame) < 20:
        raise ValueError("At least 20 valid training rows are required.")
    return frame


def train_demo_model(path: str | Path = DATA_PATH) -> tuple[LinearRegression, dict, pd.DataFrame]:
    """Train the baseline model and calculate a held-out evaluation."""
    frame = load_training_data(path)
    x_train, x_test, y_train, y_test = train_test_split(
        frame[FEATURES], frame[TARGET], test_size=0.2, random_state=42
    )
    evaluation_model = LinearRegression()
    evaluation_model.fit(x_train, y_train)
    test_prediction = evaluation_model.predict(x_test)
    metrics = {
        "mae": float(mean_absolute_error(y_test, test_prediction)),
        "r2": float(r2_score(y_test, test_prediction)),
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "total_rows": int(len(frame)),
        "data_origin": str(frame["data_origin"].iloc[0]),
    }
    final_model = LinearRegression()
    final_model.fit(frame[FEATURES], frame[TARGET])
    return final_model, metrics, frame


def predict_duration(model: LinearRegression, *, pages: int, difficulty: int,
                      familiarity: int, complexity: int) -> float:
    values = pd.DataFrame([{
        "pages": pages,
        "difficulty": difficulty,
        "familiarity": familiarity,
        "complexity": complexity,
    }], columns=FEATURES)
    estimate = float(model.predict(values)[0])
    return round(max(0.25, min(estimate, 12.0)), 2)


def train_personal_model(records: Iterable[dict]) -> tuple[LinearRegression, float] | None:
    """Return a model after 20 actual completed sessions; MAE uses 5-fold CV."""
    frame = pd.DataFrame(list(records))
    needed = FEATURES + [TARGET]
    if len(frame) < 20 or any(column not in frame.columns for column in needed):
        return None
    frame = frame[needed].apply(pd.to_numeric, errors="coerce").dropna()
    if len(frame) < 20:
        return None
    from sklearn.model_selection import cross_val_score
    estimator = LinearRegression()
    scores = cross_val_score(
        estimator, frame[FEATURES], frame[TARGET],
        cv=5, scoring="neg_mean_absolute_error"
    )
    estimator.fit(frame[FEATURES], frame[TARGET])
    return estimator, float(-scores.mean())
