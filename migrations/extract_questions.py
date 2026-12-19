"""Matnli PDF (mock/kitob)lardan haqiqiy savollarni ajratib QuestionBank'ga yuklash.

Skan (rasm) PDF'lar o'tkazib yuboriladi (OCR yo'q). Faqat matn ajraladigan fayllar.

Ishga tushirish:
    venv/Scripts/python.exe -m migrations.extract_questions
"""
import asyncio
import glob
import os
import re
import sys

import fitz  # PyMuPDF
from sqlalchemy import delete, func, select

from bot.database import SessionLocal, QuestionBank

FOLDER = "mavzularboyicha"

# Matn ajraladigan fayllar (skan IDC kitoblar va skan smenalar o'tkaziladi)
SKIP_SUBSTR = ("IDC", "2-smena (Rustambek", "25-May 1-smena")

# Sarlavha/futer shovqini
NOISE = re.compile(r"Sayxun Team|Guliston Academy|t/me|@GeoMath|\+998|Azizbek|Sanjar|"
                   r"Rustambek|oqiw|o'quv markazi|Team\s*LC", re.I)

Q_START = re.compile(r"^\s*(\d{1,3})[.)]\s+(.*)")
BALL = re.compile(r"\[\s*(\d[.,]\d)\s*ball\s*\]", re.I)
OPT = re.compile(r"^\s*([ABCD])\s*[).]\s*")


def clean(s: str) -> str:
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()


def parse_pdf(path):
    """PDF → [ {number, stem, full_text, ball, page}, ... ]"""
    doc = fitz.open(path)
    # (satr, sahifa) juftliklari
    lines = []
    for pno in range(doc.page_count):
        for ln in doc[pno].get_text().split("\n"):
            lines.append((ln, pno))
    doc.close()

    # shovqin satrlarini olib tashlaymiz
    lines = [(ln, p) for (ln, p) in lines if not NOISE.search(ln)]

    blocks = []
    cur = None
    for ln, pno in lines:
        m = Q_START.match(ln)
        # yangi savol boshlanishi (raqam + nuqta + matn, lekin variant emas)
        if m and not OPT.match(ln):
            if cur:
                blocks.append(cur)
            cur = {"number": int(m.group(1)), "lines": [m.group(2)], "page": pno}
        elif cur is not None:
            cur["lines"].append(ln)
    if cur:
        blocks.append(cur)

    out = []
    for b in blocks:
        full = clean("\n".join(b["lines"]))
        if len(full) < 12:
            continue
        # variantlar bormi?
        has_opts = len(re.findall(r"(?m)^\s*[ABCD]\s*[).]", full)) >= 2
        # stem — birinchi variantgacha
        mopt = re.search(r"(?m)^\s*A\s*[).]", full)
        stem = clean(full[:mopt.start()]) if mopt else full
        stem = re.sub(r"\[\s*\d[.,]\d\s*ball\s*\]", "", stem).strip()
        if len(stem) < 8:
            continue
        ball = None
        mb = BALL.search(full)
        if mb:
            ball = mb.group(1).replace(".", ",") + " ball"
        out.append({
            "number": b["number"], "stem": stem[:1500], "full_text": full[:3000],
            "ball": ball, "page": b["page"], "has_opts": has_opts,
        })
    return out


def norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9а-я]", "", s.lower())[:70]


async def run():
    files = sorted(glob.glob(os.path.join(FOLDER, "*.pdf")))
    files = [f for f in files if not any(s in os.path.basename(f) for s in SKIP_SUBSTR)]
    if not files:
        print("PDF topilmadi."); sys.exit(1)

    async with SessionLocal() as s:
        await s.execute(delete(QuestionBank))
        await s.commit()

        seen = set()
        total = 0
        for f in files:
            name = os.path.basename(f)
            try:
                qs = parse_pdf(f)
            except Exception as e:
                print(f"XATO {name}: {e}"); continue
            added = 0
            for q in qs:
                # sifat filtri: variantli yoki yetarlicha uzun matnli
                if not q["has_opts"] and len(q["stem"]) < 40:
                    continue
                k = norm_key(q["stem"])
                if len(k) < 10 or k in seen:
                    continue
                seen.add(k)
                s.add(QuestionBank(
                    source=name[:120], page=q["page"], number=q["number"],
                    stem=q["stem"], full_text=q["full_text"], difficulty_ball=q["ball"],
                ))
                added += 1
            await s.commit()
            total += added
            print(f"  {added:5} savol  ←  {name[:50]}")

        n = (await s.execute(select(func.count()).select_from(QuestionBank))).scalar()
        print(f"\nJami QuestionBank: {n} ta savol")


if __name__ == "__main__":
    asyncio.run(run())
