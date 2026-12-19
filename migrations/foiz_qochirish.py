# -*- coding: utf-8 -*-
r"""`latex_body` dagi qochirilmagan `%` ni tuzatib savolni qayta render qiladi.

NEGA: LaTeX da `%` — izoh belgisi. Variantlar jadvali ikki ustunli bo'lgani
uchun bitta yalang'och `%` butun bir variantni yo'q qiladi:

    A) $60 %$ & B) $30 %$ \\[1.6ex]      ->  bosilganda «A) 60» ko'rinadi
    C) $25 %$ & D) $15 %$                    B va D umuman chiqmaydi

Bu render XATOSI EMAS — xelatex muvaffaqiyatli tugaydi, savol `qc_passed`
bo'lib toza ko'rinadi va nuqson faqat BOSILGAN RASMDA sezildi.
`grafikli-masala` agenti topdi.

DIQQAT — qator OXIRIDAGI `%` ga TEGILMAYDI: u LaTeX ning standart idiomi
(`\resizebox{\linewidth}{!}{%`) va matematika korpusining TikZ chizmalarida
qonuniy ishlatiladi. Dastlab u ham nuqson deb hisoblangan edi; tekshiruvda
matematikaning 10 qatori aynan shu idiomni ishlatishi aniqlandi.

    python migrations/foiz_qochirish.py           # ko'rsatadi
    python migrations/foiz_qochirish.py --yoz     # tuzatadi va qayta render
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
ICHKI = re.compile(r"(?<!\\)%(?=.*\S)")


def _tuzat(matn: str) -> str:
    """Qator ichidagi yalang'och `%` ni `\\%` ga aylantiradi."""
    qatorlar = []
    for q in matn.splitlines():
        qatorlar.append(ICHKI.sub(r"\\%", q))
    return "\n".join(qatorlar)


def yugur(yoz: bool) -> int:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = xato = 0
    try:
        rows = conn.execute(
            "SELECT id, subject_id, latex_body, image_path"
            "  FROM question_bank_v2 WHERE latex_body LIKE '%\\%%' ESCAPE '\\'"
        ).fetchall()
        for r in rows:
            eski = r["latex_body"] or ""
            if not any(ICHKI.search(q) for q in eski.splitlines()):
                continue
            yangi = _tuzat(eski)
            n += 1
            print(f"  {r['id']:>7}  fan={r['subject_id']}")
            if not yoz:
                continue
            conn.execute("UPDATE question_bank_v2 SET latex_body = ?"
                         " WHERE id = ?", (yangi, r["id"]))
            # Rasmni ham qayta chiqaramiz — aks holda bazadagi matn to'g'ri,
            # foydalanuvchi ko'radigan rasm esa eski, buzuq holicha qoladi.
            yol = ILDIZ / (r["image_path"] or "")
            try:
                # `fan.code` («physics»), `papka()` («fizika») EMAS — ular
                # oson chalkashadi. `render.preamble()` endi ikkalasini ham
                # tushunadi va noma'lum kodda xato beradi, lekin manba
                # sifatida kodning o'zi to'g'ri.
                R.render_question(yangi, yol,
                                  subject_code=S.FANLAR[r["subject_id"]].code)
            except Exception as e:                       # noqa: BLE001
                xato += 1
                print(f"          RENDER XATO: {type(e).__name__}: {e}")
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nTuzatildi: {n}, render xatosi: {xato}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 1 if xato else 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
