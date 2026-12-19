# -*- coding: utf-8 -*-
"""Bet kolontituli savol matniga tushib, savolni KESIB qo'ygan qatorlarni topadi.

Nuqson (`tg-34` topdi, `tg-30` mustaqil tasdiqladi): PDF da bet raqami yoki
kolontitul savolning O'RTASIGA tushadi. Ajratuvchi endi uni kesadi, lekin
tuzatishdan OLDIN import qilingan qatorlarda u qolib ketgan:

    «O'zgarmas tok manbayiga ulangan yassi 44»
    «...suvni 14 min ichida qay- 6»

Savol yechib bo'lmaydi, lekin render xatosi bermaydi — shuning uchun
`qc_passed` bo'lib toza ko'rinardi va hech bir darvoza ushlamasdi.

Uch aniq shakl olinadi. Yalang'och son bilan tugagan HAR QANDAY matn EMAS:
fizikada bu qonuniy («... t,°C ρ_{0} 23 20,6 24 21,8 25 23» — jadval).
Shuning uchun sondan oldin nima turgani hal qiladi.
"""
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"

# 1) Defis bilan bo'lingan so'z + bet raqami: «qay- 6», «ion- 7».
DEFIS = re.compile(r"[^\W\d_]{2,}-\s+\d{1,3}\s*$")
# 2) Tugallanmagan jumla + bet raqami: «...ulangan yassi 44».
#    Sondan oldin KICHIK harfli so'z turibdi, ya'ni jumla uzilgan.
UZILGAN = re.compile(r"[^\W\d_A-ZА-Я]{3,}\s+\d{1,3}\s*$")
# 3) Tugagan jumla + yopishgan bet raqami: «...harakatlanadi. 41».
BET_QOLDIGI = re.compile(r"[.?!]\s+\d{1,3}\s*$")

SHAKLLAR = (("defis bilan uzilgan", DEFIS),
            ("jumla o'rtasida kesilgan", UZILGAN),
            ("bet raqami qoldig'i", BET_QOLDIGI))


def topilgan(matn: str):
    s = (matn or "").strip()
    if not s:
        return None
    for nom, naqsh in SHAKLLAR:
        if naqsh.search(s):
            return nom
    return None


def main(yoz: bool) -> int:
    con = sqlite3.connect(BAZA, timeout=120)
    con.row_factory = sqlite3.Row
    nishon = []
    for r in con.execute(
        "SELECT id, source_number, status, needs_human_reason, stem_text"
        " FROM question_bank_v2 WHERE subject_id = 4"
    ):
        nom = topilgan(r["stem_text"])
        if nom:
            nishon.append((r, nom))

    print("topildi: %d (qc_passed: %d)"
          % (len(nishon), sum(1 for r, _ in nishon if r["status"] == "qc_passed")))
    for r, nom in nishon:
        print("  [%s] %-8s %-12s %s | ...%s"
              % (r["id"], r["source_number"], r["status"], nom,
                 (r["stem_text"] or "").strip()[-58:].replace("\n", " ")))

    if not yoz:
        print("\n(quruq yurish — yozish uchun --yoz)")
        return 0

    # Ikki xil holat, ikki xil chora:
    #   `bet raqami qoldig'i` — jumla TUGAGAN, faqat raqam yopishgan.
    #     Savol butun, matnni tozalash kifoya.
    #   `defis`/`uzilgan` — matnning O'ZI yo'qolgan. Uni tiklash uchun
    #     manba beti kerak, ya'ni odam ko'rigi.
    kesildi = tozalandi = 0
    for r, nom in nishon:
        if nom == "bet raqami qoldig'i":
            yangi = re.sub(r"\s*\.?\s+\d{1,3}\s*$", "",
                           (r["stem_text"] or "").rstrip())
            # Jumla oxiridagi tinish belgisi kesilib ketmasin.
            if not yangi.endswith((".", "?", "!")):
                yangi += "."
            con.execute(
                "UPDATE question_bank_v2 SET stem_text = ? WHERE id = ?",
                (yangi, r["id"]))
            tozalandi += 1
            continue
        if r["status"] != "qc_passed":
            continue
        sabab = "; ".join(x for x in (r["needs_human_reason"], "matn kesilgan")
                          if x)
        con.execute(
            "UPDATE question_bank_v2 SET status = 'needs_human',"
            " needs_human_reason = ? WHERE id = ?", (sabab, r["id"]))
        kesildi += 1
    con.commit()
    print("\nbet raqami tozalandi: %d | needs_human ga o'tdi: %d"
          % (tozalandi, kesildi))
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--yoz" in sys.argv))
