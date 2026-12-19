# -*- coding: utf-8 -*-
"""Savol chizmasining ANIQ koordinatalarini PDF vektoridan o'qiydi.

9-band: grafikning qiyaligi ko'z bilan chamalanmaydi -- haqiqiy
nuqtalar faqat originalning o'zidan olinadi. Bu kitobdagi chizmalar
vektor (pgfplots/TikZ), demak nuqtalar PDF ichida aniq turibdi.

Chiqish PDF koordinatasida emas, GRAFIK koordinatasida beriladi:
o'q yorliqlaridagi sonlar (`0 10 20 30`) va ularning piksel joyi
bo'yicha masshtab tiklanadi, so'ng har bir siniq chiziq shu
masshtabda ko'rsatiladi.

    venv/Scripts/python.exe tools/qbank/nurmatov_chizma.py 2 2
"""
from __future__ import annotations

import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nurmatov_ajrat import (MANBA, _chizma_qutilar, _qatorlar,   # noqa: E402
                            _yaqin, YORLIQ_CHETI)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _son(matn):
    t = matn.replace(",", ".").replace("−", "-").strip()
    try:
        return float(t)
    except ValueError:
        return None


def _olcham(yorliqlar, oq: int):
    """O'q raqamlaridan masshtabni tiklaydi.

    `oq`: 0 -- x (gorizontal), 1 -- y (vertikal). Raqam yorliqlari
    o'q bo'ylab bir qatorda tizilgan bo'ladi; ularning joyi va
    qiymati orasidagi bog'liqlikdan `piksel -> qiymat` chiziqli
    almashtirishi topiladi. Ikki xil qiymat topilmasa -- None,
    ya'ni masshtab TIKLANMADI (taxmin qilinmaydi).
    """
    nuqtalar = []
    for y in yorliqlar:
        q = _son(y["matn"])
        if q is None:
            continue
        nuqtalar.append((y["x"] if oq == 0 else y["y"], q))
    if len(nuqtalar) < 2:
        return None
    # Eng chetki ikki nuqta bo'yicha koeffitsiyent
    nuqtalar.sort()
    (p1, q1), (p2, q2) = nuqtalar[0], nuqtalar[-1]
    if p2 == p1 or q2 == q1:
        return None
    k = (q2 - q1) / (p2 - p1)
    return lambda p: q1 + k * (p - p1)


def bet_chizma(bet_raqami: int, savol_raqami=None):
    d = fitz.open(MANBA)
    bet = d[bet_raqami - 1]
    qutilar = _chizma_qutilar(bet)
    qatorlar = _qatorlar(bet)

    for k, quti in enumerate(qutilar):
        print("\n=== %d-bet, %d-chizma  quti=%s ==="
              % (bet_raqami, k + 1, [round(v, 1) for v in quti]))
        yorliqlar = [{"matn": q["matn"], "x": q["bbox"][0],
                      "y": q["bbox"][1]}
                     for q in qatorlar
                     if _yaqin(quti, q["bbox"], YORLIQ_CHETI)]
        print("  yorliqlar:", " ".join(y["matn"] for y in yorliqlar))

        for y in yorliqlar:
            print("     «%s» x=%.1f y=%.1f" % (y["matn"], y["x"], y["y"]))

        print("  yo'llar (PDF koordinatasi, y pastga o'sadi):")
        for yol in bet.get_drawings():
            r = tuple(fitz.Rect(yol["rect"]))
            if not _yaqin(quti, r, 1.0):
                continue
            for amal in yol["items"]:
                turi = amal[0]
                if turi == "l":
                    a, b = amal[1], amal[2]
                    print("     chiziq (%.1f,%.1f) -> (%.1f,%.1f)"
                          % (a.x, a.y, b.x, b.y))
                elif turi == "c":
                    p = amal[1:]
                    print("     egri  " + " ".join(
                        "(%.1f,%.1f)" % (t.x, t.y) for t in p))
                elif turi == "re":
                    q = fitz.Rect(amal[1])
                    print("     to'rtburchak (%.1f,%.1f)-(%.1f,%.1f)"
                          % (q.x0, q.y0, q.x1, q.y1))


if __name__ == "__main__":
    bet_chizma(int(sys.argv[1]),
               int(sys.argv[2]) if len(sys.argv) > 2 else None)
