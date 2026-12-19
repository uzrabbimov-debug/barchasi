# -*- coding: utf-8 -*-
"""Faza 1 da render bo'lmagan fizika TikZ savollarini tiklaydi (Faza 5).

Faza 1 (poydevor tozalash) 15 ta fizika savolini `needs_human` ga qo'ygan
edi, sababi: ular `materials/tikz/fizika.tex` makroslaridan foydalanadi
(`\\grafikXT`, `\\daryo`, `\\bosqichlar` …), o'sha paytda esa render
preambulasi faqat matematika uchun yozilgan bitta global konstanta edi.

Faza 5 da `render.preamble(subject_code)` paydo bo'ldi va fizika uchun uch
qatlamni yuklaydi: `umumiy.tex` (ranglar, `\\shakl`) -> `asosiy.tex`
(TikZ uslublari) -> `fizika.tex`. Endi ular render bo'ladi.

Bu skript o'shalarni render qilib `qc_passed` ga qaytaradi.
Faqat `needs_human_reason` i «Render Faza 5» bilan boshlanadigan
qatorlarga tegadi — boshqa `needs_human` sabablariga tegilmaydi.

    python migrations/fizika_tikz_render.py            # quruq yurish (render bilan)
    python migrations/fizika_tikz_render.py --apply
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB_PREFIKS = "Render Faza 5"


def bajar(yoz: bool) -> dict:
    import render as R
    import subject as S

    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    n = {"topildi": 0, "ok": 0, "xato": 0, "xatolar": []}
    try:
        rows = conn.execute(
            """SELECT id, subject_id, latex_body FROM question_bank_v2
                WHERE status = 'needs_human'
                  AND needs_human_reason LIKE ? || '%'
                ORDER BY id""", (SABAB_PREFIKS,)).fetchall()
        n["topildi"] = len(rows)

        for r in rows:
            fan = S.fan(r["subject_id"])
            nishon = S.image_dir(r["subject_id"]) / f"tikz_{r['id']}.jpg"
            try:
                info = R.render_question(
                    r["latex_body"],
                    nishon if yoz else nishon.with_suffix(".sinov"),
                    subject_code=fan.code)
                n["ok"] += 1
            except Exception as e:                       # noqa: BLE001
                n["xato"] += 1
                n["xatolar"].append(f"id={r['id']}: {type(e).__name__}: {str(e)[:110]}")
                continue
            finally:
                if not yoz:
                    sinov = nishon.with_suffix(".sinov")
                    if sinov.exists():
                        sinov.unlink()

            if yoz:
                conn.execute(
                    """UPDATE question_bank_v2
                          SET image_path = ?, image_width = ?, image_height = ?,
                              status = 'qc_passed', needs_human_reason = NULL
                        WHERE id = ?""",
                    (str(nishon.relative_to(ILDIZ)).replace("\\", "/"),
                     info["width"], info["height"], r["id"]))
        if yoz:
            conn.commit()
        return n
    finally:
        conn.close()


def main() -> int:
    p = argparse.ArgumentParser(description="Fizika TikZ savollarini render qilish")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()

    n = bajar(a.apply)
    print("Rejim:", "BAJARILDI" if a.apply else "quruq yurish (render sinovi bilan)")
    print(f"  topildi : {n['topildi']}")
    print(f"  render  : {n['ok']} ok / {n['xato']} xato")
    for x in n["xatolar"][:10]:
        print(f"    ! {x}")
    return 1 if n["xato"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
