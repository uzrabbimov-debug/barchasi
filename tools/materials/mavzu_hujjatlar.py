# -*- coding: utf-8 -*-
"""Milliy sertifikat DASTURI bo'yicha 22 mavzu qo'llanmasini yasaydi.

Nega kerak. Ilgari qo'llanmalar DTM 2019 kitobining 16 bo'limi
bo'yicha yasalardi. Bazaga boshqa to'plamlardan savol qo'shilgach
(bo'shliqlarni to'ldirish uchun) ular hujjatga UMUMAN tushmay
qoldi -- chunki `bolim` ustuni faqat DTM kitobiga tegishli.

Bu skript mavzu kesimida ishlaydi: manbadan qat'i nazar shu
mavzuning barcha tayyor savollarini oladi, qism-mavzu tartibida.
Natijada `fanlar/fizika/` ning papka tuzilmasi bilan hujjatlar
bir xil bo'ladi.

    nazariya/NN-mavzu/NN-mavzu-savollar.pdf   o'quvchi ishlaydi -- yechimsiz
    yechimlar/NN-mavzu-yechim.pdf             qadamli yechim bilan
    Mutaxasisuchun/NN-mavzu/                  mutaxassis uchun to'plam:
        NN-mavzu-savollar.pdf                   savollar (yechimsiz)
        NN-mavzu-yechim.pdf                     o'sha savollar + yechim
        INDEKS.md                               qism-mavzular va sonlar

`Mutaxasisuchun/` -- har mavzu bitta papkada to'liq: savol ham,
yechim ham. Mutaxassis ikki papkani qidirib yurmaydi.

    python tools/materials/mavzu_hujjatlar.py
    python tools/materials/mavzu_hujjatlar.py 17 18   # tanlab
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat, slug  # noqa: E402

HUJJATLAR = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"
YECHIMLAR = ILDIZ / "fanlar" / "fizika" / "yechimlar"
MUTAXASSIS = ILDIZ / "fanlar" / "fizika" / "Mutaxasisuchun"


def mavzular() -> list[tuple[int, str]]:
    korilgan, natija = set(), []
    for q in royxat():
        if q["mavzu"] not in korilgan:
            korilgan.add(q["mavzu"])
            natija.append((q["mavzu"], q["mavzu_nomi"]))
    return natija


def yasa(mavzu: int, nomi: str, yechimsiz: bool) -> tuple[int, int, int]:
    """(savol, chizma, bet). Xato bo'lsa bet = 0."""
    nom = f"mavzu{mavzu:02d}" + ("_savol" if yechimsiz else "_yechim")
    buyruq = [sys.executable, "tools/materials/yangibaza_hujjat.py",
              "--mavzu", str(mavzu), "--nom", nom,
              "--sarlavha", f"{mavzu}. {nomi}"]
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
        print(f"      XATO: {oxirgi[-1][:64] if oxirgi else 'chiqish yo`q'}")
        return 0, 0, 0
    return int(m_s.group(1)), int(m_s.group(2)), int(m_b.group(1)) if m_b else 0


def mavzu_pasporti(mavzu: int, nomi: str, savol: int, chizma: int,
                   bet_savol: int, bet_yechim: int) -> str:
    """Mutaxassis papkasidagi mavzu pasporti."""
    import sqlite3
    db = sqlite3.connect(ILDIZ / "data" / "fzikayangibaza" / "fizika.db")
    db.row_factory = sqlite3.Row
    qatorlar = []
    for q in royxat():
        if q["mavzu"] != mavzu:
            continue
        r = db.execute(
            "SELECT COUNT(*) n, SUM(holat='tayyor') t, "
            "SUM(shakl IS NOT NULL) c FROM savollar WHERE qism_mavzu = ?",
            (q["id"],)).fetchone()
        belgi = "" if r["n"] else " ⚠ savol yo'q"
        qatorlar.append(f"| {q['id']} | {q['nom']} | {r['n']} "
                        f"| {r['t'] or 0} | {r['c'] or 0} |{belgi}")
    shubha = db.execute(
        "SELECT COUNT(*) FROM savollar WHERE qism_mavzu LIKE ? "
        "AND holat = 'shubha'", (f"{mavzu:02d}%",)).fetchone()[0]
    return f"""# {mavzu}. {nomi} — mutaxassis uchun

> Yasalgan: `tools/materials/mavzu_hujjatlar.py`. Qo'lda tahrirlamang —
> tuzatish manba bazada (`data/fzikayangibaza/fizika.db`) qilinadi.

| Fayl | Nima |
|---|---|
| `{mavzu:02d}-{slug(nomi)}-savollar.pdf` | Savollar, yechimsiz. {bet_savol} bet, ikki ustunda |
| `{mavzu:02d}-{slug(nomi)}-yechim.pdf` | O'sha savollar + qadamli yechim. {bet_yechim} bet |

Jami **{savol} savol**, {chizma} tasida chizma bor.
{f"Ko'rik kutayotgan (shubhali): {shubha} — `../00-shubhali-korik.pdf`"
  if shubha else "Shubhali savol yo'q."}

## Qism mavzular

| ID | Nomi | Savol | Tayyor | Chizma |
|---|---|---|---|---|
{chr(10).join(qatorlar)}

Test bazasi va savol rasmlari: `fanlar/fizika/testlar/{mavzu:02d}-{slug(nomi)}/`
"""


