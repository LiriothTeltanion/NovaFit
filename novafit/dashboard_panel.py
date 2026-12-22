"""
Module: analytics dashboard panel
Purpose: Encapsulate NovaFit's advanced chart controls, metric cards, evidence-based
    insight sidebar, and Matplotlib embedding in a reusable ttk frame.
Author: Kevin "Lirioth" Cusnir
Date: 2026-07-15 | TZ: Asia/Jerusalem
Notes: Matplotlib is optional; comments in ENGLISH; emojis sparingly.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Mapping
from datetime import date
from pathlib import Path
from tkinter import filedialog, ttk
from typing import Any

from .analytics import DashboardStats
from .charts import CHART_VIEWS, create_dashboard_figure, normalize_chart_view, save_dashboard_chart
from .config import AppSettings
from .daily_view import DayChart, TodayStrip, daily_series
from .i18n import direction_for, normalize_language, tr
from .models import HealthEntry

PaletteProvider = Callable[[], Mapping[str, str]]
StatusCallback = Callable[[str], None]
ErrorCallback = Callable[[str, Exception], None]


class DashboardPanel(ttk.Frame):
    """Present NovaFit analytics as an interactive desktop command center.

    Args:
        master: Parent ttk widget.
        settings: Current application preferences.
        palette_provider: Callable returning the active UI palette.
        status_callback: Callable for user-facing status updates.
        error_callback: Callable for recoverable display errors.

    Example:
        >>> panel = DashboardPanel(parent, settings, palette, status, errors)  # doctest: +SKIP
    """

    def __init__(
        self,
        master: tk.Misc,
        settings: AppSettings,
        palette_provider: PaletteProvider,
        status_callback: StatusCallback,
        error_callback: ErrorCallback,
        *,
        open_today: Callable[[], None],
    ) -> None:
        super().__init__(master, style="Panel.TFrame", padding=12)
        self.settings = settings
        self._palette_provider = palette_provider
        self._status_callback = status_callback
        self._error_callback = error_callback
        self._entries: list[HealthEntry] = []
        self._stats = DashboardStats.empty()
        self._open_today = open_today
        self._details = False
        self._chart_image: Any = None
        self.language = normalize_language(settings.language)
        self._rtl = direction_for(self.language) == "rtl"
        self._chart_labels = {key: tr(self.language, f"chart_view_{key}") for key in CHART_VIEWS}

        self._daily_label = tr(self.language, "daily_rhythm")
        self.range_var = tk.StringVar(value=str(settings.chart_days))
        self.view_var = tk.StringVar(value=self._default_view())
        self.metric_vars = {
            key: tk.StringVar(value="—")
            for key in (
                "momentum",
                "tracked",
                "coverage",
                "total_steps",
                "average_steps",
                "average_water",
                "combined_goals",
                "streak",
                "best_day",
                "trend",
            )
        }
        self.step_goal_var = tk.StringVar(value=f"{tr(self.language, 'step_goal')} —")
        self.water_goal_var = tk.StringVar(value=f"{tr(self.language, 'water_goal')} —")
        self.both_goal_var = tk.StringVar(value=f"{tr(self.language, 'metric_both_goals')} —")
        self.latest_var = tk.StringVar(value=tr(self.language, "no_latest_record"))
        self._build()

    def _default_view(self) -> str:
        if self.settings.chart_view == "command_center":
            return self._daily_label
        return self._chart_labels[self.settings.chart_view]

    def _build(self) -> None:
        start = "right" if self._rtl else "left"
        end = "left" if self._rtl else "right"
        anchor = "e" if self._rtl else "w"
        self.today = TodayStrip(self, self.language, self._open_today)
        self.today.pack(fill="x")
        controls = ttk.Frame(self, style="Panel.TFrame")
        controls.pack(fill="x", pady=(10, 8))
        for label, variable, options, width in (
            ("analytics_view", self.view_var, (self._daily_label, *self._chart_labels.values()), 26),
            ("calendar_range", self.range_var, ("7", "14", "30", "60", "90", "180", "365"), 7),
        ):
            field = ttk.Frame(controls, style="Panel.TFrame")
            field.pack(side=start, padx=5)
            caption = tr(self.language, label)
            if label == "calendar_range":
                caption += f" ({tr(self.language, 'days')})"
            ttk.Label(field, text=caption, style="Subtitle.TLabel").pack(anchor=anchor)
            combo = ttk.Combobox(
                field,
                textvariable=variable,
                values=options,
                state="readonly",
                width=width,
                justify=start,
                font=("Segoe UI", -12),
            )
            combo.pack(fill="x", pady=(2, 0))
            combo.bind("<<ComboboxSelected>>", lambda _event: self._show_chart())
        ttk.Button(controls, text=tr(self.language, "export_report_png"), command=self.export_png).pack(
            side=end, padx=5, anchor="s"
        )
        ttk.Button(controls, text=tr(self.language, "refresh_charts"), command=self._show_chart).pack(
            side=end, padx=3, anchor="s"
        )

        self.content = ttk.Frame(self, style="Panel.TFrame")
        self.content.pack(fill="both", expand=True)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)
        self.day_chart = DayChart(self.content, self.language)
        # A place-managed image contributes no requested size. A 1×1 frame can
        # remain unmapped after grid_remove on Tk 8.6 until the next resize.
        self.chart_host = ttk.Frame(self.content, style="Panel.TFrame", width=32, height=32)
        self.chart_host.bind("<Configure>", self._schedule_fit)
        self.chart_host.bind("<Map>", self._schedule_fit)
        self._report: Any = None
        self._resize_id: str | None = None
        self._preview = tk.Label(self.chart_host, borderwidth=0, highlightthickness=0)
        self._preview.place(relwidth=1, relheight=1)
        self.details = ttk.Frame(self.content, style="Panel.TFrame")
        self._build_details()

        summary = ttk.Frame(self, style="Card.TFrame", padding=(10, 9))
        summary.pack(fill="x", pady=(8, 0))
        self.range_metrics = {}
        for i, (title, key) in enumerate(
            (
                ("metric_tracked_days", "tracked"),
                ("metric_average_steps", "average_steps"),
                ("metric_average_water", "average_water"),
                ("metric_both_goals", "combined_goals"),
            )
        ):
            col = 4 - i if self._rtl else i
            summary.columnconfigure(col, weight=1, uniform="highlights")
            ttk.Label(
                summary, text=tr(self.language, title), style="CardTitle.TLabel", font=("Segoe UI", -12)
            ).grid(row=0, column=col, sticky=anchor, padx=6)
            self.range_metrics[key] = tk.StringVar()
            ttk.Label(
                summary,
                textvariable=self.range_metrics[key],
                style="CardValue.TLabel",
                font=("Segoe UI", -17, "bold"),
            ).grid(row=1, column=col, sticky=anchor, padx=6)
        self.toggle = ttk.Button(summary, text=tr(self.language, "all_metrics"), command=self.toggle_metrics)
        self.toggle.grid(row=0, column=0 if self._rtl else 4, rowspan=2, padx=4)

    def _build_details(self) -> None:
        anchor = "e" if self._rtl else "w"
        side = "right" if self._rtl else "left"
        info = ttk.Frame(self.details, style="Card.TFrame", padding=12)
        info.pack(side=side, fill="both", expand=True, padx=4)
        info.columnconfigure(0 if self._rtl else 1, weight=1)
        ttk.Label(info, text=tr(self.language, "history_title"), style="CardValue.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=anchor, pady=(0, 5)
        )
        specs = (
            ("metric_consistency", "momentum"),
            ("metric_tracked_days", "tracked"),
            ("metric_coverage_30", "coverage"),
            ("metric_total_steps", "total_steps"),
            ("metric_average_steps", "average_steps"),
            ("metric_average_water", "average_water"),
            ("metric_both_goals", "combined_goals"),
            ("metric_current_longest", "streak"),
            ("metric_best_day", "best_day"),
            ("metric_recent_trend", "trend"),
        )
        for row, (title, key) in enumerate(specs, 1):
            info.rowconfigure(row, weight=1)
            ttk.Label(
                info, text=tr(self.language, title), style="CardTitle.TLabel", font=("Segoe UI", -12)
            ).grid(row=row, column=int(self._rtl), sticky=anchor)
            ttk.Label(
                info,
                textvariable=self.metric_vars[key],
                style="CardValue.TLabel",
                font=("Segoe UI", -13, "bold"),
            ).grid(row=row, column=int(not self._rtl), sticky="w" if self._rtl else "e", padx=4)
        notes = ttk.Frame(self.details, style="Card.TFrame", padding=12)
        notes.pack(side=side, fill="both", expand=True, padx=4)
        ttk.Label(notes, text=tr(self.language, "signal_summary"), style="CardValue.TLabel").pack(
            anchor=anchor
        )
        for name, variable in (
            ("step_progress", self.step_goal_var),
            ("water_progress", self.water_goal_var),
            ("both_progress", self.both_goal_var),
        ):
            line = ttk.Frame(notes, style="Card.TFrame")
            line.pack(fill="x", pady=2)
            ttk.Label(line, textvariable=variable, style="CardTitle.TLabel", font=("Segoe UI", -12)).pack(
                side=side
            )
            meter = ttk.Progressbar(line, maximum=100, length=75)
            meter.pack(side=side, fill="x", expand=True, padx=10)
            setattr(self, name, meter)
        scroll = ttk.Scrollbar(notes)
        scroll.pack(side="left" if self._rtl else "right", fill="y", pady=(6, 0))
        self.insight_text = tk.Text(
            notes,
            height=1,
            width=35,
            wrap="word",
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            padx=5,
            pady=5,
            font=("Segoe UI", -13),
            state="disabled",
            takefocus=1,
            yscrollcommand=scroll.set,
        )
        self.insight_text.pack(fill="both", expand=True, pady=(6, 0))
        scroll.configure(command=self.insight_text.yview)
        self._apply_text_palette()

    def _show_chart(self) -> None:
        self._details = False
        self.refresh_chart()

    def toggle_metrics(self) -> None:
        """Switch in place without resizing or hiding any chart controls."""
        self._details = not self._details
        self._select_content()

    def _select_content(self) -> None:
        self.toggle.configure(text=tr(self.language, "back_chart" if self._details else "all_metrics"))
        selected = self.day_chart if self.view_var.get() == self._daily_label else self.chart_host
        for frame in (self.details, self.day_chart, self.chart_host):
            if frame is (self.details if self._details else selected):
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_remove()

    def finalize_layout(self) -> None:
        """Fit the existing chart to its actual, mapped viewport."""
        self.update_idletasks()
        self._fit_report()

    def refresh(
        self,
        entries: list[HealthEntry],
        stats: DashboardStats,
        settings: AppSettings,
    ) -> None:
        """Refresh cards, progress meters, insights, and the active chart.

        Args:
            entries: Current database records.
            stats: Precomputed dashboard values.
            settings: Current preferences.

        Returns:
            None.

        Example:
            >>> panel.refresh([], DashboardStats.empty(), AppSettings())  # doctest: +SKIP
        """
        self._entries = list(entries)
        self._stats = stats
        if settings.chart_days != self.settings.chart_days:
            self.range_var.set(str(settings.chart_days))
        previous_view = self.settings.chart_view
        self.settings = settings
        if previous_view != settings.chart_view:
            self.view_var.set(self._default_view())
        self._update_metrics()
        self._update_insights()
        self._apply_text_palette()
        self.refresh_chart()

    def refresh_chart(self) -> None:
        """Refresh the daily view, or render a full analytics report on demand."""
        days = int(self.range_var.get())
        rows = daily_series(self._entries, days, date.today())
        palette = self._palette_provider()
        self.today.update_today(rows[-1], self.settings, palette)
        tracked = [row for row in rows if row["tracked"]]
        count = len(tracked)
        both = sum(
            row["steps"] >= self.settings.step_goal and row["water_l"] >= self.settings.water_goal_l
            for row in tracked
        )
        self.range_metrics["tracked"].set(f"{count} / {days}")
        self.range_metrics["average_steps"].set(
            f"{sum(row['steps'] for row in tracked) / count:,.0f}" if count else "—"
        )
        self.range_metrics["average_water"].set(
            f"{sum(row['water_l'] for row in tracked) / count:.2f} L" if count else "—"
        )
        self.range_metrics["combined_goals"].set(self._days(both) if count else "—")
        self.day_chart.set_data(rows, self.settings, palette, bool(self._entries))
        self._select_content()
        if self.view_var.get() == self._daily_label:
            return
        try:
            from io import BytesIO

            from PIL import Image

            # Fit the complete report at its designed aspect ratio. Enlarging a
            # fixed minimum-size widget cropped the axes on laptop screens.
            figure = create_dashboard_figure(
                self._entries,
                self.settings,
                days=days,
                theme=self.settings.theme,
                view=self._selected_view_id(),
            )
            with BytesIO() as buffer:
                figure.savefig(buffer, format="png", dpi=110, facecolor=figure.get_facecolor())
                buffer.seek(0)
                self._report = Image.open(buffer).convert("RGB")
            figure.clear()
            self._fit_report()
        except (ImportError, ValueError, tk.TclError) as exc:
            self._report = None
            self._preview.configure(image="", text=tr(self.language, "dashboard_chart_error"))
            self._error_callback(tr(self.language, "dashboard_chart_error"), exc)

    def _cancel_resize(self) -> None:
        if self._resize_id:
            self.chart_host.after_cancel(self._resize_id)
            self._resize_id = None

    def destroy(self) -> None:
        """Release the Tcl timer before a profile or language change removes its host."""
        self._cancel_resize()
        super().destroy()

    def _schedule_fit(self, _event: tk.Event) -> None:
        self._cancel_resize()
        self._resize_id = self.chart_host.after(90, self._fit_report)

    def _fit_report(self) -> None:
        self._cancel_resize()
        if self._report is None or not self.chart_host.winfo_ismapped():
            return
        from PIL import Image, ImageOps, ImageTk

        size = self.chart_host.winfo_width(), self.chart_host.winfo_height()
        if min(size) < 10:
            return
        image = ImageOps.contain(self._report, size, method=Image.Resampling.LANCZOS)
        self._chart_image = ImageTk.PhotoImage(image, master=self)
        self._preview.configure(image=self._chart_image, background=self._palette_provider()["panel"])

    def export_png(self) -> None:
        """Export the selected view and range as a high-resolution PNG.

        Returns:
            None.

        Example:
            >>> panel.export_png()  # doctest: +SKIP
        """
        destination = filedialog.asksaveasfilename(
            title=tr(self.language, "save_dashboard_title"),
            defaultextension=".png",
            filetypes=[(tr(self.language, "png_image"), "*.png")],
            initialfile=f"novafit-{self._selected_view_id()}-{self.range_var.get()}d.png",
        )
        if not destination:
            return
        try:
            path = save_dashboard_chart(
                self._entries,
                self.settings,
                Path(destination),
                days=int(self.range_var.get()),
                theme=self.settings.theme,
                view=self._selected_view_id(),
            )
            self._status_callback(tr(self.language, "dashboard_saved", path=path))
        except (ImportError, OSError, ValueError) as exc:
            self._error_callback(tr(self.language, "export_chart_error"), exc)

    def apply_theme(self) -> None:
        """Refresh embedded chart and sidebar colors after a theme change.

        Returns:
            None.

        Example:
            >>> panel.apply_theme()  # doctest: +SKIP
        """
        self._apply_text_palette()
        self.refresh_chart()

    def selected_preferences(self) -> tuple[int, str]:
        """Return the selected chart range and view for persistence.

        Returns:
            ``(days, view)`` tuple.

        Example:
            >>> panel.selected_preferences()[0] >= 7  # doctest: +SKIP
            True
        """
        return int(self.range_var.get()), self._selected_view_id()

    def _selected_view_id(self) -> str:
        """Resolve a localized chart label to its stable storage identifier."""
        selected = self.view_var.get()
        if selected == self._daily_label:
            return "command_center"
        for key, label in self._chart_labels.items():
            if selected == label:
                return key
        return normalize_chart_view(selected)

    def _days(self, count: int) -> str:
        if count == 1:
            return tr(self.language, "single_day")
        return tr(self.language, "day_count", count=count)

    def _update_metrics(self) -> None:
        stats = self._stats
        trend = (
            tr(self.language, "need_14_records")
            if stats.recent_step_change_pct is None
            else f"{stats.recent_step_change_pct:+.1f}%"
        )
        calories = (
            "—"
            if stats.average_calories is None
            else f"{stats.average_calories:,} {tr(self.language, 'kcal')}"
        )
        self.metric_vars["momentum"].set(f"{stats.consistency_score}/100")
        self.metric_vars["tracked"].set(str(stats.entry_count))
        self.metric_vars["coverage"].set(f"{stats.tracking_coverage_pct:.0f}%")
        self.metric_vars["total_steps"].set(f"{stats.total_steps:,}")
        self.metric_vars["average_steps"].set(f"{stats.average_steps:,}")
        self.metric_vars["average_water"].set(f"{stats.average_water_l:.2f} L")
        self.metric_vars["combined_goals"].set(self._days(stats.perfect_goal_days))
        self.metric_vars["streak"].set(f"{stats.current_streak_days} / {stats.longest_tracking_streak_days}")
        self.metric_vars["best_day"].set(
            "—" if stats.best_date is None else f"{stats.best_steps:,} · {stats.best_date[5:]}"
        )
        self.metric_vars["trend"].set(trend)
        if not stats.entry_count:
            for key, var in self.metric_vars.items():
                if key != "tracked":
                    var.set("—")
        latest = max(self._entries, key=lambda item: item.entry_date) if self._entries else None
        latest_line = (
            tr(self.language, "no_latest_record")
            if latest is None
            else tr(
                self.language,
                "latest_record",
                date=latest.entry_date,
                steps=f"{latest.steps:,}",
                water=f"{latest.water_l:.2f}",
            )
        )
        mood = (
            self._localized_option("mood", stats.dominant_mood)
            if stats.dominant_mood
            else tr(self.language, "not_recorded")
        )
        self.latest_var.set(
            "\n".join(
                (
                    latest_line,
                    tr(self.language, "average_calories", value=calories),
                    tr(self.language, "dominant_mood", value=mood),
                )
            )
        )

        self.step_progress["value"] = stats.step_goal_rate_pct
        self.water_progress["value"] = stats.water_goal_rate_pct
        self.both_progress["value"] = stats.perfect_goal_rate_pct
        self.step_goal_var.set(
            tr(
                self.language,
                "goal_rate",
                label=tr(self.language, "step_goal"),
                rate=f"{stats.step_goal_rate_pct:.0f}",
            )
        )
        self.water_goal_var.set(
            tr(
                self.language,
                "goal_rate",
                label=tr(self.language, "water_goal"),
                rate=f"{stats.water_goal_rate_pct:.0f}",
            )
        )
        self.both_goal_var.set(
            tr(
                self.language,
                "goal_rate",
                label=tr(self.language, "metric_both_goals"),
                rate=f"{stats.perfect_goal_rate_pct:.0f}",
            )
        )

    def _update_insights(self) -> None:
        lines = self._localized_insight_lines()
        self.insight_text.configure(state="normal")
        self.insight_text.delete("1.0", "end")
        self.insight_text.tag_configure("body", justify="right" if self._rtl else "left")
        self.insight_text.insert("end", tr(self.language, "signal_summary_body") + "\n\n", "body")
        self.insight_text.insert("end", self.latest_var.get() + "\n\n", "body")
        for index, line in enumerate(lines, start=1):
            self.insight_text.insert("end", f"{index}. {line}\n\n", "body")
        self.insight_text.configure(state="disabled")

    def _localized_insight_lines(self) -> list[str]:
        """Build evidence-based insights in the active interface language."""
        stats = self._stats
        if stats.entry_count == 0:
            return [
                tr(self.language, "insight_first_record"),
                tr(self.language, "insight_portable"),
                tr(self.language, "insight_weather"),
                tr(self.language, "insight_score_scope"),
            ]

        trend = (
            tr(self.language, "insight_trend_locked")
            if stats.recent_step_change_pct is None
            else tr(self.language, "insight_trend", change=f"{stats.recent_step_change_pct:+.1f}%")
        )
        rhythm = (
            tr(
                self.language,
                "insight_best_weekday",
                weekday=self._localized_option("weekday", stats.best_weekday),
            )
            if stats.best_weekday
            else tr(self.language, "insight_more_weekdays")
        )
        mood = (
            self._localized_option("mood", stats.dominant_mood)
            if stats.dominant_mood
            else tr(self.language, "not_recorded")
        )
        freshness = (
            tr(
                self.language,
                "insight_stale",
                days=stats.days_since_latest,
                coverage=f"{stats.tracking_coverage_pct:.0f}",
            )
            if stats.is_stale
            else tr(
                self.language,
                "insight_recent_activity",
                active=stats.active_last_7_days,
                coverage=f"{stats.tracking_coverage_pct:.0f}",
            )
        )
        return [
            tr(self.language, "insight_goal_rate", rate=f"{stats.perfect_goal_rate_pct:.0f}"),
            freshness,
            trend,
            tr(self.language, "insight_mood", rhythm=rhythm, mood=mood),
        ]

    def _localized_option(self, category: str, value: str | None) -> str:
        """Translate a known weekday or mood while preserving custom values."""
        if not value:
            return tr(self.language, "not_recorded")
        key = f"{category}_{value.strip().lower().replace(' ', '_')}"
        try:
            return tr(self.language, key)
        except KeyError:
            return value

    def _apply_text_palette(self) -> None:
        palette = self._palette_provider()
        self.insight_text.configure(
            background=palette["panel_alt"],
            foreground=palette["text"],
            insertbackground=palette["text"],
            highlightbackground=palette["panel_alt"],
            highlightcolor=palette["accent"],
            selectbackground=palette["accent_alt"],
            selectforeground="#ffffff",
        )
