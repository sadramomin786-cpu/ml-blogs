# StudyFlow
### Linear Regression-Based Smart Study Planner and Study-Time Estimator

StudyFlow is a simple personal study-planning web app. It lets a student organise subjects and topics, estimate study duration using a Linear Regression model, schedule study sessions, and record actual study time.

## Features
- Add subjects and study topics.
- Record page count, difficulty, familiarity, topic complexity and optional exam date.
- Predict an estimated study duration with a trained Linear Regression model.
- Add planned study sessions to a personal schedule.
- Mark sessions complete and record actual study duration.
- Track topic completion and compare estimated versus actual study time.
- Download study history as CSV.
- Store subjects, topics and sessions in a local SQLite database.

## Machine Learning method
The project uses **Linear Regression**. The input features are:
- `pages`
- `difficulty` (1 to 5)
- `familiarity` (1 to 5)
- `complexity` (1 to 5)

The target variable is `actual_hours`, representing the time required to complete a study session/topic.

The bundled `data/demo_study_sessions.csv` contains **synthetic demonstration data** created for this project. It is explicitly labelled `SYNTHETIC_DEMO_ONLY`. It helps the application demonstrate the complete modelling workflow before a user has personal study records. Its test-set metrics describe performance only on simulated data; they are not evidence of real-world predictive accuracy.

## Run locally
Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser, usually at `http://localhost:8501`.

## Data storage
The app creates `studyflow.db` in this project folder. This SQLite database stores subjects, topics and study sessions locally. It does not require login, Supabase, an API key or an external database.

**Hosting and privacy limitation:** This version has no login or per-user separation. On a public deployment, visitors may use the same app instance and the same SQLite file. Do not enter sensitive personal information or use a public deployment for private study records. Streamlit Community Cloud local filesystem storage is also not guaranteed to persist across rebuilds or restarts. Keep important records locally. A production version would need authentication, per-user data separation and managed persistent storage.

## Deploy on Streamlit Community Cloud
1. Upload the contents of this folder to a GitHub repository, for example under `StudyFlow/`.
2. Open https://share.streamlit.io and sign in with GitHub.
3. Select **Create app**.
4. Choose your repository and branch.
5. Set the main file path to `StudyFlow/app.py` (adjust if you use a different folder name).
6. Deploy and test the app in a separate browser session.

## Project details
- Student: Sadra Momin
- Roll number: 55017
- College: SIWS College
- Programme: B.Sc. Data Science
- Semester: III

## Limitations
- Study-time predictions are estimates, not guarantees.
- The starter model is trained on synthetic demonstration data.
- Personal study records are stored locally in SQLite.
- The first version is single-user and does not include accounts, cloud sync, reminders or automatic timetable optimization.

## Suggested future improvements
- Re-train a personal model after collecting enough genuine study sessions.
- Add calendar export and optional reminders.
- Add a persistent multi-device database if the app is used by multiple students.

## Author
Sadra Momin | B.Sc. Data Science | SIWS College
