"""Responsive, keyboard-friendly instrument rail for the desktop shell."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Mapping
from tkinter import font

from .themes import blend_hex


class StageRail(tk.Canvas):
    """Show the current workspace and its keyboard route, never health data."""

    def __init__(self, master: tk.Misc, rtl: bool) -> None:
        super().__init__(master, height=48, width=1, highlightthickness=0, bd=0, takefocus=False)
        self.rtl = rtl
        self.caption = ""
        self.index = 0
        self.colors: Mapping[str, str] = {}
        self.face = font.Font(root=self, family="Segoe UI", size=-14, weight="bold")
        self.bind("<Configure>", self._draw)

    def select(self, caption: str, index: int, colors: Mapping[str, str]) -> None:
        self.caption, self.index, self.colors = caption, index, colors
        self.configure(background=colors["panel"])
        self._draw()

    def _draw(self, event: tk.Event | None = None) -> None:
        self.delete("rail")
        w, p = self.winfo_width(), self.colors
        if not p or w < 140:
            return

        def x(i: int) -> int:
            return w - i if self.rtl else i

        edge = "e" if self.rtl else "w"
        track = blend_hex(p["border"], p["accent"], 0.25)
        for i in range(9):
            pos = 5 + i * 14
            color = p["accent"] if i == self.index else track
            self.create_line(
                x(pos), 40, x(pos + 9), 40, fill=color, width=4 if i == self.index else 2, tags="rail"
            )
        room = self.face.measure(self.caption)
        if room + 12 < w:
            self.create_text(
                x(5), 21, text=self.caption, fill=p["text"], font=self.face, anchor=edge, tags="rail"
            )
        if w > max(room + 88, 212):
            self.create_text(
                x(w - 6),
                21,
                text=f"Alt + {self.index + 1}",
                font=("Consolas", -12),
                anchor="w" if self.rtl else "e",
                fill=p["accent"],
                tags="rail",
            )
        if w > max(room + 186, 310):
            start, stop = max(145, room + 16), w - 80
            mid = (start + stop) // 2
            for dy in (0, 4):
                self.create_line(
                    x(start),
                    22 + dy,
                    x(mid - 18),
                    22 + dy,
                    x(mid - 9),
                    13 + dy,
                    x(stop - 9),
                    13 + dy,
                    x(stop),
                    22 + dy,
                    fill=track,
                    tags="rail",
                )
            self.create_oval(x(stop) - 3, 19, x(stop) + 3, 25, fill=p["accent_alt"], outline="", tags="rail")
