"""A keyboard-operable Negev training journal week overview, scoped to the active local profile."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from datetime import date, timedelta
from statistics import mean
from tkinter import ttk
from typing import Any

from PIL import Image, ImageDraw, ImageTk

from .config import AppSettings
from .daily_view import daily_series, ink
from .horizon import surface
from .i18n import direction_for
from .icon_factory import IconFactory
from .models import HealthEntry
from .themes import accessible_text_color, blend_hex, hex_to_rgb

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
        "goal_days": "Goals met",
        "trend_14d": "14-day rhythm",
        "vs_prev": "vs prior week",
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
        "goal_days": "Metas cumplidas",
        "trend_14d": "Ritmo de 14 días",
        "vs_prev": "frente a semana previa",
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
        "goal_days": "ימים ביעד",
        "trend_14d": "קצב 14 ימים",
        "vs_prev": "מול השבוע הקודם",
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


def _render_week_bars(
    width: int,
    height: int,
    values: list[float | None],
    goal: float,
    selected: int,
    *,
    rtl: bool,
    accent: str,
    bar_muted: str,
    goal_line: str,
    selected_glow: str,
) -> Image.Image:
    """Render supersampled rounded bars and a quiet goal guideline."""
    scale = 3
    w, h = max(60, width) * scale, max(40, height) * scale
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image, "RGBA")
    top_pad = 12 * scale
    bottom_pad = 6 * scale
    floor_y = h - bottom_pad
    usable_h = max(12 * scale, floor_y - top_pad)
    maximum = max([goal, *(v for v in values if v is not None)]) or 1.0
    goal_y = floor_y - (goal / maximum) * usable_h

    # Subtle dashed goal reference line across the seven-day lane.
    goal_rgb = hex_to_rgb(goal_line)
    dash = 7 * scale
    gap_dash = 6 * scale
    cursor_x = 0
    while cursor_x < w:
        pen.line(
            (cursor_x, goal_y, min(w, cursor_x + dash), goal_y),
            fill=(*goal_rgb, 145),
            width=max(2, scale),
        )
        cursor_x += dash + gap_dash

    slot_w = w / 7
    bar_w = max(12 * scale, min(36 * scale, round(slot_w * 0.36)))
    radius = max(4 * scale, bar_w // 2)
    accent_rgb = hex_to_rgb(accent)
    muted_rgb = hex_to_rgb(bar_muted)
    glow_rgb = hex_to_rgb(selected_glow)

    for index, datum in enumerate(values):
        visual_index = 6 - index if rtl else index
        slot_left = visual_index * slot_w
        cx = slot_left + slot_w / 2
        chosen = index == selected

        if chosen:
            # Quiet luminous column wash behind the active day.
            wash_half = slot_w * 0.38
            pen.rounded_rectangle(
                (cx - wash_half, top_pad - 6 * scale, cx + wash_half, floor_y),
                radius=10 * scale,
                fill=(*glow_rgb, 28),
            )

        if datum is None:
            # Missing day: understated hollow marker on baseline, never a zero bar.
            marker_w = max(8 * scale, bar_w * 0.34)
            pen.rounded_rectangle(
                (cx - marker_w, floor_y - 3 * scale, cx + marker_w, floor_y),
                radius=2 * scale,
                fill=(*muted_rgb, 95),
            )
            continue

        bar_h = (datum / maximum) * usable_h
        if datum == 0:
            cap_h = max(4 * scale, 4 * scale)
            pen.rounded_rectangle(
                (cx - bar_w / 2, floor_y - cap_h, cx + bar_w / 2, floor_y),
                radius=2 * scale,
                fill=(*accent_rgb, 235) if chosen else (*muted_rgb, 190),
            )
            continue

        top_y = min(floor_y - max(6 * scale, radius), floor_y - bar_h)
        fill_rgba = (*accent_rgb, 245) if chosen else (*muted_rgb, 200 if datum >= goal else 145)
        pen.rounded_rectangle(
            (cx - bar_w / 2, top_y, cx + bar_w / 2, floor_y),
            radius=min(radius, max(2 * scale, int((floor_y - top_y) / 2))),
            fill=fill_rgba,
        )
        if chosen:
            # Subtle specular highlight rim along the top of the selected bar.
            pen.rounded_rectangle(
                (cx - bar_w / 2, top_y, cx + bar_w / 2, floor_y),
                radius=min(radius, max(2 * scale, int((floor_y - top_y) / 2))),
                outline=(245, 252, 255, 115),
                width=max(2, scale // 2),
            )

    return image.resize((max(60, width), max(40, height)), Image.Resampling.LANCZOS)


def _render_sparkline(
    width: int,
    height: int,
    values: list[float | None],
    goal: float,
    *,
    rtl: bool,
    accent: str,
    goal_color: str,
) -> Image.Image:
    """Render a quiet 14-day real-data activity trend line without bridging missing days."""
    scale = 3
    w, h = max(80, width) * scale, max(28, height) * scale
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image, "RGBA")
    pad_x = 8 * scale
    pad_y = 7 * scale
    inner_w = max(10 * scale, w - pad_x * 2)
    inner_h = max(10 * scale, h - pad_y * 2)
    floor_y = h - pad_y
    logged = [v for v in values if v is not None]
    if not logged:
        return image.resize((max(80, width), max(28, height)), Image.Resampling.LANCZOS)

    peak = max(goal, max(logged)) or 1.0
    goal_y = floor_y - (goal / peak) * inner_h
    goal_rgb = hex_to_rgb(goal_color)
    for dash_x in range(pad_x, w - pad_x, 10 * scale):
        pen.line((dash_x, goal_y, min(w - pad_x, dash_x + 5 * scale), goal_y), fill=(*goal_rgb, 110), width=scale)

    count = max(2, len(values))
    step_x = inner_w / (count - 1)
    accent_rgb = hex_to_rgb(accent)
    prev: tuple[float, float] | None = None
    last_point: tuple[float, float] | None = None

    for idx, val in enumerate(values):
        if val is None:
            prev = None
            continue
        visual_idx = (len(values) - 1 - idx) if rtl else idx
        px = pad_x + visual_idx * step_x
        py = floor_y - (val / peak) * inner_h
        if prev is not None:
            x0, y0 = prev
            pen.polygon((x0, floor_y, x0, y0, px, py, px, floor_y), fill=(*accent_rgb, 42))
            pen.line((x0, y0, px, py), fill=(*accent_rgb, 235), width=max(2, round(2.2 * scale)))
        else:
            r = 2.6 * scale
            pen.ellipse((px - r, py - r, px + r, py + r), fill=(*accent_rgb, 220))
        prev = (px, py)
        last_point = (px, py)

    if last_point is not None:
        lx, ly = last_point
        r_outer = 4.6 * scale
        r_inner = 2.6 * scale
        pen.ellipse((lx - r_outer, ly - r_outer, lx + r_outer, ly + r_outer), fill=(*accent_rgb, 70))
        pen.ellipse((lx - r_inner, ly - r_inner, lx + r_inner, ly + r_inner), fill=(*accent_rgb, 255))

    return image.resize((max(80, width), max(28, height)), Image.Resampling.LANCZOS)


class WeekPanel(tk.Canvas):
    """Paint the coastal dusk-to-sunrise journal once per resize; keep native controls responsive."""

    def __init__(
        self,
        parent: ttk.Frame,
        language: str,
        on_edit: Callable[[date], None],
        on_analytics: Callable[[], None],
    ) -> None:
        super().__init__(parent, highlightthickness=0, width=1, height=1, background="#08121c")
        self.language = language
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
        self._series_14: list[dict[str, Any]] = []
        self._icons = IconFactory(self)
        self._canvas_icons: list[Any] = []
        self._bars_photo: Any = None
        self._spark_photo: Any = None
        self._icon_palette_key: tuple[str, ...] = ()

        def control(name: str, command: Callable[[], None]) -> None:
            button = tk.Button(
                self,
                command=command,
                takefocus=True,
                cursor="hand2",
                relief="flat",
                borderwidth=0,
                highlightthickness=2,
                padx=6,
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
        self.bind("<Destroy>", self._on_destroy)

    def _pick_day(self, event: Any) -> None:
        for i, (a, b, top, bottom) in enumerate(self.hit_boxes):
            if min(a, b) <= event.x < max(a, b) and top <= event.y <= bottom:
                self.select(i, focus=True)
                return

    def _cancel(self, _event: Any) -> None:
        if self.pending:
            try:
                self.after_cancel(self.pending)
            except tk.TclError:
                pass
            self.pending = None

    def _on_destroy(self, event: Any) -> None:
        if event.widget is not self:
            return
        self._cancel(event)
        self._icons.clear()
        self._canvas_icons.clear()

    def _resize(self, event: Any) -> None:
        self._cancel(event)
        self.pending = self.after(75, self._paint)

    def refresh(self, entries: list[HealthEntry], settings: AppSettings, palette: dict[str, str]) -> None:
        self.entries = entries
        self.settings = settings
        self.palette = palette
        palette_key = (palette["accent"], palette["accent_alt"], palette["blue"], palette["panel"])
        if palette_key != self._icon_palette_key:
            self._icons.clear()
            self._icon_palette_key = palette_key
        self.configure(background=palette["bg"])
        self._update_days()

    def _update_days(self) -> None:
        self.end = window_end(date.today(), self.offset)
        self._series_14 = daily_series(self.entries, 14, self.end)
        self.rows = self._series_14[7:]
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

    def _week_delta_pct(self, current_avg: float | None) -> float | None:
        """Compute genuine week-over-week average delta when both weeks have logged data."""
        if current_avg is None or len(self._series_14) < 14:
            return None
        prior_values = week_values(self._series_14[:7], self.metric)
        _prior_count, _prior_total, prior_avg = week_stats(prior_values)
        if prior_avg is None or prior_avg <= 0:
            return None
        return ((current_avg - prior_avg) / prior_avg) * 100.0

    def _paint(self) -> None:
        self._cancel(None)
        w, h = self.winfo_width(), self.winfo_height()
        if w < 460 or h < 310 or not self.palette:
            return
        p, msg = self.palette, self.copy
        opaque = self.settings.reduce_motion or self.settings.theme == "contrast"
        key = (w, h, p["panel"], opaque)
        self.delete("content")
        self._canvas_icons.clear()
        if key != self.scene_key:
            self.delete("scene")
            self.photo = ImageTk.PhotoImage(
                surface(w, h, self.rtl, p["panel"], opaque),
                master=self,
            )
            self.create_image(0, 0, anchor="nw", image=self.photo, tags="scene")
            self.scene_key = key

        compact = w < 900 or h < 610
        scale = min(h / 740, w / 1140, 1.28)
        xs_font = max(11, round(12 * scale))
        small = max(12, round(13.5 * scale))
        regular = max(13, round(15 * scale))

        margin = max(14, w // 45)
        split = round(w * 0.68)
        panel_pad_x = max(18, round(24 * scale))
        left_card_x0 = margin
        left_card_x1 = split - margin // 2
        right_card_x0 = split + margin // 2
        right_card_x1 = w - margin

        left = left_card_x0 + panel_pad_x
        right = left_card_x1 - panel_pad_x
        summary = right_card_x0 + panel_pad_x
        edge = right_card_x1 - panel_pad_x
        floor = h - margin
        top = round(h * 0.45)
        inner = floor - top

        accent = p["accent"] if self.metric == "steps" else p["blue"]
        sunrise_accent = p["accent_alt"]
        foreground = accessible_text_color(accent)
        is_dark_panel = accessible_text_color(p["panel"]) == "#ffffff"
        muted = ink(p, "muted", "panel") if is_dark_panel else p["text"]
        text = p["text"]
        hairline = blend_hex(p["panel"], p["border"], 0.65)
        hero_surface = "#13293f" if not opaque else p["panel_alt"]
        hero_surface_border = "#2d4c6b" if not opaque else p["border"]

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

        def icon_palette_for(bg_hex: str, active: bool) -> dict[str, str]:
            if active:
                return {
                    **p,
                    "accent": foreground,
                    "accent_alt": foreground,
                    "blue": foreground,
                    "muted": foreground,
                    "text": foreground,
                    "panel_alt": accent,
                    "border": accent,
                }
            return {
                **p,
                "panel_alt": bg_hex,
            }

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
            icon_name: str | None = None,
            height_scale: float = 1.0,
        ) -> None:
            widget = self.buttons[name]
            background = accent if active else (hero_surface if hero else blend_hex(p["panel"], p["panel_alt"], 0.78))
            color = foreground if active else accessible_text_color(background)
            border_color = accent if active else (hero_surface_border if hero else hairline)
            # A bevel on the platform-native control, never an image-only button.
            hover_background = blend_hex(background, color, .11)
            photo_icon: Any = ""
            if icon_name and width >= 94:
                icon_size = 16 if compact else 18
                photo_icon = self._icons.get(
                    icon_name,
                    icon_palette_for(background, active),
                    icon_size,
                    state="muted" if disabled else "default",
                )
            widget.configure(
                padx=0 if compact and width < 80 else 6,
                text=(" " + (caption or msg[name])) if photo_icon else (caption or msg[name]),
                image=photo_icon,
                compound="right" if self.rtl else "left",
                font=("Segoe UI", -small, "bold"),
                background=background,
                foreground=color,
                activebackground=hover_background,
                activeforeground=accessible_text_color(hover_background),
                highlightbackground=border_color,
                highlightcolor=accent if not active else color,
                disabledforeground=blend_hex(background, color, .68),
                state="disabled" if disabled else "normal",
            )
            widget.place(
                x=round(x(pos + width if self.rtl else pos)),
                y=round(y),
                anchor="w",
                width=round(width),
                height=max(32, round(38 * scale * height_scale)),
            )

        # ---- HERO: Instrumented Negev reading with real trend context ----
        values = week_values(self.rows, self.metric)
        count, total, average = week_stats(values)
        delta_pct = self._week_delta_pct(average)
        value = values[self.day_index]
        goal = self.settings.step_goal if self.metric == "steps" else self.settings.water_goal_l
        when = self.dates[self.day_index]
        day = msg["today"] if when == date.today() else msg["weekdays"].split()[when.weekday()]

        # Quiet vector icon + eyebrow date line.
        hero_icon_size = 18 if compact else 20
        hero_icon_pal = {**p, "accent": accent, "accent_alt": sunrise_accent, "blue": p["blue"], "muted": "#d5e7f5", "text": "#ffffff"}
        hero_metric_icon = self._icons.get(self.metric, hero_icon_pal, hero_icon_size, state="default")
        self._canvas_icons.append(hero_metric_icon)
        self.create_image(
            x(left + hero_icon_size / 2),
            h * 0.068,
            image=hero_metric_icon,
            tags="content",
        )
        label(
            left + hero_icon_size + 10,
            h * 0.068,
            f"{day}   ·   {when:%d.%m.%Y}",
            regular,
            "#d7eaf8",
            bold=False,
        )

        # Primary display figure (tabular clarity, calm proportions).
        hero_num = msg["no_data"] if value is None else self._number(value)
        label(
            left,
            h * 0.168,
            hero_num,
            max(28, round((46 if value is None else 70) * scale)),
            "#ffffff",
        )

        # Quiet goal + real progress caption.
        ratio_text = "" if value is None else f"   ·   {value / goal:.0%}"
        delta_suffix = ""
        if delta_pct is not None and not compact:
            # Keep the sign with its numeral between right-to-left words.
            delta = f"{delta_pct:+.0f}%"
            if self.rtl:
                delta = f"\u200e{delta}\u200e"
            delta_suffix = f"   ·   {delta} {msg['vs_prev']}"
        label(
            left,
            h * 0.256,
            f"{msg[self.metric]}   /   {msg['goal']} {self._number(goal)}{ratio_text}{delta_suffix}",
            small if compact else regular,
            "#dcecf9",
            bold=False,
        )

        # Brushed route-progress instrument, independent of landscape art.
        bar_len = min(w * 0.36, left_card_x1 - left)
        bar_y = h * 0.304
        ratio = min((value or 0) / goal, 1.0) if goal else 0.0
        self.create_line(
            x(left),
            bar_y,
            x(left + bar_len),
            bar_y,
            width=7,
            fill="#274058",
            capstyle="round",
            tags="content",
        )
        # Calibrated quarter marks around the progress strip, not extra data.
        for part in (0,.25,.5,.75,1):
            tick = x(left + part*bar_len)
            self.create_line(tick,bar_y-7,tick,bar_y-5,fill="#bdd3e9",width=1,tags="content")
        if ratio > 0:
            bar_fill = p["success"] if (value or 0) >= goal else accent
            self.create_line(
                x(left),
                bar_y,
                x(left + ratio * bar_len),
                bar_y,
                width=7,
                fill=bar_fill,
                capstyle="round",
                tags="content",
            )

        # Action pill row with distinctive vector icons.
        available_hero = max(180, w - left - margin - 24)
        pill_w = min(max(92, round(112 * scale)), round(available_hero * .27))
        edit_w = min(max(132, round(160 * scale)), available_hero - 2*pill_w)
        hero_btn_y = h * 0.376
        button(
            "steps",
            left,
            hero_btn_y,
            pill_w,
            active=self.metric == "steps",
            hero=True,
            icon_name="steps",
        )
        button(
            "water_l",
            left + pill_w + 8,
            hero_btn_y,
            pill_w,
            active=self.metric == "water_l",
            hero=True,
            icon_name="water",
        )
        button(
            "edit",
            left + pill_w * 2 + 24,
            hero_btn_y,
            edit_w,
            msg["add" if value is None else "edit"],
            hero=True,
            icon_name="add" if value is None else "edit",
        )

        # ---- LEFT FROSTED PANEL: 7-day cadence chart ----
        header_y = top + inner * 0.125
        label(left, header_y, msg["week"], max(17, round(23 * scale)))
        pager_w = min(max(66, round(86 * scale)), max(40, round((right-left-90)/3)))
        button(
            "previous",
            right - 3 * pager_w - 10,
            header_y,
            pager_w,
            disabled=window_end(date.today(), self.offset + 1) == self.end,
            height_scale=0.88,
        )
        button("today", right - 2 * pager_w - 5, header_y, pager_w, height_scale=0.88)
        button("next", right - pager_w, header_y, pager_w, disabled=not self.offset, height_scale=0.88)

        sub_y = top + inner * 0.235
        label(
            left,
            sub_y,
            f"{self.dates[0]:%d.%m.%Y}   –   {self.end:%d.%m.%Y}",
            xs_font,
            muted,
            bold=False,
        )
        if None in values:
            label(right, sub_y, msg["gap"], xs_font, muted, bold=False, end=True)

        # Subtle divider below header.
        self.create_line(
            x(left),
            top + inner * 0.295,
            x(right),
            top + inner * 0.295,
            fill=hairline,
            tags="content",
        )

        ceiling = top + inner * 0.37
        floor_y = top + inner * 0.765
        chart_w = max(60, round(right - left))
        chart_h = max(44, round(floor_y - ceiling))
        bars_img = _render_week_bars(
            chart_w,
            chart_h,
            values,
            goal,
            self.day_index,
            rtl=self.rtl,
            accent=accent,
            bar_muted=blend_hex(p["muted"], p["panel_alt"], 0.12),
            goal_line=blend_hex(p["border"], sunrise_accent, 0.48),
            selected_glow=accent,
        )
        self._bars_photo = ImageTk.PhotoImage(bars_img, master=self)
        self.create_image(
            round(w - right if self.rtl else left),
            round(ceiling),
            anchor="nw",
            image=self._bars_photo,
            tags="content",
        )

        gap = (right - left) / 7
        maximum = max([goal, *(v for v in values if v is not None)]) or 1.0
        usable_h = max(12.0, (floor_y - 6) - (ceiling + 12))
        self.hit_boxes.clear()
        for i, datum in enumerate(values):
            slot = left + i * gap
            middle = slot + gap / 2
            chosen = i == self.day_index
            if datum is None:
                val_y = floor_y - 18
            else:
                bar_top = (floor_y - 6) - (datum / maximum) * usable_h
                val_y = max(ceiling + 4, bar_top - 14)
            label(
                middle,
                val_y,
                self._number(datum, unit=False),
                xs_font if compact else small,
                text if chosen else muted,
                bold=chosen,
                center=True,
            )
            caption = f"{msg['weekdays'].split()[self.dates[i].weekday()]} {self.dates[i].day}"
            button(str(i), slot + 3, top + inner * 0.878, gap - 6, caption, active=chosen, height_scale=0.92)
            self.hit_boxes.append((x(slot), x(slot + gap), ceiling - 16, floor_y + 6))

        self.create_line(x(left), floor_y, x(right), floor_y, fill=hairline, tags="content")

        # ---- RIGHT FROSTED PANEL: Journal summary + real 14-day sparkline ----
        journal_icon = self._icons.get("journal", p, 18 if compact else 20, state="default")
        self._canvas_icons.append(journal_icon)
        self.create_image(x(summary + 10), header_y, image=journal_icon, tags="content")
        label(summary + 26, header_y, msg["summary"], max(15, round(19 * scale)))
        self.create_line(
            x(summary),
            top + inner * 0.21,
            x(edge),
            top + inner * 0.21,
            fill=hairline,
            tags="content",
        )

        label(summary, top + inner * 0.275, msg["average"], xs_font if compact else small, muted, bold=False)
        label(summary, top + inner * 0.375, self._number(average), max(24, round(36 * scale)))
        if delta_pct is not None:
            delta_color = ink(p, "success" if delta_pct >= 0 else "accent_alt", "panel")
            label(
                edge,
                top + inner * 0.375,
                f"{delta_pct:+.0f}%",
                small,
                delta_color,
                bold=True,
                end=True,
            )

        # Quiet embedded 14-day real trend sparkline (zero fabrication on empty profiles).
        spark_top = top + inner * 0.455
        spark_h = max(30, round(inner * 0.145))
        spark_w = max(80, round(edge - summary))
        values_14 = week_values(self._series_14, self.metric)
        if any(v is not None for v in values_14):
            label(summary, spark_top - 4, msg["trend_14d"], xs_font, muted, bold=False)
            spark_img = _render_sparkline(
                spark_w,
                spark_h,
                values_14,
                goal,
                rtl=self.rtl,
                accent=accent,
                goal_color=blend_hex(p["border"], sunrise_accent, 0.45),
            )
            self._spark_photo = ImageTk.PhotoImage(spark_img, master=self)
            self.create_image(
                round(w - edge if self.rtl else summary),
                round(spark_top + 6),
                anchor="nw",
                image=self._spark_photo,
                tags="content",
            )

        goal_hits = sum(1 for v in values if v is not None and v >= goal)
        stats_rows = [
            ("days", f"{count} / 7"),
            ("goal_days", f"{goal_hits} / 7" if count else "—"),
            ("total", self._number(total)),
        ]
        row_start = top + inner * (0.646 if compact else 0.655)
        row_step = inner * (0.064 if compact else 0.068)
        self.create_line(x(summary), row_start - inner * 0.036, x(edge), row_start - inner * 0.036, fill=hairline, tags="content")
        for n, (key_name, amount) in enumerate(stats_rows):
            ry = row_start + row_step * n
            label(summary, ry, msg[key_name], xs_font if compact else small, muted, bold=False)
            label(edge, ry, amount, xs_font if compact else small, text, bold=True, end=True)

        button(
            "detail",
            summary,
            top + inner * 0.878,
            edge - summary,
            active=True,
            icon_name="dashboard",
            height_scale=0.95,
        )
