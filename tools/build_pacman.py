"""Render the VS Code Light Modern contribution calendar with Pac-Man and 3 classic arcade ghosts.

Reads cache/calendar.json (written by tools/fetch_stats.py) and writes
pacman.svg aligned to the exact 1018px width of profile_card.svg.

Features:
- VS Code Light Modern (#FFFFFF editor + #F8F8F8 panel tab header + #E5E5E5 border).
- Crisp 5-level VS Code Blue contribution ramp.
- Arcade Golden Pac-Man chomping through active contribution days in lock-step
  with a live counting score header.
- Three classic arcade pixel ghosts in VS Code Light+ syntax accents
  (Brick Red #C72E2E, Modern Blue #005FB8, Emerald #098658) with alternating
  wavy skirts and directional eyes tracking their movement heading.

Usage:
    python tools/build_pacman.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from build_card import ADVANCE, THEME, WINDOW_RX

ROOT = Path(__file__).resolve().parent.parent
CALENDAR_SRC = ROOT / "cache" / "calendar.json"

# --- Geometry (px) ----------------------------------------------------------
U = 2                      # Pac-Man sprite pixel size (9x9 -> 18px)
CELL = 14                  # a day's square
PITCH = 18                 # day-to-day spacing
RADIUS = 3
CANVAS_W = 1018            # matches profile_card.svg width
MARGIN = 15
PANEL_TAB_H = 30           # VS Code Light Modern bottom-panel header strip
LABEL_COL = 38             # room for Mon/Wed/Fri left of the grid
HEADER_FONT = 13
LABEL_FONT = 12

# VS Code Light Modern 5-level Blue contribution ramp on #FFFFFF
RAMP = (
    "#EBEDF0",  # level 0: clean neutral empty cell
    "#C7E0F4",  # level 1: pale azure
    "#71AFE5",  # level 2: sky blue
    "#2B88D8",  # level 3: vibrant blue
    "#005FB8",  # level 4: VS Code Modern Blue
)

PACMAN_FILL = "#E59A00"
GHOST_EYE_WHITE = "#FFFFFF"
GHOST_PUPIL = "#1F2328"

# --- Timing (s) -------------------------------------------------------------
STEP = 0.075               # time to cross one day
INTRO = 1.5                # full calendar, sprites waiting, before motion starts
OUTRO = 1.8                # empty calendar & final score, before reset
EAT_AHEAD = 5              # px: day vanishes right as Pac-Man's mouth reaches it
CHOMP = 0.24               # one open-half-shut-half mouth cycle

# Three classic arcade ghosts in VS Code Light+ syntax accents
GHOSTS = (
    # (days behind, color, skirt stride seconds)
    (5, "#C72E2E", 0.30),   # VS Code Brick Red
    (8, "#005FB8", 0.34),   # VS Code Modern Blue
    (11, "#098658", 0.38),  # VS Code Emerald
)
TRAIL = tuple(lag for lag, _, _ in GHOSTS)

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WEEKDAYS = {1: "Mon", 3: "Wed", 5: "Fri"}

# --- Sprites ----------------------------------------------------------------
PAC_OPEN = """
..#####..
.######..
######...
#####....
#####....
#####....
######...
.######..
..#####..
"""
PAC_HALF = """
..#####..
.#######.
#########
#######..
#####....
#######..
#########
.#######.
..#####..
"""
PAC_SHUT = """
..#####..
.#######.
#########
#########
#########
#########
#########
.#######.
..#####..
"""

GHOST_PX = (1.5, 1.5)

GHOST_BODY = """
....####....
..########..
.##########.
.##########.
############
############
############
############
############
############
............
............
"""

GHOST_SKIRT_A = """
............
............
............
............
............
............
............
............
............
............
##..####..##
#....##....#
"""

GHOST_SKIRT_B = """
............
............
............
............
............
............
............
............
............
............
.###.##.###.
..#......#..
"""

GHOST_EYES = """
............
............
............
..###..###..
..###..###..
..###..###..
............
............
............
............
............
............
"""

PUPILS_RIGHT = """
............
............
............
............
...##...##..
...##...##..
............
............
............
............
............
............
"""

PUPILS_LEFT = """
............
............
............
............
..##...##...
..##...##...
............
............
............
............
............
............
"""

PUPILS_DOWN = """
............
............
............
............
............
...#....#...
............
............
............
............
............
............
"""


def bitmap(art: str) -> list[str]:
    return [r for r in art.strip("\n").split("\n") if r]


def sprite_path(rows: list[str], pw: float = U, ph: float = U) -> str:
    """Merge a bitmap into one path of horizontal pixel runs, centred on 0,0."""
    h, w = len(rows), max(len(r) for r in rows)
    x0, y0 = -w * pw / 2, -h * ph / 2
    d = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x] != "#":
                x += 1
                continue
            run = x
            while run < len(row) and row[run] == "#":
                run += 1
            d.append(f"M{x0 + x * pw:g} {y0 + y * ph:g}h{(run - x) * pw:g}v{ph:g}h{-(run - x) * pw:g}z")
            x = run
    return "".join(d)


def mix(a: str, b: str, t: float) -> str:
    """Blend two #rrggbb colours: t=0 is a, t=1 is b."""
    ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


