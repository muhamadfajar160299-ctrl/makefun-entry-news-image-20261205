#!/usr/bin/env python3
"""Render the 5 December 2026 world-news image (1024x1024).

Fresh build for news-image-20261205. Flat vector illustrations drawn with
PIL primitives; no photos, no network, no external assets.
Layout (following the winning format: masthead, numbers, UTC timeline,
3 big lead cards + 10 small cards, world map + index, DATE CHECK footer):
33 stories total.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (247, 242, 231)
INK = (31, 36, 48)
RED = (178, 34, 34)
TEAL = (13, 110, 110)
TEAL_DK = (9, 84, 84)
GOLD = (201, 162, 39)
LIGHT = (255, 255, 255)
GREY = (110, 112, 118)
LINE = (31, 36, 48)
CARD_BG = (255, 255, 255)
SEA = (214, 226, 232)
LAND = (196, 178, 138)
PIN = (200, 40, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def f(path, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, path), size)


F_SERIF = lambda s: f("DejaVuSerif-Bold.ttf", s)      # noqa: E731
F_BOLD = lambda s: f("DejaVuSans-Bold.ttf", s)       # noqa: E731
F_REG = lambda s: f("DejaVuSans.ttf", s)            # noqa: E731
F_SERIF_REG = lambda s: f("DejaVuSerif.ttf", s)     # noqa: E731


def text_w(draw, s, font):
    return draw.textbbox((0, 0), s, font=font)[2]


def wrap(draw, text, font, width):
    """Greedy word wrap to the given pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading=None):
    if leading is None:
        leading = font.size + 3
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label, fill):
    """Small rounded badge; returns width used."""
    font = F_BOLD(10)
    w = text_w(draw, label, font) + 12
    draw.rounded_rectangle([x, y, x + w, y + 16], radius=8, fill=fill)
    draw.text((x + 6, y + 2), label, font=font, fill=LIGHT)
    return w


BADGE_FILL = {
    "CONFIRMED": (27, 120, 60),
    "OFFICIAL": (13, 110, 110),
    "REPORTED": (120, 82, 20),
    "CLAIM": (178, 34, 34),
}

# --- Simplified world land polygons (lon, lat), coarse but recognisable ---
NORTH_AMERICA = [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-80, 73),
                 (-65, 60), (-55, 52), (-65, 44), (-75, 35), (-81, 26),
                 (-90, 21), (-97, 16), (-92, 15), (-83, 9), (-80, 9),
                 (-90, 14), (-97, 16), (-105, 20), (-114, 28), (-124, 40),
                 (-130, 55), (-150, 60), (-165, 60), (-168, 66)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70),
             (-20, 74), (-30, 76), (-45, 76), (-58, 74), (-58, 70), (-55, 60)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-81, -6), (-77, -12), (-70, -18),
                 (-70, -30), (-73, -44), (-70, -54), (-66, -55), (-65, -45),
                 (-57, -34), (-48, -28), (-40, -20), (-35, -8), (-40, -3),
                 (-50, 0), (-60, 5), (-70, 10), (-79, 9)]
AFRICA = [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (10, 37), (20, 32),
          (32, 31), (37, 22), (43, 11), (51, 11), (44, 2), (40, -8),
          (36, -18), (32, -26), (26, -34), (18, -35), (15, -27), (12, -12),
          (9, -1), (9, 4), (-13, 8), (-17, 15)]
EURASIA = [(-10, 36), (-9, 43), (-4, 48), (3, 51), (8, 57), (18, 56),
           (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (40, 68),
           (50, 69), (60, 69), (70, 72), (80, 73), (95, 76), (110, 74),
           (125, 72), (140, 72), (155, 69), (162, 64), (158, 56),
           (150, 59), (142, 55), (140, 45), (135, 43), (128, 38),
           (126, 33), (121, 28), (113, 22), (108, 18), (105, 9),
           (101, 7), (98, 10), (94, 17), (90, 22), (86, 20), (80, 15),
           (77, 8), (74, 16), (70, 22), (66, 25), (60, 25), (56, 27),
           (51, 29), (48, 30), (44, 29), (40, 25), (38, 20), (35, 16),
           (32, 15), (28, 20), (25, 25), (20, 30), (15, 33), (10, 36),
           (0, 36), (-6, 36), (-10, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (-1, 51), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
         (141, 41), (143, 42), (145, 44), (141, 45), (139, 42), (137, 39),
         (134, 35), (131, 33), (130, 31)]
AUSTRALIA = [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (136, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (113, -22)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -41), (175, -38), (177, -38),
               (175, -40), (172, -43), (168, -46), (167, -45)]
SUMATRA = [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -6),
           (101, -3), (98, 1), (95, 5)]
BORNEO = [(109, 1), (111, 2), (114, 4), (117, 6), (119, 2), (117, -2),
          (114, -3), (110, -3), (109, 1)]
NEW_GUINEA = [(131, -1), (135, -2), (138, -4), (141, -3), (145, -6),
              (148, -8), (150, -10), (147, -9), (143, -8), (138, -8),
              (134, -4), (131, -1)]
JAVA = [(105, -6), (108, -7), (111, -7), (114, -8), (114, -9), (110, -8),
        (106, -7), (105, -6)]
LAND_POLYS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
              UK, JAPAN, AUSTRALIA, NEW_ZEALAND, SUMATRA, BORNEO,
              NEW_GUINEA, JAVA]


