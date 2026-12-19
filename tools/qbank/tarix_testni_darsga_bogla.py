# -*- coding: utf-8 -*-
"""Tarix testini DARSLIK MATNI bo'yicha to'g'ri darsga bog'lash.

NEGA. 06.09.2026 da foydalanuvchi ko'rsatdi: «6-sinf Tarixni birinchi
mavzusi ketyapti, test esa umuman boshqa mavzudan». O'lchandi — rost:
«Nil vodiysi va uning aholisi» darsida franklar va Merovinglar haqidagi
savollar turgan edi (ular 7-sinf Jahon tarixi mavzusi). Sabab: testlar
Milliy sertifikat daraxtidan darslik daraxtiga QISM MAVZU NOMI bo'yicha
ko'chirilgan edi (`tarix_qayta_bogla.py`), nom esa mazmunni bilmaydi.

YANGI BELGI — DARS MATNINING O'ZI. `tarix_darslik_matni.py` har darsning
darslikdagi matnini ajratib beradi. Savoldagi atamalar («Merovinglar»,
«Suasson», «1096-yil») qaysi darsda uchrasa, savol o'sha darsniki.
Kamdan-kam uchraydigan so'z ko'proq ball beradi (idf) — «bo'lgan» hamma
darsda bor, «Merovinglar» esa bittasida.

QAROR QOIDASI. Faqat ball YETARLI va ikkinchi nomzoddan sezilarli
ustun bo'lsagina bog'lanadi. Ishonchsizi darsga bog'lanmaydi: noto'g'ri
darsda turgan savol bo'sh darsdan YOMONROQ — o'quvchi mavzuni o'qib,
keyin butunlay boshqa savolga duch keladi va botga ishonchi yo'qoladi.

    python tools/qbank/tarix_testni_darsga_bogla.py --korish
    python tools/qbank/tarix_testni_darsga_bogla.py --korish --sinf 6
    python tools/qbank/tarix_testni_darsga_bogla.py --yoz
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "data" / "tarix_darslik_matn"
FAN_ID = 5

# Qaror chegaralari — quyidagi `--korish` chiqishida o'lchab tanlandi.
# O'LCHANDI 06.09.2026. Sinov to'plami — darslikning O'ZIDAN chiqarilgan
# 49 ta savol: ularning haqiqiy darsi `source_ref` dagi bet raqamidan
# aniq ma'lum. Chegara bo'yicha aniqlik/qamrov:
#
#     chek 0.0 -> qamrov 49/49, aniqlik 55%
#     chek 0.4 -> qamrov 38/49, aniqlik 68%
#     chek 0.5 -> qamrov 32/49, aniqlik 81%
#     chek 0.5 + ustunlik 1.1 -> qamrov 29/49, aniqlik 86%
#     chek 0.7 -> qamrov 16/49, aniqlik 87%
#
# 0.5 / 1.1 tanlandi: aniqlik 86% da qamrov hali 59%. Undan yuqorisi
# qamrovni yarmiga tushiradi-yu, aniqlikni deyarli oshirmaydi.
# Taqqoslash uchun: SHU 49 savolning eski bog'lanishi 0% to'g'ri edi.
CHEK = 0.50
USTUNLIK = 1.10

# Ma'no tashimaydigan, lekin har darsda uchraydigan so'zlar idf orqali
# o'zi tushib qoladi; bu ro'yxat faqat qisqa yordamchi so'zlar uchun.
QISQA = 4


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    for a in "‘’ʼ`´":
        s = s.replace(a, "'")
    s = re.sub(r"[^A-Za-z0-9']+", " ", s)
    return s.lower()


def belgilar(s: str) -> set[str]:
    """Matndan qidiruv belgilarini olish: uzun so'zlar va yillar."""
    t = norm(s)
    soz = {w for w in t.split() if len(w) >= QISQA}
    yil = set(re.findall(r"\b\d{3,4}\b", t))
    return soz | yil


def darslar() -> list[dict]:
    natija = []
    for fayl in sorted(MATN.glob("*-sinf.json")):
        for d in json.loads(fayl.read_text(encoding="utf-8")):
            if d.get("matn"):
                d["belgi"] = belgilar(d["matn"])
                natija.append(d)
    return natija