class Timeline:
    """Pac-Man's zigzag route across the seven weekday rows, as timed waypoints."""

    def __init__(self, weeks: int, left: float, top: float) -> None:
        self.left, self.top = left, top
        self.speed = PITCH / STEP

        pts = []
        for r in range(7):
            cols = (0, weeks - 1) if r % 2 == 0 else (weeks - 1, 0)
            pts += [(self.cx(cols[0]), self.cy(r)), (self.cx(cols[1]), self.cy(r))]
        pts.append((CANVAS_W + (max(TRAIL) + 2) * PITCH, self.cy(6)))
        self.points = pts

        self.dist = [0.0]
        for a, b in zip(pts, pts[1:]):
            self.dist.append(self.dist[-1] + abs(b[0] - a[0]) + abs(b[1] - a[1]))

        self.done = INTRO + (self.dist[-1] + max(TRAIL) * PITCH) / self.speed
        self.total = self.done + OUTRO

    def cx(self, col: int) -> float:
        return self.left + col * PITCH + CELL / 2

    def cy(self, row: int) -> float:
        return self.top + row * PITCH + CELL / 2

    def k(self, t: float) -> str:
        return f"{min(max(t / self.total, 0.0), 1.0):.5f}"

    def eat_time(self, col: int, row: int) -> float:
        seg = row * 2
        s = self.dist[seg] + abs(self.cx(col) - self.points[seg][0])
        return INTRO + max(0.0, s - EAT_AHEAD) / self.speed

    def motion(self, lag_cells: int = 0):
        lag = lag_cells * PITCH
        start = (self.points[0][0] - lag, self.points[0][1])
        route = [start] + self.points
        dist = [0.0] + [d + lag for d in self.dist]

        keys = [(0.0, start)]
        for d, p in zip(dist, route):
            t = INTRO + d / self.speed
            if (t, p) != keys[-1]:
                keys.append((t, p))

        heads = []
        for (t, a), (_, b) in zip(keys, keys[1:]):
            if a != b:
                heads.append((t, 0 if b[0] > a[0] else 180 if b[0] < a[0] else 90))
        heads[0] = (0.0, heads[0][1])
        return keys, heads


def anim_translate(tl: Timeline, keys) -> str:
    last = keys[-1][1]
    values = ";".join(f"{x:g},{y:g}" for _, (x, y) in keys) + f";{last[0]:g},{last[1]:g}"
    times = ";".join(tl.k(t) for t, _ in keys) + ";1"
    return (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{values}" keyTimes="{times}" dur="{tl.total:.3f}s" '
        f'repeatCount="indefinite"/>'
    )


def anim_discrete(tl: Timeline, attr: str, values: list[str], times: list[float]) -> str:
    return (
        f'<animate attributeName="{attr}" values="{";".join(values)}" '
        f'keyTimes="{";".join(tl.k(t) for t in times)}" dur="{tl.total:.3f}s" '
        f'calcMode="discrete" repeatCount="indefinite"/>'
    )


