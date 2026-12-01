#!/usr/bin/env python3
"""Decision tree classifier: predict rain in the following hour from Open-Meteo data.

Features at hour t predict whether precipitation at hour t+1 exceeds 0.1 mm.
The newest time block is held out chronologically. No offline or fabricated-data
fallback is used; if the live archive request fails, the script reports an error.

Examples:
    python live_decision_tree.py --city Mumbai
    python live_decision_tree.py --city London --test-share 0.25 --max-depth 5 --min-leaf 40 --csv results.csv

Requirements: pip install numpy scikit-learn
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
)
from sklearn.tree import DecisionTreeClassifier

CITIES = {
    "Mumbai": (19.08, 72.88),
    "Delhi": (28.61, 77.21),
    "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27),
    "Pune": (18.52, 73.86),
    "London": (51.51, -0.13),
    "New York": (40.71, -74.01),
    "Tokyo": (35.68, 139.69),
}
FEATURES = [
    "temperature_2m",
    "relative_humidity_2m",
    "cloud_cover",
    "pressure_msl",
    "wind_speed_10m",
]
FEATURE_LABELS = [
    "temperature_c",
    "relative_humidity_pct",
    "cloud_cover_pct",
    "pressure_msl_hpa",
    "wind_speed_kmh",
]


def get_json(url: str) -> dict:
    request = urllib.request.Request(
        url, headers={"User-Agent": "DecisionTreeStudentProject/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def archive_period() -> tuple[str, str]:
    # Archive data may not include the newest complete hours; end one week ago.
    end = date.today() - timedelta(days=7)
    start = end - timedelta(days=179)
    return start.isoformat(), end.isoformat()


def fetch_archive(city: str):
    latitude, longitude = CITIES[city]
    start, end = archive_period()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(FEATURES + ["precipitation"]),
        "timezone": "UTC",
    }
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    hourly = get_json(url).get("hourly")
    if not hourly or "time" not in hourly:
        raise RuntimeError("the historical archive API did not return hourly rows")

    X, y, times, target_precip = [], [], [], []
    # Keep the predictors at t and use precipitation at t+1 as the target.
    for i in range(len(hourly["time"]) - 1):
        features = [hourly[name][i] for name in FEATURES]
        rain_mm = hourly["precipitation"][i + 1]
        if all(isinstance(v, (int, float)) and np.isfinite(v) for v in features) and \
                isinstance(rain_mm, (int, float)) and np.isfinite(rain_mm):
            X.append(features)
            y.append(int(rain_mm > 0.1))
            times.append(hourly["time"][i])
            target_precip.append(float(rain_mm))

    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    if len(y_arr) < 500:
        raise RuntimeError(f"only {len(y_arr)} complete examples returned; at least 500 are required")
    if len(np.unique(y_arr)) != 2:
        raise RuntimeError("the archive period has only one target class; try another city")
    return X_arr, y_arr, times, target_precip, start, end


def fetch_current_forecast(city: str):
    latitude, longitude = CITIES[city]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(FEATURES + ["precipitation"]),
        "forecast_days": 2,
        "timezone": "UTC",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(params)
    hourly = get_json(url).get("hourly")
    if not hourly or "time" not in hourly:
        raise RuntimeError("the forecast API did not return hourly rows")
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    selected = -1
    for i, stamp in enumerate(hourly["time"]):
        if datetime.fromisoformat(stamp) <= now:
            selected = i
        else:
            break
    if selected < 0 or selected + 1 >= len(hourly["time"]):
        raise RuntimeError("could not locate a predictor snapshot and its following target hour")
    features = [hourly[name][selected] for name in FEATURES]
    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in features):
        raise RuntimeError("forecast predictors are missing")
    rain_mm = hourly["precipitation"][selected + 1]
    return hourly["time"][selected], hourly["time"][selected + 1], np.asarray(features, dtype=float), rain_mm


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--city", default="Mumbai", choices=CITIES)
    parser.add_argument("--test-share", type=float, default=0.20,
                        help="fraction reserved for the newest rows (0.05 to 0.50)")
    parser.add_argument("--max-depth", type=int, default=4, help="maximum tree depth")
    parser.add_argument("--min-leaf", type=int, default=25, help="minimum rows in each leaf")
    parser.add_argument("--threshold", type=float, default=0.50,
                        help="classify rain when the leaf probability meets this threshold")
    parser.add_argument("--csv", help="optional destination for prediction and label rows")
    args = parser.parse_args()
    if not 0.05 <= args.test_share <= 0.50:
        parser.error("--test-share must be between 0.05 and 0.50")
    if not 1 <= args.max_depth <= 20:
        parser.error("--max-depth must be between 1 and 20")
    if args.min_leaf < 2:
        parser.error("--min-leaf must be at least 2")
    if not 0.05 <= args.threshold <= 0.95:
        parser.error("--threshold must be between 0.05 and 0.95")

    try:
        X, y, times, target_precip, start, end = fetch_archive(args.city)
    except Exception as exc:
        print(f"Could not load live Open-Meteo archive data: {exc}", file=sys.stderr)
        print("Check internet access and try again. No fabricated rows are substituted.", file=sys.stderr)
        return 2

    cut = int(len(y) * (1 - args.test_share))
    X_train, X_test = X[:cut], X[cut:]
    y_train, y_test = y[:cut], y[cut:]
    if len(np.unique(y_train)) < 2:
        print("Training rows contain only one target class; try another city or period.", file=sys.stderr)
        return 2

    model = DecisionTreeClassifier(
        criterion="gini",
        max_depth=args.max_depth,
        min_samples_leaf=args.min_leaf,
        random_state=42,
    )
    model.fit(X_train, y_train)
    classes = list(model.classes_)
    rain_col = classes.index(1)
    test_prob = model.predict_proba(X_test)[:, rain_col]
    test_pred = (test_prob >= args.threshold).astype(int)
    majority_class = int(np.mean(y_train) >= 0.5)
    baseline_pred = np.full_like(y_test, majority_class)

    print("Project: Decision Tree — rain in the following hour")
    print(f"City: {args.city}; archive period: {start} to {end} UTC")
    print(f"Examples: {len(y)} total; {len(y_train)} training; {len(y_test)} held-out test")
    print(f"Observed rain rate: train {np.mean(y_train):.1%}; test {np.mean(y_test):.1%}")
    print(f"Tree: max_depth={args.max_depth}; min_samples_leaf={args.min_leaf}; threshold={args.threshold:.2f}")
    print(f"Test accuracy          : {accuracy_score(y_test, test_pred):.3f}")
    print(f"Test balanced accuracy : {balanced_accuracy_score(y_test, test_pred):.3f}")
    print(f"Test precision (rain)  : {precision_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test recall (rain)     : {recall_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test F1                : {f1_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test log loss          : {log_loss(y_test, test_prob, labels=[0, 1]):.3f} (lower is better)")
    baseline_accuracy = accuracy_score(y_test, baseline_pred)
    print(f"Majority baseline accuracy: {baseline_accuracy:.3f}")
    if accuracy_score(y_test, test_pred) < baseline_accuracy:
        print("Caution: accuracy is below the majority baseline; review precision, recall, F1 and false alarms.")
    print("Confusion matrix [rows=actual 0/1, columns=predicted 0/1]:")
    print(confusion_matrix(y_test, test_pred, labels=[0, 1]))
    print("Feature importance (impurity-based; association, not causation):")
    for name, importance in sorted(zip(FEATURE_LABELS, model.feature_importances_), key=lambda pair: pair[1], reverse=True):
        print(f"  {name}: {importance:.3f}")

    try:
        stamp, target_stamp, current_x, forecast_rain = fetch_current_forecast(args.city)
        current_prob = model.predict_proba(current_x.reshape(1, -1))[0, rain_col]
        label = "RAIN" if current_prob >= args.threshold else "NO RAIN"
        print(f"\nForecast-condition estimate for {args.city}:")
        print(f"  Predictor snapshot: {stamp} UTC; target hour: {target_stamp} UTC")
        print(f"  Estimated next-hour rain chance: {current_prob:.1%} -> {label}")
        print("  Predictors: " + ", ".join(f"{name}={value:.1f}" for name, value in zip(FEATURE_LABELS, current_x)))
        if forecast_rain is not None:
            print(f"  Forecast API precipitation for target hour: {forecast_rain:.1f} mm (context only; not a predictor)")
        print("  Educational estimate only; archive and forecast products may differ.")
    except Exception as exc:
        print(f"\nCurrent forecast request failed ({exc}); historical evaluation completed.")

    if args.csv:
        all_prob = model.predict_proba(X)[:, rain_col]
        out = Path(args.csv)
        with out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["timestamp_utc", *FEATURE_LABELS, "rain_next_hour", "target_hour_precipitation_mm",
                             "partition", "rain_probability", "predicted_class_at_threshold"])
            for i, (stamp, features, target, mm, prob) in enumerate(zip(times, X, y, target_precip, all_prob)):
                writer.writerow([stamp, *[f"{v:.4f}" for v in features], target, f"{mm:.4f}",
                                 "train" if i < cut else "test", f"{prob:.6f}", int(prob >= args.threshold)])
        print(f"Saved CSV: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