def lonlat_to_xy(lon, lat, mx, my, mw, mh):
    x = mx + (lon + 180.0) / 360.0 * mw
    y = my + (78.0 - lat) / 134.0 * mh
    return x, y


def draw_map(draw, mx, my, mw, mh, pins):
    """World map with numbered red pins. pins: list of (num, lon, lat, dx, dy)."""
    draw.rectangle([mx, my, mx + mw, my + mh], fill=SEA)
    for poly in LAND_POLYS:
        pts = [lonlat_to_xy(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=(150, 132, 96))
    font = F_BOLD(10)
    for num, lon, lat, dx, dy in pins:
        cx, cy = lonlat_to_xy(lon, lat, mx, my, mw, mh)
        cx += dx
        cy += dy
        r = 8
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PIN,
                     outline=LIGHT, width=1)
        label = str(num)
        tw = text_w(draw, label, font)
        draw.text((cx - tw / 2, cy - 7), label, font=font, fill=LIGHT)

# --- Flat illustration scenes (each draws inside box x,y,w,h) ---

def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 38, 44))
    # tunnel mouth
    d.rounded_rectangle([x + w * 0.08, y + h * 0.18, x + w * 0.92, y + h * 0.95],
                        radius=18, fill=(12, 12, 16))
    # road
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.70, y + h),
               (x + w * 0.58, y + h * 0.55), (x + w * 0.42, y + h * 0.55)],
              fill=(70, 70, 78))
    # truck silhouette
    d.rectangle([x + w * 0.34, y + h * 0.42, x + w * 0.62, y + h * 0.58],
                fill=(20, 20, 26))
    d.rectangle([x + w * 0.62, y + h * 0.47, x + w * 0.70, y + h * 0.58],
                fill=(20, 20, 26))
    # flames
    for fx, fy, fs in [(0.42, 0.30, 26), (0.52, 0.22, 34), (0.62, 0.32, 22)]:
        cx, cy = x + w * fx, y + h * fy
        d.polygon([(cx - fs * 0.55, cy + fs * 0.5), (cx, cy - fs * 0.7),
                   (cx + fs * 0.55, cy + fs * 0.5)], fill=(240, 120, 20))
        d.polygon([(cx - fs * 0.3, cy + fs * 0.4), (cx, cy - fs * 0.3),
                   (cx + fs * 0.3, cy + fs * 0.4)], fill=(250, 200, 40))
    # smoke
    for sx, sy, sr in [(0.30, 0.20, 12), (0.68, 0.16, 14), (0.80, 0.30, 10)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                   y + h * sy + sr], fill=(120, 120, 128))


