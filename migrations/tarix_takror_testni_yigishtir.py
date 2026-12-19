# -*- coding: utf-8 -*-
"""Bir xil matnli tarix testlarini bittaga qoldirish.

NEGA. 05.09.2026 da o'lchandi: 702 ta tarix testining 184 ta savol matni
takror edi, ortiqcha 389 qator — ba'zi savol 6 martagacha. Sabab: bitta
savol bir nechta manba PDF da uchraydi («TMS.MART-3» va «MAXSUS MART-28»
deyarli bir xil to'plam), har biri alohida bank yozuvi bo'ladi, `tests`
esa bank yozuvi bo'yicha takrorni to'sadi (`source='bank:<id>'`), matn
bo'yicha emas. O'quvchi 30 talik sessiyada bitta savolni qayta-qayta
ko'rardi.

NIMA QILINADI. Har `(topic_id, question_text)` juftligidan ENG KICHIK
`id` li qator qoladi (u eng avval kiritilgani — o'quvchi javoblari ham
ko'proq shunga tegishli). Qolganlari o'chiriladi, lekin avval
`test_attempts.test_id` saqlanib qoladigan qatorga ko'chiriladi — aks
holda o'quvchining javob tarixi «yo'q test» ga qarab qoladi.

KALIT ZIDLIGI. 184 guruhning 183 tasida to'g'ri javob MATNI bir xil
(faqat variantlar tartibi boshqa — shuning uchun harf farq qiladi).
Bittasida ikki manba zid: «1980-yillar oxirida YIH davlatlari orasida eng
kam taraqqiy etgan davlat» — «TMS 19-mart» Portugaliya, «TMS.MART-5»
Gretsiya deydi. Eng kichik id qoladi, ya'ni Portugaliya (YIH ga 1986-yilda
kirgan Portugaliya o'sha paytdagi eng past ko'rsatkichli a'zo edi). Skript
bunday zidlikni ishlashda ALOHIDA chiqaradi — yangi zid chiqsa ko'rinadi.

FAQAT TARIX. Boshqa fanlarda takror boshqacha sababdan bo'lishi mumkin
(masalan bir savol ataylab ikki mavzuda) — ular tegilmaydi.

    python -m migrations.tarix_takror_testni_yigishtir          # ko'rish
    python -m migrations.tarix_takror_testni_yigishtir --yoz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5


def _javob_matni(db: sqlite3.Connection, test_id: int) -> str | None:
    """Testning to'g'ri javobi — HARF emas, MATN.

    Bir xil savol turli manbada turli tartibda yozilgani uchun harf
    («B» yoki «C») o'z-o'zidan zidlik degani emas.
    """
    r = db.execute("SELECT options, correct_option_id FROM tests WHERE id=?",
                   (test_id,)).fetchone()
    if not r:
        return None
    try:
        for v in json.loads(r[0] or "[]"):
            if v.get("id") == r[1]:
                return " ".join(str(v.get("text", "")).split()).lower()
    except (ValueError, AttributeError):
        pass
    return None


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--fan", type=int, default=FAN_ID)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    db = sqlite3.connect(a.baza)
    qatorlar = db.execute("""
        SELECT te.id, te.topic_id, te.question_text
          FROM tests te JOIN topics t ON t.id = te.topic_id
         WHERE t.subject_id = ?
         ORDER BY te.id
    """, (a.fan,)).fetchall()

    korilgan: dict[tuple, int] = {}
    ochiriladi: list[tuple[int, int]] = []      # (o'chadigan, qoladigan)
    for tid, topic_id, matn in qatorlar:
        kalit = (topic_id, (matn or "").strip())
        if kalit in korilgan:
            ochiriladi.append((tid, korilgan[kalit]))
        else:
            korilgan[kalit] = tid

    # Kalit matni zid guruhlar — qo'lda ko'rish uchun.
    javob = {}
    for tid, topic_id, matn in qatorlar:
        kalit = (topic_id, (matn or "").strip())
        javob.setdefault(kalit, set()).add(_javob_matni(db, tid))
    zid = [k for k, v in javob.items() if len(v) > 1]

    urinish = 0
    if ochiriladi:
        belgi = ",".join("?" * len(ochiriladi))
        urinish = db.execute(
            f"SELECT count(*) FROM test_attempts WHERE test_id IN ({belgi})",
            [x[0] for x in ochiriladi]).fetchone()[0]

    print(f"Tarix testi: {len(qatorlar)}, qoladi: {len(korilgan)}, "
          f"o'chadi: {len(ochiriladi)}, ko'chadigan javob: {urinish}")
    if zid:
        print(f"DIQQAT — javob matni zid {len(zid)} guruh:")
        for _t, matn in zid:
            print(f"  ! {' '.join(matn.split())[:70]} -> {javob[(_t, matn)]}")
    for eski, yangi in ochiriladi[:5]:
        matn = db.execute("SELECT question_text FROM tests WHERE id=?",
                          (yangi,)).fetchone()[0]
        print(f"  {eski} -> {yangi} | {' '.join(matn.split())[:64]}")

    if a.yoz:
        for eski, yangi in ochiriladi:
            db.execute("UPDATE test_attempts SET test_id=? WHERE test_id=?",
                       (yangi, eski))
            db.execute("DELETE FROM tests WHERE id=?", (eski,))
        db.commit()
        print("Yig'ishtirildi.")
    else:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
