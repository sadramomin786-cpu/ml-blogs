# StudyFlow Test Checklist

Run the app locally with `streamlit run app.py` and verify:

1. Dashboard loads when the database is empty.
2. A subject can be added and remains after refreshing the app locally.
3. A topic can be added with pages, difficulty, familiarity and complexity.
4. The Linear Regression estimator returns a positive duration estimate.
5. A planned session can be added for a date and time.
6. A planned session can be marked complete with actual hours.
7. Completed sessions appear in Study History and the estimate-vs-actual chart.
8. Topic status can be updated to Completed.
9. Study history can be downloaded as CSV.
10. The About & Model page shows the model's synthetic-data disclaimer and holdout metrics.

## Data integrity checks
- The bundled training CSV must retain `data_origin=SYNTHETIC_DEMO_ONLY` in every row.
- Do not describe the starter data as real student observations.
- Do not claim the model is individually calibrated until it is trained and validated on enough genuine user study records.
- For hosted demonstrations, do not promise permanent SQLite storage.
