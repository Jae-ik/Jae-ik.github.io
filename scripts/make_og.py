#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assets/og.png 를 그린다 — 흰 바탕, 평면 글리프, 마감 눈금 하나.

사용법:
    python3 scripts/make_og.py [--font-dir <Pretendard static OTF 폴더>]
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "static" / "og.png"

INK = "#191f28"
INK2 = "#4e5968"
MUTED = "#8b95a1"
LINE = "#e5e8ec"
BRAND = "#3182f6"
SURFACE = "#ffffff"
CANVAS = "#ffffff"

W, H = 1200, 630


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def draw_gauge(draw: ImageDraw.ImageDraw, x: int, y: int, width: int = 72, pct: float = 0.6, color: str = BRAND) -> None:
    h = 8
    draw.rounded_rectangle([x, y, x + width, y + h], radius=3, fill="#eceff2")
    fill_w = max(6, int(width * pct))
    draw.rounded_rectangle([x, y, x + fill_w, y + h], radius=3, fill=color)
    mx = x + fill_w
    draw.rounded_rectangle([mx - 1, y - 2, mx + 1, y + h + 2], radius=1, fill=INK)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font-dir", default=str(BASE.parent / "work" / "unslop"))
    args = parser.parse_args()
    fonts = Path(args.font_dir)

    img = Image.new("RGB", (W, H), CANVAS)
    d = ImageDraw.Draw(img)

    bold = font(fonts / "Pretendard-Bold.otf", 62)
    mid = font(fonts / "Pretendard-Bold.otf", 40)
    semi = font(fonts / "Pretendard-Medium.otf", 26)
    reg = font(fonts / "Pretendard-Regular.otf", 22)
    small = font(fonts / "Pretendard-Medium.otf", 18)
    tiny = font(fonts / "Pretendard-Regular.otf", 18)
    dday_font = font(fonts / "Pretendard-Bold.otf", 18)

    # 로고 타일 + 워드마크
    d.rounded_rectangle([80, 72, 136, 128], radius=15, fill=BRAND)
    d.ellipse([97, 89, 119, 111], outline="#ffffff", width=3)
    d.line([108, 100, 115, 93], fill="#ffffff", width=3)
    d.ellipse([104, 96, 112, 104], fill=BRAND)
    d.ellipse([106.5, 98.5, 109.5, 101.5], fill="#ffffff")
    d.text((156, 82), "데일리 레이더", font=mid, fill=INK)

    # 헤드라인
    d.text((80, 196), "연봉·대출 계산부터", font=bold, fill=INK)
    d.text((80, 274), "무료 게임 마감까지", font=bold, fill=INK)

    d.text((82, 392), "생활 계산기·실용 툴 15종, 무료 게임, 공공 혜택과 청년 지원금", font=semi, fill=INK2)
    d.text((82, 436), "공식 출처를 매일 09:00 · 15:00 · 21:00 확인해 정리합니다", font=reg, fill=MUTED)

    d.text((82, 512), "jae-ik.github.io", font=small, fill=MUTED)

    # 이번 주 레이더 카드
    cx, cy, cw, ch = 700, 128, 420, 416
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=20, outline=LINE, width=2, fill=SURFACE)
    d.text((cx + 28, cy + 26), "이번 주 레이더", font=dday_font, fill=INK)
    d.text((cx + cw - 108, cy + 27), "KST 기준", font=tiny, fill=MUTED)
    d.line([cx + 28, cy + 62, cx + cw - 28, cy + 62], fill=LINE, width=2)

    rows = [
        ("Strange Antiquities", "무료 게임 · 12월 11일 마감", "D-2", 0.82),
        ("디지털조선소 성과교류회", "경품 이벤트 · 12월 12일 마감", "D-3", 0.66),
        ("미스터리 게임 1", "무료 게임 · 12월 18일 마감", "D-9", 0.34),
        ("Edge of Memories", "무료 게임 · 12월 17일 마감", "D-8", 0.41),
    ]
    y = cy + 76
    for index, (title, kind, dd, pct) in enumerate(rows):
        d.text((cx + 28, y), title, font=dday_font, fill=INK)
        d.text((cx + cw - 28 - d.textlength(dd, font=dday_font), y), dd, font=dday_font, fill=BRAND)
        d.text((cx + 28, y + 26), kind, font=tiny, fill=MUTED)
        draw_gauge(d, cx + 28, y + 52, width=cw - 56, pct=pct)
        y += 82
        if index < len(rows) - 1:
            d.line([cx + 28, y - 18, cx + cw - 28, y - 18], fill=LINE, width=1)

    img.save(OUT, optimize=True)
    print(f"[done] {OUT} ({OUT.stat().st_size // 1024}KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
