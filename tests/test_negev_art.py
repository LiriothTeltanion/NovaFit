"""Negev panorama sizing, determinism and the retained coastal fallback."""

import hashlib
import unittest

from PIL import Image, ImageOps

from novafit.horizon import coastal_horizon, horizon
from novafit.negev_art import MASTER_HEIGHT, MASTER_WIDTH, negev_panorama


def _digest(image) -> str:
    return hashlib.sha256(image.tobytes()).hexdigest()


class NegevPanoramaTests(unittest.TestCase):
    def test_default_render_is_the_master_canvas(self):
        image = negev_panorama()
        self.assertEqual(image.size, (MASTER_WIDTH, MASTER_HEIGHT))
        self.assertEqual(image.mode, "RGB")

    def test_requested_dimensions_are_honoured_exactly(self):
        for size in ((900, 540), (1280, 720), (640, 640), (390, 844), (1600, 400)):
            with self.subTest(size=size):
                self.assertEqual(negev_panorama(*size).size, size)

    def test_other_ratios_are_cover_cropped_not_stretched(self):
        # A square request must equal a cover fit of the master around the
        # sun/track focal point; a plain resize would squash the sun disk.
        master = negev_panorama()
        expected = ImageOps.fit(
            master, (900, 900), Image.Resampling.LANCZOS, centering=(0.66, 0.5)
        )
        self.assertEqual(_digest(negev_panorama(900, 900)), _digest(expected))
        stretched = master.resize((900, 900))
        self.assertNotEqual(_digest(negev_panorama(900, 900)), _digest(stretched))

    def test_render_is_deterministic(self):
        self.assertEqual(_digest(negev_panorama(720, 432)), _digest(negev_panorama(720, 432)))

    def test_invalid_dimensions_are_rejected(self):
        for size in ((0, 100), (100, 0), (-5, 100), (100.5, 100), (True, 100)):
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    negev_panorama(*size)

    def test_coastal_fallback_is_retained_and_distinct(self):
        coastal = coastal_horizon()
        self.assertEqual(coastal.size, (MASTER_WIDTH, MASTER_HEIGHT))
        self.assertIs(horizon("coastal"), coastal)
        self.assertNotEqual(_digest(coastal), _digest(negev_panorama()))


if __name__ == "__main__":
    unittest.main()


class ReducedMotionCssTests(unittest.TestCase):
    """The web hover lift must have a static reduced-motion alternative."""

    def test_scenic_css_removes_hover_displacement_but_keeps_rtl_mirror(self):
        from pathlib import Path

        css = (Path(__file__).resolve().parent.parent / "web" / "src" / "scenic.css").read_text(
            encoding="utf-8"
        )
        block = css[css.index("@media (prefers-reduced-motion:reduce)") :]
        self.assertIn("transform:none", block)
        self.assertIn("transition:none", block)
        # The RTL landscape mirror is layout, not motion, and stays in place.
        self.assertIn('[dir="rtl"] .vista::after', css)
        self.assertIn("transform:scaleX(-1)", css)
