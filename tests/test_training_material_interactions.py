"""Adaptive training layout and draft-only duration shortcuts."""

import unittest
from types import SimpleNamespace

from novafit.training_panel import DURATION_SHORTCUTS, TrainingPanel, training_layout


class TrainingPanelInteractionTests(unittest.TestCase):
    def test_duration_choices_change_only_the_draft(self):
        draft = []
        panel = SimpleNamespace(minutes_var=SimpleNamespace(set=draft.append))
        for minutes in DURATION_SHORTCUTS:
            TrainingPanel._set_duration(panel, minutes)
        TrainingPanel._set_duration(panel, -1)
        self.assertEqual(draft, [str(minutes) for minutes in DURATION_SHORTCUTS])

    def test_layout_reserves_space_for_sidebar_and_narrow_windows(self):
        self.assertEqual(training_layout(620), "stack")
        self.assertEqual(training_layout(829), "stack")
        self.assertEqual(training_layout(920), "columns")


if __name__ == "__main__":
    unittest.main()
