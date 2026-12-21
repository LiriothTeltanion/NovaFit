"""A keyboard-operable week overview, scoped to the active local profile."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from datetime import date, timedelta
from statistics import mean
from tkinter import ttk
from typing import Any

from PIL import ImageTk

from .config import AppSettings
from .daily_view import daily_series, ink
from .horizon import surface
from .i18n import direction_for
from .models import HealthEntry
from .themes import accessible_text_color

COPY = {
    "en": {
        "week": "My week",
        "steps": "Steps",
        "water_l": "Water",
        "goal": "Daily goal",
        "no_data": "No entry yet",
        "add": "Add entry",
        "edit": "Edit entry",
        "previous": "Earlier",
        "next": "Later",
        "today": "Today",
        "average": "Daily average",
        "total": "Total",
        "summary": "Week in numbers",
        "days": "Days logged",
        "detail": "Open analytics",
        "gap": "—  No entry",
        "weekdays": "Mon Tue Wed Thu Fri Sat Sun",
    },
    "es": {
        "week": "Mi semana",
        "steps": "Pasos",
        "water_l": "Agua",
        "goal": "Meta diaria",
        "no_data": "Sin registro",
        "add": "Añadir registro",
        "edit": "Editar registro",
        "previous": "Anterior",
        "next": "Siguiente",
        "today": "Hoy",
        "average": "Media diaria",
        "total": "Total",
        "summary": "Resumen semanal",
        "days": "Días registrados",
        "detail": "Abrir análisis",
        "gap": "—  Sin registro",
        "weekdays": "Lun Mar Mié Jue Vie Sáb Dom",
    },
    "he": {
        "week": "השבוע שלי",
        "steps": "צעדים",
        "water_l": "מים",
        "goal": "יעד יומי",
        "no_data": "אין רישום",
        "add": "הוספת רישום",
        "edit": "עריכת רישום",
        "previous": "הקודם",
        "next": "הבא",
        "today": "היום",
        "average": "ממוצע יומי",
        "total": "סך הכול",
        "summary": "סיכום שבועי",
        "days": "ימים עם רישום",
        "detail": "פתיחת הניתוח",
        "gap": "—  אין רישום",
        "weekdays": "ב׳ ג׳ ד׳ ה׳ ו׳ שבת א׳",
    },
}


def week_values(rows: list[dict[str, Any]], metric: str) -> list[float | None]:
    """An explicitly logged zero contributes to the average. A missing day cannot."""
    return [row[metric] if row["tracked"] else None for row in rows]


def week_stats(values: list[float | None]) -> tuple[int, float | None, float | None]:
    logged = [value for value in values if value is not None]
    return (len(logged), sum(logged), mean(logged)) if logged else (0, None, None)


def window_end(today: date, offset: int) -> date:
    """Weeks count back from the device calendar. Never navigate into tomorrow."""
    return today - timedelta(days=7 * min(max(0, offset), (today.toordinal() - 7) // 7))


class WeekPanel(tk.Canvas):
    """Paint the scene once per resize. Keep native controls alive across selection changes."""

    def __init__(
        self,
        parent: ttk.Frame,
        language: str,
        on_edit: Callable[[date], None],
        on_analytics: Callable[[], None],
    ) -> None:
        super().__init__(parent, highlightthickness=0, width=1, height=1, background="#0b1d31")
        self.rtl = direction_for(language) == "rtl"
        self.copy = COPY.get(language, COPY["en"])
        self.offset = 0
        self.metric = "steps"
        self.day_index = 6
        self.entries: list[HealthEntry] = []
        self.palette: dict[str, str] = {}
        self.scene_key: tuple[object, ...] = ()
        self.buttons: dict[str, tk.Button] = {}
        self.pending: str | None = None
        self.dates: list[date] = []

        def control(name: str, command: Callable[[], None]) -> None:
            button = tk.Button(
                self,
                command=command,
                takefocus=True,
                cursor="hand2",
                relief="flat",
                borderwidth=0,
                highlightthickness=2,
                padx=0,
                pady=0,
            )
            self.buttons[name] = button
            button.bind("<Return>", lambda _event: button.invoke())

        for metric in ("steps", "water_l"):
            control(metric, lambda key=metric: self.select_metric(key))
        control("edit", lambda: on_edit(self.dates[self.day_index]))
        control("previous", lambda: self.change_week(1))
        control("today", lambda: self.change_week(0))
        control("next", lambda: self.change_week(-1))
        for i in range(7):
            control(str(i), lambda n=i: self.select(n))
            button = self.buttons[str(i)]
            button.bind("<Left>", lambda _event: self.shift(1 if self.rtl else -1))
            button.bind("<Right>", lambda _event: self.shift(-1 if self.rtl else 1))
            button.bind("<Home>", lambda _event: self.select(0, focus=True))
            button.bind("<End>", lambda _event: self.select(6, focus=True))
        control("detail", on_analytics)
        self.hit_boxes: list[tuple[float, float, float, float]] = []
        self.bind("<Button-1>", self._pick_day)
        self.bind("<Configure>", self._resize)
        self.bind("<Destroy>", self._cancel)

    def _pick_day(self, event: Any) -> None:
        for i, (a, b, top, bottom) in enumerate(self.hit_boxes):
            if min(a, b) <= event.x < max(a, b) and top <= event.y <= bottom:
                self.select(i, focus=True)
                return

    def _cancel(self, _event: Any) -> None:
        if self.pending:
            self.after_cancel(self.pending)
            self.pending = None

    def _resize(self, event: Any) -> None:
        self._cancel(event)
        self.pending = self.after(80, self._paint)

    def refresh(self, entries: list[HealthEntry], settings: AppSettings, palette: dict[str, str]) -> None:
        self.entries = entries
        self.settings = settings
        self.palette = palette
        self._update_days()

    def _update_days(self) -> None:
        self.end = window_end(date.today(), self.offset)
        self.rows = daily_series(self.entries, 7, self.end)
        self.dates = [date.fromisoformat(row["date"]) for row in self.rows]
        self._paint()

    def change_week(self, delta: int) -> None:
        self.offset = max(0, self.offset + delta) if delta else 0
        self.day_index = 6
        self._update_days()

    def select_metric(self, metric: str) -> None:
        self.metric = metric
        self._paint()

    def shift(self, delta: int) -> None:
        self.select(max(0, min(6, self.day_index + delta)), focus=True)

    def select(self, index: int, *, focus: bool = False) -> None:
        self.day_index = index
        if focus:
            self.buttons[str(index)].focus_set()
        self._paint()

    def _number(self, value: float | None, *, unit: bool = True) -> str:
        if value is None:
            return "—"
        if self.metric == "steps":
            return f"{value:,.0f}"
        suffix = " ל׳" if self.rtl else " L"
        return f"{value:.2f}" + (suffix if unit else "")

    def _paint(self) -> None:
        self._cancel(None)
        w, h = self.winfo_width(), self.winfo_height()
        if w < 600 or h < 375 or not self.palette:
            return
        p, msg = self.palette, self.copy
        key = (w, h, p["panel"], self.settings.reduce_motion or self.settings.theme == "contrast")
        self.delete("content")
        if key != self.scene_key:
            self.delete("scene")
            self.photo = ImageTk.PhotoImage(
                surface(
                    w,
                    h,
                    self.rtl,
                    p["panel"],
                    self.settings.reduce_motion or self.settings.theme == "contrast",
                ),
                master=self,
            )
            self.create_image(0, 0, anchor="nw", image=self.photo, tags="scene")
            self.scene_key = key
        compact = w < 930 or h < 645
        scale = min(h / 740, w / 1120, 1.32)
        small = max(12, round(14 * scale))
        regular = max(14, round(16 * scale))
        margin = max(14, w // 45)
        left = 2 * margin
        right = round(w * 0.68) - margin * 1.5
        summary = round(w * 0.68) + margin * 1.5
        edge = w - left
        floor = h - margin
        top = round(h * 0.45)
        inner = floor - top
        accent = p["accent"] if self.metric == "steps" else p["blue"]
        foreground = accessible_text_color(accent)
        muted = ink(p, "muted", "panel") if accessible_text_color(p["panel"]) == "#ffffff" else p["text"]
        text = p["text"]

        def x(a: float) -> float:
            return w - a if self.rtl else a

        def label(
            a: float,
            b: float,
            value: str,
            size: int,
            color: str = text,
            *,
            bold: bool = True,
            center: bool = False,
            end: bool = False,
        ) -> None:
            anchor = "center" if center else ("e" if end != self.rtl else "w")
            self.create_text(
                x(a),
                b,
                text=value,
                fill=color,
                tags="content",
                anchor=anchor,
                font=("Segoe UI", -size, "bold" if bold else "normal"),
            )

        def button(
            name: str,
            pos: float,
            y: float,
            width: float,
            caption: str = "",
            *,
            active: bool = False,
            hero: bool = False,
            disabled: bool = False,
        ) -> None:
            widget = self.buttons[name]
            background = accent if active else ("#173452" if hero else p["panel_alt"])
            color = foreground if active else ("#ffffff" if hero else text)
            widget.configure(
                text=caption or msg[name],
                font=("Segoe UI", -small, "bold"),
                background=background,
                foreground=color,
                activebackground=p["text"],
                activeforeground=p["panel"],
                highlightbackground=background,
                highlightcolor=color,
                disabledforeground=muted,
                state="disabled" if disabled else "normal",
            )
            widget.place(
                x=round(x(pos + width if self.rtl else pos)),
                y=round(y),
                anchor="w",
                width=round(width),
                height=max(33, round(39 * scale)),
            )

        # A live value, its target and the write action all refer to the same selected date.
        values = week_values(self.rows, self.metric)
        value = values[self.day_index]
        goal = self.settings.step_goal if self.metric == "steps" else self.settings.water_goal_l
        when = self.dates[self.day_index]
        day = msg["today"] if when == date.today() else msg["weekdays"].split()[when.weekday()]
        label(left, h * 0.07, f"{day}   /   {when:%d.%m.%Y}", regular, "#d4eaf7")
        label(
            left,
            h * 0.172,
            msg["no_data"] if value is None else self._number(value),
            round((50 if value is None else 78) * scale),
            "#ffffff",
        )
        ratio = "" if value is None else f"    ·    {value / goal:.0%}"
        label(
            left,
            h * 0.263,
            f"{msg[self.metric]}    /    {msg['goal']}  {self._number(goal)}{ratio}",
            regular,
            "#e4f1fc",
            bold=False,
        )
        length = w * 0.345
        for part, color in [(1, "#456278"), (min((value or 0) / goal, 1), accent)]:
            if part:
                self.create_line(
                    x(left),
                    h * 0.306,
                    x(left + part * length),
                    h * 0.306,
                    width=6,
                    fill=color,
                    capstyle="round",
                    tags="content",
                )
        size = max(79, round(101 * scale))
        button("steps", left, h * 0.38, size, active=self.metric == "steps", hero=True)
        button("water_l", left + size + 4, h * 0.38, size, active=self.metric == "water_l", hero=True)
        button(
            "edit",
            left + size * 2 + 21,
            h * 0.38,
            size * 1.58,
            msg["add" if value is None else "edit"],
            hero=True,
        )

        # A gap has neither a column nor a zero. Its date is still actionable and keyboard reachable.
        line_y = top + inner * 0.135
        label(left, line_y, msg["week"], max(18, round(25 * scale)))
        box = max(73, round(95 * scale))
        button(
            "previous",
            right - 3 * box - 8,
            line_y,
            box,
            disabled=window_end(date.today(), self.offset + 1) == self.end,
        )
        button("today", right - 2 * box - 4, line_y, box)
        button("next", right - box, line_y, box, disabled=not self.offset)
        label(
            left,
            top + inner * 0.266,
            f"{self.dates[0]:%d.%m.%Y}   –   {self.end:%d.%m.%Y}",
            small,
            muted,
            bold=False,
        )
        if None in values:
            label(right, top + inner * 0.266, msg["gap"], small, muted, end=True)
        floor_y = top + inner * 0.758
        ceiling = top + inner * 0.405
        gap = (right - left) / 7
        maximum = max([goal, *(v for v in values if v is not None)])
        self.hit_boxes.clear()
        for i, datum in enumerate(values):
            slot = left + i * gap
            middle = slot + gap / 2
            center_x = x(middle)
            chosen = i == self.day_index
            bar = max(10, int(gap * 0.30))
            level = floor_y - (datum or 0) / maximum * (floor_y - ceiling)
            if datum is not None:
                paint = accent if chosen else p["muted"]
                self.create_line(
                    center_x,
                    floor_y,
                    center_x,
                    min(floor_y - 2, level),
                    width=bar,
                    fill=paint,
                    tags="content",
                )
                if datum:
                    self.create_oval(
                        center_x - bar / 2,
                        level - bar / 3,
                        center_x + bar / 2,
                        level + bar / 3,
                        fill=paint,
                        outline="",
                        tags="content",
                    )
            label(
                middle,
                level - max(20, bar * 0.33 + 14),
                self._number(datum, unit=False),
                small,
                text,
                center=True,
            )
            caption = f"{msg['weekdays'].split()[self.dates[i].weekday()]} {self.dates[i].day}"
            button(str(i), slot + 2, top + inner * 0.875, gap - 4, caption, active=chosen)
            self.hit_boxes.append((x(slot), x(slot + gap), ceiling - 30, floor_y + 4))
        self.create_line(x(left), floor_y, x(right), floor_y, fill=p["border"], tags="content")

        label(summary, line_y, msg["summary"], max(16, round(21 * scale)))
        count, total, average = week_stats(values)
        label(summary, top + inner * 0.295, msg["average"], regular, muted, bold=False)
        label(summary, top + inner * 0.42, self._number(average), max(27, round(40 * scale)))
        for n, (key_name, amount) in enumerate([("days", f"{count} / 7"), ("total", self._number(total))]):
            line_y = top + inner * (0.596 + 0.11 * n)
            label(summary, line_y, msg[key_name], small if compact else regular, muted, bold=False)
            label(edge, line_y, amount, small if compact else regular, text, end=True)
        button("detail", summary, top + inner * 0.875, edge - summary, active=True)
