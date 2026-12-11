"""Daily overview for the desktop app. Uses only the active profile's local rows."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping
from datetime import date
from tkinter import ttk
from typing import Any

from PIL import Image, ImageDraw, ImageTk

from .analytics import build_daily_series
from .config import AppSettings
from .i18n import direction_for, tr
from .models import HealthEntry
from .themes import contrast_ratio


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
    """Supersample the small rings to avoid jagged Windows canvas arcs."""
    image = Image.new("RGBA", (248, 248))
    pen = ImageDraw.Draw(image)
    box = (8, 8, 239, 239)
    pen.ellipse(box, outline=base, width=23)
    if ratio:
        pen.arc(box, -90, -90 + min(1, ratio) * 360, fill=color, width=23)
    return image.resize((62, 62), Image.Resampling.LANCZOS)


class TodayStrip(ttk.Frame):
    """Two independent goal gauges with text equivalents and one native action."""

    def __init__(self, master: tk.Misc, language: str, open_today: Callable[[], None]) -> None:
        super().__init__(master, style="Card.TFrame", padding=(17, 13))
        self.language = language
        rtl = direction_for(language) == "rtl"
        anchor = "e" if rtl else "w"
        self._side = "right" if rtl else "left"
        date_block = ttk.Frame(self, style="Card.TFrame")
        date_block.grid(row=0, column=3 if rtl else 0, sticky=anchor, padx=6)
        ttk.Label(
            date_block, text=tr(language, "today"), style="CardValue.TLabel", font=("Segoe UI", -26, "bold")
        ).pack(anchor=anchor)
        self.date_label = ttk.Label(date_block, style="CardTitle.TLabel", font=("Segoe UI", -13))
        self.date_label.pack(anchor=anchor)
        self.gauges = []
        self._rings: list[ImageTk.PhotoImage] = []
        for index in range(2):
            col = 2 - index if rtl else 1 + index
            self.columnconfigure(col, weight=1, uniform="goals")
            block = ttk.Frame(self, style="Card.TFrame")
            block.grid(row=0, column=col)
            dial = tk.Canvas(block, width=62, height=62, highlightthickness=0, borderwidth=0)
            dial.pack(side=self._side, padx=9)
            values = ttk.Frame(block, style="Card.TFrame")
            values.pack(side=self._side)
            label = ttk.Label(values, style="CardTitle.TLabel", font=("Segoe UI", -13))
            label.pack(anchor=anchor)
            reading = ttk.Label(values, style="CardValue.TLabel", font=("Segoe UI", -24, "bold"))
            reading.pack(anchor=anchor)
            self.gauges.append((dial, label, reading))
        self.action = ttk.Button(self, command=open_today, style="Accent.TButton")
        self.action.grid(row=0, column=0 if rtl else 3, padx=6)

    def update_today(self, row: Mapping[str, Any], settings: AppSettings, palette: Mapping[str, str]) -> None:
        self.action.configure(text=tr(self.language, "edit_today" if row["tracked"] else "add_today"))
        self.date_label.configure(text=date.fromisoformat(row["date"]).strftime("%d/%m/%Y"))
        goals = (settings.step_goal, settings.water_goal_l)
        self._rings.clear()
        for i, (dial, label, reading) in enumerate(self.gauges):
            key = ("steps", "water_l")[i]
            color = ink(palette, ("accent", "blue")[i])
            label.configure(
                text=goal_caption(self.language, ("step_goal", "water_goal")[i], goals[i], water=bool(i)),
                foreground=ink(palette, "muted"),
            )
            reading.configure(text=day_values(row)[i], foreground=palette["text"])
            ratio = row[key] / goals[i] if row["tracked"] else None
            dial.configure(background=palette["panel_alt"])
            dial.delete("all")
            ring = ImageTk.PhotoImage(gauge_image(ratio, palette["border"], color), master=self)
            self._rings.append(ring)
            dial.create_image(31, 31, image=ring)
            percent = "—" if ratio is None else f"{ratio:.0%}"
            dial.create_text(
                31, 31, text=percent, font=("Segoe UI", -12 if len(percent) < 5 else -10, "bold"), fill=color
            )


class DayChart(tk.Canvas):
    """Read two aligned series by pointer or keyboard without rerendering a report."""

    def __init__(self, master: tk.Misc, language: str) -> None:
        super().__init__(master, width=1, height=1, highlightthickness=2, borderwidth=0, takefocus=1)
        self.language = language
        self.rtl = direction_for(language) == "rtl"
        self.rows: list[dict[str, Any]] = []
        self.selected = 0
        self.has_values = False
        self.bind("<Configure>", lambda _event: self.draw())
        self.bind("<Motion>", self._point)
        self.bind("<Button-1>", self._click)
        for key in ("Left", "Right", "Home", "End"):
            self.bind(f"<{key}>", self._key)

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
            highlightbackground=palette["panel"],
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
        if not self.has_values:
            key = "empty_range" if self.has_history else "empty_chart"
            self.create_text(
                width / 2,
                height / 2 - 18,
                text=tr(self.language, key),
                fill=palette["text"],
                font=("Segoe UI", -23, "bold"),
            )
            self.create_text(
                width / 2,
                height / 2 + 16,
                text=tr(self.language, key + "_body"),
                fill=self.muted,
                font=("Segoe UI", -14),
                width=width - 60,
                justify="center",
            )
            return
        self.edge = width - 12 if self.rtl else 12
        self.anchor = "e" if self.rtl else "w"
        self.left = 26 if self.rtl else 137
        right = width - (137 if self.rtl else 26)
        self.spacing = (right - self.left) / (len(self.rows) - 1)
        self.top, self.bottom = 47, height - 35
        self.tracks = []
        # Only the static plot is supersampled. Cursor movement updates a handful of Tk items.
        scale_factor = 3
        plot = Image.new("RGBA", (width * scale_factor, height * scale_factor))
        pen = ImageDraw.Draw(plot)
        self.create_text(
            12 if self.rtl else width - 12,
            15,
            anchor="w" if self.rtl else "e",
            text=tr(self.language, "chart_instruction"),
            fill=self.muted,
            font=("Segoe UI", -12),
        )
        for i, key in enumerate(("steps", "water_l")):
            color = ink(palette, ("accent", "blue")[i], "panel")
            band = (self.bottom - self.top - 25) / 2
            top = self.top + i * (band + 25)
            bottom = top + band
            peak = max(self.goals[i], max(row[key] for row in self.rows))
            scale = band * 0.92 / peak
            goal_y = bottom - self.goals[i] * scale
            self.tracks.append((bottom, scale, color))
            self.create_text(
                self.edge,
                top + 4,
                text=tr(self.language, ("steps", "water_name")[i]),
                anchor=self.anchor,
                fill=color,
                font=("Segoe UI", -14, "bold"),
            )
            goal_text = goal_caption(self.language, "goal_marker", self.goals[i], water=bool(i))
            self.create_text(
                self.edge,
                bottom - 8,
                text=goal_text,
                anchor=self.anchor,
                fill=self.muted,
                font=("Segoe UI", -12),
            )
            self.create_line(self.left - 5, bottom, right + 5, bottom, fill=palette["border"])
            self.create_line(
                self.left - 5, (top + bottom) / 2, right + 5, (top + bottom) / 2, fill=palette["panel_alt"]
            )
            previous = None
            for idx, row in enumerate(self.rows):
                # A missing log leaves a gap. Do not draw a drop to zero or connect across it.
                if not row["tracked"]:
                    previous = None
                    continue
                x = round(self._x(idx) * scale_factor)
                baseline = round(bottom * scale_factor)
                y = round((bottom - row[key] * scale) * scale_factor)
                if i == 0:
                    if previous is not None:
                        x0, y0 = previous
                        pen.polygon((x0, baseline, x0, y0, x, y, x, baseline), fill=palette["panel_alt"])
                        pen.line((x0, y0, x, y), fill=color, width=8 if self.spacing >= 9 else 5)
                    if self.spacing > 11 or previous is None:
                        pen.ellipse((x - 9, y - 9, x + 9, y + 9), fill=color)
                    previous = x, y
                else:
                    radius = min(12, max(1, round(self.spacing * 0.66)))
                    half = max(1, min(39, round(self.spacing * 0.85)))
                    top_y = min(y, baseline - 5)
                    pen.rounded_rectangle((x - half, top_y, x + half, baseline), radius=radius, fill=color)
            self.create_line(
                self.left - 5, goal_y, right + 5, goal_y, fill=self.muted, dash=(6, 5), tags="goal"
            )
        self._plot = ImageTk.PhotoImage(plot.resize((width, height), Image.Resampling.LANCZOS), master=self)
        self.create_image(0, 0, anchor="nw", image=self._plot)
        self.tag_raise("goal")
        ticks = min(len(self.rows), max(3, round((right - self.left) / 110)))
        for i in range(ticks):
            idx = round(i * (len(self.rows) - 1) / (ticks - 1))
            label = date.fromisoformat(self.rows[idx]["date"]).strftime("%d/%m")
            self.create_text(self._x(idx), height - 15, fill=self.muted, text=label, font=("Segoe UI", -12))
        self._cursor()

    def _cursor(self) -> None:
        if not hasattr(self, "tracks"):
            return
        self.delete("selection")
        row = self.rows[self.selected]
        x = self._x(self.selected)
        self.create_line(x, self.top - 5, x, self.bottom + 3, fill=self.muted, tags="selection")
        caption = date.fromisoformat(row["date"]).strftime("%d/%m/%Y")
        if not row["tracked"]:
            caption += "    " + tr(self.language, "not_recorded")
        self.create_text(
            self.edge,
            15,
            text=caption,
            fill=self.palette["text"],
            anchor=self.anchor,
            font=("Segoe UI", -15, "bold"),
            tags="selection",
        )
        for i, (bottom, scale, color) in enumerate(self.tracks):
            self.create_text(
                self.edge,
                bottom - (self.bottom - self.top - 25) / 4,
                text=day_values(row)[i],
                fill=self.palette["text"],
                anchor=self.anchor,
                font=("Segoe UI", -21, "bold"),
                tags="selection",
            )
            if row["tracked"]:
                y = bottom - row[("steps", "water_l")[i]] * scale
                self.create_oval(
                    x - 6,
                    y - 6,
                    x + 6,
                    y + 6,
                    fill=self.palette["panel"],
                    outline=color,
                    width=3,
                    tags="selection",
                )
