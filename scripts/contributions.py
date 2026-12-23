"""Draw the profile's contribution graph from the one GitHub shows every visitor.

The squares, their shading levels and the total all come from GitHub's own public page.

    python scripts/contributions.py out/
"""
from __future__ import annotations

import datetime as dt
import re
import sys
import urllib.request
from pathlib import Path

from draw import THEMES, rule, svg, text

PROFILE = "SeerStaffing"
# GitHub's five levels, lightest to busiest.
GREENS = {
    "light": ["#ebedf0", "#8ae0a3", "#4ac26b", "#2da44e", "#116329"],
    "dark": ["#161b22", "#196c2e", "#238636", "#2ea043", "#56d364"],
}


def fetch() -> tuple[int, dict[dt.date, int]]:
    request = urllib.request.Request(f"https://github.com/users/{PROFILE}/contributions",
                                     headers={"User-Agent": "profile-contribution-graph"})
    page = urllib.request.urlopen(request, timeout=30).read().decode("utf-8")
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    days = re.findall(r'data-date="([\d-]+)"[^>]*?data-level="([0-4])"', page)
    if not total or len(days) < 350:
        raise RuntimeError("GitHub's contributions page changed; keeping the previous graph")
    return int(total.group(1).replace(",", "")), {dt.date.fromisoformat(d): int(level) for d, level in days}


def graph(total: int, days: dict[dt.date, int], theme: str) -> str:
    c, greens = THEMES[theme], GREENS[theme]
    last = max(days)
    # Weeks run Sunday to Saturday, as they do on GitHub.
    first = min(days) - dt.timedelta(days=(min(days).weekday() + 1) % 7)
    top, pitch, cell = 134, 15, 12
    parts = [
        text(0, 18, "GITHUB CONTRIBUTIONS", 13, "mono", c["steel"], spacing=1),
        text(800, 18, f"{last.day} {last:%b %Y}".upper(), 13, "mono", c["steel"], "end", spacing=1),
        rule(34.5, c["rule"]),
        text(0, 88, f"{total:,}", 46, "bold", c["ink"], spacing=-0.8),
        text(0, 112, "in the past year, nearly all in private repositories", 15, "sans", c["steel"]),
        text(684, 112, "Less", 13, "sans", c["steel"], "end"),
        text(766, 112, "More", 13, "sans", c["steel"]),
    ]
    parts += [f'<rect x="{690 + i * pitch}" y="102" width="{cell}" height="{cell}" rx="2.5" fill="{green}"/>'
              for i, green in enumerate(greens)]
    months: list[tuple[int, str]] = []
    for day, level in sorted(days.items()):
        week, row = divmod((day - first).days, 7)
        parts.append(f'<rect x="{week * pitch}" y="{top + row * pitch}" width="{cell}" height="{cell}" '
                     f'rx="2.5" fill="{greens[level]}"/>')
        if day.day == 1:
            months.append((week, f"{day:%b}"))
    parts += [text(week * pitch, top + 7 * pitch + 15, name, 13, "sans", c["steel"])
              for week, name in months if week <= 50]
    return svg(top + 7 * pitch + 24, f"{total:,} GitHub contributions in the past year, as of {last}", parts)


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    total, days = fetch()
    for theme in THEMES:
        (out / f"contributions-{theme}.svg").write_text(graph(total, days, theme), encoding="utf-8", newline="\n")
    print(f"{total:,} contributions through {max(days)}")


if __name__ == "__main__":
    main()
