"""Draws the result card: an invented map, how close each forecast came, the score.

It must stay free of spoilers. It shows how far the forecasts were from the truth, but
never the forecasts themselves, the outcome or the real name of the crisis.
"""

import math
import random
import shutil
import subprocess
from html import escape
from pathlib import Path

WIDTH, HEIGHT = 1200, 630
INK, PAPER, RED = "#14202b", "#ffffff", "#e4472f"
# From deep water to high ground.
PALETTES = [
    ["#2f6f8f", "#4b8ba6", "#79aebd", "#a9c98f", "#d3d58a", "#e9c46f", "#d99a4e", "#b86f3c"],
    ["#1f5a66", "#37787d", "#669a94", "#d8c9a0", "#dcae74", "#cf8a57", "#b56645", "#8d4639"],
    ["#34557f", "#5276a0", "#85a4c2", "#c3d3cf", "#e3e6db", "#c9cfc6", "#a3b0ac", "#7b8d91"],
    ["#2a6a63", "#46877b", "#7aa997", "#c5d49b", "#9fbf7a", "#77a561", "#56884f", "#3c6a43"],
]

# QR code of https://github.com/NikPeg/crisis-advisor, one hexadecimal number per row of 29.
# The address never changes, so the code is stored instead of an encoder.
QR = """
    1fc1917f 10462541 1755565d 1755fa5d 1758575d 1050a141 1fd5557f 00147000
    17ccea7c 05a39771 08e3f810 1628630a 1d49ee0c 021e5df1 1768b99c 1abc33f2
    1fe30aac 1e1c86f5 1368fd74 162b81c2 14c27bf7 001e111f 1fc03f5c 105a6712
    175b09f7 175edf0f 175f37fe 104781aa 1fd03a74
""".split()


def qr(x, y, module):
    """The code on a white square with the quiet border of four modules it needs."""
    dark = "".join(
        f"M{x + (4 + column) * module} {y + (4 + row) * module}h{module}v{module}h-{module}z"
        for row, bits in enumerate(QR)
        for column in range(29)
        if int(bits, 16) >> (28 - column) & 1
    )
    side = 37 * module
    return (
        f'<rect x="{x}" y="{y}" width="{side}" height="{side}" fill="{PAPER}"/>'
        f'<path d="{dark}" fill="#000000" shape-rendering="crispEdges"/>'
    )


def outline(cx, cy, radius, waves):
    points = []
    for step in range(120):
        angle = math.tau * step / 120
        r = radius * (1 + sum(a * math.sin(n * angle + p) for n, a, p in waves))
        points.append(f"{cx + 1.25 * r * math.cos(angle):.1f} {cy + r * math.sin(angle):.1f}")
    return "M" + "L".join(points) + "Z"


