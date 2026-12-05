#!/usr/bin/env python3
"""Draws the profile's SVGs into ../assets. Standard library only.

Theme: a dark notes vault. Misty violet mountains, coloured callouts, note cards,
a graph view and a pixel cat at a laptop.

Text uses system font stacks (SVGs in a README load as <img>, so web fonts are
blocked). Layout leaves slack for the width differences between platforms.

Usage: python3 tools/build.py        (activity.svg comes from tools/activity.py)
"""
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

BG, PANEL, LINE = "#0c0b11", "#13121a", "#26232f"
TEXT, MUTED, DIM = "#ECE7F7", "#9A94AB", "#5F5A6E"
C = {
    "violet": "#A782F2", "blue": "#5B8DEF", "rose": "#E8708F",
    "green": "#7CC88A", "teal": "#56CFC4", "amber": "#F2A65A",
}
FONTS = (
    ".s{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Arial,sans-serif}"
    ".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def svg(name, w, h, title, body, style=""):
    out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
        f"<style>{FONTS}{style}</style>{body}</svg>\n"
    )
    (OUT / name).write_text(out)


def t(x, y, s, size, fill=TEXT, cls="s", weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'
    )


def pill(x, y, s, color, anchor="start"):
    """Mono tag pill. Mono glyphs are ~0.6em everywhere, so width is predictable."""
    w = len(s) * 7.9 + 18
    if anchor == "end":
        x -= w
    return (
        f'<rect x="{x:.1f}" y="{y - 17}" width="{w:.1f}" height="24" rx="12" fill="{color}" fill-opacity=".16"/>'
        + t(x + 9, y, s, 13, color, "m")
    ), w


ICONS = {
    "target": lambda c: f'<g fill="none" stroke="{c}" stroke-width="2"><circle cx="9" cy="9" r="8"/><circle cx="9" cy="9" r="4"/></g><circle cx="9" cy="9" r="1.6" fill="{c}"/>',
    "bag": lambda c: f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"><path d="M2 6h14l-1.4 11H3.4z"/><path d="M5.5 6V4.5a3.5 3.5 0 0 1 7 0V6"/></g>',
    "chart": lambda c: f'<g fill="{c}"><rect x="1" y="10" width="4" height="8" rx="1"/><rect x="7" y="5" width="4" height="13" rx="1"/><rect x="13" y="1" width="4" height="17" rx="1"/></g>',
    "code": lambda c: f'<g fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 4 1 9l5 5M12 4l5 5-5 5"/></g>',
    "spark": lambda c: f'<path fill="{c}" d="M9 0c1 5 4 8 9 9-5 1-8 4-9 9-1-5-4-8-9-9 5-1 8-4 9-9z"/>',
    "note": lambda c: f'<g fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"><path d="M3 1h8l5 5v11H3z"/><path d="M11 1v5h5M6 10h7M6 14h5"/></g>',
    "graph": lambda c: f'<g stroke="{c}" stroke-width="1.6"><path d="M4 4l10 3M4 4l3 11M14 7l-7 8"/></g><g fill="{c}"><circle cx="4" cy="4" r="3"/><circle cx="14" cy="7" r="3"/><circle cx="7" cy="15" r="3"/></g>',
    "folder": lambda c: f'<path fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" d="M1 4h6l2 2h8v10H1z"/>',
}


def icon(kind, x, y, color):
    return f'<g transform="translate({x} {y})">{ICONS[kind](color)}</g>'


def callout(x, y, w, h, color, kind, title, chevron=True):
    """Panel with a tinted header row, like an Obsidian callout."""
    return (
        f'<rect x="{x + .75}" y="{y + .75}" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{PANEL}" '
        f'stroke="{color}" stroke-opacity=".55" stroke-width="1.5"/>'
        f'<path d="M{x + 1.5} {y + 48}V{y + 12}a10.5 10.5 0 0 1 10.5-10.5h{w - 24}a10.5 10.5 0 0 1 10.5 10.5V{y + 48}z" '
        f'fill="{color}" fill-opacity=".1"/>'
        f'<rect x="{x + 1.5}" y="{y + 48}" width="{w - 3}" height="1" fill="{color}" fill-opacity=".3"/>'
        + icon(kind, x + 20, y + 15, color)
        + t(x + 50, y + 31, title, 17, color, "m", 600)
        + (f'<path d="M{x + w - 30} {y + 22}l5 5 5-5" fill="none" stroke="{color}" stroke-width="2" '
           f'stroke-linecap="round"/>' if chevron else "")
    )


