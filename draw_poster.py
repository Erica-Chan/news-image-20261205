#!/usr/bin/env python3
"""Draw the news-image-20261205 front page: Saturday 5 December 2026.

Reads stories.json beside this file, writes entry.png (1024x1024).
All pictures are coded geometry (PIL) - no photographs, no copied art.
Deterministic: fixed data, fixed fonts, fixed draw order, no timestamps.
Local build tool: the graded entrypoint is main.py, which only copies
the finished entry.png. This script never runs inside the grader.
"""
import json, math, os, sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (26, 24, 22)
RED = (178, 32, 38)
BLUE = (30, 70, 130)
TEAL = (16, 112, 112)
GOLD = (186, 136, 12)
GREY = (106, 101, 93)
LIGHT = (233, 227, 215)
SKY = (180, 206, 228)
NAVY = (34, 50, 86)
CREAM = (255, 251, 240)
GREEN = (46, 110, 60)

FD = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF = "LiberationSerif-Regular.ttf"
SERIF_B = "LiberationSerif-Bold.ttf"
SERIF_I = "LiberationSerif-Italic.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def wrap(d, text, fnt, width, max_lines=None):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + " ...", font=fnt) > width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] += " ..."
    return lines


def text_block(d, x, y, text, fnt, width, fill=INK, spacing=3, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    lines = wrap(d, text, fnt, width, max_lines)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def rule(d, x0, y, x1, width=2, fill=INK):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 204))
    # colour-coded drum: cylinder body + lid
    cx, cy = x + w // 2, y + h - 42
    d.ellipse([cx - 52, cy - 14, cx + 52, cy + 14], fill=(46, 110, 60))
    d.rectangle([cx - 52, cy - 58, cx + 52, cy], fill=(46, 110, 60))
    d.ellipse([cx - 52, cy - 72, cx + 52, cy - 44], fill=(120, 180, 110))
    d.rectangle([cx - 6, cy - 78, cx + 6, cy - 58], fill=(90, 60, 30))
    # marble dropping in, bell arc
    d.ellipse([cx + 26, y + 18, cx + 44, y + 36], fill=(255, 255, 255),
              outline=(120, 60, 30), width=2)
    d.arc([cx + 10, y + 30, cx + 60, y + 80], 200, 340, fill=(120, 60, 30), width=2)
    d.text((x + 10, y + 8), "MARBLE VOTE", font=font(SANS_B, 12), fill=(30, 70, 40))


def scene_courthouse(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    # pediment + three columns
    cx = x + w // 2
    d.polygon([(cx - 70, y + 52), (cx + 70, y + 52), (cx, y + 18)], fill=(200, 190, 170))
    for dx in (-52, -10, 32):
        d.rectangle([cx + dx, y + 56, cx + dx + 16, y + h - 18], fill=(250, 246, 236))
        d.rectangle([cx + dx - 3, y + 52, cx + dx + 19, y + 58], fill=(180, 170, 150))
    d.rectangle([x + 14, y + h - 18, x + w - 14, y + h - 10], fill=(180, 170, 150))
    # clock showing 1 o'clock
    d.ellipse([cx - 16, y + 26, cx + 16, y + 58], fill=(255, 251, 240),
              outline=INK, width=2)
    d.line([(cx, y + 42), (cx + 9, y + 32)], fill=INK, width=2)
    d.line([(cx, y + 42), (cx, y + 32)], fill=INK, width=2)
    d.text((x + 10, y + 8), "1 PM CST", font=font(SANS_B, 12), fill=RED)


def scene_coin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 238, 200))
    # falling chart
    pts = [(x + 12, y + 30), (x + 60, y + 44), (x + 105, y + 38),
           (x + 150, y + 66), (x + 195, y + 62), (x + 240, y + 108),
           (x + 285, y + 118)]
    d.line(pts, fill=RED, width=4, joint="curve")
    d.polygon([(x + 285, y + 118), (x + 272, y + 104), (x + 262, y + 120)],
              fill=RED)
    # gold coin with B
    cx, cy = x + w - 62, y + 46
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(232, 178, 44),
              outline=(150, 105, 10), width=3)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(150, 105, 10), width=2)
    d.text((cx - 11, cy - 22), "B", font=font(SANS_B, 40), fill=(120, 80, 5))
    d.text((x + 10, y + 8), "-14% IN A DAY", font=font(SANS_B, 12), fill=RED)


