from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

from model import FEATURES, predict_duration, train_demo_model
from storage import (
    DB_PATH, add_session, add_subject, add_topic, complete_session,
    delete_session, delete_topic, get_sessions, get_subjects, get_topics,
    init_db, mark_topic_completed, personal_training_records,
)

st.set_page_config(page_title="StudyFlow | Smart Study Planner", page_icon="📚", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: linear-gradient(180deg, #f8f8ff 0%, #f3f5fb 100%); }
.block-container { max-width: 1320px; padding-top: 1.6rem; padding-bottom: 2.4rem; }
section[data-testid="stSidebar"] { background: #1d2340; }
section[data-testid="stSidebar"] * { color: #f4f4ff !important; }
h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #222746; }
.hero { background: linear-gradient(120deg, #252b50 0%, #494c7d 58%, #7772a7 100%); color: white; padding: 25px 29px; border-radius: 22px; margin-bottom: 20px; box-shadow: 0 12px 34px rgba(42,45,88,.14); }
.hero .eyebrow { color: #d8d5ff; font-size: .72rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
.hero h1 { color: white !important; font-size: 2.0rem; margin: 4px 0; }
.hero p { color: #e8e7f7; margin: 0; }
div[data-testid="stMetric"] { background: white; border: 1px solid #e8e8f3; padding: 14px 15px; border-radius: 15px; box-shadow: 0 4px 14px rgba(30,35,70,.035); }
.panel { background: white; border: 1px solid #e8e8f3; border-radius: 16px; padding: 17px 18px; }
.muted { color: #737895; font-size: .88rem; }
.pill { display:inline-block; background:#f0efff; color:#56518a; padding:4px 9px; border-radius:999px; font-size:.74rem; font-weight:700; }
div.stButton > button, div.stDownloadButton > button { border-radius: 10px; font-weight: 650; }
.footer { color:#8d91a8; font-size:.78rem; text-align:center; padding:22px 0 4px; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def baseline_model():
    return train_demo_model()


try:
    init_db()
    demo_model, demo_metrics, demo_frame = baseline_model()
except Exception as exc:
    st.error(f"StudyFlow could not initialize: {exc}")
    st.stop()

subjects = get_subjects()
topics = get_topics()
sessions = get_sessions()
actual_records = personal_training_records()

with st.sidebar:
    st.markdown("# 📚 StudyFlow")
    st.caption("Plan with clarity. Study with purpose.")
    page = st.radio("YOUR WORKSPACE", ["Dashboard", "My Subjects", "Study Planner", "Study History", "About & Model"])
    st.divider()
    st.markdown("**Today**")
    st.write(date.today().strftime("%A, %d %B %Y"))
    st.caption("A personal study planner. No login required.")

st.markdown("""
<div class="hero">
  <div class="eyebrow">YOUR PERSONAL STUDY SPACE</div>
  <h1>Make your study time count.</h1>
  <p>Organize subjects, estimate study duration with Linear Regression, and keep track of your progress.</p>
</div>
""", unsafe_allow_html=True)

if page == "Dashboard":
    completed = [s for s in sessions if s["status"] == "Completed"]
    planned = [s for s in sessions if s["status"] == "Planned"]
    upcoming = sorted([s for s in planned if s["session_date"] >= date.today().isoformat()], key=lambda x: (x["session_date"], x["start_time"]))
    completed_topics = [t for t in topics if t["status"] == "Completed"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Subjects", len(subjects))
    c2.metric("Topics", len(topics))
    c3.metric("Sessions completed", len(completed))
    c4.metric("Upcoming sessions", len(upcoming))

    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("Your next study sessions")
        if upcoming:
            for item in upcoming[:5]:
                with st.container(border=True):
                    a, b = st.columns([4, 1])
                    a.markdown(f"**{item['topic_title']}**")
                    a.caption(f"{item['subject_name']} · {item['session_date']} · {item['start_time']}")
                    b.metric("Planned", f"{item['estimated_hours']:.1f} h")
        else:
            st.info("No upcoming sessions. Open Study Planner to schedule your first session.")
    with right:
        st.subheader("Syllabus progress")
        if topics:
            progress = len(completed_topics) / len(topics)
            st.progress(progress, text=f"{len(completed_topics)} of {len(topics)} topics marked complete")
            by_subject = []
            for subject in subjects:
                subject_topics = [t for t in topics if t["subject_id"] == subject["id"]]
                if subject_topics:
                    done = sum(t["status"] == "Completed" for t in subject_topics)
                    by_subject.append({"Subject": subject["name"], "Completed": done, "Total": len(subject_topics)})
            if by_subject:
                st.dataframe(pd.DataFrame(by_subject), use_container_width=True, hide_index=True)
        else:
            st.info("Add your subjects and topics to start tracking progress.")

    if completed:
        st.subheader("Recent study activity")
        recent = sorted(completed, key=lambda x: x["session_date"], reverse=True)[:7]
        activity = pd.DataFrame([{"Date": s["session_date"], "Subject": s["subject_name"], "Topic": s["topic_title"], "Actual hours": s["actual_hours"]} for s in recent])
        st.dataframe(activity, use_container_width=True, hide_index=True)
    st.caption("Study-duration estimates initially use a clearly labelled synthetic demonstration dataset. They are planning aids, not guaranteed completion times.")
    st.warning("Privacy note: this version has no login. If deployed publicly, visitors may use the same app database. Do not enter sensitive personal information. Keep a local backup of studyflow.db.")

elif page == "My Subjects":
    st.subheader("Subjects and topics")
    st.write("Create your subject list and add the topics you need to study.")
    with st.expander("＋ Add a subject", expanded=not subjects):
        with st.form("subject_form", clear_on_submit=True):
            subject_name = st.text_input("Subject name", placeholder="e.g. Applied Statistics")
            submit_subject = st.form_submit_button("Add subject", type="primary")
            if submit_subject:
                if not subject_name.strip():
                    st.error("Enter a subject name.")
                else:
                    try:
                        add_subject(subject_name)
                        st.success("Subject added.")
                        st.rerun()
                    except Exception:
                        st.error("That subject already exists. Choose another name.")

    subjects = get_subjects()
    if subjects:
        with st.expander("＋ Add a topic", expanded=bool(subjects) and not topics):
            with st.form("topic_form", clear_on_submit=True):
                subject_map = {s["name"]: s["id"] for s in subjects}
                chosen_subject = st.selectbox("Subject", list(subject_map.keys()))
                topic_title = st.text_input("Topic / chapter name", placeholder="e.g. Sampling Distributions")
                a, b = st.columns(2)
                pages = a.number_input("Approximate pages", min_value=1, max_value=500, value=10)
                difficulty = b.slider("Difficulty", 1, 5, 3, help="1 = easy, 5 = very difficult")
                c, d = st.columns(2)
                familiarity = c.slider("Your familiarity", 1, 5, 3, help="1 = new to me, 5 = very familiar")
                complexity = d.slider("Topic complexity", 1, 5, 3)
                has_exam_date = st.checkbox("Set an exam / deadline date")
                exam_date = st.date_input("Exam / deadline", value=date.today()) if has_exam_date else None
                submit_topic = st.form_submit_button("Save topic", type="primary")
                if submit_topic:
                    if not topic_title.strip():
                        st.error("Enter a topic name.")
                    else:
                        try:
                            add_topic(subject_map[chosen_subject], topic_title, int(pages), difficulty, familiarity, complexity,
                                      exam_date.isoformat() if exam_date else None)
                            st.success("Topic added.")
                            st.rerun()
                        except Exception:
                            st.error("This topic may already exist under that subject.")
    else:
        st.info("Add a subject first. Then you can add topics under it.")

    topics = get_topics()
    if topics:
        st.markdown("#### Your topic list")
        table = pd.DataFrame([{
            "Subject": t["subject_name"], "Topic": t["title"], "Pages": t["pages"],
            "Difficulty": t["difficulty"], "Familiarity": t["familiarity"],
            "Exam date": t["exam_date"] or "Not set", "Status": t["status"]
        } for t in topics])
        st.dataframe(table, use_container_width=True, hide_index=True)
        with st.form("topic_status_form"):
            topic_options = {f"{t['subject_name']} — {t['title']}": t["id"] for t in topics}
            selected_label = st.selectbox("Update topic status", list(topic_options.keys()))
            new_status = st.selectbox("Status", ["Not started", "In progress", "Completed"])
            update_status = st.form_submit_button("Update status")
            if update_status:
                from storage import update_topic_status
                update_topic_status(topic_options[selected_label], new_status)
                st.success("Topic status updated.")
                st.rerun()
        with st.expander("Delete a topic"):
            delete_label = st.selectbox("Select topic to delete", list(topic_options.keys()), key="delete_topic_select")
            if st.button("Delete selected topic", type="secondary"):
                delete_topic(topic_options[delete_label])
                st.warning("Topic and its linked sessions were deleted.")
                st.rerun()

elif page == "Study Planner":
    st.subheader("Plan a study session")
    topics = get_topics()
    if not topics:
        st.info("Add at least one subject and topic in My Subjects before creating a plan.")
    else:
        topic_map = {f"{t['subject_name']} — {t['title']}": t for t in topics}
        selected = st.selectbox("Choose a topic", list(topic_map.keys()))
        topic = topic_map[selected]
        estimate = predict_duration(demo_model, pages=topic["pages"], difficulty=topic["difficulty"],
                                    familiarity=topic["familiarity"], complexity=topic["complexity"])
        metric_col, details_col = st.columns([1, 2])
        with metric_col:
            st.metric("Estimated study time", f"{estimate:.1f} hours")
            st.caption("Linear Regression estimate")
        with details_col:
            st.markdown("**Prediction inputs**")
            st.write(f"{topic['pages']} pages · difficulty {topic['difficulty']}/5 · familiarity {topic['familiarity']}/5 · complexity {topic['complexity']}/5")
        st.info("This estimate comes from an illustrative synthetic training dataset. Your own study history is recorded so you can compare actual time with the estimate.")
        with st.form("schedule_form", clear_on_submit=True):
            a, b = st.columns(2)
            session_date = a.date_input("Study date", value=date.today() + timedelta(days=1), min_value=date.today())
            start_time = b.time_input("Start time", value=datetime.now().replace(minute=0, second=0, microsecond=0).time())
            planned_hours = st.number_input("Planned duration (hours)", min_value=0.25, max_value=12.0, value=float(estimate), step=0.25)
            notes = st.text_input("Session note (optional)", placeholder="e.g. Read notes and solve 5 examples")
            create_plan = st.form_submit_button("Add to my study plan", type="primary")
            if create_plan:
                add_session(topic, session_date.isoformat(), start_time.strftime("%H:%M"), float(planned_hours), notes)
                st.success("Study session scheduled.")
                st.rerun()

        st.markdown("#### Upcoming plan")
        sessions = get_sessions()
        planned = [s for s in sessions if s["status"] == "Planned"]
        if planned:
            schedule = pd.DataFrame([{"Date": s["session_date"], "Time": s["start_time"], "Subject": s["subject_name"],
                                      "Topic": s["topic_title"], "Planned hours": s["estimated_hours"]} for s in planned])
            st.dataframe(schedule, use_container_width=True, hide_index=True)
            planned_map = {f"{s['session_date']} {s['start_time']} — {s['topic_title']} ({s['subject_name']})": s["id"] for s in planned}
            with st.expander("Remove a planned session"):
                remove_choice = st.selectbox("Select session", list(planned_map.keys()))
                if st.button("Remove selected session"):
                    delete_session(planned_map[remove_choice])
                    st.success("Planned session removed.")
                    st.rerun()
        else:
            st.caption("No planned sessions yet.")

elif page == "Study History":
    st.subheader("Record what you actually studied")
    sessions = get_sessions()
    pending = [s for s in sessions if s["status"] == "Planned"]
    if pending:
        labels = {f"{s['session_date']} {s['start_time']} — {s['topic_title']} ({s['subject_name']})": s for s in pending}
        with st.form("complete_session_form"):
            selected_label = st.selectbox("Completed session", list(labels.keys()))
            actual_hours = st.number_input("Actual study time (hours)", min_value=0.1, max_value=16.0, value=1.0, step=0.1)
            notes = st.text_input("What did you complete? (optional)")
            complete = st.form_submit_button("Mark session completed", type="primary")
            if complete:
                complete_session(labels[selected_label]["id"], float(actual_hours), notes)
                st.success("Study session recorded.")
                st.rerun()
    else:
        st.info("There are no planned sessions waiting to be completed. Schedule one in Study Planner.")

    sessions = get_sessions()
    if sessions:
        st.markdown("#### Session history")
        rows = [{"Date": s["session_date"], "Subject": s["subject_name"], "Topic": s["topic_title"],
                 "Planned (h)": s["estimated_hours"], "Actual (h)": s["actual_hours"] if s["actual_hours"] is not None else "—",
                 "Status": s["status"]} for s in sessions]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        completed = [s for s in sessions if s["status"] == "Completed" and s["actual_hours"] is not None]
        if completed:
            comparison = pd.DataFrame([{"Topic": s["topic_title"], "Estimated hours": s["estimated_hours"], "Actual hours": s["actual_hours"]} for s in completed])
            st.markdown("#### Estimated vs actual time")
            st.bar_chart(comparison.set_index("Topic"))
            export = pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
            st.download_button("Download study history (CSV)", export, "studyflow_study_history.csv", "text/csv")
    records = personal_training_records()
    if len(records) >= 20:
        st.success(f"You have {len(records)} completed study records. There is enough data to explore a personal Linear Regression calibration in a future version.")
    elif records:
        st.caption(f"{len(records)}/20 completed sessions recorded. Keep logging actual durations to build a larger personal dataset.")

elif page == "About & Model":
    st.subheader("How StudyFlow uses Linear Regression")
    st.write("The model estimates study duration from four inputs: page count, difficulty, familiarity and topic complexity.")
    st.latex(r"\widehat{\text{Study Time}} = b_0 + b_1(\text{Pages}) + b_2(\text{Difficulty}) + b_3(\text{Familiarity}) + b_4(\text{Complexity})")
    a, b, c = st.columns(3)
    a.metric("Training records", demo_metrics["total_rows"])
    b.metric("Test MAE", f"{demo_metrics['mae']:.2f} hours")
    c.metric("Test R²", f"{demo_metrics['r2']:.2f}")
    st.markdown("#### Model coefficients")
    coefficients = pd.DataFrame({"Input feature": FEATURES, "Coefficient": demo_model.coef_})
    st.dataframe(coefficients, use_container_width=True, hide_index=True)
    st.warning("Transparency note: the bundled training data is synthetic demonstration data. The model is included to demonstrate Linear Regression; its test metrics measure performance on that simulated dataset only. They do not establish real-world accuracy for an individual student.")
    st.markdown("#### Model evaluation")
    st.write(f"The demonstration dataset was split into {demo_metrics['train_rows']} training rows and {demo_metrics['test_rows']} test rows using a fixed random seed. Mean Absolute Error (MAE) is shown in hours. R² is a goodness-of-fit statistic on the synthetic holdout set.")
    st.markdown("#### Features used")
    st.dataframe(pd.DataFrame([
        {"Feature": "Pages", "Meaning": "Approximate number of pages to cover"},
        {"Feature": "Difficulty", "Meaning": "Student rating from 1 (easy) to 5 (very difficult)"},
        {"Feature": "Familiarity", "Meaning": "Student familiarity from 1 (new) to 5 (very familiar)"},
        {"Feature": "Complexity", "Meaning": "Topic complexity rating from 1 to 5"},
    ]), use_container_width=True, hide_index=True)
    st.markdown("#### Local data and privacy")
    st.write("Subjects, topics and study-session records are stored in a local SQLite file named studyflow.db. No account or external API is required. On a hosted demo, local files may be reset when the app environment is rebuilt; do not use the hosted version as the only copy of important study records.")

st.markdown("<div class='footer'>StudyFlow · Linear Regression study-duration planning · Personal study prototype</div>", unsafe_allow_html=True)
