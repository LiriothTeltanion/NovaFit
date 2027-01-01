"""Daily overview for the desktop journal. Uses only the active profile's local rows."""

from __future__ import annotations

import math
import tkinter as tk
from collections.abc import Callable, Mapping
from datetime import date
from tkinter import ttk
from typing import Any

from PIL import Image, ImageDraw, ImageTk

from .analytics import build_daily_series
from .config import AppSettings
from .i18n import direction_for, tr
from .icon_factory import IconFactory
from .models import HealthEntry
from .themes import blend_hex, contrast_ratio, hex_to_rgb


def ink(palette: Mapping[str, str], key: str, background: str = "panel_alt") -> str:
    """Keep small labels legible on both pastel and dark themes."""
    color = palette[key]
    return color if contrast_ratio(color, palette[background]) >= 4.5 else palette["text"]


def day_values(row: Mapping[str, Any]) -> tuple[str, str]:
    """Distinguish an unlogged day from a record containing genuine zeros."""
    if not row["tracked"]:
        return "—", "—"
    return f"{row['steps']:,}", f"{row['water_l']:.2f} L"


def daily_series(entries: list[HealthEntry], days: int, today: date) -> list[dict[str, Any]]:
    """Pin the right edge to the device calendar, even with stale or future entries."""
    return build_daily_series(entries, days, end_date=today)


def displayed_index(index: int, count: int, rtl: bool) -> int:
    """Map day index to screen slot and vice versa in the active direction."""
    return count - 1 - index if rtl else index


def goal_caption(language: str, key: str, goal: float, *, water: bool) -> str:
    """Keep numbers next to their unit when the surrounding script is RTL."""
    unit = "ל׳" if language == "he" else "L"
    value = f"{goal:g} {unit}" if water else f"{goal:,}"
    return f"{tr(language, key)}  {value}"


def gauge_image(ratio: float | None, base: str, color: str) -> Image.Image:
    """Supersample the small goal rings with crisp rounded arc caps."""
    image = Image.new("RGBA", (248, 248), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image)
    stroke = 20
    box = (12, 12, 236, 236)
    pen.ellipse(box, outline=base, width=stroke)
    if ratio and ratio > 0:
        clamped = min(1.0, float(ratio))
        sweep = clamped * 360.0
        pen.arc(box, -90, -90 + sweep, fill=color, width=stroke)
        # Smooth rounded end caps on partial rings for jewel-like clarity.
        if clamped < 0.995:
            center = 124.0
            radius = (236 - 12 - stroke) / 2.0
            cap_r = stroke / 2.0 - 0.5
            for deg in (-90.0, -90.0 + sweep):
                rad = math.radians(deg)
                cx = center + math.cos(rad) * radius
                cy = center + math.sin(rad) * radius
                pen.ellipse((cx - cap_r, cy - cap_r, cx + cap_r, cy + cap_r), fill=color)
    # Engraved instrument ticks sit outside the reading ring. No progress
    # information is represented by them; the numerical percent stays central.
    for n in range(24):
        angle = math.radians(n * 15 - 90)
        r0, r1 = (113, 118) if n % 6 == 0 else (116, 118)
        center = 124
        pen.line((center + math.cos(angle)*r0, center+math.sin(angle)*r0,
                  center + math.cos(angle)*r1, center+math.sin(angle)*r1),
                 fill=color if n % 6 == 0 else base, width=2)
    return image.resize((64, 64), Image.Resampling.LANCZOS)


