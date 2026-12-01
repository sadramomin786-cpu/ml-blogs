from __future__ import annotations

from datetime import date, datetime, time
from typing import Iterable

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

EVENT_COLUMNS = [
    "event_id", "title", "category", "department", "event_date",
    "start_time", "end_time", "venue", "tags", "description", "capacity"
]
TIMETABLE_COLUMNS = ["day", "start_time", "end_time", "course", "room"]


def _to_date(value) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return pd.to_datetime(value, errors="raise").date()


def _to_time(value) -> time:
    if isinstance(value, time):
        return value
    return pd.to_datetime(str(value), errors="raise").time()


def normalize_events(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate uploaded event data and normalize dates/times to ISO strings."""
    missing = [c for c in EVENT_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Missing event columns: " + ", ".join(missing))
    clean = frame[EVENT_COLUMNS].copy()
    clean["event_id"] = clean["event_id"].astype(str).str.strip()
    clean["title"] = clean["title"].astype(str).str.strip()
    clean["event_date"] = clean["event_date"].apply(lambda x: _to_date(x).isoformat())
    clean["start_time"] = clean["start_time"].apply(lambda x: _to_time(x).strftime("%H:%M"))
    clean["end_time"] = clean["end_time"].apply(lambda x: _to_time(x).strftime("%H:%M"))
    clean["capacity"] = pd.to_numeric(clean["capacity"], errors="coerce").fillna(0).astype(int)
    for col in ["category", "department", "venue", "tags", "description"]:
        clean[col] = clean[col].fillna("").astype(str)
    invalid = clean.apply(
        lambda r: _to_time(r["end_time"]) <= _to_time(r["start_time"]), axis=1
    )
    if invalid.any():
        raise ValueError("Each event end_time must be later than start_time.")
    if clean["event_id"].duplicated().any():
        raise ValueError("event_id values must be unique.")
    return clean.reset_index(drop=True)


def recommend_events(
    events: pd.DataFrame,
    interests: Iterable[str],
    department: str,
    top_k: int = 5,
) -> pd.DataFrame:
    """
    Content-based KNN recommender. It finds event descriptions nearest to a
    profile query using TF-IDF vectors and cosine distance.
    """
    if events.empty:
        return events.assign(match_score=pd.Series(dtype=float))
    docs = (
        events["title"].fillna("").astype(str) + " " +
        events["category"].fillna("").astype(str) + " " +
        events["department"].fillna("").astype(str) + " " +
        events["tags"].fillna("").astype(str) + " " +
        events["description"].fillna("").astype(str)
    ).tolist()
    query = " ".join([str(x) for x in interests]) + " " + str(department)
    if not query.strip():
        query = "general college event"
    corpus = docs + [query]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(corpus)
    event_matrix = matrix[:-1]
    query_vector = matrix[-1]
    neighbors = NearestNeighbors(
        n_neighbors=min(max(1, int(top_k)), len(events)),
        metric="cosine",
        algorithm="brute",
    )
    neighbors.fit(event_matrix)
    distances, indices = neighbors.kneighbors(query_vector)
    ranked = events.iloc[indices[0]].copy()
    ranked["match_score"] = (1.0 - distances[0]) * 100.0
    return ranked.sort_values("match_score", ascending=False).reset_index(drop=True)


def event_day(event_date_value) -> str:
    return _to_date(event_date_value).strftime("%A")


def detect_event_conflicts(event_row: pd.Series | dict, timetable: pd.DataFrame) -> list[str]:
    """Return human-readable weekly timetable conflicts for one event."""
    if timetable is None or timetable.empty:
        return []
    day = event_day(event_row["event_date"])
    event_start = _to_time(event_row["start_time"])
    event_end = _to_time(event_row["end_time"])
    conflicts = []
    for _, block in timetable.iterrows():
        if str(block["day"]).strip().lower() != day.lower():
            continue
        class_start = _to_time(block["start_time"])
        class_end = _to_time(block["end_time"])
        if max(event_start, class_start) < min(event_end, class_end):
            label = str(block.get("course", "Class"))
            room = str(block.get("room", "")).strip()
            suffix = f" ({room})" if room else ""
            conflicts.append(f"{label}{suffix}: {class_start.strftime('%H:%M')}-{class_end.strftime('%H:%M')}")
    return conflicts


def with_conflict_flags(ranked_events: pd.DataFrame, timetable: pd.DataFrame) -> pd.DataFrame:
    result = ranked_events.copy()
    result["conflicts"] = result.apply(
        lambda row: "; ".join(detect_event_conflicts(row, timetable)), axis=1
    )
    result["has_conflict"] = result["conflicts"].ne("")
    return result


def validate_timetable(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in TIMETABLE_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Missing timetable columns: " + ", ".join(missing))
    clean = frame[TIMETABLE_COLUMNS].copy()
    clean["day"] = clean["day"].astype(str).str.strip()
    clean["start_time"] = clean["start_time"].apply(lambda x: _to_time(x).strftime("%H:%M"))
    clean["end_time"] = clean["end_time"].apply(lambda x: _to_time(x).strftime("%H:%M"))
    clean["course"] = clean["course"].fillna("").astype(str)
    clean["room"] = clean["room"].fillna("").astype(str)
    invalid = clean.apply(lambda r: _to_time(r["end_time"]) <= _to_time(r["start_time"]), axis=1)
    if invalid.any():
        raise ValueError("Each timetable end_time must be later than start_time.")
    return clean.reset_index(drop=True)