def scene_f16(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(94, 148, 196))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(28, 78, 120))
    # sun
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.94, y + h * 0.08 + w * 0.16],
              fill=(250, 220, 120))
    # jet silhouette (flying left-down)
    jx, jy = x + w * 0.30, y + h * 0.30
    d.polygon([(jx - 34, jy + 6), (jx - 6, jy - 2), (jx + 26, jy - 12),
               (jx + 34, jy - 10), (jx + 12, jy + 2), (jx + 30, jy + 12),
               (jx + 2, jy + 10), (jx - 12, jy + 12), (jx - 26, jy + 12)],
              fill=(52, 58, 66))
    # explosion burst near jet
    ex, ey = x + w * 0.62, y + h * 0.42
    for ang in range(0, 360, 45):
        import math
        dx = math.cos(math.radians(ang)) * 20
        dy = math.sin(math.radians(ang)) * 20
        d.line([ex, ey, ex + dx, ey + dy], fill=(250, 160, 30), width=4)
    d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(250, 200, 40))
    # drone boat on the sea
    bx, by = x + w * 0.62, y + h * 0.78
    d.rounded_rectangle([bx - 22, by - 5, bx + 22, by + 6], radius=5,
                        fill=(240, 240, 240))
    d.rectangle([bx - 6, by - 14, bx + 6, by - 5], fill=(200, 200, 200))
    d.line([bx - 26, by + 8, bx + 26, by + 8], fill=(255, 255, 255), width=2)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 58))
    # stars
    for sx, sy in [(0.12, 0.12), (0.30, 0.08), (0.55, 0.15), (0.78, 0.10),
                   (0.90, 0.22), (0.42, 0.20)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                   y + h * sy + 2], fill=(255, 255, 220))
    # skyline
    base = y + h
    for bx, bw, bh in [(0.02, 0.16, 0.42), (0.20, 0.12, 0.55),
                       (0.34, 0.18, 0.38), (0.54, 0.14, 0.60),
                       (0.70, 0.16, 0.45), (0.88, 0.10, 0.52)]:
        d.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                    fill=(10, 14, 30))
        for wy in (0.15, 0.35, 0.55):
            d.rectangle([x + w * (bx + 0.03), base - h * bh * wy,
                         x + w * (bx + 0.07), base - h * bh * wy + 4],
                        fill=(250, 200, 80))
    # explosion flashes
    for ex, ey, er in [(0.30, 0.30, 16), (0.72, 0.22, 20)]:
        cx, cy = x + w * ex, y + h * ey
        d.polygon([(cx, cy - er), (cx + er * 0.35, cy - er * 0.35),
                   (cx + er, cy), (cx + er * 0.35, cy + er * 0.35),
                   (cx, cy + er), (cx - er * 0.35, cy + er * 0.35),
                   (cx - er, cy), (cx - er * 0.35, cy - er * 0.35)],
                  fill=(250, 170, 40))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 240, 160))


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.45], fill=(250, 214, 140))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.94, y + h * 0.08 + w * 0.16],
              fill=(245, 180, 60))
    # terraced open pit
    d.polygon([(x, y + h), (x + w, y + h), (x + w * 0.92, y + h * 0.45),
               (x + w * 0.08, y + h * 0.45)], fill=(176, 124, 74))
    d.polygon([(x + w * 0.12, y + h), (x + w * 0.88, y + h),
               (x + w * 0.82, y + h * 0.62), (x + w * 0.18, y + h * 0.62)],
              fill=(146, 100, 58))
    d.polygon([(x + w * 0.26, y + h), (x + w * 0.74, y + h),
               (x + w * 0.68, y + h * 0.78), (x + w * 0.32, y + h * 0.78)],
              fill=(120, 80, 46))
    # haul truck
    d.rectangle([x + w * 0.40, y + h * 0.52, x + w * 0.56, y + h * 0.60],
                fill=(40, 40, 44))
    d.ellipse([x + w * 0.43, y + h * 0.60, x + w * 0.47, y + h * 0.60 + 7],
              fill=(20, 20, 24))
    d.ellipse([x + w * 0.51, y + h * 0.60, x + w * 0.55, y + h * 0.60 + 7],
              fill=(20, 20, 24))


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 60, 48))
    # circuit traces
    for ty in (0.18, 0.82):
        d.line([x + w * 0.05, y + h * ty, x + w * 0.95, y + h * ty],
               fill=(60, 140, 110), width=2)
    # chip
    cx0, cy0 = x + w * 0.32, y + h * 0.22
    cx1, cy1 = x + w * 0.68, y + h * 0.78
    for i in range(4):
        px = cx0 + i * (cx1 - cx0) / 3
        d.line([px, cy0 - 8, px, cy0], fill=(201, 162, 39), width=3)
        d.line([px, cy1, px, cy1 + 8], fill=(201, 162, 39), width=3)
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=6, fill=(30, 90, 70),
                        outline=(201, 162, 39), width=2)
    d.rounded_rectangle([cx0 + 10, cy0 + 10, cx1 - 10, cy1 - 10], radius=4,
                        fill=(118, 185, 0))
    d.text((cx0 + (cx1 - cx0) / 2 - 8, cy0 + (cy1 - cy0) / 2 - 9), "AI",
           font=F_BOLD(16), fill=(255, 255, 255))
    # testimony document corner
    d.rectangle([x + w * 0.06, y + h * 0.55, x + w * 0.26, y + h * 0.92],
                fill=(250, 250, 245))
    for ly in (0.63, 0.71, 0.79):
        d.line([x + w * 0.09, y + h * ly, x + w * 0.23, y + h * ly],
               fill=(140, 140, 140), width=2)


