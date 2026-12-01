Linear Regression: Temperature vs Humidity (moderate-level version)

index.html          Open in a browser. Theory, least-squares visualizer, live lab, 10-question shuffled quiz.
live_regression.py  Same analysis in scikit-learn.
                    pip install numpy scikit-learn
                    python live_regression.py --city Mumbai   (or --offline)

The page and script load real, recent hourly data from Open-Meteo, so they need internet.
The page has dark mode, auto-refresh (every 10 minutes) and an Export CSV button.
The script has --csv out.csv to save the data. Use --offline only for sample data.
Data: Open-Meteo (CC BY 4.0, non-commercial use).
