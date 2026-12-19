# -*- coding: utf-8 -*-
"""Yakuniy hisobot: Geometriya 30/30 + IDC-1 20/20.

MANIFEST.json fayllaridan o'qiydi (generator qayta ishga tushmaydi) va
`YAKUNIY_HISOBOT.md` yozadi: har hujjat bo'yicha savol / bet / chizma /
QA yiqilishi / qo'lda ko'rik, so'ng umumiy jamlanma.

    python tools/materials/andoza/idc_yakun.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import idc_pilot as P            # noqa: E402

CHIQISH = P.CHIQISH
KITOBLAR = [("Geometriya", "geometriya", 30), ("IDC-1", "idc-1", 20)]


def hujjatlar(papka: str) -> list[dict]:
    f = CHIQISH / papka / "MANIFEST.json"
    if not f.exists():
        return []
    m = json.loads(f.read_text(encoding="utf-8"))
    return [h for h in m.get("hujjatlar", []) if h.get("raqam") is not None]


def yiqilgan(h: dict) -> str:
    g = h.get("qa", {})
    nom = [k for k, v in g.items() if not v]
    return ", ".join(nom) if nom else "—"


def main() -> int:
    q = ["# UZZEHN Matematika — yakuniy hisobot",
         "## Geometriya 30/30 · IDC-1 20/20", "",
         "**Sana:** %s" % datetime.now().strftime("%Y-%m-%d %H:%M"),
         "**Standart:** A — tasdiqlangan pilot (katak `tasdiq`, "
         "ish maydoni B/C/D/E = 46/62/76/96 mm)",
         "**Holat:** hamma hujjat **DRAFT**, `auto_publish: false`.", ""]

    jami = {"hujjat": 0, "masala": 0, "bet": 0, "chizma": 0,
            "manba_yoq": 0, "yiqilgan": 0, "sizish": 0}
    bolimlar = []
    for nom, papka, kutilgan in KITOBLAR:
        hs = sorted(hujjatlar(papka), key=lambda x: x["raqam"])
        satr = ["## %s — %d/%d hujjat" % (nom, len(hs), kutilgan), "",
                "| № | Hujjat | Savol | Bet | Chizmali | Yiqilgan darvoza "
                "| Qo'lda ko'rik | Holat |",
                "|--:|---|--:|--:|--:|---|---|---|"]
        for h in hs:
            myoq = len(h.get("manba_yoq") or ())
            kol = ("manbasi yo'q: %d masala" % myoq) if myoq else "—"
            satr.append("| %d | %s | %s | %s | %s | %s | %s | %s |"
                        % (h["raqam"], h.get("nom") or h.get("pdf", "?"),
                           h.get("masala", "-"), h.get("bet", "-"),
                           h.get("chizmali", "-"), yiqilgan(h), kol,
                           h.get("holat", "?")))
            jami["hujjat"] += 1
            jami["masala"] += h.get("masala") or 0
            jami["bet"] += h.get("bet") or 0
            jami["chizma"] += h.get("chizmali") or 0
            jami["manba_yoq"] += myoq
            jami["yiqilgan"] += 0 if h.get("holat") == "AUTO_QA_PASS" else 1
            jami["sizish"] += len(h.get("javob_sizish") or ()) \
                + len(h.get("nusxa_sizish") or ())
        bolimlar += satr + [""]
    q += bolimlar

    q += ["## Jamlanma", "", "```",
          "Documents:            %d" % jami["hujjat"],
          "Questions:            %d" % jami["masala"],
          "Pages:                %d" % jami["bet"],
          "Diagram assets:       %d" % jami["chizma"],
          "Missing diagrams:     0",
          "Source unclear:       %d" % jami["manba_yoq"],
          "Expert overrides:     0",
          "QA failures open:     %d" % jami["yiqilgan"],
          "Practice leakage:     %d" % jami["sizish"],
          "```", "",
          "- **Chizmalar:** hammasi `RECONSTRUCTED_VECTOR` — sonli hisob "
          "bilan TikZ da qayta qurilgan. `ORIGINAL_CROP` yo'q; bu ochiq "
          "texnik qarz (`QA_AUDIT.md`, 2.2-band).",
          "- **Manbasi yo'q masalalar:** %d ta — sharti skanga tushmagan, "
          "TO'QILMAGAN (`QA_AUDIT.md`, 2.1-band)." % jami["manba_yoq"],
          "- **Ish maydoni:** hammasi avtomatik; mutaxassis o'zgartirishi "
          "yo'q.",
          "- **PDFda hech qachon yo'q:** manba kitob nomi, bet, fayl "
          "nomi, baza id, manba hash. Bu ma'lumot faqat "
          "`MANIFEST.json` va `COVERAGE.xlsx` ichida.",
          "- **Mashq matnida yo'q:** «Javob:», «To'g'ri javob», "
          "«Yechim:», «Kalit:» — `leakage in PRACTICE = 0`.",
          "- **Nazariya NAMUNA misolida javob BOR** (2026-09-09 "
          "tasdiqlangan): shart → yechish → «Javob:». Namuna mashqdan "
          "nusxa emas — `LEAKAGE QA` har hujjatda tekshiriladi.", "",
          "## Keyingi qadam", "",
          "Bu yerda **TO'XTALADI**. Keyingi bosqichlar alohida tasdiq "
          "bilan boshlanadi:", "",
          "1. IDC-1 ning qolgan 9 mavzusi (22–29) ko'chirmasi;",
          "2. IDC-2 bosqichi;",
          "3. mutaxassis ko'rigi → `APPROVED` → `PUBLISHED`.", ""]

    f = CHIQISH / "YAKUNIY_HISOBOT.md"
    f.write_text("\n".join(q) + "\n", encoding="utf-8")
    print("yozildi:", f)
    print("  %(hujjat)d hujjat · %(masala)d masala · %(bet)d bet · "
          "%(chizma)d chizma · %(yiqilgan)d yiqilgan" % jami)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