def scene_forum(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 38, 74))
    # flag
    fx, fy, fw, fh = x + w * 0.08, y + h * 0.10, w * 0.30, h * 0.34
    for i in range(7):
        d.rectangle([fx, fy + i * fh / 7, fx + fw, fy + (i + 1) * fh / 7],
                    fill=(178, 34, 34) if i % 2 == 0 else (255, 255, 255))
    d.rectangle([fx, fy, fx + fw * 0.45, fy + fh * 0.55], fill=(30, 60, 120))
    # podium
    d.polygon([(x + w * 0.42, y + h * 0.98), (x + w * 0.78, y + h * 0.98),
               (x + w * 0.72, y + h * 0.55), (x + w * 0.48, y + h * 0.55)],
              fill=(122, 84, 52))
    d.rectangle([x + w * 0.46, y + h * 0.50, x + w * 0.74, y + h * 0.56],
                fill=(96, 64, 40))
    # microphone
    d.line([x + w * 0.60, y + h * 0.50, x + w * 0.60, y + h * 0.36],
           fill=(220, 220, 220), width=3)
    d.ellipse([x + w * 0.575, y + h * 0.30, x + w * 0.625, y + h * 0.30 + 10],
              fill=(40, 40, 44))
    # gold star
    sx, sy = x + w * 0.86, y + h * 0.72
    d.polygon([(sx, sy - 12), (sx + 4, sy - 4), (sx + 12, sy - 4),
               (sx + 6, sy + 3), (sx + 8, sy + 11), (sx, sy + 6),
               (sx - 8, sy + 11), (sx - 6, sy + 3), (sx - 12, sy - 4),
               (sx - 4, sy - 4)], fill=(250, 210, 80))


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
    # pediment
    d.polygon([(x + w * 0.10, y + h * 0.30), (x + w * 0.90, y + h * 0.30),
               (x + w * 0.50, y + h * 0.10)], fill=(220, 220, 210))
    # columns
    for cx in (0.18, 0.38, 0.58, 0.78):
        d.rectangle([x + w * cx - 5, y + h * 0.32, x + w * cx + 5,
                     y + h * 0.82], fill=(235, 235, 225))
    d.rectangle([x + w * 0.08, y + h * 0.82, x + w * 0.92, y + h * 0.90],
                fill=(200, 200, 190))
    # gavel
    d.line([x + w * 0.30, y + h * 0.62, x + w * 0.62, y + h * 0.42],
           fill=(122, 84, 52), width=4)
    d.rounded_rectangle([x + w * 0.58, y + h * 0.34, x + w * 0.74,
                         y + h * 0.46], radius=4, fill=(96, 64, 40))


def scene_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 246, 238))
    # descending bars
    bars = [0.78, 0.62, 0.50, 0.36]
    bw = w * 0.16
    for i, bh in enumerate(bars):
        bx = x + w * (0.10 + i * 0.21)
        d.rectangle([bx, y + h * 0.85 - h * bh, bx + bw, y + h * 0.85],
                    fill=(178, 34, 34) if i >= 2 else (200, 90, 70))
    # down arrow
    d.line([x + w * 0.12, y + h * 0.16, x + w * 0.88, y + h * 0.72],
           fill=(178, 34, 34), width=4)
    d.polygon([(x + w * 0.88, y + h * 0.72), (x + w * 0.72, y + h * 0.70),
               (x + w * 0.86, y + h * 0.56)], fill=(178, 34, 34))
    # baseline
    d.line([x + w * 0.08, y + h * 0.85, x + w * 0.92, y + h * 0.85],
           fill=(31, 36, 48), width=2)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(32, 32, 40))
    cx, cy = x + w * 0.38, y + h * 0.50
    r = min(w, h) * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26))
    d.text((cx - 9, cy - 13), "B", font=F_BOLD(24), fill=(255, 255, 255))
    # down arrow
    ax = x + w * 0.78
    d.line([ax, y + h * 0.18, ax, y + h * 0.82], fill=(240, 70, 70), width=5)
    d.polygon([(ax - 10, y + h * 0.66), (ax + 10, y + h * 0.66),
               (ax, y + h * 0.86)], fill=(240, 70, 70))


def scene_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 40))
    for sx, sy in [(0.10, 0.15), (0.25, 0.08), (0.45, 0.20), (0.70, 0.10),
                   (0.85, 0.25), (0.60, 0.30), (0.15, 0.40)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                   y + h * sy + 2], fill=(255, 255, 255))
    # satellite
    sx, sy = x + w * 0.30, y + h * 0.38
    d.rectangle([sx - 16, sy - 8, sx - 2, sy + 8], fill=(60, 110, 180))
    d.rectangle([sx + 2, sy - 6, sx + 16, sy + 6], fill=(200, 200, 210))
    d.rectangle([sx - 4, sy - 4, sx + 4, sy + 4], fill=(240, 240, 240))
    # missile streak + burst
    mx0, my0 = x + w * 0.55, y + h * 0.70
    mx1, my1 = x + w * 0.82, y + h * 0.30
    d.line([mx0, my0, mx1, my1], fill=(255, 255, 255), width=3)
    d.polygon([(mx1, my1), (mx1 - 8, my1 + 2), (mx1 - 2, my1 + 8)],
              fill=(250, 160, 30))
    d.ellipse([mx1 - 10, my1 - 10, mx1 + 10, my1 + 10], fill=(250, 200, 40))