class TodayStrip(ttk.Frame):
    """Quiet journal hero strip with two independent goal gauges, vector icons, and one action."""

    def __init__(self, master: tk.Misc, language: str, open_today: Callable[[], None]) -> None:
        super().__init__(master, style="Card.TFrame", padding=(20, 14))
        self.language = language
        self._rtl = direction_for(language) == "rtl"
        anchor = "e" if self._rtl else "w"
        self._side = "right" if self._rtl else "left"
        self._icons = IconFactory(self)
        self._icon_refs: list[Any] = []
        self._dividers: list[tk.Frame] = []
        self._metric_icon_labels: list[ttk.Label] = []

        # Leading date / eyebrow block.
        date_col = 4 if self._rtl else 0
        date_block = ttk.Frame(self, style="Card.TFrame")
        date_block.grid(row=0, column=date_col, sticky=anchor, padx=(8, 12) if not self._rtl else (12, 8))
        self._date_icon_label = ttk.Label(date_block, style="CardTitle.TLabel")
        eyebrow_row = ttk.Frame(date_block, style="Card.TFrame")
        eyebrow_row.pack(anchor=anchor)
        self._date_icon_label.pack(in_=eyebrow_row, side=self._side, padx=(0, 6) if not self._rtl else (6, 0))
        self.date_label = ttk.Label(eyebrow_row, style="CardTitle.TLabel", font=("Segoe UI", -12, "bold"))
        self.date_label.pack(side=self._side)
        ttk.Label(
            date_block,
            text=tr(language, "today"),
            style="CardValue.TLabel",
            font=("Segoe UI", -24, "bold"),
        ).pack(anchor=anchor, pady=(2, 0))

        self.gauges = []
        cells: list[ttk.Frame] = []
        self._rings: list[ImageTk.PhotoImage] = []
        for index in range(2):
            col = 3 - index if self._rtl else 1 + index
            self.columnconfigure(col, weight=1, uniform="goals")
            cell = ttk.Frame(self, style="Card.TFrame")
            cells.append(cell)
            cell.grid(row=0, column=col, sticky="ew", padx=6)
            divider = tk.Frame(cell, width=1, height=46, bd=0, highlightthickness=0)
            divider.pack(side=self._side, fill="y", padx=(0, 14) if not self._rtl else (14, 0), pady=4)
            self._dividers.append(divider)

            block = ttk.Frame(cell, style="Card.TFrame")
            block.pack(side=self._side, expand=True)
            dial = tk.Canvas(block, width=64, height=64, highlightthickness=0, borderwidth=0)
            dial.pack(side=self._side, padx=(0, 12) if not self._rtl else (12, 0))
            values = ttk.Frame(block, style="Card.TFrame")
            values.pack(side=self._side)
            title_row = ttk.Frame(values, style="Card.TFrame")
            title_row.pack(anchor=anchor)
            icon_lbl = ttk.Label(title_row, style="CardTitle.TLabel")
            icon_lbl.pack(side=self._side, padx=(0, 5) if not self._rtl else (5, 0))
            self._metric_icon_labels.append(icon_lbl)
            label = ttk.Label(title_row, style="CardTitle.TLabel", font=("Segoe UI", -12, "bold"))
            label.pack(side=self._side)
            reading = ttk.Label(values, style="CardValue.TLabel", font=("Segoe UI", -23, "bold"))
            reading.pack(anchor=anchor, pady=(2, 0))
            self.gauges.append((dial, label, reading))

        action_col = 0 if self._rtl else 3
        # Keep action visually separated on the far edge.
        self.action = ttk.Button(
            self,
            command=open_today,
            style="Accent.TButton",
            compound="right" if self._rtl else "left",
        )
        self.action.grid(row=0, column=action_col, padx=(12, 4) if not self._rtl else (4, 12))
        # Let goal captions flow around the fixed-width date and action
        # before the narrower window starts clipping the two readings.
        compact = False

        def fit_goals(event: tk.Event) -> None:
            nonlocal compact
            if compact == (event.width < 920):
                return
            compact = event.width < 920
            self.configure(padding=(6, 6) if compact else (20, 14))
            date_block.grid_configure(padx=2 if compact else ((12, 8) if self._rtl else (8, 12)))
            self.action.grid_configure(padx=3 if compact else ((4, 12) if self._rtl else (12, 4)))
            self.action.configure(padding=(7, 7) if compact else ())
            for cell, divider, (dial, label, _) in zip(cells, self._dividers, self.gauges):
                cell.grid_configure(padx=2 if compact else 6)
                divider.pack_configure(padx=3 if compact else ((14, 0) if self._rtl else (0, 14)))
                dial.pack_configure(padx=3 if compact else ((12, 0) if self._rtl else (0, 12)))
                label.configure(wraplength=82 if compact else 0, justify=self._side)

        self.bind("<Configure>", fit_goals, add="+")
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event: tk.Event[tk.Misc]) -> None:
        if event.widget is self:
            self._icons.clear()
            self._icon_refs.clear()
            self._rings.clear()

    def update_today(self, row: Mapping[str, Any], settings: AppSettings, palette: Mapping[str, str]) -> None:
        tracked = bool(row["tracked"])
        self._icon_refs.clear()
        hairline = blend_hex(palette["panel_alt"], palette["border"], 0.72)
        for divider in self._dividers:
            divider.configure(background=hairline)

        cal_icon = self._icons.get("calendar", palette, 16, state="muted")
        self._icon_refs.append(cal_icon)
        self._date_icon_label.configure(image=cal_icon)

        action_fg = "#000000" if contrast_ratio(palette["accent"], "#000000") >= contrast_ratio(palette["accent"], "#ffffff") else "#ffffff"
        action_icon_pal = {
            **palette,
            "accent": action_fg,
            "accent_alt": action_fg,
            "muted": action_fg,
            "text": action_fg,
        }
        action_icon = self._icons.get("edit" if tracked else "add", action_icon_pal, 16, state="default")
        self._icon_refs.append(action_icon)
        self.action.configure(
            text=" " + tr(self.language, "edit_today" if tracked else "add_today"),
            image=action_icon,
        )
        self.date_label.configure(text=date.fromisoformat(row["date"]).strftime("%d/%m/%Y"))
        goals = (settings.step_goal, settings.water_goal_l)
        self._rings.clear()
        ring_track = blend_hex(palette["panel_alt"], palette["border"], 0.65)
        for i, (dial, label, reading) in enumerate(self.gauges):
            key = ("steps", "water_l")[i]
            color = ink(palette, ("accent", "blue")[i])
            metric_icon = self._icons.get(key, palette, 16, state="default")
            self._icon_refs.append(metric_icon)
            self._metric_icon_labels[i].configure(image=metric_icon)
            label.configure(
                text=goal_caption(self.language, ("step_goal", "water_goal")[i], goals[i], water=bool(i)),
                foreground=ink(palette, "muted"),
            )
            reading.configure(text=day_values(row)[i], foreground=palette["text"])
            ratio = row[key] / goals[i] if tracked else None
            dial.configure(background=palette["panel_alt"])
            dial.delete("all")
            ring = ImageTk.PhotoImage(gauge_image(ratio, ring_track, color), master=self)
            self._rings.append(ring)
            dial.create_image(32, 32, image=ring)
            percent = "—" if ratio is None else f"{ratio:.0%}"
            dial.create_text(
                32,
                32,
                text=percent,
                font=("Segoe UI", -12 if len(percent) < 5 else -10, "bold"),
                fill=color,
            )


