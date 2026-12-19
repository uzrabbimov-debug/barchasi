# -*- coding: utf-8 -*-
"""Belgilangan Telegram ID larga rol beradi (idempotent).

    venv/bin/python -m migrations.rol_qosh

Nega migratsiya. Rolni botdan ham berish mumkin (`/rol <tg_id> admin`),
lekin birinchi admin uchun bu tovuq-tuxum muammosi: rol berish uchun
admin bo'lish kerak. Shu skript yangilanish paytida ishlaydi va
ro'yxatdagi odamlarga rolni qo'yadi.

Foydalanuvchi hali botga `/start` yozmagan bo'lsa, uning yozuvi bazada
yo'q — skript buni aytadi va o'tkazib yuboradi (xato bermaydi).
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# (telegram_id, rol) — `admin` to'liq huquq, `expert` faqat video bo'limi
ROLLAR: list[tuple[int, str]] = [
    (1702918533, "admin"),
    (8378933618, "admin"),      # matematika sotuv admini
    (8942022572, "admin"),      # @karimovtarixadmin — tarix
    (8885718176, "admin"),      # fizika sotuv admini
]

# Sotuv admini QAYSI FANNI sotadi. Ikki joyga yoziladi:
#
#   `role_subject_id`     — DOIMIY biriktirish. Sotuv daftari
#                           (`rollar.sotuv_fani`) shundan o'qiydi,
#                           ya'ni admin fanni almashtirsa ham
#                           yozuvlari o'z faniga tushadi.
#   `current_subject_id`  — BOSHLANG'ICH qiymat. Obuna berganda
#                           admin O'ZI TURGAN fan yoziladi
#                           (`admin_grant._premium_ochish`), shuning
#                           uchun tarix admini tarixda tursin.
#
# `role_subject_id` adminga zarar qilmaydi: `fan_cheklovi` va
# `video_yuklay_oladi` admin uchun avval `admin_mi` ni tekshiradi va
# fanga umuman qaramaydi. Uni faqat sotuv daftari o'qiydi.
SOTUV_FANI: dict[int, int] = {
    8378933618: 1,              # Matematika
    8942022572: 5,              # Tarix
    8885718176: 4,              # Fizika
}


def _baza_yoli() -> Path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def main() -> None:
    baza = _baza_yoli()
    if not baza.exists():
        print(f"  ! Baza topilmadi: {baza} — rol berish o'tkazildi")
        return

    db = sqlite3.connect(baza)
    ozgardi = topilmadi = tegilmadi = 0
    yangi_adminlar: set[int] = set()

    for tg_id, rol in ROLLAR:
        qator = db.execute(
            "SELECT id, role, first_name FROM users WHERE tg_user_id = ?",
            (tg_id,)).fetchone()
        if qator is None:
            print(f"  ! {tg_id} — botda ro'yxatdan o'tmagan. "
                  f"U /start yozgach: /rol {tg_id} {rol}")
            topilmadi += 1
            continue

        _uid, eski, ism = qator
        if eski == rol:
            tegilmadi += 1
            continue

        db.execute("UPDATE users SET role = ? WHERE tg_user_id = ?",
                   (rol, tg_id))
        yangi_adminlar.add(tg_id)
        print(f"  ✅ {ism or tg_id}: {eski} → {rol}")
        ozgardi += 1

    for tg_id, fan_id in SOTUV_FANI.items():
        qator = db.execute(
            "SELECT role_subject_id, current_subject_id, first_name "
            "FROM users WHERE tg_user_id = ?", (tg_id,)).fetchone()
        if qator is None:
            continue
        eski_fan, joriy, ism = qator

        # Doimiy biriktirish har doim to'g'rilanadi — sotuv daftari
        # shunga tayanadi va u qo'lda o'zgartirilmasligi kerak.
        if eski_fan != fan_id:
            db.execute("UPDATE users SET role_subject_id = ? "
                       "WHERE tg_user_id = ?", (fan_id, tg_id))
            print(f"  📚 {ism or tg_id}: sotuv fani → {fan_id}")

        # Joriy fan esa FAQAT rol endi berilganda qo'yiladi: admin
        # keyin «🔄 Fan» bilan o'zgartirsa, orqaga tortmaymiz.
        if tg_id in yangi_adminlar and joriy != fan_id:
            db.execute("UPDATE users SET current_subject_id = ? "
                       "WHERE tg_user_id = ?", (fan_id, tg_id))

    db.commit()
    print(f"Rollar: {ozgardi} o'zgardi · {tegilmadi} avvaldan to'g'ri · "
          f"{topilmadi} topilmadi")


if __name__ == "__main__":
    main()
