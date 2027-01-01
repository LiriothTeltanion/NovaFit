"""A read-only instrument panel for each of the nine desktop rooms."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from datetime import date, timedelta
from statistics import median
from tkinter import ttk

from .config import AppSettings
from .models import HealthEntry
from .workouts import WorkoutSession

ROOMS = {
    "week": ("days steps minutes", "entries training", "Your rhythm", "Tu ritmo", "הקצב שלך"),
    "analytics": ("median water peak", "week entries", "Typical day", "Un día típico", "יום טיפוסי"),
    "training": (
        "sessions minutes longest",
        "week recommendations",
        "Session breakdown",
        "Mapa de sesiones",
        "מפת אימונים",
    ),
    "add": ("days moods notes", "entries week", "Diary coverage", "Tu diario", "היומן שלך"),
    "entries": ("first last days", "add analytics", "Date range", "Intervalo registrado", "טווח תאריכים"),
    "motivation": (
        "active kinds overlap",
        "training week",
        "Variety",
        "Variedad y constancia",
        "גיוון והתמדה",
    ),
    "recommendations": (
        "days active rest",
        "training analytics",
        "Available context",
        "Datos disponibles",
        "מידע זמין",
    ),
    "profiles": ("stepgoal watergoal days", "week add", "Current profile", "Perfil actual", "פרופיל נוכחי"),
    "tools": ("days sessions notes", "entries profiles", "Local inventory", "Inventario local", "מלאי מקומי"),
}
LABELS = {
    "lens": ("Details", "Detalles", "פרטים"),
    "close": ("Close", "Cerrar", "סגירה"),
    "span": ("Days through today", "Días hasta hoy", "ימים עד היום"),
    "days": ("Diary days", "Días con registro", "ימים ביומן"),
    "steps": ("Total steps", "Pasos totales", "סך הצעדים"),
    "minutes": ("Minutes", "Minutos", "דקות"),
    "median": ("Median steps", "Mediana de pasos", "חציון צעדים"),
    "water": ("Mean water (L)", "Agua media (L)", "ממוצע מים בליטרים"),
    "peak": ("Most steps", "Máximo de pasos", "שיא צעדים"),
    "sessions": ("Sessions", "Sesiones", "אימונים"),
    "longest": ("Longest (min)", "Más larga (min)", "הארוך ביותר בדקות"),
    "moods": ("Mood entries", "Con ánimo", "דיווחי מצב רוח"),
    "notes": ("Diary notes", "Notas del diario", "הערות ביומן"),
    "first": ("First entry", "Primer registro", "רישום ראשון"),
    "last": ("Latest entry", "Último registro", "רישום אחרון"),
    "active": ("Training days", "Días de entreno", "ימי אימון"),
    "kinds": ("Activities", "Tipos de actividad", "סוגי פעילות"),
    "overlap": ("Both logged", "Ambos registros", "שני הרישומים"),
    "rest": ("No records", "Días sin datos", "ימים ללא מידע"),
    "stepgoal": ("Step goal", "Meta de pasos", "יעד צעדים"),
    "watergoal": ("Water goal (L)", "Meta de agua (L)", "יעד מים בליטרים"),
    "legend": (
        "Diary above · Training below · Oldest first",
        "Diario arriba · Entreno abajo · Desde el día más antiguo",
        "יומן למעלה · אימון למטה · מהיום המוקדם ביותר",
    ),
    "empty": (
        "No saved records in this window",
        "Sin registros guardados en este intervalo",
        "אין רישומים בטווח הזה",
    ),
    "hint": (
        "Saved data only · Missing days are not zeroes",
        "Solo datos guardados · Un día sin registro no cuenta como cero",
        "נתונים שמורים בלבד · ימים חסרים אינם אפס",
    ),
}


def _index(language: str) -> int:
    return {"es": 1, "he": 2}.get(language, 0)


def lens_label(language: str) -> str:
    return LABELS["lens"][_index(language)] + "   F2"


def snapshot(
    entries: list[HealthEntry], sessions: list[WorkoutSession], settings: AppSettings, today: date, span: int
) -> tuple[dict[str, str], list[tuple[bool, bool]]]:
    """Count distinct dates; retain multiple workouts per date. Never read note text for display."""
    start = today - timedelta(days=span - 1)
    log = [e for e in entries if start <= e.entry_date <= today]
    workouts = [s for s in sessions if start <= s.session_date <= today]
    days = {e.entry_date for e in log}
    training = {s.session_date for s in workouts}
    steps = [e.steps for e in log]
    mins = [s.duration_min for s in workouts]
    values = {
        "days": str(len(days)),
        "active": str(len(training)),
        "overlap": str(len(training & days)),
        "rest": str(span - len(training | days)),
        "kinds": str(len({s.kind for s in workouts})),
        "steps": f"{sum(steps):,}" if steps else "—",
        "minutes": str(sum(mins)) if mins else "—",
        "median": f"{median(steps):,}".removesuffix(".0") if steps else "—",
        "water": f"{sum(e.water_l for e in log) / len(log):.2f}" if log else "—",
        "peak": f"{max(steps):,}" if steps else "—",
        "longest": str(max(mins)) if mins else "—",
        "sessions": str(len(workouts)),
        "moods": str(sum(bool(e.mood) for e in log)),
        "notes": str(sum(bool(e.note) for e in log)),
        "first": min(days).isoformat() if days else "—",
        "last": max(days).isoformat() if days else "—",
        "stepgoal": f"{settings.step_goal:,}",
        "watergoal": str(settings.water_goal_l),
    }
    return values, [(d in days, d in training) for d in (start + timedelta(days=i) for i in range(span))]


def open_lens(
    root: tk.Tk,
    room: str,
    language: str,
    p: dict[str, str],
    names: dict[str, str],
    entries: list[HealthEntry],
    sessions: list[WorkoutSession],
    settings: AppSettings,
    navigate: Callable[[str], None],
    icon: object,
) -> None:
    i = _index(language)
    metrics, targets, *titles = ROOMS[room]
    rtl = i == 2
    side = "right" if rtl else "left"

    def tr(key: str) -> str:
        return LABELS[key][i]

    today = date.today()
    win = tk.Toplevel(root, background=p["panel"])
    win.transient(root)
    win.title(names[room] + " · " + titles[i])
    win.resizable(False, False)

    def label(parent: tk.Misc, content: str, color: str, size: int) -> tk.Label:
        return tk.Label(
            parent, text=content, fg=p[color], bg=parent.cget("background"), font=("Segoe UI", -size, "bold")
        )

    head = tk.Frame(win, bg=p["panel_alt"], padx=18, pady=12)
    head.pack(fill="x")
    header = label(head, titles[i], "text", 21)
    header.configure(image=str(icon), compound=side, padx=10)
    header.pack(side=side)
    ttk.Button(head, text=tr("close"), command=win.destroy).pack(side="left" if rtl else "right")
    win.bind("<Escape>", lambda _: win.destroy())
    body = tk.Frame(win, bg=p["panel"], padx=18, pady=15)
    body.pack(fill="x")
    control = tk.Frame(body, bg=p["panel"])
    control.pack(fill="x")
    label(control, tr("span"), "muted", 14).pack(side=side, padx=6)
    grid = tk.Frame(body, bg=p["panel"])
    grid.pack(fill="x", pady=14)
    readouts = {}
    for key in metrics.split():
        card = tk.Frame(grid, bg=p["panel_alt"], pady=10)
        card.pack(side=side, padx=3, fill="both", expand=True)
        label(card, tr(key), "text", 14).pack()
        readouts[key] = label(card, "", "accent", 20)
        readouts[key].configure(width=13)
        readouts[key].pack()
    chart = tk.Canvas(body, width=540, height=54, bg=p["panel"], highlightthickness=0)
    chart.pack()
    legend = label(body, "", "text", 14)
    legend.pack()
    label(body, tr("hint"), "muted", 13).pack(pady=(4, 14))
    links = tk.Frame(body, bg=p["panel"])
    links.pack(fill="x")

    def jump(key: str) -> None:
        win.destroy()
        navigate(key)

    for key in targets.split():
        ttk.Button(links, text=names[key], command=lambda k=key: jump(k)).pack(
            side=side, expand=True, fill="x", padx=3
        )
    span = tk.IntVar(win, 7)

    def refresh() -> None:
        data, bands = snapshot(entries, sessions, settings, today, span.get())
        for key, widget in readouts.items():
            widget.configure(text=data[key])
        chart.delete("all")
        stride = 540 / len(bands)
        for idx, pair in enumerate(bands):
            x = (len(bands) - 1 - idx if rtl else idx) * stride
            for row, active in enumerate(pair):
                y = 4 + row * 23
                color = p[("accent", "accent_alt")[row]] if active else p["border"]
                chart.create_rectangle(
                    x + 2, y, x + stride - 2, y + 16, outline=color, fill=color if active else ""
                )
        legend.configure(text=tr("legend" if any(a or b for a, b in bands) else "empty"))

    style = ttk.Style(win)
    style.configure(
        "Lens.TRadiobutton",
        background=p["panel"],
        foreground=p["text"],
        font=("Segoe UI", -15, "bold"),
        padding=5,
    )
    style.map("Lens.TRadiobutton", background=[("active", p["panel_alt"]), ("selected", p["panel_alt"])])
    for n in (7, 14, 30):
        ttk.Radiobutton(
            control, style="Lens.TRadiobutton", text=str(n), variable=span, value=n, command=refresh
        ).pack(side=side, padx=10)
    refresh()
    win.update_idletasks()
    x = root.winfo_rootx() + (root.winfo_width() - win.winfo_reqwidth()) // 2
    y = root.winfo_rooty() + (root.winfo_height() - win.winfo_reqheight()) // 2
    win.geometry(f"+{max(0, x)}+{max(0, y)}")
    win.grab_set()
    win.focus_set()