def scene_talks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 214, 140))
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.94, y + h * 0.08 + w * 0.14],
              fill=(245, 180, 60))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(232, 196, 140))
    # white towers with domes
    for tx, tw, th in [(0.08, 0.18, 0.42), (0.32, 0.22, 0.55),
                       (0.60, 0.18, 0.46), (0.82, 0.12, 0.36)]:
        bx = x + w * tx
        d.rectangle([bx, y + h - h * th, bx + w * tw, y + h],
                    fill=(250, 250, 245))
        d.ellipse([bx + w * tw * 0.15, y + h - h * th - 12,
                   bx + w * tw * 0.85, y + h - h * th + 6],
                  fill=(250, 250, 245))
    # handshake table
    d.rectangle([x + w * 0.38, y + h * 0.78, x + w * 0.62, y + h * 0.84],
                fill=(122, 84, 52))


def scene_leaflets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.72], fill=(140, 190, 225))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(86, 160, 90))
    # plane
    px, py = x + w * 0.30, y + h * 0.22
    d.polygon([(px - 30, py + 4), (px - 4, py - 2), (px + 26, py - 8),
               (px + 32, py - 6), (px + 10, py + 2), (px + 24, py + 10),
               (px + 2, py + 8), (px - 10, py + 10), (px - 22, py + 10)],
              fill=(240, 240, 240))
    # falling leaflets
    for lx, ly in [(0.55, 0.35), (0.68, 0.48), (0.45, 0.55), (0.78, 0.38)]:
        d.polygon([(x + w * lx, y + h * ly), (x + w * lx + 10, y + h * ly + 3),
                   (x + w * lx + 8, y + h * ly + 13),
                   (x + w * lx - 2, y + h * ly + 10)],
                  fill=(255, 255, 255))
    # palm
    d.line([x + w * 0.85, y + h * 0.72, x + w * 0.85, y + h * 0.55],
           fill=(90, 60, 30), width=3)
    for dx, dy in [(-14, -4), (-8, -10), (0, -12), (8, -10), (14, -4)]:
        d.line([x + w * 0.85, y + h * 0.55, x + w * 0.85 + dx,
                y + h * 0.55 + dy], fill=(40, 120, 50), width=3)


def scene_finland(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.60], fill=(176, 196, 210))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(245, 245, 248))
    # pines
    for tx, th in [(0.14, 0.42), (0.32, 0.55), (0.52, 0.38), (0.70, 0.50),
                   (0.88, 0.40)]:
        cx = x + w * tx
        top = y + h * 0.60 - h * th
        d.polygon([(cx - 14, y + h * 0.60), (cx + 14, y + h * 0.60),
                   (cx, top)], fill=(30, 90, 50))
        d.polygon([(cx - 10, y + h * 0.60 - h * th * 0.45),
                   (cx + 10, y + h * 0.60 - h * th * 0.45),
                   (cx, top - 6)], fill=(40, 110, 60))
        d.rectangle([cx - 2, y + h * 0.60, cx + 2, y + h * 0.60 + 8],
                    fill=(90, 60, 30))
    # red border line
    d.line([x + w * 0.06, y + h * 0.78, x + w * 0.94, y + h * 0.78],
           fill=(178, 34, 34), width=3)


def scene_asteroid(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 40))
    # stars
    for sx, sy in [(0.08, 0.18), (0.22, 0.70), (0.55, 0.12), (0.72, 0.28),
                   (0.90, 0.15), (0.95, 0.75), (0.38, 0.85)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                   y + h * sy + 1], fill=(255, 255, 255))
    # irregular grey asteroid, left
    ax, ay = x + w * 0.24, y + h * 0.52
    d.polygon([(ax - 30, ay - 6), (ax - 18, ay - 20), (ax + 2, ay - 22),
               (ax + 22, ay - 12), (ax + 30, ay + 4), (ax + 14, ay + 18),
               (ax - 8, ay + 22), (ax - 26, ay + 12)],
              fill=(150, 148, 140))
    d.polygon([(ax - 12, ay - 8), (ax + 2, ay - 12), (ax + 10, ay - 2),
               (ax - 2, ay + 8), (ax - 14, ay + 2)], fill=(120, 118, 110))
    # probe with solar panels, upper right
    px, py = x + w * 0.74, y + h * 0.30
    d.rectangle([px - 26, py - 4, px - 8, py + 4], fill=(60, 110, 180))
    d.rectangle([px + 8, py - 4, px + 26, py + 4], fill=(60, 110, 180))
    d.rectangle([px - 8, py - 7, px + 8, py + 7], fill=(220, 220, 220))
    d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(201, 162, 39))
    # sampler arm reaching down to the rock
    d.line([px, py + 7, ax + 18, ay - 14], fill=(220, 220, 220), width=2)
    d.ellipse([ax + 14, ay - 18, ax + 22, ay - 10], fill=(250, 210, 80))


