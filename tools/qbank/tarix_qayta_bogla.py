# -*- coding: utf-8 -*-
"""Tarix testlarini MS daraxtidan DARSLIK daraxtiga ko'chirish.

NEGA. 05.09.2026 da tarix darslik tuzilmasiga o'tkazildi
(`migrations/seed_tarix_darslik.py`), MS daraxti esa arxivlandi
(`migrations/tarix_ms_arxiv.py`). Test qism mavzuga faqat
`tests.method_type_id -> method_types.subtopic_id` zanjiri orqali
bog'lanadi, ya'ni ko'chirilmagan test yangi daraxtda KO'RINMAYDI.

NIMA KO'CHADI. TESTNING O'ZI: `tests.method_type_id` yangi qism
mavzuning usul turiga, `tests.topic_id` esa yangi darsga o'tadi.
`method_types` qatorlari JOYIDA QOLADI — batafsili `kochir()` ichidagi
izohda (bir marta ko'chirib ko'rilgan edi va MS tasnifining mavzu
darajasidagi usullarini olib ketib, savol tasniflashni buzgan edi).
Lokalda `question_bank_v2` ham yangilanadi.

QANDAY BOG'LANADI. Nom bo'yicha avtomatik moslik ISHONCHSIZ (o'lchandi:
testli 93 qism mavzudan faqat 11 tasi 0.75 dan yuqori ball oldi), shuning
uchun qaror `data/tarix_qayta_moslik.json` faylida QO'LDA saqlanadi —
`data/qbank_partiya/tasnif.json` qanday ishlasa, shunday. `--taklif`
o'sha faylning andozasini va ko'rish uchun markdown jadval yasaydi.

    python tools/qbank/tarix_qayta_bogla.py --taklif
    python tools/qbank/tarix_qayta_bogla.py --korish
    python tools/qbank/tarix_qayta_bogla.py --yoz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))
from usul_oxshash import yaqinlik                      # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
MOSLIK = ILDIZ / "data" / "tarix_qayta_moslik.json"
HISOBOT = ILDIZ / "docs" / "TARIX-QAYTA-BOGLASH.md"

FAN_ID = 5
NOMZOD = 3          # jadvalda ko'rsatiladigan nomzodlar soni


def eski_qismlar(db: sqlite3.Connection) -> list[dict]:
    """Arxivlangan MS daraxtidagi TESTI BOR qism mavzular."""
    qatorlar = db.execute("""
        SELECT s.id, s.name, t.name_uz_lat, COUNT(DISTINCT te.id)
        FROM subtopics s
        JOIN topics t        ON t.id = s.topic_id
        JOIN method_types m  ON m.subtopic_id = s.id
        LEFT JOIN tests te   ON te.method_type_id = m.id
        WHERE t.subject_id = ? AND t.code LIKE 'tr\\_%' ESCAPE '\\'
        GROUP BY s.id
        HAVING COUNT(DISTINCT te.id) > 0
        ORDER BY COUNT(DISTINCT te.id) DESC, s.id
    """, (FAN_ID,)).fetchall()
    return [{"id": r[0], "nom": r[1], "mavzu": r[2], "test": r[3]}
            for r in qatorlar]


def yangi_qismlar(db: sqlite3.Connection) -> list[dict]:
    """Darslik daraxtining qism mavzulari."""
    qatorlar = db.execute("""
        SELECT s.id, s.name, t.id, t.name_uz_lat, t.section_no
        FROM subtopics s JOIN topics t ON t.id = s.topic_id
        WHERE t.code LIKE 'trd\\_%' ESCAPE '\\'
        ORDER BY t.section_no, t."order", s."order"
    """).fetchall()
    return [{"id": r[0], "nom": r[1], "mavzu_id": r[2], "mavzu": r[3],
             "sinf": r[4]} for r in qatorlar]


def nomzodlar(eski: dict, yangi: list[dict], n: int = NOMZOD) -> list[tuple]:
    """Eng yaqin `n` ta qism mavzu — nom VA mavzu nomi bo'yicha.

    Ikkalasining kattasi olinadi: MS qism mavzusining nomi ba'zan
    darslikdagi DARS nomiga yaqin (masalan «Qadimgi Xorazm»), ba'zan esa
    dars ichidagi qism sarlavhasiga.
    """
    ballar = []
    for y in yangi:
        ball = max(yaqinlik(eski["nom"], y["nom"]),
                   yaqinlik(eski["nom"], y["mavzu"]))
        ballar.append((ball, y))
    ballar.sort(key=lambda x: -x[0])
    return ballar[:n]


def taklif(db: sqlite3.Connection, chek: float) -> None:
    eski = eski_qismlar(db)
    yangi = yangi_qismlar(db)

    andoza: dict[str, int | None] = {}
    satrlar = ["# Tarix testlarini darslik daraxtiga ko'chirish", "",
               f"Eski (MS) qism mavzu: {len(eski)}, test: "
               f"{sum(e['test'] for e in eski)}. "
               f"Yangi daraxtdagi qism mavzu: {len(yangi)}.", "",
               "Avtomatik taklif — `usul_oxshash.yaqinlik`. "
               f"`{chek}` dan past ball QO'LDA tekshirilishi kerak.", "",
               "| eski id | eski qism mavzu | MS mavzusi | test | taklif | "
               "yangi id | ball |", "|---|---|---|---|---|---|---|"]

    aniq = past = 0
    for e in eski:
        top = nomzodlar(e, yangi)
        ball, y = top[0]
        if ball >= chek:
            aniq += 1
            andoza[str(e["id"])] = y["id"]
        else:
            past += 1
            andoza[str(e["id"])] = None
        satrlar.append(
            f"| {e['id']} | {e['nom'][:50]} | {e['mavzu'][:30]} | {e['test']} "
            f"| {y['sinf']}-sinf · {y['mavzu'][:32]} · {y['nom'][:32]} "
            f"| {y['id']} | {ball:.2f} |")
        for b2, y2 in top[1:]:
            satrlar.append(
                f"| | | | | ↳ {y2['sinf']}-sinf · {y2['mavzu'][:32]} · "
                f"{y2['nom'][:32]} | {y2['id']} | {b2:.2f} |")

    satrlar += ["", f"Taklif qabul qilindi: **{aniq}**, "
                f"qo'lda tekshirish kerak: **{past}**."]
    HISOBOT.write_text("\n".join(satrlar), encoding="utf-8")
    if not MOSLIK.exists():
        MOSLIK.write_text(json.dumps(andoza, ensure_ascii=False, indent=1),
                          encoding="utf-8")
        print(f"Andoza yozildi: {MOSLIK}")
    else:
        print(f"{MOSLIK.name} allaqachon bor — ustiga yozilmadi.")
    print(f"Jadval: {HISOBOT}")
    print(f"Avtomatik taklif: {aniq}, qo'lda: {past}")


def kochir(db: sqlite3.Connection, yozamiz: bool) -> None:
    if not MOSLIK.exists():
        print("XATO: moslik fayli yo'q. Avval --taklif bering:", MOSLIK)
        return

    moslik = {int(k): v for k, v in
              json.loads(MOSLIK.read_text(encoding="utf-8")).items() if v}
    yangi = {y["id"]: y for y in yangi_qismlar(db)}

    # `question_bank_v2` — mualliflik jadvali, u FAQAT lokalda bor.
    # Serverga savollar `tests` bo'lib ko'chadi (`tools/qbank/baza_eksport.py`),
    # shuning uchun serverda bu bo'lakni jimgina o'tkazib yuboramiz.
    bank_bor = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' "
        "AND name='question_bank_v2'").fetchone() is not None

    test = savol = xato = 0
    for eski_sid, yangi_sid in sorted(moslik.items()):
        y = yangi.get(yangi_sid)
        if y is None:
            print(f"  ! yangi qism topilmadi: {yangi_sid} (eski {eski_sid})")
            xato += 1
            continue

        # USUL TURI JOYIDA QOLADI, TEST KO'CHADI.
        #
        # Avval `method_types` qatorining o'zi ko'chirilgan edi va shunda MS
        # tasnifining MAVZU darajasidagi usullari (Y-2, jadval, Eyler-Venn,
        # xarita — har mavzuga bittadan, birinchi qism mavzusida turadi)
        # ham birga ketib qoldi. Natijada `tools/qbank/tarix_usul.py` ning
        # zaxira qidiruvi ishlamay qoldi va yangi savollarni tasniflash
        # buzildi (`tests/qbank/test_tarix.py` shuni ushladi).
        #
        # Darslik daraxtida «usul turi» tushunchasi yo'q — har qism
        # mavzuning bitta texnik usuli bor (`seed_tarix_darslik.py`), test
        # o'shanga ulanadi.
        nishon = db.execute(
            "SELECT id FROM method_types WHERE subtopic_id=? "
            'ORDER BY "order", id LIMIT 1', (y["id"],)).fetchone()
        if nishon is None:
            print(f"  ! yangi qismda usul turi yo'q: {yangi_sid}")
            xato += 1
            continue

        idlar = [r[0] for r in db.execute(
            "SELECT id FROM method_types WHERE subtopic_id=?", (eski_sid,))]
        belgi = ",".join("?" * len(idlar))
        test += db.execute(
            f"SELECT count(*) FROM tests WHERE method_type_id IN ({belgi})",
            idlar).fetchone()[0]
        if bank_bor:
            savol += db.execute(
                "SELECT count(*) FROM question_bank_v2 WHERE subtopic_id=?",
                (eski_sid,)).fetchone()[0]

        if yozamiz:
            db.execute(
                f"UPDATE tests SET method_type_id=?, topic_id=? "
                f"WHERE method_type_id IN ({belgi})",
                [nishon[0], y["mavzu_id"], *idlar])
        if yozamiz and bank_bor:
            db.execute(
                "UPDATE question_bank_v2 SET subtopic_id=?, topic_id=?, "
                f"method_type_id=? WHERE subtopic_id=? "
                f"OR method_type_id IN ({belgi})",
                [y["id"], y["mavzu_id"], nishon[0], eski_sid, *idlar])

    if yozamiz:
        db.commit()
    print(f"Qism mavzu: {len(moslik)}, test: {test}, "
          f"bank savoli: {savol}, xato: {xato}")
    if not yozamiz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--taklif", action="store_true")
    p.add_argument("--korish", action="store_true")
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--chek", type=float, default=0.62)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()
    if not (a.taklif or a.korish or a.yoz):
        p.error("--taklif, --korish yoki --yoz bering")

    db = sqlite3.connect(a.baza)
    try:
        if a.taklif:
            taklif(db, a.chek)
        else:
            kochir(db, a.yoz)
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