class DayChart(tk.Canvas):
    """Read two aligned real-activity series by pointer or keyboard without rerendering a report."""

    def __init__(self, master: tk.Misc, language: str) -> None:
        super().__init__(master, width=1, height=1, highlightthickness=2, borderwidth=0, takefocus=1)
        self.language = language
        self.rtl = direction_for(language) == "rtl"
        self.rows: list[dict[str, Any]] = []
        self.selected = 0
        self.has_values = False
        self._draw_after_id: str | None = None
        self._plot: Any = None
        self.bind("<Configure>", self._schedule_draw)
        self.bind("<Destroy>", self._on_destroy)
        self.bind("<Motion>", self._point)
        self.bind("<Button-1>", self._click)
        for key in ("Left", "Right", "Home", "End"):
            self.bind(f"<{key}>", self._key)

    def _schedule_draw(self, _event: tk.Event[tk.Misc]) -> None:
        if self._draw_after_id is not None:
            try:
                self.after_cancel(self._draw_after_id)
            except tk.TclError:
                pass
        self._draw_after_id = self.after(55, self._run_scheduled_draw)

    def _run_scheduled_draw(self) -> None:
        self._draw_after_id = None
        if self.winfo_exists():
            self.draw()

    def _on_destroy(self, event: tk.Event[tk.Misc]) -> None:
        if event.widget is not self:
            return
        if self._draw_after_id is not None:
            try:
                self.after_cancel(self._draw_after_id)
            except tk.TclError:
                pass
            self._draw_after_id = None

    def set_data(
        self, rows: list[dict[str, Any]], settings: AppSettings, palette: Mapping[str, str], has_history: bool
    ) -> None:
        self.rows = rows
        self.palette = palette
        self.goals = (settings.step_goal, settings.water_goal_l)
        self.has_history = has_history
        self.has_values = any(row["tracked"] for row in rows)
        self.selected = len(rows) - 1
        self.configure(
            background=palette["panel"],
            highlightbackground=blend_hex(palette["panel"], palette["border"], 0.65),
            highlightcolor=ink(palette, "accent", "panel"),
            takefocus=int(self.has_values),
            cursor="crosshair" if self.has_values else "",
        )
        self.draw()

    def _click(self, event: tk.Event) -> None:
        if self.has_values:
            self.focus_set()
            self._point(event)

    def _point(self, event: tk.Event) -> None:
        if not self.has_values or not hasattr(self, "spacing"):
            return
        slot = round((event.x - self.left) / self.spacing)
        self._select(displayed_index(slot, len(self.rows), self.rtl))

    def _key(self, event: tk.Event) -> str:
        step = -1 if self.rtl else 1
        self._select(
            {
                "Home": 0,
                "End": len(self.rows) - 1,
                "Left": self.selected - step,
                "Right": self.selected + step,
            }[event.keysym]
        )
        return "break"

    def _select(self, index: int) -> None:
        index = max(0, min(len(self.rows) - 1, index))
        if self.has_values and self.selected != index:
            self.selected = index
            self._cursor()

    def _x(self, index: int) -> float:
        return self.left + displayed_index(index, len(self.rows), self.rtl) * self.spacing

    def draw(self) -> None:
        width, height = self.winfo_width(), self.winfo_height()
        if not self.rows or width < 240 or height < 160:
            return
        self.delete("all")
        palette = self.palette
        self.muted = ink(palette, "muted", "panel")
        hairline = blend_hex(palette["panel"], palette["border"], 0.65)
        lane_bg = blend_hex(palette["panel"], palette["panel_alt"], 0.45)

        if not self.has_values:
            key = "empty_range" if self.has_history else "empty_chart"
            cx, cy = width / 2, height / 2
            # Calm coastal sunrise motif above the empty state guidance.
            self.create_arc(
                cx - 26,
                cy - 76,
                cx + 26,
                cy - 24,
                start=0,
                extent=180,
                style="arc",
                outline=palette["accent_alt"],
                width=2.5,
            )
            self.create_line(cx - 56, cy - 50, cx + 56, cy - 50, fill=hairline, width=1.5)
            self.create_text(
                cx,
                cy - 14,
                text=tr(self.language, key),
                fill=palette["text"],
                font=("Segoe UI", -21, "bold"),
            )
            self.create_text(
                cx,
                cy + 20,
                text=tr(self.language, key + "_body"),
                fill=self.muted,
                font=("Segoe UI", -13),
                width=width - 80,
                justify="center",
            )
            return

        gutter = 148 if width >= 760 else 124
        self.edge = width - 18 if self.rtl else 18
        self.anchor = "e" if self.rtl else "w"
        self.left = 26 if self.rtl else gutter
        right = width - (gutter if self.rtl else 26)
        self.spacing = (right - self.left) / max(1, len(self.rows) - 1)
        self.top, self.bottom = 54, height - 38
        self.tracks = []

        # Quiet header hairline separating selected-date telemetry from the dual lanes.
        self.create_line(16, 36, width - 16, 36, fill=hairline)
        # Small etched PCB pads at the divider edges. Decorative only.
        for pad in (16, width - 16):
            self.create_oval(pad-2,34,pad+2,38, outline=ink(palette,"accent","panel"), fill=palette["panel"])

        self.create_text(
            18 if self.rtl else width - 18,
            18,
            anchor="w" if self.rtl else "e",
            text=tr(self.language, "chart_instruction"),
            fill=self.muted,
            font=("Segoe UI", -11),
            width=max(85, width - 200),
            justify="left" if self.rtl else "right",
        )

        # Supersample only the static plot so cursor scrubbing remains instant.
        scale_factor = 3
        plot = Image.new("RGBA", (width * scale_factor, height * scale_factor), (0, 0, 0, 0))
        pen = ImageDraw.Draw(plot, "RGBA")
        band_gap = 28
        band = (self.bottom - self.top - band_gap) / 2

        for i, key in enumerate(("steps", "water_l")):
            color = ink(palette, ("accent", "blue")[i], "panel")
            color_rgb = hex_to_rgb(color)
            top = self.top + i * (band + band_gap)
            bottom = top + band
            peak = max(self.goals[i], max(row[key] for row in self.rows)) or 1.0
            scale = band * 0.88 / peak
            goal_y = bottom - self.goals[i] * scale
            self.tracks.append((bottom, scale, color))

            # Subtle lane tint and clean horizontal baseline/midpoint reference.
            self.create_rectangle(
                self.left - 8,
                top - 4,
                right + 8,
                bottom,
                fill=lane_bg,
                outline=hairline,
            )
            self.create_line(self.left - 8, bottom, right + 8, bottom, fill=hairline)
            self.create_line(
                self.left - 8,
                (top + bottom) / 2,
                right + 8,
                (top + bottom) / 2,
                fill=blend_hex(lane_bg, palette["border"], 0.35),
            )

            # Gutter header with small colored signal pip + series title.
            pip_x = self.edge - 4 if self.rtl else self.edge + 4
            title_x = self.edge - 14 if self.rtl else self.edge + 14
            self.create_oval(pip_x - 4, top + 2, pip_x + 4, top + 10, fill=color, outline="")
            self.create_text(
                title_x,
                top + 6,
                text=tr(self.language, ("steps", "water_name")[i]),
                anchor=self.anchor,
                fill=color,
                font=("Segoe UI", -13, "bold"),
            )
            goal_text = goal_caption(self.language, "goal_marker", self.goals[i], water=bool(i))
            self.create_text(
                self.edge,
                bottom - 8,
                text=goal_text,
                anchor=self.anchor,
                fill=self.muted,
                font=("Segoe UI", -11),
            )

            previous = None
            for idx, row in enumerate(self.rows):
                # A missing log leaves a clean gap. Never drop to zero or bridge across it.
                if not row["tracked"]:
                    previous = None
                    continue
                x = round(self._x(idx) * scale_factor)
                baseline = round(bottom * scale_factor)
                y = round((bottom - row[key] * scale) * scale_factor)
                if i == 0:
                    if previous is not None:
                        x0, y0 = previous
                        pen.polygon(
                            (x0, baseline, x0, y0, x, y, x, baseline),
                            fill=(*color_rgb, 36),
                        )
                        pen.line(
                            (x0, y0, x, y),
                            fill=(*color_rgb, 240),
                            width=7 if self.spacing >= 9 else 5,
                        )
                    if self.spacing > 12 or previous is None:
                        r = 7 if self.spacing > 14 else 5
                        pen.ellipse((x - r, y - r, x + r, y + r), fill=(*color_rgb, 255))
                    previous = x, y
                else:
                    radius = min(14, max(2, round(self.spacing * 0.65)))
                    half = max(2, min(36, round(self.spacing * 0.80)))
                    top_y = min(y, baseline - 5)
                    reached = row[key] >= self.goals[i]
                    bar_alpha = 235 if reached else 155
                    pen.rounded_rectangle(
                        (x - half, top_y, x + half, baseline),
                        radius=radius,
                        fill=(*color_rgb, bar_alpha),
                    )
            self.create_line(
                self.left - 8,
                goal_y,
                right + 8,
                goal_y,
                fill=blend_hex(self.muted, palette["accent_alt"], 0.35),
                dash=(5, 5),
                tags="goal",
            )

        self._plot = ImageTk.PhotoImage(plot.resize((width, height), Image.Resampling.LANCZOS), master=self)
        self.create_image(0, 0, anchor="nw", image=self._plot)
        self.tag_raise("goal")

        ticks = min(len(self.rows), max(3, round((right - self.left) / 108)))
        for i in range(ticks):
            idx = round(i * (len(self.rows) - 1) / max(1, ticks - 1))
            label = date.fromisoformat(self.rows[idx]["date"]).strftime("%d/%m")
            self.create_text(
                self._x(idx),
                height - 16,
                fill=self.muted,
                text=label,
                font=("Segoe UI", -11),
            )
        self._cursor()

    def _cursor(self) -> None:
        if not hasattr(self, "tracks"):
            return
        self.delete("selection")
        row = self.rows[self.selected]
        x = self._x(self.selected)
        cursor_color = ink(self.palette, "accent", "panel")
        self.create_line(x, self.top - 6, x, self.bottom + 4, fill=cursor_color, width=1.5, tags="selection")
        caption = date.fromisoformat(row["date"]).strftime("%d/%m/%Y")
        if not row["tracked"]:
            caption += "   ·   " + tr(self.language, "not_recorded")
        self.create_text(
            self.edge,
            18,
            text=caption,
            fill=self.palette["text"],
            anchor=self.anchor,
            font=("Segoe UI", -14, "bold"),
            tags="selection",
        )
        band = (self.bottom - self.top - 28) / 2
        for i, (bottom, scale, color) in enumerate(self.tracks):
            self.create_text(
                self.edge,
                bottom - band * 0.48,
                text=day_values(row)[i],
                fill=self.palette["text"],
                anchor=self.anchor,
                font=("Segoe UI", -20, "bold"),
                tags="selection",
            )
            if row["tracked"]:
                y = bottom - row[("steps", "water_l")[i]] * scale
                # Soft outer glow ring + crisp centered data point.
                self.create_oval(
                    x - 9,
                    y - 9,
                    x + 9,
                    y + 9,
                    fill="",
                    outline=blend_hex(self.palette["panel"], color, 0.45),
                    width=2,
                    tags="selection",
                )
                self.create_oval(
                    x - 5.5,
                    y - 5.5,
                    x + 5.5,
                    y + 5.5,
                    fill=self.palette["panel"],
                    outline=color,
                    width=2.8,
                    tags="selection",
                )
