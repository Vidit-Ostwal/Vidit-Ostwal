"""Generate the banner, project cards and link buttons used by README.md.

GitHub strips scripts from READMEs, but an <a> around an <img> stays
clickable and SVG animations (SMIL) still play, so every card and button
is its own SVG file.

Run:  python scripts/build_readme_terminal.py
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "readme"
FONT = "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# palette shared with assets/banner.svg
PAGE = "#0a0e0c"
BG = "#0d1210"
BAR = "#111713"
STROKE = "#1c2420"
GREEN = "#3ddc84"
AMBER = "#d9a440"
BLUE = "#5fb3f9"
VIOLET = "#a78bfa"
RED = "#ff5f56"
TEXT = "#eafbf0"
DIM = "#8a9a90"
MUTED = "#5a6b61"

CW, CH = 440, 250  # card size
VX, VY, VW, VH = 0, 32, CW, 140  # visual area inside a card


def svg(w: int, h: int, body: str) -> str:
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="{FONT}">{body}</svg>\n'
    )


def text(x, y, s, fill, size=13, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def fade_in(begin: float, body: str) -> str:
    return (
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
        f'begin="{begin}s" dur="0.4s" fill="freeze" />{body}</g>'
    )


def draw_on(d: str, color: str, length: int, dur: float, begin: float = 0, width: float = 2.5, loop: bool = True) -> str:
    """A path that draws itself; loops by holding, then redrawing."""
    if loop:
        anim = (
            f'<animate attributeName="stroke-dashoffset" values="{length};0;0" '
            f'keyTimes="0;0.6;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" />'
        )
    else:
        anim = (
            f'<animate attributeName="stroke-dashoffset" from="{length}" to="0" '
            f'dur="{dur}s" begin="{begin}s" fill="freeze" />'
        )
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-dasharray="{length}" stroke-dashoffset="{length}">{anim}</path>'
    )


# ---------------------------------------------------------------- visuals


def vis_survival() -> str:
    """Isometric voxel terrain, a player, and a vision-model viewfinder."""
    a, h = 18, 11
    x0, y0 = 200, 66
    heights = [
        [1, 1, 2, 2, 1],
        [1, 2, 3, 2, 1],
        [0, 1, 2, 1, 1],
        [0, 0, 1, 1, 2],
        [0, 0, 0, 1, 1],
    ]
    out = []
    cells = sorted(((i, j) for i in range(5) for j in range(5)), key=lambda c: c[0] + c[1])
    for i, j in cells:
        z = heights[j][i]
        x = x0 + (i - j) * a
        y = y0 + (i + j) * a / 2 - z * h
        top = f"{x},{y} {x + a},{y + a / 2} {x},{y + a} {x - a},{y + a / 2}"
        depth = h * (z + 1)
        left = f"{x - a},{y + a / 2} {x},{y + a} {x},{y + a + depth} {x - a},{y + a / 2 + depth}"
        right = f"{x},{y + a} {x + a},{y + a / 2} {x + a},{y + a / 2 + depth} {x},{y + a + depth}"
        grass = "#2f9e63" if z else "#2a6f8f"  # height 0 is water
        out.append(f'<polygon points="{left}" fill="#18271f" />')
        out.append(f'<polygon points="{right}" fill="#132019" />')
        out.append(f'<polygon points="{top}" fill="{grass}" stroke="#0d1210" stroke-width="0.6" />')
    # player standing on the tallest block (i=2, j=1, z=3)
    px, py = x0 + (2 - 1) * a, y0 + 3 * a / 2 - 3 * h + a / 2
    out.append(
        f'<g><rect x="{px - 4}" y="{py - 16}" width="8" height="12" rx="1" fill="{AMBER}" />'
        f'<rect x="{px - 3}" y="{py - 22}" width="6" height="6" rx="1" fill="{TEXT}" />'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-3;0,0" '
        f'dur="1.2s" repeatCount="indefinite" /></g>'
    )
    # viewfinder brackets pulsing around the player
    b, cx, cy = 22, px, py - 12
    corners = (
        f"M{cx - b},{cy - b + 7} v-7 h7 M{cx + b - 7},{cy - b} h7 v7 "
        f"M{cx + b},{cy + b - 7} v7 h-7 M{cx - b + 7},{cy + b} h-7 v-7"
    )
    out.append(
        f'<path d="{corners}" fill="none" stroke="{GREEN}" stroke-width="2">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite" /></path>'
    )
    out.append(text(cx + b + 8, cy + 4, "vlm: jump →", GREEN, 11))
    return "".join(out)


def vis_ui_harness() -> str:
    """A browser page with a broken element being caught and fixed."""
    x, y, w, h = 120, 44, 200, 116
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#121a16" stroke="{STROKE}" />',
        f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="6" fill="{BAR}" />',
        f'<circle cx="{x + 10}" cy="{y + 8}" r="2.5" fill="{RED}" />',
        f'<circle cx="{x + 18}" cy="{y + 8}" r="2.5" fill="{AMBER}" />',
        f'<circle cx="{x + 26}" cy="{y + 8}" r="2.5" fill="{GREEN}" />',
        f'<rect x="{x + 40}" y="{y + 4}" width="120" height="8" rx="4" fill="{STROKE}" />',
        f'<rect x="{x + 14}" y="{y + 28}" width="90" height="8" rx="2" fill="{DIM}" opacity="0.6" />',
        f'<rect x="{x + 14}" y="{y + 42}" width="150" height="5" rx="2" fill="{MUTED}" opacity="0.6" />',
        f'<rect x="{x + 14}" y="{y + 52}" width="130" height="5" rx="2" fill="{MUTED}" opacity="0.6" />',
        f'<rect x="{x + 14}" y="{y + 70}" width="80" height="30" rx="4" fill="{STROKE}" />',
    ]
    # the misplaced button: hangs off the edge, then snaps into place
    out.append(
        f'<rect y="{y + 76}" width="70" height="18" rx="9" fill="{BLUE}">'
        f'<animate attributeName="x" values="{x + 160};{x + 160};{x + 112};{x + 112}" '
        f'keyTimes="0;0.45;0.6;1" dur="4s" repeatCount="indefinite" /></rect>'
    )
    out.append(
        f'<rect y="{y + 71}" width="80" height="28" rx="4" fill="none" stroke="{RED}" '
        f'stroke-width="1.5" stroke-dasharray="4 3">'
        f'<animate attributeName="x" values="{x + 155};{x + 155};{x + 107};{x + 107}" '
        f'keyTimes="0;0.45;0.6;1" dur="4s" repeatCount="indefinite" />'
        f'<animate attributeName="stroke" values="{RED};{RED};{GREEN};{GREEN}" '
        f'keyTimes="0;0.55;0.6;1" dur="4s" repeatCount="indefinite" /></rect>'
    )
    out.append(
        f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.6;0.65;1" '
        f'dur="4s" repeatCount="indefinite" />'
        f'<circle cx="{x + w + 26}" cy="{y + 84}" r="11" fill="{GREEN}" />'
        f'<path d="M{x + w + 20},{y + 84} l4,4 l8,-8" stroke="{PAGE}" stroke-width="2.5" fill="none" /></g>'
    )
    out.append(
        f'<g><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.55;0.6;1" '
        f'dur="4s" repeatCount="indefinite" />'
        f'<circle cx="{x + w + 26}" cy="{y + 84}" r="11" fill="{RED}" />'
        f'<path d="M{x + w + 21},{y + 79} l10,10 M{x + w + 31},{y + 79} l-10,10" stroke="{PAGE}" stroke-width="2.5" /></g>'
    )
    return "".join(out)


def vis_prime_env() -> str:
    """Python source flowing into a visual HTML report."""
    out = [
        f'<rect x="70" y="52" width="110" height="96" rx="6" fill="#121a16" stroke="{STROKE}" />',
        text(82, 70, "env.py", MUTED, 10),
    ]
    for k, (w, c) in enumerate([(70, BLUE), (52, DIM), (80, DIM), (44, AMBER), (66, DIM), (38, DIM)]):
        out.append(f'<rect x="{82 + (k % 2) * 8}" y="{80 + k * 10}" width="{w}" height="4" rx="2" fill="{c}" opacity="0.7" />')
    # flowing arrow
    out.append(
        f'<path d="M192,100 H248" stroke="{GREEN}" stroke-width="2" stroke-dasharray="5 5">'
        f'<animate attributeName="stroke-dashoffset" from="20" to="0" dur="0.8s" repeatCount="indefinite" /></path>'
        f'<path d="M244,94 l8,6 l-8,6" fill="none" stroke="{GREEN}" stroke-width="2" />'
    )
    # report page with bars that grow
    out.append(f'<rect x="262" y="46" width="112" height="108" rx="6" fill="#eafbf0" opacity="0.95" />')
    out.append(f'<rect x="274" y="58" width="60" height="7" rx="2" fill="#0d1210" />')
    out.append(f'<rect x="274" y="70" width="86" height="4" rx="2" fill="#8a9a90" />')
    for k, (hgt, c) in enumerate([(28, GREEN), (44, BLUE), (20, AMBER), (36, VIOLET), (50, GREEN)]):
        bx, base = 276 + k * 17, 142
        out.append(
            f'<rect x="{bx}" width="11" rx="2" fill="{c}">'
            f'<animate attributeName="height" values="0;{hgt};{hgt}" keyTimes="0;0.3;1" dur="3s" begin="{k * 0.1}s" repeatCount="indefinite" />'
            f'<animate attributeName="y" values="{base};{base - hgt};{base - hgt}" keyTimes="0;0.3;1" dur="3s" begin="{k * 0.1}s" repeatCount="indefinite" /></rect>'
        )
    return "".join(out)


MAZE = [
    "###########",
    "#....#....#",
    "#.##...#..#",
    "#....#..#.#",
    "###########",
]


def vis_maze() -> str:
    """Ice-sliding maze with two agents sliding wall to wall."""
    s, mx, my = 20, 110, 52

    def c(col, row):
        return mx + col * s + s / 2, my + row * s + s / 2

    out = []
    for r, line in enumerate(MAZE):
        for col, ch in enumerate(line):
            x, y = mx + col * s, my + r * s
            if ch == "#":
                out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{s - 2}" height="{s - 2}" rx="3" fill="#24302a" />')
            else:
                out.append(
                    f'<rect x="{x + 1}" y="{y + 1}" width="{s - 2}" height="{s - 2}" rx="3" fill="#123040" />'
                    f'<path d="M{x + 5},{y + 12} l6,-6" stroke="#5fb3f9" stroke-width="1" opacity="0.35" />'
                )

    def agent(points, color, dur):
        d = "M" + " L".join(f"{c(*p)[0]},{c(*p)[1]}" for p in points)
        return (
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" opacity="0.25" />'
            f'<circle r="6" fill="{color}"><animateMotion path="{d}" dur="{dur}s" repeatCount="indefinite" '
            f'calcMode="linear" /></circle>'
        )

    out.append(agent([(1, 1), (4, 1), (4, 3), (1, 3), (1, 1)], GREEN, 5))
    out.append(agent([(9, 1), (6, 1), (6, 3), (6, 1), (9, 1), (9, 3), (9, 1)], AMBER, 6))
    return "".join(out)


def vis_negotiation() -> str:
    """Seller's ask falls, buyer's offer rises, they meet at a deal."""
    out = [
        f'<path d="M90,152 H350 M90,152 V46" stroke="{STROKE}" stroke-width="1.5" />',
        text(64, 62, "$140", AMBER, 10),
        text(64, 146, "$80", BLUE, 10),
    ]
    ask = "M92,58 L150,72 L205,86 L255,96 L300,101"
    bid = "M92,140 L150,126 L205,116 L255,106 L300,101"
    out.append(draw_on(ask, AMBER, 230, 5))
    out.append(draw_on(bid, BLUE, 230, 5))
    out.append(
        f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.55;0.6;1" '
        f'dur="5s" repeatCount="indefinite" />'
        f'<circle cx="300" cy="101" r="7" fill="{GREEN}" />'
        f'<circle cx="300" cy="101" r="7" fill="none" stroke="{GREEN}">'
        f'<animate attributeName="r" values="7;16" dur="1s" repeatCount="indefinite" />'
        f'<animate attributeName="opacity" values="1;0" dur="1s" repeatCount="indefinite" /></circle>'
        + text(316, 105, "deal $105", GREEN, 11)
        + "</g>"
    )
    return "".join(out)


def vis_rlm() -> str:
    """A console streaming steps next to a rising reward curve."""
    out = [f'<rect x="60" y="48" width="150" height="104" rx="6" fill="#121a16" stroke="{STROKE}" />']
    for k, w in enumerate([90, 60, 110, 74, 96]):
        y = 64 + k * 17
        out.append(
            fade_in(
                0.3 + k * 0.35,
                text(70, y + 4, ">", GREEN, 11)
                + f'<rect x="84" y="{y - 1}" width="{w}" height="5" rx="2" fill="{DIM}" opacity="0.6" />',
            )
        )
    out.append(f'<path d="M240,150 H390 M240,150 V50" stroke="{STROKE}" stroke-width="1.5" />')
    out.append(text(244, 60, "reward", MUTED, 10))
    curve = "M242,144 C270,142 282,132 296,118 S322,84 340,74 S372,62 388,60"
    out.append(draw_on(curve, GREEN, 190, 4))
    return "".join(out)


def vis_docs() -> str:
    """One English doc fanning out into translated copies on every push."""
    out = []

    def page(x, y, label, color, scale=1.0):
        w, h = 48 * scale, 60 * scale
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#121a16" stroke="{color}" stroke-width="1.5" />'
            f'<rect x="{x + 8}" y="{y + 10}" width="{w - 16}" height="3" rx="1.5" fill="{DIM}" opacity="0.5" />'
            f'<rect x="{x + 8}" y="{y + 17}" width="{w - 22}" height="3" rx="1.5" fill="{DIM}" opacity="0.5" />'
            + text(x + w / 2, y + h - 10, label, color, int(12 * scale), 'text-anchor="middle" font-weight="700"')
        )

    out.append(page(100, 62, "en", TEXT, 1.25))
    targets = [(270, 44, "es"), (350, 78, "ja"), (250, 108, "hi")]
    for k, (x, y, lab) in enumerate(targets):
        out.append(
            f'<path d="M166,100 C210,100 220,{y + 30} {x - 4},{y + 30}" fill="none" stroke="{GREEN}" '
            f'stroke-width="1.5" stroke-dasharray="4 4">'
            f'<animate attributeName="stroke-dashoffset" from="16" to="0" dur="0.7s" repeatCount="indefinite" /></path>'
        )
        out.append(
            f'<g><animate attributeName="opacity" values="0.25;1;1;0.25" keyTimes="0;0.2;0.8;1" dur="3s" '
            f'begin="{k * 0.4}s" repeatCount="indefinite" />{page(x, y, lab, GREEN)}</g>'
        )
    out.append(text(98, 156, "git push", MUTED, 10))
    return "".join(out)


def vis_more() -> str:
    return (
        text(CW / 2, 118, "cd ~/projects", TEXT, 22, 'text-anchor="middle" font-weight="700"')
        + text(CW / 2, 148, "launch posts, live demos & more", DIM, 13, 'text-anchor="middle"')
        + f'<g><animateTransform attributeName="transform" type="translate" values="0,0;6,0;0,0" '
        f'dur="1.2s" repeatCount="indefinite" />'
        + text(CW / 2, 190, "→", GREEN, 26, 'text-anchor="middle"')
        + "</g>"
    )


# ---------------------------------------------------------------- frames


def card(path: str, title: str, tagline: str, tag: str, color: str, visual: str) -> str:
    body = (
        f'<rect x="0.75" y="0.75" width="{CW - 1.5}" height="{CH - 1.5}" rx="10" fill="{BG}" stroke="{STROKE}" stroke-width="1.5" />'
        f'<path d="M0.75,30 V10.75 a10,10 0 0 1 10,-10 H{CW - 10.75} a10,10 0 0 1 10,10 V30 Z" fill="{BAR}" />'
        f'<circle cx="18" cy="16" r="4.5" fill="{RED}" /><circle cx="33" cy="16" r="4.5" fill="{AMBER}" />'
        f'<circle cx="48" cy="16" r="4.5" fill="{GREEN}" />'
        + text(66, 20, path, MUTED, 11)
        + text(CW - 16, 20, "↗", MUTED, 13, 'text-anchor="end"')
    )
    if title:
        body += (
            f'<rect x="1.5" y="{VY}" width="{CW - 3}" height="{VH}" fill="{PAGE}" />'
            f'<rect x="0.75" y="{VY + VH}" width="{CW - 1.5}" height="1" fill="{STROKE}" />'
        )
    body += visual
    if title:
        tag_w = len(tag) * 7.2 + 16
        body += (
            text(20, VY + VH + 34, title, TEXT, 18, 'font-weight="700"')
            + text(20, VY + VH + 58, tagline, DIM, 12.5)
            + f'<rect x="{CW - 20 - tag_w}" y="{VY + VH + 20}" width="{tag_w}" height="20" rx="10" '
            f'fill="none" stroke="{color}" stroke-width="1.2" />'
            + text(CW - 20 - tag_w / 2, VY + VH + 34, tag, color, 12, 'text-anchor="middle"')
        )
    return svg(CW, CH, body)


# Brand marks from Simple Icons (CC0, simpleicons.org), 24x24 viewBox.
LINKEDIN = (
    "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046"
    "c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063"
    " 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0"
    " 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"
)
X_LOGO = (
    "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837"
    " 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z"
)
GMAIL = (
    "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457"
    "c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"
)


def icon(kind: str) -> tuple[str, str]:
    """(tile colour, 24x24 icon markup) for a link button."""
    line = 'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "linkedin":
        return "#0A66C2", f'<path d="{LINKEDIN}" fill="#ffffff" />'
    if kind == "x":
        return "#000000", f'<path d="{X_LOGO}" fill="#ffffff" />'
    if kind == "email":
        return "#ffffff", f'<path d="{GMAIL}" fill="#EA4335" />'
    if kind == "website":
        a = line.format(c=PAGE)
        return GREEN, (
            f'<circle cx="12" cy="12" r="10" {a} /><ellipse cx="12" cy="12" rx="4.2" ry="10" {a} />'
            f'<path d="M2 12h20M4 7h16M4 17h16" {a} />'
        )
    if kind == "writing":
        a = line.format(c=PAGE)
        return AMBER, f'<path d="M4 20l4.5-1L20 7.5a2.1 2.1 0 0 0-3-3L5.5 16z M14.5 6.5l3 3" {a} /><path d="M12 20h8" {a} />'
    if kind == "feedback":
        a = line.format(c="#ffffff")
        return VIOLET, (
            f'<path d="M3 5.5A2.5 2.5 0 0 1 5.5 3h13A2.5 2.5 0 0 1 21 5.5v9a2.5 2.5 0 0 1-2.5 2.5H10l-5 4v-4h0.5A2.5 2.5 0 0 1 3 14.5z" {a} />'
            '<circle cx="8" cy="10" r="1.3" fill="#ffffff" /><circle cx="12" cy="10" r="1.3" fill="#ffffff" />'
            '<circle cx="16" cy="10" r="1.3" fill="#ffffff" />'
        )
    raise ValueError(kind)


def button(kind: str, label: str) -> str:
    w, h, t = 170, 56, 36  # t = icon tile size
    tile, mark = icon(kind)
    ty = (h - t) / 2
    edge = f' stroke="{STROKE}" stroke-width="1"' if tile == "#000000" else ""
    return svg(
        w,
        h,
        f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="{BG}" stroke="{STROKE}" stroke-width="1.5" />'
        f'<rect x="10" y="{ty}" width="{t}" height="{t}" rx="8" fill="{tile}"{edge} />'
        f'<g transform="translate({10 + (t - 20) / 2},{ty + (t - 20) / 2}) scale({20 / 24})">{mark}</g>'
        + text(58, h / 2 + 5, label, TEXT, 15, 'font-weight="600"')
        + text(w - 12, h / 2 + 5, "↗", MUTED, 13, 'text-anchor="end"'),
    )


PROJECTS = [
    ("survival", "~/automating-3d-survival", "3D Survival Agent", "a VLM that plays the game", "agent", AMBER, vis_survival),
    ("ui-harness", "~/automatic-ui-fixing-harness", "UI Fixing Harness", "finds UI bugs, verifies fixes", "tooling", BLUE, vis_ui_harness),
    ("maze-bench", "~/maze-bench-openenv", "Maze Bench", "multi-agent ice-sliding maze", "rl-env", GREEN, vis_maze),
    ("negotiation", "~/price-negotiation-rl", "Price Negotiation RL", "LLM buyer vs. LLM seller", "rl-env", GREEN, vis_negotiation),
    ("prime-env", "~/understanding-prime-env", "Understanding Prime Env", "any env.py → visual report", "skill", VIOLET, vis_prime_env),
    ("rlm-demo", "~/rlm-demo", "RLM Demo", "chat console for RL agents", "rl-env", GREEN, vis_rlm),
    ("docsbot", "~/makemydocsbot", "MakeMyDocsBot", "docs translated on every push", "crewai", AMBER, vis_docs),
]

BUTTONS = [
    ("website", "website"),
    ("writing", "writing"),
    ("linkedin", "linkedin"),
    ("x", "x"),
    ("email", "email"),
    ("feedback", "feedback"),
]


# ---------------------------------------------------------------- banner

BANNER = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
LOOP = 3.0  # seconds per agent/environment step
WALLS = {(3, 0), (4, 2), (1, 3), (0, 2)}
# where the agent slides to on each step (it stops only at walls or edges)
STOPS = [(0, 1), (5, 1), (5, 3), (2, 3), (2, 0), (0, 0)]


def chip(x: float, y: float, label: str, color: str, pulse: bool = False) -> tuple[str, float]:
    w = len(label) * 8.4 + 40
    dot = f'<circle cx="{x + 16}" cy="{y + 15}" r="4" fill="{color}">'
    if pulse:
        dot += '<animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite" />'
    dot += "</circle>"
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="{BAR}" stroke="{STROKE}" stroke-width="1.2" />'
        + dot
        + text(x + 28, y + 20, label, DIM, 14)
    ), w


def banner() -> str:
    W, H = 1200, 320
    out = [
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{BG}" stroke="{STROKE}" stroke-width="1.5" />',
        f'<path d="M1.75,40 V13 a12,12 0 0 1 12,-12 H{W - 13.75} a12,12 0 0 1 12,12 V40 Z" fill="{BAR}" />',
        f'<circle cx="26" cy="21" r="6" fill="{RED}" /><circle cx="48" cy="21" r="6" fill="{AMBER}" />'
        f'<circle cx="70" cy="21" r="6" fill="{GREEN}" />',
        text(96, 26, "vidit@github:~", MUTED, 13),
        text(W - 24, 26, "vidit-ostwal.github.io ↗", GREEN, 13, 'text-anchor="end"'),
    ]

    # left: who, visible from the first frame
    out.append(
        f'<text x="56" y="90" font-size="17"><tspan fill="{GREEN}">$ </tspan><tspan fill="{DIM}">whoami</tspan></text>'
        f'<rect x="146" y="76" width="9" height="18" fill="{GREEN}">'
        '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite" /></rect>'
    )
    out.append(text(54, 152, "VIDIT OSTWAL", TEXT, 60, 'font-weight="800" letter-spacing="2"'))
    out.append(
        f'<text x="56" y="192" font-size="18" fill="{DIM}">I build the <tspan fill="{GREEN}">frameworks</tspan> agents run on,</text>'
        f'<text x="56" y="218" font-size="18" fill="{DIM}">and the <tspan fill="{BLUE}">environments</tspan> they learn in.</text>'
    )
    x = 56
    for label, color, pulse in [
        ("now: open source @ crewAI", GREEN, True),
        ("125 PRs · #6", AMBER, False),
        ("ex-GenAI @ Piramal", BLUE, False),
    ]:
        c, w = chip(x, 252, label, color, pulse)
        out.append(c)
        x += w + 10

    # right: agent <-> environment loop
    ax, ay, aw, ah = 716, 92, 130, 96  # agent box
    s, ex, ey = 28, 960, 86  # env grid cell size and origin (6 x 4)
    out.append(
        f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="12" fill="{BAR}" stroke="{GREEN}" stroke-width="1.5" />'
        + text(ax + aw / 2, ay + 38, "agent", TEXT, 16, 'text-anchor="middle" font-weight="700"')
    )
    for k in range(3):  # thinking dots
        out.append(
            f'<circle cx="{ax + aw / 2 - 16 + k * 16}" cy="{ay + 64}" r="4" fill="{GREEN}">'
            f'<animate attributeName="opacity" values="0.2;1;0.2" dur="1.2s" begin="{k * 0.2}s" repeatCount="indefinite" /></circle>'
        )
    for r in range(4):
        for c in range(6):
            cx, cy = ex + c * s, ey + r * s
            if (c, r) in WALLS:
                out.append(f'<rect x="{cx + 1}" y="{cy + 1}" width="{s - 2}" height="{s - 2}" rx="4" fill="#24302a" />')
            else:
                out.append(
                    f'<rect x="{cx + 1}" y="{cy + 1}" width="{s - 2}" height="{s - 2}" rx="4" fill="#123040" />'
                    f'<path d="M{cx + 7},{cy + 17} l9,-9" stroke="{BLUE}" stroke-width="1" opacity="0.35" />'
                )
    out.append(text(ex + 3 * s, ey + 4 * s + 22, "environment", TEXT, 16, 'text-anchor="middle" font-weight="700"'))

    # the agent's piece slides one stop per loop, during the middle of the loop
    n = len(STOPS)
    total = LOOP * n
    vals, times = [], []
    for i, (c, r) in enumerate(STOPS):
        here = f"{ex + c * s + s / 2},{ey + r * s + s / 2}"
        nc, nr = STOPS[(i + 1) % n]
        there = f"{ex + nc * s + s / 2},{ey + nr * s + s / 2}"
        t0 = (i * LOOP + LOOP * 0.36) / total
        t1 = (i * LOOP + LOOP * 0.52) / total
        if i == 0:
            vals.append(here)
            times.append(0)
        vals += [here, there]
        times += [t0, t1]
    vals.append(vals[-1])
    times.append(1)
    cx0, cy0 = vals[0].split(",")
    out.append(
        f'<circle cx="0" cy="0" r="9" fill="{GREEN}">'
        f'<animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
        f'keyTimes="{";".join(f"{t:.4f}" for t in times)}" dur="{total}s" repeatCount="indefinite" /></circle>'
    )

    # action packet: agent -> env along the top; reward packet: env -> agent along the bottom
    act = f"M{ax + aw + 6},{ay + 30} C{ax + aw + 50},{ay + 4} {ex - 50},{ay + 4} {ex - 8},{ay + 26}"
    rew = f"M{ex - 8},{ay + 72} C{ex - 50},{ay + 96} {ax + aw + 50},{ay + 96} {ax + aw + 6},{ay + 70}"
    for d, color, label, ly, kp, kt, ov, ot in [
        (act, GREEN, "action", ay - 2, "0;1;1", "0;0.33;1", "1;1;0;0", "0;0.33;0.36;1"),
        (rew, AMBER, "reward", ay + 104, "0;0;1;1", "0;0.52;0.85;1", "0;0;1;1;0;0", "0;0.5;0.52;0.85;0.88;1"),
    ]:
        out.append(f'<path d="{d}" fill="none" stroke="{STROKE}" stroke-width="2" stroke-dasharray="4 5" />')
        out.append(text((ax + aw + ex) / 2, ly, label, color, 13, 'text-anchor="middle"'))
        out.append(
            f'<circle r="6" fill="{color}"><animateMotion path="{d}" keyPoints="{kp}" keyTimes="{kt}" '
            f'calcMode="linear" dur="{LOOP}s" repeatCount="indefinite" />'
            f'<animate attributeName="opacity" values="{ov}" keyTimes="{ot}" dur="{LOOP}s" repeatCount="indefinite" /></circle>'
        )
    out.append(
        f'<text x="{ax + aw - 4}" y="{ay - 8}" font-size="15" fill="{AMBER}" font-weight="700" opacity="0">+1'
        f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.84;0.9;1" dur="{LOOP}s" repeatCount="indefinite" />'
        f'<animate attributeName="y" values="{ay - 2};{ay - 2};{ay - 8};{ay - 18}" keyTimes="0;0.84;0.9;1" dur="{LOOP}s" repeatCount="indefinite" /></text>'
    )

    # learning curve under both
    out.append(f'<path d="M716,296 H1132" stroke="{STROKE}" stroke-width="1.5" />')
    out.append(text(716, 262, "return", MUTED, 12))
    curve = "M716,294 C780,293 800,288 840,284 S900,270 940,272 S1000,258 1040,250 S1100,244 1132,242"
    out.append(draw_on(curve, GREEN, 440, total / 2, width=2.5))

    return (
        f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="{FONT}" role="img" aria-label="Vidit Ostwal">' + "".join(out) + "</svg>\n"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for slug, path, title, tagline, tag, color, vis in PROJECTS:
        files[f"card-{slug}.svg"] = card(path, title, tagline, tag, color, vis())
    files["card-more.svg"] = card("~/vidit-ostwal.github.io/projects", "", "", "", GREEN, vis_more())
    for slug, label in BUTTONS:
        files[f"btn-{slug}.svg"] = button(slug, label)

    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, content in files.items():
        (OUT / name).write_text(content)
    BANNER.write_text(banner())
    print(f"wrote {len(files)} svgs to {OUT} and {BANNER.name}")


if __name__ == "__main__":
    main()