def terrain(title):
    """A map of nowhere. The same title always gives the same map."""
    rng = random.Random(title)
    colours = rng.choice(PALETTES)
    peaks = [
        (rng.uniform(640, 760), rng.uniform(60, 220), rng.uniform(210, 270)),
        (rng.uniform(980, 1140), rng.uniform(330, 520), rng.uniform(230, 290)),
        (rng.uniform(690, 900), rng.uniform(480, 640), rng.uniform(100, 170)),
        (rng.uniform(1000, 1180), rng.uniform(20, 120), rng.uniform(90, 160)),
    ]
    shapes = [[(n, rng.uniform(0.02, 0.24 / n), rng.uniform(0, math.tau)) for n in range(2, 8)] for _ in peaks]
    parts = [f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{colours[0]}"/>']
    layers = 2 * len(colours) - 2
    for layer in range(1, layers + 1):
        fill = colours[(layer + 1) // 2]
        for (cx, cy, size), waves in zip(peaks, shapes):
            radius = size * (1.18 - layer / layers)
            shifted = [(n, a, p + 0.05 * layer * (n % 3 - 1)) for n, a, p in waves]
            line = 2.2 if layer == 5 else 0.7  # the fifth line is the coast
            parts.append(
                f'<path d="{outline(cx, cy, radius, shifted)}" fill="{fill}" '
                f'stroke="{INK}" stroke-opacity="{0.75 if layer == 5 else 0.3}" stroke-width="{line}"/>'
            )
    (x1, y1, _), (x2, y2, _) = peaks[:2]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = (y1 - y2) * 0.42, (x2 - x1) * 0.42  # the disputed line runs between them
    parts.append(
        f'<path d="M{mx - dx:.0f} {my - dy:.0f}Q{mx + 60:.0f} {my - 50:.0f} {mx:.0f} {my:.0f}'
        f'T{mx + dx:.0f} {my + dy:.0f}" fill="none" stroke="{RED}" stroke-width="5" '
        'stroke-dasharray="16 11" stroke-linecap="round"/>'
    )
    for x, y in ((x1, y1), (x2, y2)):
        parts.append(
            f'<path d="M{x:.0f} {y:.0f}v-46l34 12l-34 13" fill="{PAPER}" stroke="{INK}" '
            f'stroke-width="3" stroke-linejoin="round"/><circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{INK}"/>'
        )
    return "".join(parts)


def text(x, y, size, content, colour=PAPER, weight=400, serif=False, opacity=1.0):
    family = "Georgia, 'DejaVu Serif', serif" if serif else "Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif"
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{colour}" fill-opacity="{opacity}">{escape(content)}</text>'
    )


def svg(title, closeness, score, headline, note):
    """`closeness` holds, for each stage, how near the forecast was to the truth, 0-100."""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}">',
        terrain(title),
        f'<rect width="590" height="{HEIGHT}" fill="{INK}"/>',
        text(56, 76, 22, "Crisis Advisor", weight=700, opacity=0.7),
        text(56, 146, 54 if len(title) < 18 else 46, title, serif=True),
        text(56, 184, 22, "A real crisis under false names", opacity=0.7),
        text(56, 262, 38, headline, colour="#ffc95c", weight=700),
        text(56, 296, 21, note, opacity=0.8),
        text(56, 356, 19, "How close each forecast came to the truth", opacity=0.7),
    ]
    for index, value in enumerate(closeness):
        y = 376 + index * 38
        parts.append(f'<rect x="56" y="{y}" width="390" height="22" rx="3" fill="{PAPER}" fill-opacity="0.14"/>')
        if value:
            parts.append(f'<rect x="56" y="{y}" width="{390 * value / 100:.0f}" height="22" rx="3" fill="#ffc95c"/>')
        parts.append(text(464, y + 19, 21, f"{value:.0f}%", weight=700))
    parts += [
        qr(56, 492, 3),
        text(188, 522, 21, f"Brier score {score:.2f}", opacity=0.8),
        text(188, 550, 19, "0 is perfect, 0.25 is a coin flip", opacity=0.7),
        text(188, 594, 21, "github.com/NikPeg/crisis-advisor", weight=700),
        "</svg>",
    ]
    return "".join(parts)


def converters(source, target):
    """Commands that turn the SVG into a PNG, for whatever this computer has."""
    yield ["sips", "-s", "format", "png", str(source), "--out", str(target)]  # macOS
    yield ["rsvg-convert", "-o", str(target), str(source)]
    browsers = [
        "google-chrome", "chromium", "chromium-browser", "msedge", "chrome",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for browser in browsers:
        yield [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--window-size={WIDTH},{HEIGHT}", f"--screenshot={target}", source.as_uri(),
        ]


def save(folder, name, picture):
    """Write the card and return its path: a PNG if possible, otherwise the SVG."""
    folder.mkdir(parents=True, exist_ok=True)
    source, target = folder / f"{name}.svg", folder / f"{name}.png"
    source.write_text(picture, encoding="utf-8")
    if target.exists():
        target.unlink()  # an old card must not pass for the new one
    for command in converters(source, target):
        if not shutil.which(command[0]):
            continue
        try:
            subprocess.run(command, capture_output=True, timeout=20, check=True)
        except (OSError, subprocess.SubprocessError):
            continue
        if target.exists() and target.stat().st_size:
            source.unlink()
            return target
    return source
