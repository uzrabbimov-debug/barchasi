# -*- coding: utf-8 -*-
r"""Savol matnidan «[1,3 ball]» kabi ball belgilarini olib tashlaydi.

NEGA: manba testlarida har savolning qiymati qavs ichida yozilgan
(«[1,3 ball]», «2.2 ball»). Bu imtihon varaqasining bo'lagi, savolning
mazmuniga kirmaydi va bankda keraksiz — foydalanuvchi talabi (2026-08-14).

Belgi `latex_body` da LaTeX shaklida turadi (`[$1{,}3$ ball]`), shuning
uchun BOSILGAN RASMDA ham ko'rinadi — tuzatgandan keyin qayta render
qilinadi.

MATEMATIKAGA TEGILMAYDI: u yerda «ball» savolning MAZMUNI («… matematika
(3,1 ball), ingliz tili (2,1 ball) …» — abituriyent ballari haqidagi
masala). Shuning uchun filtr `subject_id = 4` bilan cheklangan va faqat
uch aniq shaklni oladi:

    [$1{,}3$ ball]        qavs ichida (istalgan joyda)
    $2.2$ ball            matn OXIRIDA
    $1{,}5$ ball javob:   javob chizig'i oldidan

    python migrations/ball_belgisini_olib_tashlash.py         # ko'rsatadi
    python migrations/ball_belgisini_olib_tashlash.py --yoz   # tuzatadi
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import render as R                 # noqa: E402
import subject as S                # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Son: `$1{,}3$`, `$2.2$` yoki oddiy `1,3`.
_SON = r"(?:\$\s*\d+(?:\{,\}|[.,])?\d*\s*\$|\d+(?:[.,]\d+)?)"
NAQSHLAR = (
    re.compile(rf"\[\s*{_SON}\s*ball\s*\]", re.IGNORECASE),          # qavsli
    re.compile(rf"{_SON}\s*ball\b(?=\s*(?:ja[vb]ob\s*:))", re.IGNORECASE),
    re.compile(rf"{_SON}\s*ball\s*$", re.IGNORECASE | re.MULTILINE),  # oxirida
)


def tozala(matn: str) -> str:
    s = matn
    for n in NAQSHLAR:
        s = n.sub("", s)
    # Belgi olib tashlangach qolgan ortiqcha bo'shliqlar.
    s = re.sub(r"[ \t]{2,}", " ", s)
    return "\n".join(q.rstrip() for q in s.splitlines())


def yugur(yoz: bool) -> int:
    # Konsol kodlash sahifasi (cp1251) `℃` kabi belgilarni ko'tarmaydi —
    # hisobot shu sababdan yiqilmasin.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = xato = 0
    try:
        rows = conn.execute(
            "SELECT id, subject_id, latex_body, stem_text, image_path"
            "  FROM question_bank_v2"
            " WHERE subject_id = 4"
            "   AND (latex_body LIKE '%ball%' OR stem_text LIKE '%ball%')"
        ).fetchall()
        for r in rows:
            lb, st = r["latex_body"] or "", r["stem_text"] or ""
            yangi_lb, yangi_st = tozala(lb), tozala(st)
            if yangi_lb == lb and yangi_st == st:
                continue
            n += 1
            if n <= 8 or not yoz:
                print(f"  {r['id']:>7}  {yangi_st[-80:]!r}")
            if not yoz:
                continue
            conn.execute(
                "UPDATE question_bank_v2 SET latex_body = ?, stem_text = ?"
                " WHERE id = ?", (yangi_lb, yangi_st, r["id"]))
            if yangi_lb != lb:
                # Rasm ham qayta chiqariladi — aks holda bazadagi matn toza,
                # foydalanuvchi ko'radigan rasmda ball belgisi qolardi.
                try:
                    R.render_question(
                        yangi_lb, ILDIZ / (r["image_path"] or ""),
                        subject_code=S.FANLAR[r["subject_id"]].code)
                except Exception as e:                       # noqa: BLE001
                    xato += 1
                    print(f"          RENDER XATO: {type(e).__name__}: {e}")
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nTozalandi: {n}, render xatosi: {xato}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 1 if xato else 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
