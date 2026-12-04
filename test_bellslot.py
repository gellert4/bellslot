import itertools
import json
import unittest
from pathlib import Path

from bellslot import solve


class TimetableTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("school.json").read_text())

    def test_schedule_satisfies_each_constraint(self):
        schedule, _ = solve(self.data)
        self.assertEqual(len(schedule), len(self.data["lessons"]))
        lessons = {row["id"]: row for row in self.data["lessons"]}
        for key, (slot, room) in schedule.items():
            row, spec = lessons[key], self.data["rooms"][room]
            self.assertIn(slot, row["available"])
            self.assertLessEqual(row["size"], spec["capacity"])
            self.assertTrue(set(row["needs"]).issubset(spec["equipment"]))
        for a, b in itertools.combinations(schedule, 2):
            if schedule[a][0] == schedule[b][0]:
                self.assertNotEqual(schedule[a][1], schedule[b][1])
                for field in ("teacher", "cohort"):
                    self.assertNotEqual(lessons[a][field], lessons[b][field])

    def test_conflict_for_single_lab(self):
        self.data["lessons"][0]["available"] = ["Mon 08:00"]
        self.assertIsNone(solve(self.data)[0])

    def test_backtracks_past_first_available_slot(self):
        self.data["rooms"] = {"Lab": {"capacity":30, "equipment":[]}}
        slots = self.data["slots"]
        self.data["lessons"] = [
            dict(id=key, teacher=key, cohort=key, size=1, needs=[], available=available)
            for key, available in [("A", slots[:2]), ("B", slots[::2]), ("C", slots[::2])]
        ]
        schedule, visits = solve(self.data)
        self.assertEqual(schedule["A"][0], slots[1])
        self.assertGreater(visits, 4)
