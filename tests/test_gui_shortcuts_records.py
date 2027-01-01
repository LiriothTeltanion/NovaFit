"""Alt/F2 shortcuts, the Add form save path and the Records tree, headless."""

import unittest
from datetime import date
from types import SimpleNamespace

from novafit.gui import NovaFitApp
from novafit.i18n import tr
from novafit.models import HealthEntry

ROOMS = ("week", "analytics", "training", "add", "entries", "motivation", "recommendations", "profiles", "tools")


class _Var:
    def __init__(self, value: str = "") -> None:
        self.value = value

    def get(self) -> str:
        return self.value

    def set(self, value: str) -> None:
        self.value = value


def _app(**overrides):
    app = SimpleNamespace(language="en", **overrides)
    app.t = lambda key, **values: tr("en", key, **values)
    app._mood_options = lambda: NovaFitApp._mood_options(app)
    app._canonical_mood = lambda value: NovaFitApp._canonical_mood(app, value)
    app._localized_mood = lambda value: NovaFitApp._localized_mood(app, value)
    app._entry_fields = lambda: NovaFitApp._entry_fields(app)
    return app


class ShortcutBindingTests(unittest.TestCase):
    def test_alt_number_opens_each_room_in_order_and_f2_opens_lens(self):
        bindings: dict[str, object] = {}
        opened: list[str] = []
        calls: list[str] = []
        app = _app(
            _stage_names={room: room.title() for room in ROOMS},
            bind=lambda sequence, callback: bindings.__setitem__(sequence, callback),
            _select_page=opened.append,
            _show_lens=lambda: calls.append("lens"),
            _show_about=lambda: calls.append("about"),
            _save_entry=lambda: calls.append("save"),
            refresh_all=lambda: calls.append("refresh"),
            _export_json_dialog=lambda: calls.append("export"),
            _export_complete_backup_dialog=lambda: calls.append("backup"),
            _toggle_theme=lambda: calls.append("theme"),
            _on_close=lambda: calls.append("close"),
        )
        NovaFitApp._bind_shortcuts(app)
        for number in range(1, 10):
            self.assertIn(f"<Alt-Key-{number}>", bindings)
            bindings[f"<Alt-Key-{number}>"](None)
        self.assertEqual(opened, list(ROOMS))
        bindings["<F2>"](None)
        bindings["<F1>"](None)
        bindings["<Control-s>"](None)
        self.assertEqual(calls, ["lens", "about", "save"])


class AddFormTests(unittest.TestCase):
    def _form_app(self, **values):
        saved: list[HealthEntry] = []
        status: list[str] = []
        app = _app(
            entry_date_var=_Var(values.get("date", "2027-01-01")),
            steps_var=_Var(values.get("steps", "8500")),
            water_var=_Var(values.get("water", "2.25")),
            calories_var=_Var(values.get("calories", "")),
            mood_var=_Var(values.get("mood", "Focused")),
            note_var=_Var(values.get("note", "synthetic")),
            database=SimpleNamespace(upsert=saved.append),
            active_profile=SimpleNamespace(display_name="Synthetic"),
            _set_status=status.append,
            refresh_all=lambda: status.append("refreshed"),
            _show_error=lambda title, exc: status.append(f"error:{title}:{exc}"),
        )
        return app, saved, status

    def test_save_entry_upserts_validated_record_and_refreshes(self):
        app, saved, status = self._form_app()
        NovaFitApp._save_entry(app)
        self.assertEqual(len(saved), 1)
        entry = saved[0]
        self.assertEqual(entry.entry_date, date(2027, 1, 1))
        self.assertEqual(entry.steps, 8500)
        self.assertEqual(entry.water_l, 2.25)
        self.assertIsNone(entry.calories)
        self.assertEqual(entry.mood, "Focused")
        self.assertEqual(app._saved_form, app._entry_fields())
        self.assertIn("refreshed", status)
        self.assertFalse(any(item.startswith("error:") for item in status))

    def test_save_entry_reports_invalid_input_without_writing(self):
        app, saved, status = self._form_app(steps="not-a-number")
        NovaFitApp._save_entry(app)
        self.assertEqual(saved, [])
        self.assertTrue(any(item.startswith("error:") for item in status))
        self.assertNotIn("refreshed", status)


class _FakeTree:
    def __init__(self, selection=(), values=None) -> None:
        self.rows: list[tuple] = []
        self.deleted: list[tuple] = []
        self._selection = selection
        self._values = values or {}

    def get_children(self):
        return tuple(f"row{index}" for index in range(len(self.rows)))

    def delete(self, *items) -> None:
        self.deleted.append(items)
        self.rows.clear()

    def insert(self, parent, index, values) -> None:
        self.rows.append(values)

    def selection(self):
        return self._selection

    def item(self, row, option):
        assert option == "values"
        return self._values[row]


class RecordsTreeTests(unittest.TestCase):
    def test_populate_tree_formats_rows_and_clears_previous(self):
        tree = _FakeTree()
        tree.rows.append(("stale",))
        app = _app(entries_tree=tree)
        entries = [
            HealthEntry(date(2027, 1, 1), 8500, 2.25, None, "Focused", "synthetic"),
            HealthEntry(date(2026, 12, 31), 0, 0.0, 1800, None, None),
        ]
        NovaFitApp._populate_tree(app, entries)
        self.assertEqual(tree.deleted, [("row0",)])
        self.assertEqual(tree.rows[0][0], "2027-01-01")
        self.assertEqual(tree.rows[0][1], "8,500")
        self.assertEqual(tree.rows[0][2], "2.25")
        self.assertEqual(tree.rows[0][3], "")
        self.assertEqual(tree.rows[1][1], "0")
        self.assertEqual(tree.rows[1][3], "1,800")
        self.assertEqual(tree.rows[1][5], "")

    def test_double_click_loads_selected_record_into_form(self):
        entry = HealthEntry(date(2027, 1, 1), 8500, 2.25)
        tree = _FakeTree(selection=("row0",), values={"row0": ("2027-01-01",)})
        opened: list[HealthEntry] = []
        app = _app(
            entries_tree=tree,
            database=SimpleNamespace(get=lambda day: entry if day == "2027-01-01" else None),
            _open_entry=opened.append,
            _set_status=lambda message: None,
        )
        app._selected_date = lambda: NovaFitApp._selected_date(app)
        NovaFitApp._load_selected_into_form(app)
        self.assertEqual(opened, [entry])

    def test_load_without_selection_asks_for_a_record(self):
        status: list[str] = []
        app = _app(entries_tree=_FakeTree(), _set_status=status.append)
        app._selected_date = lambda: NovaFitApp._selected_date(app)
        NovaFitApp._load_selected_into_form(app)
        self.assertEqual(status, [tr("en", "select_record")])


if __name__ == "__main__":
    unittest.main()
