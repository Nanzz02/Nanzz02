#!/usr/bin/env python3
"""Generates the profile's shelf-label SVGs into ../assets.

Type is outlined to paths because SVGs in a README load as <img>: web fonts are
blocked and system fonts differ per viewer. Fonts (Archivo, JetBrains Mono, both
OFL) are not kept in the repo.

Usage: build.py <fonts-dir>   # holds display, tagline, text and mono .ttf
Needs: fonttools, uharfbuzz, python-barcode
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import barcode
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONTS = Path(sys.argv[1])

INK = "#15120E"
LIGHT = "#F5F3FF"
GRAD = ('<defs><linearGradient id="g" x1="0" y1="0" x2="{x2}" y2="{y2}">'
        '<stop offset="0" stop-color="#7B2FF7"/><stop offset=".55" stop-color="#2D4BE0"/>'
        '<stop offset="1" stop-color="#07070D"/></linearGradient></defs>')
PAPER = "#F7F2E7"
MUTED = "#5C5546"
LASER = "#FF4FD8"


class Face:
    def __init__(self, name):
        path = FONTS / f"{name}.ttf"
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.cap = self.tt["OS/2"].sCapHeight / self.upm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": False})
        for info in buf.glyph_infos:
            if info.codepoint == 0:
                raise ValueError(f"missing glyph in {text!r}")
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text, size, track=0):
        run = self.shape(text)
        advance = sum(pos.x_advance for _, pos in run)
        return advance * size / self.upm + track * (len(run) - 1)

    def fit(self, text, size, max_width, track=0):
        return min(size, size * max_width / self.width(text, size, track))

    def path(self, text, x, y, size, fill=INK, anchor="start", track=0):
        if anchor == "end":
            x -= self.width(text, size, track)
        scale = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        cursor = x
        for info, pos in self.shape(text):
            origin = (scale, 0, 0, -scale, cursor + pos.x_offset * scale, y)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, origin))
            cursor += pos.x_advance * scale + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


display = Face("display")
tagline = Face("tagline")
text_face = Face("text")
mono = Face("mono")


def wrap(face, text, size, max_width, max_lines):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if face.width(trial, size) <= max_width:
            line = trial
        else:
            lines.append(line)
            line = word
    lines.append(line)
    if len(lines) > max_lines:
        raise ValueError(f"copy runs past {max_lines} lines: {text!r}")
    return lines


def bars(data, x, y, width, height, fill=INK):
    modules = barcode.get("code128", data).build()[0]
    unit = width / len(modules)
    rects, i = [], 0
    while i < len(modules):
        j = i
        while j < len(modules) and modules[j] == modules[i]:
            j += 1
        if modules[i] == "1":
            rects.append(f'<rect x="{x + i * unit:.2f}" y="{y}" width="{(j - i) * unit:.2f}" height="{height}"/>')
        i = j
    return f'<g fill="{fill}">{"".join(rects)}</g>'


def svg(width, height, title, body, style=""):
    style_tag = f"<style>{style}</style>" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{style_tag}{body}</svg>\n"
    )


def hero():
    w, h, pad = 1280, 424, 44
    inner = w - pad * 2
    size = display.fit("NANDINI GUPTA", 260, inner)
    baseline = 112 + display.cap * size
    rule = baseline + 26

    sentences = ["Retail and marketing student.", "I turn case studies into things you can click."]
    tag_size = min(tagline.fit(s, 40, 740) for s in sentences)
    bar_x, bar_w, bar_y, bar_h = 836, 400, rule + 26, 72

    parts = [
        GRAD.format(x2=1, y2=1),
        f'<rect width="{w}" height="{h}" rx="16" fill="url(#g)"/>',
        mono.path("RETAIL MANAGEMENT + MARKETING", pad, 62, 20, fill=LIGHT, track=1.5),
        f'<rect x="{pad}" y="82" width="{inner}" height="6" fill="{LIGHT}"/>',
        display.path("NANDINI GUPTA", pad, baseline, size, fill=LIGHT),
        f'<rect x="{pad}" y="{rule:.1f}" width="{inner}" height="2" fill="{LIGHT}"/>',
        tagline.path(sentences[0], pad, rule + 58, tag_size, fill=LIGHT),
        tagline.path(sentences[1], pad, rule + 58 + tag_size * 1.22, tag_size, fill=LIGHT),
        bars("NANZZ02", bar_x, bar_y, bar_w, bar_h, fill=LIGHT),
        mono.path("SKU NANZZ02", bar_x, bar_y + bar_h + 24, 16, fill=LIGHT, track=1.5),
        (
            f'<g class="laser"><rect x="{bar_x - 7}" y="{bar_y - 8}" width="14" height="{bar_h + 16}" '
            f'fill="{LASER}" opacity=".22"/><rect x="{bar_x - 1.5}" y="{bar_y - 8}" width="3" '
            f'height="{bar_h + 16}" fill="{LASER}"/></g>'
        ),
    ]
    style = (
        ".laser{animation:scan 7s ease-in-out infinite;opacity:0}"
        f"@keyframes scan{{0%,52%{{transform:translateX(0);opacity:0}}"
        f"58%{{opacity:1}}82%{{transform:translateX({bar_w}px);opacity:1}}"
        f"88%,100%{{transform:translateX({bar_w}px);opacity:0}}}}"
        "@media (prefers-reduced-motion:reduce){.laser{animation:none}}"
    )
    title = "Nandini Gupta. Retail and marketing student. I turn case studies into things you can click."
    (OUT / "hero.svg").write_text(svg(w, h, title, "".join(parts), style))


def card(slug, kind, cta, name, copy, sku, metric, unit):
    w, h, m, left, right = 640, 320, 10, 38, 602
    inner = right - left
    lines = wrap(text_face, copy, 22, inner, 2)
    metric_size = display.fit(metric, 92, 280)

    parts = [
        f'<rect x="{m}" y="{m}" width="{w - m * 2}" height="{h - m * 2}" rx="12" fill="{PAPER}"/>',
        GRAD.format(x2=1, y2=0),
        f'<path fill="url(#g)" d="M{m} 56V22a12 12 0 0 1 12-12h{w - m * 2 - 24}a12 12 0 0 1 12 12v34z"/>',
        mono.path(kind, left, 39, 16, fill=LIGHT, track=1.2),
        mono.path(cta, right, 39, 16, fill=LIGHT, anchor="end", track=1.2),
        display.path(name, left, 118, display.fit(name, 66, inner)),
    ]
    for i, line in enumerate(lines):
        parts.append(text_face.path(line, left, 152 + i * 29, 22, fill=MUTED))
    parts += [
        f'<rect x="{left}" y="200" width="{inner}" height="1.5" fill="{INK}"/>',
        bars(sku, left, 218, 220, 54),
        mono.path(sku, left, 294, 14, track=1.2),
        mono.path(unit, right, 220, 14, anchor="end", track=1.2),
        display.path(metric, right, 294, metric_size, anchor="end"),
    ]
    title = f"{name}: {copy} {metric} {unit.lower()}. {cta.replace(' →', '').capitalize()}."
    (OUT / f"{slug}.svg").write_text(svg(w, h, title, "".join(parts)))


CARDS = [
    ("shelf-life", "PLANNER", "VIEW REPO →", "SHELF LIFE",
     "My PGDM planner, with a planogram timetable and priority-scored assignments.",
     "SHELF-LIFE", "113", "CREDITS MAPPED"),
    ("chocolate-sim", "SIMULATOR", "RUN IT →", "CHOCOLATE VENDOR SIMULATOR",
     "Weight seven KPIs, then Monte Carlo five vendors to see who wins the category.",
     "CHOCO-SIM", "3,000", "DRAWS, MAX"),
    ("spotify-stp", "INTERACTIVE TALK", "OPEN LAB →", "SPOTIFY STP LAB",
     "The room plays CMO and runs Spotify's segmentation, targeting and positioning.",
     "STP-LAB", "6", "INTERACTIVE CARDS"),
    ("analog-paddock", "RETAIL CONCEPT", "VIEW REPO →", "ANALOG PADDOCK",
     "A paddock-culture pop-up store, from brand direction to an iOS prototype.",
     "PADDOCK", "F1", "POP-UP CONCEPT"),
    ("kwit", "PRODUCT PITCH", "VIEW REPO →", "KWIT NRT POCKET",
     "Nicotine gum in a case you'd want on the table, with the full go-to-market.",
     "KWIT", "₹249", "REFILLS PER MONTH"),
    ("lego-audit", "STORE AUDIT", "VIEW REPO →", "LEGO AT AMBIENCE MALL",
     "An in-store look at layout, visual merchandising and what to change.",
     "LEGO-17", "17", "PAGE CASE STUDY"),
]

OUT.mkdir(exist_ok=True)
hero()
for spec in CARDS:
    card(*spec)
