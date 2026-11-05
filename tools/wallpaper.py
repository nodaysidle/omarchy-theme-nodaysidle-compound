#!/usr/bin/env python3
"""Draws the wallpaper set from the real lap data in tools/data/."""
import json, pathlib, re, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "backgrounds"
W, H, FONT = 2560, 1440, "JetBrainsMono Nerd Font"
AMBER = "#FFB000"
SECTOR_COLORS = ("#FF3333", "#FFD12E", "#F0F0F0")
STYLES = {
    "carbon": {"ground": "#0D0E12", "grid": "#161820", "ink": "#E9EAEE", "dim": "#9A9EAB", "faint": "#5D6170", "cell": "#1C1F27", "line": 5},
    "blue": {"ground": "#2A4F93", "grid": "#31599F", "ink": "#FFFFFF", "dim": "#D5E0F2", "faint": "#B4C6E4", "cell": "#3A63AB", "line": 8},
}


def text(x, y, value, fill, size, weight=400):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{value}</text>'


def laptime(seconds):
    return f"{int(seconds // 60)}:{seconds % 60:06.3f}"


def ground(style):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="{style["ground"]}"/>']
    out += [f'<path d="M{x} 0V{H}" stroke="{style["grid"]}"/>' for x in range(0, W, 80)]
    out += [f'<path d="M0 {y}H{W}" stroke="{style["grid"]}"/>' for y in range(0, H, 80)]
    return out


def polyline(points, color, width):
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def sector_runs(rows, sectors):
    """Splits time-ordered rows into one run per sector, sharing their end points."""
    runs, edge, begin = [], 0.0, 0
    for color, duration in zip(SECTOR_COLORS, sectors):
        edge += duration
        stop = max((i for i, row in enumerate(rows) if row[0] <= edge), default=begin)
        runs.append((color, rows[begin:stop + 1]))
        begin = stop
    return runs


def track(lap, style):
    points = [p for p in lap["location"] if 0 <= p[0] <= lap.get("trace_lap_duration", lap["lap_duration"])]
    assert len(points) > 200, "lap trace is too sparse to draw"
    xs, ys = [p[1] for p in points], [p[2] for p in points]
    scale = min(1640 / (max(xs) - min(xs)), 960 / (max(ys) - min(ys)))
    mid_x, mid_y = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    place = lambda p: (1340 + (p[1] - mid_x) * scale, 620 - (p[2] - mid_y) * scale)
    out = []
    if lap["sectors"]:
        for color, run in sector_runs(points, lap["sectors"]):
            trace = run + ([points[0]] if color == SECTOR_COLORS[-1] else [])
            out.append(polyline(map(place, trace), color, style["line"]))
    else:
        out.append(polyline(map(place, points + points[:1]), AMBER, style["line"]))
    x, y = place(points[0])
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{style["ground"]}" stroke="{style["ink"]}" stroke-width="3"/>')
    return out


def speed_trace(lap, style):
    rows = [r for r in lap["speed"] if 0 <= r[0] <= lap["lap_duration"]]
    assert len(rows) > 200, "speed trace is too sparse to draw"
    left, right, top, bottom = 560, 2480, 1236, 1362
    top_speed = max(r[1] for r in rows)
    place = lambda r: (left + r[0] / lap["lap_duration"] * (right - left), bottom - r[1] / top_speed * (bottom - top))
    out = [polyline(map(place, run), color, 2) for color, run in sector_runs(rows, lap["sectors"])]
    out.append(text(left, top - 12, f"VMAX {top_speed:.0f} KM/H", style["faint"], 16))
    return out


def lead_strip(lap, style):
    left, right, top, height = 560, 2480, 1300, 44
    cells = lap["positions"]
    width = (right - left) / len(cells)
    out = []
    for i, (_, position, _) in enumerate(cells):
        color = AMBER if position == 1 else style["cell"]
        out.append(f'<rect x="{left + i * width:.1f}" y="{top}" width="{width - 3:.1f}" height="{height}" fill="{color}"/>')
    led = sum(position == 1 for _, position, _ in cells)
    out.append(text(left, top - 14, f"LAPS LED {led} OF {len(cells)}", style["dim"], 18))
    return out


def legend(entry, lap, style):
    out = [text(80, 1200, f'{entry["circuit"]}  {laptime(lap["lap_duration"])}', style["ink"], 26, 700)]
    if lap["sectors"]:
        for i, (color, duration) in enumerate(zip(SECTOR_COLORS, lap["sectors"])):
            y = 1250 + i * 34
            out.append(f'<rect x="80" y="{y - 15}" width="18" height="18" fill="{color}"/>')
            out.append(text(112, y, f"S{i + 1}", style["dim"], 20) + text(160, y, f"{duration:.3f}", style["ink"], 20))
    tyre = f'  {lap["compound"]}' if lap["compound"] else ""
    out.append(text(80, 1362 if lap["sectors"] else 1250, f'LAP {lap["lap_number"]}{tyre}', style["dim"], 18))
    out.append(text(80, 1396, entry["title"], style["faint"], 18))
    return out


def lap_wallpaper(entry):
    style = STYLES[entry.get("style", "carbon")]
    lap = json.load(open(ROOT / "data" / f'{entry.get("data", entry["slug"])}.json'))
    detail = lead_strip(lap, style) if lap.get("positions") else speed_trace(lap, style)
    return ground(style) + track(lap, style) + detail + legend(entry, lap, style) + ["</svg>"]


def wordmark_wallpaper():
    style = STYLES["carbon"]
    width, height = 1111, 205
    mark = (ROOT / "wordmark.svg").read_text()
    mark = re.sub(r'<svg [^>]*>', f'<svg x="{(W - width) // 2}" y="{(H - height) // 2}" width="{width}" height="{height}" viewBox="0 0 5151 950">', mark, count=1)
    return ground(style) + [mark, "</svg>"]


OUTPUT.mkdir(exist_ok=True)
for entry in json.load(open(ROOT / "laps.json")):
    svg = wordmark_wallpaper() if entry.get("style") == "wordmark" else lap_wallpaper(entry)
    with tempfile.NamedTemporaryFile("w", suffix=".svg") as source:
        source.write("".join(svg))
        source.flush()
        subprocess.run(["rsvg-convert", source.name, "-o", str(OUTPUT / f'{entry["slug"]}.png')], check=True)
