#!/usr/bin/env python3
"""Render the Crate app icon set and docs/icon.png.

Usage:
  python3 scripts/make-app-icon.py [AppIcon.appiconset directory]

Requires Pillow (pip install pillow).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "Crate" / "Assets.xcassets" / "AppIcon.appiconset"
DOCS_ICON = REPO_ROOT / "docs" / "icon.png"
SCALE = 4  # supersample for smooth curves


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(lerp(a, b, t)) for a, b in zip(c1, c2))


def gradient(size: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    image = Image.new("RGB", (size, size))
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            t = (x * 0.35 + y * 0.65) / max(1, size - 1)
            pixels[x, y] = mix(top, bottom, t)
    return image


def draw_icon(size: int, top: tuple[int, int, int], bottom: tuple[int, int, int],
              crate: tuple[int, int, int], note: tuple[int, int, int], tinted: bool = False) -> Image.Image:
    S = size * SCALE
    if tinted:
        background = Image.new("RGB", (S, S), (28, 28, 30))
    else:
        background = gradient(S, top, bottom)
    draw = ImageDraw.Draw(background)

    # Subtle glow behind the crate.
    if not tinted:
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        r = int(S * 0.34)
        cx, cy = int(S * 0.5), int(S * 0.46)
        gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 214, 150, 40))
        background = Image.alpha_composite(background.convert("RGBA"), glow).convert("RGB")
        draw = ImageDraw.Draw(background)

    # Crate body: rounded rectangle with slats and a lid.
    bw, bh = int(S * 0.56), int(S * 0.48)
    bx = (S - bw) // 2
    by = int(S * 0.27)
    radius = int(S * 0.055)
    draw.rounded_rectangle((bx, by, bx + bw, by + bh), radius=radius, fill=crate)
    # Lid band.
    lid_h = int(bh * 0.2)
    draw.rounded_rectangle((bx, by, bx + bw, by + lid_h), radius=radius, fill=mix(crate, (0, 0, 0), 0.18))
    # Slats.
    slat = int(S * 0.022)
    for i in range(1, 4):
        y = by + lid_h + int((bh - lid_h) * (i / 4.4))
        draw.rounded_rectangle((bx + int(bw * 0.09), y, bx + bw - int(bw * 0.09), y + slat),
                               radius=slat // 2, fill=mix(crate, (0, 0, 0), 0.28))
    # Corner rivets on the lid.
    rivet = int(S * 0.014)
    for gx in (bx + int(bw * 0.12), bx + bw - int(bw * 0.12)):
        gy = by + lid_h // 2
        draw.ellipse((gx - rivet, gy - rivet, gx + rivet, gy + rivet), fill=mix(crate, (255, 255, 255), 0.35))

    # Music note centered on the crate.
    nx = S // 2 - int(S * 0.015)
    ny = int(S * 0.41)
    stem_w = int(S * 0.026)
    stem_h = int(S * 0.20)
    draw.rounded_rectangle((nx, ny, nx + stem_w, ny + stem_h), radius=stem_w // 2, fill=note)
    # Flag.
    flag = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(flag)
    fd.polygon([
        (nx + stem_w, ny),
        (nx + stem_w + int(S * 0.10), ny + int(S * 0.035)),
        (nx + stem_w + int(S * 0.09), ny + int(S * 0.085)),
        (nx + stem_w, ny + int(S * 0.055)),
    ], fill=note + (255,))
    background = Image.alpha_composite(background.convert("RGBA"), flag).convert("RGB")
    draw = ImageDraw.Draw(background)
    # Note heads.
    for offset, yoff in ((0, stem_h), (int(S * 0.105), stem_h - int(S * 0.05))):
        hx = nx + offset - int(S * 0.035)
        hy = ny + yoff
        rx, ry = int(S * 0.058), int(S * 0.043)
        draw.ellipse((hx - rx, hy - ry + int(S * 0.018), hx + rx, hy + ry + int(S * 0.018)), fill=note)
        # second stem for the paired note
        if offset:
            draw.rounded_rectangle((hx + rx - stem_w, hy - stem_h + int(S * 0.05), hx + rx, hy + int(S * 0.02)),
                                   radius=stem_w // 2, fill=note)

    return background.resize((size, size), Image.LANCZOS)


def main() -> int:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    output.mkdir(parents=True, exist_ok=True)
    DOCS_ICON.parent.mkdir(parents=True, exist_ok=True)

    standard = draw_icon(
        1024,
        top=(255, 170, 92), bottom=(214, 88, 35),
        crate=(255, 246, 230), note=(40, 26, 20),
    )
    dark = draw_icon(
        1024,
        top=(62, 42, 42), bottom=(24, 17, 22),
        crate=(255, 214, 170), note=(28, 18, 16),
    )
    tinted = draw_icon(
        1024,
        top=(28, 28, 30), bottom=(28, 28, 30),
        crate=(235, 235, 235), note=(28, 28, 30), tinted=True,
    )
    standard.save(output / "AppIcon-1024.png")
    dark.save(output / "AppIcon-1024-dark.png")
    tinted.save(output / "AppIcon-1024-tinted.png")
    standard.resize((512, 512), Image.LANCZOS).save(DOCS_ICON)
    print(f"==> wrote app icons to {output} and {DOCS_ICON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
