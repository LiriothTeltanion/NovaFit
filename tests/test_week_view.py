"""Regression tests for the week view. No display, user profile or network required."""

from datetime import date, timedelta
from unittest import TestCase
from unittest.mock import Mock

from novafit.daily_view import daily_series
from novafit.gui import NovaFitApp
from novafit.horizon import surface
from novafit.models import HealthEntry
from novafit.week_view import week_stats, week_values, window_end


class WeekViewTests(TestCase):
    def test_zero_counts_but_missing_days_do_not(self) -> None:
        today = date(2026, 2, 1)
        rows = daily_series(
            [HealthEntry.build(today, 0, 0), HealthEntry.build(today - timedelta(days=2), 100, 2)],
            7,
            today,
        )
        self.assertEqual(week_values(rows, "steps")[-3:], [100, None, 0])
        self.assertEqual(week_stats(week_values(rows, "steps")), (2, 100, 50))
        self.assertEqual(week_stats(week_values(rows, "water_l")), (2, 2, 1))

    def test_empty_profile_has_no_average_or_total(self) -> None:
        self.assertEqual(week_stats([None] * 7), (0, None, None))

    def test_week_navigation_across_year_and_leap_day(self) -> None:
        self.assertEqual(window_end(date(2026, 1, 4), 1), date(2025, 12, 28))
        self.assertEqual(window_end(date(2024, 3, 7), 1), date(2024, 2, 29))
        self.assertEqual(window_end(date(2026, 2, 1), -1), date(2026, 2, 1))

    def test_window_excludes_future_and_older_days(self) -> None:
        end = date(2026, 5, 1)
        entries = [HealthEntry.build(end + timedelta(days=d), 100, 1) for d in (-7, -6, 1)]
        self.assertEqual(week_values(daily_series(entries, 7, end), "steps"), [100] + [None] * 6)

    def test_missing_day_stages_only_the_selected_date(self) -> None:
        app = Mock()
        app._saved_form = app._entry_fields.return_value
        app.database.get.return_value = None
        NovaFitApp._open_week_day(app, date(2026, 1, 6))
        app._clear_entry_form.assert_called_once()
        app.entry_date_var.set.assert_called_once_with("2026-01-06")
        app._select_page.assert_called_once_with("add")
        app.database.upsert.assert_not_called()

    def test_existing_day_restores_the_full_record(self) -> None:
        app = Mock()
        app._saved_form = app._entry_fields.return_value
        entry = HealthEntry.build("2026-12-01", 0, 0)
        app.database.get.return_value = entry
        NovaFitApp._open_week_day(app, entry.entry_date)
        app.database.get.assert_called_once_with("2026-12-01")
        app._open_entry.assert_called_once_with(entry)

    def test_open_day_resumes_draft_without_loading_another_record(self) -> None:
        app = Mock()
        app._saved_form = ("saved",)
        app._entry_fields.return_value = ("draft",)
        NovaFitApp._open_week_day(app, date(2026, 2, 1))
        app._select_page.assert_called_once_with("add")
        app._clear_entry_form.assert_not_called()
        app.database.get.assert_not_called()

    def test_solid_surface_and_rtl_mirror(self) -> None:
        regular = surface(800, 560, False, "#123456", True)
        mirrored = surface(800, 560, True, "#123456", True)
        self.assertEqual(regular.getpixel((600, 400)), (18, 52, 86))
        self.assertEqual(mirrored.getpixel((100, 80)), regular.getpixel((699, 80)))
        self.assertNotEqual(regular.getpixel((100, 80)), mirrored.getpixel((100, 80)))
