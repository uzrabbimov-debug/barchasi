"""Katta (mavzu) video uchun misollar varaqasi — PNG.

Mavzuning BARCHA usul turlari qism mavzular bo'yicha guruhlanadi; har biri uchun
kod, nomi, formula shabloni va namunaviy misol chiqadi. Mutaxassis video yozayotganda
ekranga qo'yish yoki muqova sifatida ishlatish uchun.

    python tools/video/make_video_poster.py --topic 170
    python tools/video/make_video_poster.py --topic 183 --out data/posters/qkf.png
"""
from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "ai_ustoz.db"
FONT_DIR = Path("C:/Windows/Fonts")

# brand/BRAND.md palitrasi
INDIGO = (81, 69, 229)
INDIGO_LT = (99, 102, 241)
TEAL = (6, 182, 212)
GOLD = (251, 191, 36)
NAVY = (30, 27, 75)
GRAY = (100, 116, 139)
BG = (248, 250, 252)
CARD = (255, 255, 255)
LINE = (226, 232, 240)

W = 1680
MARGIN = 48
GAP = 40
COL_W = (W - 2 * MARGIN - GAP) // 2
PAD = 18


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


F_TITLE = _font("arialbd.ttf", 44)
F_SUB = _font("arial.ttf", 21)
F_BADGE = _font("arialbd.ttf", 19)
F_GROUP = _font("arialbd.ttf", 24)
F_NAME = _font("arialbd.ttf", 20)
F_CODE = _font("arialbd.ttf", 16)
# Matn/formula shriftlari — Arial Unicode MS: ⇒ ∈ − · ² belgilarini qamraydi
# (oddiy arial.ttf da ular bo'sh kvadrat bo'lib chiqadi).
F_BODY = _font("ARIALUNI.TTF", 18)
F_SMALL = _font("ARIALUNI.TTF", 16)

