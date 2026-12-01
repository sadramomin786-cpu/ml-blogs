"""Simple linear regression: temperature -> relative humidity.

Usage:
    python live_regression.py --city Mumbai
    python live_regression.py --offline        (built-in sample data, not real weather)
    python live_regression.py --csv out.csv    (also save the data and predictions)

Needs: numpy, scikit-learn  (pip install numpy scikit-learn)
"""
import argparse
import json
import urllib.request
from datetime import datetime, timezone

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

CITIES = {
    "Mumbai": (19.08, 72.88), "Delhi": (28.61, 77.21), "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27), "Pune": (18.52, 73.86), "London": (51.51, -0.13),
    "New York": (40.71, -74.01), "Tokyo": (35.68, 139.69),
}


def fetch_live(city):
    lat, lon = CITIES[city]
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
           "&hourly=temperature_2m,relative_humidity_2m&past_days=14"
           "&forecast_days=1&timezone=UTC" % (lat, lon))
    with urllib.request.urlopen(url, timeout=15) as r:
        data = json.load(r)["hourly"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    temps, hums = [], []
    for t, a, b in zip(data["time"], data["temperature_2m"], data["relative_humidity_2m"]):
        if datetime.fromisoformat(t) <= now and a is not None and b is not None:
            temps.append(a)
            hums.append(b)
    return np.array(temps), np.array(hums)


def sample_data():
    rng = np.random.default_rng(7)
    hours = np.arange(14 * 24)
    temps = 28 + 4 * np.sin(2 * np.pi * (hours % 24 - 9) / 24) + rng.normal(0, 0.75, hours.size)
    hums = np.clip(78 - 2.6 * (temps - 28) + rng.normal(0, 4, hours.size), 20, 100)
    return temps, hums


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="Mumbai", choices=CITIES)
    ap.add_argument("--test-share", type=float, default=0.2)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--csv", help="optional path to save temperature, humidity and predictions")
    args = ap.parse_args()

    if args.offline:
        temps, hums = sample_data()
        print("Data: SAMPLE (not real weather)")
    else:
        try:
            temps, hums = fetch_live(args.city)
            print("Data: live Open-Meteo,", args.city, "-", len(temps), "hourly rows")
        except Exception as err:
            raise SystemExit("Could not reach Open-Meteo (%s). Check your internet "
                             "connection, or run with --offline for sample data." % err)

    X = temps.reshape(-1, 1)
    cut = int(len(hums) * (1 - args.test_share))  # earlier hours train, newest hours test
    X_train, X_test, y_train, y_test = X[:cut], X[cut:], hums[:cut], hums[cut:]

    model = LinearRegression().fit(X_train, y_train)
    pred = model.predict(X_test)
    baseline = np.full_like(y_test, y_train.mean(), dtype=float)

    print("Equation: RH = %.2f + %.3f * T" % (model.intercept_, model.coef_[0]))
    print("Test MAE : %.2f" % mean_absolute_error(y_test, pred))
    print("Test RMSE: %.2f  (guess-the-average RMSE: %.2f)" % (
        mean_squared_error(y_test, pred) ** 0.5, mean_squared_error(y_test, baseline) ** 0.5))
    print("Test R2  : %.3f" % r2_score(y_test, pred))

    if args.csv:
        all_pred = model.predict(X)
        with open(args.csv, "w") as f:
            f.write("temperature_c,relative_humidity_pct,partition,predicted_humidity_pct,residual\n")
            for i in range(len(hums)):
                part = "test" if i >= cut else "train"
                f.write("%.2f,%.1f,%s,%.2f,%.2f\n" % (temps[i], hums[i], part, all_pred[i], hums[i] - all_pred[i]))
        print("Saved", args.csv)


if __name__ == "__main__":
    main()
