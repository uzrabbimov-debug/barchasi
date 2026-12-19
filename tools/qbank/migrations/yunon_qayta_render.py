# -*- coding: utf-8 -*-
"""Matn rejimida yunon/kirill harfi bo'lgan fizika savollarini qayta render qiladi.

NEGA: Latin Modern shriftida yunon glifi yo'q va xelatex matn rejimidagi
`Ω`, `π`, `α`, `μ` ni JIMGINA tashlab ketadi — xato bermaydi, darvoza
ushlamaydi. `R = 5 Ω` rasmda `R = 5` bo'lib chiqadi va savol ma'nosini
yo'qotadi (`chizma-1` va `chizma-2` mustaqil topdi, tajribada
tasdiqlandi).

`render.py` preambulasiga (FAQAT fizika uchun) `newunicodechar` xaritasi
qo'shildi. Bu vosita esa zararlangan qatorlarning RASMINI qayta yaratadi
— matn o'zgarmaydi, faqat rasm to'g'ri bo'ladi.

Matematikaga TEGMAYDI: o'lchandi, matematika korpusida bunday qator
NOLTA va uning preambulasi bayt-baytiga o'zgarishsiz qoldi.

    python tools/qbank/migrations/yunon_qayta_render.py            # sanaydi
    python tools/qbank/migrations/yunon_qayta_render.py --yoz      # render
    python tools/qbank/migrations/yunon_qayta_render.py --yoz --chek 200
"""
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import render as R  # noqa: E402

BAZA = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"

MATEMATIK = re.compile(r"\$[^$]*\$|\\\([^)]*\\\)", re.DOTALL)
CHIZMA = re.compile(
    r"\\begin\{(?:tikzpicture|circuitikz)\}"
    r".*?\\end\{(?:tikzpicture|circuitikz)\}", re.DOTALL)
# Yunon (U+0391-U+03C9) va kirill (U+0400-U+04FF) dan tashqari, render
# sinovida (`scratchpad/belgi_sinov.py`) YO'QOLISHI tasdiqlangan belgilar.
# Eng muhimi `\u2219` (U+2219) \u2014 bu manbalarda ko'paytirish belgisi
# (`1,6\u221910^{-19}`) va 484 marta uchraydi.
YOQOLADI = re.compile(
    r"[\u0391-\u03c9\u0400-\u04ff"
    r"\u2130\u2113\u2219\u22c5\u2248\u2260\u2264\u2265\u2109]")


def zararlangan(latex_body: str) -> bool:
    tashqi = MATEMATIK.sub(" ", CHIZMA.sub(" ", latex_body or ""))
    return bool(YOQOLADI.search(tashqi))


def main(yoz: bool, chek: int) -> int:
    con = sqlite3.connect(BAZA, timeout=120)
    con.row_factory = sqlite3.Row
    nishon = [r for r in con.execute(
        "SELECT id, latex_body, image_path FROM question_bank_v2"
        " WHERE subject_id = 4 AND image_path IS NOT NULL")
        if zararlangan(r["latex_body"])]
    print("zararlangan fizika qatorlari:", len(nishon))
    if not yoz:
        print("(quruq yurish — render uchun --yoz)")
        return 0

    ok = xato = 0
    for i, r in enumerate(nishon[:chek], 1):
        try:
            info = R.render_question(r["latex_body"], r["image_path"],
                                     subject_code="fizika")
            con.execute(
                "UPDATE question_bank_v2 SET image_width = ?, image_height = ?"
                " WHERE id = ?", (info["width"], info["height"], r["id"]))
            # HAR QATORDAN KEYIN commit. Ilgari har 20 qatorda bir marta
            # edi va yozuv tranzaksiyasi 20 ta render (~3 daqiqa) davomida
            # OCHIQ turardi — boshqa agentlar `database is locked` olardi
            # (`tg-92` shu sababli 5 savolni yo'qotdi). Render sekin, yozuv
            # tez: tranzaksiya imkon qadar qisqa bo'lishi kerak.
            con.commit()
            ok += 1
        except Exception as e:                        # noqa: BLE001
            xato += 1
            print("  XATO id=%s: %s: %s" % (r["id"], type(e).__name__,
                                            str(e)[:90]))
        if i % 20 == 0:
            print("  ... %d/%d (ok=%d xato=%d)"
                  % (i, min(chek, len(nishon)), ok, xato), flush=True)
    con.commit()
    print("qayta render qilindi: %d | xato: %d" % (ok, xato))
    return 0


if __name__ == "__main__":
    a = sys.argv
    chek = int(a[a.index("--chek") + 1]) if "--chek" in a else 10 ** 9
    raise SystemExit(main("--yoz" in a, chek))
