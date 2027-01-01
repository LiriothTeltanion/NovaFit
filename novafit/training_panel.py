"""
Module: training panel
Purpose: Log training sessions and show the weekly picture (minutes, streak,
    WHO reference and recent sessions) inside the Tkinter command center.
Author: Kevin "Lirioth" Cusnir
Date: 2026-10-19 | TZ: Asia/Jerusalem
Notes: Descriptive only; the bar geometry is a pure function so it is testable headless.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Literal

from .i18n import direction_for, tr
from .icon_factory import IconFactory
from .themes import blend_hex
from .themes import accessible_text_color
from .workouts import (
    REFERENCE_WEEKLY_MINUTES,
    WORKOUT_KINDS,
    TrainingSnapshot,
    TrainingWeek,
    WorkoutSession,
    WorkoutStore,
    build_training_snapshot,
    export_workouts_csv,
)


@dataclass(frozen=True, slots=True)
class BarGeometry:
    """Pixel geometry for one weekly bar."""

    week: TrainingWeek
    x0: float
    y0: float
    x1: float
    y1: float
    current: bool


def weekly_bar_layout(
    weeks: Sequence[TrainingWeek],
    width: int,
    height: int,
    *,
    reference: int = REFERENCE_WEEKLY_MINUTES,
    padding: int = 28,
) -> tuple[tuple[BarGeometry, ...], float]:
    """Return bar rectangles and the y position of the reference line.

    The scale always includes the reference so a quiet week still shows how
    far the 150-minute line is, and bars never overflow the canvas.

    Example:
        >>> bars, line = weekly_bar_layout([], 400, 200)
        >>> bars, round(line)
        ((), 28)
    """
    usable_width = max(1, width - padding * 2)
    usable_height = max(1, height - padding * 2)
    peak = max([reference, *(week.minutes for week in weeks)]) or 1
    baseline = height - padding

    def y_for(minutes: int) -> float:
        return baseline - usable_height * minutes / peak

    if not weeks:
        return (), y_for(reference)
    slot = usable_width / len(weeks)
    bar_width = slot * 0.58
    bars = tuple(
        BarGeometry(
            week=week,
            x0=padding + slot * index + (slot - bar_width) / 2,
            y0=y_for(week.minutes),
            x1=padding + slot * index + (slot + bar_width) / 2,
            y1=baseline,
            current=index == len(weeks) - 1,
        )
        for index, week in enumerate(weeks)
    )
    return bars, y_for(reference)


class WeeklyBarsCanvas(tk.Canvas):
    """Draw minutes per week with the WHO reference line."""

    def __init__(self, master: tk.Misc, palette: Mapping[str, str], language: str) -> None:
        super().__init__(master, height=180, highlightthickness=0, background=palette["panel_alt"])
        self.palette = dict(palette)
        self.language = language
        self.weeks: tuple[TrainingWeek, ...] = ()
        self.bind("<Configure>", lambda _event: self.redraw(), add="+")

    def set_weeks(self, weeks: Sequence[TrainingWeek]) -> None:
        """Replace the displayed weeks and redraw."""
        self.weeks = tuple(weeks)
        self.redraw()

    def redraw(self) -> None:
        """Render bars, labels and the reference line for the current size."""
        self.delete("all")
        width = max(self.winfo_width(), 320)
        height = max(self.winfo_height(), 180)
        bars, line_y = weekly_bar_layout(self.weeks, width, height)
        muted = self.palette["muted"]
        self.create_line(28, line_y, width - 28, line_y, fill=self.palette["warning"], dash=(5, 4), width=2)
        for bar in bars:
            color = self.palette["accent_alt"] if bar.current else self.palette["accent"]
            if bar.week.minutes:
                self.create_rectangle(bar.x0, bar.y0, bar.x1, bar.y1, fill=color, outline="")
                if bar.y1 - bar.y0 > 5:
                    self.create_rectangle(bar.x0 + 1, bar.y0 + 1, bar.x1 - 1, min(bar.y1, bar.y0+4),
                                          fill=blend_hex(color, "#ffffff", .38), outline="")
                    self.create_rectangle(max(bar.x0,bar.x1-4), bar.y0+4, bar.x1, bar.y1,
                                          fill=blend_hex(color,self.palette["panel_alt"], .30), outline="")
                label_y = bar.y0 - 9
                label_color = self.palette["text"]
                if abs(label_y - line_y) < 9 and bar.y1 - bar.y0 > 24:
                    # Keep the value readable instead of printing it on the reference line.
                    label_y = bar.y0 + 10
                    label_color = accessible_text_color(color)
                self.create_text(
                    (bar.x0 + bar.x1) / 2,
                    label_y,
                    text=str(bar.week.minutes),
                    fill=label_color,
                    font=("Segoe UI", 8, "bold"),
                )
            self.create_text(
                (bar.x0 + bar.x1) / 2,
                bar.y1 + 12,
                text=bar.week.week_start.strftime("%d/%m"),
                fill=muted,
                font=("Segoe UI", 8),
            )
        # Drawn last, on its own background, so a tall final bar cannot hide the label.
        label = self.create_text(
            width - 30,
            line_y - 10,
            text=f"{REFERENCE_WEEKLY_MINUTES} min",
            fill=self.palette["warning"],
            anchor="e",
            font=("Segoe UI", 8, "bold"),
        )
        left, top, right, bottom = self.bbox(label)
        backdrop = self.create_rectangle(left - 4, top, right + 4, bottom, fill=self["background"], outline="")
        self.tag_lower(backdrop, label)
        if not any(bar.week.minutes for bar in bars):
            self.create_text(
                width / 2,
                height / 2,
                text=tr(self.language, "training_empty"),
                fill=muted,
                width=width - 80,
                justify="center",
                font=("Segoe UI", 10),
            )


DURATION_SHORTCUTS = (10, 20, 30, 45, 60)

def training_layout(width: int) -> str:
    """Stack entry and summary in narrow workspaces, including sidebar use."""
    return "stack" if width < 830 else "columns"


class TrainingPanel(ttk.Frame):
    """Log sessions and summarize recent training for the active profile.

    Args:
        master: Parent widget.
        store: Workout store bound to the app database.
        get_palette: Active palette callback.
        get_language: Active language callback.
        get_profile_name: Active profile display-name callback.
        on_status: Status-bar callback.
        on_error: Error-dialog callback.

    Example:
        >>> TrainingPanel(root, store, palette, language, name, status, error)  # doctest: +SKIP
    """

    def __init__(
        self,
        master: tk.Misc,
        store: WorkoutStore,
        get_palette: Callable[[], Mapping[str, str]],
        get_language: Callable[[], str],
        get_profile_name: Callable[[], str],
        on_status: Callable[[str], None],
        on_error: Callable[[str, Exception], None],
    ) -> None:
        super().__init__(master, style="Panel.TFrame", padding=4)
        self.store = store
        self.get_palette = get_palette
        self.get_language = get_language
        self.get_profile_name = get_profile_name
        self.on_status = on_status
        self.on_error = on_error
        self.sessions: list[WorkoutSession] = []
        self.snapshot: TrainingSnapshot = build_training_snapshot([])
        self.icons = IconFactory(self)
        self._build()
        self._bind_scroll(self.content)

    def _bind_scroll(self, widget: tk.Misc) -> None:
        # Local bindings do not hijack wheel handling elsewhere in NovaFit.
        if not isinstance(widget, (ttk.Treeview, ttk.Spinbox, ttk.Combobox)):
            widget.bind("<MouseWheel>", self._on_training_wheel, add="+")
        widget.bind("<FocusIn>", self._ensure_training_focus, add="+")
        for child in widget.winfo_children():
            self._bind_scroll(child)

    def _on_training_wheel(self, event):
        delta = int(event.delta)
        if delta:
            self.viewport.yview_scroll(-1 if delta > 0 else 1, "units")
        return "break"

    def _ensure_training_focus(self, event) -> None:
        self.after_idle(lambda: self._scroll_to_training_widget(event.widget))

    def _scroll_to_training_widget(self, widget: tk.Misc) -> None:
        if not widget.winfo_exists() or not self.viewport.winfo_exists():
            return
        bounds = self.viewport.bbox("all")
        if not bounds or bounds[-1] <= self.viewport.winfo_height():
            return
        top = widget.winfo_rooty() - self.content.winfo_rooty()
        bottom = top + widget.winfo_height()
        visible_top = self.viewport.canvasy(0)
        visible_bottom = visible_top + self.viewport.winfo_height()
        if top < visible_top:
            self.viewport.yview_moveto(max(0,top-6)/bounds[-1])
        elif bottom > visible_bottom:
            self.viewport.yview_moveto(max(0,bottom-self.viewport.winfo_height()+6)/bounds[-1])

    def t(self, key: str, **values: object) -> str:
        """Translate one key in the active language."""
        return tr(self.get_language(), key, **values)

    def _kind_labels(self) -> tuple[str, ...]:
        return tuple(self.t(f"workout_kind_{kind}") for kind in WORKOUT_KINDS)

    def _build(self) -> None:
        language = self.get_language()
        rtl = direction_for(language) == "rtl"
        anchor = "e" if rtl else "w"
        justify = "right" if rtl else "left"
        start_side = "right" if rtl else "left"
        palette = self.get_palette()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.viewport = tk.Canvas(self, highlightthickness=0, background=palette["panel"])
        self.viewport.grid(row=0, column=0, sticky="nsew")
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.viewport.yview)
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.viewport.configure(yscrollcommand=self.scrollbar.set)
        content = ttk.Frame(self.viewport, style="Panel.TFrame")
        self.content = content
        self.content_window = self.viewport.create_window(0,0,anchor="nw",window=content)
        content.bind("<Configure>", lambda _: self.viewport.configure(scrollregion=self.viewport.bbox("all")))
        self.viewport.bind("<Configure>", self._resize_training)
        self.layout_mode = ""

        header = ttk.Frame(content, style="Panel.TFrame", padding=(14, 10))
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Label(
            header, text=self.t("training_title"), style="Panel.TLabel", font=("Segoe UI", 18, "bold"),
            compound="right" if rtl else "left", image=self._icon("training", 36), padding=4
        ).pack(anchor=anchor)
        self.subtitle = ttk.Label(
            header, text=self.t("training_subtitle"), style="Panel.TLabel", justify=justify, wraplength=620
        )
        self.subtitle.pack(anchor=anchor, pady=(4, 0))

        form = ttk.Frame(content, style="Card.TFrame", padding=12)
        self.form = form
        form.grid(row=1, column=0 if not rtl else 1, sticky="nsew", padx=(18, 10), pady=(4, 16))
        self._build_form(form, anchor, justify)

        body = ttk.Frame(content, style="Panel.TFrame", padding=(4, 4, 8, 12))
        self.summary_body = body
        body.grid(row=1, column=1 if not rtl else 0, sticky="nsew")
        body.columnconfigure((0, 1, 2), weight=1, uniform="training_cards")
        body.rowconfigure(3, weight=1)

        self.week_minutes_var = tk.StringVar()
        self.week_detail_var = tk.StringVar()
        self.streak_var = tk.StringVar()
        self.change_var = tk.StringVar()
        self.reference_var = tk.StringVar()
        cards = (
            ("training_this_week", self.week_minutes_var, self.week_detail_var, "week"),
            ("training_streak", self.streak_var, self.change_var, "streak"),
            ("training_reference", self.reference_var, None, "goal"),
        )
        self.metric_labels: list[ttk.Label] = []
        self.card_frames: list[ttk.Frame] = []
        for index, (title, value_var, detail_var, icon_name) in enumerate(cards):
            column = 2 - index if rtl else index
            card = ttk.Frame(body, style="Card.TFrame", padding=8)
            self.card_frames.append(card)
            card.grid(row=0, column=column, sticky="nsew", padx=6, pady=(0, 10))
            ttk.Label(card, image=self._icon(icon_name, 36), style="CardTitle.TLabel").pack(anchor=anchor)
            card_title = ttk.Label(card, text=self.t(title), style="CardTitle.TLabel", justify=justify, wraplength=135)
            card_title.pack(anchor=anchor)
            card_value = ttk.Label(card, textvariable=value_var, style="CardValue.TLabel", justify=justify, wraplength=135)
            card_value.pack(anchor=anchor, pady=(4, 2))
            self.metric_labels.extend((card_title, card_value))
            if detail_var is not None:
                detail = ttk.Label(
                    card, textvariable=detail_var, style="CardTitle.TLabel", justify=justify, wraplength=135
                )
                detail.pack(anchor=anchor)
                self.metric_labels.append(detail)
            else:
                self.reference_bar = ttk.Progressbar(card, maximum=100)
                self.reference_bar.pack(fill="x", pady=(4, 0))

        chart_card = ttk.Frame(body, style="Card.TFrame", padding=(14, 10))
        chart_card.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=6, pady=(0, 10))
        ttk.Label(chart_card, text=self.t("training_weekly_minutes"), style="CardTitle.TLabel",
                  image=self._icon("trend",24), compound="right" if rtl else "left").pack(
            anchor=anchor
        )
        self.bars = WeeklyBarsCanvas(chart_card, self.get_palette(), language)
        self.bars.pack(fill="x", expand=True, pady=(6, 0))

        list_header = ttk.Frame(body, style="Panel.TFrame")
        list_header.grid(row=2, column=0, columnspan=3, sticky="ew", padx=6)
        ttk.Label(
            list_header, text=self.t("training_recent"), style="Panel.TLabel", font=("Segoe UI", 11, "bold"),
            image=self._icon("records",24), compound="right" if rtl else "left"
        ).pack(anchor=anchor)
        action_row = ttk.Frame(list_header, style="Panel.TFrame")
        action_row.pack(fill="x", pady=3)
        ttk.Button(action_row, text=self.t("export_workouts_csv"), command=self._export_csv,
                   image=self._icon("export",20), compound="right" if rtl else "left").pack(
            side=start_side
        )
        ttk.Button(
            action_row, text=self.t("delete_workout"), style="Danger.TButton", command=self._delete_selected
        ).pack(side=start_side, padx=6)

        table = ttk.Frame(body, style="Panel.TFrame")
        table.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=6, pady=(8, 0))
        columns = ("date", "kind", "minutes", "rpe", "distance", "load", "note")
        # Hebrew reads right to left, so the first column sits on the right.
        self.columns = tuple(reversed(columns)) if rtl else columns
        self.tree = ttk.Treeview(table, columns=self.columns, show="headings", selectmode="browse", height=7)
        headings = {
            "date": self.t("date"),
            "kind": self.t("workout_kind"),
            "minutes": self.t("workout_minutes"),
            "rpe": "RPE",
            "distance": "km",
            "load": self.t("training_load"),
            "note": self.t("note"),
        }
        widths = {"date": 100, "kind": 130, "minutes": 80, "rpe": 55, "distance": 70, "load": 70, "note": 220}
        for column in self.columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column,
                width=widths[column], stretch=False,
                anchor="center" if column != "note" else ("e" if rtl else "w"),
            )
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(table, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=horizontal.set)
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree.grid(row=0,column=0,sticky="nsew")
        scrollbar.grid(row=0,column=1,sticky="ns")
        horizontal.grid(row=1,column=0,sticky="ew")
        self.scope_label = ttk.Label(
            body, text=self.t("training_scope"), style="Panel.TLabel", justify=justify, wraplength=760
        )
        self.scope_label.grid(row=4, column=0, columnspan=3, sticky=anchor, padx=6, pady=(10, 0))

    def _icon(self, name: str, size: int):
        try:
            return self.icons.get(name, self.get_palette(), size)
        except (ImportError, tk.TclError, ValueError):
            return ""

    def _resize_training(self, event) -> None:
        """Keep all widgets reachable without forcing the entire window wider."""
        width = max(1,event.width)
        self.viewport.itemconfigure(self.content_window, width=width)
        rtl = direction_for(self.get_language()) == "rtl"
        layout = training_layout(width)
        if layout != self.layout_mode:
            self.layout_mode = layout
            if layout == "stack":
                self.content.columnconfigure(0, weight=1)
                self.content.columnconfigure(1, weight=0)
                self.form.grid_configure(row=1,column=0,columnspan=2,padx=8)
                self.summary_body.grid_configure(row=2,column=0,columnspan=2,padx=0)
            else:
                self.content.columnconfigure(0 if not rtl else 1,weight=0)
                self.content.columnconfigure(1 if not rtl else 0,weight=1)
                self.form.grid_configure(row=1,column=0 if not rtl else 1,columnspan=1,padx=8)
                self.summary_body.grid_configure(row=1,column=1 if not rtl else 0,columnspan=1,padx=0)
        body_width = width if layout == "stack" else max(480,width - 320)
        for label in self.metric_labels:
            label.configure(wraplength=max(95,(body_width-65)//3))
        self.subtitle.configure(wraplength=max(180,width-32))
        self.scope_label.configure(wraplength=max(180,body_width-38))
        self.viewport.configure(scrollregion=self.viewport.bbox("all"))

    def _set_duration(self, minutes: int) -> None:
        """Fill the draft field only; explicitly clicking Save remains required."""
        if minutes in DURATION_SHORTCUTS:
            self.minutes_var.set(str(minutes))

    def _build_form(
        self, form: ttk.Frame, anchor: Literal["e", "w"], justify: Literal["left", "right"]
    ) -> None:
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.kind_var = tk.StringVar(value=self._kind_labels()[0])
        self.minutes_var = tk.StringVar()
        self.rpe_var = tk.IntVar(value=5)
        self.distance_var = tk.StringVar()
        self.note_var = tk.StringVar()
        rtl = anchor == "e"
        ttk.Label(form, text=self.t("new_session"), style="CardValue.TLabel",
                  image=self._icon("add", 28), compound="right" if rtl else "left").pack(
            anchor=anchor, pady=(0, 10)
        )
        fields: tuple[tuple[str, tk.Variable, str], ...] = (
            (self.t("date") + " (YYYY-MM-DD)", self.date_var, "entry"),
            (self.t("workout_kind"), self.kind_var, "kind"),
            (self.t("workout_minutes"), self.minutes_var, "entry"),
            (self.t("workout_rpe"), self.rpe_var, "rpe"),
            (self.t("workout_distance"), self.distance_var, "entry"),
            (self.t("note"), self.note_var, "entry"),
        )
        for label, variable, kind in fields:
            ttk.Label(form, text=label, style="CardTitle.TLabel").pack(anchor=anchor, pady=(8, 2))
            if kind == "kind":
                ttk.Combobox(
                    form,
                    textvariable=variable,
                    values=self._kind_labels(),
                    state="readonly",
                    width=28,
                    justify=justify,
                ).pack(fill="x")
            elif kind == "rpe":
                ttk.Spinbox(
                    form, from_=1, to=10, textvariable=variable, width=6, justify=justify, wrap=False
                ).pack(anchor=anchor)
                ttk.Label(
                    form,
                    text=self.t("workout_rpe_hint"),
                    style="CardTitle.TLabel",
                    justify=justify,
                    wraplength=220,
                ).pack(anchor=anchor, pady=(3, 0))
            else:
                ttk.Entry(form, textvariable=variable, width=24, justify=justify).pack(fill="x")
                if variable is self.minutes_var:
                    shortcuts = ttk.Frame(form, style="Card.TFrame")
                    shortcuts.pack(fill="x", pady=(5,2))
                    for index, minutes in enumerate(DURATION_SHORTCUTS):
                        ttk.Button(shortcuts, text=str(minutes), width=4,
                                   command=lambda m=minutes: self._set_duration(m)).grid(
                                       row=0,column=4-index if rtl else index,sticky="ew",padx=1)
                        shortcuts.columnconfigure(index,weight=1)
                    hint = {"es": "Selecciona minutos; guarda cuando termines.",
                            "en": "Choose minutes; save when ready.",
                            "he": "בחרו דקות; שמרו כשמוכנים."}.get(self.get_language(),"Choose minutes; save when ready.")
                    ttk.Label(form,text=hint,style="CardTitle.TLabel",wraplength=220,justify=justify).pack(anchor=anchor,pady=(2,0))
        ttk.Button(form, text=self.t("save_workout"), style="Accent.TButton", command=self._save).pack(
            fill="x", pady=(18, 0)
        )

    def refresh(self, today: date | None = None) -> None:
        """Reload the active profile's sessions and update every widget."""
        self.sessions = self.store.list(None)
        self.snapshot = build_training_snapshot(self.sessions, today=today)
        snapshot = self.snapshot
        self.week_minutes_var.set(self.t("training_minutes_value", minutes=snapshot.this_week.minutes))
        self.week_detail_var.set(
            self.t(
                "training_sessions_value",
                sessions=snapshot.this_week.sessions,
                days=snapshot.this_week.active_days,
            )
        )
        self.streak_var.set(self.t("training_streak_value", weeks=snapshot.streak_weeks))
        self.change_var.set(self.t("training_vs_last_week", change=snapshot.minutes_change))
        self.reference_var.set(
            self.t(
                "training_reference_value",
                percent=snapshot.reference_percent,
                reference=snapshot.reference_minutes,
            )
        )
        self.reference_bar.configure(value=snapshot.reference_percent)
        self.bars.set_weeks(snapshot.weeks)
        self.tree.delete(*self.tree.get_children())
        for session in self.sessions[:200]:
            self.tree.insert(
                "",
                "end",
                iid=str(session.session_id),
                values=tuple(self._row_values(session)[column] for column in self.columns),
            )

    def _row_values(self, session: WorkoutSession) -> dict[str, object]:
        return {
            "date": session.session_date.isoformat(),
            "kind": self.t(f"workout_kind_{session.kind}"),
            "minutes": session.duration_min,
            "rpe": "" if session.rpe is None else session.rpe,
            "distance": "" if session.distance_km is None else f"{session.distance_km:.1f}",
            "load": "" if session.load is None else session.load,
            "note": session.note or "",
        }

    def _save(self) -> None:
        try:
            labels = self._kind_labels()
            label = self.kind_var.get()
            kind = WORKOUT_KINDS[labels.index(label)] if label in labels else label
            session = self.store.add(
                WorkoutSession.build(
                    self.date_var.get(),
                    kind,
                    self.minutes_var.get(),
                    rpe=self.rpe_var.get(),
                    distance_km=self.distance_var.get(),
                    note=self.note_var.get(),
                )
            )
        except Exception as exc:
            self.on_error(self.t("workout_save_error"), exc)
            return
        self.minutes_var.set("")
        self.distance_var.set("")
        self.note_var.set("")
        self.refresh()
        self.on_status(
            self.t(
                "workout_saved",
                kind=self.t(f"workout_kind_{session.kind}"),
                minutes=session.duration_min,
                profile=self.get_profile_name(),
            )
        )

    def _delete_selected(self) -> None:
        selection = self.tree.selection()
        if not selection:
            self.on_status(self.t("workout_select_first"))
            return
        if not messagebox.askyesno(
            self.t("delete_workout"), self.t("confirm_delete_workout"), icon="warning"
        ):
            return
        try:
            self.store.delete(int(selection[0]))
        except Exception as exc:
            self.on_error(self.t("delete_workout"), exc)
            return
        self.refresh()
        self.on_status(self.t("workout_deleted"))

    def _export_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            title=self.t("export_workouts_title"),
            defaultextension=".csv",
            initialfile="novafit-training.csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not path:
            return
        try:
            count = export_workouts_csv(self.store, Path(path))
        except Exception as exc:
            self.on_error(self.t("export_workouts_csv"), exc)
            return
        self.on_status(self.t("workouts_exported", count=count, path=path))
