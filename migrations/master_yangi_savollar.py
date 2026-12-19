# -*- coding: utf-8 -*-
"""MASTER BAZADAN YANGI SAVOLLARNI JONLI BAZAGA KO'CHIRISH.

NIMA UCHUN ALOHIDA VOSITA
Master bazada 18 326 nashrga tayyor savol bor, lekin ularning katta
qismi jonli bazada ALLAQACHON turibdi — bir xil savol, boshqa
`source` kaliti bilan (avvalgi importlardan). Ularni qayta yozish
butun bankni ikki nusxaga bo'lib yuborardi: o'quvchi bitta savolni
ikki marta ko'rardi va kvota bekorga sarflanardi. Shuning uchun bu
vosita:

  * har savolni POYA IZI bo'yicha jonli baza bilan solishtiradi va
    borini O'TKAZIB YUBORADI;
  * `source = 'master:<question_id>'` kaliti bilan yozadi, ya'ni
    ikkinchi marta yugurtirilsa ham takror qo'shmaydi.

MAVZU TANLASH TUZOG'I
Jonli bazada mavzu nomi TAKRORLANADI: matematikaning deyarli har
mavzusi ikki qatorda — biri `section_no > 0` (o'quvchiga ko'rinadi),
egizagi `0` (ko'rinmaydi). Nomni oddiy lug'atga yozish oxirgi
qatorni qoldiradi va u ko'pincha ko'rinmaydigani bo'lib chiqadi —
savollar bazaga tushadi, lekin o'quvchiga YETIB BORMAYDI. Shuning
uchun tanlov aniq: avval `section_no > 0`, keyin kichik `id`.

RASM QOIDASI
Rasm talab qiladigan, lekin bog'lanishi tasdiqlanmagan savol
YOZILMAYDI. «Fayl bor» degani «shu savolning rasmi» degani emas;
noto'g'ri chizma o'quvchini xato javobga olib boradi.

ISHLATISH
    python -m migrations.master_yangi_savollar            # sanaydi
    python -m migrations.master_yangi_savollar --yoz      # yozadi
    python -m migrations.master_yangi_savollar --baza X   # nusxada mashq
"""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import re
import sqlite3
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
JONLI = ILDIZ / "data" / "ai_ustoz.db"
MANBA = ILDIZ / "data" / "master_nashr.json.gz"

# Master fan raqami -> jonli baza fan raqami. Ikkisi bir xil
# bo'lishi SHART EMAS, shuning uchun xarita ochiq yoziladi.
FAN_XARITA = {1: 1, 4: 4, 5: 5, 7: 7}

OCHIQ_TURLAR = ("OPEN", "NUMERIC", "SHORT_ANSWER")
# `bot/database.py`: ochiq savolda `correct_option_id` da javob emas,
# sentinel turadi — ustun 2 belgilik, `record_attempt` esa aynan shu
# sentinel bilan solishtiradi. Javobning o'zi `open_answer` da.
OCHIQ_TOGRI = "="


