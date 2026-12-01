"""Logistic regression: predict whether rain occurs in the following hour.

Uses recent hourly Open-Meteo archive data; predictors at hour t are used to
predict precipitation at hour t+1 (> 0.1 mm means rain). The newest part of
the archive is held out chronologically for testing.

Usage:
    python live_logistic.py --city Mumbai
    python live_logistic.py --city London --test-share 0.25 --csv results.csv

Needs: numpy, scikit-learn (pip install numpy scikit-learn)
Internet access is required for the Open-Meteo APIs.
"""
import argparse
import csv
import json
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
)
from sklearn.preprocessing import StandardScaler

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
    request = urllib.request.Request(url, headers={"User-Agent": "LogisticRegressionStudentProject/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def archive_period():
    # Open-Meteo archive data can have a short availability delay. End a week ago.
    end = date.today() - timedelta(days=7)
    start = end - timedelta(days=179)
    return start.isoformat(), end.isoformat()


def fetch_archive(city: str):
    lat, lon = CITIES[city]
    start, end = archive_period()
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(FEATURES + ["precipitation"]),
        "timezone": "UTC",
    }
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    hourly = get_json(url).get("hourly")
    if not hourly or "time" not in hourly:
        raise RuntimeError("the archive API did not return hourly rows")

    X, y, times, rain_mm = [], [], [], []
    # Feature values at t predict precipitation at t+1: no target-hour leakage.
    for i in range(len(hourly["time"]) - 1):
        features = [hourly[name][i] for name in FEATURES]
        future_rain = hourly["precipitation"][i + 1]
        if all(isinstance(v, (int, float)) and np.isfinite(v) for v in features) and \
                isinstance(future_rain, (int, float)) and np.isfinite(future_rain):
            X.append(features)
            y.append(int(future_rain > 0.1))
            times.append(hourly["time"][i])
            rain_mm.append(float(future_rain))

    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int)
    if len(y) < 500:
        raise RuntimeError(f"only {len(y)} complete examples were returned; at least 500 are required")
    if len(np.unique(y)) != 2:
        raise RuntimeError("the selected archive period contains only one rain/no-rain class; try another city")
    return X, y, times, rain_mm, start, end