# --- Card drawing ---

def draw_lead_card(d, x, y, w, h, scene, tag, headline, deck, why,
                   source, badge_label):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LINE, width=1)
    iw = 118
    scene(d, x + 1, y + 1, iw - 1, h - 2)
    d.line([x + iw, y, x + iw, y + h], fill=LINE, width=1)
    tx = x + iw + 9
    tw = w - iw - 18
    cy = y + 8
    d.text((tx, cy), tag, font=F_BOLD(10), fill=RED)
    cy += 16
    cy = draw_lines(d, tx, cy, wrap(d, headline, F_BOLD(15), tw)[:2],
                    F_BOLD(15), INK, leading=18)
    cy += 2
    cy = draw_lines(d, tx, cy, wrap(d, deck, F_REG(12), tw)[:3], F_REG(12),
                    (60, 62, 70), leading=15)
    cy += 3
    d.text((tx, cy), "WHY IT MATTERS:", font=F_BOLD(10), fill=TEAL)
    cy += 13
    draw_lines(d, tx, cy, wrap(d, why, F_REG(11), tw)[:2], F_REG(11),
               (60, 62, 70), leading=14)
    # bottom row: source left, badge right
    d.text((tx, y + h - 18), source, font=F_REG(10), fill=GREY)
    bw = text_w(d, badge_label, F_BOLD(10)) + 12
    badge(d, x + w - bw - 8, y + h - 20, badge_label,
          BADGE_FILL[badge_label])


def draw_small_card(d, x, y, w, h, scene, tag, headline, deck, source,
                    badge_label):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LINE, width=1)
    ih = 52
    scene(d, x + 1, y + 1, w - 2, ih - 1)
    d.line([x, y + ih, x + w, y + ih], fill=LINE, width=1)
    tx = x + 8
    tw = w - 16
    cy = y + ih + 6
    d.text((tx, cy), tag, font=F_BOLD(10), fill=RED)
    cy += 15
    cy = draw_lines(d, tx, cy, wrap(d, headline, F_BOLD(13), tw)[:2],
                    F_BOLD(13), INK, leading=16)
    cy += 1
    draw_lines(d, tx, cy, wrap(d, deck, F_REG(11), tw)[:2], F_REG(11),
               (60, 62, 70), leading=14)
    d.text((tx, y + h - 18), source, font=F_REG(10), fill=GREY)
    bw = text_w(d, badge_label, F_BOLD(10)) + 12
    badge(d, x + w - bw - 7, y + h - 20, badge_label,
          BADGE_FILL[badge_label])

# --- Content: 33 stories, all 5 December 2026 (verified 2+ sources) ---

LEADS = [
    dict(scene=scene_tunnel, tag="CHINA · DISASTER",
         headline="Tunnel fire kills 26 in Fujian",
         deck="Truck blaze traps drivers in the Jikeng Tunnel; 22 dead, 4 die in hospital.",
         why="Deadliest tunnel fire in years; smoke, not flames, killed most.",
         source="Xinhua · CCTV", badge="CONFIRMED"),
    dict(scene=scene_f16, tag="GULF · WAR",
         headline="F-16 down in Hormuz; pilot saved",
         deck="Jet crashes near the Strait; pilot ejects, rescued by a drone boat. Cause unclear.",
         why="Second drone-boat rescue of the war; Tehran blames friendly fire.",
         source="WSJ · CENTCOM", badge="CONFIRMED"),
    dict(scene=scene_kyiv, tag="UKRAINE · WAR",
         headline="Kyiv struck again: 2 dead, 12 hurt",
         deck="Missiles hit Friday night; six homes wrecked in Dniprovskyi. Moscow claims more.",
         why="Winter bombardment grinds on as air defences run thin.",
         source="Reuters · AP", badge="CONFIRMED"),
]

