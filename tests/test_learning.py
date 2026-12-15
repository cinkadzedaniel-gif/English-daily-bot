import unittest
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
import database
from services.learning import (CONTENT, daily_minutes, is_correct, leitner_transition,
                               local_day, percent, streak, due_exercises, choose)
from scripts.validate_content import load_content

class LearningTests(unittest.TestCase):
    def test_fill_blank_ignores_case_and_extra_spaces(self):
        exercise=next(x for x in CONTENT if x["type"]=="fill_blank")
        self.assertTrue(is_correct(exercise,"  "+exercise["answer"].upper()+"  "))

    def test_build_sentence_normalizes_spaces_and_case(self):
        exercise=next(x for x in CONTENT if x["type"]=="build_sentence")
        self.assertTrue(is_correct(exercise,exercise["answer"].upper().replace(" ","  ")))

    def test_leitner_transitions(self):
        self.assertEqual(leitner_transition(2,True),(3,3))
        self.assertEqual(leitner_transition(5,True),(5,14))
        self.assertEqual(leitner_transition(4,False),(1,0))

    def test_percentage_streak_and_minutes(self):
        self.assertEqual(percent(3,4),75)
        self.assertEqual(percent(0,0),0)
        self.assertEqual(streak({date(2026,12,14),date(2026,12,13)},date(2026,12,15)),2)
        self.assertEqual(daily_minutes(479),7)

    def test_timezone_day_boundary(self):
        moment=datetime(2026,12,14,22,30,tzinfo=timezone.utc)
        self.assertEqual(local_day(moment,"Europe/Kyiv"),date(2026,12,15))

    def test_due_selection_uses_current_time(self):
        now=datetime(2026,12,15,tzinfo=timezone.utc)
        rows=[("old","2026-12-14T00:00:00+00:00"),("future","2026-12-16T00:00:00+00:00")]
        self.assertEqual(due_exercises(rows,now),["old"])

    def test_attempts_are_isolated_by_user(self):
        previous=database.DB_PATH
        with tempfile.TemporaryDirectory() as tmp:
            database.DB_PATH=Path(tmp)/"test.db"
            database.init_db()
            database.save_profile(11,"One","study","A1",10)
            database.save_profile(22,"Two","work","A2",15)
            first=database.create_session(11,"learning")
            second=database.create_session(22,"learning")
            database.record_attempt(11,"A1-greetings-01-mc",first,True)
            database.record_attempt(22,"A2-family-02-mc",second,False)
            with database.connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts WHERE user_id=11").fetchone()[0],1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts WHERE user_id=22").fetchone()[0],1)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM review_items WHERE user_id=11").fetchone()[0],0)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM review_items WHERE user_id=22").fetchone()[0],1)
        database.DB_PATH=previous

    def test_content_validates_and_covers_required_types_and_topics(self):
        exercises=load_content()
        self.assertEqual(len(exercises),400)
        for level in ("A1","A2"):
            group=[x for x in exercises if x["level"]==level and x.get("active",True)]
            self.assertEqual(len({x["topic"] for x in group}),10)
            self.assertTrue(all(sum(x["topic"] == topic for x in group) == 10 for topic in {x["topic"] for x in group}))
            self.assertEqual({x["type"] for x in group},{"multiple_choice","translate_choice","fill_blank","build_sentence"})
            for topic in {x["topic"] for x in group}:
                topic_rows=[x for x in group if x["topic"]==topic]
                self.assertEqual(len({x["prompt"] for x in topic_rows}),10)
                self.assertGreaterEqual(len({x["answer"] for x in topic_rows}),8)
                expected={"multiple_choice":3,"translate_choice":3,"fill_blank":2,"build_sentence":2}
                self.assertEqual({kind:sum(x["type"]==kind for x in topic_rows) for kind in expected},expected)
            active_fill=[x for x in group if x["type"]=="fill_blank"]
            self.assertTrue(all(x["answer"].casefold() not in x["prompt"].casefold() for x in active_fill))

    def test_new_topic_sessions_exclude_archived_repetitions(self):
        items=choose("A1",10,"family")
        self.assertEqual(len(items),10)
        self.assertEqual(len({item["prompt"] for item in items}),10)
        self.assertTrue(all(item["active"] for item in items))

    def test_a1_explanations_have_rules_and_visual_cards(self):
        a1=[x for x in CONTENT if x["level"]=="A1" and x.get("active",True)]
        self.assertTrue(all("Приклад:" in x["explanation_uk"] for x in a1))
        self.assertTrue(all((Path(__file__).resolve().parents[1]/x["visual"]).is_file() for x in a1))

if __name__=="__main__": unittest.main()
