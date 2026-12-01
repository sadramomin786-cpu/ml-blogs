# NeighborLab — K-Nearest Neighbors Interactive Blog

A beginner-friendly, submission-oriented KNN mini project. It includes explanations, an interactive fruit-classification playground, a five-round game, a shuffled concept quiz, a Python example, and live Open-Meteo weather data.

## Run the website

**Option A (recommended):**
1. Extract the ZIP.
2. Open a terminal in this folder.
3. Run `py -m http.server 8000` on Windows, or `python -m http.server 8000` on macOS/Linux.
4. Open `http://127.0.0.1:8000` in your browser.

**Option B:** Open `index.html` directly. Using a local HTTP server is recommended for consistent browser behavior.

The page is a static site; it does not require `pip install` or a Python backend. It can also be published to Netlify by uploading the folder (with `index.html` at its root).

## Test the Python example

No third-party packages are needed:

```bash
py knn_demo.py
py -m unittest discover -s tests -v
```

On macOS/Linux use `python` instead of `py` if needed.

## Features

- KNN concept guide, Euclidean distance formula, benefits and limitations
- Interactive fruit classifier with Sweetness, Crunchiness and K sliders
- Scatterplot, nearest-neighbor table, distances and majority-vote result
- Five-round “Neighbor Detective” game; rounds are shuffled on restart
- Five-question concept quiz; question and option order are shuffled
- Live current weather and upcoming hourly forecast for Mumbai, Delhi, Bengaluru or Pune
- Accessible loading/error messages, request timeout, retry button and JSON response validation
- Plain-Python KNN implementation and unit tests

## Real-time data note

The Live Data section requests current conditions and hourly forecast values from the Open-Meteo Forecast API in the browser. Internet access is required; third-party services can occasionally be unavailable. The interface displays a readable error and retry option rather than leaving a spinner running forever. Weather is model-based forecast data and is kept separate from the fruit-classification training examples. The fruit values are illustrative teaching data, not scientific measurements.

Data provider: https://open-meteo.com/ (CC BY 4.0; attribution included in the website).

## Academic explanation

KNN stores labeled examples. For a query, it calculates a distance to each example, selects the K nearest, and predicts the most common label among them. In this project, two simple features—sweetness and crunchiness—make the steps visible. Feature scaling matters when feature ranges differ. K should be selected using validation data in a real task; the demo uses a small illustrative dataset to keep the mechanics easy to inspect.

## Main files

- `index.html` — complete interactive site, styles, charts and browser logic
- `knn_demo.py` — plain-Python KNN example
- `tests/test_knn.py` — unit tests
- `requirements.txt` — notes that no extra Python packages are required
- `PROJECT_REPORT.md` — short project write-up for review/submission