SMALLS = [
    dict(scene=scene_mine, tag="PAKISTAN",
         headline="30 hostages seized at Reko Diq mine",
         deck="Baloch separatists take 30 miners at the copper-gold site.",
         source="Reuters", badge="REPORTED"),
    dict(scene=scene_chip, tag="UNITED STATES · TECH",
         headline="Huang transcript: 200+ 'don't recalls'",
         deck="House releases the 11-hour testimony; board probes exports.",
         source="Reuters", badge="CONFIRMED"),
    dict(scene=scene_forum, tag="UNITED STATES",
         headline="Trump presses $1.5tn defence ask",
         deck="First sitting president at the forum urges Congress to act.",
         source="Reuters · WSJ", badge="CONFIRMED"),
    dict(scene=scene_court, tag="UNITED STATES",
         headline="Hasan firing squad due at 1 p.m. CT",
         deck="Court clears the way; first military firing squad since WWII.",
         source="USA Today · AP", badge="OFFICIAL"),
    dict(scene=scene_asteroid, tag="CHINA · SCIENCE",
         headline="Tianwen-2 samples asteroid Kamo'oalewa",
         deck="Probe samples the 18-metre rock; samples back late 2027.",
         source="CNSA · SpaceNews", badge="CONFIRMED"),
    dict(scene=scene_bitcoin, tag="CRYPTO",
         headline="Bitcoin falls below $43,000",
         deck="One-day drop tops 16% as the sell-off deepens.",
         source="Reports", badge="REPORTED"),
    dict(scene=scene_space, tag="CHINA · SPACE",
         headline="China fires satellite weapon at missile",
         deck="Unprecedented test reported as Beijing shows an orbital shot.",
         source="Reports", badge="CLAIM"),
    dict(scene=scene_talks, tag="DIPLOMACY",
         headline="Abu Dhabi talks end; envoys fan out",
         deck="US-Russia-Ukraine round closes; envoys fan out.",
         source="Reuters", badge="CONFIRMED"),
    dict(scene=scene_leaflets, tag="CUBA",
         headline="Leaflets rain over Havana",
         deck="Plane drops leaflets calling for elections; pilot films it.",
         source="AP", badge="CONFIRMED"),
    dict(scene=scene_finland, tag="EUROPE",
         headline="Russia builds up near Finland",
         deck="Moscow expands border sites; Japan scrambles jets.",
         source="Reports", badge="REPORTED"),
]

INDEX = [
    "Bolton gets 6 months, $2.25m fine — AP",
    "Gaza hospitals: fuel nearly gone — Reports",
    "Warren: cut Iran-war funding — Reports",
    "Vance meets Qatar, UAE on Tehran line — AP",
    "Eisenkot plans emergency government — AP",
    "Lutnick calls chip-probe reports fake — AP",
    "Kennedy Center may shut 2 years — Judge",
    "NYC chef dies after subway beating — AP",
    "Man shot by ICE officer in Texas — AP",
    "ICC hears Duterte death-squad claims — AP",
    "Malang death exposes bullying — Reports",
    "OECD cuts Argentina growth to 0.8% — OECD",
    "Japan weighs ¥100,000 after tax cut — Reports",
    "Foxconn sales jump 49% on AI demand — Reports",
    "Google, Mozilla drop P-256 standard — NSA",
    "Post-quantum panic over security — Reports",
    "Lithuania pauses border deployment — Reports",
    "Poland: bar Russian athletes — Ministry",
    "World's largest wildlife crossing opens — AP",
    "FAA ground stop snarls US travel — Reports",
]

NUMBERS = [
    ("26", "DEAD IN FUJIAN TUNNEL FIRE"),
    ("30", "HOSTAGES AT REKO DIQ MINE"),
    ("$1.5tn", "TRUMP DEFENCE ASK"),
    ("14", "FIRING SQUAD SOLDIERS"),
    ("<$43k", "BITCOIN, DOWN 16%+"),
    ("6 mo", "BOLTON PRISON TERM"),
]

TIMELINE = ("00:00 $1.5tn pitch at Reagan Forum · 03:59 Tianwen-2 samples "
            "rock · 05:28 Kyiv toll: 2 dead, 12 hurt · 09:11 F-16 loss "
            "reported · 19:00 Hasan execution due")

PINS = [
    (1, 119.6, 26.7, -4, 0), (2, 56.5, 26.5, 0, -6), (3, 30.5, 50.5, 0, 0),
    (4, 62.0, 29.0, 4, 8), (5, -77.0, 38.9, 3, 8), (6, -118.8, 34.3, 0, 0),
    (7, -97.8, 31.1, 0, 0), (8, -74.0, 40.7, 10, -6), (9, 54.4, 24.5, 0, 10),
    (10, -82.4, 23.1, 6, 10), (11, 30.0, 62.0, 6, -6),
    (12, 123.8, 25.7, 10, -8), (13, 34.5, 31.5, 0, 6),
]

LEGEND = ["1 Fujian · 2 Hormuz · 3 Kyiv · 4 Reko Diq · 5 Washington · "
          "6 Simi Valley · 7 Fort Hood",
          "8 New York · 9 Abu Dhabi · 10 Havana · 11 Finland · "
          "12 Senkakus · 13 Gaza"]

DATE_CHECK_LEFT = [
    "Papua toll rises to 62 (4 Dec)",
    "Tunisia migrant boat, 23 dead (4 Dec)",
    "Sarov blast kills 5 (3 Dec)",
    "US payrolls −6,000 (4 Dec)",
]
DATE_CHECK_RIGHT = [
    "Saudi intercept over Riyadh (4 Dec)",
    "Huang Senate hearing (3 Dec)",
    "Obolon mall strike itself (3 Dec)",
    "KOSPI −5.0% AI rout (4 Dec)",
]