_MEASURE = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def wrap(text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """So'z bo'yicha o'rash. Juda uzun so'z bo'lsa — harflab bo'linadi."""
    lines: list[str] = []
    for para in (text or "").split("\n"):
        cur = ""
        for word in para.split():
            probe = f"{cur} {word}".strip()
            if _MEASURE.textlength(probe, font=font) <= max_w:
                cur = probe
                continue
            if cur:
                lines.append(cur)
            while _MEASURE.textlength(word, font=font) > max_w:
                cut = len(word)
                while cut > 1 and _MEASURE.textlength(word[:cut], font=font) > max_w:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            cur = word
        lines.append(cur)
    return lines


def split_sample(sample: str) -> tuple[str, str]:
    """`sample_solved` dan savol va javobni ajratadi (Yechim tashlab yuboriladi)."""
    if not sample:
        return "", ""
    q = re.search(r"Savol:\s*(.*?)(?=\s*Yechim:|\s*Javob:|$)", sample, re.S)
    a = re.search(r"Javob:\s*(.*)$", sample, re.S)
    return (q.group(1).strip() if q else sample.strip()), (a.group(1).strip() if a else "")


class Card:
    """Bitta usul turi kartochkasi — avval o'lchanadi, keyin chiziladi."""

    def __init__(self, code: str, name: str, template: str, sample: str, difficulty: str):
        self.code = code
        self.difficulty = (difficulty or "").strip()
        self.name_lines = wrap(name, F_NAME, COL_W - 2 * PAD - 74)
        tpl = (template or "").strip()
        self.tpl_lines = wrap(tpl, F_SMALL, COL_W - 2 * PAD) if tpl else []
        q, a = split_sample(sample)
        self.q_lines = wrap(f"Misol: {q}", F_BODY, COL_W - 2 * PAD) if q else []
        self.a_text = f"Javob: {a}" if a else ""

        h = PAD + max(len(self.name_lines) * 26, 30)
        if self.tpl_lines:
            h += 6 + len(self.tpl_lines) * 21
        if self.q_lines:
            h += 10 + len(self.q_lines) * 24
        if self.a_text:
            h += 4 + 24
        self.height = h + PAD

    def draw(self, d: ImageDraw.ImageDraw, x: int, y: int) -> int:
        d.rounded_rectangle([x, y, x + COL_W, y + self.height], 12, fill=CARD, outline=LINE, width=1)
        d.rounded_rectangle([x, y + 10, x + 4, y + self.height - 10], 2, fill=INDIGO_LT)

        cy = y + PAD
        chip_w = int(_MEASURE.textlength(self.code, font=F_CODE)) + 18
        d.rounded_rectangle([x + PAD, cy, x + PAD + chip_w, cy + 24], 6, fill=INDIGO)
        d.text((x + PAD + 9, cy + 3), self.code, font=F_CODE, fill=(255, 255, 255))

        tx = x + PAD + chip_w + 12
        for i, ln in enumerate(self.name_lines):
            d.text((tx, cy + i * 26), ln, font=F_NAME, fill=NAVY)
        cy += max(len(self.name_lines) * 26, 30)

        if self.tpl_lines:
            cy += 6
            for ln in self.tpl_lines:
                d.text((x + PAD, cy), ln, font=F_SMALL, fill=TEAL)
                cy += 21

        if self.q_lines:
            cy += 10
            for ln in self.q_lines:
                d.text((x + PAD, cy), ln, font=F_BODY, fill=(51, 65, 85))
                cy += 24

        if self.a_text:
            cy += 4
            d.text((x + PAD, cy), self.a_text, font=F_BODY, fill=INDIGO)

        return y + self.height


class GroupHeader:
    """Qism mavzu sarlavhasi."""

    def __init__(self, index: int, name: str, count: int):
        self.index = index
        self.count = count
        self.lines = wrap(name, F_GROUP, COL_W - 68)
        self.height = max(len(self.lines) * 30, 34) + 26

    def draw(self, d: ImageDraw.ImageDraw, x: int, y: int) -> int:
        d.ellipse([x, y + 2, x + 34, y + 36], fill=GOLD)
        d.text((x + 12, y + 6), str(self.index), font=F_BADGE, fill=NAVY)
        for i, ln in enumerate(self.lines):
            d.text((x + 46, y + i * 30), ln, font=F_GROUP, fill=NAVY)
        by = y + max(len(self.lines) * 30, 34) + 4
        d.text((x + 46, by), f"{self.count} ta usul", font=F_SMALL, fill=GRAY)
        d.line([x, by + 22, x + COL_W, by + 22], fill=LINE, width=2)
        return y + self.height


def load(topic_id: int):
    con = sqlite3.connect(DB_PATH)
    topic = con.execute(
        'SELECT name_uz_lat, icon, section_no, "order" FROM topics WHERE id = ?', (topic_id,)
    ).fetchone()
    if not topic:
        raise SystemExit(f"Mavzu topilmadi: {topic_id}")

    subs = con.execute(
        'SELECT id, name FROM subtopics WHERE topic_id = ? ORDER BY "order", id', (topic_id,)
    ).fetchall()
    groups = []
    for sub_no, (sub_id, sub_name) in enumerate(subs, start=1):
        methods = con.execute(
            'SELECT name, canonical_template, sample_solved, difficulty FROM method_types '
            'WHERE subtopic_id = ? ORDER BY "order", id',
            (sub_id,),
        ).fetchall()
        if methods:
            groups.append((sub_no, sub_name, methods))
    con.close()
    return topic, groups


def build(topic_id: int, out: Path) -> Path:
    (name, _icon, section_no, order), groups = load(topic_id)

    blocks: list[list] = []
    total_methods = 0
    for sub_no, sub_name, methods in groups:
        col: list = [GroupHeader(sub_no, sub_name, len(methods))]
        for m_no, (m_name, tpl, sample, diff) in enumerate(methods, start=1):
            code = f"{section_no}-{order}-{sub_no}-{m_no}"
            col.append(Card(code, m_name, tpl, sample, diff))
            total_methods += 1
        blocks.append(col)

    # Guruhlarni ikki ustunga muvozanatli taqsimlash (guruh bo'linmaydi)
    heights = [sum(b.height + 14 for b in g) for g in blocks]
    target = sum(heights) / 2
    left, right, acc = [], [], 0.0
    for g, h in zip(blocks, heights):
        if acc + h / 2 <= target or not left:
            left.append(g)
            acc += h
        else:
            right.append(g)

    def col_height(cols) -> int:
        return sum(b.height + 14 for g in cols for b in g) + 30 * len(cols)

    head_h = 176
    foot_h = 64
    body_h = max(col_height(left), col_height(right))
    H = head_h + body_h + foot_h + MARGIN

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Sarlavha — gradient band
    for y in range(head_h):
        t = y / head_h
        d.line([0, y, W, y], fill=(
            int(INDIGO_LT[0] + (TEAL[0] - INDIGO_LT[0]) * t),
            int(INDIGO_LT[1] + (TEAL[1] - INDIGO_LT[1]) * t),
            int(INDIGO_LT[2] + (TEAL[2] - INDIGO_LT[2]) * t),
        ))
    d.text((MARGIN, 30), f"{section_no}-bo'lim  ·  {order}-mavzu", font=F_SUB, fill=(226, 232, 255))
    for i, ln in enumerate(wrap(name, F_TITLE, W - 2 * MARGIN - 340)):
        d.text((MARGIN, 60 + i * 50), ln, font=F_TITLE, fill=(255, 255, 255))
    badge = f"{len(groups)} qism mavzu   ·   {total_methods} usul turi"
    bw = int(_MEASURE.textlength(badge, font=F_BADGE)) + 36
    d.rounded_rectangle([W - MARGIN - bw, 36, W - MARGIN, 76], 20, outline=(255, 255, 255), width=2)
    d.text((W - MARGIN - bw + 18, 47), badge, font=F_BADGE, fill=(255, 255, 255))
    cap = "Katta video — mavzu bo'yicha to'liq qamrov"
    d.text((W - MARGIN - _MEASURE.textlength(cap, font=F_SMALL), 92), cap,
           font=F_SMALL, fill=(226, 232, 255))

    for cols, x in ((left, MARGIN), (right, MARGIN + COL_W + GAP)):
        y = head_h + 32
        for g in cols:
            for b in g:
                y = b.draw(d, x, y) + 14
            y += 30

    fy = H - foot_h + 8
    d.line([MARGIN, fy - 12, W - MARGIN, fy - 12], fill=LINE, width=2)
    d.text((MARGIN, fy), "Uzzehn · Milliy Sertifikat matematika", font=F_BADGE, fill=INDIGO)
    right_txt = f"Mavzu ID {topic_id} · misol kodi: bo'lim-mavzu-qism-usul"
    d.text((W - MARGIN - _MEASURE.textlength(right_txt, font=F_SMALL), fy + 3),
           right_txt, font=F_SMALL, fill=GRAY)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--topic", type=int, default=170, help="Mavzu ID (default: 170 — 1-mavzu)")
    p.add_argument("--out", type=Path, default=None)
    a = p.parse_args()
    dest = a.out or ROOT / "data" / "posters" / f"topic-{a.topic}.png"
    path = build(a.topic, dest)
    print(f"OK: {path}  ({path.stat().st_size // 1024} KB)")