# ---------------------------------------------------------------- banner

CAT = [
    "...OO..........OO...",
    "...OPO........OPO...",
    "...OOOOOOOOOOOOOO...",
    "..OOoOOOOooOOOOoOO..",
    "..OOOOOOOOOOOOOOOO..",
    "..OOEEOOOOOOOOEEOO..",
    "..OOEEOOOOOOOOEEOO..",
    "..OOOOOOWPPWOOOOOO..",
    "..OWWWWWWWWWWWWWWO..",
    "...WWWWWWWWWWWWWW...",
    "..kKKKKKKKKKKKKKKk..",
    "..KKKKKKKKKKKKKKKK..",
    ".WKKKKKKKLLKKKKKKKO.",
    ".WKKKKKKKKKKKKKKKKO.",
    "..KKKKKKKKKKKKKKKK..",
    ".kkkkkkkkkkkkkkkkkk.",
]
CAT_INK = {"O": "#F2A65A", "o": "#C46E34", "W": "#F7F1EA", "P": "#F2A0B4",
           "E": "#141018", "K": "#1B1A23", "k": "#3B3849", "L": "#B996FF"}


def cat(x0, y0, px):
    rects = []
    for r, row in enumerate(CAT):
        c = 0
        while c < len(row):
            ch = row[c]
            run = c
            while run < len(row) and row[run] == ch:
                run += 1
            if ch != ".":
                rects.append(f'<rect x="{x0 + c * px}" y="{y0 + r * px}" width="{(run - c) * px}" '
                             f'height="{px}" fill="{CAT_INK[ch]}"/>')
            c = run
    eyes = "".join(
        f'<rect x="{x0 + ex * px + px * .15:.1f}" y="{y0 + 5 * px + px * .15:.1f}" width="{px * .55:.1f}" '
        f'height="{px * .55:.1f}" fill="#fff"/>' for ex in (4, 14))
    lids = "".join(
        f'<rect x="{x0 + ex * px}" y="{y0 + 5 * px}" width="{2 * px}" height="{2 * px}" fill="#F2A65A"/>'
        for ex in (4, 14))
    glow = (f'<ellipse class="glow" cx="{x0 + 10 * px}" cy="{y0 + 9 * px}" rx="{11 * px}" ry="{5 * px}" '
            f'fill="url(#screen)"/>')
    return (f'<g shape-rendering="crispEdges">{"".join(rects)}{eyes}'
            f'<g class="blink">{lids}</g></g>{glow}')


def ridge(rng, y, amp, rough=0.55, peak=None, w=1280, steps=7):
    pts = [y + rng.uniform(-amp, amp) * .5, y + rng.uniform(-amp, amp) * .5]
    spread = amp
    for _ in range(steps):
        nxt = []
        for a, b in zip(pts, pts[1:]):
            nxt += [a, (a + b) / 2 + rng.uniform(-spread, spread)]
        pts = nxt + [pts[-1]]
        spread *= rough
    n = len(pts) - 1
    xy = []
    for i, py in enumerate(pts):
        px = w * i / n
        if peak:
            cx, ph, pw = peak
            py -= ph * math.exp(-((px - cx) / pw) ** 2)
        xy.append(f"{px:.1f},{py:.1f}")
    return "M0,520 L" + " L".join(xy) + f" L{w},520Z"


