# -*- coding: utf-8 -*-
"""Quvurdan chiqqan matnning QAVS va `$` muvozanatini tekshiradi.

Nima uchun kerak. `qollanma_nazorat.py` BAZADAGI matnni ko'radi;
LaTeX yiqilishlarining bir qismi esa bazada emas, QUVURDA tug'iladi:
`tana_tozala()` ichidagi qoida qavsni yeb qo'yadi yoki `$` ni toq
qoldiradi. Bunday nuqson faqat bo'lim terilganda -- 40 soniyalik
`xelatex` yugurishidan keyin -- bilinadi.

Bu skript barcha fizika savollarini quvurdan o'tkazib, natijaning
o'zini tekshiradi. Butun bank uchun bir necha soniya ketadi, ya'ni
har o'zgarishdan keyin yugurtirsa bo'ladi.

Tekshiriladi:
  * `{` va `}` muvozanati (ekranlangan `\{` hisobga olinmaydi);
  * ekranlanmagan `$` soni juftmi;
  * math ichida `$` qolmaganmi (`$p_{$x$}$` kabi);
  * yonma-yon ikki ko'rsatkich/indeks (`^{1}^{2}`, `_{a}_{b}`).

Ishlatish:
    venv/Scripts/python.exe tools/materials/quvur_nazorat.py
    venv/Scripts/python.exe tools/materials/quvur_nazorat.py --toliq
"""
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import qollanma as q

BAZA = "data/ai_ustoz.db"
FAN = 4
MAYDON = ("latex_body", "stem_text", "answer_explanation")
IKKI_KORS = re.compile(r"\^\{[^{}]*\}\^\{|_\{[^{}]*\}_\{")


def _qavs_muvozanati(s):
    """Ortiqcha ochilgan (musbat) yoki yopilgan (manfiy) qavslar soni."""
    n, i, eng_past = 0, 0, 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            n += 1
        elif c == "}":
            n -= 1
            eng_past = min(eng_past, n)
        i += 1
    return n, eng_past


def _dollar_soni(s):
    n, i = 0, 0
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        if s[i] == "$":
            n += 1
        i += 1
    return n


def nuqsonlar(s):
    """Quvurdan chiqqan matndagi tuzilma nuqsonlari."""
    top = []
    ortiq, kam = _qavs_muvozanati(s)
    if ortiq:
        top.append("qavs muvozanati: %+d" % ortiq)
    if kam < 0:
        top.append("qavs erta yopilgan: %d" % kam)
    if _dollar_soni(s) % 2:
        top.append("`$` toq")
    m = IKKI_KORS.search(s)
    if m:
        top.append("yonma-yon ikki indeks («%s»)" % m.group(0))
    return top


def main():
    toliq = "--toliq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    jami = korilgan = 0
    for r in db.execute(
            "SELECT q.id, q.latex_body, q.stem_text, q.answer_explanation "
            "FROM question_bank_v2 q "
            "JOIN method_types m ON m.id = q.method_type_id "
            "JOIN topics t ON t.id = m.topic_id "
            "WHERE t.subject_id = ? AND q.status = 'qc_passed'", (FAN,)):
        korilgan += 1
        for nom in MAYDON:
            xom = r[nom]
            if not xom:
                continue
            chiq = q.tana_tozala(xom)
            top = nuqsonlar(chiq)
            # Bazaning O'ZI buzuq bo'lsa (qavsi toq) quvur aybdor emas.
            if top and not nuqsonlar(xom):
                jami += 1
                if toliq or jami <= 25:
                    print("%6d %-18s %s" % (r["id"], nom, "; ".join(top)))
                    k = max(chiq.find("_{"), chiq.find("^{"), 0)
                    print("        %s" % chiq[max(0, k - 60):k + 90]
                          .replace("\n", " "))
    print("-" * 74)
    print("%d savol ko'rildi, %d ta maydonda quvur nuqson tug'dirdi"
          % (korilgan, jami))
    return 1 if jami else 0


if __name__ == "__main__":
    sys.exit(main())
