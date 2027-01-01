from unittest import TestCase

from novafit.chapter_strip import ROOMS


class ChapterStripContract(TestCase):
    def test_all_rooms_distinct_art_and_language(self):
        self.assertEqual(
            set(ROOMS),
            {
                "week",
                "analytics",
                "training",
                "add",
                "entries",
                "motivation",
                "recommendations",
                "profiles",
                "tools",
            },
        )
        traces = set()
        for en, es, he, trace in ROOMS.values():
            self.assertTrue(all((en, es, he)))
            self.assertEqual(len(trace), 7)
            self.assertTrue(all(0 <= v <= 20 for v in trace))
            traces.add(trace)
        self.assertEqual(len(traces), 9)
