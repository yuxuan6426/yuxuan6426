"""Build the warm-paper neofetch profile card SVG (profile_card.svg).

Regenerated cleanly from assets/ascii-art.txt, assets/ascii-color.txt, and
cache/stats.json. Every panel row is assembled from fixed segments and elastic
fill runs, asserting exact PANEL_COLS column width so nothing ever drifts out
of alignment.

Usage:
    python tools/build_card.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASCII_SRC = ROOT / "assets" / "ascii-art.txt"
ASCII_COLOR_SRC = ROOT / "assets" / "ascii-color.txt"
STATS_SRC = ROOT / "cache" / "stats.json"

BIRTHDATE = dt.date(2006, 7, 1)

# Consolas advances 0.55em per glyph; generic monospace advances 0.60em.
# Re-declaring Consolas with size-adjust: 109% lands it on 0.5995em so both
# paths measure identically across Windows, macOS, Linux, and mobile browsers.
ADVANCE = 0.5995
ART_COL_WIDTH = 414.0
ART_CELL_ASPECT = 0.54


def art_metrics(cols: int) -> tuple[float, float]:
    """Return (font_size, line_height) that fit `cols` into ART_COL_WIDTH."""
    font = ART_COL_WIDTH / (cols * ADVANCE)
    return font, font * ADVANCE / ART_CELL_ASPECT


PANEL_FONT = 16.0
PANEL_LINE = 20.0
PANEL_COLS = 58

MARGIN = 15
GUTTER = 18

# Warm Paper / Ink-Blue / Vermilion palette harmonised with @yuxuan6426 avatar.
THEME = {
    "bg": "#FAF8F5",
    "border": "#E2DBD0",
    "fg": "#1F3547",
    "art": "#1F3547",
    "art_soft": "#5A7388",
    "flower": "#D13D24",
    "blush": "#E39B91",
    "key": "#D13D24",
    "value": "#1D5EA8",
    "amber": "#C96818",
    "add": "#1A7F37",
    "del": "#C93228",
    "dots": "#A39C92",
}

TITLE = "yuxuan@miao"

INFO = [
    ("OS", "Windows, Linux, Android"),
    ("Uptime", None),
    ("Host", "Huainan, Anhui, China"),
    ("Kernel", "Physics Undergrad & AI Builder"),
    ("IDE", "Antigravity, Codex, VS Code"),
    None,
    ("Languages.Code", "Python, TypeScript, JS, Wolfram"),
    ("Languages.Markup", "HTML, CSS, LaTeX, YAML, SQL"),
    ("Languages.Real", "Chinese, English"),
    None,
    ("Focus.AI", "Agents, MCP, Codex Skills"),
    ("Focus.Science", "Physics Sims, Quantum PDE, FDE"),
    ("Hobbies", "Hackathons, Open Science, Video"),
]

CONTACT = [
    ("Portfolio", "yuxuan.wiki"),
    ("ORCID", "0009-0007-3369-452X"),
    ("Email", "yuxuan6426@foxmail.com"),
]

COLOR_TAG_CLASS = {
    ".": None,
    " ": None,
    "s": "artSoft",
    "f": "flower",
    "b": "blush",
}


def esc(text: str) -> str:
    return html.escape(text, quote=False)


class Row:
    """A panel row assembled from fixed segments and elastic fills."""

    def __init__(self) -> None:
        self._segs: list[dict] = []

    def text(self, value: str, cls: str | None = None, eid: str | None = None) -> "Row":
        self._segs.append({"kind": "text", "v": str(value), "cls": cls, "id": eid})
        return self

    def key(self, value: str) -> "Row":
        parts = str(value).split(".")
        for i, part in enumerate(parts):
            if i:
                self.text(".")
            self.text(part, cls="key")
        return self

    def value(self, v: str, eid: str | None = None) -> "Row":
        return self.text(v, cls="value", eid=eid)

    def fill(self, char: str = ".", cls: str = "cc", eid: str | None = None) -> "Row":
        self._segs.append({"kind": "fill", "char": char, "cls": cls, "id": eid})
        return self

    def fixed_len(self) -> int:
        return sum(len(s["v"]) for s in self._segs if s["kind"] == "text")

    def _fill_widths(self, width: int) -> dict[int, int]:
        fills = [i for i, s in enumerate(self._segs) if s["kind"] == "fill"]
        if not fills:
            return {}
        slack = width - self.fixed_len()
        if slack < len(fills):
            raise SystemExit(
                f"row does not fit in {width} cols (needs {self.fixed_len() + len(fills)}): "
                f"{''.join(s.get('v', '~') for s in self._segs)!r}"
            )
        base, extra = divmod(slack, len(fills))
        return {idx: base + (1 if n < extra else 0) for n, idx in enumerate(fills)}

    def render(self, x: int, y: float, width: int) -> str:
        widths = self._fill_widths(width)
        out, total = [], 0
        for i, s in enumerate(self._segs):
            body = s["v"] if s["kind"] == "text" else s["char"] * widths[i]
            total += len(body)
            attrs = ""
            if s["cls"]:
                attrs += f' class="{s["cls"]}"'
            if s["id"]:
                attrs += f' id="{s["id"]}"'
            out.append(f"<tspan{attrs}>{esc(body)}</tspan>" if attrs else esc(body))
        assert total == width, f"row rendered {total} cols, expected {width}"
        return f'<tspan x="{x}" y="{y:g}">{"".join(out)}</tspan>'


def info_row(key: str, value: str, eid: str | None = None) -> Row:
    return (
        Row().text(". ", cls="cc").key(key).text(":")
        .text(" ", cls="cc").fill().text(" ", cls="cc")
        .value(value, eid)
    )


def rule_row(label: str, bold: bool = False) -> Row:
    r = Row()
    r.text(label, cls="title" if bold else None)
    r.text(" -").fill("—", cls=None).text("-")
    return r


def uptime(today: dt.date | None = None) -> str:
    today = today or dt.date.today()
    years = today.year - BIRTHDATE.year
    months = today.month - BIRTHDATE.month
    days = today.day - BIRTHDATE.day
    if days < 0:
        months -= 1
        prev = today.replace(day=1) - dt.timedelta(days=1)
        days += prev.day
    if months < 0:
        years -= 1
        months += 12

    def plural(n: int, word: str) -> str:
        return f"{n} {word}" + ("" if n == 1 else "s")

    return f"{plural(years, 'year')}, {plural(months, 'month')}, {plural(days, 'day')}"


def fmt_compact(n: int) -> str:
    sign = "-" if n < 0 else ""
    a = abs(n)
    if a >= 1_000_000:
        return f"{sign}{a / 1_000_000:.2f}M"
    if a >= 10_000:
        return f"{sign}{a / 1_000:.1f}K"
    return f"{n:,}"


def load_stats() -> dict:
    keys = ("repos", "contrib", "stars", "contributions", "commits", "loc", "added", "deleted")
    raw = json.loads(STATS_SRC.read_text(encoding="utf-8")) if STATS_SRC.exists() else {}
    out: dict[str, str] = {}
    for k in keys:
        v = raw.get(k)
        out[k] = f"{v:,}" if isinstance(v, int) else "--"
    out["_raw"] = raw
    return out


def load_art() -> tuple[list[str], list[str]]:
    art = ASCII_SRC.read_text(encoding="utf-8").splitlines()
    while art and not art[0].strip():
        art.pop(0)
    while art and not art[-1].strip():
        art.pop()
    if not art:
        raise SystemExit(f"{ASCII_SRC} has no content")

    if ASCII_COLOR_SRC.exists():
        col_all = ASCII_COLOR_SRC.read_text(encoding="utf-8").splitlines()
        raw_all = ASCII_SRC.read_text(encoding="utf-8").splitlines()
        first = next(i for i, l in enumerate(raw_all) if l.strip())
        last = max(i for i, l in enumerate(raw_all) if l.strip())
        col = col_all[first : last + 1]
    else:
        col = ["." * len(line) for line in art]

    width = max(len(l) for l in art)
    art = [l.ljust(width) for l in art]
    col = [c.ljust(width) for c in col]
    return art, col


def render_art_line(line: str, colors: str, x: int, y: float) -> str:
    """Group contiguous characters sharing one color class into minimal tspans."""
    spans: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        cls = COLOR_TAG_CLASS.get(colors[i] if i < len(colors) else ".")
        j = i + 1
        while j < n and COLOR_TAG_CLASS.get(colors[j] if j < len(colors) else ".") == cls:
            j += 1
        chunk = esc(line[i:j])
        if cls:
            spans.append(f'<tspan class="{cls}">{chunk}</tspan>')
        else:
            spans.append(chunk)
        i = j
    return f'<tspan x="{x}" y="{y:.2f}">{"".join(spans)}</tspan>'


LINE_MID = 0.35
LINE_PAD = 0.65


def build_loc_row(st: dict) -> Row:
    raw = st["_raw"]

    def make_row(loc_s: str, add_s: str, del_s: str) -> Row:
        return (
            Row().text(". ", cls="cc").key("Lines of Code").text(":")
            .text(" ", cls="cc").fill(eid="loc_data_dots").text(" ", cls="cc")
            .value(loc_s, "loc_data")
            .text(" ( ").text(add_s, cls="addColor", eid="loc_add")
            .text("++", cls="addColor").text(", ")
            .text(del_s, cls="delColor", eid="loc_del")
            .text("--", cls="delColor").text(" )")
        )

    row = make_row(st["loc"], st["added"], st["deleted"])
    if row.fixed_len() + 1 <= PANEL_COLS:
        return row

    # Graceful fallback for very large repositories so daily Actions never fail.
    loc_c = fmt_compact(raw["loc"]) if isinstance(raw.get("loc"), int) else st["loc"]
    add_c = fmt_compact(raw["added"]) if isinstance(raw.get("added"), int) else st["added"]
    del_c = fmt_compact(raw["deleted"]) if isinstance(raw.get("deleted"), int) else st["deleted"]
    return make_row(loc_c, add_c, del_c)


def build_panel(x: int, y0: float) -> tuple[list[str], int, float]:
    st = load_stats()
    rows: list[Row | None] = [rule_row(TITLE, bold=True)]

    for item in INFO:
        if item is None:
            rows.append(None)
            continue
        key, val = item
        if key == "Uptime":
            rows.append(info_row(key, uptime(), eid="age_data"))
        else:
            rows.append(info_row(key, val))

    rows.append(None)
    rows.append(rule_row("- Contact"))
    rows += [info_row(k, v) for k, v in CONTACT]

    rows.append(None)
    rows.append(rule_row("- GitHub Stats"))
    rows.append(
        Row().text(". ", cls="cc").key("Repos").text(":")
        .text(" ", cls="cc").fill(eid="repo_data_dots").text(" ", cls="cc")
        .value(st["repos"], "repo_data")
        .text(" | ").key("Contributed").text(":")
        .text(" ", cls="cc").fill(eid="contrib_data_dots").text(" ", cls="cc")
        .value(st["contrib"], "contrib_data")
    )
    rows.append(
        Row().text(". ", cls="cc").key("Activity (1y)").text(":")
        .text(" ", cls="cc").fill(eid="activity_data_dots").text(" ", cls="cc")
        .value(st["contributions"], "activity_data")
        .text(" | ").key("Commits").text(":")
        .text(" ", cls="cc").fill(eid="commit_data_dots").text(" ", cls="cc")
        .value(st["commits"], "commit_data")
    )
    rows.append(build_loc_row(st))

    out = []
    for i, row in enumerate(rows):
        y = y0 + i * PANEL_LINE
        if row is None:
            out.append(f'<tspan x="{x}" y="{y:g}" class="cc">.</tspan>')
        else:
            out.append(row.render(x, y, PANEL_COLS))

    y = y0 + (len(rows) + 1) * PANEL_LINE
    out.append(f'<tspan x="{x}" y="{y:g}" class="key">&gt; </tspan>')
    return out, len(rows) + 2, y


def build() -> str:
    c = THEME
    art, col = load_art()
    art_cols = max(len(l) for l in art)
    art_font, art_line = art_metrics(art_cols)

    panel_x = int(MARGIN + ART_COL_WIDTH + GUTTER)
    _, panel_rows, _ = build_panel(panel_x, 0.0)

    panel_span = (panel_rows - 1) * PANEL_LINE
    art_span = (len(art) - 1) * art_line
    half = max(panel_span / 2 + LINE_PAD * PANEL_FONT, art_span / 2 + LINE_PAD * art_font)
    axis = MARGIN + half

    panel_lines, _, prompt_y = build_panel(panel_x, axis - panel_span / 2 + LINE_MID * PANEL_FONT)
    art_y0 = axis - art_span / 2 + LINE_MID * art_font

    width = int(panel_x + PANEL_COLS * PANEL_FONT * ADVANCE + MARGIN)
    height = round(2 * axis)

    cursor_x = panel_x + 2 * PANEL_FONT * ADVANCE
    cursor_w = PANEL_FONT * ADVANCE
    cursor_h = PANEL_FONT * 0.92
    cursor_y = prompt_y - PANEL_FONT * 0.76
    cursor_rect = (
        f'<rect x="{cursor_x:.2f}" y="{cursor_y:.2f}" width="{cursor_w:.2f}" '
        f'height="{cursor_h:.2f}" rx="1.5" fill="{c["value"]}">'
        f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" '
        f'dur="1.06s" calcMode="discrete" repeatCount="indefinite"/></rect>'
    )

    art_tspans = "\n".join(
        render_art_line(line, color_line, MARGIN, art_y0 + i * art_line)
        for i, (line, color_line) in enumerate(zip(art, col))
    )

    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}px" height="{height}px"
     viewBox="0 0 {width} {height}" font-family="ConsolasFallback,Consolas,Menlo,monospace">
<style>
@font-face {{
  src: local('Consolas'), local('Consolas Bold');
  font-family: 'ConsolasFallback';
  font-display: swap;
  size-adjust: 109%;
}}
.key {{fill: {c['key']};}}
.value {{fill: {c['value']};}}
.title {{fill: {c['key']}; font-weight: bold;}}
.addColor {{fill: {c['add']};}}
.delColor {{fill: {c['del']};}}
.cc {{fill: {c['dots']};}}
.artSoft {{fill: {c['art_soft']};}}
.flower {{fill: {c['flower']}; font-weight: bold;}}
.blush {{fill: {c['blush']};}}
text, tspan {{white-space: pre;}}
</style>
<rect x="0.5" y="0.5" width="{width - 1}px" height="{height - 1}px" fill="{c['bg']}" stroke="{c['border']}" stroke-width="1" rx="15"/>
<text fill="{c['art']}" font-size="{art_font:.2f}px" class="ascii">
{art_tspans}
</text>
<text fill="{c['fg']}" font-size="{PANEL_FONT:g}px">
{chr(10).join(panel_lines)}
</text>
{cursor_rect}
</svg>
"""


def main() -> None:
    art, _ = load_art()
    cols = max(len(l) for l in art)
    f, ln = art_metrics(cols)
    print(f"art      : {cols} cols x {len(art)} lines -> {f:.2f}px / {ln:.2f}px line")
    print(f"uptime   : {uptime()}")
    print(f"stats    : {'cache/stats.json' if STATS_SRC.exists() else 'not fetched yet (placeholders)'}")
    out = ROOT / "profile_card.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.name} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
