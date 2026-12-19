# -*- coding: utf-8 -*-
"""Tarix fanini o'quvchilar ro'yxatida ochadi.

    python -m migrations.tarix_yoqish

NEGA ALOHIDA MIGRATSIYA. Tarix `fanlar_qosh` orqali **nofaol** qilib
qo'shilgan (o'sha paytda mavzu ham, savol ham yo'q edi) va o'sha
skript mavjud fanga qaytib tegmaydi. Uni faollashtiradigan
`uch_fan.py` esa yangilanish quvurida yo'q — natijada tarix
serverda oyʼlab ko'rinmay qoldi: mock testi e'lon qilingan bo'lsa
ham, o'quvchi fanni tanlay olmasdi (05.09.2026 shikoyati).

Shu skript yangilanish quvuriga qo'shildi, ya'ni keyingi
deploylardan keyin ham tarix ochiq qoladi.

OGOHLANTIRISH. Tarixda hozir 51 mavzuga ~104 savol bor — mavzusiga
ikkitadan. Egasi buni bilgan holda ochishni so'radi. Savol to'lgunicha
80% chegarasi va adaptiv oqim tarixda to'liq ishlamaydi.

`uch_fan.py` dan farqi: bu skript FAQAT tarixga tegadi. U fizikaning
tartibini o'zgartirar va `math_sert` ni yashirar edi — server holati
allaqachon boshqacha, ularga tegish kutilmagan o'zgarish bo'lardi.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from bot.config import settings

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KOD = "history"


def _baza_yoli() -> Path:
    url = settings.DATABASE_URL
    return Path(url.split("///")[-1]) if "///" in url else Path("data/ai_ustoz.db")


def main() -> None:
    baza = _baza_yoli()
    if not baza.exists():
        raise SystemExit(f"✗ Baza topilmadi: {baza}")

    db = sqlite3.connect(baza)
    qator = db.execute(
        "SELECT id, name_uz_lat, is_active FROM subjects WHERE code = ?",
        (KOD,)).fetchone()

    if qator is None:
        print(f"  ! `{KOD}` fani bazada yo'q — avval fanlar_qosh ishga tushiring")
        return

    fan_id, nom, faol = qator
    if faol:
        print(f"▶ Tarix allaqachon ochiq (id={fan_id})")
    else:
        db.execute("UPDATE subjects SET is_active = 1 WHERE id = ?", (fan_id,))
        db.commit()
        print(f"▶ Tarix ochildi: {nom} (id={fan_id})")

    mavzu = db.execute(
        "SELECT COUNT(*) FROM topics WHERE subject_id = ?", (fan_id,)).fetchone()[0]
    savol = db.execute(
        "SELECT COUNT(*) FROM tests t JOIN topics tp ON tp.id = t.topic_id "
        "WHERE tp.subject_id = ?", (fan_id,)).fetchone()[0]
    print(f"  mavzu: {mavzu} · savol: {savol}")
    if mavzu and savol < mavzu * 5:
        print(f"  ⚠️ Savol kam (mavzusiga ~{savol // max(mavzu, 1)} ta) — "
              f"o'quvchi testni tez tugatadi")


if __name__ == "__main__":
    main()
