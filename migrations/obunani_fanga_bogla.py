# -*- coding: utf-8 -*-
"""Mavjud obunalarni bitta fanga bog'laydi.

    python -m migrations.obunani_fanga_bogla --korish        (faqat ko'rsatadi)
    python -m migrations.obunani_fanga_bogla --yoz --fan 5   (yozadi)
    python -m migrations.obunani_fanga_bogla --qaytar        (orqaga qaytaradi)

NEGA. 05.09.2026 gacha obuna FANGA BOG'LANMAGAN edi: bitta
`premium_until` sanasi barcha fanni ochardi. Endi `premium_subject_id`
qo'shildi va yangi obunalar admin turgan fanga beriladi. Eski
obunalar esa bo'sh (`NULL`) — ya'ni hamon hamma fanni ochadi.

Egasining qarori (05.09.2026): hozirgi obunachilarga faqat TARIX
ochilsin, qolgani yopiq.

ORQAGA QAYTARISH. Bu amal to'lagan odamlarning kirish huquqini
toraytiradi, ya'ni xato bo'lsa qimmatga tushadi. Shuning uchun
yozishdan oldin har bir foydalanuvchining oldingi holati
`obunani_fanga_bogla_qaytarish.json` ga saqlanadi va `--qaytar`
bilan aynan tiklanadi.

XODIMLARGA TEGILMAYDI: ularning kirishi rolga bog'liq
(`rollar.jamoa_mi`), obunaga emas.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

QAYTARISH = Path(__file__).with_name("obunani_fanga_bogla_qaytarish.json")

# Xodim rollari — obunaga emas, rolga tayanadi, shuning uchun chetlanadi.
XODIM_ROLLARI = ("bosh_admin", "admin", "video", "mutaxassis", "expert")


def _baza() -> Path:
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def _obunachilar(db: sqlite3.Connection) -> list[tuple]:
    """Muddati o'tmagan obunachilar (xodimlardan tashqari)."""
    belgi = ",".join("?" * len(XODIM_ROLLARI))
    return db.execute(
        f"SELECT id, tg_user_id, first_name, role, premium_until, "
        f"premium_subject_id, current_subject_id FROM users "
        f"WHERE premium_until IS NOT NULL AND premium_until > ? "
        f"AND (role IS NULL OR role NOT IN ({belgi})) "
        f"ORDER BY premium_until DESC",
        (datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
         *XODIM_ROLLARI)).fetchall()


def _korsat(qatorlar: list[tuple], fanlar: dict) -> None:
    print(f"{'tg_id':<13}{'ism':<18}{'tugashi':<12}{'hozir':<14}rol")
    print("─" * 70)
    for _id, tg, ism, rol, tugash, fan_id, _joriy in qatorlar:
        hozir = fanlar.get(fan_id, "barcha fan") if fan_id else "barcha fan"
        print(f"{tg:<13}{(ism or '—')[:16]:<18}{str(tugash)[:10]:<12}"
              f"{hozir[:12]:<14}{rol}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="o'zgarishni yozadi")
    p.add_argument("--qaytar", action="store_true", help="oldingi holatga qaytaradi")
    p.add_argument("--fan", type=int, default=5, help="fan id (standart: 5 — Tarix)")
    args = p.parse_args()

    baza = _baza()
    if not baza.exists():
        raise SystemExit(f"✗ Baza topilmadi: {baza}")
    db = sqlite3.connect(baza)

    ustunlar = [r[1] for r in db.execute("PRAGMA table_info(users)")]
    if "premium_subject_id" not in ustunlar:
        raise SystemExit("✗ `premium_subject_id` ustuni yo'q — "
                         "avval `python -m migrations.ustun_qosh`")

    fanlar = {r[0]: r[1] for r in db.execute(
        "SELECT id, name_uz_lat FROM subjects")}

    if args.qaytar:
        if not QAYTARISH.exists():
            raise SystemExit(f"✗ Qaytarish fayli yo'q: {QAYTARISH.name}")
        eski = json.loads(QAYTARISH.read_text(encoding="utf-8"))
        for yozuv in eski["foydalanuvchilar"]:
            db.execute("UPDATE users SET premium_subject_id = ? WHERE id = ?",
                       (yozuv["premium_subject_id"], yozuv["id"]))
        db.commit()
        print(f"↩ {len(eski['foydalanuvchilar'])} obuna oldingi holatiga qaytdi "
              f"({eski['sana']} dagi holat)")
        return

    qatorlar = _obunachilar(db)
    if not qatorlar:
        print("▶ Muddati o'tmagan obunachi yo'q — o'zgarish kerak emas")
        return

    nom = fanlar.get(args.fan)
    if nom is None:
        raise SystemExit(f"✗ Fan topilmadi: id={args.fan}")

    print(f"▶ Obunachilar: {len(qatorlar)} ta")
    _korsat(qatorlar, fanlar)

    if not args.yoz:
        print(f"\n(ko'rish rejimi — hech narsa o'zgarmadi)")
        print(f"Yozish uchun: python -m migrations.obunani_fanga_bogla "
              f"--yoz --fan {args.fan}")
        return

    QAYTARISH.write_text(json.dumps({
        "sana": datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
        "foydalanuvchilar": [{"id": r[0], "tg_user_id": r[1],
                              "premium_subject_id": r[5]} for r in qatorlar],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    for r in qatorlar:
        db.execute("UPDATE users SET premium_subject_id = ? WHERE id = ?",
                   (args.fan, r[0]))
    db.commit()

    print(f"\n✅ {len(qatorlar)} obuna «{nom}» faniga bog'landi")
    print(f"   Oldingi holat saqlandi: {QAYTARISH.name}")
    print(f"   Qaytarish: python -m migrations.obunani_fanga_bogla --qaytar")


if __name__ == "__main__":
    main()
