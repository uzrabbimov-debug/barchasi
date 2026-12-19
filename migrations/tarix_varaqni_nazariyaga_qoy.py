# -*- coding: utf-8 -*-
"""50 ta terilgan qo'llanma varaqasini darsning nazariyasi qilib qo'yadi.

Nega. `tarix_nazariya_darslikdan.py` nazariyani darslik betlarini KESIB
yasagan edi — o'quvchi skanerlangan betni ko'rardi: mayda shrift, ikki
ustun, telefonda o'qib bo'lmaydi. `tools/qollanma/varaq.py` bilan har bir
darsga A4 varaqa terildi (sarlavha, ta'rif, rasm, jadval) — aynan shuni
nazariya qilib qo'yish kerak.

Moslik NOM bo'yicha tekshiriladi, raqam bo'yicha emas. Varaqa raqami
darsning `order` idan bittaga kam (baza 1-o'rinda «Kirish» darsi turadi,
unga varaqa terilmagan) — shu siljish jim o'tib ketmasligi uchun har bir
juftlik nomi solishtiriladi va bittasi mos kelmasa skript to'xtaydi.

Bot nazariyani QISM mavzu bo'yicha qidiradi (`nazariya_pdf.qism_fayli`),
shuning uchun fayl bitta yoziladi, darsning hamma qismlari esa
`qism_indeks.json` da shu faylga ko'rsatiladi.

    python -m migrations.tarix_varaqni_nazariyaga_qoy          # quruq
    python -m migrations.tarix_varaqni_nazariyaga_qoy --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
VARAQ = ILDIZ / "data" / "qollanma_varaqlari"
MANBA = ILDIZ / "data" / "qollanma"
CHIQISH = ILDIZ / "data" / "nazariya_tex"
INDEKS = CHIQISH / "qism_indeks.json"

# Varaqalar 1..SONI terilgan; baza tartibida ular 2..SONI+1 ga to'g'ri keladi.
SONI = 50
SILJISH = 1


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).lower()
    s = s.replace("‘", "'").replace("’", "'").replace("`", "'")
    return re.sub(r"[^a-z0-9']+", " ", s).strip()


def _varaqalar() -> dict[int, tuple[str, str]]:
    """{raqam: (fayl nomi, mavzu nomi)}."""
    natija: dict[int, tuple[str, str]] = {}
    for j in sorted(MANBA.glob("*.json")):
        d = json.loads(j.read_text(encoding="utf-8"))
        m = re.match(r"\s*(\d+)-Mavzu:\s*(.+)", d.get("mavzu", ""))
        raqam = int(m.group(1)) if m else 1
        natija[raqam] = (d["fayl"], m.group(2) if m else d.get("mavzu", ""))
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    mavzular = {r[0]: r for r in db.execute(
        'SELECT "order", id, name_uz_lat FROM topics '
        'WHERE subject_id=5 AND section_no>0 ORDER BY "order"')}
    varaqalar = _varaqalar()

    juftlar = []
    for raqam in range(1, SONI + 1):
        if raqam not in varaqalar:
            print("XATO: %d-varaqa manbasi yo'q" % raqam)
            return 1
        fayl, nom = varaqalar[raqam]
        pdf = VARAQ / (fayl + ".pdf")
        if not pdf.exists():
            print("XATO: %s yo'q" % pdf.name)
            return 1
        qator = mavzular.get(raqam + SILJISH)
        if qator is None:
            print("XATO: bazada %d-tartib yo'q" % (raqam + SILJISH))
            return 1
        _, tid, dbnom = qator
        x, y = _norm(nom), _norm(dbnom)
        if not (x == y or x.startswith(y[:28]) or y.startswith(x[:28])):
            print("XATO: %d-varaqa mavzuga mos emas\n  varaqa: %s\n  baza  : %s"
                  % (raqam, nom, dbnom))
            return 1
        juftlar.append((raqam, pdf, tid, dbnom))

    indeks = {}
    if INDEKS.exists():
        indeks = json.loads(INDEKS.read_text(encoding="utf-8"))

    yangi, qismlar = 0, 0
    for raqam, pdf, tid, dbnom in juftlar:
        nishon = CHIQISH / ("mavzu-%d_%s.pdf" % (tid, pdf.stem.split("_", 2)[2].replace("_", "-")))
        eskilar = [f for f in CHIQISH.glob("mavzu-%d_*.pdf" % tid)
                   if f.name != nishon.name]
        ids = [r[0] for r in db.execute(
            "SELECT id FROM subtopics WHERE topic_id=?", (tid,))]
        print("%2d  topic %4d  %-46s  %d qism%s"
              % (raqam, tid, dbnom[:46], len(ids),
                 "  (eski: %s)" % ", ".join(f.name for f in eskilar) if eskilar else ""))
        if not a.yoz:
            continue
        CHIQISH.mkdir(parents=True, exist_ok=True)
        for f in eskilar:
            f.unlink()
        shutil.copyfile(pdf, nishon)
        yangi += 1
        for sid in ids:
            indeks[str(sid)] = nishon.name
            qismlar += 1

    if a.yoz:
        INDEKS.write_text(json.dumps(indeks, ensure_ascii=False, indent=1),
                          encoding="utf-8")
        print("\nYozildi: %d varaqa, %d qism mavzu indeksga tushdi" % (yangi, qismlar))
    else:
        print("\nQuruq ishladi. Yozish uchun: --yoz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
