"""Regression checks for profile-local, gap-aware desktop analytics."""

from datetime import date, timedelta
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from novafit.config import AppSettings
from novafit.daily_view import DayChart, daily_series, day_values, displayed_index, gauge_image, ink
from novafit.dashboard_panel import DashboardPanel
from novafit.i18n import TRANSLATIONS, tr
from novafit.models import HealthEntry
from novafit.themes import THEMES, contrast_ratio


class DailyViewTests(TestCase):
    def test_missing_days_differ_from_recorded_zero_and_future_entries(self) -> None:
        today = date(2026, 6, 12)
        rows = daily_series(
            [
                HealthEntry.build(today + timedelta(days=1), 1000, 1),
                HealthEntry.build(today - timedelta(days=1), 0, 0),
            ],
            7,
            today,
        )
        self.assertEqual(day_values(rows[-1]), ("—", "—"))
        self.assertEqual(day_values(rows[-2]), ("0", "0.00 L"))
        self.assertEqual(sum(row["tracked"] for row in rows), 1)

    def test_screen_to_calendar_round_trip_in_both_directions(self) -> None:
        for rtl in (False, True):
            for count in (7, 14, 30, 60, 90, 180, 365):
                self.assertEqual(displayed_index(count - 1, count, rtl), 0 if rtl else count - 1)
                for day in range(count):
                    slot = displayed_index(day, count, rtl)
                    self.assertEqual(displayed_index(slot, count, rtl), day)

    def test_keyboard_follows_visual_direction_and_stays_in_bounds(self) -> None:
        chart = object.__new__(DayChart)
        chart._cursor = Mock()
        chart.rows = [{} for _ in range(7)]
        chart.has_values = True
        for rtl in (True, False):
            chart.rtl = rtl
            chart.selected = 0
            for key, index in (
                ("End", 6),
                ("Right" if rtl else "Left", 5),
                ("Home", 0),
                ("Right" if rtl else "Left", 0),
            ):
                self.assertEqual(chart._key(SimpleNamespace(keysym=key)), "break")
                self.assertEqual(chart.selected, index)

    def test_range_metrics_use_only_logged_days_and_active_goals(self) -> None:
        panel = object.__new__(DashboardPanel)
        panel._palette_provider = Mock(return_value=THEMES["aurora"].ui)
        panel._select_content = Mock()
        panel.settings = AppSettings(step_goal=500, water_goal_l=1.5)
        panel.today = Mock()
        panel.day_chart = Mock()
        panel.language = "en"
        panel.view_var = Mock()
        panel._daily_label = tr("en", "daily_rhythm")
        panel.view_var.get.return_value = panel._daily_label
        panel.range_var = Mock()
        panel.range_var.get.return_value = "7"
        panel.range_metrics = {
            key: Mock() for key in ("tracked", "average_steps", "average_water", "combined_goals")
        }
        today = date.today()
        panel._entries = [
            HealthEntry.build(today, 500, 1.5),
            HealthEntry.build(today - timedelta(days=1), 0, 0),
            HealthEntry.build(today - timedelta(days=7), 9000, 2),
        ]
        panel.refresh_chart()
        for key, value in (
            ("tracked", "2 / 7"),
            ("average_steps", "250"),
            ("average_water", "0.75 L"),
            ("combined_goals", tr("en", "single_day")),
        ):
            panel.range_metrics[key].set.assert_called_with(value)
        panel._entries = []
        panel.refresh_chart()
        panel.range_metrics["average_steps"].set.assert_called_with("—")
        panel.range_metrics["tracked"].set.assert_called_with("0 / 7")

    def test_small_chart_text_contrast_for_every_theme(self) -> None:
        for theme in THEMES.values():
            for bg in ("panel", "panel_alt"):
                for key in ("accent", "blue", "muted"):
                    self.assertGreaterEqual(contrast_ratio(ink(theme.ui, key, bg), theme.ui[bg]), 4.5)

    def test_gauges_cap_geometry_and_keep_unlogged_track_empty(self) -> None:
        def pixels(ratio: float | None) -> bytes:
            return gauge_image(ratio, "#333333", "#ffffff").tobytes()

        self.assertEqual(pixels(None), pixels(0))
        self.assertNotEqual(pixels(0), pixels(1))
        self.assertEqual(pixels(1), pixels(1.5))

    def test_daily_explorer_has_explicit_translations_and_a_report_for_export(self) -> None:
        for lang in ("en", "es", "he"):
            panel = object.__new__(DashboardPanel)
            panel.language = lang
            panel.settings = AppSettings(language=lang)
            panel._daily_label = tr(lang, "daily_rhythm")
            panel.view_var = Mock()
            panel.view_var.get.return_value = panel._default_view()
            self.assertEqual(panel._selected_view_id(), "command_center")
            for key in (
                "daily_rhythm",
                "edit_today",
                "add_today",
                "empty_range",
                "empty_chart",
                "chart_instruction",
                "history_title",
                "all_metrics",
                "back_chart",
            ):
                self.assertIn(key, TRANSLATIONS[lang])
