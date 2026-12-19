# -*- coding: utf-8 -*-
"""Berilgan boblarning qo'llanma va yechim PDF'ini qayta yaratadi.

Bob raqamidan qism mavzu va mavzu id reyestr hamda bazadan olinadi,
shuning uchun qo'lda hech narsa kiritish shart emas. Bir papkani
baham ko'radigan boblar (10 va 11) bir marta yaratiladi.

    python tools/materials/andoza/idc_yarat.py 2 3 4
    python tools/materials/andoza/idc_yarat.py --hammasi
"""
from __future__ import annotations

import argparse
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR, TAYYOR  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
QOLLANMA = ILDIZ / "tools" / "materials" / "qollanma.py"


def mavzu_id(subtopic: int) -> int:
    db = sqlite3.connect("file:%s?mode=ro" % BAZA, uri=True)
    try:
        r = db.execute("SELECT topic_id FROM subtopics WHERE id=?",
                       (subtopic,)).fetchone()
    finally:
        db.close()
    if not r:
        raise SystemExit("XATO: %d qism mavzu bazada yo'q" % subtopic)
    return r[0]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("boblar", nargs="*", type=int)
    p.add_argument("--hammasi", action="store_true")
    a = p.parse_args()

    boblar = sorted(TAYYOR) if a.hammasi else sorted(set(a.boblar))
    if not boblar:
        raise SystemExit("bob raqamini bering yoki --hammasi")

    korilgan, xato = set(), 0
    for r in boblar:
        b = BOBLAR[r]
        if b.subtopic in korilgan:
            continue
        korilgan.add(b.subtopic)
        print("== %d-bob: %s" % (r, b.nom))
        buyruq = [sys.executable, str(QOLLANMA), str(mavzu_id(b.subtopic)),
                  "--qism", str(b.subtopic), "--manba", "IDC Geometriya",
                  "--betlar", "0-0", "--hammasi", "--ochiq-javob",
                  "--kitob-tartibi"]
        n = subprocess.run(buyruq, cwd=str(ILDIZ), capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        chiqish = (n.stdout or "") + (n.stderr or "")
        for q in chiqish.splitlines():
            if any(k in q for k in ("XATO", "OGOH", "misol turi")):
                print("   ", q.strip())
        if n.returncode:
            xato += 1
            print("    QAYTGAN KOD:", n.returncode)
    print("Tugadi. Xato bo'lgan boblar:", xato)


if __name__ == "__main__":
    main()
