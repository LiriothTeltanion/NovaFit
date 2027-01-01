"""Direct contracts for the stage rail drawing and the material icon set."""

import unittest
from types import SimpleNamespace

from novafit.icon_factory import ICON_NAMES, IconFactory
from novafit.material_icons import render_material_icon
from novafit.stage_rail import StageRail
from novafit.themes import get_theme

PALETTE = get_theme("midnight").ui
COLORS = {"panel": "#0b1e33", "border": "#274b66", "accent": "#37e0c8", "accent_alt": "#7cc7ff", "text": "#eaf6ff"}


class _FakeCanvas:
    """Record canvas calls so StageRail._draw runs without a display."""

    def __init__(self, width: int, rtl: bool, index: int = 2) -> None:
        self._width = width
        self.rtl = rtl
        self.caption = "Training"
        self.index = index
        self.colors = COLORS
        self.face = SimpleNamespace(measure=lambda text: len(text) * 8)
        self.lines: list[tuple] = []
        self.texts: list[tuple] = []
        self.ovals: list[tuple] = []
        self.deleted: list[str] = []

    def winfo_width(self) -> int:
        return self._width

    def delete(self, tag: str) -> None:
        self.deleted.append(tag)

    def create_line(self, *coords, **options) -> None:
        self.lines.append((coords, options))

    def create_text(self, *coords, **options) -> None:
        self.texts.append((coords, options))

    def create_oval(self, *coords, **options) -> None:
        self.ovals.append((coords, options))


class StageRailTests(unittest.TestCase):
    def test_nine_ticks_with_one_active_and_alt_hint(self):
        canvas = _FakeCanvas(720, rtl=False, index=2)
        StageRail._draw(canvas)
        self.assertEqual(canvas.deleted, ["rail"])
        ticks = [line for line in canvas.lines if line[0][1] == 40]
        self.assertEqual(len(ticks), 9)
        widths = [options["width"] for _coords, options in ticks]
        self.assertEqual(widths.count(4), 1)
        self.assertEqual(widths[2], 4)
        labels = [options["text"] for _coords, options in canvas.texts]
        self.assertIn("Training", labels)
        self.assertIn("Alt + 3", labels)

    def test_rtl_mirrors_positions_and_anchors(self):
        ltr = _FakeCanvas(720, rtl=False, index=0)
        rtl = _FakeCanvas(720, rtl=True, index=0)
        StageRail._draw(ltr)
        StageRail._draw(rtl)
        ltr_caption = next(item for item in ltr.texts if item[1]["text"] == "Training")
        rtl_caption = next(item for item in rtl.texts if item[1]["text"] == "Training")
        self.assertEqual(ltr_caption[1]["anchor"], "w")
        self.assertEqual(rtl_caption[1]["anchor"], "e")
        self.assertEqual(ltr_caption[0][0] + rtl_caption[0][0], 720)

    def test_narrow_or_uncoloured_rail_draws_nothing(self):
        narrow = _FakeCanvas(120, rtl=False)
        StageRail._draw(narrow)
        self.assertEqual(narrow.lines, [])
        self.assertEqual(narrow.texts, [])
        blank = _FakeCanvas(720, rtl=False)
        blank.colors = {}
        StageRail._draw(blank)
        self.assertEqual(blank.lines, [])


class MaterialIconTests(unittest.TestCase):
    def test_every_icon_name_renders_at_requested_size_and_state(self):
        for name in ICON_NAMES:
            for state in ("default", "active", "muted"):
                with self.subTest(name=name, state=state):
                    image = render_material_icon(name, PALETTE, 32, state)
                    self.assertEqual(image.size, (32, 32))
                    self.assertEqual(image.mode, "RGBA")
                    self.assertGreater(image.getchannel("A").getextrema()[1], 0)

    def test_icons_are_visually_distinct(self):
        digests = {render_material_icon(name, PALETTE, 48, "default").tobytes() for name in ICON_NAMES}
        self.assertEqual(len(digests), len(ICON_NAMES))

    def test_unknown_material_icon_falls_back_to_classic_art(self):
        image = IconFactory.render("journal", {**PALETTE, "icon_style": "material"}, 32)
        self.assertEqual(image.size, (32, 32))
        classic = IconFactory.render("week", {**PALETTE, "icon_style": "classic"}, 32)
        self.assertEqual(classic.size, (32, 32))
        self.assertNotEqual(classic.tobytes(), render_material_icon("week", PALETTE, 32, "default").tobytes())


if __name__ == "__main__":
    unittest.main()
