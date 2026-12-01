LOGISTIC REGRESSION: WILL IT RAIN IN THE NEXT HOUR?

Files
  index.html       Interactive lesson, sigmoid demo, live weather lab, metrics,
                   confusion matrix, what-if calculator, and 10-question quiz.
  live_logistic.py Same time-based experiment using scikit-learn.

How to use the website
  1. Open index.html in a modern browser with internet access.
  2. Select a city and click “Fetch data & train”.
  3. Review the held-out test metrics and confusion matrix. Change the decision
     threshold to explore the precision/recall trade-off. For a final scientific
     score, do not select the threshold by repeatedly checking the test set; use
     a separate validation period for threshold selection. Use Export CSV to save rows.

  The current-condition estimate uses predictors from the latest hourly snapshot
  and evaluates the following target hour (t + 1), matching the historical label.
  The model may not outperform a majority-class accuracy baseline; interpret
  precision, recall, F1, false alarms, and the confusion matrix together.

How to run Python
  pip install numpy scikit-learn
  python live_logistic.py --city Mumbai
  python live_logistic.py --city London --test-share 0.25 --threshold 0.40 --csv results.csv

Method
  The app obtains about 180 days of hourly historical data from Open-Meteo, ending
  seven days before the current date to avoid the newest potentially incomplete
  archive hours. Features at hour t are used to predict whether precipitation at
  hour t+1 exceeds 0.1 mm. The split is chronological: earlier rows train the
  model and later rows form the test set. Predictors are standardised from the
  training rows only. The browser fits logistic regression by minimising logistic
  loss with gradient descent; the Python version uses scikit-learn LogisticRegression.
  A separate forecast API request supplies current/upcoming-hour conditions for an
  illustrative probability estimate; the archive and forecast products can differ.

Important caveats
  Weather is time-dependent and neighbouring hours are correlated. Rare rain events
  can make accuracy misleading, so inspect precision, recall, F1, log loss, the rain
  rate, and the confusion matrix. Results vary by city and time period. This is an
  educational model and is not an official or guaranteed weather forecast. There is
  no fabricated-data fallback: API failures are shown to the user.

Data source
  Open-Meteo historical archive and forecast APIs: https://open-meteo.com/
  Weather data are model products and may not be station observations. Check the
  Open-Meteo terms/attribution requirements before redistribution or commercial use.