def main() -> int:
    tanlov = {int(a) for a in sys.argv[1:] if a.isdigit()}
    print(f"{'MAVZU':<44}{'SAVOL':>6}{'CHIZMA':>8}{'SAVOL PDF':>11}"
          f"{'YECHIM PDF':>12}")
    print("-" * 81)
    xatoli, jami = [], [0, 0, 0]
    for mavzu, nomi in mavzular():
        if tanlov and mavzu not in tanlov:
            continue
        nomi_slug = f"{mavzu:02d}-{slug(nomi)}"
        papka = NAZARIYA / nomi_slug
        mx = MUTAXASSIS / nomi_slug
        for d in (papka, mx, YECHIMLAR):
            d.mkdir(parents=True, exist_ok=True)

        s1, c1, b1 = yasa(mavzu, nomi, yechimsiz=True)
        s2, c2, b2 = yasa(mavzu, nomi, yechimsiz=False)
        if not b1 or not b2:
            xatoli.append(str(mavzu))
            print(f"!{mavzu:>2}. {nomi[:38]:<39}{s1:>6}{c1:>8}"
                  f"{b1 or '-':>11}{b2 or '-':>12}")
            continue

        # Yechimsiz variant IKKI joyga qo'yiladi: `nazariya/` da
        # o'quvchi ishlaydi, `yechimlar/mutaxassis uchun/` da esa
        # o'qituvchi savol va yechimni bir papkadan olsin.
        for manba_nom, nishon in (
                (f"mavzu{mavzu:02d}_savol.pdf",
                 papka / f"{nomi_slug}-savollar.pdf"),
                (f"mavzu{mavzu:02d}_yechim.pdf",
                 YECHIMLAR / f"{nomi_slug}-yechim.pdf"),
                (f"mavzu{mavzu:02d}_savol.pdf",
                 mx / f"{nomi_slug}-savollar.pdf"),
                (f"mavzu{mavzu:02d}_yechim.pdf",
                 mx / f"{nomi_slug}-yechim.pdf")):
            manba = HUJJATLAR / manba_nom
            if manba.exists():
                try:
                    shutil.copy2(manba, nishon)
                except PermissionError:
                    xatoli.append(f"{mavzu} (fayl band)")
                    print(f"      {nishon.name} band -- yopib qayta uring")
        (mx / "INDEKS.md").write_text(
            mavzu_pasporti(mavzu, nomi, s1, c1, b1, b2), encoding="utf-8")
        jami[0] += s1
        jami[1] += b1
        jami[2] += b2
        print(f" {mavzu:>2}. {nomi[:38]:<39}{s1:>6}{c1:>8}{b1:>11}{b2:>12}")

    print("-" * 81)
    print(f"{'JAMI':<44}{jami[0]:>6}{'':>8}{jami[1]:>11}{jami[2]:>12}")
    if xatoli:
        print(f"\nmuammoli mavzular: {', '.join(xatoli)}")
        return 1
    print(f"\nsavollar: {NAZARIYA.relative_to(ILDIZ)}/NN-mavzu/")
    print(f"yechimlar: {YECHIMLAR.relative_to(ILDIZ)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
