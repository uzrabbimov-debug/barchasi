# -*- coding: utf-8 -*-
"""`Mutaxasisuchun/` ni 134 qism-mavzu bo'yicha yasaydi.

Har qism-mavzu -- alohida papka, ichida uchta fayl:

    Mutaxasisuchun/NN-mavzu/NNNN-qism/
        NNNN-qism-savollar.pdf   nazariya + savol, har savol bitta varaq,
                                 qolgan joy katakli ish maydoni
        NNNN-qism-yechim.pdf     o'sha savollar + qadamli yechim
        INDEKS.md                pasport: savol soni, chizma, manbalar

Nega qism-mavzu darajasi. Mavzu paketi (masalan kinematika) 178
savoldan iborat va 178 betlik bo'lardi -- mutaxassis bitta mavzuni
o'rgatayotganda unga faqat o'sha qism-mavzu kerak. Qism-mavzu paketi
15--20 betlik, bir darsga mos.

    python tools/materials/mutaxassis_paket.py            # hammasi
    python tools/materials/mutaxassis_paket.py 0107 0108  # tanlab
    python tools/materials/mutaxassis_paket.py --mavzu 1  # bitta mavzu
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat, slug  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
HUJJATLAR = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"
MUTAXASSIS = ILDIZ / "fanlar" / "fizika" / "Mutaxasisuchun"


def yasa(qism: str, sarlavha: str, yechimsiz: bool) -> tuple[int, int, int]:
    """(savol, chizma, bet). Xato bo'lsa bet = 0."""
    nom = f"q{qism}" + ("_savol" if yechimsiz else "_yechim")
    buyruq = [sys.executable, "tools/materials/yangibaza_hujjat.py",
              "--qism", qism, "--nom", nom, "--sarlavha", sarlavha]
    if yechimsiz:
        buyruq.append("--yechimsiz")
    r = subprocess.run(buyruq, cwd=ILDIZ, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    chiqish = (r.stdout or "") + (r.stderr or "")
    m_s = re.search(r"(\d+) savol, (\d+) chizma", chiqish)
    m_x = re.search(r"LaTeX xato: (\d+)", chiqish)
    m_b = re.search(r"\((\d+) bet\)", chiqish)
    if not m_s or not m_x or int(m_x.group(1)):
        oxirgi = chiqish.strip().splitlines()
        print(f"      XATO: {oxirgi[-1][:70] if oxirgi else 'chiqish yo`q'}")
        return 0, 0, 0
    return (int(m_s.group(1)), int(m_s.group(2)),
            int(m_b.group(1)) if m_b else 0)


def pasport(q: dict, savol: int, chizma: int, b1: int, b2: int,
            manbalar: list[tuple[str, int]], shubha: int) -> str:
    manba_qatori = "\n".join(f"| {nom} | {n} |" for nom, n in manbalar)
    return f"""# {q['id']} — {q['nom']}

**{q['mavzu']}. {q['mavzu_nomi']}** · {q['bolim']}

> Yasalgan: `tools/materials/mutaxassis_paket.py`. Qo'lda tahrirlamang —
> tuzatish manba bazada (`data/fzikayangibaza/fizika.db`) qilinadi.

| Fayl | Nima |
|---|---|
| `{q['id']}-{slug(q['nom'])}-savollar.pdf` | Nazariya + savollar. Har savol bitta varaq, qolgan joy katakli ish maydoni. {b1} bet |
| `{q['id']}-{slug(q['nom'])}-yechim.pdf` | O'sha savollar + qadamli yechim. {b2} bet |

| Nima | Soni |
|---|---|
| Savollar | {savol} |
| Chizmasi bor | {chizma} |
| Ko'rik kutayotgan (shubhali) | {shubha} |

## Manbalar

| To'plam | Savol |
|---|---|
{manba_qatori}

{"Shubhali savollar qo'llanmaga CHIQMAYDI — ular `../../00-shubhali-korik.pdf` da." if shubha else ""}

Test bazasi va savol rasmlari:
`fanlar/fizika/testlar/{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}/{q['papka']}/`
"""


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("qismlar", nargs="*")
    p.add_argument("--mavzu", type=int, default=None)
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    tanlov = set(a.qismlar)

    print(f"{'QISM-MAVZU':<48}{'SAVOL':>6}{'CHIZMA':>7}{'SAVOL':>7}{'YECHIM':>8}")
    print("-" * 76)
    xatoli, bosh, jami = [], [], [0, 0, 0]
    for q in royxat():
        if tanlov and q["id"] not in tanlov:
            continue
        if a.mavzu and q["mavzu"] != a.mavzu:
            continue
        r = db.execute(
            "SELECT SUM(holat='tayyor') t, SUM(holat='shubha') s "
            "FROM savollar WHERE qism_mavzu = ?", (q["id"],)).fetchone()
        if not (r["t"] or 0):
            bosh.append(q["id"])
            print(f"!{q['id']} {q['nom'][:44]:<46}{'savol yo`q':>28}")
            continue

        papka = (MUTAXASSIS / f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}"
                 / q["papka"])
        papka.mkdir(parents=True, exist_ok=True)
        sar = f"{q['id']}. {q['nom']}"
        s1, c1, b1 = yasa(q["id"], sar, yechimsiz=True)
        s2, c2, b2 = yasa(q["id"], sar, yechimsiz=False)
        if not b1 or not b2:
            xatoli.append(q["id"])
            print(f"!{q['id']} {q['nom'][:44]:<46}{s1:>6}{c1:>7}"
                  f"{b1 or '-':>7}{b2 or '-':>8}")
            continue

        band = False
        for manba_nom, nishon in (
                (f"q{q['id']}_savol.pdf",
                 papka / f"{q['id']}-{slug(q['nom'])}-savollar.pdf"),
                (f"q{q['id']}_yechim.pdf",
                 papka / f"{q['id']}-{slug(q['nom'])}-yechim.pdf")):
            manba = HUJJATLAR / manba_nom
            if not manba.exists():
                continue
            try:
                shutil.copy2(manba, nishon)
            except PermissionError:
                band = True
                print(f"      {nishon.name} band -- yopib qayta uring")
        if band:
            xatoli.append(f"{q['id']} (fayl band)")

        manbalar = [(x["nom"], x["n"]) for x in db.execute(
            "SELECT m.nom, COUNT(*) n FROM savollar s "
            "JOIN manbalar m ON m.id = s.manba_id "
            "WHERE s.qism_mavzu = ? AND s.holat = 'tayyor' "
            "GROUP BY 1 ORDER BY 2 DESC", (q["id"],))]
        (papka / "INDEKS.md").write_text(
            pasport(q, s1, c1, b1, b2, manbalar, r["s"] or 0),
            encoding="utf-8")
        jami[0] += s1
        jami[1] += b1
        jami[2] += b2
        print(f" {q['id']} {q['nom'][:44]:<46}{s1:>6}{c1:>7}{b1:>7}{b2:>8}")

    print("-" * 76)
    print(f"{'JAMI':<48}{jami[0]:>6}{'':>7}{jami[1]:>7}{jami[2]:>8}")
    if bosh:
        print(f"\nsavoli yo'q qism-mavzu ({len(bosh)}): {', '.join(bosh)}")
    if xatoli:
        print(f"\nmuammoli: {', '.join(xatoli)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
