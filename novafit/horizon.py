"""Local landscape atmospheres shared by the desktop surfaces. No network or font assets."""

from __future__ import annotations

import itertools
import math
from functools import lru_cache
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from .themes import blend_hex, hex_to_rgb

# Artwork is drawn once in a shared coordinate system, then fitted to the screen.
WIDTH, HEIGHT = 1800, 1080


def _sunrise() -> Image.Image:
    """Paint a refined dark coastal dusk-to-sunrise sky and tranquil sea."""
    sky = Image.new("RGB", (WIDTH, HEIGHT))
    pen = ImageDraw.Draw(sky)
    stops = [
        (0, (10, 20, 38)),
        (95, (24, 38, 68)),
        (195, (72, 62, 102)),
        (285, (186, 106, 104)),
        (345, (236, 166, 118)),
        (392, (246, 205, 144)),
        (455, (64, 98, 126)),
        (650, (18, 52, 74)),
        (1080, (7, 19, 34)),
    ]
    for (y0, start), (y1, end) in itertools.pairwise(stops):
        span = max(1, y1 - y0)
        for y in range(y0, y1):
            ratio = (y - y0) / span
            color = tuple(round(a + ratio * (b - a)) for a, b in zip(start, end))
            pen.line((0, y, WIDTH, y), fill=color)

    # Soft wide solar bloom on the coastal horizon.
    halo = Image.radial_gradient("L").resize((920, 920))
    glow = ImageOps.invert(halo).point([int(max(0, value - 86) * 0.96) for value in range(256)])
    sky.paste((246, 174, 108), (820, -240, 1740, 680), glow)

    # Quiet sun disk nestled near the low sunrise mist.
    inner_halo = Image.radial_gradient("L").resize((360, 360))
    soft_disk = ImageOps.invert(inner_halo).point([int(max(0, value - 120) * 1.1) for value in range(256)])
    sky.paste((255, 224, 166), (1095, 22, 1455, 382), soft_disk)
    pen.ellipse((1192, 118, 1358, 284), fill="#fdf0c8")
    return sky