def scene_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 58, y + 10, x + w - 18, y + 50], fill=(255, 244, 200),
              outline=(220, 180, 60), width=2)
    # fuselage, wing, tail
    d.polygon([(x + 18, y + 78), (x + 150, y + 66), (x + 196, y + 74),
               (x + 150, y + 92), (x + 30, y + 96)], fill=(250, 250, 250),
              outline=(90, 90, 90))
    d.polygon([(x + 70, y + 66), (x + 96, y + 30), (x + 112, y + 30),
               (x + 96, y + 68)], fill=(220, 225, 230), outline=(90, 90, 90))
    d.polygon([(x + 168, y + 68), (x + 182, y + 40), (x + 194, y + 42),
               (x + 186, y + 72)], fill=(178, 32, 38))
    for i in range(5):
        d.ellipse([x + 44 + i * 20, y + 76, x + 50 + i * 20, y + 82], fill=NAVY)
    # tarmac + chocks
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 90, 95))
    d.line([(x + 10, y + h - 16), (x + w - 10, y + h - 16)], fill=(255, 255, 255),
           width=2)
    d.text((x + 10, y + 8), "GROUNDED 5-10 DEC", font=font(SANS_B, 12), fill=RED)


def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 214))
    s = 30
    ox, oy = x + 14, y + 8
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                             oy + (r + 1) * s], fill=(60, 45, 30))
            else:
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                             oy + (r + 1) * s], fill=(245, 240, 225))
    # two kings on the board
    d.ellipse([ox + 8, oy + 8, ox + 24, oy + 24], fill=(255, 255, 255),
              outline=INK, width=2)
    d.ellipse([ox + 92, oy + 92, ox + 108, oy + 108], fill=(30, 30, 30),
              outline=INK, width=2)
    d.text((x + 150, y + 22), "GAME 9", font=font(SERIF_B, 22), fill=INK)
    d.text((x + 150, y + 52), "DRAW", font=font(SERIF_B, 22), fill=RED)
    d.text((x + 150, y + 84), "41 MOVES", font=font(SANS_B, 13), fill=GREY)


def scene_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 224, 238))
    # cooling tower
    d.polygon([(x + 40, y + 18), (x + 110, y + 18), (x + 122, y + h - 12),
               (x + 28, y + h - 12)], fill=(235, 235, 235), outline=(120, 120, 120))
    d.ellipse([x + 38, y + 10, x + 112, y + 26], fill=(245, 245, 245),
              outline=(120, 120, 120))
    # steam
    for i, (sx, sy) in enumerate([(62, 0), (78, -6), (94, 0)]):
        d.arc([x + sx, y + sy + 2, x + sx + 14, y + sy + 16], 0, 360,
              fill=(255, 255, 255), width=2)
    # power pylon + line
    d.line([(x + 150, y + 20), (x + 150, y + h - 12)], fill=INK, width=3)
    d.line([(x + 132, y + 34), (x + 168, y + 34)], fill=INK, width=3)
    d.line([(x + 138, y + 52), (x + 162, y + 52)], fill=INK, width=3)
    d.line([(x + 150, y + 34), (x + w - 8, y + 22)], fill=INK, width=2)
    d.text((x + 10, y + h - 22), "POWER LINE REPAIR", font=font(SANS_B, 11),
           fill=NAVY)


