# -*- coding: utf-8 -*-
"""Chizma TALAB qiladigan, lekin chizmasi yo'q savollarni topadi.

NEGA KERAK. Savol matni joylashuvni so'z bilan tasvirlashi mumkin --
«A, C va D nuqtalar bitta gorizontal to'g'ri chiziqda yotadi, B nuqta
esa C ning ustida». Bunday savol xelatexdan bemalol o'tadi, hech
qanday nazorat uni nuqson demaydi, lekin o'quvchi o'qib tasavvur
qila olmaydi (2026-09-05).

Uch sinf ajratiladi:
  A) matn chizmaga HAVOLA qiladi ("rasmda", "chizmada", "grafikda") --
     eng og'iri: savol chizmasiz MA'NOSIZ;
  B) matn grafik so'zini ishlatadi;
  C) joylashuv so'z bilan tasvirlangan.

Chizma qo'shish `migrations/savol_chizmasini_qosh.py` da.

    venv/Scripts/python.exe tools/materials/chizma_kerak.py 1 20
"""
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from bolim_nazorat import bolim_savollari

HAVOLA = re.compile(r"\brasm(da|dagi|ga|dan)\b|\bchizma(da|dagi|ga)\b"
                    r"|\bgrafik(da|dagi|dan)\b|\bsxema(da|dagi)\b", re.I)
GRAFIK = re.compile(r"\bgrafi[kg]\w*\b", re.I)
# Joylashuv alomatlari. Nomlangan nuqtalar, siniq traektoriya,
# burchak, mexanizm nomlari.
JOYLASHUV = re.compile(
    r"\b[A-EK-N]\s*nuqta|\btraektoriya bo'ylab\b|\bburchak ostida\b"
    r"|\bABCD\b|\bqiya tekislik\b|\bblok\b|\bshkiv\b|\bg'ildirak\b"
    r"|\bko'prik\b|\bprujina\b|\btasma\b", re.I)


def main() -> int:
    sonlar = [int(a) for a in sys.argv[1:] if a.isdigit()]
    dan, gacha = (sonlar + [sonlar[0] if sonlar else 1])[:2] if sonlar \
        else (1, 20)

    db = sqlite3.connect("data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    top = {"A": [], "B": [], "C": []}
    korilgan = set()
    for b in range(dan, gacha + 1):
        _, idlar = bolim_savollari(b)
        for i in idlar:
            if i in korilgan:
                continue
            korilgan.add(i)
            r = db.execute(
                "SELECT latex_body FROM question_bank_v2 WHERE id = ?",
                (i,)).fetchone()
            if r is None or not r["latex_body"]:
                continue
            t = r["latex_body"]
            if "tikzpicture" in t or "includegraphics" in t:
                continue
            if HAVOLA.search(t):
                top["A"].append((b, i, t))
            elif GRAFIK.search(t):
                top["B"].append((b, i, t))
            elif JOYLASHUV.search(t):
                top["C"].append((b, i, t))

    print("%d savol ko'rildi (%d-%d bo'lim)" % (len(korilgan), dan, gacha))
    nom = {"A": "chizmaga HAVOLA bor, chizma YO'Q (savol ma'nosiz)",
           "B": "grafik so'zi bor, grafik yo'q",
           "C": "joylashuv so'z bilan tasvirlangan"}
    for k in ("A", "B", "C"):
        print("\n%s -- %s: %d ta" % (k, nom[k], len(top[k])))
        for b, i, t in top[k]:
            bir = re.sub(r"\s+", " ", t.split("\\par")[0])[:96]
            print("   %2d-bo'lim %6d  %s" % (b, i, bir))
    # `A` sinfi -- haqiqiy nuqson: savol chizmasiz yechilmaydi.
    return 1 if top["A"] else 0


if __name__ == "__main__":
    sys.exit(main())
