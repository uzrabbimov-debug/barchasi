# -*- coding: utf-8 -*-
"""`mock_test_items.band_count` — ochiq savolning bandlar soni.

Muammo. Ilgari topshiriqning a/b bandlari `ball` satridan yasalardi:
"1,5+1,7" -> a, b. Sxemada bandlar borligini boshqa hech narsa
ko'rsatmasdi. Yangi mock versiyalarida savolga ball yozilmaydi (rasmiy
imtihonda ham yozilmaydi — baho Rasch shkalasida beriladi), ya'ni bu
yagona manba yo'qoladi.

Endi bandlar KALITDAN olinadi (`mock_engine.qismlar`). `band_count` esa
faqat kesh: `mock_yarat` qatorni kalit hali kiritilmagan paytda yozadi,
o'sha oraliqda bandlar sonini biror joydan bilish kerak.

Bu skript ustunni qo'shadi va mavjud qatorlarni to'ldiradi:
kalitdagi bandlar soni, bo'lmasa balldagi bo'laklar soni, bo'lmasa 1.

TEKSHIRUV. Agar kalit va ball turli bandlar sonini ko'rsatsa, skript
buni ro'yxat qilib chiqaradi va 1 kodi bilan tugaydi — bunday qator
baholashda kalit bo'yicha ketadi va ball adashtirgan bo'lishi mumkin,
odam ko'rishi kerak. Bugungi bazada bunday qator yo'q.

Idempotent: ustun bor bo'lsa qayta qo'shilmaydi, qiymatlar qayta
hisoblanadi va faqat o'zgargani yoziladi.

    python migrations/mock_band_count_qoshish.py           # ko'rsatadi
    python migrations/mock_band_count_qoshish.py --yoz     # yozadi
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# `mock_engine._QISM_RE` bilan bir xil qoida: `a) … ; b) …`
QISM_RE = re.compile(r"([abcd])\)\s*(.*?)(?=;\s*[abcd]\)|$)", re.S)


def kalitdan(answer_key: str, test_kind: str) -> int:
    """Kalitda nechta nomlangan band bor. Yopiq savolda doim 1."""
    if test_kind in ("Y-1", "Y-2"):
        return 1
    return len({m.group(1) for m in QISM_RE.finditer(answer_key or "")})


def balldan(ball: str) -> int:
    """Ball satrida nechta bo'lak bor: "1,5+1,7" -> 2."""
    if not ball:
        return 0
    return len([b for b in str(ball).split("+") if b.strip()])


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    if not BAZA.exists():
        print(f"baza topilmadi: {BAZA}")
        return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    ustunlar = {r["name"] for r in db.execute("PRAGMA table_info(mock_test_items)")}
    if not ustunlar:
        print("mock_test_items jadvali yo'q — qilinadigan ish yo'q")
        return 0

    bor = "band_count" in ustunlar
    print(f"band_count ustuni: {'bor' if bor else 'yo`q'}")
    if not bor and a.yoz:
        db.execute("ALTER TABLE mock_test_items "
                   "ADD COLUMN band_count INTEGER NOT NULL DEFAULT 1")
        db.commit()
        print("  ustun qo'shildi")

    qatorlar = db.execute(
        "SELECT mock_id, slot_no, test_kind, ball, answer_key"
        + (", band_count" if bor else "")
        + " FROM mock_test_items ORDER BY mock_id, slot_no").fetchall()

    ziddiyat, ozgarish = [], []
    for r in qatorlar:
        nk = kalitdan(r["answer_key"], r["test_kind"])
        nb = balldan(r["ball"])
        if r["test_kind"] not in ("Y-1", "Y-2") and nk and nb and nk != nb:
            ziddiyat.append((r["mock_id"], r["slot_no"], nk, nb))
        yangi = nk or nb or 1
        eski = r["band_count"] if bor else None
        if eski != yangi:
            ozgarish.append((r["mock_id"], r["slot_no"], eski, yangi))

    print(f"jami qator: {len(qatorlar)} · o'zgaradi: {len(ozgarish)} · "
          f"ziddiyat: {len(ziddiyat)}")

    if ziddiyat:
        print("\n⚠️  kalit va ball turli bandlar sonini ko'rsatadi "
              "(baholash kalit bo'yicha ketadi):")
        for mock_id, slot_no, nk, nb in ziddiyat[:40]:
            print(f"   mock {mock_id} slot {slot_no}: kalitda {nk}, ballda {nb}")
        print("   — bu qatorlarni odam ko'rishi kerak, yozuv to'xtatildi")
        return 1

    for mock_id, slot_no, eski, yangi in ozgarish[:20]:
        print(f"   mock {mock_id} slot {slot_no}: {eski} -> {yangi}")
    if len(ozgarish) > 20:
        print(f"   … yana {len(ozgarish) - 20} ta")

    if not a.yoz:
        print("\n(--yoz berilmadi, hech narsa yozilmadi)")
        return 0

    for mock_id, slot_no, _eski, yangi in ozgarish:
        db.execute("UPDATE mock_test_items SET band_count=? "
                   "WHERE mock_id=? AND slot_no=?", (yangi, mock_id, slot_no))
    db.commit()
    print(f"\nyozildi: {len(ozgarish)} qator")
    return 0


if __name__ == "__main__":
    sys.exit(main())