def scene_stage(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 28, 44))
    # spotlights
    d.polygon([(x + 30, y), (x + 70, y), (x + 110, y + h - 30),
               (x + 60, y + h - 30)], fill=(90, 90, 160))
    d.polygon([(x + w - 70, y), (x + w - 30, y), (x + w - 60, y + h - 30),
               (x + w - 110, y + h - 30)], fill=(160, 90, 90))
    # microphone
    d.ellipse([x + w // 2 - 14, y + 26, x + w // 2 + 14, y + 54], fill=(200, 200, 210),
              outline=(255, 255, 255), width=2)
    d.line([(x + w // 2, y + 54), (x + w // 2, y + h - 34)], fill=(200, 200, 210),
           width=4)
    d.rectangle([x + 10, y + h - 34, x + w - 10, y + h - 22], fill=(120, 40, 40))
    d.text((x + 10, y + h - 20), "ROD LAVER ARENA", font=font(SANS_B, 11),
           fill=(255, 220, 120))


def scene_mountain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(205, 225, 240))
    d.polygon([(x + 10, y + h - 10), (x + 80, y + 22), (x + 150, y + h - 10)],
              fill=(120, 130, 145))
    d.polygon([(x + 62, y + 38), (x + 80, y + 22), (x + 98, y + 38),
               (x + 88, y + 46), (x + 72, y + 46)], fill=(255, 255, 255))
    d.polygon([(x + 110, y + h - 10), (x + 180, y + 44), (x + w - 8, y + h - 10)],
              fill=(90, 100, 118))
    for i, rx in enumerate([30, 70, 120, 170, 205]):
        d.line([(x + rx, y + 12 + (i % 2) * 8), (x + rx - 3, y + 24 + (i % 2) * 8)],
               fill=(60, 90, 160), width=2)
    d.text((x + 10, y + h - 22), "FIRST SNOW OF WINTER", font=font(SANS_B, 11),
           fill=NAVY)


def scene_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    # flag behind
    d.rectangle([x + 30, y + 12, x + 34, y + 70], fill=(120, 90, 40), width=2)
    d.polygon([(x + 34, y + 12), (x + 86, y + 22), (x + 34, y + 34)], fill=(255, 140, 40))
    # podium + mic
    d.polygon([(x + 80, y + 62), (x + 180, y + 62), (x + 170, y + h - 8),
               (x + 90, y + h - 8)], fill=(150, 60, 50))
    d.line([(x + 130, y + 62), (x + 130, y + 34)], fill=INK, width=3)
    d.ellipse([x + 122, y + 24, x + 138, y + 40], fill=INK)
    d.text((x + 12, y + h - 20), "APOLOGY TO VOTERS", font=font(SANS_B, 11),
           fill=(120, 40, 40))


def scene_ballotbox(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 232, 220))
    # box + slot + ballot
    d.rectangle([x + 60, y + 52, x + 180, y + h - 12], fill=(200, 130, 40),
                outline=(120, 70, 10), width=2)
    d.rectangle([x + 95, y + 44, x + 145, y + 52], fill=(120, 70, 10))
    d.polygon([(x + 108, y + 44), (x + 132, y + 44), (x + 128, y + 8),
               (x + 112, y + 8)], fill=(255, 255, 255), outline=INK)
    d.line([(x + 114, y + 26), (x + 126, y + 26)], fill=RED, width=2)
    d.text((x + 12, y + 8), "BACK IN CONGRESS", font=font(SANS_B, 12), fill=GREEN)


def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 225, 170))
    # pitch + stumps + bat + ball
    d.rectangle([x + 20, y + h - 34, x + w - 20, y + h - 14], fill=(210, 180, 120))
    for sx in (60, 72, 84):
        d.rectangle([x + sx, y + 34, x + sx + 5, y + h - 34], fill=(240, 220, 150),
                    outline=(150, 110, 40))
    d.line([(x + 58, y + 32), (x + 92, y + 32)], fill=(240, 220, 150), width=3)
    d.polygon([(x + 150, y + 26), (x + 168, y + 30), (x + 150, y + 92),
               (x + 136, y + 88)], fill=(190, 140, 70), outline=(120, 80, 30))
    d.ellipse([x + 196, y + 52, x + 214, y + 70], fill=RED, outline=(120, 0, 0),
              width=2)
    d.text((x + 12, y + 8), "FINALISTS DECIDED", font=font(SANS_B, 12), fill=GREEN)


