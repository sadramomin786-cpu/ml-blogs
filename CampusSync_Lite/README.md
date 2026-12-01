# CampusSync Lite
### KNN-based College Event Recommendation and Timetable Clash Checker

CampusSync Lite is a small college-oriented application that helps students discover events relevant to their interests and identify schedule clashes with their weekly classes.

## What it does
- Ranks events using a content-based K-Nearest Neighbors (KNN) recommender.
- Lets a student maintain a department, year and interest profile.
- Lets a student enter recurring weekly class slots or upload a timetable CSV.
- Flags events whose time overlaps with a class on the same weekday.
- Lets an organiser add events manually or import an events CSV.
- Exports recommendation results to CSV.

## Important project honesty
The app starts with clearly labelled illustrative demo events and an illustrative demo timetable so the interface works immediately. Replace these with verified college information before presenting the results as real campus data.

KNN match scores are text-similarity scores. They are **not** attendance probabilities, event quality scores, or guarantees that a student will enjoy an event.

This is a session-based prototype. Updates made in the app are held in Streamlit session state and are not shared across users or permanently stored. A production college deployment would need authentication, a shared database, permissions, backups and privacy controls.

## Machine Learning method
The recommender combines each event's title, category, department, tags and description into a text representation using TF-IDF. The student's selected interests and department form a profile query. `NearestNeighbors` with cosine distance retrieves the closest events. This is a content-based KNN recommender.

Timetable clash detection is deterministic logic, not machine learning: an event clashes when its weekday matches a class block and the time intervals overlap.

## Run locally
Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload the contents of this folder to a GitHub repository.
2. Open https://share.streamlit.io and sign in with GitHub.
3. Choose **Create app**.
4. Select your repository and branch.
5. Set the entrypoint to `app.py`.
6. Deploy and wait for the build to complete.
7. Test the public URL in a private/incognito browser window.

Deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## CSV templates
- `data/events_upload_template.csv`
- `data/timetable_upload_template.csv`

## Files
- `app.py` - Streamlit interface
- `logic.py` - KNN recommendation and conflict-detection logic
- `requirements.txt` - Python dependencies
- `PROJECT_DOCUMENTATION.pdf` - project report template (fill in student details)
- `data/` - upload templates

## Author details
Student name: ____________________
Student ID: ______________________
Roll number: _____________________
Semester: III
