DECISION TREE: WILL IT RAIN IN THE NEXT HOUR?

Files
  index.html                Interactive lesson, Gini demo, live weather lab,
                            trained-tree visualisation, metrics, what-if tool,
                            CSV export, dark mode, and 500-question quiz bank.
  live_decision_tree.py     Python version using scikit-learn DecisionTreeClassifier.

How to use the website
  1. Open index.html in a modern browser with internet access.
  2. Click “Fetch data & train”. Choose a city, test share, maximum tree depth,
     and minimum leaf size.
  3. Review held-out metrics, the top of the tree, feature importances, and the
     confusion matrix. Change the classification threshold to change predictions
     from the fitted leaf probabilities without retraining the tree.
  4. Use Export CSV to save the loaded examples, timestamps, labels, partitions,
     leaf probabilities, and predictions.
  5. The quiz has 500 generated decision-tree question entries. Each attempt gives
     10 unseen questions and shuffles the answer options. The used-question history
     is stored in the same browser; clearing site storage or switching browsers resets it.

How to run Python
  Install dependencies:
    pip install numpy scikit-learn
  Run:
    python live_decision_tree.py --city Mumbai
    python live_decision_tree.py --city London --test-share 0.25 --max-depth 5 --min-leaf 40 --csv results.csv

Method
  The project requests roughly 180 days of hourly Open-Meteo archive data at runtime,
  ending seven days before the current date to reduce risk from incomplete recent hours.
  Predictors are temperature, relative humidity, cloud cover, sea-level pressure, and
  wind speed at hour t. The target is 1 when precipitation at hour t+1 is greater than
  0.1 mm, else 0. The chronological split uses earlier rows for training and the newest
  selected portion for held-out evaluation. The browser uses an in-page CART-style
  binary decision tree that chooses splits by Gini impurity; the Python script uses
  scikit-learn DecisionTreeClassifier with the Gini criterion.

Live data and limitations
  The historical training/evaluation dataset is fetched when the lab is run. A separate
  Open-Meteo Forecast API call gives the current/upcoming-hour predictor snapshot used for
  an illustrative estimate; target-hour forecast precipitation is displayed only as
  context and is not used as a feature. API failure is reported; no synthetic or fabricated
  weather observations are substituted. Weather values are gridded model products and may
  differ from local station measurements. This is not an official weather forecast.

  Consecutive weather hours are correlated. A chronological split is more suitable than
  randomly shuffling the data but does not eliminate serial dependence. Trees can overfit;
  max depth and minimum leaf size control complexity. Accuracy alone can be misleading if
  dry hours dominate, so also examine rain-class precision, recall, F1, log loss, baseline
  accuracy, and the confusion matrix. The majority-class baseline predicts the training-set
  majority class for every test row. If the tree scores below this baseline, report that
  result honestly; do not claim that it outperforms the baseline. For formal threshold tuning,
  use a separate validation period instead of repeatedly tuning against the held-out test set.
  Feature importance is not evidence of causation.

Data source
  Open-Meteo Historical Weather API: https://archive-api.open-meteo.com/v1/archive
  Open-Meteo Forecast API: https://api.open-meteo.com/v1/forecast
  Review Open-Meteo's current terms and attribution requirements before redistribution
  or commercial use.
