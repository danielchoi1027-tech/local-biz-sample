#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""밀도 홍보영상(9:16, 15초) 자산 생성 — 자막 PNG, 엔드카드, 하단 그라데이션."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1080, 1920
OUT = "video"
os.makedirs(OUT, exist_ok=True)

SERIF = "/workspace/.local/share/fonts/SongMyung-Regular.ttf"
SANS_R = "/workspace/.cache/NotoSansKR-Reg.ttf"
SANS_B = "/workspace/.cache/NotoSansKR-Bold.ttf"

CREAM = (247, 242, 232)
SUB = (238, 231, 218)


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_tracked(draw, xy, text, fnt, fill, tracking=0, anchor="mm"):
    """글자 사이 자간을 주어 그린다. anchor='mm'이면 xy가 중앙."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor == "mm":
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill, anchor="lm")
        x += w + tracking
    return total


def soft_text(img, xy, text, fnt, fill, tracking=0, anchor="mm", shadow=6, shadow_alpha=110):
    """부드러운 그림자와 함께 텍스트를 얹는다."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_tracked(d, (xy[0] + 2, xy[1] + shadow), text, fnt, (0, 0, 0, shadow_alpha), tracking, anchor)
    layer = layer.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(layer)
    d2 = ImageDraw.Draw(img)
    draw_tracked(d2, xy, text, fnt, fill, tracking, anchor)


# ---------- 하단 그라데이션 (모든 컷 공통) ----------
grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = grad.load()
for y in range(H):
    a = 0
    if y > 500:
        t = (y - 500) / (H - 500)
        a = int(252 * min(1.0, t ** 0.85))
    if a:
        for x in range(W):
            px[x, y] = (18, 14, 10, a)
grad.save(f"{OUT}/gradient.png")


def caption(path, lines):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = 1352 if len(lines) == 2 else 1372
    for text, fnt, fill, tracking, dy in lines:
        soft_text(img, (W / 2, y), text, fnt, fill, tracking)
        y += dy
    img.save(path)


f_serif_big = font(SERIF, 78)
f_serif_mid = font(SERIF, 66)
f_sans = font(SANS_R, 33)
f_sans_small = font(SANS_R, 30)

caption(f"{OUT}/cap1.png", [
    ("매일 새벽 네 시,", f_serif_big, CREAM, 2, 108),
    ("밀가루와 물, 그리고 시간", f_sans, SUB, 1.5, 0),
])
caption(f"{OUT}/cap2.png", [
    ("그날 구운 빵만", f_serif_big, CREAM, 2, 108),
    ("남은 빵은 다음 날 팔지 않습니다", f_sans, SUB, 1.5, 0),
])
caption(f"{OUT}/cap3.png", [
    ("사직동 골목의", f_serif_mid, CREAM, 2, 96),
    ("작은 빵집", f_serif_mid, CREAM, 2, 0),
])

# ---------- 엔드카드 ----------
bg = Image.open("img/v1.jpg").convert("RGB").resize((W, int(W / 941 * 1672)), Image.LANCZOS)
top = max(0, (bg.height - H) // 2)
bg = bg.crop((0, top, W, top + H)).filter(ImageFilter.GaussianBlur(26))
card = bg.convert("RGBA")
card.alpha_composite(Image.new("RGBA", (W, H), (22, 18, 14, 168)))
img = card
d = ImageDraw.Draw(img)

# 가운데 정렬 묶음
soft_text(img, (W / 2, 780), "밀도", font(SERIF, 168), CREAM, tracking=26)
d.line([(W / 2 - 44, 900), (W / 2 + 44, 900)], fill=(214, 196, 168, 200), width=2)
soft_text(img, (W / 2, 962), "MILDO · BAKERY & COFFEE", font(SANS_R, 24), (226, 215, 197), tracking=8)
soft_text(img, (W / 2, 1120), "아침을 굽습니다", font(SERIF, 44), CREAM, tracking=3)
soft_text(img, (W / 2, 1230), "화–일 08:00 – 19:00 · 월요일 휴무", font(SANS_R, 30), (232, 224, 210), tracking=1.5)
soft_text(img, (W / 2, 1290), "광주 남구 사직동 · 카카오톡 ‘밀도’", font(SANS_R, 28), None if False else (214, 203, 186), tracking=1.5)
soft_text(img, (W / 2, 1790), "가상의 매장으로 제작한 홍보영상 샘플입니다", font(SANS_R, 22), (188, 178, 162), tracking=1)
img.convert("RGB").save(f"{OUT}/endcard.png")
print("assets ok")
