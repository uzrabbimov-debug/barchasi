# -*- coding: utf-8 -*-
"""Fanni tanlamagan obunachini to'lagan faniga ko'chiradi.

MUAMMO (06.09.2026). `is_premium()` obuna fani bilan JORIY fanni
solishtiradi, `current_subject_id` esa sukut bo'yicha 1 (matematika).
Premium berishda faqat `premium_subject_id` yozilardi. Natijada
tarixga to'lagan, lekin fanni hech qachon tanlamagan o'quvchi butun
botni QULFDA ko'rardi.

Kod tuzatildi (`admin_grant._premium_ochish` va
`subject._obuna_faniga_tort`), lekin allaqachon shu ahvolda turgan
hisoblar bor — bu skript o'shalarni tuzatadi.

TEGILMAYDI:
  · fanni O'ZI tanlaganlar (`fan_tanlandi = 1`) — ataylab boshqa
    fanga o'tgan odamni surish noto'g'ri;
  · obunasi muddati o'tganlar;
  · `premium_subject_id` bo'sh (barcha fanga obuna) bo'lganlar;
  · XODIMLAR — ularga fan chegarasi umuman qo'llanmaydi
    (`is_premium` xodimga har doim `True` qaytaradi), ya'ni ular bu
    nuqsondan jabr ko'rmagan. Ularni ko'chirish esa ish fanini
    ostin-ustun qilardi: fizika ustida ishlayotgan admin to'satdan
    tarixda paydo bo'lardi.

QAYTARIB OLISH. Har o'zgarish JSON ga yoziladi:

    python migrations/obuna_fanida_qoldirish.py            # ko'rsatadi
    python migrations/obuna_fanida_qoldirish.py --yoz      # yozadi
    python migrations/obuna_fanida_qoldirish.py --qaytar   # tiklaydi
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys

BAZA = os.environ.get("UZZEHN_DB", "data/ai_ustoz.db")
ZAXIRA = os.path.join(os.path.dirname(__file__),
                      "obuna_fanida_qoldirish_qaytarish.json")

# Xodim rollari — `bot/services/sotuv/rollar.JAMOA_ROLLARI` bilan bir xil.
XODIM_ROLLARI = ("bosh_admin", "admin", "video", "mutaxassis")

SOROV = """
select id, tg_user_id, first_name, current_subject_id, premium_subject_id
from users
where premium_until > datetime('now')
  and premium_subject_id is not null
  and coalesce(fan_tanlandi, 0) = 0
  and current_subject_id is not premium_subject_id
  and coalesce(role, '') not in (%s)
""" % ", ".join("'%s'" % r for r in XODIM_ROLLARI)


def _fanlar(c) -> dict:
    c.execute("select id, name_uz_lat from subjects")
    return dict(c.fetchall())


def qaytar(baza: str) -> int:
    if not os.path.exists(ZAXIRA):
        print("Zaxira fayli yo'q — qaytaradigan narsa topilmadi.")
        return 1
    yozuvlar = json.load(open(ZAXIRA, encoding="utf-8"))
    d = sqlite3.connect(baza)
    c = d.cursor()
    for y in yozuvlar:
        c.execute("update users set current_subject_id = ?, fan_tanlandi = ? "
                  "where id = ?",
                  (y["eski_fan"], y["eski_tanlandi"], y["id"]))
    d.commit()
    print("Qaytarildi: %d ta" % len(yozuvlar))
    return 0


def main(argv: list[str]) -> int:
    baza = BAZA
    if not os.path.exists(baza):
        print("Baza topilmadi: %s" % baza)
        return 1

    if "--qaytar" in argv:
        return qaytar(baza)

    yozamizmi = "--yoz" in argv
    d = sqlite3.connect(baza)
    c = d.cursor()
    nomlar = _fanlar(c)

    c.execute(SOROV)
    qatorlar = c.fetchall()
    if not qatorlar:
        print("Tuzatiladigan hisob yo'q.")
        return 0

    zaxira = []
    for uid, tg, ism, joriy, obuna in qatorlar:
        print("%-22s tg=%-12s %s -> %s" % (
            (ism or "?")[:22], tg,
            nomlar.get(joriy, joriy), nomlar.get(obuna, obuna)))
        zaxira.append({"id": uid, "eski_fan": joriy, "eski_tanlandi": 0})

    if not yozamizmi:
        print("\n%d ta hisob. Yozish uchun: --yoz" % len(qatorlar))
        return 0

    json.dump(zaxira, open(ZAXIRA, "w", encoding="utf-8"), ensure_ascii=False)
    for y in zaxira:
        c.execute("update users set current_subject_id = premium_subject_id, "
                  "fan_tanlandi = 1 where id = ?", (y["id"],))
    d.commit()
    print("\nYozildi: %d ta. Qaytarish: --qaytar" % len(zaxira))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