def loop(attr: str, values: list[str], dur: float) -> str:
    n = len(values)
    keys = ";".join(f"{i / n:.4f}" for i in range(n))
    return (
        f'<animate attributeName="{attr}" values="{";".join(values)}" '
        f'keyTimes="{keys}" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/>'
    )


def load_calendar() -> dict:
    if not CALENDAR_SRC.exists():
        raise SystemExit(f"{CALENDAR_SRC} missing -- run tools/fetch_stats.py first")
    return json.loads(CALENDAR_SRC.read_text(encoding="utf-8"))


def month_labels(weeks: list[list]) -> list[tuple[int, str]]:
    labels, last = [], None
    for i, week in enumerate(weeks):
        day = next((d for d in week if d), None)
        if not day:
            continue
        m = dt.date.fromisoformat(day["date"]).month
        if m != last:
            labels.append((i, MONTHS[m - 1]))
            last = m
    return [
        lab
        for j, lab in enumerate(labels)
        if j + 1 == len(labels) or labels[j + 1][0] - lab[0] >= 3
    ]


def build(cal: dict) -> str:
    c = THEME
    weeks = cal["weeks"]

    left = MARGIN + LABEL_COL
    header_y = 20
    months_y = PANEL_TAB_H + 22
    top = months_y + 8
    grid_bottom = top + 6 * PITCH + CELL
    legend_y = grid_bottom + 24
    height = legend_y + MARGIN

    tl = Timeline(len(weeks), left, top)
    cells: list[str] = []
    sprites: list[str] = []

    base = []
    for col, week in enumerate(weeks):
        for row, day in enumerate(week):
            if day:
                base.append(f'<use href="#d" x="{left + col * PITCH:g}" y="{top + row * PITCH:g}"/>')
    cells.append(f'<g fill="{RAMP[0]}">{"".join(base)}</g>')

    eaten: list[tuple[float, int]] = []
    for col, week in enumerate(weeks):
        for row, day in enumerate(week):
            if not day or not day["level"]:
                continue
            t = tl.eat_time(col, row)
            eaten.append((t, day["count"]))
            cells.append(
                f'<use href="#d" x="{left + col * PITCH:g}" y="{top + row * PITCH:g}" '
                f'fill="{RAMP[day["level"]]}">'
                f'{anim_discrete(tl, "visibility", ["visible", "hidden"], [0.0, t])}</use>'
            )

    g_body = sprite_path(bitmap(GHOST_BODY), *GHOST_PX)
    g_skirt_a = sprite_path(bitmap(GHOST_SKIRT_A), *GHOST_PX)
    g_skirt_b = sprite_path(bitmap(GHOST_SKIRT_B), *GHOST_PX)
    g_eyes = sprite_path(bitmap(GHOST_EYES), *GHOST_PX)
    g_pupils = {
        0: sprite_path(bitmap(PUPILS_RIGHT), *GHOST_PX),
        180: sprite_path(bitmap(PUPILS_LEFT), *GHOST_PX),
        90: sprite_path(bitmap(PUPILS_DOWN), *GHOST_PX),
    }

    for lag, color, stride in GHOSTS:
        keys, heads = tl.motion(lag)
        head_times = [t for t, _ in heads]
        pupil_layers = []
        for angle, p_path in g_pupils.items():
            vis_vals = ["visible" if h == angle else "hidden" for _, h in heads]
            init_vis = vis_vals[0]
            pupil_layers.append(
                f'<path d="{p_path}" visibility="{init_vis}">'
                f'{anim_discrete(tl, "visibility", vis_vals, head_times)}</path>'
            )

        skirt = (
            f'<path d="{g_skirt_a}">{loop("opacity", ["1", "0"], stride)}</path>'
            f'<path d="{g_skirt_b}" opacity="0">{loop("opacity", ["0", "1"], stride)}</path>'
        )
        sprites.append(
            f'<g>{anim_translate(tl, keys)}'
            f'<g fill="{color}"><path d="{g_body}"/>{skirt}</g>'
            f'<path d="{g_eyes}" fill="{GHOST_EYE_WHITE}"/>'
            f'<g fill="{GHOST_PUPIL}">{"".join(pupil_layers)}</g>'
            f'</g>'
        )

    keys, heads = tl.motion(0)
    rot = (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="{";".join(str(h) for _, h in heads)}" '
        f'keyTimes="{";".join(tl.k(t) for t, _ in heads)}" dur="{tl.total:.3f}s" '
        f'calcMode="discrete" repeatCount="indefinite"/>'
    )
    idle = anim_discrete(tl, "visibility", ["visible", "hidden"], [0.0, INTRO])
    moving = anim_discrete(tl, "visibility", ["hidden", "visible"], [0.0, INTRO])
    frames = "".join(
        f'<path d="{sprite_path(bitmap(art))}">'
        f'{loop("opacity", [str(v) for v in vis], CHOMP)}</path>'
        for art, vis in ((PAC_OPEN, (1, 0, 0, 0)), (PAC_HALF, (0, 1, 0, 1)), (PAC_SHUT, (0, 0, 1, 0)))
    )
    sprites.append(
        f'<g>{anim_translate(tl, keys)}<g fill="{PACMAN_FILL}">{rot}'
        f'<g>{idle}<path d="{sprite_path(bitmap(PAC_OPEN))}"/></g>'
        f'<g visibility="hidden">{moving}{frames}</g></g></g>'
    )

    # Arcade score placed cleanly on the right of the VS Code panel header bar
    eaten.sort()
    steps, score = [(0.0, 0)], 0
    for t, count in eaten:
        if count:
            score += count
            steps.append((t, score))
    width = len(f"{cal['total']:,}")
    suffix = " contributions in the last year"
    suffix_w = len(suffix) * HEADER_FONT * ADVANCE
    num_w = width * HEADER_FONT * ADVANCE
    num_x = CANVAS_W - MARGIN - suffix_w - num_w
    words_x = num_x + num_w

    number = []
    for i, (t, value) in enumerate(steps):
        nxt = steps[i + 1][0] if i + 1 < len(steps) else None
        if i == 0:
            vals, times = (["visible", "hidden"], [0.0, nxt]) if nxt is not None else (["visible"], [0.0])
        elif nxt is None:
            vals, times = ["hidden", "visible"], [0.0, t]
        else:
            vals, times = ["hidden", "visible", "hidden"], [0.0, t, nxt]
        anim = anim_discrete(tl, "visibility", vals, times) if len(times) > 1 else ""
        number.append(
            f'<tspan x="{num_x:.2f}" visibility="{"visible" if i == 0 else "hidden"}">'
            f'{anim}{value:>{width},}</tspan>'
        )

    months = "".join(
        f'<text x="{left + col * PITCH:g}" y="{months_y:g}">{name}</text>'
        for col, name in month_labels(weeks)
    )
    days = "".join(
        f'<text x="{MARGIN:g}" y="{tl.cy(row) + LABEL_FONT * 0.35:g}">{name}</text>'
        for row, name in WEEKDAYS.items()
    )

    grid_right = left + (len(weeks) - 1) * PITCH + CELL
    more_w = 4 * LABEL_FONT * ADVANCE
    swatch_x = grid_right - more_w - 6 - (5 * PITCH - (PITCH - CELL))
    swatches = "".join(
        f'<rect x="{swatch_x + i * PITCH:g}" y="{legend_y - CELL + 3:g}" '
        f'width="{CELL}" height="{CELL}" rx="{RADIUS}" fill="{RAMP[i]}"/>'
        for i in range(5)
    )

    panel_header = f"""
<g clip-path="url(#pwin)">
  <rect x="0" y="0" width="{CANVAS_W}" height="{PANEL_TAB_H}" fill="{c['chrome']}"/>
  <line x1="0" y1="{PANEL_TAB_H - 0.5}" x2="{CANVAS_W}" y2="{PANEL_TAB_H - 0.5}" stroke="{c['border']}" stroke-width="1"/>
  <text x="{MARGIN}" y="{header_y}" font-size="11.5px" fill="{c['fg']}" font-weight="bold">CONTRIBUTIONS</text>
  <rect x="{MARGIN}" y="{PANEL_TAB_H - 2}" width="92" height="2" fill="{c['accent']}"/>
  <text x="{MARGIN + 114}" y="{header_y}" font-size="11.5px" fill="{c['muted']}">OUTPUT</text>
  <text x="{MARGIN + 178}" y="{header_y}" font-size="11.5px" fill="{c['muted']}">TERMINAL</text>
</g>
"""

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}px" height="{height:g}px"
     viewBox="0 0 {CANVAS_W} {height:g}" font-family="ConsolasFallback,Consolas,Menlo,monospace">
