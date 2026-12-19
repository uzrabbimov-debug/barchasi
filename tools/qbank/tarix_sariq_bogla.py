# -*- coding: utf-8 -*-
"""Brendlangan nomzodlarni tarix darsiga bog'laydi — bazaga YOZMASDAN.

Bog'lash mantiqi QAYTA YOZILMAYDI — `tarix_testni_darsga_bogla.py`
ishlatiladi: savoldagi atamalar qaysi dars MATNIDA uchrasa (idf ball),
savol o'sha darsniki. Qaror chegarasi ham o'sha yerdan (CHEK 0.50,
USTUNLIK 1.10 — 06.09.2026 da o'lchangan: aniqlik 86%, qamrov 59%).

Farqi faqat kirishda: u vosita BAZADAGI testlarni qayta bog'laydi, bu
esa hali bazaga tushmagan JSON nomzodlarni bog'laydi.

ISHONCHSIZ SAVOL BOG'LANMAYDI. Noto'g'ri darsdagi savol bo'sh darsdan
yomonroq: o'quvchi mavzuni o'qib, keyin butunlay boshqa savolga duch
keladi. Bunday savollar `boglanmagan.json` ga tushadi — qo'lda yoki
ekspert tasniflaydi.

    python tools/qbank/tarix_sariq_bogla.py
"""
from __future__ import annotations

import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from tools.qbank.tarix_testni_darsga_bogla import (  # noqa: E402
    BAZA, CHEK, FAN_ID, USTUNLIK, ball, belgilar, darslar, idf)

PAPKA = ILDIZ / "data" / "tarix_sariq"


def main() -> int:
    yozuvlar = json.loads((PAPKA / "brend.json").read_text(encoding="utf-8"))
    hamma = darslar()
    if not hamma:
        print("Dars matni yo'q — avval tarix_darslik_matni.py ni ishlating.")
        return 1
    og = idf(hamma)

    db = sqlite3.connect(BAZA)
    kod_mavzu = {r[0]: (r[1], r[2]) for r in db.execute(
        "SELECT code, id, name_uz_lat FROM topics WHERE subject_id=?", (FAN_ID,))}
    db.close()

    boglangan, boglanmagan = [], []
    for y in yozuvlar:
        # Ochiq savolda javob ham belgi beradi: «Isaak II», «Angellar»
        # — aynan dars matnida uchraydigan atamalar.
        matn = " ".join([y["savol"], *y["variantlar"], y.get("javob") or ""])
        savol = belgilar(matn)
        ballar = sorted(((ball(savol, d, og), d) for d in hamma),
                        key=lambda x: -x[0])
        eng = ballar[0]
        ikki = ballar[1] if len(ballar) > 1 else (0.0, None)
        ishonch = eng[0] >= CHEK and eng[0] >= ikki[0] * USTUNLIK
        mavzu = kod_mavzu.get(eng[1]["kod"])

        y["bogla_ball"] = round(eng[0], 3)
        y["bogla_ikkinchi"] = round(ikki[0], 3)
        y["dars_kodi"] = eng[1]["kod"]
        if ishonch and mavzu:
            y["topic_id"], y["mavzu_nomi"] = mavzu
            boglangan.append(y)
        else:
            y["topic_id"] = None
            y["mavzu_nomi"] = mavzu[1] if mavzu else None
            y["boglanmadi_sababi"] = (
                "dars bazada yo'q" if not mavzu else
                f"ball past ({eng[0]:.2f} < {CHEK})" if eng[0] < CHEK else
                f"ikkinchi nomzod yaqin ({eng[0]:.2f} vs {ikki[0]:.2f})")
            boglanmagan.append(y)

    (PAPKA / "boglangan.json").write_text(
        json.dumps(boglangan, ensure_ascii=False, indent=1), encoding="utf-8")
    (PAPKA / "boglanmagan.json").write_text(
        json.dumps(boglanmagan, ensure_ascii=False, indent=1), encoding="utf-8")

    jami = len(yozuvlar)
    print(f"Nomzod: {jami}")
    print(f"  bog'landi:    {len(boglangan):4}  ({100 * len(boglangan) / jami:.0f}%)")
    print(f"  bog'lanmadi:  {len(boglanmagan):4}")
    tur = Counter(y["turi"] for y in boglangan)
    print(f"  bog'langan turi: test {tur['mcq']} · ochiq {tur['ochiq']}")
    sinf = Counter(y["dars_kodi"].split("_")[1] for y in boglangan)
    print("  sinf bo'yicha:", dict(sorted(sinf.items(), key=lambda x: int(x[0]))))
    sabab = Counter(y["boglanmadi_sababi"].split(" (")[0] for y in boglanmagan)
    print("  bog'lanmagan sababi:", dict(sabab))
    return 0


if __name__ == "__main__":
    sys.exit(main())
