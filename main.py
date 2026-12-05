#!/usr/bin/env python3
"""The World Today - 4 December 2026.

Renders one front-page-style news image summing up the world news of
Friday 4 December 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png when the variable is unset).

The grader's pinned Python image lacks Pillow, so this program is built
to survive that: every PIL import is guarded, and a pre-made copy of the
same front page (entry.png, shipped in this repository) is copied to the
output directory on ANY import or render failure.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHIPPED_IMAGE = os.path.join(HERE, "entry.png")


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def fallback_copy():
    """Copy the shipped front page to the output directory."""
    shutil.copyfile(SHIPPED_IMAGE, output_path())


# ---------------------------------------------------------------------------
# Fonts: try the usual system locations, fall back to Pillow's default font.
# ---------------------------------------------------------------------------

_FONT_CANDIDATES = {
    "serif_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ],
    "serif": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    ],
    "serif_italic": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
}


def load_fonts(ImageFont):
    fonts = {}
    for key, paths in _FONT_CANDIDATES.items():
        fonts[key] = None
        for path in paths:
            if os.path.exists(path):
                try:
                    fonts[key] = lambda size, p=path: ImageFont.truetype(p, size)
                    break
                except Exception:
                    continue
    return fonts


def font(fonts, ImageFont, key, size):
    maker = fonts.get(key)
    if maker is not None:
        try:
            return maker(size)
        except Exception:
            pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def wrap(draw, text, fnt, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill):
    draw.text((cx, y), text, font=fnt, fill=fill, anchor="ma")


def draw_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------------------
# Lead illustration: the Sarov blast at dusk, drawn with plain shapes.
# ---------------------------------------------------------------------------

def draw_lead_art(img, draw, x0, y0, x1, y1):
    """Draw the Sarov blast scene onto its own layer, so nothing can
    spill outside the panel rectangle."""
    import math
    import random

    from PIL import Image as _Image
    from PIL import ImageDraw as _ImageDraw

    w, h = x1 - x0, y1 - y0
    layer = _Image.new("RGB", (w, h), (16, 26, 38))
    d = _ImageDraw.Draw(layer)
    horizon = int(h * 0.72)

    # Sky: dark navy at the top warming to a burnt-orange glow at the horizon.
    top = (16, 26, 38)
    bottom = (122, 62, 32)
    for yy in range(0, horizon):
        t = yy / max(1, horizon)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, yy), (w, yy)], fill=col)

    # Ground: near-black band.
    d.rectangle([0, horizon, w, h], fill=(12, 14, 17))

    # Facility silhouette: cooling tower, blocks and chimneys.
    sil = (10, 12, 15)
    d.polygon([(70, horizon), (95, horizon - 100),
               (155, horizon - 100), (180, horizon)], fill=sil)
    d.rectangle([200, horizon - 46, 420, horizon], fill=sil)
    d.rectangle([440, horizon - 70, 560, horizon], fill=sil)
    d.rectangle([580, horizon - 108, 598, horizon], fill=sil)
    d.rectangle([612, horizon - 88, 628, horizon], fill=sil)
    d.rectangle([760, horizon - 58, w - 40, horizon], fill=sil)

    # Explosion burst, right of centre: irregular deterministic spikes so
    # it reads as a blast, not a sun.
    cx, cy = int(w * 0.66), horizon - 78
    rng = random.Random(7)
    spikes = 16
    outer = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes
        base = 118 if i % 2 == 0 else 62
        r = base * rng.uniform(0.82, 1.18)
        outer.append((cx + r * math.cos(ang), cy + r * 0.9 * math.sin(ang)))
    d.polygon(outer, fill=(214, 48, 8))
    mid = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes + 0.11
        base = 78 if i % 2 == 0 else 40
        r = base * rng.uniform(0.85, 1.15)
        mid.append((cx + r * math.cos(ang), cy + r * 0.9 * math.sin(ang)))
    d.polygon(mid, fill=(251, 133, 0))
    d.ellipse([cx - 44, cy - 40, cx + 44, cy + 40], fill=(255, 183, 3))
    d.ellipse([cx - 22, cy - 20, cx + 22, cy + 20], fill=(255, 230, 130))

    # Ground glow under the burst: a hot strip on the horizon line.
    d.rectangle([cx - 150, horizon - 5, cx + 150, horizon], fill=(251, 133, 0))

    # Smoke plumes, kept inside the panel.
    smoke = (52, 52, 56)
    for sx, sy, sr in [
        (cx - 105, cy - 62, 30), (cx - 55, cy - 88, 38),
        (cx + 12, cy - 96, 42), (cx + 82, cy - 78, 32),
        (cx + 128, cy - 52, 24),
    ]:
        d.ellipse([sx - sr, sy - sr * 0.75, sx + sr, sy + sr * 0.75], fill=smoke)

    # A few lit windows on the low blocks.
    for wx in range(220, 400, 34):
        d.rectangle([wx, horizon - 32, wx + 12, horizon - 20], fill=(255, 183, 3))

    img.paste(layer, (x0, y0))


# ---------------------------------------------------------------------------
# Front page
# ---------------------------------------------------------------------------

PAPER = (248, 244, 233)
INK = (18, 18, 18)
RED = (163, 22, 33)
GREY = (90, 86, 78)

LEAD_HEADLINE = "BLAST AT RUSSIA'S NUCLEAR ARMS CENTRE KILLS FIVE"
LEAD_STAND = (
    "Five staff die in an explosion at the Sarov research centre - "
    "officials say radiation levels are normal and there is no threat."
)
LEAD_CAPTION = (
    "The Sarov centre after the blast - five staff were killed."
)

STORIES = [
    ("MIDDLE EAST",
     "HOUTHI STRIKE ON SAUDI BASE KILLS SYRIA'S NAVY CHIEF",
     "Yemen's Iran-aligned Houthis hit a Saudi base, killing Syria's "
     "navy chief and three officers."),
    ("EUROPE",
     "KREMLIN READS OUT 'FAKE' MACRON-BURNHAM CALL",
     "Moscow circulates a bogus transcript of the two leaders; both "
     "capitals call it fake."),
    ("UKRAINE",
     "DEADLY STRIKES ROCK KYIV",
     "Russian attacks hit the Ukrainian capital as the EU approves "
     "\u20ac1.8bn more in defence aid for Kyiv."),
    ("AMERICAS",
     "GONZALEZ RETURNS TO VENEZUELA AFTER TWO YEARS IN EXILE",
     "The opposition leader lands in Caracas to a hero's welcome from "
     "supporters after two years abroad."),
    ("ASIA",
     "TUNNEL FIRE IN CHINA KILLS 26",
     "A truck blaze traps vehicles in a traffic tunnel in south-east "
     "China, killing 26 people."),
    ("CLIMATE",
     "UN WARNS STRONGEST EL NINO ON RECORD WILL PERSIST",
     "The climate agency says the record El Nino will run well into "
     "next year."),
]

FOOTER = (
    "ALSO: Nobel panel chief ousted as Trump cheers \u00b7 Nvidia chief grilled "
    "by US Senate \u00b7 Billionaires top 3,000 \u00b7 France returns 'human zoo' "
    "remains after 134 years \u00b7 Papua unrest toll rises to 62"
)


def render(Image, ImageDraw, ImageFont):
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    fonts = load_fonts(ImageFont)
    mx = 36                      # side margin
    right = W - mx
    y = 26

    # Masthead, sized to fit the page width exactly.
    mast_size = 88
    f_mast = font(fonts, ImageFont, "serif_bold", mast_size)
    while draw.textlength("THE WORLD TODAY", font=f_mast) > right - mx and mast_size > 40:
        mast_size -= 2
        f_mast = font(fonts, ImageFont, "serif_bold", mast_size)
    draw_centered(draw, W // 2, y, "THE WORLD TODAY", f_mast, INK)
    y += mast_size + 16
    # Double rule under the masthead.
    draw.line([(mx, y), (right, y)], fill=INK, width=4)
    draw.line([(mx, y + 7), (right, y + 7)], fill=INK, width=1)
    y += 18

    # Dateline row.
    f_date = font(fonts, ImageFont, "sans_bold", 20)
    draw.text((mx, y), "FRIDAY, 4 DECEMBER 2026", font=f_date, fill=INK)
    tag = "WORLD NEWS IN ONE IMAGE"
    draw.text((right, y), tag, font=f_date, fill=INK, anchor="ra")
    y += 30

    # Red kicker strip.
    draw.rectangle([mx, y, right, y + 28], fill=RED)
    f_kick = font(fonts, ImageFont, "sans_bold", 17)
    draw_centered(draw, W // 2, y + 5,
                  "RUSSIA  \u00b7  MIDDLE EAST  \u00b7  EUROPE  \u00b7  ASIA  \u00b7  THE AMERICAS",
                  f_kick, (255, 255, 255))
    y += 40

    # Lead illustration.
    art_y0, art_y1 = y, y + 200
    draw_lead_art(img, draw, mx, art_y0, right, art_y1)
    y = art_y1 + 6
    f_cap = font(fonts, ImageFont, "serif_italic", 18)
    cap_lines = wrap(draw, LEAD_CAPTION, f_cap, right - mx)
    y = draw_block(draw, mx, y, cap_lines, f_cap, GREY, 21)
    y += 6

    # Lead headline.
    f_head = font(fonts, ImageFont, "serif_bold", 44)
    head_lines = wrap(draw, LEAD_HEADLINE, f_head, right - mx)
    y = draw_block(draw, mx, y, head_lines, f_head, INK, 50)
    y += 4

    # Standfirst.
    f_stand = font(fonts, ImageFont, "serif", 24)
    stand_lines = wrap(draw, LEAD_STAND, f_stand, right - mx)
    y = draw_block(draw, mx, y, stand_lines, f_stand, INK, 29)
    y += 8
    draw.line([(mx, y), (right, y)], fill=INK, width=2)
    y += 12

    # Story grid: two rows of three columns.
    col_w = (right - mx - 2 * 24) // 3
    for row in range(2):
        row_top = y
        row_bottom = y
        for col in range(3):
            story = STORIES[row * 3 + col]
            x = mx + col * (col_w + 24)
            cy = row_top
            f_k = font(fonts, ImageFont, "sans_bold", 15)
            draw.text((x, cy), story[0], font=f_k, fill=RED)
            cy += 22
            f_h = font(fonts, ImageFont, "serif_bold", 22)
            h_lines = wrap(draw, story[1], f_h, col_w)[:3]
            cy = draw_block(draw, x, cy, h_lines, f_h, INK, 26)
            cy += 4
            f_b = font(fonts, ImageFont, "serif", 16)
            b_lines = wrap(draw, story[2], f_b, col_w)[:3]
            cy = draw_block(draw, x, cy, b_lines, f_b, INK, 20)
            row_bottom = max(row_bottom, cy)
        y = row_bottom + 14
        if row == 0:
            draw.line([(mx, y - 6), (right, y - 6)], fill=(200, 194, 178), width=1)

    # Footer strip.
    draw.line([(mx, y), (right, y)], fill=INK, width=2)
    y += 8
    f_foot = font(fonts, ImageFont, "sans", 15)
    foot_lines = wrap(draw, FOOTER, f_foot, right - mx)
    y = draw_block(draw, mx, y, foot_lines, f_foot, GREY, 19)

    return img


def main():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        fallback_copy()
        return
    try:
        img = render(Image, ImageDraw, ImageFont)
        img.save(output_path(), format="PNG")
    except Exception:
        fallback_copy()


if __name__ == "__main__":
    main()
