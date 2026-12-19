# -*- coding: utf-8 -*-
"""VAUV deckidagi 2- va 3- misolni Milliy sertifikat savollariga almashtiradi.

VAUV taqdimoti bizning skriptdan chiqmagan — u tashqi vositada
yig'ilgan. Shuning uchun uni qaytadan qurmaymiz: mavjud `.pptx` ni
ochib, faqat ikkita savol slaydidagi rasmlarni almashtiramiz.
Qolgan 34 slayd, fon, kartochka, «SAVOL N» yorlig'i — hammasi
tegilmay qoladi.

    python tools/materials/vauv_misol_almash.py
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

sys.path.insert(0, str(Path(__file__).parent))
from formula_rasm import Rasmxona                    # noqa: E402
from vebinar_matematika import ILDIZ                 # noqa: E402

MANBA = Path(r"C:\Users\acer\Downloads\Matematika-vebinar-VAUV (5).pptx")
CHIQISH = ILDIZ / "brand" / "vebinar" / "Matematika-vebinar-VAUV-yangi.pptx"
FORMULA = ILDIZ / "brand" / "vebinar" / "_formula_vauv"
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# slayd raqami (1 dan) -> almashtiriladigan savol id si
ALMASH = {6: 12708, 7: 17048}

EMU_DUYM = 914400
KARTA_ONG = Emu(548640 + 11091672)     # kartochkaning o'ng cheti


def savol_oqi(qid: int) -> tuple[str, list[str]]:
    """Bazadan savol tanasi va to'rt variantni oladi."""
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    r = db.execute("select latex_body, options_json from question_bank_v2 "
                   "where id=?", (qid,)).fetchone()
    db.close()
    if not r:
        raise SystemExit("savol topilmadi: %d" % qid)
    tana = re.split(re.escape(r"\begin{tabular}"), r["latex_body"])[0]
    tana = tana.replace(r"\medskip", "").strip()
    opt = json.loads(r["options_json"])
    return tana, [opt[k] for k in "ABCD"]


def rasmlar(sl):
    """Slayddagi rasm shakllarini tartib bilan qaytaradi."""
    return [sh for sh in sl.shapes if sh.shape_type == 13]


def almashtir(sl, rx, kalitlar):
    """Savol va to'rt variant rasmini yangisiga almashtiradi.

    Eski shakllarning joyi va balandligi o'lchov sifatida olinadi —
    shunda yangi rasm ham xuddi shu qatorda, xuddi shu kattalikda
    turadi.
    """
    k_sav, k_var = kalitlar[0], kalitlar[1:]
    ras = rasmlar(sl)
    eski_sav, eski_var = ras[1], ras[2:]          # ras[0] — fon rasmi
    yozuv = [sh for sh in sl.shapes if sh.shape_type == 17]

    # ── savol qatori: tabiiy o'lchamda, eski qator markazida ────
    chap = eski_sav.left
    markaz = int(eski_sav.top) + int(eski_sav.height) // 2
    en_max = KARTA_ONG - chap - Emu(int(0.4 * EMU_DUYM))
    w_in, h_in = rx.olcham[k_sav]
    en, bal = Emu(int(w_in * EMU_DUYM)), Emu(int(h_in * EMU_DUYM))
    if en > en_max:                               # sig'masa — enga qisamiz
        en, bal = en_max, Emu(int(int(en_max) * h_in / w_in))
    ust = Emu(markaz - int(bal) // 2)
    sl.shapes.add_picture(str(rx.yol(k_sav)), chap, ust, en, bal)
    eski_sav._element.getparent().remove(eski_sav._element)

    # ── to'rt variant: kenglikni qayta hisoblab, qatorni markazlaymiz ──
    v_markaz = int(eski_var[0].top) + int(eski_var[0].height) // 2
    yorliq_en = yozuv[0].width
    oraliq = Emu(int(0.22 * EMU_DUYM))            # variantlar orasi
    enlar, ballar = [], []
    for k in k_var:
        w_in, h_in = rx.olcham[k]
        enlar.append(Emu(int(w_in * EMU_DUYM)))
        ballar.append(Emu(int(h_in * EMU_DUYM)))
    v_bal = max(int(b) for b in ballar)
    jami = sum(int(e) for e in enlar) + 4 * int(yorliq_en) + 3 * int(oraliq)
    x = Emu(int((sl.part.package.presentation_part.presentation.slide_width
                 - jami) / 2))
    y_bal = int(yozuv[0].height)
    for i in range(4):
        yozuv[i].left = x
        yozuv[i].top = Emu(v_markaz - y_bal // 2)
        x = Emu(int(x) + int(yorliq_en))
        sl.shapes.add_picture(str(rx.yol(k_var[i])), x,
                              Emu(v_markaz - int(ballar[i]) // 2),
                              enlar[i], ballar[i])
        eski_var[i]._element.getparent().remove(eski_var[i]._element)
        x = Emu(int(x) + int(enlar[i]) + int(oraliq))


def qur() -> None:
    prs = Presentation(str(MANBA))
    rx = Rasmxona(FORMULA)

    buyurtma = {}
    for slayd, qid in ALMASH.items():
        tana, var = savol_oqi(qid)
        buyurtma[slayd] = [rx.qosh(tana, pt=33, en_pt=742)] + \
                          [rx.qosh(v, pt=33, en_pt=340) for v in var]
    rx.yasa()
    print("formula bo'laklari:", len(rx.buyurtma))

    for slayd, kalitlar in buyurtma.items():
        almashtir(prs.slides[slayd - 1], rx, kalitlar)
        print("almashtirildi: %d-slayd -> id %d" % (slayd, ALMASH[slayd]))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(CHIQISH))
    print("%s — %d slayd, %.0f KB" % (
        CHIQISH.name, len(prs.slides._sldIdLst),
        CHIQISH.stat().st_size / 1024))


if __name__ == "__main__":
    qur()
