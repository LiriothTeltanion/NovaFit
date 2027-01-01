"""
Module: analytics dashboard panel
Purpose: Encapsulate NovaFit's journal-grade chart controls, metric cards,
    evidence-based insight sidebar, and Matplotlib embedding in a reusable ttk frame.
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
from .horizon import horizon
from .i18n import direction_for, normalize_language, tr
from .icon_factory import IconFactory
from .models import HealthEntry
from .themes import blend_hex

PaletteProvider = Callable[[], Mapping[str, str]]
StatusCallback = Callable[[str], None]
ErrorCallback = Callable[[str, Exception], None]


class DashboardPanel(ttk.Frame):
    """Present NovaFit analytics as an interactive personal training journal command center.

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
        super().__init__(master, style="Panel.TFrame", padding=(16, 14))
        self.settings = settings
        self._palette_provider = palette_provider
        self._status_callback = status_callback
        self._error_callback = error_callback
        self._entries: list[HealthEntry] = []
        self._stats = DashboardStats.empty()
        self._open_today = open_today
        self._details = False
        self._chart_image: Any = None
        self._landscape_image: Any = None
        self._landscape_job: str | None = None
        self._icons = IconFactory(self)
        self._icon_refs: list[Any] = []
        self._framed_shells: list[tk.Frame] = []
        self._kpi_icon_labels: dict[str, ttk.Label] = {}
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

    def _framed_card(self, parent: tk.Misc) -> tk.Frame:
        """Create a subtle 1px hairline shell around elevated journal sections."""
        palette = self._palette_provider()
        border = blend_hex(palette["panel"], palette["border"], 0.72)
        shell = tk.Frame(parent, background=border, bd=0, highlightthickness=0, padx=1, pady=1)
        self._framed_shells.append(shell)
        return shell

    def _build(self) -> None:
        start = "right" if self._rtl else "left"
        end = "left" if self._rtl else "right"
        anchor = "e" if self._rtl else "w"
        compound = "right" if self._rtl else "left"

        # Zone 1: Quiet Hero Strip (Today's real status & goal gauges).
        hero_shell = self._framed_card(self)
        hero_shell.pack(fill="x")
        # A separate engraved exhibition strip keeps decoration off the
        # metrics and preserves native controls, tab order and screen readers.
        exhibition = ttk.Frame(hero_shell, style="Card.TFrame")
        exhibition.pack(fill="x")
        self._landscape = tk.Canvas(exhibition, height=62, highlightthickness=0, bd=0)
        self._landscape.pack(side=end, fill="x", expand=True)
        self._landscape.bind("<Configure>", self._schedule_landscape)
        self._landscape_caption = ttk.Label(
            exhibition, style="CardTitle.TLabel",
            text={
                "es": "NEGEV  ·  BE'ER SHEVA",
                "en": "NEGEV  ·  BE'ER SHEVA",
                "he": "הנגב  ·  באר שבע",
            }.get(self.language, "NEGEV  ·  BE'ER SHEVA"),
            font=("Segoe UI", -12, "bold"), padding=(10, 4),
        )
        self._landscape_caption.pack(side=start, anchor=anchor)
        self.today = TodayStrip(hero_shell, self.language, self._open_today)
        self.today.pack(fill="x")

        # Zone 2: Controls Bar (Analytics view, range selector, vector actions).
        controls = ttk.Frame(self, style="Panel.TFrame")
        controls.pack(fill="x", pady=(14, 10))
        selectors: list[ttk.Combobox] = []
        for label, variable, options, width in (
            ("analytics_view", self.view_var, (self._daily_label, *self._chart_labels.values()), 25),
            ("calendar_range", self.range_var, ("7", "14", "30", "60", "90", "180", "365"), 7),
        ):
            field = ttk.Frame(controls, style="Panel.TFrame")
            field.pack(side=start, padx=(0, 12) if not self._rtl else (12, 0))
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
            selectors.append(combo)
            combo.pack(fill="x", pady=(3, 0))
            combo.bind("<<ComboboxSelected>>", lambda _event: self._show_chart())

        self._export_btn = ttk.Button(
            controls,
            text=" " + tr(self.language, "export_report_png"),
            compound=compound,
            command=self.export_png,
        )
        self._export_btn.pack(side=end, padx=(6, 0) if not self._rtl else (0, 6), anchor="s")
        self._refresh_btn = ttk.Button(
            controls,
            text=" " + tr(self.language, "refresh_charts"),
            compound=compound,
            command=self._show_chart,
        )
        self._refresh_btn.pack(side=end, padx=4, anchor="s")

        # Main Stage: Daily Rhythm Explorer / Full Matplotlib Analytics / Detailed Metrics.
        stage_shell = self._framed_card(self)
        stage_shell.pack(fill="both", expand=True)
        self.content = ttk.Frame(stage_shell, style="Panel.TFrame")
        self.content.pack(fill="both", expand=True)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)
        self.day_chart = DayChart(self.content, self.language)
        # A place-managed image contributes no requested size. A 1x1 frame can
        # remain unmapped after grid_remove on Tk 8.6 until the next resize.
        self.chart_host = ttk.Frame(self.content, style="Panel.TFrame", width=32, height=32)
        self.chart_host.bind("<Configure>", self._schedule_fit)
        self.chart_host.bind("<Map>", self._schedule_fit)
        self._report: Any = None
        self._resize_id: str | None = None
        self._preview = tk.Label(self.chart_host, borderwidth=0, highlightthickness=0)
        self._preview.place(relwidth=1, relheight=1)
        self.details = ttk.Frame(self.content, style="Panel.TFrame", padding=8)
        self._build_details()

        # Zone 3: Range KPI Summary Strip with original metric icons.
        summary_shell = self._framed_card(self)
        summary_shell.pack(fill="x", pady=(12, 0))
        summary = ttk.Frame(summary_shell, style="Card.TFrame", padding=(14, 11))
        summary.pack(fill="x")
        self.range_metrics = {}
        kpi_specs = (
            ("metric_tracked_days", "tracked", "calendar"),
            ("metric_average_steps", "average_steps", "steps"),
            ("metric_average_water", "average_water", "water"),
            ("metric_both_goals", "combined_goals", "goal"),
        )
        headers: list[ttk.Label] = []
        for i, (title, key, icon_name) in enumerate(kpi_specs):
            col = 4 - i if self._rtl else i
            summary.columnconfigure(col, weight=1, uniform="highlights")
            cell = ttk.Frame(summary, style="Card.TFrame")
            cell.grid(row=0, column=col, sticky="ew", padx=8)
            header_row = ttk.Frame(cell, style="Card.TFrame")
            header_row.pack(anchor=anchor)
            icon_lbl = ttk.Label(header_row, style="CardTitle.TLabel")
            icon_lbl.pack(side=start, padx=(0, 5) if not self._rtl else (5, 0))
            self._kpi_icon_labels[icon_name] = icon_lbl
            heading = ttk.Label(
                header_row,
                text=tr(self.language, title),
                style="CardTitle.TLabel",
                font=("Segoe UI", -12),
                justify=start,
            )
            heading.pack(side=start)
            headers.append(heading)
            self.range_metrics[key] = tk.StringVar()
            ttk.Label(
                cell,
                textvariable=self.range_metrics[key],
                style="CardValue.TLabel",
                font=("Segoe UI", -17, "bold"),
            ).pack(anchor=anchor, pady=(3, 0))
        self.toggle = ttk.Button(
            summary,
            text=tr(self.language, "all_metrics"),
            compound=compound,
            command=self.toggle_metrics,
        )
        self.toggle.grid(row=0, column=0 if self._rtl else 4, padx=6)
        self._refresh_chrome_icons()

        # Measure the panel instead of the screen: the Spanish sidebar is wider.
        # Preserve all commands and use a second line for longer metric labels.
        compact = False

        def fit_panel(event: tk.Event) -> None:
            nonlocal compact
            if compact == (event.width < 840):
                return
            compact = event.width < 840
            self.configure(padding=(7, 6) if compact else (16, 14))
            controls.pack_configure(pady=(6, 6) if compact else (14, 10))
            selectors[0].configure(width=17 if compact else 25)
            for button in (self._export_btn, self._refresh_btn, self.toggle):
                button.configure(padding=(6, 7) if compact else ())
            summary.configure(padding=(4, 5) if compact else (14, 11))
            summary_shell.pack_configure(pady=(6, 0) if compact else (12, 0))
            for heading in headers:
                heading.configure(wraplength=78 if compact else 0)

        self.bind("<Configure>", fit_panel, add="+")

    def _schedule_landscape(self, _event: tk.Event | None = None) -> None:
        if self._landscape_job:
            self._landscape.after_cancel(self._landscape_job)
        self._landscape_job = self._landscape.after(70, self._draw_landscape)

    def _draw_landscape(self) -> None:
        """Fit the exhibition to the actual screen, without stretching or covering UI."""
        self._landscape_job = None
        from PIL import Image, ImageDraw, ImageOps, ImageTk

        width, height = self._landscape.winfo_width(), self._landscape.winfo_height()
        if width < 12 or height < 12:
            return
        source = horizon()
        if self._rtl:
            source = ImageOps.mirror(source)
        image = ImageOps.fit(source, (width, height), method=Image.Resampling.LANCZOS, centering=(.5, .58))
        # On extremely wide strips expose a second lower crop, where the
        # luminous running lanes are visible, rather than horizontally stretching.
        if width / height > 7:
            crop_width = min(source.width, round(source.height * width / height))
            image = ImageOps.fit(source.crop(((source.width-crop_width)//2, 430, (source.width+crop_width)//2, 810)), (width,height), method=Image.Resampling.LANCZOS, centering=(.5,.65))
        palette = self._palette_provider()
        pen = ImageDraw.Draw(image)
        pen.line((0,height-1,width,height-1), fill=palette["accent"], width=1)
        self._landscape_image = ImageTk.PhotoImage(image, master=self)
        self._landscape.delete("landscape")
        self._landscape.create_image(0,0, image=self._landscape_image, anchor="nw", tags=("landscape",))


    def _build_details(self) -> None:
        anchor = "e" if self._rtl else "w"
        side = "right" if self._rtl else "left"
        info = ttk.Frame(self.details, style="Card.TFrame", padding=16)
        info.pack(side=side, fill="both", expand=True, padx=6, pady=4)
        info.columnconfigure(0 if self._rtl else 1, weight=1)
        ttk.Label(info, text=tr(self.language, "history_title"), style="CardValue.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=anchor, pady=(0, 8)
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
            ).grid(row=row, column=int(self._rtl), sticky=anchor, pady=2)
            ttk.Label(
                info,
                textvariable=self.metric_vars[key],
                style="CardValue.TLabel",
                font=("Segoe UI", -13, "bold"),
            ).grid(row=row, column=int(not self._rtl), sticky="w" if self._rtl else "e", padx=6, pady=2)
        notes = ttk.Frame(self.details, style="Card.TFrame", padding=16)
        notes.pack(side=side, fill="both", expand=True, padx=6, pady=4)
        ttk.Label(notes, text=tr(self.language, "signal_summary"), style="CardValue.TLabel").pack(
            anchor=anchor, pady=(0, 6)
        )
        for name, variable in (
            ("step_progress", self.step_goal_var),
            ("water_progress", self.water_goal_var),
            ("both_progress", self.both_goal_var),
        ):
            line = ttk.Frame(notes, style="Card.TFrame")
            line.pack(fill="x", pady=4)
            ttk.Label(line, textvariable=variable, style="CardTitle.TLabel", font=("Segoe UI", -12)).pack(
                side=side
            )
            meter = ttk.Progressbar(line, maximum=100, length=80)
            meter.pack(side=side, fill="x", expand=True, padx=10)
            setattr(self, name, meter)
        scroll = ttk.Scrollbar(notes)
        scroll.pack(side="left" if self._rtl else "right", fill="y", pady=(8, 0))
        self.insight_text = tk.Text(
            notes,
            height=1,
            width=35,
            wrap="word",
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            padx=10,
            pady=8,
            spacing1=2,
            spacing3=4,
            font=("Segoe UI", -13),
            state="disabled",
            takefocus=1,
            yscrollcommand=scroll.set,
        )
        self.insight_text.pack(fill="both", expand=True, pady=(8, 0))
        scroll.configure(command=self.insight_text.yview)
        self._apply_text_palette()

    def _refresh_chrome_icons(self) -> None:
        """Apply theme-aware vector icons and hairline colors when widgets are mounted."""
        if not hasattr(self, "_icons"):
            return
        palette = self._palette_provider()
        self._icon_refs.clear()
        border = blend_hex(palette["panel"], palette["border"], 0.72)
        for shell in getattr(self, "_framed_shells", ()):
            if shell.winfo_exists():
                shell.configure(background=border)
        if hasattr(self, "_refresh_btn"):
            ref_icon = self._icons.get("refresh", palette, 16, state="default")
            self._icon_refs.append(ref_icon)
            self._refresh_btn.configure(image=ref_icon)
        if hasattr(self, "_export_btn"):
            exp_icon = self._icons.get("export", palette, 16, state="default")
            self._icon_refs.append(exp_icon)
            self._export_btn.configure(image=exp_icon)
        for icon_name, label_widget in getattr(self, "_kpi_icon_labels", {}).items():
            kpi_icon = self._icons.get(icon_name, palette, 16, state="default")
            self._icon_refs.append(kpi_icon)
            label_widget.configure(image=kpi_icon)
        if hasattr(self, "toggle"):
            toggle_icon = self._icons.get(
                "trend" if self._details else "journal", palette, 16, state="default"
            )
            self._icon_refs.append(toggle_icon)
            self.toggle.configure(image=toggle_icon)

    def _show_chart(self) -> None:
        self._details = False
        self.refresh_chart()

    def toggle_metrics(self) -> None:
        """Switch in place without resizing or hiding any chart controls."""
        self._details = not self._details
        self._select_content()

    def _select_content(self) -> None:
        self.toggle.configure(text=" " + tr(self.language, "back_chart" if self._details else "all_metrics"))
        if hasattr(self, "_icons"):
            toggle_icon = self._icons.get(
                "trend" if self._details else "journal",
                self._palette_provider(),
                16,
                state="default",
            )
            self._icon_refs.append(toggle_icon)
            self.toggle.configure(image=toggle_icon)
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
        self._refresh_chrome_icons()
        self._schedule_landscape()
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
            try:
                self.chart_host.after_cancel(self._resize_id)
            except tk.TclError:
                pass
            self._resize_id = None

    def destroy(self) -> None:
        """Release Tcl timers and retained icon caches before removal."""
        self._cancel_resize()
        if self._landscape_job:
            try:
                self._landscape.after_cancel(self._landscape_job)
            except tk.TclError:
                pass
            self._landscape_job = None
        if hasattr(self, "_icons"):
            self._icons.clear()
            self._icon_refs.clear()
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
        """Refresh embedded chart, chrome icons, and sidebar colors after a theme change.

        Returns:
            None.

        Example:
            >>> panel.apply_theme()  # doctest: +SKIP
        """
        if hasattr(self, "_icons"):
            self._icons.clear()
        self._apply_text_palette()
        self._refresh_chrome_icons()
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
        surface = blend_hex(palette["panel"], palette["panel_alt"], 0.65)
        border = blend_hex(palette["panel_alt"], palette["border"], 0.72)
        self.insight_text.configure(
            background=surface,
            foreground=palette["text"],
            insertbackground=palette["text"],
            highlightbackground=border,
            highlightcolor=palette["accent"],
            selectbackground=palette["accent_alt"],
            selectforeground="#ffffff",
        )
