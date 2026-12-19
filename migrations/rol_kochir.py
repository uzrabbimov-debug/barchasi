# -*- coding: utf-8 -*-
"""Eski rol nomlarini yangisiga ko'chiradi (idempotent).

    venv/Scripts/python.exe -m migrations.rol_kochir

Nima o'zgardi. Ilgari ikkita rol bor edi: `admin` va `expert`. Endi
to'rttasi:

    bosh_admin   faqat u rol beradi (`.env` dagi ADMIN_IDS orqali)
    admin        kundalik boshqaruv
    video        video yuklaydi — FAQAT o'z fani bo'yicha
    mutaxassis   faqat tahlil

`expert` roli `video` ga ko'chiriladi. Fan biriktirilmagan video adminlar
alohida ko'rsatiladi: ular fanga bog'lanmaguncha hamma mavzuni ko'radi,
shuning uchun bosh admin ularni `/rol <id> video <fan_id>` bilan
biriktirishi kerak.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

KOCHIRISH = {"expert": "video"}


def _baza() -> Path:
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def main() -> None:
    yol = _baza()
    if not yol.exists():
        print(f"  ! Baza topilmadi: {yol} — o'tkazildi")
        return

    db = sqlite3.connect(yol)
    db.row_factory = sqlite3.Row

    ustunlar = {r[1] for r in db.execute("PRAGMA table_info(users)")}
    if "role_subject_id" not in ustunlar:
        print("  ! users.role_subject_id yo'q — avval ustun_qosh ishlasin")
        return

    kochdi = 0
    for eski, yangi in KOCHIRISH.items():
        kursor = db.execute("UPDATE users SET role = ? WHERE role = ?",
                            (yangi, eski))
        if kursor.rowcount:
            print(f"  ✅ {kursor.rowcount} ta foydalanuvchi: {eski} → {yangi}")
            kochdi += kursor.rowcount
    db.commit()

    biriktirilmagan = db.execute(
        "SELECT tg_user_id, first_name FROM users "
        "WHERE role = 'video' AND role_subject_id IS NULL").fetchall()
    for q in biriktirilmagan:
        print(f"  ⚠️ {q['first_name'] or q['tg_user_id']} — video admin, "
              f"lekin fanga biriktirilmagan: "
              f"/rol {q['tg_user_id']} video <fan_id>")

    holat = dict(db.execute(
        "SELECT role, COUNT(*) FROM users GROUP BY role").fetchall())
    print(f"Rollar: {kochdi} ko'chirildi · hozirgi holat: {holat}")


if __name__ == "__main__":
    main()