def _runner(pen: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """A quiet hand-drawn silhouette on the coastal ridge, mid-stride."""
    shade = "#0d2336"
    pen.ellipse((x + 10, y - 97, x + 26, y - 80), fill=shade)
    pen.polygon(
        [
            (x + dx, y + dy)
            for dx, dy in [
                (15, -85),
                (21, -78),
                (17, -67),
                (7, -50),
                (10, -43),
                (1, -39),
                (-11, -43),
                (-7, -57),
                (3, -78),
                (13, -80),
            ]
        ],
        fill=shade,
    )
    for points, width in [
        ([(7, -75), (-13, -68), (-24, -50)], 5),
        ([(12, -74), (25, -58), (44, -71)], 6),
        ([(-4, -44), (-20, -23), (-48, -35)], 9),
        ([(-46, -34), (-52, -38), (-53, -23)], 5),
        ([(1, -45), (24, -30), (19, -3)], 10),
        ([(20, -6), (21, -2), (32, -2)], 6),
    ]:
        pen.line([(x + a, y + b) for a, b in points], fill=shade, width=width, joint="curve")


@lru_cache(maxsize=1)
def coastal_horizon() -> Image.Image:
    """Return immutable-by-convention source artwork for the whole process."""
    scene = _sunrise()
    rng = Random(314)
    pen = ImageDraw.Draw(scene, "RGBA")

    # Faint high dusk stars above the western sky.
    for _ in range(38):
        sx = rng.randrange(40, 1180)
        sy = rng.randrange(18, 165)
        alpha = rng.randrange(28, 92)
        sr = rng.choice((1, 1, 2))
        pen.ellipse((sx, sy, sx + sr, sy + sr), fill=(224, 238, 255, alpha))

    # Thin stratified dusk clouds catching sunrise warmth.
    for _ in range(54):
        x, y = rng.randrange(WIDTH), rng.randrange(145, 310)
        pen.ellipse(
            (x, y, x + rng.randrange(50, 320), y + rng.randrange(2, 5)),
            (252, 220, 178, 34),
        )

    # Distant coastal seabirds.
    for x, y, size in [(1052, 116, 13), (1014, 141, 9), (1104, 102, 8), (1446, 92, 12)]:
        pen.line(((x - size, y - 4), (x, y + 1), (x + size, y - 5)), fill="#2a3a58", width=2)

    # Calm horizontal sea shimmer beneath the rising sun.
    for _ in range(440):
        y = rng.randrange(360, 645)
        x = rng.randint(1080, 1465) if rng.random() < 0.56 else rng.randrange(WIDTH)
        near_sun = abs(x - 1275) < 125
        color = (252, 212, 152, 82) if near_sun else (178, 222, 244, 38)
        pen.line((x, y, x + rng.randrange(10, 96), y), color, width=rng.choice((1, 2)))

    def ridge(points: list[tuple[int, int]], color: str, floor: int = HEIGHT, noise: float = 0.7) -> None:
        border: list[tuple[int, int]] = []
        for (a, b), (c, d) in itertools.pairwise(points):
            span = max(1, c - a)
            for x in range(a, c, 3):
                wave = 2.4 * math.sin(0.065 * x) + 1.4 * math.cos(0.16 * x) + rng.uniform(-1.8, 1.8)
                border.append((x, int(b + (d - b) * (x - a) / span + noise * wave)))
        pen.polygon([*border, points[-1], (points[-1][0], floor), (points[0][0], floor)], fill=color)

    # Layered coastal promontories fading from rose dusk into deep marine slate.
    ridge(
        [
            (0, 212),
            (580, 148),
            (920, 250),
            (1070, 206),
            (1165, 252),
            (1265, 268),
            (1495, 162),
            (1655, 184),
            (1800, 114),
        ],
        "#8f5d70",
        355,
    )
    ridge(
        [
            (0, 232),
            (615, 286),
            (832, 194),
            (980, 258),
            (1195, 314),
            (1320, 280),
            (1560, 174),
            (1705, 194),
            (1800, 152),
        ],
        "#5b4a6c",
        360,
    )
    ridge([(0, 196), (695, 152), (852, 184), (1045, 302), (1180, 344)], "#374363", 362)
    ridge([(1320, 348), (1465, 282), (1638, 212), (1800, 144)], "#2c3d5e", 368)
    ridge([(0, 96), (620, 196), (865, 286), (1110, 372)], "#1a3149", 374)
    ridge([(0, 316), (520, 318), (840, 402), (1115, 514), (1760, 742), (1800, 742)], "#13354a")
    ridge(
        [
            (0, 466),
            (555, 532),
            (896, 602),
            (1188, 412),
            (1292, 388),
            (1358, 384),
            (1386, 386),
            (1418, 409),
            (1530, 396),
            (1706, 272),
            (1800, 224),
        ],
        "#0d2336",
        noise=0.45,
    )
    _runner(pen, 1332, 386)
    ridge([(0, 306), (540, 476), (890, 646), (1170, 578), (1504, 448), (1800, 420)], "#091b2d")

    # Quiet coastal cypress & pine silhouettes on the eastern headland.
    for x in range(1485, 1806, 11):
        tree_h = rng.randrange(20, max(30, x - 1445) // 2 + 16)
        foot = 424 - (x - 1485) * 0.55
        for frac in (0.0, 0.18, 0.34, 0.50, 0.64):
            top = foot - (1 - frac) * tree_h
            half_w = (0.048 + frac / 5.2) * tree_h
            pen.polygon(
                [(x, top), (x + half_w, top + tree_h * 0.42), (x - half_w, top + tree_h * 0.42)],
                fill="#0d2336",
            )

    # Smooth dusk scrim on the reading edge so hero typography stays serene and legible.
    shade = Image.new("L", (WIDTH, 1))
    for x in range(WIDTH):
        shade.putpixel((x, 0), max(0, min(238, int(298 - (x / WIDTH) ** 1.38 * 548))))
    scene.paste((7, 17, 30), (0, 0, WIDTH, HEIGHT), shade.resize((WIDTH, HEIGHT)))

    # Deep coastal bathymetry layers softly visible through the frosted lower cards.
    ridge(
        [(0, 688), (255, 578), (635, 852), (915, 774), (1285, 588), (1515, 646), (1800, 492)],
        "#13344d",
        noise=0.55,
    )
    ridge(
        [(0, 642), (205, 814), (595, 830), (775, 944), (1325, 714), (1635, 684), (1800, 624)],
        "#1a4f66",
        noise=0.38,
    )
    ridge([(0, 846), (328, 744), (985, 994), (1515, 944), (1800, 776)], "#081c2e")
    return scene


@lru_cache(maxsize=2)
def horizon(style: str = "negev") -> Image.Image:
    """Default to the imagined Negev running circuit; retain the previous coastal scene."""
    if style == "coastal":
        return coastal_horizon()
    from .negev_art import negev_panorama
    return negev_panorama(WIDTH, HEIGHT)


def surface(width: int, height: int, rtl: bool, shade: str, opaque: bool) -> Image.Image:
    """Frost the lower coastal panels with luminous glass rims; keep an exact solid fallback."""
    frame = horizon().resize((width, height), Image.Resampling.LANCZOS)
    if rtl:
        frame = ImageOps.mirror(frame)
    margin = max(14, width // 45)
    split = round(width * (0.32 if rtl else 0.68))
    shade_rgb = hex_to_rgb(shade)
    is_light_shade = (shade_rgb[0] + shade_rgb[1] + shade_rgb[2]) > 420
    border_rgba = (42, 74, 98, 76) if is_light_shade else (196, 224, 246, 62)
    sheen_rgba = (255, 255, 255, 110) if is_light_shade else (232, 244, 255, 54)

    for left, right in ((margin, split - margin // 2), (split + margin // 2, width - margin)):
        box = (left, round(height * 0.45), right, height - margin)
        region = frame.crop(box)
        glass = Image.new("RGB", region.size, shade)
        if not opaque:
            glass = Image.blend(
                region.filter(ImageFilter.GaussianBlur(17)),
                glass,
                0.90 if is_light_shade else 0.74,
            )
            # Subtle specular top edge sheen for translucent depth (never affects opaque solid mode).
            glass_draw = ImageDraw.Draw(glass, "RGBA")
            glass_draw.line((22, 1, region.width - 23, 1), fill=sheen_rgba, width=1)
        mask = Image.new("L", region.size, 0)
        corners = (0, 0, region.width - 1, region.height - 1)
        ImageDraw.Draw(mask).rounded_rectangle(corners, radius=20, fill=255)
        ImageDraw.Draw(glass, "RGBA").rounded_rectangle(corners, radius=20, outline=border_rgba, width=1)
        frame.paste(glass, box, mask)
    return frame


def hero_strip(width: int, height: int, rtl: bool, shade: str, accent: str, opaque: bool) -> Image.Image:
    """Create a quiet coastal dusk-to-sunrise header strip for analytics surfaces."""
    width = max(120, width)
    height = max(48, height)
    if opaque:
        card = Image.new("RGB", (width, height), shade)
        pen = ImageDraw.Draw(card)
        pen.rectangle((0, 0, width - 1, height - 1), outline=accent, width=1)
        return card

    # Sample the serene dusk-horizon slice of the shared coastal scene.
    source = horizon().crop((0, 180, WIDTH, 820)).resize((width, height), Image.Resampling.LANCZOS)
    if rtl:
        source = ImageOps.mirror(source)
    tint = Image.new("RGB", (width, height), shade)
    shade_rgb = hex_to_rgb(shade)
    is_light = (shade_rgb[0] + shade_rgb[1] + shade_rgb[2]) > 420
    blended = Image.blend(
        source.filter(ImageFilter.GaussianBlur(9)),
        tint,
        0.86 if is_light else 0.68,
    )
    pen = ImageDraw.Draw(blended, "RGBA")
    edge = hex_to_rgb(blend_hex(shade, accent, 0.35))
    pen.rectangle((0, 0, width - 1, height - 1), outline=(*edge, 130), width=1)
    pen.line((1, 1, width - 2, 1), fill=(240, 248, 255, 42 if not is_light else 90), width=1)
    return blended


if __name__ == "__main__":
    from pathlib import Path

    horizon().save(Path("site/horizon.webp"), quality=93, method=6)
