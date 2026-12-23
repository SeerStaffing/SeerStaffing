"""Small drawing helpers: lettering from pre-drawn outlines, so the images load no font."""
from __future__ import annotations

import json
from pathlib import Path

THEMES = {
    "light": {"ink": "#1a1d21", "steel": "#5b6670", "rule": "#d8dbd6", "page": "#ffffff"},
    "dark": {"ink": "#e9e7e2", "steel": "#9aa4ad", "rule": "#30363d", "page": "#0d1117"},
}

GLYPHS = json.loads(Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))


def text(x: float, y: float, words: str, size: float, face: str, fill: str,
         anchor: str = "start", spacing: float = 0) -> str:
    font = GLYPHS[face]
    scale = size / font["em"]
    gap = spacing / scale
    pen, shapes = 0.0, []
    for char in words:
        advance, outline = font["chars"][char]
        if outline:
            shapes.append(f'<path transform="translate({pen:.0f} 0)" d="{outline}"/>')
        pen += advance + gap
    width = (pen - gap) * scale
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    return (f'<g fill="{fill}" transform="translate({x:.2f} {y:.2f}) '
            f'scale({scale:.5f} {-scale:.5f})">{"".join(shapes)}</g>')


def rule(y: float, color: str, width: int = 800) -> str:
    return f'<path d="M0 {y}H{width}" stroke="{color}" stroke-width="1"/>'


def svg(height: int, label: str, parts: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" width="800" height="{height}" '
            f'role="img" aria-label="{label}"><title>{label}</title>{"".join(parts)}</svg>\n')