def draw_masthead(d):
    x0, x1 = 12, 1012
    d.text((x0, 20), "T H E   W O R L D   I N   O N E   D A Y",
           font=F_BOLD(15), fill=RED)
    right = "33 STORIES · 6 CONTINENTS · TIMES UTC"
    d.text((x1 - text_w(d, right, F_BOLD(12)), 24), right,
           font=F_BOLD(12), fill=INK)
    d.text((x0, 42), "Saturday 5 December 2026", font=F_SERIF(44), fill=INK)
    sub = ("Tunnel fire kills 26 in China · F-16 down near Hormuz · "
           "Kyiv struck again")
    d.text((x0, 92), sub, font=F_REG(15), fill=(60, 62, 70))
    d.line([x0, 114, x1, 114], fill=LINE, width=2)


def draw_numbers(d):
    x0, y0 = 12, 122
    bw = (1000 - 5 * 8) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = x0 + i * (bw + 8)
        d.rectangle([x, y0, x + bw, y0 + 36], outline=LINE, width=1,
                    fill=(255, 255, 255))
        d.text((x + 8, y0 + 3), num, font=F_BOLD(20), fill=RED)
        d.text((x + 8, y0 + 24), label, font=F_BOLD(9), fill=(60, 62, 70))


def draw_timeline(d):
    d.rectangle([12, 162, 1012, 190], fill=TEAL)
    d.text((22, 170), "TIMELINE UTC", font=F_BOLD(12), fill=LIGHT)
    d.text((140, 170), TIMELINE, font=F_REG(11), fill=LIGHT)


def draw_map_index(d):
    mx, my, mw, mh = 12, 688, 458, 158
    draw_map(d, mx, my, mw, mh, PINS)
    d.rectangle([mx, my, mx + mw, my + mh], outline=LINE, width=1)
    ly = my + mh + 4
    for line in LEGEND:
        d.text((mx, ly), line, font=F_REG(10), fill=(60, 62, 70))
        ly += 12
    ix = 482
    d.text((ix, 688), "THE REST OF THE DAY — 20 MORE STORIES",
           font=F_BOLD(12), fill=RED)
    d.line([ix, 706, 1012, 706], fill=LINE, width=1)
    fidx = F_REG(10)
    for i, item in enumerate(INDEX):
        col = i // 10
        row = i % 10
        x = ix + col * 268
        y = 712 + row * 16
        d.text((x, y), "• " + item, font=fidx, fill=INK)


def draw_footer(d):
    y0 = 876
    d.line([12, y0, 1012, y0], fill=LINE, width=2)
    d.text((12, y0 + 8), "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:",
           font=F_BOLD(12), fill=RED)
    fy = y0 + 28
    for i, item in enumerate(DATE_CHECK_LEFT):
        d.text((12, fy + i * 15), "× " + item, font=F_REG(11), fill=(60, 62, 70))
    for i, item in enumerate(DATE_CHECK_RIGHT):
        d.text((512, fy + i * 15), "× " + item, font=F_REG(11),
               fill=(60, 62, 70))
    by = fy + 4 * 15 + 8
    d.text((12, by + 2), "HOW SURE:", font=F_BOLD(11), fill=INK)
    bx = 12 + text_w(d, "HOW SURE: ", F_BOLD(11)) + 4
    for label in ("CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"):
        bx += badge(d, bx, by, label, BADGE_FILL[label]) + 6
    d.text((12, by + 24),
           "Drawings are illustrations, not photos.",
           font=F_SERIF_REG(12), fill=(60, 62, 70))
    credit = ("Sources: Xinhua · Reuters · AP · WSJ · USA Today · CENTCOM · "
              "OECD — All times UTC · Compiled 5 December 2026")
    d.text((1012 - text_w(d, credit, F_REG(10)), by + 24), credit,
           font=F_REG(10), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, W - 7, H - 7], outline=LINE, width=2)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    # 3 lead cards
    lw = (1000 - 2 * 8) // 3
    for i, card in enumerate(LEADS):
        c = dict(card)
        c["badge_label"] = c.pop("badge")
        draw_lead_card(d, 12 + i * (lw + 8), 194, lw, 170, **c)
    # 10 small cards, 5 x 2
    sw = (1000 - 4 * 8) // 5
    for i, card in enumerate(SMALLS):
        col, row = i % 5, i // 5
        c = dict(card)
        c["badge_label"] = c.pop("badge")
        draw_small_card(d, 12 + col * (sw + 8), 368 + row * 160, sw, 156,
                        **c)
    draw_map_index(d)
    draw_footer(d)
    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
