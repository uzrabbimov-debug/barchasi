# -*- coding: utf-8 -*-
r"""Savol matni va variantlaridan begona bo'laklarni olib tashlaydi.

Foydalanuvchi 2026-08-14 da uch misol ko'rsatdi va ular ikki NUQSON SINFINI
ochdi (ikkalasi ham PDF korpusida, DOCX yo'lida bu chegaralar bor edi):

1. VARAQA KO'RSATMASI savol matniga yopishgan:
       «… aniqlang. Diqqat! Javoblaringizni javoblar varaqasiga ko'chirib
        yozing. Y-1–bitta to'g'ri javob …»
   Bu qog'oz imtihon varaqasiga tegishli, savolning mazmuniga emas.
   (`Milliy sertifikat 9 (j.b)` va `15 (j.b)` ning 45-savollari.)

2. OXIRGI VARIANT keyingi bo'limni yutgan:
       D) «0,2 Topshiriqlar (33-35) va javob variant (A-F) larni o'zaro
           to'g'ri moslashtiring. Rasmda ikkita m1=2kg va m2=3kg …»
   PDF ajratuvchisida variantni kesuvchi chegara umuman yo'q edi.
   (`Milliy sertifikat 15 (j.b)` ning 32-savoli.)

Ajratuvchilar tuzatildi, bu skript esa ALLAQACHON saqlangan qatorlarni
tozalaydi va rasmni qayta chiqaradi (aks holda bazadagi matn toza,
foydalanuvchi ko'radigan rasm eski holicha qolardi).

    python migrations/savol_matnini_tozalash.py         # ko'rsatadi
    python migrations/savol_matnini_tozalash.py --yoz   # tuzatadi
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D          # noqa: E402
import fizika_latex as FL         # noqa: E402
import pdf_extract as P           # noqa: E402
import render as R                # noqa: E402
import subject as S               # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Skanerlashda topilgan boshqa begona bo'laklar. Hammasi matn OXIRIDA yoki
# aniq belgili — savol mazmuniga tegmaydi.
BEGONA = (
    # Muallif/kanal imzosi: «Tuzuvchi: Doniyor Ergashev @Fiziklar777»,
    # variant qiymatiga yopishgan «0 @FizikaTrend».
    re.compile(r"\s*Tuzuvchi\s*:[\s\S]*$", re.IGNORECASE),
    re.compile(r"\s*@[A-Za-z_]\w{3,}\s*"),
    # Qog'oz varaqasidagi bo'sh javob o'rni: «… qancha? Javob a) b)».
    # Faqat OXIRIDA va faqat mazmunsiz qolgan shaklda.
    re.compile(r"(?:\s*Javob\s*[a-d]?\s*\)?)+\s*$", re.IGNORECASE),
    # Bet kolontituli. `pdf_extract` endi TAKRORLANUVCHI qatorlarni
    # o'zi kesadi, lekin matn qatlamida kolontitul savol matni bilan
    # BITTA qatorga qo'shilib ketgan holatlar qoladi (`elektr qarshiliklar`
    # da 7 ta). Ular manba-aniq, shuning uchun ochiq ro'yxat sifatida.
    re.compile(r"\s*FIZIKA\s+Umar\s+Rasulov\s*", re.IGNORECASE),
    # Muallif imzosi HARFLARI PROBEL bilan yozilgan:
    #   «12 | FIZIKA A S A D B E K B O B O M I R Z A Y E V … MAXSUS BAZA»
    # Bunday yozuv hech qanday oddiy so'z naqshiga tushmaydi, lekin
    # ketma-ket 6+ yakka bosh harf matnda hech qachon uchramaydi.
    re.compile(r"\s*\|?\s*FIZIKA(?:\s+[A-Z']){6,}[^\n]*", re.IGNORECASE),
)


def _begonani_kes(s: str) -> str:
    for naqsh in BEGONA:
        s = naqsh.sub(" ", s)
    return re.sub(r"\s{2,}", " ", s).strip()


# `\shakl{...}` yoki yalang'och `\begin{tikzpicture}...\end{tikzpicture}`.
CHIZMA = re.compile(
    r"\\shakl\{.*\}|\\begin\{tikzpicture\}.*\\end\{tikzpicture\}", re.S)


def _chizmani_ol(latex_body: str) -> str | None:
    """Mavjud `latex_body` dan chizma blokini ajratib oladi."""
    m = CHIZMA.search(latex_body or "")
    return m.group(0) if m else None


def _variantlarni_tozala(o: dict) -> tuple[dict, bool]:
    yangi, ozgardi = {}, False
    for h, v in o.items():
        v = v or ""
        m = D.VARIANT_CHEK.search(v)
        if m:
            v, ozgardi = v[:m.start()].strip(" .;"), True
        tozalangan = _begonani_kes(v)
        if tozalangan != v:
            v, ozgardi = tozalangan, True
        yangi[h] = v
    return yangi, ozgardi


def yugur(yoz: bool) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = xato = 0
    try:
        rows = conn.execute(
            "SELECT id, subject_id, latex_body, stem_text, options_json,"
            "       image_path FROM question_bank_v2 WHERE subject_id = 4"
        ).fetchall()
        for r in rows:
            stem = _begonani_kes(
                P.VARAQA_KORSATMASI.sub("", r["stem_text"] or ""))
            try:
                o = json.loads(r["options_json"] or "{}")
            except (TypeError, ValueError):
                o = {}
            o_yangi, o_ozgardi = (_variantlarni_tozala(o)
                                  if isinstance(o, dict) else (o, False))
            if stem == (r["stem_text"] or "").strip() and not o_ozgardi:
                continue
            n += 1
            # `latex_body` matndan qayta quriladi: variantlar jadvali ham
            # yangilanishi kerak, faqat ko'rsatmani kesish yetarli emas.
            # CHIZMA SAQLANISHI SHART — birinchi variantda u tushib qolgan
            # va `circuitikz` da chizilgan 5 ta zanjir yo'qolgan edi
            # (`tikz_bor` darvozasi ushladi).
            tikz = _chizmani_ol(r["latex_body"] or "")
            yangi_lb = FL.savol_latex(stem, o_yangi or None, tikz)
            print(f"  {r['id']:>7}  {stem[-70:]!r}")
            if not yoz:
                continue
            conn.execute(
                "UPDATE question_bank_v2"
                "   SET stem_text = ?, options_json = ?, latex_body = ?"
                " WHERE id = ?",
                (stem, json.dumps(o_yangi, ensure_ascii=False), yangi_lb,
                 r["id"]))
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
