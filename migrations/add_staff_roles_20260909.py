# -*- coding: utf-8 -*-
"""Boshlang'ich xodim rollari — 6 ta Telegram ID.

    8309493312  super_admin  barcha fanlar
    1702918533  super_admin  barcha fanlar
    1239449713  video_admin  barcha fanlar
    8378933618  expert + sales_admin   Matematika
    8942022572  expert + sales_admin   Tarix
    8885718176  expert + sales_admin   Fizika

QOIDALAR (buyurtma bo'yicha)

  · Mavjud `users` yozuvi TEGILMAYDI. Yangi user YARATILMAYDI:
    odam botga kirganda `users` da paydo bo'ladi va rol `tg_user_id`
    orqali o'zi bog'lanadi (`staff_roles.tg_user_id` — yagona kalit,
    `user_id` esa bor bo'lsa to'ldiriladi).
  · Eski rollar O'CHIRILMAYDI. Masalan 8378933618 da `subject_admin`
    bo'lsa, u qoladi va ustiga `expert` bilan `sales_admin` qo'shiladi.
    Bir odamda bir nechta rol bo'lishi — modelning maqsadi.
  · IDEMPOTENT: qayta yugurtirilsa dublikat yaratmaydi, natija bir xil.
  · Avval zaxira, keyin bitta tranzaksiya, xatoda rollback.

Sxemani `migrations/sotuv_rollar_20260909.py` yaratadi — u avval
yugurtirilgan bo'lishi kerak.

    venv/Scripts/python.exe migrations/add_staff_roles_20260909.py         # quruq
    venv/Scripts/python.exe migrations/add_staff_roles_20260909.py --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from migrations._zaxira import BAZA, qatorlar, solishtir, zaxira_ol  # noqa: E402

SUPER_ADMIN = "super_admin"
VIDEO_ADMIN = "video_admin"
EXPERT = "expert"
SALES_ADMIN = "sales_admin"

# (can_view_students, can_review_tests, can_manage_content,
#  can_manage_sales, can_grant_subscription, can_export, can_manage_roles)
HUQUQLAR = {
    SUPER_ADMIN: (1, 1, 1, 1, 1, 1, 1),
    # Kontent admini: video yuklaydi, mavzuga bog'laydi, qamrovni
    # ko'radi. Premium bera olmaydi, sotuvga kira olmaydi, test
    # tasdiqlay olmaydi, rol bera olmaydi — buyurtmada aniq yozilgan.
    VIDEO_ADMIN: (0, 0, 1, 0, 0, 0, 0),
    # Mutaxassis: o'quvchi tahlili + test nazorati. Sotuv yo'q.
    EXPERT: (1, 1, 0, 0, 0, 1, 0),
    # Sotuv admini: sotuv va obuna. O'quvchi tahliliga kirmaydi.
    SALES_ADMIN: (0, 0, 0, 1, 1, 1, 0),
}

# Fan kodi → `subjects.code`. ID emas, KOD bo'yicha izlanadi: id
# boshqa bazada (server) boshqacha bo'lishi mumkin.
SEED = [
    (8309493312, [(SUPER_ADMIN, None)]),
    (1702918533, [(SUPER_ADMIN, None)]),
    (1239449713, [(VIDEO_ADMIN, None)]),          # None = barcha fanlar
    (8378933618, [(EXPERT, "math"), (SALES_ADMIN, "math")]),
    (8942022572, [(EXPERT, "history"), (SALES_ADMIN, "history")]),
    (8885718176, [(EXPERT, "physics"), (SALES_ADMIN, "physics")]),
]


def _fan_idlari(conn: sqlite3.Connection) -> dict[str, int]:
    return {kod: sid for sid, kod in conn.execute("select id, code from subjects")}


def _user_id(conn: sqlite3.Connection, tg: int):
    r = conn.execute("select id from users where tg_user_id=?", (tg,)).fetchone()
    return r[0] if r else None


def _rol_qosh(conn, uid, tg, rol) -> bool:
    """Rolni qo'shadi. Bor bo'lsa faqat `user_id` ni to'ldiradi."""
    bor = conn.execute(
        "select id, user_id from staff_roles where tg_user_id=? and role=?",
        (tg, rol)).fetchone()
    if bor:
        # Odam keyin botga kirgan bo'lsa — bog'lab qo'yamiz.
        if bor[1] is None and uid is not None:
            conn.execute("update staff_roles set user_id=? where id=?", (uid, bor[0]))
        return False
    conn.execute(
        "insert into staff_roles (user_id, tg_user_id, role, is_active, created_at) "
        "values (?,?,?,1,CURRENT_TIMESTAMP)",
        (uid, tg, rol))
    return True