def banner():
    w, h = 1280, 520
    rng = random.Random(7)
    layers = [
        (250, 34, "#9B78C2", (330, 120, 90)),
        (282, 46, "#6D4F9E", None),
        (318, 40, "#45346F", (980, 40, 140)),
        (352, 30, "#2A2147", None),
        (394, 16, BG, None),
    ]
    stars = "".join(
        f'<circle class="tw" style="animation-delay:{rng.uniform(0, 4):.1f}s" cx="{rng.uniform(0, w):.0f}" '
        f'cy="{rng.uniform(50, 190):.0f}" r="{rng.choice((0.8, 1, 1.3))}" fill="#fff"/>' for _ in range(46))
    body = [
        "<defs>"
        '<clipPath id="frame"><rect width="1280" height="520" rx="14"/></clipPath>'
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#140E24"/><stop offset=".35" stop-color="#3B2660"/>'
        '<stop offset=".58" stop-color="#8A5C9E"/><stop offset=".72" stop-color="#C995C2"/></linearGradient>'
        '<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{BG}"/></linearGradient>'
        '<radialGradient id="screen"><stop offset="0" stop-color="#B996FF" stop-opacity=".35"/>'
        '<stop offset="1" stop-color="#B996FF" stop-opacity="0"/></radialGradient>'
        '<filter id="blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="16"/></filter>'
        "</defs>",
        '<g clip-path="url(#frame)">',
        f'<rect width="{w}" height="{h}" fill="url(#sky)"/>',
        stars,
        '<circle cx="1010" cy="150" r="34" fill="#F3DDF0" opacity=".9"/>'
        '<circle cx="1010" cy="150" r="70" fill="#F3DDF0" opacity=".08"/>',
    ]
    for i, (y, amp, color, peak) in enumerate(layers):
        body.append(f'<path d="{ridge(rng, y, amp, peak=peak)}" fill="{color}"/>')
        if i < 4:
            fy = y + 20
            body.append(
                f'<g class="fog f{i % 2}" filter="url(#blur)" opacity="{.42 - i * .06:.2f}">'
                f'<ellipse cx="300" cy="{fy}" rx="380" ry="20" fill="#E5C4EC"/>'
                f'<ellipse cx="980" cy="{fy + 8}" rx="420" ry="18" fill="#E5C4EC"/>'
                f'<ellipse cx="1640" cy="{fy}" rx="380" ry="20" fill="#E5C4EC"/></g>')
    body += [
        f'<rect y="330" width="{w}" height="190" fill="url(#shade)"/>',
        # tab bar
        f'<rect width="{w}" height="42" fill="#0B0A10" fill-opacity=".92"/>',
        f'<rect y="41" width="{w}" height="1" fill="{LINE}"/>',
        "".join(f'<circle cx="{22 + i * 18}" cy="21" r="5.5" fill="{c}"/>'
                for i, c in enumerate(("#F2617A", "#F2B35A", "#6CCB7E"))),
        '<path d="M88 42V14a6 6 0 0 1 6-6h196a6 6 0 0 1 6 6v28z" fill="#1A1824"/>',
        icon("note", 104, 13, C["violet"]),
        t(132, 27, "Home.md", 14, TEXT, "m"),
        t(272, 27, "×", 16, DIM, "m"),
        t(318, 27, "+", 18, DIM, "m"),
        t(w - 24, 27, "vault / nanzz02", 13, DIM, "m", anchor="end"),
        # title
        t(56, 440, "Nandini Gupta", 64, TEXT, "s", 750, extra='letter-spacing="-1.5"'),
        t(58, 478, "retail & marketing student  ·  I turn case studies into things you can click",
          17, "#C9BEE0", "m"),
        # desk + cat
        f'<rect x="1000" y="496" width="280" height="10" fill="#6B4A2F"/>'
        f'<rect x="1000" y="506" width="280" height="14" fill="#4A321F"/>',
        cat(1062, 384, 7),
        "</g>",
    ]
    style = (
        ".fog{animation:drift 38s linear infinite}.f1{animation-duration:54s;animation-direction:reverse}"
        "@keyframes drift{from{transform:translateX(0)}to{transform:translateX(-660px)}}"
        ".tw{animation:tw 4s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:.9}}"
        ".blink{opacity:0;animation:blink 5s infinite}@keyframes blink{0%,93%,100%{opacity:0}95%,97%{opacity:1}}"
        ".glow{animation:glow 3s ease-in-out infinite}@keyframes glow{50%{opacity:.6}}"
    )
    svg("banner.svg", w, h, "Nandini Gupta: retail and marketing student who turns case studies into "
        "things you can click. A pixel cat types on a laptop below violet misty mountains.",
        "".join(body), style)


# ---------------------------------------------------------------- about + graph

