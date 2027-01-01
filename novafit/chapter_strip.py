"""Compact chapter instruments with original vector art and safe entry shortcuts."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from .themes import blend_hex

# Decorative vector traces, not measurements or recommended training targets.
ROOMS = {
    "week": ("WEEK  /  JOURNAL", "SEMANA  /  DIARIO", "שבוע  /  יומן", (6, 12, 8, 18, 14, 7, 11)),
    "analytics": (
        "ANALYTICS  /  TRENDS",
        "ANÁLISIS  /  TENDENCIAS",
        "ניתוח  /  מגמות",
        (3, 9, 5, 14, 12, 19, 16),
    ),
    "training": ("TRAINING  /  TRACK", "ENTRENO  /  PISTA", "אימון  /  מסלול", (2, 2, 19, 19, 2, 2, 13)),
    "add": ("DAILY  /  FIELD NOTES", "DIARIO  /  BITÁCORA", "יומן  /  רשימות", (17, 17, 12, 12, 7, 7, 3)),
    "entries": (
        "ARCHIVE  /  LIBRARY",
        "ARCHIVO  /  BIBLIOTECA",
        "ארכיון  /  ספרייה",
        (4, 15, 4, 15, 4, 15, 4),
    ),
    "motivation": (
        "MOTIVATION  /  HORIZON",
        "MOTIVACIÓN  /  HORIZONTE",
        "מוטיבציה  /  אופק",
        (2, 6, 13, 20, 13, 6, 2),
    ),
    "recommendations": (
        "COACH  /  COMPASS",
        "ORIENTACIÓN  /  BRÚJULA",
        "הכוונה  /  מצפן",
        (10, 10, 2, 20, 2, 10, 10),
    ),
    "profiles": (
        "PROFILES  /  IDENTITIES",
        "PERFILES  /  IDENTIDADES",
        "פרופילים  /  זהויות",
        (14, 17, 10, 4, 10, 17, 14),
    ),
    "tools": ("TOOLS  /  WORKSHOP", "HERRAMIENTAS  /  TALLER", "כלים  /  סדנה", (5, 5, 15, 15, 10, 10, 20)),
}


class ChapterStrip(ttk.Frame):
    """Show a distinct instrument trace in every room. Action buttons stay keyboard-accessible."""

    def __init__(
        self,
        parent: ttk.Frame,
        language: str,
        open_today: Callable[[], None],
        open_training: Callable[[], None],
    ) -> None:
        super().__init__(parent, style="Panel.TFrame")
        self.i = {"es": 1, "he": 2}.get(language, 0)
        self.rtl = self.i == 2
        self.room = "week"
        self.number = 1
        self.palette: dict[str, str] = {}
        self.caption = ""
        side = "right" if self.rtl else "left"
        actions = ttk.Frame(self, style="Panel.TFrame")
        actions.pack(side=side, padx=5, pady=2)
        ttk.Button(actions, text=("Today", "Hoy", "היום")[self.i], command=open_today).pack(
            side=side, padx=(0, 3)
        )
        ttk.Button(actions, text=("Training", "Entreno", "אימון")[self.i], command=open_training).pack(
            side=side
        )
        self.art = tk.Canvas(self, height=43, width=1, bd=0, highlightthickness=0, takefocus=False)
        self.art.pack(fill="both", side=side, expand=True)
        self.art.bind("<Configure>", self.draw)

    def select(self, room: str, number: int, caption: str, colors: dict[str, str]) -> None:
        self.room = room
        self.number = number
        self.caption = caption
        self.palette = colors
        self.draw()

    def draw(self, event: tk.Event | None = None) -> None:
        c, p = self.art, self.palette
        if not p:
            return
        w, h = c.winfo_width(), c.winfo_height()
        c.delete("all")
        c.configure(bg=p["panel_alt"])
        if w < 80 or h < 12:
            return

        def x(n: float) -> float:
            return w - n if self.rtl else n

        accent = p["accent"]
        dark = blend_hex(p["panel_alt"], p["border"], 0.25)
        anchor = "e" if self.rtl else "w"
        # The numbered room badge is a navigational landmark, not a score.
        c.create_rectangle(x(3), 3, x(45), h - 3, fill=p["panel"], outline=accent)
        c.create_text(x(24), h / 2, text=f"{self.number:02}", fill=accent, font=("Consolas", -20, "bold"))
        label = ROOMS[self.room][self.i] if w > 260 else self.caption
        c.create_text(x(56), h / 2, text=label, fill=p["text"], font=("Segoe UI", -13, "bold"), anchor=anchor)
        if w > 440:
            start, stop = w - 157, w - 12
            if w > 500:
                c.create_text(
                    x(start - 6),
                    h / 2,
                    text=("ART", "ARTE", "איור")[self.i],
                    fill=p["muted"],
                    font=("Segoe UI", -10, "bold"),
                    anchor="w" if self.rtl else "e",
                )
            for line in range(5, h, 7):
                c.create_line(x(start), line, x(stop), line, fill=dark)
            points = []
            for j, val in enumerate(ROOMS[self.room][3]):
                xx = x(start + j * (stop - start) / 6)
                yy = (h - 9) - val * (h - 16) / 20
                points.extend((xx, yy))
                c.create_line(xx, h - 5, xx, yy, fill=dark, width=2)
            c.create_line(*points, fill=accent, width=2)
            for xx, yy in zip(points[::2], points[1::2], strict=True):
                c.create_oval(xx - 2, yy - 2, xx + 2, yy + 2, fill=p["accent_alt"], outline="")
