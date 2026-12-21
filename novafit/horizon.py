"""The sunrise used by the desktop and the static demo. No network or font assets."""

from __future__ import annotations

import itertools
import math
from functools import lru_cache
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageOps

# Artwork is drawn once in a shared coordinate system, then fitted to the screen.
WIDTH, HEIGHT = 1800, 1080


def _sunrise() -> Image.Image:
    sky = Image.new("RGB", (WIDTH, HEIGHT))
    pen = ImageDraw.Draw(sky)
    stops = [
        (0, (28, 49, 91)),
        (115, (105, 100, 154)),
        (240, (247, 142, 119)),
        (325, (255, 201, 125)),
        (440, (96, 134, 164)),
        (630, (25, 79, 106)),
        (1080, (9, 25, 44)),
    ]
    for (y0, start), (y1, end) in itertools.pairwise(stops):
        for y in range(y0, y1):
            ratio = (y - y0) / (y1 - y0)
            color = tuple(round(a + ratio * (b - a)) for a, b in zip(start, end))
            pen.line((0, y, WIDTH, y), fill=color)
    halo = Image.radial_gradient("L").resize((830, 830))
    glow = ImageOps.invert(halo).point([int(max(0, value - 78) * 1.08) for value in range(256)])
    sky.paste((255, 174, 79), (850, -224, 1680, 606), glow)
    pen.ellipse((1175, 101, 1355, 281), fill="#fff0b7")
    return sky


