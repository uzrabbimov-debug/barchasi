# -*- coding: utf-8 -*-
"""Savollarga Excel qism-mavzusini yozadi (`qism_mavzu` ustuni).

Kirish -- agentlar tayyorlagan JSON: `[{bolim, raqam, qism_mavzu}, ...]`.
Har yozuv TEKSHIRILADI:

  1. `qism_mavzu` Excel dagi 134 ta ID dan biri bo'lishi shart --
     o'ylab topilgan ID darvozadan o'tmaydi;
  2. qism-mavzuning MAVZUsi kitob bo'limiga mos kelishi shart
     (`QOLLANMA_MOSLIGI`) -- masalan kinematika savoli
     termodinamika mavzusiga tushib qolmasin;
  3. bitta savolga bitta qism-mavzu.

Shart buzilsa yozuv RAD ETILADI va sababi ko'rsatiladi -- baza
yarim to'g'ri holatda qolmaydi.

    python migrations/qism_mavzuni_belgilash.py --quruq fayl1.json ...
    python migrations/qism_mavzuni_belgilash.py fayl1.json ...
    python migrations/qism_mavzuni_belgilash.py --holat      # qamrov
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from qism_mavzular import royxat  # noqa: E402
from nazariya_papkalar import QOLLANMA_MOSLIGI  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")


def ustunni_qosh(db: sqlite3.Connection) -> None:
    bor = {r[1] for r in db.execute("PRAGMA table_info(savollar)")}
    if "qism_mavzu" not in bor:
        db.execute("ALTER TABLE savollar ADD COLUMN qism_mavzu TEXT")


def holat(db: sqlite3.Connection) -> int:
    qq = {q["id"]: q for q in royxat()}
    jami = db.execute("SELECT COUNT(*) FROM savollar").fetchone()[0]
    bor = {r[1] for r in db.execute("PRAGMA table_info(savollar)")}
    if "qism_mavzu" not in bor:
        print("`qism_mavzu` ustuni hali yo'q")
        return 1
    yozilgan = db.execute("SELECT COUNT(*) FROM savollar "
                          "WHERE qism_mavzu IS NOT NULL").fetchone()[0]
    print(f"savollar: {jami}, qism-mavzusi yozilgan: {yozilgan}, "
          f"qolgan: {jami - yozilgan}")

    sanoq = Counter(r[0] for r in db.execute(
        "SELECT qism_mavzu FROM savollar WHERE qism_mavzu IS NOT NULL"))
    bosh = [q for q in qq.values() if q["id"] not in sanoq]
    print(f"\nqamrov: {len(qq) - len(bosh)} / {len(qq)} qism-mavzuda savol bor")
    if bosh:
        print(f"savolsiz qism-mavzular ({len(bosh)}):")
        for q in bosh:
            print(f"   {q['id']}  {q['nom'][:62]}")
    return 0


def main() -> int:
    if "--holat" in sys.argv:
        return holat(sqlite3.connect(BAZA))

    quruq = "--quruq" in sys.argv
    fayllar = [Path(a) if Path(a).is_absolute() else ISH / a
               for a in sys.argv[1:] if a.endswith(".json")]
    if not fayllar:
        sys.exit("JSON fayl berilmadi")

    qq = {q["id"]: q for q in royxat()}
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    ustunni_qosh(db)

    yozuv, rad = [], []
    korilgan: set[tuple[str, int]] = set()
    for fayl in fayllar:
        if not fayl.exists():
            print(f"  ?  topilmadi: {fayl.name}")
            continue
        for y in json.loads(fayl.read_text(encoding="utf-8")):
            bolim, raqam, qm = y.get("bolim"), y.get("raqam"), y.get("qism_mavzu")
            kim = f"{bolim} {raqam}-savol"
            if qm not in qq:
                rad.append(f"{kim}: `{qm}` -- Excel ro'yxatida yo'q")
                continue
            ruxsat = set(QOLLANMA_MOSLIGI.get(bolim, []))
            if ruxsat and qq[qm]["mavzu"] not in ruxsat:
                rad.append(f"{kim}: `{qm}` ({qq[qm]['mavzu']}-mavzu) "
                           f"`{bolim}` bo'limiga mos emas "
                           f"(ruxsat: {sorted(ruxsat)})")
                continue
            if (bolim, raqam) in korilgan:
                rad.append(f"{kim}: ikki marta berilgan")
                continue
            r = db.execute("SELECT id FROM savollar WHERE bolim=? AND "
                           "manba_raqam=?", (bolim, raqam)).fetchone()
            if r is None:
                rad.append(f"{kim}: bazada topilmadi")
                continue
            korilgan.add((bolim, raqam))
            yozuv.append((qm, r["id"]))
        print(f"  ok  {fayl.name}")

    print(f"\nqabul qilindi: {len(yozuv)}, rad etildi: {len(rad)}")
    for x in rad[:20]:
        print(f"   {x}")
    if len(rad) > 20:
        print(f"   ... yana {len(rad) - 20} ta")
    if quruq:
        print("(quruq -- yozilmadi)")
        return 1 if rad else 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany("UPDATE savollar SET qism_mavzu = ? WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} savolga qism-mavzu yozildi")
    return 1 if rad else 0


if __name__ == "__main__":
    raise SystemExit(main())
