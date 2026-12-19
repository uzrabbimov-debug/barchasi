# -*- coding: utf-8 -*-
"""Qism-mavzuning savollarini va mavjud misol turlarini yonma-yon beradi.

Agent savolni turga biriktirish uchun ikkalasini bir joyda ko'rishi
kerak: savol matni + yechim formulasi, va o'sha qism-mavzuning
barcha turlari nomi va kanonik shabloni bilan.

    python tools/materials/misol_turi_korish.py 0803
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manbalar import savol_tartibi

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"


def toza(s: str) -> str:
    s = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "[CHIZMA]",
               s or "", flags=re.S)
    s = re.sub(r"\\[a-zA-Z]+\s*", " ", s)
    return re.sub(r"\s+", " ", s.replace("$", "").replace("{", "")
                  .replace("}", "")).strip()


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit("qism-mavzu ID si kerak, masalan 0803")
    qm = sys.argv[1]
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    print(f"# {qm} — MISOL TURLARI")
    for r in db.execute("SELECT id, nom, shablon, qiyinlik FROM misol_turlari "
                        "WHERE qism_mavzu = ? ORDER BY tartib", (qm,)):
        print(f"  [{r['id']}] {r['nom']}")
        if r["shablon"]:
            print(f"        {r['shablon'][:88]}")

    nom = {r["id"]: r["nom"] for r in db.execute("SELECT id, nom "
                                                 "FROM manbalar")}
    rows = [r for r in db.execute(
        "SELECT * FROM savollar WHERE qism_mavzu = ? AND holat = 'tayyor'",
        (qm,))]
    rows.sort(key=lambda r: savol_tartibi(nom.get(r["manba_id"], ""),
                                          r["daraja"], r["manba_bet"] or 0,
                                          r["manba_raqam"] or 0))
    print(f"\n# {qm} — SAVOLLAR ({len(rows)})")
    for r in rows:
        bor = f"  [tur: {r['misol_turi_id']}]" if r["misol_turi_id"] else ""
        print(f"\nid={r['id']} bet={r['manba_bet']} raqam={r['manba_raqam']}"
              f" daraja={r['daraja']}{bor}")
        print(f"  {toza(r['matn'])[:190]}")
        for q in (r["yechim"] or "").split("\n"):
            if q.startswith(("Formula", "Qadam 1")):
                print(f"  | {toza(q)[:130]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
