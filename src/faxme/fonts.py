"""Chargement de police, avec repli si DejaVu n'est pas installé."""

from __future__ import annotations

from pathlib import Path

from PIL import ImageFont

_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans{bold}.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans{bold2}.ttf",
    "/Library/Fonts/Arial{bold3}.ttf",
    "C:/Windows/Fonts/arial{bold5}.ttf",
)


_SERIF = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif{bold}.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif{bold2}.ttf",
    "/Library/Fonts/Georgia{bold3}.ttf",
    "C:/Windows/Fonts/georgia{bold4}.ttf",
)


def load_font(size: int, bold: bool = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    for pattern in (*_SERIF, *_CANDIDATES) if serif else _CANDIDATES:
        path = pattern.format(
            bold="-Bold" if bold else "",
            bold2="-Bold" if bold else "-Regular",
            bold3=" Bold" if bold else "",
            bold4="b" if bold else "",
            bold5="bd" if bold else "",
        )
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)