def iz(s: str) -> str:
    """Poya izi — takrorni tanish uchun normallashtirilgan matn."""
    s = unicodedata.normalize("NFKC", (s or "").lower())
    for x in ("ʻ", "ʼ", "’", "‘", "`", "'"):
        s = s.replace(x, "")
    s = re.sub(r"[^a-z0-9Ѐ-ӿ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()[:90]


def mavzu_xaritasi(kon: sqlite3.Connection) -> dict:
    """(fan, nom) -> o'quvchiga KO'RINADIGAN mavzu id si."""
    eng_yaxshi: dict[tuple, tuple] = {}
    for tid, fan, nom, sec in kon.execute(
            "select id, subject_id, name_uz_lat, coalesce(section_no, 0) "
            "from topics"):
        kalit = (fan, (nom or "").strip().lower())
        ustunlik = (0 if (sec or 0) > 0 else 1, tid)
        if kalit not in eng_yaxshi or ustunlik < eng_yaxshi[kalit][0]:
            eng_yaxshi[kalit] = (ustunlik, tid)
    return {k: v[1] for k, v in eng_yaxshi.items()}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(JONLI))
    p.add_argument("--manba", default=str(MANBA))
    a = p.parse_args()

    manba = Path(a.manba)
    if not manba.exists():
        raise SystemExit(f"manba yo'q: {manba}")
    with gzip.open(manba, "rt", encoding="utf-8") as f:
        savollar = json.load(f)

    kon = sqlite3.connect(a.baza)
    kon.execute("PRAGMA foreign_keys = ON")

    mavjud_iz = {iz(q) for (q,) in kon.execute(
        "select question_text from tests")}
    mavjud_manba = {s for (s,) in kon.execute(
        "select source from tests where source like 'master:%'")}
    xarita = mavzu_xaritasi(kon)

    yozildi = 0
    sabab: collections.Counter = collections.Counter()
    fan_sanoq: collections.Counter = collections.Counter()

    for s in savollar:
        fan = FAN_XARITA.get(s["subject_id"])
        kalit_manba = f"master:{s['question_id']}"

        if kalit_manba in mavjud_manba:
            sabab["ALLAQACHON_MASTER_KALITI_BILAN"] += 1
            continue
        poya_izi = iz(s["stem"])
        if poya_izi in mavjud_iz:
            sabab["POYA_IZI_JONLI_BAZADA_BOR"] += 1
            continue
        if s.get("rasm_tasdiqlanmagan"):
            sabab["RASM_BOGLANISHI_TASDIQLANMAGAN"] += 1
            continue

        tid = xarita.get((fan, (s["topic_name"] or "").strip().lower()))
        if tid is None:
            sabab["MAVZU_JONLI_BAZADA_YOQ"] += 1
            continue

        ochiq = (s["question_type"] or "").upper() in OCHIQ_TURLAR
        kalit = (s["answer_key"] or "").strip()
        if not kalit:
            sabab["KALIT_YOQ"] += 1
            continue
        if not ochiq:
            belgilar = [v["id"] for v in s["options"]]
            if len(belgilar) < 2:
                sabab["VARIANT_YETARLI_EMAS"] += 1
                continue
            if kalit not in belgilar:
                sabab["KALIT_VARIANTLAR_ICHIDA_YOQ"] += 1
                continue

        if a.yoz:
            kon.execute(
                # `explanation` NOT NULL. Master bazada tushuntirish
                # YO'Q va uni o'ylab topish mumkin emas — bo'sh satr
                # yoziladi; jonli bazada ham shunday qatorlar bor.
                "insert into tests (topic_id, question_text, options, "
                "correct_option_id, answer_kind, open_answer, source, "
                "image_path, explanation, is_premium_only, is_published, "
                "is_ai_generated, difficulty, total_attempts, "
                "correct_attempts, created_at) "
                "values (?,?,?,?,?,?,?,?,'',0,1,0,0,0,0,datetime('now'))",
                (tid, s["stem"],
                 json.dumps([] if ochiq else s["options"],
                            ensure_ascii=False),
                 OCHIQ_TOGRI if ochiq else kalit,
                 "ochiq" if ochiq else "mcq",
                 kalit if ochiq else None,
                 kalit_manba, s.get("image_path")))
        mavjud_iz.add(poya_izi)
        yozildi += 1
        fan_sanoq[fan] += 1

    if a.yoz:
        kon.commit()
    else:
        kon.rollback()

    jami = kon.execute("select count(*) from tests").fetchone()[0]
    masterdan = kon.execute(
        "select count(*) from tests where source like 'master:%'").fetchone()[0]
    kon.close()

    print(f"baza            {a.baza}")
    print(f"rejim           {'YOZILDI' if a.yoz else 'quruq yugurish'}")
    print(f"manbadagi savol {len(savollar)}")
    print(f"qo'shiladi      {yozildi}  (fan bo'yicha {dict(fan_sanoq)})")
    print("o'tkazib yuborildi:")
    for k, v in sabab.most_common():
        print(f"   {k:<34}{v:>6}")
    print(f"bazadagi test   {jami}  (master kaliti bilan {masterdan})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
