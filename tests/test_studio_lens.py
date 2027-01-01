from datetime import date, timedelta
from unittest import TestCase

from novafit.config import AppSettings
from novafit.models import HealthEntry
from novafit.studio_lens import LABELS, ROOMS, snapshot
from novafit.workouts import WorkoutSession


class StudioLensTests(TestCase):
    def test_nine_rooms_include_valid_links_and_localized_metrics(self):
        self.assertEqual(len(ROOMS), 9)
        values, bands = snapshot([], [], AppSettings(), date.today(), 14)
        for key, (metrics, targets, *titles) in ROOMS.items():
            self.assertEqual(len(titles), 3)
            self.assertNotIn(key, targets.split())
            self.assertTrue(set(targets.split()) <= ROOMS.keys())
            for name in metrics.split():
                self.assertIn(name, values)
                self.assertEqual(len(LABELS[name]), 3)
        self.assertEqual(values["median"], "—")
        self.assertEqual(bands, [(False, False)] * 14)

    def test_windows_preserve_zero_days_and_multiple_workouts(self):
        today = date(2027, 1, 1)
        diary = [
            HealthEntry(today + timedelta(days=i), v, 2.0, note="never show this")
            for i, v in [(-7, 99), (-6, 0), (0, 20), (1, 99)]
        ]
        sessions = [WorkoutSession(today, "walking", 20), WorkoutSession(today, "running", 10)]
        values, bands = snapshot(diary, sessions, AppSettings(), today, 7)
        self.assertEqual(values["median"], "10")
        self.assertEqual(values["minutes"], "30")
        self.assertEqual(values["overlap"], "1")
        self.assertEqual(values["rest"], "5")
        self.assertEqual(values["notes"], "2")
        self.assertNotIn("never show this", str(values))
        self.assertEqual(bands[0], (True, False))
        self.assertEqual(bands[-1], (True, True))