PROJECTS = [
    # group, slug, title, path, description, tags, url, label
    ("strategy", "find-the-signal", "Find the Signal", "strategy/find-the-signal.md",
     "A two-minute STP experience for Spotify India, skinned like Wrapped. The room picks the segment.",
     ["#stp", "#spotify"], "https://nanzz02.github.io/spotify-find-the-signal/", "live"),
    ("strategy", "signal-studio", "Signal Studio", "strategy/signal-studio.md",
     "The same STP engine for any brand. Drop in a brand pack and present.",
     ["#stp", "#tool"], "https://nanzz02.github.io/signal-studio/", "live"),
    ("strategy", "spotify-stp-lab", "Spotify STP Lab", "strategy/spotify-stp-lab.md",
     "The room plays CMO and runs Spotify's segmentation, targeting and positioning.",
     ["#workshop", "#spotify"], "https://nanzz02.github.io/spotify-stp-lab/", "live"),
    ("strategy", "ob-audit", "OB Personal Audit", "strategy/ob-personal-audit.md",
     "A brand audit of one, run on myself, as a dashboard with a PDF export.",
     ["#audit", "#dashboard"], "https://nanzz02.github.io/ob-personal-audit/ob-dashboard.html", "live"),
    ("retail", "analog-paddock", "Analog Paddock", "retail/analog-paddock.md",
     "An F1 paddock-culture pop-up store, from brand direction to an iOS prototype.",
     ["#f1", "#pop-up"], "https://github.com/Nanzz02/analog-paddock", "repo"),
    ("retail", "lego", "LEGO at Ambience Mall", "retail/lego-ambience-mall.md",
     "A 17-page in-store study of layout, visual merchandising and what to change.",
     ["#store-audit", "#vm"], "https://github.com/Nanzz02/lego-ambience-mall-case-study", "repo"),
    ("retail", "chocolate-sim", "Chocolate Vendor Sim", "retail/vendor-simulator.md",
     "Weight seven KPIs, then Monte Carlo five vendors to see who wins the category.",
     ["#category", "#monte-carlo"], "https://nanzz02.github.io/chocolate-vendor-selection-simulator/", "live"),
    ("retail", "kwit", "KWIT NRT Pocket", "retail/kwit-nrt-pocket.md",
     "Nicotine gum in a case you'd want on the table, with the full go-to-market.",
     ["#gtm", "#product"], "https://github.com/Nanzz02/kwit-nrt-pocket", "repo"),
    ("web", "claude-wrapped", "Claude Wrapped 2026", "web/claude-wrapped.md",
     "Drop in your Claude export and get a Wrapped-style story of your year. Runs in the browser.",
     ["#story", "#canvas"], "https://nanzz02.github.io/claude-wrapped/", "live"),
    ("web", "fog-mirror", "Fog Mirror", "web/fog-mirror.md",
     "Your webcam as a foggy bathroom mirror. Wipe it clear with your hand.",
     ["#webcam", "#creative-code"], "https://nanzz02.github.io/fog-mirror/", "live"),
    ("web", "teardowns", "Website Teardowns", "web/website-teardowns.md",
     "How Lando Norris, Stym Paul and Rishikesh Yawalkar's sites are built, element by element.",
     ["#research", "#motion"], "https://nanzz02.github.io/website-teardowns/", "live"),
    ("web", "modernist", "Modernist", "web/modernist-design-system.md",
     "A design system with foundations, components and page templates.",
     ["#design-system", "#ui"], "https://github.com/Nanzz02/modernist-design-system", "repo"),
    ("web", "dice", "Dice Roll Simulator", "web/dice-roll-simulator.md",
     "A 3D die in plain HTML, CSS and JS. Roll it.",
     ["#3d", "#css"], "https://nanzz02.github.io/dice-roll-simulator/", "live"),
    ("web", "shelf-life", "Shelf Life", "web/shelf-life.md",
     "My PGDM planner: a planogram timetable and priority-scored assignments.",
     ["#react", "#planner"], None, "private"),
]
GROUP = {"strategy": ("violet", "target", "Strategy & brand"),
         "retail": ("blue", "bag", "Retail & go-to-market"),
         "web": ("green", "code", "Built for the web")}


