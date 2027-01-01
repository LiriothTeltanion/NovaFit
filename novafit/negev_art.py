"""Deterministic, locally rendered Negev running landscape.

An imagined illustration, not a photograph or mapped route. It uses only Pillow
and standard-library math; no remote assets or personal activity information.
"""

from __future__ import annotations

import math
from itertools import pairwise
from random import Random

from PIL import Image, ImageDraw, ImageFilter


def _mix(a: tuple[int, ...], b: tuple[int, ...], t: float) -> tuple[int, ...]:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def negev_panorama(width: int = 1800, height: int = 1080) -> Image.Image:
    """Render dusk, distant city lights, layered desert rock, and illuminated track."""
    w, h = 1800, 1080
    rng = Random(3142027)
    image = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(image)
    stops = [
        (0, (5, 12, 38)),
        (200, (14, 37, 89)),
        (345, (56, 72, 132)),
        (435, (151, 104, 134)),
        (505, (252, 154, 126)),
        (555, (95, 107, 142)),
        (730, (22, 47, 73)),
        (h, (8, 19, 39)),
    ]
    for (y0, c0), (y1, c1) in pairwise(stops):
        for y in range(y0, y1):
            draw.line((0, y, w, y), fill=_mix(c0, c1, (y - y0) / (y1 - y0)))
    bloom = Image.new("L", (w, h))
    bd = ImageDraw.Draw(bloom)
    bd.ellipse((1050, 240, 1660, 770), fill=125)
    bloom = bloom.filter(ImageFilter.GaussianBlur(125))
    image.paste((255, 146, 119), (0, 0), bloom)
    draw = ImageDraw.Draw(image, "RGBA")
    for i in range(270):
        x, y = rng.randrange(w), rng.randrange(5, 300)
        a = rng.randint(25, 140)
        r = rng.choice((1, 1, 1, 2))
        draw.ellipse((x, y, x + r, y + r), fill=(190, 230, 255, a))
    # wispy, broken cloud ribbons illuminated by the last sunlight.
    cloud = Image.new("RGBA", (w, h))
    cd = ImageDraw.Draw(cloud)
    for i in range(55):
        x, y = rng.randrange(-200, w), rng.randrange(230, 475)
        cd.ellipse(
            (x, y, x + rng.randrange(150, 530), y + rng.randrange(1, 8)),
            fill=(249, 178, 157, rng.randrange(10, 60)),
        )
    cloud = cloud.filter(ImageFilter.GaussianBlur(2))
    image.paste(cloud, (0, 0), cloud.getchannel("A"))
    draw = ImageDraw.Draw(image, "RGBA")
    # warm disk fading into atmospheric haze; no landmark claim.
    draw.ellipse((1304, 390, 1404, 490), fill=(255, 224, 176, 242))
    for y in range(451, 500, 5):
        draw.line((1295, y, 1413, y), fill=(205, 143, 145, 40), width=2)

    def ridge(base: int, amplitude: int, frequency: float, color: tuple[int, ...], seed: float):
        points = []
        for x in range(0, w + 5, 5):
            y = (
                base
                + amplitude
                * (
                    0.5 * math.sin(x / frequency + seed)
                    + 0.29 * math.sin(x / frequency * 2.7 + seed)
                    + 0.15 * math.cos(x / frequency * 5.1 + seed)
                )
                + rng.uniform(-4, 4)
            )
            points.append((x, int(y)))
        draw.polygon(points + [(w, h), (0, h)], fill=color)
        draw.line(points, fill=(*_mix(color, (183, 146, 157), 0.16), 200), width=2)
        return points

    ridge(500, 96, 188, (80, 84, 126), 1.3)
    ridge(534, 102, 167, (58, 69, 108), 3.6)
    ridge(570, 112, 240, (39, 57, 91), 5.2)
    # Distant Be'er Sheva-inspired city silhouette (fictional arrangement).
    for x in range(960, 1630, 12):
        bh = rng.randrange(4, 28)
        y = 573 + rng.randrange(-6, 9)
        draw.rectangle((x, y - bh, x + rng.randrange(5, 13), y), fill=(27, 45, 71, 255))
        if rng.random() > 0.18:
            draw.point((x + 2, y - bh + 3), fill=(255, 210, 147, 225))
    ridge(625, 145, 181, (25, 47, 73), 1.6)
    ridge(693, 150, 203, (14, 32, 56), 4.3)
    # striations and scree on the sandstone foothills.
    for _ in range(950):
        x, y = rng.randrange(w), rng.randrange(635, h)
        span = rng.randrange(6, 40)
        shade = (75, 99, 128, 35) if rng.random() > 0.45 else (7, 18, 34, 50)
        draw.line((x, y, x + span, y - 2), fill=shade, width=rng.choice((1, 1, 2)))

    # Perspective geometry: curved six-lane running track ending at vanishing point.
    # Curves map depth to x, y and lane widths without pretending this is a real route.
    def ground(t: float, lane: float) -> tuple[int, int]:
        center = 1250 + 420 * t * t - 88 * math.sin(t * math.pi)
        half = 7 + 740 * t**1.55
        return round(center + lane * half), round(582 + (h - 582) * t)

    ts = [i / 160 for i in range(161)]

    def poly(left: float, right: float):
        return [ground(t, left) for t in ts] + [ground(t, right) for t in reversed(ts)]

    draw.polygon(poly(-1.08, 1.08), fill=(14, 22, 37))
    for lane in range(6):
        left = -1 + lane / 3
        right = left + 1 / 3
        draw.polygon(poly(left, right), fill=(64 + lane * 3, 40 + lane * 2, 67 + lane * 3))
    for k in range(1150):
        t = rng.uniform(0.08, 1)
        lane = rng.uniform(-0.98, 0.98)
        x, y = ground(t, lane)
        draw.point((x, y), fill=(220, 130, 147, rng.randrange(8, 85)))

    light = Image.new("RGBA", (w, h))
    ld = ImageDraw.Draw(light)
    for idx in range(7):
        offset = -1 + idx / 3
        points = [ground(t, offset) for t in ts]
        for i in range(len(ts) - 1):
            tone = (90, 230, 255) if idx in (0, 6) else (249, 167, 163)
            thick = max(1, round(5 * ts[i] ** 1.5))
            ld.line((points[i], points[i + 1]), fill=(*tone, 220), width=thick + 1)
            draw.line((points[i], points[i + 1]), fill=(*tone, 235), width=thick)
    for t in (0.15, 0.22, 0.32, 0.45, 0.62, 0.82):
        draw.line((ground(t, -1), ground(t, 1)), fill=(190, 195, 211, 70), width=max(1, round(t * 3)))
    glow = light.filter(ImageFilter.GaussianBlur(6))
    image.paste(glow, (0, 0), glow.getchannel("A"))
    draw = ImageDraw.Draw(image, "RGBA")
    # Embedded path lights, small illuminated pylons and local desert shrub silhouettes.
    for k in range(14):
        t = (k + 2) / 16
        for lane in (-1.1, 1.1):
            x, y = ground(t, lane)
            radius = max(1, round(4 * t))
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(160, 244, 255, 245))
        if k % 3 == 0:
            x, y = ground(t, -1.19)
            tall = round(t * 100)
            draw.line((x, y, x, y - tall), fill=(17, 33, 55, 255), width=max(1, int(t * 5)))
            draw.ellipse(
                (x - radius, y - tall - radius, x + radius, y - tall + radius), fill=(255, 198, 151, 235)
            )
    for _ in range(180):
        x, y = rng.randrange(10, 1080), rng.randrange(690, h)
        if x > ground((y - 582) / (h - 582), -1.18)[0]:
            continue
        scale = (y - 600) / 480
        for d in (-1, 0, 1):
            draw.line(
                (x, y, x + d * 6 * scale, y - rng.randrange(4, 19) * scale), fill=(10, 28, 37, 180), width=2
            )

    strip = Image.new("L", (w, 1))
    strip.putdata([round(212 * max(0, 1 - (x / 1250) ** 1.45)) for x in range(w)])
    image.paste((8, 19, 43), (0, 0), strip.resize((w, h)))
    noise = Image.effect_noise((w, h), 12).convert("RGB")
    image = Image.blend(image, noise, 0.025)
    # Discreet geometrical KC-star-LT engraving, independent of system fonts.
    pen = ImageDraw.Draw(image, "RGBA")
    x, y = 1680, 1036
    pen.line((x, y - 15, x, y), fill=(190, 227, 242, 180), width=2)
    pen.line((x + 9, y - 15, x, y - 7, x + 11, y), fill=(190, 227, 242, 180), width=2)
    pen.line(
        (x + 26, y - 15, x + 17, y - 15, x + 14, y - 10, x + 14, y - 4, x + 17, y, x + 26, y),
        fill=(190, 227, 242, 180),
        width=2,
    )
    pen.polygon(
        [
            (x + 35, y - 16),
            (x + 37, y - 9),
            (x + 43, y - 7),
            (x + 37, y - 5),
            (x + 35, y + 2),
            (x + 33, y - 5),
            (x + 27, y - 7),
            (x + 33, y - 9),
        ],
        fill=(132, 222, 255, 180),
    )
    pen.line((x + 48, y - 15, x + 48, y, x + 58, y), fill=(190, 227, 242, 180), width=2)
    pen.line((x + 63, y - 15, x + 77, y - 15), fill=(190, 227, 242, 180), width=2)
    pen.line((x + 70, y - 15, x + 70, y), fill=(190, 227, 242, 180), width=2)
    return image.resize((width, height), Image.Resampling.LANCZOS) if (width, height) != (w, h) else image
