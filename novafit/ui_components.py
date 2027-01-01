"""
Module: reusable Tkinter components
Purpose: Provide efficient, accessible coastal dusk-to-sunrise motion and visual
    identity without mixing decorative UI code into NovaFit's data or analytics layers.
Author: Kevin "Lirioth" Cusnir
Date: 2026-07-16 | TZ: Asia/Jerusalem
Notes: Tkinter stdlib only; animated items are persisted and moved in place.
"""

from __future__ import annotations

import math
import tkinter as tk
from collections.abc import Mapping

from .themes import blend_hex

_LANGUAGES = {"en", "es", "he"}


class _MotionCanvas(tk.Canvas):
    """Coordinate animation scheduling and widget lifecycle for Canvas scenes."""

    FRAME_MS = 50

    def _initialize_motion(self, reduced_motion: bool) -> None:
        self._reduced_motion = bool(reduced_motion)
        self._motion_active = True
        self._motion_visible = False
        self._after_id: str | None = None
        self._resize_id: str | None = None
        self.bind("<Map>", self._on_map, add="+")
        self.bind("<Unmap>", self._on_unmap, add="+")
        self.bind("<Visibility>", self._on_visibility, add="+")
        self.bind("<Destroy>", self._on_destroy, add="+")

    def set_active(self, active: bool) -> None:
        """Explicitly enable or pause motion for a page-level lifecycle.

        Parent views may call this when switching pages. Map and visibility events
        remain a safe fallback when no page controller is available.
        """
        self._motion_active = bool(active)
        if self._motion_should_run():
            self._schedule()
        else:
            self._cancel_animation()
        self._render_motion()

    def set_reduced_motion(self, reduced_motion: bool) -> None:
        """Enable a calm static composition or resume efficient motion."""
        self._reduced_motion = bool(reduced_motion)
        if self._motion_should_run():
            self._schedule()
        else:
            self._cancel_animation()
        self._render_motion()

    def _motion_should_run(self) -> bool:
        return self._motion_active and self._motion_visible and not self._reduced_motion

    def _schedule(self) -> None:
        if self._after_id is None and self._motion_should_run():
            self._after_id = self.after(self.FRAME_MS, self._run_frame)

    def _run_frame(self) -> None:
        self._after_id = None
        if not self._motion_should_run() or not self.winfo_exists():
            return
        self._advance_motion()
        self._render_motion()
        self._schedule()

    def _advance_motion(self) -> None:
        raise NotImplementedError

    def _render_motion(self) -> None:
        raise NotImplementedError

    def _queue_rebuild(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        """Debounce resize redraws while keeping animation frames lightweight."""
        if self._resize_id is not None:
            try:
                self.after_cancel(self._resize_id)
            except tk.TclError:
                return
        self._resize_id = self.after(70, self._rebuild_after_resize)

    def _rebuild_after_resize(self) -> None:
        self._resize_id = None
        if self.winfo_exists():
            self._rebuild_scene()

    def _rebuild_scene(self) -> None:
        raise NotImplementedError

    def _on_map(self, _event: tk.Event[tk.Misc]) -> None:
        self._motion_visible = True
        self._schedule()

    def _on_unmap(self, _event: tk.Event[tk.Misc]) -> None:
        self._motion_visible = False
        self._cancel_animation()

    def _on_visibility(self, event: tk.Event[tk.Misc]) -> None:
        visibility_state = str(getattr(event, "state", ""))
        self._motion_visible = visibility_state not in {"2", "VisibilityFullyObscured"}
        if self._motion_should_run():
            self._schedule()
        else:
            self._cancel_animation()

    def _cancel_animation(self) -> None:
        if self._after_id is None:
            return
        try:
            self.after_cancel(self._after_id)
        except tk.TclError:
            pass
        self._after_id = None

    def _on_destroy(self, event: tk.Event[tk.Misc]) -> None:
        if event.widget is not self:
            return
        self._cancel_animation()
        if self._resize_id is not None:
            try:
                self.after_cancel(self._resize_id)
            except tk.TclError:
                pass
            self._resize_id = None


class NovaPulseCanvas(_MotionCanvas):
    """Render a quiet coastal cadence and dawn-ring header with persistent items."""

    FRAME_MS = 50
    ORBIT_X = 244

    def __init__(
        self,
        master: tk.Misc,
        palette: Mapping[str, str],
        *,
        reduced_motion: bool = False,
        language: str = "en",
    ) -> None:
        super().__init__(
            master,
            width=285,
            height=74,
            highlightthickness=0,
            bd=0,
            background=palette["bg"],
        )
        self._palette = dict(palette)
        self._language = language if language in _LANGUAGES else "en"
        self._phase = 0.0
        self._pulse_id = 0
        self._orbit_id = 0
        self._initialize_motion(reduced_motion)
        self._rebuild_scene()

    def set_palette(self, palette: Mapping[str, str]) -> None:
        self._palette = dict(palette)
        self.configure(background=palette["bg"])
        self._rebuild_scene()

    def set_language(self, language: str) -> None:
        self._language = language if language in _LANGUAGES else "en"
        self._rebuild_scene()

    def _rebuild_scene(self) -> None:
        self.delete("all")
        palette = self._palette
        center_x, center_y = self.ORBIT_X, 37
        hairline = blend_hex(palette["bg"], palette["border"], 0.65)
        self.create_line(6, 40, 152, 40, fill=hairline, width=1)
        points = [6, 40, 46, 40, 61, 30, 75, 50, 91, 17, 108, 44, 128, 37, 151, 40]
        self.create_line(points, fill=palette["accent"], width=2, smooth=True)
        self._pulse_id = self.create_oval(0, 0, 0, 0, fill=palette["accent_alt"], outline="")
        for radius, color in ((28, hairline), (20, blend_hex(palette["bg"], palette["accent_alt"], 0.65))):
            self.create_oval(
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
                outline=color,
                width=1.2,
            )
        self._orbit_id = self.create_oval(0, 0, 0, 0, fill=palette["accent"], outline="")
        self.create_oval(
            center_x - 7,
            center_y - 7,
            center_x + 7,
            center_y + 7,
            fill=palette["accent_alt"],
            outline="",
        )
        copy = {
            "en": "LOCAL DATA  •  CLEAR SIGNALS",
            "es": "DATOS LOCALES  •  SEÑALES CLARAS",
            "he": "נתונים מקומיים  •  אותות ברורים",
        }[self._language]
        # Keep the caption below the trace, clear of the orbit on the right.
        # The font uses the same pixel units as this fixed-size drawing.
        rtl = self._language == "he"
        self.create_text(
            190 if rtl else 6,
            62,
            text=copy,
            anchor="e" if rtl else "w",
            fill=palette["muted"],
            font=("Segoe UI", -11, "bold"),
        )
        self._render_motion()

    def _advance_motion(self) -> None:
        self._phase = (self._phase + 0.065) % math.tau

    def _render_motion(self) -> None:
        if not self._pulse_id or not self.winfo_exists():
            return
        pulse = 2.4 + (math.sin(self._phase) + 1) * 1.5
        self.coords(self._pulse_id, 88 - pulse, 17 - pulse, 88 + pulse, 17 + pulse)
        orbit_x = self.ORBIT_X + math.cos(self._phase) * 26
        orbit_y = 37 + math.sin(self._phase) * 14
        self.coords(self._orbit_id, orbit_x - 3.5, orbit_y - 3.5, orbit_x + 3.5, orbit_y + 3.5)


class MotivationGalaxyCanvas(_MotionCanvas):
    """Render a calm coastal dusk-to-sunrise horizon band without reallocating each frame."""

    FRAME_MS = 66
    _MAX_ORBITS = 29

    def __init__(
        self,
        master: tk.Misc,
        palette: Mapping[str, str],
        *,
        reduced_motion: bool = False,
        height: int = 150,
        language: str = "en",
    ) -> None:
        super().__init__(
            master,
            height=height,
            highlightthickness=0,
            bd=0,
            background=palette["panel"],
        )
        self._palette = dict(palette)
        self._language = language if language in _LANGUAGES else "en"
        self._phase = 0.0
        self._spark_level = 1
        self._orbit_ids: list[int] = []
        self._core_id = 0
        self._initialize_motion(reduced_motion)
        self.bind("<Configure>", self._queue_rebuild, add="+")
        self._rebuild_scene()

    def set_palette(self, palette: Mapping[str, str]) -> None:
        self._palette = dict(palette)
        self.configure(background=palette["panel"])
        self._rebuild_scene()

    def set_language(self, language: str) -> None:
        self._language = language if language in _LANGUAGES else "en"
        self._rebuild_scene()

    def set_spark_level(self, level: int) -> None:
        if not 0 <= level <= 3:
            raise ValueError("Spark level must be between 0 and 3.")
        self._spark_level = level
        self._render_motion()

    def celebrate(self) -> None:
        self._spark_level = 3
        self._phase = (self._phase + 0.9) % math.tau
        self._render_motion()
        self.after(1400, self._finish_celebration)

    def _finish_celebration(self) -> None:
        if self.winfo_exists():
            self.set_spark_level(1)

    def _rebuild_scene(self) -> None:
        self.delete("all")
        palette = self._palette
        width = max(420, self.winfo_width())
        height = max(120, self.winfo_height())
        # Smooth twilight-to-horizon bands anchored to the active theme.
        bands = 9
        for index in range(bands):
            y0 = int((index / bands) * height)
            y1 = int(((index + 1) / bands) * height) + 2
            ratio = index / max(1, bands - 1)
            band_color = blend_hex(palette["panel"], palette["panel_alt"], 0.15 + 0.72 * ratio)
            if index == bands - 2:
                band_color = blend_hex(band_color, palette["accent_alt"], 0.10)
            self.create_rectangle(0, y0, width, y1, fill=band_color, outline="")

        hairline = blend_hex(palette["panel_alt"], palette["border"], 0.75)
        self.create_rectangle(0, 0, width - 1, height - 1, outline=hairline, width=1)
        center_x = width * (0.20 if self._language == "he" else 0.80)
        center_y = height * 0.54
        self.create_line(24, center_y + 22, width - 24, center_y + 22, fill=hairline, width=1)
        for rad_x, rad_y in ((68, 30), (46, 20)):
            self.create_oval(
                center_x - rad_x,
                center_y - rad_y,
                center_x + rad_x,
                center_y + rad_y,
                outline=hairline,
                width=1,
            )

        colors = (palette["accent"], palette["accent_alt"], palette.get("blue", palette["warning"]))
        self._orbit_ids = [
            self.create_oval(0, 0, 0, 0, fill=colors[index % 3], outline="")
            for index in range(self._MAX_ORBITS)
        ]
        self._core_id = self.create_oval(
            0,
            0,
            0,
            0,
            fill=palette["accent_alt"],
            outline=palette["accent"],
            width=1.8,
        )
        copy = {
            "en": (
                "BUILD THE NEXT REPEATABLE WIN",
                "Evidence · rhythm · recovery · purpose",
                "Your data is a guide, never a judge.",
            ),
            "es": (
                "CONSTRUYE TU PRÓXIMO LOGRO REPETIBLE",
                "Evidencia · ritmo · recuperación · propósito",
                "Tus datos orientan; nunca te juzgan.",
            ),
            "he": (
                "בונים את ההצלחה הבאה שאפשר לשחזר",
                "ראיות · קצב · התאוששות · מטרה",
                "הנתונים שלך הם מצפן, לא שופט.",
            ),
        }[self._language]
        text_x = width - 30 if self._language == "he" else 30
        anchor = "e" if self._language == "he" else "w"
        text_width = max(220, int(width * 0.58))
        self.create_text(
            text_x,
            height * 0.27,
            anchor=anchor,
            width=text_width,
            text=copy[0],
            fill=palette["accent"],
            font=("Segoe UI", 10, "bold"),
        )
        self.create_text(
            text_x,
            height * 0.53,
            anchor=anchor,
            width=text_width,
            text=copy[1],
            fill=palette["text"],
            font=("Segoe UI", 16, "bold"),
        )
        self.create_text(
            text_x,
            height * 0.78,
            anchor=anchor,
            width=text_width,
            text=copy[2],
            fill=palette["muted"],
            font=("Segoe UI", 9),
        )
        self._render_motion()

    def _advance_motion(self) -> None:
        self._phase = (self._phase + 0.04) % math.tau

    def _render_motion(self) -> None:
        if not self._orbit_ids or not self.winfo_exists():
            return
        width = max(420, self.winfo_width())
        height = max(120, self.winfo_height())
        center_x = width * (0.20 if self._language == "he" else 0.80)
        center_y = height * 0.54
        orbit_count = 12 + self._spark_level * 4
        for index, item_id in enumerate(self._orbit_ids):
            if index >= orbit_count:
                self.itemconfigure(item_id, state="hidden")
                continue
            self.itemconfigure(item_id, state="normal")
            angle = self._phase * (0.30 + (index % 4) * 0.07) + index * 0.78
            radius_x = 32 + (index % 5) * 14
            radius_y = 16 + (index % 4) * 8
            x = center_x + math.cos(angle) * radius_x
            y = center_y + math.sin(angle) * radius_y
            radius = 1.4 + (index % 3) * 0.65
            self.coords(item_id, x - radius, y - radius, x + radius, y + radius)
        pulse = 12 + (math.sin(self._phase * 2) + 1) * 3.5
        self.coords(
            self._core_id,
            center_x - pulse,
            center_y - pulse,
            center_x + pulse,
            center_y + pulse,
        )


class FocusBreathingCanvas(_MotionCanvas):
    """Provide a calm, localized sixty-second visual focus reset."""

    FRAME_MS = 100

    def __init__(
        self,
        master: tk.Misc,
        palette: Mapping[str, str],
        *,
        reduced_motion: bool = False,
        language: str = "en",
    ) -> None:
        super().__init__(
            master,
            width=170,
            height=170,
            highlightthickness=0,
            bd=0,
            background=palette["panel_alt"],
        )
        self._palette = dict(palette)
        self._language = language if language in _LANGUAGES else "en"
        self._running = False
        self._phase = 0.0
        self._ticks = 0
        self._breath_id = 0
        self._label_id = 0
        self._initialize_motion(reduced_motion)
        self._rebuild_scene()

    def start(self) -> None:
        self._running = True
        self._ticks = 0
        self._phase = 0.0
        self._render_motion()
        self._schedule()

    def stop(self) -> None:
        self._running = False
        self._cancel_animation()
        self._render_motion()

    def set_palette(self, palette: Mapping[str, str]) -> None:
        self._palette = dict(palette)
        self.configure(background=palette["panel_alt"])
        self._rebuild_scene()

    def set_language(self, language: str) -> None:
        self._language = language if language in _LANGUAGES else "en"
        self._render_motion()

    def set_reduced_motion(self, reduced_motion: bool) -> None:
        super().set_reduced_motion(reduced_motion)
        if reduced_motion:
            self._running = False
            self._render_motion()

    def _motion_should_run(self) -> bool:
        return self._running and super()._motion_should_run()

    def _rebuild_scene(self) -> None:
        self.delete("all")
        palette = self._palette
        outer_ring = blend_hex(palette["panel_alt"], palette["border"], 0.85)
        inner_fill = blend_hex(palette["panel_alt"], palette["accent"], 0.24)
        self.create_oval(16, 16, 154, 154, outline=outer_ring, width=1.5)
        self.create_oval(
            28, 28, 142, 142, outline=blend_hex(palette["panel_alt"], palette["accent_alt"], 0.35), width=1
        )
        self._breath_id = self.create_oval(
            0,
            0,
            0,
            0,
            fill=inner_fill,
            outline=palette["accent"],
            width=2,
        )
        self._label_id = self.create_text(
            85,
            85,
            fill=palette["text"],
            font=("Segoe UI", 9, "bold"),
            justify="center",
        )
        self._render_motion()

    def _advance_motion(self) -> None:
        self._phase = (self._phase + 0.08) % math.tau
        self._ticks += 1
        if self._ticks >= 600:
            self.stop()

    def _render_motion(self) -> None:
        if not self._breath_id or not self.winfo_exists():
            return
        wave = (math.sin(self._phase) + 1) / 2 if self._running else 0.35
        radius = 35 + wave * 24
        self.coords(self._breath_id, 85 - radius, 85 - radius, 85 + radius, 85 + radius)
        labels = {
            "en": ("60s RESET", "BREATHE IN", "BREATHE OUT"),
            "es": ("PAUSA 60s", "INHALA", "EXHALA"),
            "he": ("איפוס 60 שניות", "שאיפה", "נשיפה"),
        }[self._language]
        label = labels[0] if not self._running else labels[1] if math.sin(self._phase) >= 0 else labels[2]
        self.itemconfigure(self._label_id, text=label)


class UltimateHeroCanvas(_MotionCanvas):
    """Render a quiet coastal dusk-to-sunrise hero with persistent animated items."""

    FRAME_MS = 50

    def __init__(
        self,
        master: tk.Misc,
        palette: Mapping[str, str],
        *,
        reduced_motion: bool = False,
        profile_name: str = "Primary User",
        language: str = "en",
        height: int = 188,
    ) -> None:
        super().__init__(master, height=height, highlightthickness=0, bd=0, background=palette["bg"])
        self._palette = dict(palette)
        self._profile_name = profile_name
        self._language = language if language in _LANGUAGES else "en"
        self._phase = 0.0
        self._wave_id = 0
        self._orbit_ids: list[int] = []
        self._core_id = 0
        self._initialize_motion(reduced_motion)
        self.bind("<Configure>", self._queue_rebuild, add="+")
        self._rebuild_scene()

    def set_palette(self, palette: Mapping[str, str]) -> None:
        self._palette = dict(palette)
        self.configure(background=palette["bg"])
        self._rebuild_scene()

    def set_profile_name(self, profile_name: str) -> None:
        self._profile_name = profile_name
        self._rebuild_scene()

    def set_language(self, language: str) -> None:
        self._language = language if language in _LANGUAGES else "en"
        self._rebuild_scene()

    def _rebuild_scene(self) -> None:
        self.delete("all")
        palette = self._palette
        width = max(620, self.winfo_width())
        height = max(170, self.winfo_height())
        # Quiet coastal dusk-to-sunrise strata without harsh neon grids.
        bands = 10
        for index in range(bands):
            y0 = int((index / bands) * height)
            y1 = int(((index + 1) / bands) * height) + 2
            ratio = index / max(1, bands - 1)
            tone = blend_hex(palette["bg"], palette["panel_alt"], 0.25 + 0.65 * ratio)
            if index in {5, 6}:
                tone = blend_hex(tone, palette["accent_alt"], 0.09)
            self.create_rectangle(0, y0, width, y1, fill=tone, outline="")

        hairline = blend_hex(palette["panel"], palette["border"], 0.65)
        self.create_rectangle(0, 0, width - 1, height - 1, outline=hairline, width=1)
        baseline = self.create_line(0, 0, width, 0, fill=hairline, width=1)
        self._wave_id = self.create_line(0, 0, 1, 1, fill=palette["accent"], width=2.0, smooth=True)

        center_x = width * (0.18 if self._language == "he" else 0.82)
        center_y = height * 0.48
        orbit_colors = (
            blend_hex(palette["panel"], palette["accent"], 0.55),
            blend_hex(palette["panel"], palette["accent_alt"], 0.55),
            hairline,
        )
        for index, radius in enumerate((64, 46, 29)):
            self.create_oval(
                center_x - radius,
                center_y - radius * 0.60,
                center_x + radius,
                center_y + radius * 0.60,
                outline=orbit_colors[index],
                width=1.2,
            )
        dot_colors = (palette["accent"], palette["accent_alt"], palette.get("blue", palette["warning"]))
        self._orbit_ids = [
            self.create_oval(0, 0, 0, 0, fill=dot_colors[index % 3], outline="") for index in range(18)
        ]
        self._core_id = self.create_oval(
            0,
            0,
            0,
            0,
            fill=palette["accent_alt"],
            outline=palette["accent"],
            width=1.8,
        )
        copy = {
            "en": (
                "NOVA HEALTH INTELLIGENCE",
                "TURN DAILY SIGNALS INTO A SUSTAINABLE SYSTEM",
                "Profiles · multilingual UI · analytics · recommendations · privacy",
                "ACTIVE PROFILE",
            ),
            "es": (
                "INTELIGENCIA DE BIENESTAR NOVA",
                "CONVIERTE SEÑALES DIARIAS EN UN SISTEMA SOSTENIBLE",
                "Perfiles · interfaz multilingüe · analítica · recomendaciones · privacidad",
                "PERFIL ACTIVO",
            ),
            "he": (
                "NOVA · תובנות לבריאות יומיומית",
                "הופכים אותות יומיים למערכת יציבה ובת־קיימא",
                "פרופילים · ממשק רב־לשוני · ניתוח נתונים · המלצות · פרטיות",
                "פרופיל פעיל",
            ),
        }[self._language]
        text_x = width - 30 if self._language == "he" else 30
        anchor = "ne" if self._language == "he" else "nw"
        safe_width = max(260, int(width * 0.64))
        # Stack actual wrapped line boxes, not fixed baselines. Match the canvas
        # pixel units so DPI scaling cannot push text into the neighboring orbit.
        y = max(10, (height - 150) // 2)
        for line, ink, font in (
            (copy[0], "accent", ("Segoe UI", -13, "bold")),
            (copy[1], "text", ("Segoe UI", -22, "bold")),
            (copy[2], "muted", ("Segoe UI", -12)),
        ):
            item = self.create_text(
                text_x, y, text=line, anchor=anchor, width=safe_width, fill=palette[ink], font=font
            )
            bounds = self.bbox(item)
            if bounds:
                y = bounds[3] + 5
        profile_text = f"{copy[3]}  •  {self._profile_name}"
        profile = self.create_text(
            center_x,
            height - 16,
            text=profile_text,
            fill=palette["muted"],
            font=("Segoe UI", -11, "bold"),
        )
        # Reserve the entire 14.5 px peak on either side of the wave. Only
        # reduce its amplitude if a translation has consumed that space.
        profile_box = self.bbox(profile)
        floor = profile_box[1] - 5 if profile_box else height - 28
        self._wave_y = (y + floor) / 2
        self._wave_scale = min(1.0, max(0.0, (floor - y) / 29))
        self.coords(baseline, 0, self._wave_y, width, self._wave_y)
        self._render_motion()

    def _advance_motion(self) -> None:
        self._phase = (self._phase + 0.03) % math.tau

    def _render_motion(self) -> None:
        if not self._wave_id or not self._orbit_ids or not self.winfo_exists():
            return
        width = max(620, self.winfo_width())
        height = max(170, self.winfo_height())
        points: list[float] = []
        for x in range(-20, width + 20, 12):
            wave = math.sin((x / 92) + self._phase * 2.0) * 11
            pulse = math.sin((x / 36) - self._phase * 1.2) * 3.5
            points.extend((x, self._wave_y + (wave + pulse) * self._wave_scale))
        self.coords(self._wave_id, *points)
        center_x = width * (0.18 if self._language == "he" else 0.82)
        center_y = height * 0.48
        for index, item_id in enumerate(self._orbit_ids):
            angle = self._phase * (0.52 + (index % 3) * 0.10) + index * 0.57
            radius_x = 30 + (index % 5) * 9.5
            radius_y = 18 + (index % 4) * 6.5
            x = center_x + math.cos(angle) * radius_x
            y = center_y + math.sin(angle) * radius_y
            dot = 1.4 + (index % 3) * 0.85
            self.coords(item_id, x - dot, y - dot, x + dot, y + dot)
        core = 10 + (math.sin(self._phase * 2) + 1) * 2.8
        self.coords(self._core_id, center_x - core, center_y - core, center_x + core, center_y + core)


class ActivityOrbitCanvas(_MotionCanvas):
    """Render a localized activity orbit with persistent dots and labels."""

    FRAME_MS = 66

    def __init__(
        self,
        master: tk.Misc,
        palette: Mapping[str, str],
        *,
        reduced_motion: bool = False,
        language: str = "en",
    ) -> None:
        super().__init__(
            master,
            width=240,
            height=150,
            highlightthickness=0,
            bd=0,
            background=palette["panel"],
        )
        self._palette = dict(palette)
        self._language = language if language in _LANGUAGES else "en"
        self._phase = 0.0
        self._dot_ids: list[int] = []
        self._label_ids: list[int] = []
        self._initialize_motion(reduced_motion)
        self._rebuild_scene()

    def set_palette(self, palette: Mapping[str, str]) -> None:
        self._palette = dict(palette)
        self.configure(background=palette["panel"])
        self._rebuild_scene()

    def set_language(self, language: str) -> None:
        self._language = language if language in _LANGUAGES else "en"
        self._rebuild_scene()

    def _rebuild_scene(self) -> None:
        self.delete("all")
        palette = self._palette
        cx, cy = 120, 75
        ring_colors = (
            blend_hex(palette["panel"], palette["border"], 0.75),
            blend_hex(palette["panel"], palette["accent_alt"], 0.50),
            blend_hex(palette["panel"], palette["accent"], 0.55),
        )
        for index, (rx, ry) in enumerate(((88, 44), (63, 32), (38, 20))):
            self.create_oval(
                cx - rx,
                cy - ry,
                cx + rx,
                cy + ry,
                outline=ring_colors[index],
                width=1.2,
            )
        colors = (
            palette["accent"],
            palette.get("blue", palette["accent"]),
            palette["accent_alt"],
            palette.get("success", palette["warning"]),
        )
        labels = {
            "en": ("MOVE", "HYDRATE", "RECOVER", "TRACK"),
            "es": ("MOVER", "HIDRATAR", "RECUPERAR", "REGISTRAR"),
            "he": ("תנועה", "שתייה", "התאוששות", "מעקב"),
        }[self._language]
        self._dot_ids = [self.create_oval(0, 0, 0, 0, fill=color, outline="") for color in colors]
        self._label_ids = [
            self.create_text(0, 0, text=label, fill=palette["muted"], font=("Segoe UI", 7, "bold"))
            for label in labels
        ]
        self.create_oval(
            cx - 17,
            cy - 17,
            cx + 17,
            cy + 17,
            fill=palette["panel_alt"],
            outline=palette["accent"],
            width=1.8,
        )
        self.create_text(cx, cy, text="NOVA", fill=palette["text"], font=("Segoe UI", 8, "bold"))
        self._render_motion()

    def _advance_motion(self) -> None:
        self._phase = (self._phase + 0.045) % math.tau

    def _render_motion(self) -> None:
        if not self._dot_ids or not self.winfo_exists():
            return
        cx, cy = 120, 75
        for index, (dot_id, label_id) in enumerate(zip(self._dot_ids, self._label_ids)):
            angle = self._phase + index * math.tau / len(self._dot_ids)
            x = cx + math.cos(angle) * (72 - index * 7)
            y = cy + math.sin(angle) * (36 - index * 3)
            self.coords(dot_id, x - 5.5, y - 5.5, x + 5.5, y + 5.5)
            self.coords(label_id, x, y - 15)