def about():
    w, h = 1280, 330
    lw = 776
    body = [callout(0, 0, lw, h, C["violet"], "note", "about.md", chevron=False)]
    props = [
        ("studying", "PGDM, Retail & Marketing"),
        ("focus", "brand strategy · retail spaces · go-to-market"),
        ("builds", "interactive case studies, sites and small tools"),
        ("likes", "F1 · Spotify Wrapped · well-made websites"),
        ("now", "Claude Wrapped 2026"),
    ]
    for i, (k, v) in enumerate(props):
        y = 92 + i * 36
        body += [f'<rect x="26" y="{y - 9}" width="6" height="6" rx="1" fill="{C["violet"]}" fill-opacity=".7"/>',
                 t(44, y, k, 15, MUTED, "m"), t(170, y, v, 17, TEXT)]
    body += [f'<rect x="26" y="{h - 66}" width="3" height="34" rx="1.5" fill="{C["amber"]}"/>',
             t(42, h - 43, "If it can be a slide, it can be something you click.", 17, "#D9CDEE", "s", 400,
               extra='font-style="italic"')]

    # graph view
    gx, gw = lw + 20, w - lw - 20
    cx, cy, R = gx + gw / 2, 48 + (h - 48) / 2 + 4, 118
    body.append(callout(gx, 0, gw, h, C["teal"], "graph", "graph view", chevron=False))
    rng = random.Random(3)
    ring = []
    for i in range(150):
        a = rng.uniform(0, math.tau)
        r = R * math.sqrt(rng.uniform(.82, 1))
        col = rng.choice(("#E9D96B", "#9BD97C", "#E9D96B", "#7FD3C9"))
        ring.append(f'<circle cx="{cx + r * math.cos(a):.1f}" cy="{cy + r * math.sin(a):.1f}" r="1.6" '
                    f'fill="{col}" fill-opacity=".75"/>')
    hubs = {"strategy": (-48, -30), "retail": (46, -40), "web": (8, 46)}
    edges, nodes = [], []
    for g, (hx, hy) in hubs.items():
        col = C[GROUP[g][0]]
        members = [p for p in PROJECTS if p[0] == g]
        for j, p in enumerate(members):
            a = math.tau * j / len(members) + rng.uniform(-.3, .3)
            d = rng.uniform(30, 52)
            px, py = cx + hx + d * math.cos(a), cy + hy + d * math.sin(a)
            edges.append(f'<line x1="{cx + hx}" y1="{cy + hy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{col}" '
                         f'stroke-opacity=".45"/>')
            nodes.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{col}"/>')
        nodes.append(f'<circle class="pulse" cx="{cx + hx}" cy="{cy + hy}" r="8" fill="{col}"/>')
        nodes.append(t(cx + hx, cy + hy - 14, g, 12, col, "m", anchor="middle"))
    for a, b in (("strategy", "retail"), ("retail", "web"), ("web", "strategy")):
        (ax, ay), (bx, by) = hubs[a], hubs[b]
        edges.append(f'<line x1="{cx + ax}" y1="{cy + ay}" x2="{cx + bx}" y2="{cy + by}" stroke="{MUTED}" '
                     f'stroke-opacity=".4" stroke-dasharray="3 4"/>')
    body += [f'<g class="spin" style="transform-origin:{cx:.0f}px {cy:.0f}px">{"".join(ring)}</g>',
             "".join(edges), "".join(nodes)]
    style = (".spin{animation:spin 80s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
             ".pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{opacity:.55}}")
    svg("about.svg", w, h, "About: PGDM in Retail and Marketing. Focus on brand strategy, retail spaces and "
        "go-to-market. Builds interactive case studies, sites and small tools. Likes F1, Spotify Wrapped "
        "and well-made websites. Now making Claude Wrapped 2026.", "".join(body), style)


# ---------------------------------------------------------------- skills

SKILLS = [
    ("violet", "target", "marketing & brand", [
        ("STP and positioning", "#core"), ("Go-to-market plans", ""), ("Brand audits", ""),
        ("Personas and consumer journeys", ""), ("Campaign storytelling", "")]),
    ("blue", "bag", "retail", [
        ("Visual merchandising", "#core"), ("Planograms", ""), ("Store audits", ""),
        ("Category and vendor selection", ""), ("Pop-up concepts", "")]),
    ("rose", "chart", "research & analytics", [
        ("KPI weighting and scoring", ""), ("Monte Carlo simulation", ""), ("Competitive teardowns", ""),
        ("Dashboards", ""), ("Excel", "")]),
]
STACK = [
    ("green", "code", "build", ["HTML", "CSS", "JavaScript", "React", "Vite", "Canvas", "SVG",
                                "Python", "Git", "GitHub Pages", "Claude Code"]),
    ("teal", "spark", "make", ["Interactive decks", "Motion", "3D in CSS", "Social content",
                               "Midjourney", "Kling", "Canva", "AI video"]),
]