<style>
@font-face {{
  src: local('Consolas'), local('Consolas Bold');
  font-family: 'ConsolasFallback';
  font-display: swap;
  size-adjust: 109%;
}}
text, tspan {{white-space: pre;}}
.px {{shape-rendering: crispEdges;}}
</style>
<defs>
  <rect id="d" width="{CELL}" height="{CELL}" rx="{RADIUS}"/>
  <clipPath id="pwin"><rect x="0.5" y="0.5" width="{CANVAS_W - 1}" height="{height - 1:g}" rx="{WINDOW_RX}"/></clipPath>
</defs>
<rect x="0.5" y="0.5" width="{CANVAS_W - 1}px" height="{height - 1:g}px" fill="{c['bg']}" rx="{WINDOW_RX}"/>
{panel_header}
<text y="{header_y}" font-size="{HEADER_FONT}px" fill="{c['accent']}" font-weight="bold">{"".join(number)}</text>
<text x="{words_x:.2f}" y="{header_y}" font-size="{HEADER_FONT}px" fill="{c['muted']}">{suffix}</text>
<g font-size="{LABEL_FONT}px" fill="{c['muted']}">{months}{days}
<text x="{swatch_x - 6:g}" y="{legend_y:g}" text-anchor="end">Less</text>
<text x="{grid_right - more_w:g}" y="{legend_y:g}">More</text>
</g>
{swatches}
{"".join(cells)}
<g class="px">{"".join(sprites)}</g>
<rect x="0.5" y="0.5" width="{CANVAS_W - 1}px" height="{height - 1:g}px" fill="none" stroke="{c['border']}" stroke-width="1" rx="{WINDOW_RX}"/>
</svg>
"""


def validate_smil(svg: str) -> int:
    """Reject malformed SMIL animations that browsers would silently ignore."""
    root = ET.fromstring(svg.split("?>", 1)[1])
    count = 0
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag not in ("animate", "animateTransform") or "keyTimes" not in el.attrib:
            continue
        count += 1
        keys = [float(k) for k in el.get("keyTimes").split(";")]
        values = el.get("values").split(";")
        where = f"{tag} {el.get('attributeName')} ({len(values)} values)"
        if len(keys) != len(values):
            raise SystemExit(f"{where}: {len(keys)} keyTimes for {len(values)} values")
        if keys[0] != 0:
            raise SystemExit(f"{where}: first keyTime is {keys[0]}, must be 0")
        if any(b < a for a, b in zip(keys, keys[1:])):
            raise SystemExit(f"{where}: keyTimes decrease")
        if keys[-1] > 1:
            raise SystemExit(f"{where}: keyTime {keys[-1]} past 1")
        if el.get("calcMode", "linear") != "discrete" and keys[-1] != 1:
            raise SystemExit(f"{where}: interpolated animation must end at keyTime 1")
        if re.search(r"nan|inf", el.get("values"), re.I):
            raise SystemExit(f"{where}: non-finite value")
    return count


def main() -> None:
    cal = load_calendar()
    days = sum(1 for w in cal["weeks"] for d in w if d)
    print(f"calendar : {len(cal['weeks'])} weeks, {days} days, {cal['total']} contributions")
    svg = build(cal)
    checked = validate_smil(svg)
    out = ROOT / "pacman.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"wrote {out.name} ({out.stat().st_size:,} bytes, {checked} animations validated)")


if __name__ == "__main__":
    main()
