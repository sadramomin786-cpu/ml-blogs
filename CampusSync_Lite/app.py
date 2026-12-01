from __future__ import annotations

from datetime import date, datetime, time, timedelta
from io import StringIO

import pandas as pd
import streamlit as st

from logic import (
    EVENT_COLUMNS, TIMETABLE_COLUMNS, normalize_events, recommend_events,
    validate_timetable, with_conflict_flags
)

st.set_page_config(
    page_title="CampusSync Lite",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: linear-gradient(180deg, #f7f8fc 0%, #f2f5fb 100%); }
section[data-testid="stSidebar"] { background: #111a31; }
section[data-testid="stSidebar"] * { color: #f3f6ff !important; }
.block-container { padding-top: 1.7rem; padding-bottom: 2.5rem; max-width: 1400px; }
h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #17223b; }
.hero {
  background: linear-gradient(120deg, #17223b 0%, #253c67 62%, #426b91 100%);
  padding: 26px 30px; border-radius: 22px; color: white; margin-bottom: 20px;
  box-shadow: 0 12px 34px rgba(30,48,84,.14);
}
.hero h1 { color: white !important; margin: 0; font-size: 2.0rem; }
.hero p { color: #d8e3f6; margin: 8px 0 0 0; font-size: .98rem; }
.kicker { color: #91d9c9; text-transform: uppercase; letter-spacing: .14em; font-weight: 700; font-size: .72rem; }
.metric-card {
  background: white; border: 1px solid #e5eaf3; border-radius: 16px;
  padding: 16px 18px; box-shadow: 0 5px 18px rgba(24,39,75,.04);
}
.small-muted { color: #69758d; font-size: .88rem; }
div[data-testid="stMetric"] { background: white; border: 1px solid #e5eaf3; padding: 14px; border-radius: 15px; }
div.stButton > button { border-radius: 10px; font-weight: 650; }
.event-title { font-weight: 750; color: #17223b; font-size: 1.05rem; }
.pill { display: inline-block; padding: 4px 9px; border-radius: 999px; background: #edf4ff; color: #294d83; font-size: .75rem; font-weight: 700; margin-right: 5px; }
.footer { color: #8490a6; font-size: .78rem; text-align: center; padding: 22px 0 5px; }
</style>
""", unsafe_allow_html=True)


def demo_events() -> pd.DataFrame:
    today = date.today()
    source = [
        ("EV001", "Python for Real-World Data", "Technical Workshop", "Data Science", 1, "10:00", "12:00", "Lab 2", "python, pandas, data science, coding", "Hands-on introduction to cleaning and exploring data.", 60),
        ("EV002", "Resume and Interview Studio", "Career", "All Departments", 2, "13:00", "14:30", "Seminar Hall", "career, resume, interview, communication", "Practical resume review and interview preparation.", 80),
        ("EV003", "Campus Photography Walk", "Creative", "All Departments", 3, "15:00", "17:00", "Main Gate", "photography, creative, design, media", "A guided photo walk around campus.", 30),
        ("EV004", "Intro to Machine Learning", "Technical Workshop", "Data Science", 4, "11:00", "13:00", "Computer Lab 1", "machine learning, python, algorithms, data science", "Build intuition for supervised and unsupervised learning.", 45),
        ("EV005", "Inter-Department Quiz", "Competition", "All Departments", 5, "10:30", "12:00", "Auditorium", "quiz, general knowledge, teamwork, competition", "A team-based quiz across academic and general topics.", 100),
        ("EV006", "Design Thinking Sprint", "Innovation", "All Departments", 6, "12:00", "15:00", "Innovation Room", "design, innovation, problem solving, teamwork", "A collaborative sprint to prototype a campus solution.", 40),
        ("EV007", "Data Storytelling with Power BI", "Technical Workshop", "Data Science", 8, "14:00", "16:00", "Lab 3", "power bi, data visualization, analytics, dashboard", "Turn a dataset into a clear visual story.", 50),
        ("EV008", "Open Mic Evening", "Cultural", "All Departments", 9, "16:00", "18:00", "Amphitheatre", "music, speaking, poetry, cultural", "Student performances and open-mic sessions.", 120),
        ("EV009", "Cyber Safety Awareness", "Seminar", "All Departments", 10, "11:00", "12:30", "Seminar Hall", "cybersecurity, safety, digital awareness", "Recognise common digital threats and practice safer online habits.", 90),
        ("EV010", "Statistics in Everyday Decisions", "Academic", "Data Science", 12, "10:00", "11:30", "Room 204", "statistics, probability, data science, analytics", "Explore how statistical reasoning supports everyday decisions.", 55),
    ]
    rows = []
    for row in source:
        event_id, title, category, dept, offset, start, end, venue, tags, desc, cap = row
        rows.append({
            "event_id": event_id, "title": title, "category": category,
            "department": dept, "event_date": (today + timedelta(days=offset)).isoformat(),
            "start_time": start, "end_time": end, "venue": venue,
            "tags": tags, "description": desc, "capacity": cap
        })
    return pd.DataFrame(rows, columns=EVENT_COLUMNS)


def demo_timetable(events: pd.DataFrame) -> pd.DataFrame:
    # Illustrative schedule only; user must replace it with their own schedule.
    first = events.iloc[0]
    second = events.iloc[3]
    return pd.DataFrame([
        {"day": pd.to_datetime(first["event_date"]).day_name(), "start_time": "10:30", "end_time": "11:30", "course": "Applied Statistics (sample)", "room": "Room 201"},
        {"day": pd.to_datetime(second["event_date"]).day_name(), "start_time": "12:00", "end_time": "12:30", "course": "Machine Learning (sample)", "room": "Lab 1"},
    ], columns=TIMETABLE_COLUMNS)


if "events" not in st.session_state:
    st.session_state.events = demo_events()
if "timetable" not in st.session_state:
    st.session_state.timetable = demo_timetable(st.session_state.events)
if "department" not in st.session_state:
    st.session_state.department = "Data Science"
if "year" not in st.session_state:
    st.session_state.year = "Second Year"
if "interests" not in st.session_state:
    st.session_state.interests = ["Python", "Data Science", "Machine Learning"]
if "saved_events" not in st.session_state:
    st.session_state.saved_events = []

events = st.session_state.events.copy()
timetable = st.session_state.timetable.copy()

with st.sidebar:
    st.markdown("## 🎓 CampusSync")
    st.caption("A smarter campus, one schedule.")
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Discover Events", "My Timetable", "Event Manager", "About Project"],
        label_visibility="visible"
    )
    st.divider()
    st.markdown("**Student profile**")
    st.session_state.department = st.selectbox(
        "Department", ["Data Science", "Computer Science", "Commerce", "Management", "Arts", "Science"],
        index=["Data Science", "Computer Science", "Commerce", "Management", "Arts", "Science"].index(st.session_state.department)
    )
    st.session_state.year = st.selectbox("Academic year", ["First Year", "Second Year", "Third Year"],
                                         index=["First Year", "Second Year", "Third Year"].index(st.session_state.year))
    st.session_state.interests = st.multiselect(
        "Your interests",
        ["Python", "Data Science", "Machine Learning", "AI", "Analytics", "Power BI",
         "Career", "Design", "Photography", "Culture", "Sports", "Cybersecurity",
         "Statistics", "Innovation", "Communication", "Entrepreneurship"],
        default=st.session_state.interests
    )
    st.caption("Recommendations use K-Nearest Neighbors (KNN).")
    st.divider()
    st.caption("Prototype status: session-based demo. Use your own college event and timetable data.")

st.markdown("""
<div class="hero">
  <div class="kicker">STUDENT LIFE, ORGANIZED</div>
  <h1>CampusSync Lite</h1>
  <p>Discover relevant college events, keep your week organized, and catch timetable clashes before they happen.</p>
</div>
""", unsafe_allow_html=True)

if page == "Overview":
    today = date.today()
    upcoming = events[pd.to_datetime(events["event_date"]).dt.date >= today]
    conflict_count = 0
    for _, row in upcoming.iterrows():
        from logic import detect_event_conflicts
        if detect_event_conflicts(row, timetable):
            conflict_count += 1
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Upcoming events", len(upcoming))
    c2.metric("Schedule blocks", len(timetable))
    c3.metric("Potential clashes", conflict_count)
    c4.metric("Saved events", len(st.session_state.saved_events))
    st.subheader("Your campus at a glance")
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("#### Next events")
        for _, r in upcoming.sort_values("event_date").head(4).iterrows():
            with st.container(border=True):
                st.markdown(f"**{r['title']}**")
                st.caption(f"{pd.to_datetime(r['event_date']).strftime('%a, %d %b')} · {r['start_time']}–{r['end_time']} · {r['venue']}")
                st.markdown(f"<span class='pill'>{r['category']}</span><span class='pill'>{r['department']}</span>", unsafe_allow_html=True)
    with right:
        st.markdown("#### Your saved events")
        if st.session_state.saved_events:
            saved = events[events["event_id"].isin(st.session_state.saved_events)]
            for _, r in saved.iterrows():
                st.write(f"• **{r['title']}** — {r['event_date']} at {r['start_time']}")
        else:
            st.info("No saved events yet. Open Discover Events to explore recommendations.")
        st.markdown("#### Quick actions")
        st.write("Use **Event Manager** to add actual college events.")
        st.write("Use **My Timetable** to replace the sample class schedule.")
    st.warning("Demo data notice: the initial events and timetable are illustrative examples, not verified college records. Replace them before presenting real-world results.")

elif page == "Discover Events":
    st.subheader("Discover events for you")
    st.write("KNN compares your interest profile with event descriptions and ranks the closest matches.")
    top_k = st.slider("How many recommendations?", min_value=3, max_value=10, value=5)
    exclude_conflicts = st.checkbox("Hide events that clash with my timetable", value=False)
    ranked = recommend_events(events, st.session_state.interests, st.session_state.department, top_k=top_k)
    ranked = with_conflict_flags(ranked, timetable)
    if exclude_conflicts:
        ranked = ranked[~ranked["has_conflict"]]
    if ranked.empty:
        st.info("No events match the selected filters. Add events in Event Manager.")
    else:
        for _, r in ranked.iterrows():
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"<div class='event-title'>{r['title']}</div>", unsafe_allow_html=True)
                    st.caption(f"{pd.to_datetime(r['event_date']).strftime('%A, %d %B %Y')} · {r['start_time']}–{r['end_time']} · {r['venue']}")
                    st.write(r["description"])
                    st.markdown(f"<span class='pill'>{r['category']}</span><span class='pill'>{r['department']}</span>", unsafe_allow_html=True)
                    if r["has_conflict"]:
                        st.error("Timetable clash: " + r["conflicts"])
                    else:
                        st.success("No clash detected in the timetable you provided.")
                with col2:
                    st.metric("KNN match", f"{r['match_score']:.0f}%")
                    if r["event_id"] in st.session_state.saved_events:
                        st.caption("✓ Saved")
                    elif st.button("Save event", key=f"save_{r['event_id']}"):
                        st.session_state.saved_events.append(r["event_id"])
                        st.rerun()
    export = with_conflict_flags(recommend_events(events, st.session_state.interests, st.session_state.department, top_k=10), timetable)
    st.download_button(
        "Download recommendation report (CSV)",
        data=export.to_csv(index=False).encode("utf-8"),
        file_name="campussync_recommendations.csv",
        mime="text/csv",
    )

elif page == "My Timetable":
    st.subheader("My weekly timetable")
    st.write("Add your recurring class slots or upload a timetable CSV. Event clashes are detected by overlapping day and time.")
    st.dataframe(timetable, use_container_width=True, hide_index=True)
    with st.form("add_class_form", clear_on_submit=True):
        st.markdown("#### Add a class block")
        a, b, c = st.columns(3)
        day = a.selectbox("Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        course = b.text_input("Course / lecture name", placeholder="e.g. Applied Statistics")
        room = c.text_input("Room (optional)", placeholder="e.g. Room 204")
        d, e = st.columns(2)
        start = d.time_input("Start time", value=time(9, 0))
        end = e.time_input("End time", value=time(10, 0))
        submitted = st.form_submit_button("Add to timetable", type="primary")
        if submitted:
            if end <= start or not course.strip():
                st.error("Enter a course name and an end time later than the start time.")
            else:
                new_row = pd.DataFrame([{"day": day, "start_time": start.strftime("%H:%M"),
                                         "end_time": end.strftime("%H:%M"), "course": course.strip(), "room": room.strip()}])
                st.session_state.timetable = pd.concat([timetable, new_row], ignore_index=True)
                st.success("Class added.")
                st.rerun()
    uploaded = st.file_uploader("Or upload a timetable CSV", type=["csv"], key="timetable_upload")
    if uploaded is not None:
        try:
            new_tt = validate_timetable(pd.read_csv(uploaded))
            if st.button("Replace timetable with uploaded CSV"):
                st.session_state.timetable = new_tt
                st.success("Timetable replaced.")
                st.rerun()
        except Exception as exc:
            st.error(f"Could not read timetable: {exc}")
    if st.button("Clear timetable"):
        st.session_state.timetable = pd.DataFrame(columns=TIMETABLE_COLUMNS)
        st.rerun()
    st.download_button("Download timetable CSV template",
                       data=pd.DataFrame(columns=TIMETABLE_COLUMNS).to_csv(index=False).encode("utf-8"),
                       file_name="campussync_timetable_template.csv", mime="text/csv")

elif page == "Event Manager":
    st.subheader("Event manager")
    st.write("Add real college events manually or upload an event CSV. This prototype keeps changes in the current app session.")
    with st.form("add_event_form", clear_on_submit=True):
        st.markdown("#### Publish a new event")
        title = st.text_input("Event title")
        a, b, c = st.columns(3)
        category = a.selectbox("Category", ["Technical Workshop", "Career", "Competition", "Cultural", "Sports", "Seminar", "Academic", "Innovation", "Creative"])
        department = b.selectbox("Audience / department", ["All Departments", "Data Science", "Computer Science", "Commerce", "Management", "Arts", "Science"])
        event_date = c.date_input("Event date", value=date.today() + timedelta(days=7), min_value=date.today())
        d, e, f = st.columns(3)
        start = d.time_input("Start", value=time(10, 0), key="new_event_start")
        end = e.time_input("End", value=time(12, 0), key="new_event_end")
        venue = f.text_input("Venue", placeholder="e.g. Seminar Hall")
        tags = st.text_input("Tags (comma-separated)", placeholder="python, analytics, workshop")
        description = st.text_area("Description")
        capacity = st.number_input("Capacity", min_value=1, max_value=5000, value=60)
        add = st.form_submit_button("Add event", type="primary")
        if add:
            if not title.strip() or end <= start:
                st.error("Enter an event title and ensure the end time is later than the start time.")
            else:
                event_id = f"EV{int(datetime.now().timestamp())}"
                new_event = pd.DataFrame([{
                    "event_id": event_id, "title": title.strip(), "category": category,
                    "department": department, "event_date": event_date.isoformat(),
                    "start_time": start.strftime("%H:%M"), "end_time": end.strftime("%H:%M"),
                    "venue": venue.strip(), "tags": tags.strip(), "description": description.strip(),
                    "capacity": int(capacity)
                }], columns=EVENT_COLUMNS)
                st.session_state.events = pd.concat([events, new_event], ignore_index=True)
                st.success("Event added to the current session.")
                st.rerun()
    st.markdown("#### Upload events from CSV")
    st.caption("Required fields: " + ", ".join(EVENT_COLUMNS))
    event_file = st.file_uploader("Upload events CSV", type=["csv"], key="events_upload")
    if event_file is not None:
        try:
            new_events = normalize_events(pd.read_csv(event_file))
            st.dataframe(new_events.head(10), use_container_width=True, hide_index=True)
            mode = st.radio("Import method", ["Replace existing events", "Add to existing events"], horizontal=True)
            if st.button("Import event data"):
                combined = new_events if mode == "Replace existing events" else pd.concat([events, new_events], ignore_index=True)
                if combined["event_id"].duplicated().any():
                    st.error("Duplicate event_id values found. Make IDs unique before importing.")
                else:
                    st.session_state.events = combined.reset_index(drop=True)
                    st.success(f"Imported {len(new_events)} events.")
                    st.rerun()
        except Exception as exc:
            st.error(f"Could not import event CSV: {exc}")
    st.dataframe(events, use_container_width=True, hide_index=True)
    st.download_button("Download event CSV template",
                       data=pd.DataFrame(columns=EVENT_COLUMNS).to_csv(index=False).encode("utf-8"),
                       file_name="campussync_event_template.csv", mime="text/csv")

elif page == "About Project":
    st.subheader("About CampusSync Lite")
    st.markdown("""
**CampusSync Lite** is a student-focused campus event discovery and timetable conflict-checking prototype.

- **Machine Learning:** Content-based K-Nearest Neighbors (KNN) ranks events by similarity to a student's interests.
- **Scheduling logic:** Rule-based interval overlap checks identify event/class clashes.
- **Data:** Events and timetable blocks can be entered manually or imported through CSV templates.
- **Output:** Ranked event recommendations, conflict explanations and downloadable CSV reports.

**Important limitations**
- Starter events and the starter timetable are illustrative demo records, not actual college records.
- Match scores are similarity scores, not probabilities of attendance or event quality.
- Event and timetable edits are session-based and are not shared between users or permanently stored.
- The prototype does not send notifications, authenticate users, or generate an optimized timetable.
""")
    st.markdown("#### CSV formats")
    st.code("Event CSV columns:\n" + ", ".join(EVENT_COLUMNS) +
            "\n\nTimetable CSV columns:\n" + ", ".join(TIMETABLE_COLUMNS))
    st.markdown("#### Responsible use")
    st.write("Use only event information approved for publication. Do not upload private student records. Verify event details with the organiser before relying on them.")

st.markdown("<div class='footer'>CampusSync Lite · KNN-powered event discovery · A student project prototype</div>", unsafe_allow_html=True)
