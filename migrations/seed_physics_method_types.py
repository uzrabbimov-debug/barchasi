# -*- coding: utf-8 -*-
"""Fizika usul turlari (misol turlari) — 1692 ta.

Manba: fizika Excel'ining "Misol turlari" varag'i.
Qism mavzuga Excel ID orqali bog'lanadi (`subtopics.source_id = OFFSET + ID`).

Avval `migrations/seed_physics_full.py` ishga tushirilgan bo'lishi shart.

MUHIM: `id` lar saqlanadi — `lessons.method_type_id` (videolar) shularga
bog'langan. Mavjud qator `source_id` bo'yicha topilib YANGILANADI, o'chirilib
qayta yaratilmaydi. "Eskirgan" qatorlarni tozalash faqat fizika doirasida.

Ishga tushirish:
    venv/Scripts/python.exe -m migrations.seed_physics_method_types
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import openpyxl

from migrations.seed_physics_full import BAZA, FAN, OFFSET, XLSX


class SeedError(RuntimeError):
    """Seed bajarilmadi.

    Ilgari bu holatlarda `sys.exit()` chaqirilardi. Endi `usul_karantin.py`
    kabi ish vaqtidagi vositalar `seed()` ni chaqiradi — `sys.exit` ularning
    jarayonini o'ldirar va yarim bajarilgan holat qoldirardi.
    """


def varaq(xlsx: Path = XLSX) -> list[tuple]:
    """(T/r, ID, Bo'lim, Mavzu, Qism mavzu, Usul, Shablon, Namuna, Qiyinlik, Chastota)."""
    if not xlsx.exists():
        raise SeedError(f"fayl topilmadi: {xlsx}")
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    qatorlar = [r for r in list(wb["Misol turlari"].iter_rows(values_only=True))[1:]
                if r[0] is not None and r[5]]
    wb.close()
    return qatorlar


def _matn(v) -> str:
    return str(v).strip() if v is not None else ""


def seed(baza: Path | str = BAZA, xlsx: Path = XLSX, *,
         conn: sqlite3.Connection | None = None,
         max_deletes: int | None = None) -> dict:
    """Usul turlarini yozadi. Idempotent, `id` larni saqlaydi.

    `conn` berilsa — tranzaksiya CHAQIRUVCHINIKI: bu funksiya `commit` ham,
    `close` ham qilmaydi. Shu tufayli `usul_karantin.py` yangi usul qo'shishni,
    savollarni bog'lashni va seed ni bitta tranzaksiyaga sig'dira oladi.
    `conn` berilmasa — eski xatti-harakat: o'z ulanishini ochadi va commit qiladi.

    `max_deletes` — o'chiriladigan usullar soni chegarasi. `None` (standart)
    cheksiz, ya'ni eski xatti-harakat. Son berilsa va o'chiriladiganlar undan
    ko'p bo'lsa, `SeedError` ko'tariladi va **hech narsa yozilmaydi**.
    Nega kerak: xlsx buzilsa yoki noto'g'ri fayl berilsa, videosi yo'q barcha
    usullar jimgina o'chib ketardi. `name_locked` bundan himoya qilmaydi —
    u faqat NOM yangilanishini to'sadi.
    """
    qatorlar = varaq(xlsx)
    ozimniki = conn is None
    db = sqlite3.connect(baza) if ozimniki else conn
    db.row_factory = sqlite3.Row
    try:
        fan = db.execute("SELECT id FROM subjects WHERE code=?", (FAN["code"],)).fetchone()
        if not fan:
            raise SeedError("fizika fani yo'q. Avval seed_physics_full ishlating.")

        # Faqat fizika mavzulari — boshqa fanning qatorlariga tegilmaydi
        oz_mavzulari = {r["id"] for r in db.execute(
            "SELECT id FROM topics WHERE subject_id=?", (fan["id"],))}
        if not oz_mavzulari:
            raise SeedError("fizika mavzulari yo'q. Avval seed_physics_full ishlating.")

        qism = {r["source_id"]: r for r in db.execute(
            "SELECT id, topic_id, source_id FROM subtopics WHERE topic_id IN (%s)"
            % ",".join("?" * len(oz_mavzulari)), tuple(oz_mavzulari))}
        bolim = {r["id"]: r["section_no"] for r in db.execute(
            "SELECT id, section_no FROM topics WHERE subject_id=?", (fan["id"],))}

        mavjud = {r["source_id"]: r for r in db.execute(
            "SELECT id, source_id, name_locked FROM method_types WHERE topic_id IN (%s) "
            "AND source_id IS NOT NULL" % ",".join("?" * len(oz_mavzulari)),
            tuple(oz_mavzulari))}

        qoshildi = yangilandi = otkazildi = 0
        korilgan: set[int] = set()
        tartib: dict[int, int] = {}
        for r in qatorlar:
            src = OFFSET + int(r[0])
            q = qism.get(OFFSET + int(r[1])) if r[1] is not None else None
            if q is None:
                otkazildi += 1
                continue
            korilgan.add(src)
            tartib[q["id"]] = tartib.get(q["id"], 0) + 1
            maydonlar = (_matn(r[6]) or None, _matn(r[7]) or None,
                         _matn(r[8])[:24] or None, _matn(r[9])[:48] or None,
                         tartib[q["id"]], q["id"], q["topic_id"],
                         bolim.get(q["topic_id"], 0))
            cur = mavjud.get(src)
            if cur is not None:
                if cur["name_locked"]:
                    # Mutaxassis nomni qo'lda tahrirlagan — nomga tegmaymiz
                    db.execute(
                        "UPDATE method_types SET canonical_template=?, sample_solved=?, "
                        'difficulty=?, frequency=?, "order"=?, subtopic_id=?, topic_id=?, '
                        "section_no=? WHERE id=?", maydonlar + (cur["id"],))
                else:
                    db.execute(
                        "UPDATE method_types SET canonical_template=?, sample_solved=?, "
                        'difficulty=?, frequency=?, "order"=?, subtopic_id=?, topic_id=?, '
                        "section_no=?, name=? WHERE id=?",
                        maydonlar + (_matn(r[5])[:300], cur["id"]))
                yangilandi += 1
            else:
                db.execute(
                    "INSERT INTO method_types (canonical_template, sample_solved, "
                    'difficulty, frequency, "order", subtopic_id, topic_id, section_no, '
                    "name, source_id, created_at, name_locked) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,datetime('now'),0)",
                    maydonlar + (_matn(r[5])[:300], src))
                qoshildi += 1

        # Excel'dan olib tashlangan fizika usullari — faqat videosi yo'qlari o'chiriladi
        eskirgan = [m for src, m in mavjud.items() if src not in korilgan]
        nomzod, saqlandi = [], 0
        for m in eskirgan:
            bor_video = db.execute("SELECT COUNT(*) c FROM lessons WHERE method_type_id=?",
                                   (m["id"],)).fetchone()["c"]
            if bor_video:
                saqlandi += 1
            else:
                nomzod.append(m)

        # Qo'riqchi: o'chirish BAJARILISHIDAN OLDIN tekshiriladi, shuning uchun
        # xato bo'lsa hech narsa yozilmaydi (commit ham qilinmagan).
        if max_deletes is not None and len(nomzod) > max_deletes:
            raise SeedError(
                f"{len(nomzod)} ta usul o'chirilishi kerak edi, ruxsat berilgani "
                f"{max_deletes} ta. Hech narsa yozilmadi. Sabab odatda: xlsx buzilgan "
                f"yoki noto'g'ri fayl berilgan. Manba: {xlsx}")

        ochirildi = 0
        for m in nomzod:
            db.execute("DELETE FROM method_types WHERE id=?", (m["id"],))
            ochirildi += 1

        if ozimniki:
            db.commit()
        jami = db.execute(
            "SELECT COUNT(*) c FROM method_types WHERE topic_id IN (%s)"
            % ",".join("?" * len(oz_mavzulari)), tuple(oz_mavzulari)).fetchone()["c"]
        return {"qoshildi": qoshildi, "yangilandi": yangilandi,
                "otkazildi": otkazildi, "ochirildi": ochirildi,
                "saqlandi": saqlandi, "jami": jami}
    except Exception:
        # Ulanish o'zimizniki bo'lsa yarim yozuvni qaytaramiz. Tashqi `conn` da
        # qaytarish chaqiruvchining ishi — u kengroq tranzaksiyani boshqaradi.
        if ozimniki:
            db.rollback()
        raise
    finally:
        if ozimniki:
            db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika usul turlari")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--max-deletes", type=int, default=None,
                   help="o'chiriladigan usullar chegarasi; oshsa hech narsa yozilmaydi")
    a = p.parse_args()
    try:
        n = seed(a.db, max_deletes=a.max_deletes)
    except SeedError as xato:
        sys.exit(f"XATO: {xato}")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"o'tkazildi: {n['otkazildi']}")
    if n["ochirildi"] or n["saqlandi"]:
        print(f"Eskirgan: {n['ochirildi']} o'chirildi, {n['saqlandi']} saqlandi (videosi bor)")
    print(f"Bazadagi fizika usul turlari: {n['jami']}")


if __name__ == "__main__":
    main()