def _huquq_qosh(conn, uid, tg, rol, fan_id) -> bool:
    """Rol+fan huquqini qo'shadi. Mavjud qatorni TAHRIRLAMAYDI.

    Nega tahrirlamaydi: bosh admin botdan birovga qo'shimcha huquq
    bergan bo'lishi mumkin, ko'chirmaning qayta yugurishi uni
    olib qo'ymasin.
    """
    bor = conn.execute(
        "select id, user_id from staff_subject_permissions "
        "where tg_user_id=? and role=? and COALESCE(subject_id,-1)=COALESCE(?,-1)",
        (tg, rol, fan_id)).fetchone()
    if bor:
        if bor[1] is None and uid is not None:
            conn.execute("update staff_subject_permissions set user_id=? where id=?",
                         (uid, bor[0]))
        return False

    huquq = HUQUQLAR[rol]
    conn.execute(
        "insert into staff_subject_permissions "
        "(user_id, tg_user_id, role, subject_id, all_subjects, "
        " can_view_students, can_review_tests, can_manage_content, "
        " can_manage_sales, can_grant_subscription, can_export, can_manage_roles, "
        " created_at) values (?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
        (uid, tg, rol, fan_id, 1 if fan_id is None else 0) + huquq)
    return True


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true")
    a = p.parse_args()

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    conn = sqlite3.connect(yol)
    bor = {r[0] for r in conn.execute(
        "select name from sqlite_master where type='table'")}
    yetishmaydi = {"staff_roles", "staff_subject_permissions"} - bor
    if yetishmaydi:
        print("Avval sxema ko'chirmasini yugurting:")
        print("  python migrations/sotuv_rollar_20260909.py --yoz")
        conn.close()
        return 1

    if not a.yoz:
        print("QURUQ YUGURISH — baza o'zgarmaydi.\n")

    zaxira = None
    if a.yoz and not a.zaxirasiz:
        zaxira = zaxira_ol(yol)
        print(f"Zaxira: {zaxira}\n")

    fanlar = _fan_idlari(conn)
    oldin = qatorlar(conn)
    satrlar: list[str] = []

    try:
        conn.execute("BEGIN")
        for tg, rollar in SEED:
            uid = _user_id(conn, tg)
            nomlar, yangi = [], 0
            for rol, fan_kod in rollar:
                if fan_kod is None:
                    fan_id, fan_nomi = None, "ALL"
                else:
                    if fan_kod not in fanlar:
                        raise RuntimeError(
                            f"Fan topilmadi: {fan_kod} (subjects.code)")
                    fan_id = fanlar[fan_kod]
                    fan_nomi = fan_kod
                yangi += int(_rol_qosh(conn, uid, tg, rol))
                _huquq_qosh(conn, uid, tg, rol, fan_id)
                nomlar.append(rol)

            holat = "OK" if yangi else "OK (allaqachon bor)"
            bogliq = f"user_id={uid}" if uid else "users da yo'q — kirganda bog'lanadi"
            satrlar.append(
                f"{tg} → {' + '.join(nomlar)} → {fan_nomi} → {holat}  [{bogliq}]")

        keyin = qatorlar(conn)
        # Bu ko'chirma faqat QO'SHADI — birorta jadvalda kamayish
        # bo'lsa, demak nimadir noto'g'ri ketdi.
        yoqolgan = solishtir(oldin, keyin)
        if yoqolgan:
            raise RuntimeError("QATOR YO'QOLDI:\n  " + "\n  ".join(yoqolgan))

        if a.yoz:
            conn.commit()
        else:
            conn.rollback()
    except Exception as e:
        conn.rollback()
        conn.close()
        print(f"❌ BEKOR QILINDI (rollback): {e}")
        if zaxira:
            print(f"   Baza tegilmagan. Zaxira: {zaxira}")
        return 1

    print("\n".join(satrlar))
    print()
    print(f"staff_roles:               {oldin.get('staff_roles', 0)} → {keyin['staff_roles']}")
    print(f"staff_subject_permissions: {oldin.get('staff_subject_permissions', 0)} → "
          f"{keyin['staff_subject_permissions']}")
    print(f"users:                     {oldin['users']} → {keyin['users']}  (o'zgarmasligi shart)")
    if a.yoz:
        print("\n✅ Yozildi. Birorta user yozuvi yaratilmadi va o'chirilmadi.")
        if zaxira:
            print(f"   Zaxira: {zaxira}")
    else:
        print("\nQuruq yugurish tugadi. Yozish: --yoz")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
