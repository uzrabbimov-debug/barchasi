# -*- coding: utf-8 -*-
"""Tarix taksonomiyasi — DARSLIK tuzilmasi (6–11-sinf) Exceldan.

NEGA. Bazadagi tarix Milliy sertifikat (MS) tasnifida edi: 3 bo'lim ->
51 mavzu -> 426 qism mavzu (`seed_tarix_taksonomiya.py`). Mutaxassis esa
video yuklaganda darslik bo'yicha ishlaydi — «6-sinf -> Nil vodiysi va
uning aholisi -> MISR – NIL IN'OMI». MS tasnifi bilan u o'zi bilgan darsni
topa olmaydi. 05.09.2026 da qaror qilindi: video yuklash va o'quv oqimi
darslik tuzilmasida ketsin, MS daraxti arxivlansin
(`migrations/tarix_ms_arxiv.py`).

MOSLASHTIRISH:

    Excel varag'i ("6-sinf")   -> `topics.section_no` = 6, `section` =
                                  varaqning sarlavha qatori
    «Katta mavzular» ustuni    -> `topics` (dars)
    «Mavzu ichidagi qism...»   -> `subtopics`

Ikkita nozik joy:

1. 339 darsdan 188 tasida qism mavzu KO'RSATILMAGAN (ayniqsa 9- va
   11-sinfda). Video `lessons.subtopic_id` ga bog'lanadi
   (`bot/handlers/ekspert/expert_flow.py`), ya'ni qism mavzusi yo'q darsga video
   yuklab bo'lmaydi. Shuning uchun bunday darsga darsning O'Z nomi bilan
   bitta qism mavzu yaratiladi.

2. Har qism mavzuga bitta `method_type` qo'shiladi. Sababi ikki tomonlama:
   test qism mavzuga faqat `tests.method_type_id -> method_types.subtopic_id`
   zanjiri orqali bog'lanadi, va mutaxassis panelidagi blok ro'yxati
   `MethodType.section_no` bo'yicha guruhlanadi (`expert_flow.py:132`) —
   usulsiz blok umuman ko'rinmaydi.

BARQARORLIK. `topics.code` = `trd_<sinf>_<№>` — eksport/import zanjirining
yagona kaliti (`tools/qbank/baza_eksport.py`), MS ning `tr_*` kodlari bilan
to'qnashmaydi. `subtopics.source_id` ga OFFSET beriladi: bu ustun butun
baza bo'ylab global va matematikada 1..230, tarix MS da 1..426 band.

Ishlatilishi:
    python -m migrations.seed_tarix_darslik            # quruq ko'rish
    python -m migrations.seed_tarix_darslik --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MANBA = ILDIZ / "fanlar" / "tarix" / "mundarija" / \
    "Tarix_Mavzu_va_qism_mavzular.xlsx"

FAN_ID = 5
IKONKA = "📜"
MAQSAD = "sertifikat"

# `subtopics.source_id` boshlanish nuqtasi — yuqoridagi izohga qarang.
OFFSET = 60000

# `topics.name_uz_lat` — VARCHAR(128).
NOM_MAKS = 128


def _matn(v) -> str:
    """Katakni tozalash: bo'sh joylar yig'iladi, chetlari kesiladi."""
    return " ".join(str(v or "").split())


def varaq_oqi(ws) -> tuple[str, list[dict]]:
    """Bitta sinf varag'i -> (sarlavha, darslar ro'yxati).

    Excel shakli: 1-qator sarlavha (`№ | Katta mavzular | Mavzu ichidagi
    qism mavzular`), 2-qator sinf nomi, keyin darslar. Dars qatorida `№`
    to'ldirilgan; keyingi bo'sh `№` li qatorlar — o'sha darsning qism
    mavzulari.
    """
    qatorlar = list(ws.iter_rows(values_only=True))
    sarlavha = ""
    darslar: list[dict] = []
    joriy: dict | None = None

    for r in qatorlar[1:]:
        v = (list(r) + [None, None, None])[:3]
        no, katta, qism = _matn(v[0]), _matn(v[1]), _matn(v[2])

        if not no and katta and not qism and not darslar:
            sarlavha = katta          # «6-sinf. Qadimgi dunyo tarixi»
            continue

        if no.isdigit():
            joriy = {"no": int(no), "nom": katta, "qism": []}
            darslar.append(joriy)
            if qism:
                joriy["qism"].append(qism)
        elif qism and joriy is not None:
            joriy["qism"].append(qism)

    return sarlavha, [d for d in darslar if d["nom"]]


def oqi(manba: Path) -> list[dict]:
    """Hamma varaq -> tekis dars ro'yxati (sinf, sarlavha bilan)."""
    wb = openpyxl.load_workbook(manba, read_only=True, data_only=True)
    natija = []
    for nomi in wb.sheetnames:
        sinf = int(_matn(nomi).split("-")[0])
        sarlavha, darslar = varaq_oqi(wb[nomi])
        # `№` VARAQ ICHIDA QAYTA BOSHLANADI: 7-sinf varag'ida avval
        # «O'zbekiston tarixi» 1..N, keyin «Jahon tarixi» yana 1..M
        # (o'lchandi: 6 varaqda 136 ta takroriy (sinf, №) juftligi).
        # Shuning uchun kod Excel raqamidan emas, varaq ichidagi TARTIBdan
        # yasaladi — aks holda ikkinchi kitob birinchisining ustiga yozadi.
        for i, d in enumerate(darslar, 1):
            d["sinf"] = sinf
            d["tartib"] = i
            d["bolim"] = sarlavha or nomi
            natija.append(d)
    return natija


