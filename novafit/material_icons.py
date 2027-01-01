"""Original miniature sports objects for NovaFit. Pillow-only, no external assets."""

from __future__ import annotations

import math
from collections.abc import Mapping

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from .themes import hex_to_rgb

N = 128
RGB = tuple[int, int, int]
SILVER = (183, 209, 224)
COBALT = (52, 104, 221)
MINT = (93, 239, 199)
CYAN = (48, 198, 247)
RUBBER = (32, 47, 68)
PAPER = (224, 239, 248)
GOLD = (246, 178, 77)
BLACK = (10, 23, 42)


def mix(a: RGB, b: RGB, t: float) -> RGB:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))  # type: ignore[return-value]


class Studio:
    """Layered relief with brushed directional lighting and contact shadows."""

    def __init__(self, accent: RGB, blue: RGB) -> None:
        self.img = Image.new("RGBA", (N, N))
        self.accent, self.blue = accent, blue

    def mask(self, kind, box, radius=8):
        mask = Image.new("L", (N, N))
        d = ImageDraw.Draw(mask)
        if kind == "round":
            d.rounded_rectangle(box, radius=radius, fill=255)
        elif kind == "ellipse":
            d.ellipse(box, fill=255)
        else:
            d.polygon(box, fill=255)
        return mask

    def paint(self, kind, box, color, radius=8, material="metal", depth=3):
        mask = self.mask(kind, box, radius)
        if depth:
            under = Image.new("L", (N, N))
            under.paste(mask, (1, depth))
            shade = Image.new("RGBA", (N, N), mix(color, BLACK, 0.81) + (255,))
            shade.putalpha(under)
            self.img.alpha_composite(shade)
        bbox = mask.getbbox()
        if bbox is None:
            return
        x0, y0, x1, y1 = bbox
        top = mix(color, (255, 255, 255), 0.64 if material == "metal" else 0.27)
        bottom = mix(color, BLACK, 0.52)
        # Gradient covers the whole shape and a small bright specular shoulder.
        stripe = Image.new("RGB", (1, y1 - y0))
        for yy in range(y1 - y0):
            t = yy / max(1, y1 - y0 - 1)
            if material == "metal":
                c = (
                    mix(top, color, t / 0.28)
                    if t < 0.28
                    else mix(color, top, (t - 0.28) / 0.22)
                    if t < 0.50
                    else mix(top, bottom, (t - 0.50) / 0.50)
                )
                c = mix(c, (235, 252, 255), 0.10 if yy % 3 == 0 else 0)
            else:
                c = mix(top, bottom, t)
                if material == "glass" and t < 0.36:
                    c = mix(c, (238, 255, 255), 0.40 * (1 - t / 0.36))
            stripe.putpixel((0, yy), c)
        lay = Image.new("RGBA", (N, N))
        lay.paste(stripe.resize((x1 - x0, y1 - y0)), (x0, y0))
        lay.putalpha(mask)
        self.img.alpha_composite(lay)
        # Real bevel: a fine bright edge on one side only.
        edge = Image.new("L", (N, N))
        edge.paste(mask, (0, 2))
        from PIL import ImageChops

        edge = ImageChops.subtract(mask, edge)
        shine = Image.new("RGBA", (N, N), (240, 252, 255, 180))
        shine.putalpha(edge.point(lambda x: round(0.68 * x)))
        self.img.alpha_composite(shine)

    def rr(self, box, color, radius=8, material="metal", depth=3):
        self.paint("round", box, color, radius, material, depth)

    def ellipse(self, box, color, material="metal", depth=3):
        self.paint("ellipse", box, color, material=material, depth=depth)

    def poly(self, points, color, material="metal", depth=3):
        self.paint("polygon", points, color, material=material, depth=depth)

    def line(self, points, color, width=4):
        d = ImageDraw.Draw(self.img)
        d.line(points, fill=color, width=width, joint="curve")
        for x, y in (points[0], points[-1]):
            d.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=color)

    def arc(self, box, start, end, color, width):
        ImageDraw.Draw(self.img).arc(box, start, end, fill=color, width=width)

    def screw(self, x, y):
        self.ellipse((x - 3, y - 3, x + 3, y + 3), SILVER, depth=1)
        self.line([(x - 1, y + 1), (x + 1, y - 1)], RUBBER, 1)

    def device(self):
        self.rr((13, 19, 115, 108), SILVER, 12)
        self.rr((19, 25, 109, 98), RUBBER, 7, "rubber", 1)
        for x, y in [(21, 103), (107, 103)]:
            self.screw(x, y)

    def arrow(self, x=64, y=25, color=CYAN):
        self.poly(
            [
                (x, y),
                (x + 25, y + 26),
                (x + 10, y + 26),
                (x + 10, y + 59),
                (x - 10, y + 59),
                (x - 10, y + 26),
                (x - 25, y + 26),
            ],
            color,
        )

    def badge(self, name):
        a, b = self.accent, self.blue
        if name == "app":
            self.rr((9, 9, 119, 119), b, 26)
            self.rr((17, 17, 111, 110), RUBBER, 22, "rubber")
            self.ellipse((44, 21, 85, 62), GOLD, "glass", 0)
            self.rr((35, 45, 94, 72), RUBBER, 7, "rubber", 0)
            pts = [(22, 72), (38, 72), (48, 49), (62, 89), (76, 60), (87, 72), (106, 72)]
            self.line(pts, BLACK, 10)
            self.line(pts, a, 6)
        elif name in {"week", "dashboard", "trend"}:
            self.device()
            for y in (43, 61, 80):
                self.line([(25, y), (103, y)], (51, 76, 104), 2)
            if name == "week":
                for i, h in enumerate((26, 42, 32, 55, 38, 61, 48)):
                    self.rr((24 + i * 11, 88 - h, 30 + i * 11, 91), a if i % 2 else b, 2, "glass", 1)
            elif name == "dashboard":
                self.arc((30, 34, 99, 103), 195, 345, b, 9)
                self.arc((30, 34, 99, 103), 195, 300, a, 8)
                self.line([(64, 68), (85, 45)], PAPER, 5)
                self.ellipse((58, 62, 70, 74), SILVER)
                self.rr((40, 80, 89, 90), CYAN, 3, "glass", 1)
            else:
                self.line([(26, 86), (26, 32)], SILVER, 3)
                self.line([(26, 86), (102, 86)], SILVER, 3)
                pts = [(30, 76), (47, 60), (62, 69), (85, 41), (99, 34)]
                self.line(pts, BLACK, 9)
                self.line(pts, a, 5)
                self.poly([(102, 30), (96, 47), (85, 33)], a, "glass", 1)
        elif name == "motivation":
            # Medal, fabric ribbon and machined star.
            self.poly([(26, 13), (46, 13), (64, 59), (46, 67)], b, "rubber")
            self.poly([(82, 13), (102, 13), (82, 67), (64, 59)], a, "rubber")
            self.ellipse((25, 42, 103, 119), GOLD)
            self.ellipse((35, 52, 93, 110), SILVER)
            self.ellipse((39, 56, 89, 106), GOLD, "glass")
            pts = [
                (
                    64 + 25 * (1 if i % 2 == 0 else 0.43) * math.cos(i * math.pi / 5 - math.pi / 2),
                    81 + 25 * (1 if i % 2 == 0 else 0.43) * math.sin(i * math.pi / 5 - math.pi / 2),
                )
                for i in range(10)
            ]
            self.poly(pts, b)
        elif name == "recommendations":
            # Trainer clipboard, not invented personal guidance.
            self.rr((23, 15, 106, 114), b, 10)
            self.rr((29, 24, 100, 108), PAPER, 5, "rubber", 1)
            self.rr((47, 11, 82, 27), SILVER, 5)
            for y in (43, 65, 88):
                self.line([(35, y), (40, y + 5), (49, y - 5)], (35, 136, 108), 5)
                self.line([(58, y), (87, y)], (77, 107, 134), 4)
        elif name == "add":
            self.rr((20, 20, 108, 108), b, 21)
            self.rr((26, 26, 102, 101), RUBBER, 16, "rubber")
            self.rr((54, 35, 74, 93), a, 5)
            self.rr((35, 54, 93, 74), a, 5)
        elif name == "training":
            self.rr((14, 55, 114, 74), SILVER, 5)
            for x, w, h in ((13, 14, 45), (29, 19, 67), (80, 19, 67), (101, 14, 45)):
                self.rr((x, 64 - h // 2, x + w, 64 + h // 2), RUBBER, 6, "rubber", 4)
                self.rr((x + 3, 64 - h // 2 + 6, x + w - 3, 64 + h // 2 - 5), b if h > 50 else a, 3)
            for x in range(54, 76, 5):
                self.line([(x, 57), (x - 4, 72)], (74, 105, 128), 2)
        elif name in {"records", "journal"}:
            self.rr((12, 22, 116, 111), b, 9)
            if name == "journal":
                self.poly([(19, 24), (55, 28), (64, 35), (64, 106), (19, 96)], PAPER, "rubber")
                self.poly([(64, 35), (75, 28), (109, 24), (109, 96), (64, 106)], PAPER, "rubber")
                self.line([(64, 35), (64, 106)], RUBBER, 2)
                for y in (46, 61, 76):
                    self.line([(28, y), (53, y + 4)], (80, 111, 139), 3)
                    self.line([(77, y + 4), (101, y)], (80, 111, 139), 3)
            else:
                self.rr((30, 23, 106, 103), PAPER, 4, "rubber")
                for y in (35, 54, 73, 92):
                    self.rr((18, y - 3, 32, y + 3), SILVER, 3)
                    self.line([(42, y), (92, y)], (89, 121, 143), 3)
                self.poly([(82, 23), (98, 23), (98, 50), (90, 43), (82, 50)], a)
        elif name == "profiles":
            self.rr((20, 16, 108, 111), SILVER, 14)
            self.rr((28, 24, 100, 95), b, 10, "glass", 1)
            self.ellipse((47, 31, 82, 65), SILVER)
            self.ellipse((36, 62, 93, 104), SILVER)
            self.rr((24, 93, 104, 111), b, 5)
            self.rr((43, 100, 84, 105), a, 2)
        elif name == "tools":
            self.device()
            for y, x in ((42, 43), (62, 82), (82, 58)):
                self.rr((28, y - 3, 100, y + 3), BLACK, 2, "rubber", 0)
                self.rr((x - 8, y - 8, x + 8, y + 8), SILVER, 4)
                self.line([(x, y - 5), (x, y + 5)], a, 3)
        elif name == "language":
            self.ellipse((12, 12, 116, 116), b, "glass")
            self.arc((17, 17, 111, 111), 0, 360, SILVER, 4)
            self.arc((43, 16, 85, 111), 0, 360, PAPER, 3)
            self.arc((18, 33, 110, 95), 0, 180, a, 4)
            self.arc((18, 33, 110, 95), 180, 360, a, 4)
            self.line([(16, 64), (112, 64)], PAPER, 3)
            self.arc((21, 21, 103, 103), 193, 255, (219, 255, 255), 7)
        elif name == "theme":
            self.ellipse((13, 13, 115, 115), SILVER)
            self.ellipse((20, 20, 108, 108), RUBBER, "rubber", 0)
            self.ellipse((31, 30, 88, 94), SILVER)
            # Overlay dark disc to reveal a metal crescent, while distinct sun shines.
            self.ellipse((52, 20, 100, 78), RUBBER, "rubber", 0)
            self.ellipse((76, 41, 99, 64), GOLD, "glass")
        elif name == "steps":
            # Running shoe: molded blue upper, laced tongue and segmented outsole.
            self.poly(
                [
                    (16, 70),
                    (26, 52),
                    (48, 20),
                    (62, 21),
                    (69, 56),
                    (86, 68),
                    (111, 69),
                    (119, 92),
                    (112, 101),
                    (15, 101),
                    (7, 91),
                ],
                b,
                "rubber",
            )
            self.poly(
                [(13, 89), (48, 87), (77, 83), (110, 84), (119, 92), (111, 107), (14, 107), (7, 98)],
                SILVER,
                "rubber",
            )
            self.line([(14, 100), (112, 100)], RUBBER, 6)
            self.poly([(28, 55), (45, 29), (59, 28), (67, 55), (53, 64)], a, "rubber")
            for i in range(4):
                self.line([(33 + i * 4, 45 + i * 6), (57 + i * 4, 41 + i * 6)], PAPER, 4)
            self.poly([(73, 72), (103, 73), (109, 83), (82, 83)], a, "glass")
            for x in range(22, 110, 17):
                self.line([(x, 102), (x - 3, 109)], RUBBER, 3)
        elif name == "water":
            # Translucent water bottle, molded grip and cap.
            self.rr((39, 13, 89, 33), SILVER, 6)
            self.poly(
                [(43, 29), (85, 29), (97, 49), (97, 104), (88, 115), (40, 115), (30, 104), (30, 49)],
                CYAN,
                "glass",
            )
            self.rr((34, 59, 93, 101), b, 7, "glass", 1)
            self.line([(40, 46), (40, 91)], (206, 252, 255), 5)
            for y in (68, 80, 92):
                self.line([(78, y), (90, y)], (187, 244, 255), 2)
            for x in range(45, 87, 7):
                self.line([(x, 13), (x, 26)], RUBBER, 2)
        elif name == "goal":
            self.ellipse((10, 10, 118, 118), SILVER)
            self.ellipse((18, 18, 110, 110), b)
            self.ellipse((29, 29, 99, 99), PAPER, "rubber")
            self.ellipse((40, 40, 88, 88), a)
            self.ellipse((51, 51, 77, 77), b)
            self.line([(64, 64), (108, 20)], BLACK, 7)
            self.line([(64, 64), (108, 20)], SILVER, 4)
            self.poly([(102, 26), (93, 23), (106, 9), (110, 18), (119, 21), (105, 35)], a)
        elif name == "streak":
            # Flame-shaped enamel trophy (athletic consistency).
            self.rr((31, 100, 98, 116), SILVER, 5)
            self.poly(
                [
                    (35, 89),
                    (21, 67),
                    (31, 43),
                    (43, 54),
                    (55, 12),
                    (72, 31),
                    (75, 47),
                    (92, 30),
                    (110, 66),
                    (100, 90),
                    (80, 103),
                    (56, 103),
                ],
                GOLD,
                "glass",
            )
            self.poly(
                [(43, 85), (39, 68), (53, 52), (59, 64), (72, 42), (91, 73), (81, 95), (60, 99)], a, "glass"
            )
        elif name == "calendar":
            self.rr((17, 23, 111, 114), b, 10)
            self.rr((22, 39, 106, 107), PAPER, 4, "rubber")
            self.rr((17, 23, 111, 42), b, 6)
            for x in (37, 88):
                self.rr((x - 4, 12, x + 4, 36), SILVER, 4)
            for y in (51, 69, 87):
                for x in (35, 55, 76, 96):
                    self.rr(
                        (x - 5, y - 5, x + 5, y + 5),
                        a if (x, y) == (76, 69) else (129, 153, 177),
                        2,
                        "rubber",
                        0,
                    )
        elif name == "refresh":
            self.ellipse((12, 12, 116, 116), SILVER)
            self.ellipse((21, 21, 107, 107), RUBBER, "rubber")
            self.arc((34, 34, 94, 94), 45, 205, a, 11)
            self.arc((34, 34, 94, 94), 225, 385, b, 11)
            self.poly([(24, 48), (45, 34), (47, 57)], a)
            self.poly([(104, 79), (82, 93), (80, 71)], b)
        elif name == "export":
            self.rr((17, 79, 111, 111), SILVER, 9)
            self.rr((26, 79, 102, 99), RUBBER, 4, "rubber")
            self.arrow(color=a)
            self.line([(27, 103), (101, 103)], b, 3)
        elif name == "edit":
            self.rr((20, 37, 96, 112), b, 7)
            self.rr((25, 44, 90, 107), PAPER, 4, "rubber")
            for y in (63, 78, 93):
                self.line([(34, y), (64, y)], (101, 124, 147), 3)
            self.poly([(43, 87), (48, 68), (100, 16), (116, 32), (64, 84)], SILVER)
            self.poly([(48, 68), (100, 16), (110, 26), (57, 78)], GOLD)
            self.poly([(43, 87), (48, 68), (64, 84)], PAPER)
            self.poly([(43, 87), (46, 77), (53, 84)], RUBBER)
            self.poly([(100, 16), (107, 10), (122, 25), (116, 32)], a)
        else:
            raise ValueError(name)


def render_material_icon(name: str, palette: Mapping[str, str], size: int, state: str) -> Image.Image:
    accent = mix(hex_to_rgb(palette["accent"]), MINT, 0.50)
    blue = mix(hex_to_rgb(palette.get("blue", palette["accent"])), COBALT, 0.66)
    studio = Studio(accent, blue)
    studio.badge(name)
    result = studio.img
    if state == "muted":
        gray = ImageOps.grayscale(result).convert("RGBA")
        gray.putalpha(result.getchannel("A"))
        result = Image.blend(result, gray, 0.7)
        result.putalpha(result.getchannel("A").point(lambda x: round(x * 0.78)))
    elif state == "active":
        halo = result.getchannel("A").filter(ImageFilter.GaussianBlur(4))
        base = Image.new("RGBA", (N, N), accent + (0,))
        base.putalpha(halo.point(lambda x: round(x * 0.32)))
        base.alpha_composite(result)
        result = base
    return result.resize((size, size), Image.Resampling.LANCZOS)
