# -*- coding: utf-8 -*-
"""Darslikdan tayyorlangan MCQ partiyasini bazaga yozadi.

Partiya fayli — JSON ro'yxat. Har element QISQA shaklda beriladi va bu
modul uni `store.save_question()` kutadigan to'liq shaklga aylantiradi
(LaTeX yasash, manba maydonlari, QC bayroqlari):

    {
      "kitob": "6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf",
      "bet": 35,
      "nom": 2,
      "qism_id": 725,
      "usul_id": 5298,
      "savol": "Kimlar Quyosh ma'budining o'g'illari hisoblangan?",
      "variantlar": {"A": "...", "B": "...", "C": "...", "D": "..."},
      "kalit": "A",
      "izoh": "Darslik matni: «...»",
      "sabab": "35-bet darsi ... shuning uchun ... usuli"
    }

QAT'IY QOIDA: javob ham, chalg'ituvchilar ham DARSLIK BETIDAN olinadi.
Modul buni majburlay olmaydi, lekin `izoh` maydoni bo'sh bo'lsa yozishni
rad etadi — izoh manba jumlasini keltirishi kerak va u keyinchalik
tekshirish imkonini beradi.

    python tools/qbank/tarix_darslik_yoz.py partiya.json --quruq
    python tools/qbank/tarix_darslik_yoz.py partiya.json
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_latex as TL  # noqa: E402
from store import save_question  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Kitob fayl nomi -> bankda ko'rinadigan qisqa nom.
QISQA_NOM = {
    "6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf":
        "6-sinf Qadimgi dunyo tarixi (2022)",
    "7-sinf Jahon tarixi - 2022.pdf": "7-sinf Jahon tarixi (2022)",
    "7-sinf O'zbekiston tarix - 2022.pdf": "7-sinf O'zbekiston tarixi (2022)",
    "8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf":
        "8-sinf Jahon tarixi (2024)",
    "8 uzb 2023 @Tarixchi_Usmonov.pdf": "8-sinf O'zbekiston tarixi (2023)",
    "9-sinf jahon tarixi 2024.pdf": "9-sinf Jahon tarixi (2024)",
    "9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf":
        "9-sinf O'zbekiston tarixi (2024)",
    "10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf":
        "10-sinf Jahon tarixi (2022)",
    "10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf":
        "10-sinf O'zbekiston tarixi (2022)",
    "11-sinf 11-Sinf Jahon tarixi.pdf": "11-sinf Jahon tarixi",
    "11-sinf 11-Sinf O‘zbekiston tarixi.pdf": "11-sinf O'zbekiston tarixi",
}


class PartiyaXatosi(Exception):
    pass


def _tekshir(x: dict, db: sqlite3.Connection) -> None:
    """Yozishdan OLDIN tekshiriladigan shartlar."""
    for maydon in ("kitob", "bet", "nom", "qism_id", "usul_id",
                   "savol", "variantlar", "kalit", "izoh", "sabab"):
        if not x.get(maydon):
            raise PartiyaXatosi("«%s» maydoni yo'q" % maydon)

    v = x["variantlar"]
    if len(v) < 4:
        raise PartiyaXatosi("kamida 4 variant kerak, %d ta berilgan" % len(v))
    if x["kalit"] not in v:
        raise PartiyaXatosi("kalit '%s' variantlar orasida yo'q" % x["kalit"])
    if len(set(map(str.strip, v.values()))) != len(v):
        raise PartiyaXatosi("variantlar takrorlangan")

    # Usul turi ATAYIN qism mavzuga tegishli bo'lishi tekshiriladi:
    # mos kelmasa savol foydalanuvchi mashq qilgan mavzuda emas,
    # boshqasida chiqadi (`bot_darvoza` dagi `usul_ziddiyat`).
    r = db.execute(
        "SELECT m.subtopic_id, m.topic_id,"
        " (SELECT topic_id FROM subtopics WHERE id = ?) AS qism_mavzu"
        " FROM method_types m WHERE m.id = ?",
        (x["qism_id"], x["usul_id"])).fetchone()
    if r is None:
        raise PartiyaXatosi("usul %s topilmadi" % x["usul_id"])
    if r["topic_id"] != r["qism_mavzu"]:
        raise PartiyaXatosi(
            "usul %s (mavzu %s) qism mavzu %s (mavzu %s) ga tegishli emas"
            % (x["usul_id"], r["topic_id"], x["qism_id"], r["qism_mavzu"]))

    # Xom belgi qolgan bo'lsa render jimgina yo'qotadi.
    xom = TL.tekshir(TL.savol_latex(x["savol"], x["variantlar"]))
    if xom:
        raise PartiyaXatosi("matn toza emas: %s" % ", ".join(k for k, _ in xom))


def toliq(x: dict) -> dict:
    """Qisqa shakl -> `save_question()` kutadigan to'liq shakl."""
    return {
        "source_pdf": x["kitob"],
        "source_page": x["bet"],
        "source_page_book": x.get("kitob_beti", x["bet"]),
        "source_number": x["nom"],
        "source_kind": "darslik",
        "source_book": QISQA_NOM.get(x["kitob"], x["kitob"]),
        "subject_id": 5,
        "method_type_id": x["usul_id"],
        "subtopic_id": x["qism_id"],
        "stem_text": TL.stem_text(x["savol"]),
        "options": x["variantlar"],
        "answer_key": x["kalit"],
        "answer_kind": "mcq",
        "answer_explanation": x["izoh"],
        "figure_kind": x.get("figure_kind", "none"),
        "difficulty_level": x.get("qiyinlik", "o'rta"),
        "classify_reason": x["sabab"],
        "qc_visual": "pass",
        "qc_answer": "pass",
        "qc_classify": "pass",
        "latex_body": TL.savol_latex(x["savol"], x["variantlar"]),
    }


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("partiya")
    p.add_argument("--quruq", action="store_true")
    a = p.parse_args(argv)

    xomlar = json.loads(Path(a.partiya).read_text(encoding="utf-8"))
    if isinstance(xomlar, dict):
        xomlar = [xomlar]

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    xatolar = []
    for i, x in enumerate(xomlar):
        try:
            _tekshir(x, db)
        except PartiyaXatosi as e:
            xatolar.append("#%d (b%s №%s): %s"
                           % (i + 1, x.get("bet"), x.get("nom"), e))
    db.close()

    if xatolar:
        print("TEKSHIRUV BUZILDI — hech narsa yozilmadi:")
        for e in xatolar:
            print("   ", e)
        return 1
    print("Tekshiruv toza: %d savol" % len(xomlar))

    if a.quruq:
        for x in xomlar:
            print("   b%-4d №%-2d qism=%-5d usul=%-5d %s"
                  % (x["bet"], x["nom"], x["qism_id"], x["usul_id"],
                     x["savol"][:60]))
        return 0

    saqlandi = takror = muammo = 0
    for x in xomlar:
        natija = save_question(toliq(x))
        if natija["status"] == "duplicate":
            takror += 1
            print("DUP  b%-4d №%-2d %s" % (x["bet"], x["nom"], natija["reason"][:56]))
        elif natija["status"] == "qc_passed":
            saqlandi += 1
        else:
            muammo += 1
            print("!!   b%-4d №%-2d %s -> %s"
                  % (x["bet"], x["nom"], natija["status"], natija["reason"][:50]))
    print("Saqlandi: %d, takror: %d, muammoli: %d"
          % (saqlandi, takror, muammo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