def yoz(db: sqlite3.Connection, darslar: list[dict], yozamiz: bool) -> dict:
    stat = {"topic_yangi": 0, "topic_bor": 0, "topic_nom": 0,
            "subtopic_yangi": 0, "subtopic_bor": 0,
            "usul_yangi": 0, "usul_bor": 0, "toldirilgan": 0}

    src = OFFSET
    for tartib, d in enumerate(darslar, 1):
        kod = f"trd_{d['sinf']}_{d['tartib']:03d}"
        nom = d["nom"][:NOM_MAKS]

        bor = db.execute("SELECT id, name_uz_lat FROM topics WHERE code=?",
                         (kod,)).fetchone()
        if bor:
            tid = bor[0]
            stat["topic_bor"] += 1
            # Excel tuzatilib qayta yuklansa nom YANGILANSIN — aks holda
            # bazada eski, xato yozilgan nom qolib ketadi.
            if bor[1] != nom:
                stat["topic_nom"] += 1
                if yozamiz:
                    db.execute("UPDATE topics SET name_uz_lat=?, name_uz_cyr=? "
                               "WHERE id=?", (nom, nom, tid))
        else:
            stat["topic_yangi"] += 1
            if yozamiz:
                cur = db.execute(
                    """INSERT INTO topics (code, name_uz_lat, name_uz_cyr,
                           description, icon, "order", target_goal, subject_id,
                           section_no, section)
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (kod, nom, nom, None, IKONKA, tartib, MAQSAD, FAN_ID,
                     d["sinf"], d["bolim"]))
                tid = cur.lastrowid
            else:
                tid = -tartib

        # Qism mavzusi ko'rsatilmagan dars — darsning o'zi qism bo'ladi.
        qismlar = d["qism"] or [d["nom"]]
        if not d["qism"]:
            stat["toldirilgan"] += 1

        for i, qnom in enumerate(qismlar, 1):
            src += 1
            sid = None
            bor = db.execute(
                "SELECT id FROM subtopics WHERE topic_id=? AND source_id=?",
                (tid, src)).fetchone()
            if bor:
                sid = bor[0]
                stat["subtopic_bor"] += 1
            else:
                stat["subtopic_yangi"] += 1
                if yozamiz:
                    cur = db.execute(
                        """INSERT INTO subtopics (topic_id, name, "order",
                               source_id, created_at)
                           VALUES (?,?,?,?, datetime('now'))""",
                        (tid, qnom[:256], i, src))
                    sid = cur.lastrowid

            if sid is None:            # quruq rejim
                stat["usul_yangi"] += 1
                continue

            bor = db.execute(
                "SELECT id FROM method_types WHERE subtopic_id=? AND name=?",
                (sid, qnom[:300])).fetchone()
            if bor:
                stat["usul_bor"] += 1
                continue
            stat["usul_yangi"] += 1
            if yozamiz:
                db.execute(
                    """INSERT INTO method_types
                       (subtopic_id, topic_id, section_no, name, "order",
                        created_at, name_locked)
                       VALUES (?,?,?,?,?, datetime('now'), 1)""",
                    (sid, tid, d["sinf"], qnom[:300], 1))

    return stat


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="bazaga yozadi")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--manba", default=str(MANBA))
    a = p.parse_args()

    manba = Path(a.manba)
    if not manba.exists():
        print("XATO: manba topilmadi:", manba)
        return 1

    darslar = oqi(manba)
    qism_soni = sum(len(d["qism"]) or 1 for d in darslar)
    print(f"Excel: {len(darslar)} dars, {qism_soni} qism mavzu "
          f"(sinflar: {sorted({d['sinf'] for d in darslar})})")

    db = sqlite3.connect(a.baza)
    try:
        stat = yoz(db, darslar, a.yoz)
        if a.yoz:
            db.commit()
        else:
            db.rollback()
    finally:
        db.close()

    print("Mavzu:  yangi {topic_yangi}, bor {topic_bor}, "
          "nomi yangilandi {topic_nom}".format(**stat))
    print("Qism:   yangi {subtopic_yangi}, bor {subtopic_bor}, "
          "darsdan to'ldirilgan {toldirilgan}".format(**stat))
    print("Usul:   yangi {usul_yangi}, bor {usul_bor}".format(**stat))
    if not a.yoz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
