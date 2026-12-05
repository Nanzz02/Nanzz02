#!/usr/bin/env python3
"""Draws assets/activity.svg, a violet contribution heatmap, from the GitHub API.

Needs a token in GITHUB_TOKEN (the Actions token works). Standard library only.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import C, DIM, MUTED, OUT, TEXT, callout, svg, t  # noqa: E402

USER = "Nanzz02"
QUERY = """{user(login:"%s"){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount}}}}}}""" % USER
SHADES = ["#24212D", "#3E2C6B", "#5D3DAE", "#8B61F2", "#C9AEFF"]


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": QUERY}).encode(),
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level(n, top):
    if n == 0:
        return 0
    return min(4, 1 + int(3 * n / max(top, 1)))


def draw(cal):
    weeks = cal["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    top = max(counts) or 1
    streak = best = 0
    for n in counts:
        streak = streak + 1 if n else 0
        best = max(best, streak)
    active = sum(1 for n in counts if n)

    w, cell, gap = 1280, 16, 4
    gx = (w - len(weeks) * (cell + gap)) / 2 + 16
    gy = 112
    body = [callout(0, 0, w, 300, C["violet"], "chart", "activity.md", chevron=False)]
    stats = [(str(cal["totalContributions"]), "contributions"), (str(active), "active days"),
             (str(best), "longest streak")]
    x = w - 24
    for val, lab in reversed(stats):
        body.append(t(x, 31, lab, 13, MUTED, "m", anchor="end"))
        x -= len(lab) * 7.9 + 8
        body.append(t(x, 31, val, 16, TEXT, "m", 700, "end"))
        x -= len(val) * 9.6 + 28
    seen = None
    for i, wk in enumerate(weeks):
        x = gx + i * (cell + gap)
        first = dt.date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != seen and first.day <= 7:
            body.append(t(x, gy - 14, first.strftime("%b"), 12, DIM, "m"))
            seen = first.month
        for d in wk["contributionDays"]:
            wd = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday first
            lv = level(d["contributionCount"], top)
            body.append(f'<rect x="{x:.1f}" y="{gy + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="3" '
                        f'fill="{SHADES[lv]}"><title>{d["date"]}: {d["contributionCount"]}</title></rect>')
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body.append(t(gx - 10, gy + wd * (cell + gap) + 12, name, 12, DIM, "m", anchor="end"))
    lx = w - 24 - 5 * (cell + gap) - 40
    body.append(t(lx - 10, 280, "less", 12, DIM, "m", anchor="end"))
    for i, s in enumerate(SHADES):
        body.append(f'<rect x="{lx + i * (cell + gap)}" y="{268}" width="{cell}" height="{cell}" rx="3" fill="{s}"/>')
    body.append(t(lx + 5 * (cell + gap) + 4, 280, "more", 12, DIM, "m"))
    body.append(t(24, 280, f"updated {dt.date.today():%d %b %Y}", 12, DIM, "m"))
    svg("activity.svg", w, 300, f"{cal['totalContributions']} GitHub contributions in the last year, "
        f"{active} active days, longest streak {best} days.", "".join(body))


if __name__ == "__main__":
    draw(fetch())