def _runner(pen: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """A small hand-drawn silhouette on the ridge, at the start of a stride."""
    shade = "#102c42"
    pen.ellipse((x + 10, y - 99, x + 26, y - 82), fill=shade)
    pen.polygon(
        [
            (x + dx, y + dy)
            for dx, dy in [
                (15, -87),
                (21, -80),
                (17, -69),
                (7, -51),
                (10, -44),
                (1, -40),
                (-11, -44),
                (-7, -58),
                (3, -79),
                (13, -81),
            ]
        ],
        fill=shade,
    )
    for points, width in [
        ([(7, -76), (-13, -69), (-24, -51)], 5),
        ([(12, -75), (25, -59), (45, -72)], 6),
        ([(-4, -45), (-20, -24), (-49, -36)], 9),
        ([(-47, -35), (-53, -39), (-54, -24)], 5),
        ([(1, -46), (24, -31), (19, -3)], 10),
        ([(20, -6), (21, -2), (33, -2)], 6),
    ]:
        pen.line([(x + a, y + b) for a, b in points], fill=shade, width=width, joint="curve")


@lru_cache(maxsize=1)
def horizon() -> Image.Image:
    """Return immutable-by-convention source artwork for the whole process."""
    scene = _sunrise()
    rng = Random(314)
    pen = ImageDraw.Draw(scene, "RGBA")
    for _ in range(66):
        x, y = rng.randrange(WIDTH), rng.randrange(155, 298)
        pen.ellipse((x, y, x + rng.randrange(30, 290), y + rng.randrange(1, 5)), (255, 229, 178, 43))
    for x, y, size in [(1040, 112, 14), (1001, 138, 10), (1092, 98, 8), (1453, 86, 13)]:
        pen.line(((x - size, y - 4), (x, y + 1), (x + size, y - 6)), fill="#354361", width=2)
    for _ in range(460):
        y = rng.randrange(320, 628)
        x = rng.randint(1100, 1430) if rng.random() < 0.5 else rng.randrange(WIDTH)
        color = (255, 216, 150, 100) if abs(x - 1265) < 110 else (205, 241, 255, 50)
        pen.line((x, y, x + rng.randrange(6, 90), y), color, width=rng.choice((1, 2)))

    def ridge(points: list[tuple[int, int]], color: str, floor: int = HEIGHT, noise: float = 1) -> None:
        border: list[tuple[int, int]] = []
        for (a, b), (c, d) in itertools.pairwise(points):
            for x in range(a, c, 3):
                wave = 3 * math.sin(0.079 * x) + 2 * math.cos(0.19 * x) + rng.uniform(-2.7, 2.7)
                border.append((x, int(b + (d - b) * (x - a) / (c - a) + noise * wave)))
        pen.polygon([*border, points[-1], (points[-1][0], floor), (points[0][0], floor)], fill=color)

    ridge(
        [
            (0, 200),
            (590, 128),
            (920, 242),
            (1060, 193),
            (1145, 245),
            (1191, 228),
            (1250, 255),
            (1490, 140),
            (1640, 167),
            (1800, 89),
        ],
        "#b5727c",
        320,
    )
    ridge(
        [
            (0, 218),
            (620, 278),
            (826, 177),
            (975, 248),
            (1028, 235),
            (1197, 305),
            (1315, 267),
            (1380, 273),
            (1562, 152),
            (1702, 175),
            (1800, 135),
        ],
        "#745574",
        320,
    )
    ridge([(0, 180), (700, 131), (775, 178), (846, 164), (1039, 291), (1170, 323)], "#474a6b", 324)
    ridge([(1315, 332), (1460, 265), (1527, 269), (1633, 191), (1800, 121)], "#3a4667", 336)
    ridge([(0, 64), (630, 172), (785, 282), (862, 266), (957, 322), (1108, 354)], "#203b53", 354)
    ridge([(0, 302), (510, 299), (830, 387), (966, 416), (1110, 505), (1760, 740), (1800, 740)], "#174257")
    ridge(
        [
            (0, 458),
            (550, 525),
            (898, 598),
            (1185, 402),
            (1288, 377),
            (1353, 372),
            (1380, 374),
            (1410, 399),
            (1523, 385),
            (1703, 255),
            (1800, 205),
        ],
        "#102c42",
        noise=0.55,
    )
    _runner(pen, 1330, 374)
    ridge([(0, 291), (535, 468), (887, 640), (1168, 573), (1500, 441), (1800, 410)], "#0a2035")
    for x in range(1480, 1810, 10):
        height = rng.randrange(20, max(30, x - 1440) // 2 + 17)
        foot = 415 - (x - 1480) * 0.56
        for frac in (0.0, 0.17, 0.32, 0.48, 0.6):
            top = foot - (1 - frac) * height
            width = (0.05 + frac / 5) * height
            pen.polygon(
                [(x, top), (x + width, top + height * 0.43), (x - width, top + height * 0.43)], fill="#102c42"
            )
    # Reserve contrast under native Tk text while leaving the ridge fully illuminated.
    shade = Image.new("L", (WIDTH, 1))
    for x in range(WIDTH):
        shade.putpixel((x, 0), max(0, min(235, int(302 - (x / WIDTH) ** 1.4 * 559))))
    scene.paste((5, 24, 43), (0, 0, WIDTH, HEIGHT), shade.resize((WIDTH, HEIGHT)))
    # The lower hills remain visible through the frosted controls, even on smaller screens.
    ridge(
        [(0, 685), (250, 570), (630, 850), (910, 770), (1280, 582), (1510, 642), (1800, 485)],
        "#184361",
        noise=0.65,
    )
    ridge(
        [(0, 635), (200, 810), (590, 826), (770, 940), (1320, 710), (1630, 680), (1800, 619)],
        "#22667c",
        noise=0.42,
    )
    ridge([(0, 843), (325, 739), (980, 992), (1510, 940), (1800, 771)], "#0a263d")
    return scene


def surface(width: int, height: int, rtl: bool, shade: str, opaque: bool) -> Image.Image:
    """Frost only the lower part of the original scene. Keep a solid fallback."""
    frame = horizon().resize((width, height), Image.Resampling.LANCZOS)
    if rtl:
        frame = ImageOps.mirror(frame)
    margin = max(14, width // 45)
    split = round(width * (0.32 if rtl else 0.68))
    for left, right in ((margin, split - margin // 2), (split + margin // 2, width - margin)):
        box = (left, round(height * 0.45), right, height - margin)
        region = frame.crop(box)
        glass = Image.new("RGB", region.size, shade)
        if not opaque:
            glass = Image.blend(
                region.filter(ImageFilter.GaussianBlur(13)),
                glass,
                0.90 if int(shade[1:3], 16) > 140 else 0.72,
            )
        mask = Image.new("L", region.size, 0)
        corners = (0, 0, region.width - 1, region.height - 1)
        ImageDraw.Draw(mask).rounded_rectangle(corners, radius=20, fill=255)
        ImageDraw.Draw(glass, "RGBA").rounded_rectangle(corners, radius=20, outline=(184, 220, 242, 72))
        frame.paste(glass, box, mask)
    return frame


if __name__ == "__main__":
    from pathlib import Path

    horizon().save(Path("site/horizon.webp"), quality=93, method=6)
