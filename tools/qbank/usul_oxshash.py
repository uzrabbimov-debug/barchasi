# -*- coding: utf-8 -*-
"""Karantindagi usul takliflarini o'xshashligi bo'yicha guruhlaydi.

NEGA: agentlar 494 ta usul taklif qildi, mavjud taksonomiyada esa 1692 usul
bor. Ularni bittalab ko'rib chiqish amalda imkonsiz, va aslida ko'p taklif
ya'ni (a) mavjud usulning boshqacha nomlanishi, yoki (b) boshqa agent
taklif qilgan usulning takrori. Bu vosita ikkalasini ham topadi, shunda
ko'rik «494 ta qaror» emas, «shuncha guruh + shuncha yangi» bo'ladi.

Tashqi API ISHLATILMAYDI (loyiha qoidasi): o'xshashlik `difflib` va
so'zlar kesishmasi bilan hisoblanadi.

Ishlatish:
    python tools/qbank/usul_oxshash.py                 # umumiy hisobot
    python tools/qbank/usul_oxshash.py --chek 0.75     # bo'sag'ani o'zgartirish
    python tools/qbank/usul_oxshash.py --md fayl.md    # markdown yozish
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Ma'no tashimaydigan, deyarli har nomda uchraydigan so'zlar. Ular
# hisobga olinsa har bir taklif har biriga «o'xshash» bo'lib chiqadi.
TO_SOZLAR = {"va", "uchun", "bilan", "orqali", "boyicha", "dan", "ni", "ning",
             "usuli", "topish", "aniqlash", "hisoblash", "masala", "masalasi"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").lower()
    s = s.replace("'", "").replace("`", "").replace("’", "")
    return re.sub(r"[^a-z0-9\s]+", " ", s)


def sozlar(s: str) -> set[str]:
    return {w for w in norm(s).split() if len(w) > 2 and w not in TO_SOZLAR}


def yaqinlik(a: str, b: str) -> float:
    """0..1. So'zlar kesishmasi va harflar ketma-ketligining o'rtachasi.

    Yolg'iz `SequenceMatcher` uzun nomlarda past ball beradi, yolg'iz
    so'z kesishmasi esa tartibni umuman hisobga olmaydi — ikkalasi birga
    ishonchliroq.
    """
    sa, sb = sozlar(a), sozlar(b)
    if not sa or not sb:
        return 0.0
    jaccard = len(sa & sb) / len(sa | sb)
    ketma = SequenceMatcher(None, norm(a), norm(b)).ratio()
    return (jaccard + ketma) / 2


def _oqish(conn: sqlite3.Connection):
    takliflar = conn.execute(
        "SELECT id, subtopic_id, proposed_name AS name"
        "  FROM method_type_proposals WHERE status IS NULL OR status='pending'"
        " ORDER BY subtopic_id, id").fetchall()
    # Fizika usullari: `subject_id` `method_types` da yo'q, shuning uchun
    # qism mavzu orqali cheklaymiz — taqqoslash baribir qism mavzu ichida.
    mavjud = conn.execute(
        "SELECT id, subtopic_id, name FROM method_types"
        " WHERE subtopic_id IN (SELECT DISTINCT subtopic_id"
        "                         FROM method_type_proposals)").fetchall()
    return takliflar, mavjud


def hisobot(chek: float) -> list[str]:
    conn = sqlite3.connect(BAZA)
    conn.row_factory = sqlite3.Row
    try:
        takliflar, mavjud = _oqish(conn)
    finally:
        conn.close()

    # Mavjud usullarni qism mavzu bo'yicha indekslaymiz: taqqoslash SHU
    # qism mavzu ichida bo'ladi, aks holda 494 x 1692 taqqoslash ma'nosiz
    # o'xshashliklar beradi (masalan har bo'limda «Kuchni topish» bor).
    qism: dict[int, list] = {}
    for m in mavjud:
        qism.setdefault(m["subtopic_id"], []).append(m)

    satrlar: list[str] = []
    mavjudga_yaqin = takrorlar = yangi = 0
    korilgan: set[int] = set()

    for i, t in enumerate(takliflar):
        if t["id"] in korilgan:
            continue
        # 1) Mavjud taksonomiyada o'xshashi bormi
        eng = None
        for m in qism.get(t["subtopic_id"], []):
            y = yaqinlik(t["name"], m["name"])
            if eng is None or y > eng[0]:
                eng = (y, m)
        # 2) Boshqa takliflar orasida takrori bormi
        egizaklar = []
        for t2 in takliflar[i + 1:]:
            if t2["id"] in korilgan or t2["subtopic_id"] != t["subtopic_id"]:
                continue
            if yaqinlik(t["name"], t2["name"]) >= chek:
                egizaklar.append(t2)
                korilgan.add(t2["id"])

        if eng and eng[0] >= chek:
            mavjudga_yaqin += 1
            satrlar.append(
                f"\n[{t['id']:>4}] qism {t['subtopic_id']}  {t['name']}\n"
                f"       MAVJUDGA YAQIN ({eng[0]:.2f}) -> "
                f"usul {eng[1]['id']}: {eng[1]['name']}")
        elif egizaklar:
            takrorlar += 1
            satrlar.append(
                f"\n[{t['id']:>4}] qism {t['subtopic_id']}  {t['name']}\n"
                + "\n".join(f"       EGIZAK [{e['id']:>4}] {e['name']}"
                            for e in egizaklar))
        else:
            yangi += 1

    bosh = [f"Kutayotgan takliflar : {len(takliflar)}",
            f"Bo'sag'a             : {chek:.2f}",
            f"Mavjudga yaqin       : {mavjudga_yaqin}  (birlashtirish nomzodi)",
            f"O'zaro egizak        : {takrorlar}  (guruh boshlari)",
            f"Chinakam yangi       : {yangi}",
            "",
            "DIQQAT: bu RO'YXAT, qaror EMAS. Har birini odam tasdiqlashi",
            "kerak — o'xshash nom har doim ham bir xil usul degani emas."]
    return bosh + satrlar


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chek", type=float, default=0.70)
    p.add_argument("--md", type=Path)
    a = p.parse_args(argv)
    satrlar = hisobot(a.chek)
    matn = "\n".join(satrlar)
    if a.md:
        a.md.write_text("# Usul takliflari — o'xshashlik tahlili\n\n```\n"
                        + matn + "\n```\n", encoding="utf-8")
        print(f"Yozildi: {a.md}")
        print("\n".join(satrlar[:8]))
    else:
        # Konsol kodlash sahifasi (cp1251) o'zbekcha belgilarni ko'tara
        # olmasligi mumkin — hisobot yo'qolmasin.
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(matn)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
