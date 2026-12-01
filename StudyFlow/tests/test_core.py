import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from model import train_demo_model, predict_duration
from storage import init_db, add_subject, get_subjects, add_topic, get_topics, add_session, get_sessions, complete_session

class StudyFlowCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        init_db(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_demo_linear_regression_trains(self):
        model, metrics, frame = train_demo_model()
        prediction = predict_duration(model, pages=10, difficulty=3, familiarity=3, complexity=3)
        self.assertGreater(prediction, 0)
        self.assertEqual(metrics["total_rows"], 320)
        self.assertTrue((frame["data_origin"] == "SYNTHETIC_DEMO_ONLY").all())

    def test_subject_topic_session_workflow(self):
        add_subject("Applied Statistics", self.db)
        subject = get_subjects(self.db)[0]
        add_topic(subject["id"], "Sampling Distributions", 12, 3, 2, 3, None, self.db)
        topic = get_topics(self.db)[0]
        add_session(topic, (date.today()+timedelta(days=1)).isoformat(), "09:00", 2.3, "Practice examples", self.db)
        session = get_sessions(self.db)[0]
        self.assertEqual(session["status"], "Planned")
        complete_session(session["id"], 2.0, "Completed exercises", self.db)
        completed = get_sessions(self.db)[0]
        self.assertEqual(completed["status"], "Completed")
        self.assertAlmostEqual(completed["actual_hours"], 2.0)

if __name__ == "__main__":
    unittest.main()