def skills():
    w, gap = 1280, 20
    cw = (w - gap * 2) / 3
    h1, h2 = 268, 178
    body = []
    for i, (col, ic, title, items) in enumerate(SKILLS):
        x = i * (cw + gap)
        body.append(callout(x, 0, cw, h1, C[col], ic, title))
        for j, (label, tag) in enumerate(items):
            y = 84 + j * 38
            done = j < 3
            body.append(f'<rect x="{x + 22}" y="{y - 14}" width="16" height="16" rx="4" fill="'
                        f'{C[col] if done else "none"}" fill-opacity="{.9 if done else 1}" stroke="{C[col]}" '
                        f'stroke-width="1.5"/>')
            if done:
                body.append(f'<path d="M{x + 26} {y - 6}l3 3 5-6" fill="none" stroke="{PANEL}" '
                            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
            body.append(t(x + 50, y, label, 17))
            if tag:
                body.append(pill(x + cw - 20, y, tag, C[col], "end")[0])
    sw = (w - gap) / 2
    for i, (col, ic, title, chips) in enumerate(STACK):
        x, y0 = i * (sw + gap), h1 + gap
        body.append(callout(x, y0, sw, h2, C[col], ic, title))
        cx, cy = x + 22, y0 + 88
        for chip in chips:
            pw = len(chip) * 7.9 + 18
            if cx + pw > x + sw - 20:
                cx, cy = x + 22, cy + 38
            body.append(pill(cx, cy, chip, C[col])[0])
            cx += pw + 10
    h = h1 + gap + h2
    names = "; ".join(f"{t_}: " + ", ".join(i[0] for i in items) for _, _, t_, items in SKILLS)
    stack = "; ".join(f"{t_}: " + ", ".join(c) for _, _, t_, c in STACK)
    svg("skills.svg", w, h, f"Skills. {names}. {stack}.", "".join(body))


# ---------------------------------------------------------------- project cards

def wrap(text, n):
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > n and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line]


def card(p):
    group, slug, title, path, desc, tags, url, label = p
    col = C[GROUP[group][0]]
    w, h = 640, 250
    rng = random.Random(slug)
    body = [f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{PANEL}" '
            f'stroke="{col}" stroke-opacity=".5" stroke-width="1.5"/>',
            f'<path d="M1.5 44V12A10.5 10.5 0 0 1 12 1.5h{w - 24}A10.5 10.5 0 0 1 {w - 1.5} 12v32z" '
            f'fill="{col}" fill-opacity=".1"/>',
            f'<rect x="1.5" y="44" width="{w - 3}" height="1" fill="{col}" fill-opacity=".3"/>',
            icon("folder", 20, 13, col), t(48, 28, path, 14, col, "m")]
    lab = {"live": "open ↗", "repo": "repo ↗", "private": "private"}[label]
    body.append(t(w - 22, 28, lab, 14, col if label != "private" else MUTED, "m", 600, "end"))
    # dot matrix, like a tiny heatmap
    for r in range(4):
        for c in range(7):
            lvl = rng.choice((0, 0, 1, 2, 3, 4))
            op = (.08, .25, .45, .7, 1)[lvl]
            body.append(f'<rect x="{w - 150 + c * 18}" y="{66 + r * 18}" width="13" height="13" rx="3" '
                        f'fill="{col if lvl else "#2A2733"}" fill-opacity="{op if lvl else 1}"/>')
    body.append(t(24, 98, title, 29, TEXT, "s", 700, extra='letter-spacing="-.5"'))
    for i, line in enumerate(wrap(desc, 50)[:3]):
        body.append(t(24, 138 + i * 25, line, 16.5, MUTED))
    x = 24
    for tag in tags:
        s, pw = pill(x, 224, tag, col)
        body.append(s)
        x += pw + 8
    title_alt = f"{title}: {desc} {'Opens the live site.' if label == 'live' else 'Opens the repo.' if label == 'repo' else 'Private repo.'}"
    svg(f"p-{slug}.svg", w, h, title_alt, "".join(body))


# ---------------------------------------------------------------- footer status bar

def status():
    w, h = 1280, 40
    live = sum(p[7] == "live" for p in PROJECTS)
    body = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="{PANEL}" stroke="{LINE}"/>',
            f'<circle cx="22" cy="20" r="4" fill="{C["green"]}"/>',
            t(36, 25, "synced", 13, MUTED, "m"),
            t(w - 20, 25, f"{len(PROJECTS)} notes  ·  {live} published  ·  made with Claude Code  ·  "
              "the cat is always typing", 13, MUTED, "m", anchor="end")]
    svg("status.svg", w, h, f"{len(PROJECTS)} projects, {live} live sites.", "".join(body))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        if old.name != "activity.svg":
            old.unlink()
    banner()
    about()
    skills()
    for p in PROJECTS:
        card(p)
    status()
