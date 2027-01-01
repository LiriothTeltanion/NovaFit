"""
Module: icon factory
Purpose: Draw crisp, original theme-aware vector icons for Tkinter without a
    platform-specific icon font or unreliable emoji rendering.
Author: Kevin "Lirioth" Cusnir
Date: 2026-07-16 | TZ: Asia/Jerusalem
Notes: Pillow only; navigation and metric icons remain paired with readable labels.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from .themes import blend_hex, hex_to_rgb

ICON_NAMES: tuple[str, ...] = (
    "app",
    "week",
    "dashboard",
    "motivation",
    "recommendations",
    "add",
    "training",
    "records",
    "profiles",
    "tools",
    "language",
    "theme",
    "steps",
    "water",
    "goal",
    "trend",
    "streak",
    "calendar",
    "refresh",
    "export",
    "edit",
    "journal",
)

_ALIASES = {
    "analytics": "dashboard",
    "coach": "recommendations",
    "entry": "add",
    "history": "records",
    "profile": "profiles",
    "user": "profiles",
    "settings": "tools",
    "workout": "training",
    "workouts": "training",
    "hydration": "water",
    "water_l": "water",
    "stride": "steps",
    "target": "goal",
    "summary": "journal",
}


class IconFactory:
    """Create and cache antialiased, editorial vector icons with Pillow."""

    def __init__(self, root: Any) -> None:
        self.root = root
        self._cache: dict[tuple[str, tuple[str, ...], int, str], Any] = {}

    def get(
        self,
        name: str,
        palette: Mapping[str, str],
        size: int = 30,
        *,
        state: str = "default",
    ) -> Any:
        """Return one retained ``ImageTk.PhotoImage``.

        Args:
            name: Stable icon name or documented alias.
            palette: Active UI palette.
            size: Square image size in pixels, from 16 to 96.
            state: ``default``, ``active``, or ``muted``.

        Raises:
            ImportError: If Pillow is unavailable.
            ValueError: If the size, name, or state is unsupported.
        """
        canonical_name = self._validate(name, size, state)
        # Views also use derived palettes between full theme changes. Include
        # every color read by render(), with the same optional-color defaults.
        colors = (
            palette["accent"],
            palette["accent_alt"],
            palette.get("blue", palette["accent"]),
            palette["panel_alt"],
            palette["border"],
            palette["muted"],
            palette.get("panel", palette["panel_alt"]),
            palette.get("text", palette["accent"]),
            palette.get("warning", palette["accent"]),
            palette.get("icon_style", "material"),
        )
        key = (canonical_name, colors, size, state)
        if key in self._cache:
            return self._cache[key]

        from PIL import ImageTk

        image = self.render(canonical_name, palette, size, state=state)
        photo = ImageTk.PhotoImage(image=image, master=self.root)
        self._cache[key] = photo
        return photo

    @classmethod
    def render(
        cls,
        name: str,
        palette: Mapping[str, str],
        size: int = 30,
        *,
        state: str = "default",
    ) -> Any:
        """Return a headless-testable Pillow image for one icon."""
        canonical_name = cls._validate(name, size, state)
        # The original line art remains an explicit compatible fallback for
        # high-contrast/custom palettes and any future unknown material icon.
        if palette.get("icon_style") == "classic":
            return cls.render_classic(canonical_name, palette, size, state=state)
        from .material_icons import render_material_icon

        try:
            return render_material_icon(canonical_name, palette, size, state)
        except (ValueError, KeyError):
            return cls.render_classic(canonical_name, palette, size, state=state)

    @classmethod
    def render_classic(
        cls, name: str, palette: Mapping[str, str], size: int = 30, *, state: str = "default"
    ) -> Any:
        """Retain the earlier theme-aware symbol artwork without modification."""
        canonical_name = cls._validate(name, size, state)
        from PIL import Image, ImageDraw

        scale = 4
        canvas_size = size * scale
        image = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")

        accent_base = palette["accent"]
        secondary_base = palette["accent_alt"]
        blue_base = palette.get("blue", accent_base)
        muted_base = palette["muted"]
        text_base = palette.get("text", accent_base)

        if state == "active":
            primary = accent_base
            secondary = secondary_base
        elif state == "muted":
            primary = muted_base
            secondary = blend_hex(muted_base, palette["border"], 0.25)
        else:
            primary = blend_hex(muted_base, text_base, 0.35)
            secondary = accent_base

        if canonical_name == "water" and state != "muted":
            primary = blue_base
            secondary = accent_base
        elif canonical_name == "streak" and state != "muted":
            primary = secondary_base
            secondary = palette.get("warning", accent_base)

        # Keep standard icons open and lightweight; use a luminous frosted badge
        # for the brand mark and active navigation states.
        if canonical_name == "app":
            pad = max(2, round(size * 0.06)) * scale
            radius = max(7, round(size * 0.28)) * scale
            bg_rgb = hex_to_rgb(blend_hex(palette["panel"], palette["panel_alt"], 0.6))
            border_rgb = hex_to_rgb(blend_hex(palette["border"], accent_base, 0.45))
            draw.rounded_rectangle(
                (pad, pad, canvas_size - pad - 1, canvas_size - pad - 1),
                radius=radius,
                fill=(*bg_rgb, 245),
                outline=(*border_rgb, 230),
                width=max(scale, round(size * 0.045) * scale),
            )
            # Subtle warm coastal sunrise glow inside the upper crest of the mark.
            sun_rgb = hex_to_rgb(secondary_base)
            draw.ellipse(
                (
                    canvas_size * 0.26,
                    canvas_size * 0.16,
                    canvas_size * 0.74,
                    canvas_size * 0.60,
                ),
                fill=(*sun_rgb, 48),
            )
        elif state == "active":
            pad = max(1, round(size * 0.05)) * scale
            radius = max(6, round(size * 0.26)) * scale
            fill_rgb = hex_to_rgb(blend_hex(palette["panel_alt"], accent_base, 0.14))
            edge_rgb = hex_to_rgb(blend_hex(palette["border"], accent_base, 0.50))
            draw.rounded_rectangle(
                (pad, pad, canvas_size - pad - 1, canvas_size - pad - 1),
                radius=radius,
                fill=(*fill_rgb, 210),
                outline=(*edge_rgb, 140),
                width=scale,
            )

        cls._draw_symbol(draw, canonical_name, canvas_size, primary, secondary, scale)
        return image.resize((size, size), Image.Resampling.LANCZOS)

    def clear(self) -> None:
        """Release cached PhotoImage references after a major theme reset."""
        self._cache.clear()

    @staticmethod
    def _validate(name: str, size: int, state: str) -> str:
        if not 16 <= size <= 96:
            raise ValueError("Icon size must be between 16 and 96 pixels.")
        if state not in {"default", "active", "muted"}:
            raise ValueError("Icon state must be default, active, or muted.")
        canonical_name = _ALIASES.get(name.strip().lower(), name.strip().lower())
        if canonical_name not in ICON_NAMES:
            choices = ", ".join(ICON_NAMES)
            raise ValueError(f"Unsupported icon: {name}. Choose one of: {choices}.")
        return canonical_name

    @staticmethod
    def _round_line(draw: Any, points: list[tuple[float, float]], color: str, width: int) -> None:
        """Draw a polyline with smooth rounded end caps and joins."""
        draw.line(points, fill=color, width=width, joint="curve")
        r = width / 2
        for px, py in (points[0], points[-1]):
            draw.ellipse((px - r, py - r, px + r, py + r), fill=color)

    @classmethod
    def _draw_symbol(
        cls,
        draw: Any,
        name: str,
        size: int,
        accent: str,
        accent_alt: str,
        scale: int,
    ) -> None:
        """Draw one optically balanced symbol on a shared 24-unit grid."""
        cx = cy = size / 2
        stroke = max(2 * scale, round(size * 0.068))
        thin = max(scale, round(size * 0.048))
        s = size

        if name == "app":
            # Coastal dusk-to-sunrise emblem: rising sun arc above calm cadence wave.
            draw.pieslice(
                (s * 0.34, s * 0.25, s * 0.66, s * 0.57),
                start=180,
                end=360,
                fill=accent_alt,
            )
            cls._round_line(
                draw,
                [(s * 0.22, s * 0.49), (s * 0.78, s * 0.49)],
                accent_alt,
                thin,
            )
            cls._round_line(
                draw,
                [
                    (s * 0.20, s * 0.64),
                    (s * 0.34, s * 0.64),
                    (s * 0.43, s * 0.44),
                    (s * 0.53, s * 0.73),
                    (s * 0.62, s * 0.56),
                    (s * 0.70, s * 0.64),
                    (s * 0.80, s * 0.64),
                ],
                accent,
                stroke,
            )
        elif name == "week":
            # Rising coastal cadence bars over a calm horizon line.
            cls._round_line(draw, [(s * 0.20, s * 0.75), (s * 0.80, s * 0.75)], accent, thin)
            for idx, (x_frac, top_frac) in enumerate(
                ((0.28, 0.52), (0.43, 0.38), (0.58, 0.46), (0.72, 0.25))
            ):
                bar_color = accent_alt if idx == 3 else accent
                cls._round_line(
                    draw,
                    [(s * x_frac, s * 0.69), (s * x_frac, s * top_frac)],
                    bar_color,
                    stroke,
                )
        elif name == "dashboard":
            # Editorial rhythm chart inside a refined open frame.
            draw.rounded_rectangle(
                (s * 0.19, s * 0.21, s * 0.81, s * 0.79),
                radius=round(s * 0.11),
                outline=accent,
                width=thin,
            )
            cls._round_line(
                draw,
                [(s * 0.28, s * 0.62), (s * 0.43, s * 0.46), (s * 0.56, s * 0.54), (s * 0.72, s * 0.35)],
                accent_alt,
                stroke,
            )
            r = stroke * 0.7
            draw.ellipse((s * 0.72 - r, s * 0.35 - r, s * 0.72 + r, s * 0.35 + r), fill=accent_alt)
        elif name == "motivation":
            # Four-point compass dawn star with quiet inner ring.
            pts: list[tuple[float, float]] = []
            for idx in range(8):
                ang = -math.pi / 2 + idx * math.pi / 4
                rad = s * (0.31 if idx % 2 == 0 else 0.11)
                pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
            draw.polygon(pts, outline=accent, width=thin)
            draw.ellipse((cx - s * 0.08, cy - s * 0.08, cx + s * 0.08, cy + s * 0.08), fill=accent_alt)
        elif name == "recommendations":
            # Compass dial pointing north-east toward the next step.
            draw.ellipse((s * 0.20, s * 0.20, s * 0.80, s * 0.80), outline=accent, width=thin)
            draw.polygon(
                ((cx, s * 0.31), (s * 0.58, cy), (cx, s * 0.69), (s * 0.42, cy)),
                outline=accent_alt,
                width=thin,
            )
            draw.polygon(((cx, s * 0.31), (s * 0.57, cy), (cx, cy)), fill=accent_alt)
        elif name == "add":
            # Clean journal plus badge.
            draw.ellipse((s * 0.20, s * 0.20, s * 0.80, s * 0.80), outline=accent, width=thin)
            cls._round_line(draw, [(cx, s * 0.34), (cx, s * 0.66)], accent_alt, stroke)
            cls._round_line(draw, [(s * 0.34, cy), (s * 0.66, cy)], accent_alt, stroke)
        elif name == "training":
            # Balanced dumbbell silhouette with refined plates.
            cls._round_line(draw, [(s * 0.28, cy), (s * 0.72, cy)], accent, stroke)
            for x0, x1 in ((0.18, 0.27), (0.73, 0.82)):
                draw.rounded_rectangle(
                    (s * x0, s * 0.34, s * x1, s * 0.66), radius=round(s * 0.04), fill=accent_alt
                )
            for x0, x1 in ((0.29, 0.36), (0.64, 0.71)):
                draw.rounded_rectangle(
                    (s * x0, s * 0.27, s * x1, s * 0.73), radius=round(s * 0.04), fill=accent
                )
        elif name == "records":
            # Stacked journal logbook lines.
            draw.rounded_rectangle(
                (s * 0.22, s * 0.19, s * 0.78, s * 0.81),
                radius=round(s * 0.09),
                outline=accent,
                width=thin,
            )
            for y_frac, end_frac, dot_color in (
                (0.36, 0.68, accent_alt),
                (0.51, 0.65, accent),
                (0.66, 0.58, accent),
            ):
                r = s * 0.032
                draw.ellipse((s * 0.32 - r, s * y_frac - r, s * 0.32 + r, s * y_frac + r), fill=dot_color)
                cls._round_line(draw, [(s * 0.42, s * y_frac), (s * end_frac, s * y_frac)], accent, thin)
        elif name == "profiles":
            # Refined open-line profile silhouette.
            draw.ellipse((s * 0.37, s * 0.21, s * 0.63, s * 0.47), outline=accent, width=thin)
            draw.arc(
                (s * 0.22, s * 0.52, s * 0.78, s * 0.96),
                start=200,
                end=340,
                fill=accent_alt,
                width=stroke,
            )
        elif name == "tools":
            # Minimal equalizer sliders (refined settings glyph).
            for y_frac, knob_frac in ((0.31, 0.38), (0.50, 0.64), (0.69, 0.45)):
                cls._round_line(draw, [(s * 0.22, s * y_frac), (s * 0.78, s * y_frac)], accent, thin)
                r = s * 0.068
                kx = s * knob_frac
                ky = s * y_frac
                draw.ellipse((kx - r, ky - r, kx + r, ky + r), fill=accent_alt)
        elif name == "language":
            draw.ellipse((s * 0.20, s * 0.20, s * 0.80, s * 0.80), outline=accent, width=thin)
            draw.arc((s * 0.34, s * 0.20, s * 0.66, s * 0.80), 90, 270, fill=accent_alt, width=thin)
            draw.arc((s * 0.34, s * 0.20, s * 0.66, s * 0.80), -90, 90, fill=accent_alt, width=thin)
            cls._round_line(draw, [(s * 0.22, cy), (s * 0.78, cy)], accent, thin)
        elif name == "theme":
            # Crescent dusk moon and tiny sunrise spark.
            draw.arc((s * 0.22, s * 0.22, s * 0.78, s * 0.78), 35, 295, fill=accent, width=stroke)
            draw.ellipse((s * 0.55, s * 0.24, s * 0.73, s * 0.42), fill=accent_alt)
        elif name == "steps":
            # Original stride cadence glyph: paired angled stride tracks + forward rhythm arc.
            draw.rounded_rectangle(
                (s * 0.24, s * 0.42, s * 0.44, s * 0.76),
                radius=round(s * 0.10),
                outline=accent,
                width=thin,
            )
            draw.rounded_rectangle(
                (s * 0.54, s * 0.22, s * 0.74, s * 0.56),
                radius=round(s * 0.10),
                fill=accent,
            )
            draw.ellipse((s * 0.29, s * 0.79, s * 0.39, s * 0.85), fill=accent_alt)
            draw.ellipse((s * 0.59, s * 0.60, s * 0.69, s * 0.66), fill=accent_alt)
        elif name == "water":
            # Original teardrop with clean internal specular crescent.
            draw.polygon(
                ((cx, s * 0.18), (s * 0.26, s * 0.55), (s * 0.74, s * 0.55)),
                fill=accent,
            )
            draw.ellipse((s * 0.24, s * 0.37, s * 0.76, s * 0.83), fill=accent)
            draw.arc(
                (s * 0.34, s * 0.48, s * 0.66, s * 0.74),
                start=115,
                end=195,
                fill=accent_alt,
                width=thin,
            )
        elif name == "goal":
            # Concentric sunrise target ring with center dot.
            draw.ellipse((s * 0.20, s * 0.20, s * 0.80, s * 0.80), outline=accent, width=thin)
            draw.ellipse((s * 0.34, s * 0.34, s * 0.66, s * 0.66), outline=accent_alt, width=thin)
            draw.ellipse((s * 0.45, s * 0.45, s * 0.55, s * 0.55), fill=accent)
        elif name == "trend":
            # Rising coastal ridge sparkline with horizon baseline.
            cls._round_line(draw, [(s * 0.18, s * 0.74), (s * 0.82, s * 0.74)], accent, thin)
            cls._round_line(
                draw,
                [(s * 0.20, s * 0.62), (s * 0.40, s * 0.48), (s * 0.55, s * 0.56), (s * 0.78, s * 0.28)],
                accent_alt,
                stroke,
            )
            cls._round_line(
                draw, [(s * 0.66, s * 0.28), (s * 0.78, s * 0.28), (s * 0.78, s * 0.40)], accent_alt, thin
            )
        elif name == "streak":
            # Quiet dawn sunrise over two coastal horizon bands.
            draw.arc((s * 0.28, s * 0.32, s * 0.72, s * 0.76), 180, 360, fill=accent, width=stroke)
            cls._round_line(draw, [(s * 0.18, s * 0.58), (s * 0.82, s * 0.58)], accent_alt, thin)
            cls._round_line(draw, [(s * 0.28, s * 0.71), (s * 0.72, s * 0.71)], accent, thin)
        elif name == "calendar":
            # Minimalist training journal calendar glyph.
            draw.rounded_rectangle(
                (s * 0.20, s * 0.26, s * 0.80, s * 0.80),
                radius=round(s * 0.09),
                outline=accent,
                width=thin,
            )
            cls._round_line(draw, [(s * 0.22, s * 0.42), (s * 0.78, s * 0.42)], accent, thin)
            cls._round_line(draw, [(s * 0.36, s * 0.18), (s * 0.36, s * 0.31)], accent_alt, stroke)
            cls._round_line(draw, [(s * 0.64, s * 0.18), (s * 0.64, s * 0.31)], accent_alt, stroke)
            draw.rounded_rectangle(
                (s * 0.34, s * 0.54, s * 0.48, s * 0.66),
                radius=round(s * 0.03),
                fill=accent_alt,
            )
        elif name == "refresh":
            # Balanced circular refresh arc.
            draw.arc((s * 0.22, s * 0.22, s * 0.78, s * 0.78), 35, 315, fill=accent, width=stroke)
            cls._round_line(
                draw,
                [(s * 0.65, s * 0.22), (s * 0.77, s * 0.34), (s * 0.62, s * 0.37)],
                accent_alt,
                thin,
            )
        elif name == "export":
            # Rising arrow leaving an open tray.
            cls._round_line(draw, [(cx, s * 0.56), (cx, s * 0.22)], accent_alt, stroke)
            cls._round_line(
                draw, [(s * 0.35, s * 0.36), (cx, s * 0.22), (s * 0.65, s * 0.36)], accent_alt, thin
            )
            cls._round_line(
                draw,
                [(s * 0.22, s * 0.58), (s * 0.22, s * 0.76), (s * 0.78, s * 0.76), (s * 0.78, s * 0.58)],
                accent,
                thin,
            )
        elif name == "edit":
            # Journal stylus writing on a calm line.
            cls._round_line(draw, [(s * 0.26, s * 0.72), (s * 0.72, s * 0.26)], accent, stroke)
            cls._round_line(draw, [(s * 0.22, s * 0.78), (s * 0.78, s * 0.78)], accent_alt, thin)
            draw.ellipse((s * 0.66, s * 0.20, s * 0.78, s * 0.32), fill=accent_alt)
        elif name == "journal":
            # Open personal training journal pages with subtle lines.
            draw.rounded_rectangle(
                (s * 0.18, s * 0.24, s * 0.82, s * 0.78),
                radius=round(s * 0.08),
                outline=accent,
                width=thin,
            )
            cls._round_line(draw, [(cx, s * 0.25), (cx, s * 0.77)], accent, thin)
            cls._round_line(draw, [(s * 0.28, s * 0.42), (s * 0.42, s * 0.42)], accent_alt, thin)
            cls._round_line(draw, [(s * 0.28, s * 0.56), (s * 0.42, s * 0.56)], accent, thin)
            cls._round_line(draw, [(s * 0.58, s * 0.42), (s * 0.72, s * 0.42)], accent_alt, thin)
            cls._round_line(draw, [(s * 0.58, s * 0.56), (s * 0.72, s * 0.56)], accent, thin)