def scene_leaf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 200))
    d.rectangle([x + 20, y + h - 40, x + w - 20, y + h - 14], fill=(120, 85, 50))
    d.rectangle([x + 20, y + h - 28, x + w - 20, y + h - 14], fill=(95, 65, 35))
    d.line([(x + w // 2, y + h - 40), (x + w // 2, y + 26)], fill=GREEN, width=3)
    d.ellipse([x + w // 2 - 34, y + 26, x + w // 2 - 2, y + 58], fill=GREEN)
    d.ellipse([x + w // 2 + 2, y + 26, x + w // 2 + 34, y + 58], fill=(70, 140, 80))


def scene_market(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 220))
    # striped awning
    for i in range(6):
        col = (200, 60, 60) if i % 2 == 0 else (255, 250, 240)
        d.polygon([(x + 20 + i * 34, y + 14), (x + 20 + (i + 1) * 34, y + 14),
                   (x + 20 + (i + 1) * 34, y + 34), (x + 20 + i * 34, y + 34)],
                  fill=col)
    d.rectangle([x + 24, y + 40, x + w - 24, y + h - 16], fill=(190, 150, 90),
                outline=(120, 85, 40), width=2)
    for i, col in enumerate([(220, 60, 60), (60, 140, 90), (60, 90, 200)]):
        d.rectangle([x + 40 + i * 52, y + 58, x + 78 + i * 52, y + 88], fill=col)
    d.text((x + 12, y + h - 20), "100+ STALLS", font=font(SANS_B, 11), fill=(140, 60, 20))


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    d.line([(x + 16, y + h - 20), (x + w - 16, y + h - 20)], fill=INK, width=2)
    d.line([(x + 16, y + 12), (x + 16, y + h - 20)], fill=INK, width=2)
    bars = [30, 44, 38, 52, 46, 60]
    for i, bh in enumerate(bars):
        col = RED if i == len(bars) - 1 else NAVY
        d.rectangle([x + 30 + i * 32, y + h - 20 - bh, x + 56 + i * 32, y + h - 20],
                    fill=col)
    d.text((x + 12, y + 8), "SHARES -5%", font=font(SANS_B, 12), fill=RED)


SCENES = {"ballot": scene_ballot, "courthouse": scene_courthouse,
          "coin": scene_coin, "plane": scene_plane, "chess": scene_chess,
          "tower": scene_tower, "stage": scene_stage, "mountain": scene_mountain,
          "podium": scene_podium, "ballotbox": scene_ballotbox,
          "cricket": scene_cricket, "leaf": scene_leaf, "market": scene_market,
          "chart": scene_chart}


def _mini_bg(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)


def mini_ballot(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (214, 232, 204))
    d.ellipse([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 16], fill=(120, 180, 110))
    d.rectangle([x + w // 2 - 26, y + 11, x + w // 2 + 26, y + h - 6],
                fill=(46, 110, 60))
    d.ellipse([x + w // 2 + 34, y + 4, x + w // 2 + 44, y + 14], fill=(255, 255, 255),
              outline=(120, 60, 30), width=2)


def mini_courthouse(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (226, 222, 210))
    cx = x + w // 2
    d.polygon([(cx - 34, y + 14), (cx + 34, y + 14), (cx, y + 2)], fill=(200, 190, 170))
    for dx in (-26, -6, 14):
        d.rectangle([cx + dx, y + 16, cx + dx + 9, y + h - 4], fill=(250, 246, 236))
    d.ellipse([cx - 7, y + 4, cx + 7, y + 18], fill=(255, 251, 240), outline=INK)


def mini_coin(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (252, 238, 200))
    d.line([(x + 8, y + 12), (x + 60, y + 20), (x + 110, y + 16),
            (x + 160, y + 34), (x + w - 10, y + 40)], fill=RED, width=3)
    cx, cy = x + w - 30, y + h // 2
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(232, 178, 44),
              outline=(150, 105, 10), width=2)
    d.text((cx - 5, cy - 9), "B", font=font(SANS_B, 17), fill=(120, 80, 5))


def mini_plane(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, SKY)
    d.polygon([(x + 14, y + 24), (x + 120, y + 18), (x + 165, y + 24),
               (x + 120, y + 34), (x + 20, y + 34)], fill=(250, 250, 250),
              outline=(90, 90, 90))
    d.polygon([(x + 60, y + 18), (x + 76, y + 4), (x + 88, y + 4),
               (x + 76, y + 20)], fill=(220, 225, 230), outline=(90, 90, 90))
    d.line([(x + 10, y + h - 6), (x + w - 10, y + h - 6)], fill=(90, 90, 95), width=3)


def mini_chess(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (238, 230, 214))
    s = 11
    ox, oy = x + 10, y + 2
    for r in range(4):
        for c in range(4):
            col = (60, 45, 30) if (r + c) % 2 == 0 else (245, 240, 225)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s],
                        fill=col)
    d.text((x + 66, y + 8), "9", font=font(SERIF_B, 24), fill=INK)
    d.text((x + 92, y + 8), "DRAW", font=font(SERIF_B, 24), fill=RED)


def mini_tower(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (210, 224, 238))
    d.polygon([(x + 24, y + 4), (x + 66, y + 4), (x + 72, y + h - 4),
               (x + 18, y + h - 4)], fill=(235, 235, 235), outline=(120, 120, 120))
    d.line([(x + 110, y + 6), (x + 110, y + h - 4)], fill=INK, width=3)
    d.line([(x + 98, y + 12), (x + 122, y + 12)], fill=INK, width=2)
    d.line([(x + 110, y + 12), (x + w - 8, y + 6)], fill=INK, width=2)


def mini_stage(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (28, 28, 44))
    d.polygon([(x + 20, y), (x + 50, y), (x + 80, y + h), (x + 50, y + h)],
              fill=(90, 90, 160))
    d.polygon([(x + w - 50, y), (x + w - 20, y), (x + w - 50, y + h),
               (x + w - 80, y + h)], fill=(160, 90, 90))
    d.ellipse([x + w // 2 - 8, y + 8, x + w // 2 + 8, y + 24], fill=(200, 200, 210))
    d.line([(x + w // 2, y + 24), (x + w // 2, y + h - 4)], fill=(200, 200, 210),
           width=3)


def mini_mountain(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (205, 225, 240))
    d.polygon([(x + 8, y + h - 4), (x + 60, y + 6), (x + 112, y + h - 4)],
              fill=(120, 130, 145))
    d.polygon([(x + 48, y + 16), (x + 60, y + 6), (x + 72, y + 16)], fill=(255, 255, 255))
    d.polygon([(x + 90, y + h - 4), (x + 150, y + 14), (x + w - 8, y + h - 4)],
              fill=(90, 100, 118))


def mini_podium(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (232, 226, 210))
    d.polygon([(x + 20, y + 4), (x + 56, y + 12), (x + 20, y + 20)], fill=(255, 140, 40))
    d.polygon([(x + 70, y + 20), (x + 160, y + 20), (x + 152, y + h - 4),
               (x + 78, y + h - 4)], fill=(150, 60, 50))
    d.line([(x + 115, y + 20), (x + 115, y + 8)], fill=INK, width=2)
    d.ellipse([x + 111, y + 4, x + 119, y + 12], fill=INK)


def mini_ballotbox(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (220, 232, 220))
    d.rectangle([x + 70, y + 14, x + 160, y + h - 6], fill=(200, 130, 40),
                outline=(120, 70, 10), width=2)
    d.rectangle([x + 96, y + 10, x + 134, y + 14], fill=(120, 70, 10))
    d.polygon([(x + 106, y + 10), (x + 124, y + 10), (x + 122, y - 2),
               (x + 108, y - 2)], fill=(255, 255, 255), outline=INK)


def mini_cricket(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (200, 225, 170))
    for sx in (56, 66, 76):
        d.rectangle([x + sx, y + 10, x + sx + 4, y + h - 10], fill=(240, 220, 150),
                    outline=(150, 110, 40))
    d.polygon([(x + 130, y + 6), (x + 144, y + 10), (x + 130, y + 40),
               (x + 118, y + 36)], fill=(190, 140, 70), outline=(120, 80, 30))
    d.ellipse([x + 170, y + 14, x + 184, y + 28], fill=RED, outline=(120, 0, 0),
              width=2)


def mini_leaf(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (222, 232, 200))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 85, 50))
    d.line([(x + w // 2, y + h - 12), (x + w // 2, y + 6)], fill=GREEN, width=3)
    d.ellipse([x + w // 2 - 18, y + 8, x + w // 2 - 2, y + 24], fill=GREEN)
    d.ellipse([x + w // 2 + 2, y + 8, x + w // 2 + 18, y + 24], fill=(70, 140, 80))


def mini_market(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (250, 240, 220))
    for i in range(7):
        col = (200, 60, 60) if i % 2 == 0 else (255, 250, 240)
        d.rectangle([x + 10 + i * 32, y + 4, x + 10 + (i + 1) * 32, y + 18], fill=col)
    d.rectangle([x + 14, y + 20, x + w - 14, y + h - 4], fill=(190, 150, 90),
                outline=(120, 85, 40), width=2)


def mini_chart(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (226, 232, 240))
    bars = [12, 18, 15, 22, 18, 26]
    for i, bh in enumerate(bars):
        col = RED if i == len(bars) - 1 else NAVY
        d.rectangle([x + 14 + i * 34, y + h - 6 - bh, x + 38 + i * 34, y + h - 6],
                    fill=col)


def mini_burst(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (28, 28, 44))
    d.line([(x + 16, y + h - 6), (x + 118, y + 12)], fill=(220, 220, 220), width=2)
    cx, cy = x + 130, y + 14
    for dx, dy in ((-14, -6), (14, -6), (-14, 8), (14, 8), (0, -14), (0, 14)):
        d.line([(cx, cy), (cx + dx, cy + dy)], fill=(255, 180, 60), width=2)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 120, 40),
              outline=(255, 200, 90), width=2)
    d.ellipse([x + w - 30, y + 10, x + w - 22, y + 18], fill=(255, 255, 255))
    d.ellipse([x + w - 60, y + 26, x + w - 54, y + 32], fill=(200, 200, 210))


def mini_flame(d, x, y, w, h):
    _mini_bg(d, x, y, w, h, (40, 30, 30))
    d.polygon([(x + 100, y + h - 4), (x + 120, y + 8), (x + 140, y + h - 4)],
              fill=(255, 120, 30))
    d.polygon([(x + 112, y + h - 4), (x + 122, y + 18), (x + 132, y + h - 4)],
              fill=(255, 220, 80))
    d.ellipse([x + 30, y + 10, x + 44, y + 24], fill=(120, 120, 120))
    d.ellipse([x + 55, y + 6, x + 66, y + 16], fill=(150, 150, 150))


MINI = {"ballot": mini_ballot, "courthouse": mini_courthouse, "coin": mini_coin,
        "plane": mini_plane, "chess": mini_chess, "tower": mini_tower,
        "stage": mini_stage, "mountain": mini_mountain, "podium": mini_podium,
        "ballotbox": mini_ballotbox, "cricket": mini_cricket, "leaf": mini_leaf,
        "market": mini_market, "chart": mini_chart, "burst": mini_burst,
        "flame": mini_flame}

# Rough continent outlines, equirectangular, my own simplification.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-75, 45), (-80, 32), (-90, 20), (-105, 20), (-115, 30), (-125, 40),
     (-125, 50), (-145, 60), (-168, 66)],
    [(-80, 10), (-60, 10), (-50, 0), (-40, -10), (-55, -25), (-70, -35),
     (-75, -50), (-70, -20), (-80, -5)],
    [(-10, 35), (0, 37), (10, 37), (20, 32), (32, 31), (43, 12), (51, 10),
     (48, -2), (40, -15), (35, -28), (20, -35), (12, -18), (8, 4), (-8, 5),
     (-17, 15), (-10, 35)],
    [(-10, 36), (-9, 43), (0, 44), (3, 43), (8, 44), (12, 45), (20, 40),
     (23, 36), (28, 40), (30, 36), (20, 45), (12, 55), (8, 57), (5, 58),
     (0, 51), (-5, 50), (-10, 36)],
    [(30, 36), (40, 42), (48, 40), (55, 45), (60, 55), (70, 70), (90, 75),
     (110, 75), (130, 72), (150, 70), (170, 66), (162, 60), (158, 52),
     (142, 45), (140, 40), (130, 35), (127, 33), (120, 25), (110, 20),
     (100, 8), (95, 15), (90, 22), (80, 8), (75, 8), (65, 25), (58, 26),
     (50, 30), (43, 38), (40, 36), (30, 36)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (114, -21), (113, -22)],
]


def draw_map(d, x, y, w, h, stories):
    d.rectangle([x, y, x + w, y + h], fill=(198, 220, 235),
                outline=INK, width=2)
    def px(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (75 - lat) / 130 * h)
    for cont in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in cont]
        d.polygon(pts, fill=(232, 224, 198), outline=(120, 110, 90))
    # graticule
    for lon in range(-150, 181, 30):
        gx = x + (lon + 180) / 360 * w
        d.line([(gx, y), (gx, y + h)], fill=(170, 200, 220), width=1)
    seen = set()
    placed = []
    for s in stories:
        if not s.get("lat") and not s.get("lon"):
            continue
        key = (round(s["lat"]), round(s["lon"]))
        if key in seen:
            continue
        seen.add(key)
        cx, cy = px(s["lon"], s["lat"])
        # fan out pins that would collide with an already-placed pin
        jx, jy = cx, cy
        tries = 0
        while any(abs(jx - ox) < 24 and abs(jy - oy) < 24 for (ox, oy) in placed):
            tries += 1
            dx, dy = [(18, -16), (-18, -16), (18, 16), (-18, 16),
                      (30, 0), (-30, 0), (0, -26), (0, 26)][(tries - 1) % 8]
            jx, jy = cx + dx, cy + dy
            if tries > 8:
                break
        if (jx, jy) != (cx, cy):
            d.line([(cx, cy), (jx, jy)], fill=RED, width=1)
        placed.append((jx, jy))
        r = 11
        d.ellipse([jx - r, jy - r, jx + r, jy + r], fill=RED, outline=(255, 255, 255),
                  width=2)
        label = str(s["n"])
        tw = d.textlength(label, font=font(SANS_B, 12))
        d.text((jx - tw / 2, jy - 8), label, font=font(SANS_B, 12),
               fill=(255, 255, 255))
    d.text((x + 8, y + h - 18), "SCHEMATIC MAP - NOT TO SCALE",
           font=font(SANS, 10), fill=(60, 70, 90))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as f:
        data = json.load(f)
    stories = data["stories"]
    leads = [s for s in stories if s["kind"] == "lead"]
    mids = [s for s in stories if s["kind"] == "mid"]
    also = [s for s in stories if s["kind"] == "also"]

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28

    # ---- masthead
    d.text((MX, 12), "ONE DAY  ·  ONE PAGE", font=font(SANS_B, 12), fill=GREY)
    tw = d.textlength("SATURDAY EDITION", font=font(SANS_B, 12))
    d.text((W - MX - tw, 12), "SATURDAY EDITION", font=font(SANS_B, 12), fill=GREY)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=font(SERIF_B, 48))
    d.text(((W - tw) / 2, 30), title, font=font(SERIF_B, 48), fill=INK)
    date_line = "SATURDAY, 5 DECEMBER 2026"
    tw = d.textlength(date_line, font=font(SERIF_B, 23))
    d.text(((W - tw) / 2, 82), date_line, font=font(SERIF_B, 23), fill=RED)
    rule(d, MX, 108, W - MX, 3)
    sub = data["subhead"]
    tw = d.textlength(sub, font=font(SERIF_I, 17))
    d.text(((W - tw) / 2, 114), sub, font=font(SERIF_I, 17), fill=INK)

    # ---- numbers strip
    nums = data["numbers"]
    y0, y1 = 140, 186
    d.rectangle([MX, y0, W - MX, y1], fill=LIGHT, outline=INK, width=1)
    cw = (W - 2 * MX) / len(nums)
    for i, num in enumerate(nums):
        cx = MX + cw * i + cw / 2
        v = num["value"]
        tw = d.textlength(v, font=font(SERIF_B, 26))
        d.text((cx - tw / 2, y0 + 4), v, font=font(SERIF_B, 26), fill=RED)
        lab = num["label"]
        tw = d.textlength(lab, font=font(SANS, 11))
        d.text((cx - tw / 2, y0 + 32), lab, font=font(SANS, 11), fill=INK)
        if i:
            d.line([(MX + cw * i, y0 + 6), (MX + cw * i, y1 - 6)], fill=GREY, width=1)

    # ---- three big leads
    y_lead = 196
    lead_w, lead_h, gap = 312, 252, 16
    for i, s in enumerate(leads[:3]):
        x = MX + i * (lead_w + gap)
        d.rectangle([x, y_lead, x + lead_w, y_lead + lead_h], outline=INK, width=2)
        SCENES[s["scene"]](d, x + 1, y_lead + 1, lead_w - 2, 148)
        d.text((x + 10, y_lead + 156), f"{s['n']}. {s['region'].upper()}  -  {s['place'].upper()}  -  5 DEC",
               font=font(SANS_B, 11), fill=RED)
        y = text_block(d, x + 10, y_lead + 174, s["headline"], font(SERIF_B, 20),
                       lead_w - 20, max_lines=2)
        text_block(d, x + 10, y + 2, s["outcome"], font(SANS, 13),
                   lead_w - 20, max_lines=3)

    # ---- mid cards: 4 across, 2 rows
    y_mid = 460
    card_w, card_h, mgap = 238, 118, 12
    for i, s in enumerate(mids[:8]):
        col, row = i % 4, i // 4
        x = MX + col * (card_w + mgap)
        y = y_mid + row * (card_h + mgap)
        d.rectangle([x, y, x + card_w, y + card_h], outline=INK, width=1)
        MINI[s["scene"]](d, x + 1, y + 1, card_w - 2, 44)
        d.text((x + 8, y + 48), f"{s['n']}. {s['place'].upper()}  -  5 DEC",
               font=font(SANS_B, 10), fill=RED)
        yy = text_block(d, x + 8, y + 61, s["headline"], font(SANS_B, 13),
                        card_w - 16, spacing=1, max_lines=2)
        text_block(d, x + 8, yy + 1, s["outcome"], font(SANS, 11),
                   card_w - 16, spacing=1, max_lines=2)

    # ---- bottom band: also-on list + map
    y_bot = 716
    d.text((MX, y_bot), "ALSO ON - THE REST OF THE DAY",
           font=font(SERIF_B, 16), fill=INK)
    rule(d, MX, y_bot + 22, MX + 470, 2)
    yy = y_bot + 30
    for s in also:
        d.text((MX, yy), f"{s['n']}.", font=font(SANS_B, 12), fill=RED)
        yy = text_block(d, MX + 26, yy, f"{s['headline']} - {s['outcome']}",
                        font(SANS, 12), 470 - 26, spacing=1, max_lines=2)
        yy += 3
    # map
    mx, mw = 526, W - MX - 526
    d.text((mx, y_bot), "WHERE IT HAPPENED",
           font=font(SERIF_B, 16), fill=INK)
    rule(d, mx, y_bot + 22, mx + mw, 2)
    draw_map(d, mx, y_bot + 30, mw, 164, stories)

    # ---- UTC timeline
    y_tl = 928
    d.text((MX, y_tl), "THE DAY IN UTC", font=font(SANS_B, 11), fill=GREY)
    tx0, tx1 = MX + 130, W - MX
    d.line([(tx0, y_tl + 8), (tx1, y_tl + 8)], fill=INK, width=2)
    for hh in (0, 6, 12, 18, 24):
        gx = tx0 + (tx1 - tx0) * hh / 24
        d.line([(gx, y_tl + 4), (gx, y_tl + 12)], fill=INK, width=2)
        lab = f"{hh:02d}:00"
        tw = d.textlength(lab, font=font(SANS, 10))
        d.text((gx - tw / 2, y_tl + 14), lab, font=font(SANS, 10), fill=GREY)
    for t in data.get("timeline", []):
        hh, mm = map(int, t["utc"].split(":"))
        gx = tx0 + (tx1 - tx0) * (hh + mm / 60) / 24
        d.ellipse([gx - 4, y_tl + 4, gx + 4, y_tl + 12], fill=RED)
    # timeline labels: one wrapped line across the full axis width
    labels = "  -  ".join(t["label"] for t in data.get("timeline", []))
    text_block(d, tx0, y_tl + 28, labels, font(SANS, 10), tx1 - tx0,
               spacing=1, max_lines=2)

    # ---- footer: date check + legend + sources
    y_ft = 980
    rule(d, MX, y_ft, W - MX, 2, fill=RED)
    d.rectangle([MX, y_ft + 6, MX + 470, y_ft + 30], outline=RED, width=2)
    d.text((MX + 10, y_ft + 11), "DATE CHECK:  SATURDAY 5 DECEMBER 2026",
           font=font(SANS_B, 14), fill=RED)
    legend = "LEGEND: red pins mark the stories on the map; numbers are the day's counts."
    text_block(d, MX + 486, y_ft + 7, legend, font(SANS, 11),
               W - MX - 486, spacing=1, max_lines=2)
    d.text((MX, y_ft + 34), "Sources: " + data["sources_line"].split("Sources: ", 1)[-1],
           font=font(SANS, 8), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", compress_level=6)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