def idf(darslar: list[dict]) -> dict[str, float]:
    df = Counter()
    for d in darslar:
        df.update(d["belgi"])
    n = len(darslar)
    return {w: math.log(n / (1 + c)) for w, c in df.items()}


def ball(savol: set[str], dars: dict, og: dict[str, float]) -> float:
    umumiy = savol & dars["belgi"]
    if not umumiy:
        return 0.0
    jami = sum(max(og.get(w, 0.0), 0.0) for w in savol) or 1.0
    return sum(max(og.get(w, 0.0), 0.0) for w in umumiy) / jami


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--korish", action="store_true")
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--sinf", type=int, help="faqat shu sinf darslariga")
    p.add_argument("--chek", type=float, default=CHEK)
    p.add_argument("--ustunlik", type=float, default=USTUNLIK)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()
    if not (a.korish or a.yoz):
        p.error("--korish yoki --yoz bering")

    hamma = darslar()
    if a.sinf:
        hamma = [d for d in hamma if d["kod"].startswith(f"trd_{a.sinf}_")]
    if not hamma:
        print("Dars matni yo'q — avval tarix_darslik_matni.py ni ishlating.")
        return 1
    og = idf(hamma)

    db = sqlite3.connect(a.baza)
    kod_id = {r[1]: (r[0], r[2], r[3]) for r in db.execute(
        "SELECT id, code, name_uz_lat, section FROM topics WHERE subject_id=?",
        (FAN_ID,))}
    testlar = db.execute("""
        SELECT te.id, te.topic_id, te.question_text, te.options, t.name_uz_lat
          FROM tests te JOIN topics t ON t.id = te.topic_id
         WHERE t.subject_id = ?""", (FAN_ID,)).fetchall()

    qoldi = kochdi = uzildi = 0
    misol = []
    for tid, topic_id, matn, variant, eski_nom in testlar:
        savol = belgilar(f"{matn} {variant or ''}")
        ballar = sorted(((ball(savol, d, og), d) for d in hamma),
                        key=lambda x: -x[0])
        eng, ikki = ballar[0], (ballar[1] if len(ballar) > 1 else (0.0, None))
        ishonch = eng[0] >= a.chek and eng[0] >= ikki[0] * a.ustunlik
        nishon = kod_id.get(eng[1]["kod"])

        if not ishonch or nishon is None:
            uzildi += 1
            holat = "?"
            yangi_id = None
        elif nishon[0] == topic_id:
            qoldi += 1
            holat = "="
            yangi_id = topic_id
        else:
            kochdi += 1
            holat = "→"
            yangi_id = nishon[0]

        if len(misol) < 14 and holat != "=":
            misol.append(
                f" {holat} {eng[0]:.2f} | {' '.join(matn.split())[:52]:<52} "
                f"| {eski_nom[:26]:<26} -> "
                f"{(nishon[1][:26] if nishon and holat == '→' else '—')}")

        if a.yoz and yangi_id and yangi_id != topic_id:
            usul = db.execute(
                "SELECT m.id FROM method_types m JOIN subtopics s "
                'ON s.id=m.subtopic_id WHERE s.topic_id=? ORDER BY m."order", '
                "m.id LIMIT 1", (yangi_id,)).fetchone()
            if usul:
                db.execute("UPDATE tests SET topic_id=?, method_type_id=? "
                           "WHERE id=?", (yangi_id, usul[0], tid))
        if a.yoz and not ishonch:
            # Bog'lanmagan test o'quvchiga CHIQMAYDI, lekin o'chmaydi:
            # qo'lda tasniflash uchun bazada qoladi.
            db.execute("UPDATE tests SET is_published=0 WHERE id=?", (tid,))

    if a.yoz:
        db.commit()

    print(f"Test: {len(testlar)} | joyida: {qoldi} | ko'chdi: {kochdi} | "
          f"ishonchsiz (nashrdan olindi): {uzildi}")
    print("Misollar:")
    for m in misol:
        print(m)
    if not a.yoz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