def fetch_current_forecast(city: str):
    lat, lon = CITIES[city]
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(FEATURES + ["precipitation"]),
        "forecast_days": 2,
        "timezone": "UTC",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(params)
    hourly = get_json(url).get("hourly")
    if not hourly or "time" not in hourly:
        raise RuntimeError("the forecast API did not return hourly rows")
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    selected = 0
    # Use the latest hourly predictor snapshot at or before now, then compare
    # the estimate against precipitation in the following target hour (t + 1).
    for i, stamp in enumerate(hourly["time"]):
        if datetime.fromisoformat(stamp) <= now:
            selected = i
        else:
            break
    target_index = min(selected + 1, len(hourly["time"]) - 1)
    if target_index == selected:
        raise RuntimeError("forecast response has no following target hour")
    features = [hourly[name][selected] for name in FEATURES]
    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in features):
        raise RuntimeError("forecast predictors were missing")
    rain = hourly["precipitation"][target_index]
    return hourly["time"][selected], hourly["time"][target_index], np.asarray(features, dtype=float), rain


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--city", default="Mumbai", choices=CITIES)
    parser.add_argument("--test-share", type=float, default=0.20, help="fraction reserved for newest hours (default 0.20)")
    parser.add_argument("--threshold", type=float, default=0.50, help="probability threshold for predicting rain (default 0.50)")
    parser.add_argument("--csv", help="optional path to save all model probabilities and labels")
    args = parser.parse_args()
    if not 0.05 <= args.test_share <= 0.5:
        parser.error("--test-share must be between 0.05 and 0.50")
    if not 0.05 <= args.threshold <= 0.95:
        parser.error("--threshold must be between 0.05 and 0.95")

    try:
        X, y, times, rain_mm, start, end = fetch_archive(args.city)
    except Exception as exc:
        raise SystemExit(
            f"Could not load Open-Meteo archive data: {exc}\n"
            "Check internet access and try again. This project does not substitute fabricated live data."
        )

    cut = int(len(y) * (1 - args.test_share))
    X_train, X_test = X[:cut], X[cut:]
    y_train, y_test = y[:cut], y[cut:]
    if len(np.unique(y_train)) != 2:
        raise SystemExit("Training rows contain only one class. Choose another city or a different period.")

    scaler = StandardScaler().fit(X_train)
    model = LogisticRegression(max_iter=1000, solver="lbfgs")
    model.fit(scaler.transform(X_train), y_train)
    positive_index = int(np.where(model.classes_ == 1)[0][0])
    test_prob = model.predict_proba(scaler.transform(X_test))[:, positive_index]
    test_pred = (test_prob >= args.threshold).astype(int)
    majority = int(np.mean(y_train) >= 0.5)
    baseline_pred = np.full_like(y_test, majority)

    print("Project: Logistic Regression — rain in the following hour")
    print(f"City: {args.city}; archive period: {start} to {end} (UTC)")
    print(f"Examples: {len(y)} total; {len(y_train)} training; {len(y_test)} held-out test")
    print(f"Observed rain rate: train {np.mean(y_train):.1%}; test {np.mean(y_test):.1%}")
    print(f"Decision threshold: {args.threshold:.2f}")
    print(f"Test accuracy : {accuracy_score(y_test, test_pred):.3f}")
    print(f"Test precision: {precision_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test recall   : {recall_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test F1       : {f1_score(y_test, test_pred, zero_division=0):.3f}")
    print(f"Test log loss : {log_loss(y_test, test_prob, labels=[0, 1]):.3f} (lower is better)")
    baseline_accuracy = accuracy_score(y_test, baseline_pred)
    print(f"Majority baseline accuracy: {baseline_accuracy:.3f}")
    if accuracy_score(y_test, test_pred) < baseline_accuracy:
        print("Note: at this threshold, the model is below the majority baseline on accuracy; compare rain-class precision, recall, F1, and false alarms as well.")
    print("Confusion matrix [rows=actual 0/1, columns=predicted 0/1]:")
    print(confusion_matrix(y_test, test_pred, labels=[0, 1]))

    # Report a separately fetched current/upcoming-hour snapshot, when available.
    try:
        stamp, target_stamp, current_x, forecast_rain = fetch_current_forecast(args.city)
        current_prob = model.predict_proba(scaler.transform(current_x.reshape(1, -1)))[0, positive_index]
        label = "RAIN" if current_prob >= args.threshold else "NO RAIN"
        print(f"\nForecast-condition estimate for {args.city}:")
        print(f"  Predictor snapshot: {stamp} UTC; target hour: {target_stamp} UTC")
        print(f"  Estimated chance of rain during the target hour: {current_prob:.1%} -> {label}")
        print("  Predictors: " + ", ".join(f"{name}={value:.1f}" for name, value in zip(FEATURE_LABELS, current_x)))
        if forecast_rain is not None:
            print(f"  Forecast API precipitation for target hour: {forecast_rain:.1f} mm (context only; not used as a predictor)")
        print("  Caution: archive and forecast products differ; this estimate is for learning, not official forecasting.")
    except Exception as exc:
        print(f"\nCurrent forecast request failed ({exc}); historical model evaluation above is still complete.")

    if args.csv:
        all_scaled = scaler.transform(X)
        all_prob = model.predict_proba(all_scaled)[:, positive_index]
        output = Path(args.csv)
        with output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["timestamp_utc", *FEATURE_LABELS, "rain_next_hour", "next_hour_precipitation_mm", "partition", "rain_probability", "predicted_class"])
            for i, (stamp, features, label, mm, prob) in enumerate(zip(times, X, y, rain_mm, all_prob)):
                partition = "train" if i < cut else "test"
                writer.writerow([stamp, *[f"{v:.4f}" for v in features], label, f"{mm:.4f}", partition, f"{prob:.6f}", int(prob >= args.threshold)])
        print(f"Saved CSV: {output.resolve()}")


if __name__ == "__main__":
    main()
