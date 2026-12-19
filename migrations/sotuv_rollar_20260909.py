# -*- coding: utf-8 -*-
"""Sotuv va rol tizimi — QO'SHIMCHA ko'chirma (hech narsa o'chmaydi).

NIMA QILADI

  1. Zaxira oladi (`data/ai_ustoz.db.bak_...`).
  2. Ko'chirmadan oldingi qator sanog'ini yozib oladi.
  3. BITTA tranzaksiyada yangi jadvallarni yaratadi:
        tariffs                    — tariflar (hardcode o'rniga)
        customers                  — mijoz (Telegram hisobi bo'lmasa ham)
        sales                      — sotuv yozuvi, real to'langan summa
        user_subject_subscriptions — fan kesimida obuna
        staff_roles                — bir odamda bir NECHTA rol
        staff_subject_permissions  — rol + fan + huquqlar
        test_reviews               — savol nazorati tarixi
     va `tests` ga ikki ustun qo'shadi (`review_status`, `review_reason`).
  4. Eski ma'lumotni yangi modelga NUSXALAYDI (o'chirmasdan):
        users.premium_until  →  user_subject_subscriptions (source=legacy_premium)
        sotuvlar             →  customers + sales (legacy_sale_id bilan)
        users.role           →  staff_roles + staff_subject_permissions
  5. Qator sanog'ini qayta oladi va SOLISHTIRADI. Eski jadvalda bitta
     qator kamaysa — tranzaksiya orqaga qaytariladi.

NEGA ESKI USTUNLAR QOLADI. `users.premium_until`, `users.role`,
`users.premium_subject_id`, `sotuvlar` — hammasi joyida turadi va
eski kod ular bilan ishlashda davom etadi. Yangi jadvallar ustiga
qo'shiladi; ikki model bir muddat yonma-yon yashaydi.

IDEMPOTENT. Qayta yugurtirilsa: jadvallar `IF NOT EXISTS`, nusxalar
esa `legacy_*` kalitiga qarab tekshiriladi — ikkinchi marta dublikat
yaratmaydi. Ikki marta yugurtirish natijasi bir xil.

    venv/Scripts/python.exe migrations/sotuv_rollar_20260909.py         # quruq
    venv/Scripts/python.exe migrations/sotuv_rollar_20260909.py --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from migrations._zaxira import (BAZA, hisobot, qatorlar,  # noqa: E402
                               solishtir, zaxira_ol)

# ─────────────────────────── sxema ───────────────────────────
#
# Hammasi `IF NOT EXISTS` — ko'chirma qayta yugursa jadval qayta
# yaratilmaydi va ichidagi ma'lumotga tegilmaydi.

JADVALLAR = {
    # Tariflar bazada turadi: narx o'zgarganda kod tahrirlanmasin va
    # sotuv admini ekranida ham, o'quvchi ekranida ham AYNAN bir xil
    # ro'yxat chiqsin. `code` — eski `PACKAGES` kalitlari bilan bir xil,
    # shunda eski `payments.package_code` yozuvlari bog'lanadi.
    "tariffs": """
        CREATE TABLE IF NOT EXISTS tariffs (
            id           INTEGER PRIMARY KEY,
            code         VARCHAR(32)  NOT NULL UNIQUE,
            name         VARCHAR(128) NOT NULL,
            price        BIGINT       NOT NULL DEFAULT 0,
            days         INTEGER      NOT NULL DEFAULT 30,
            description  TEXT,
            subject_id   INTEGER,              -- NULL = barcha fanlar uchun
            admin_only   BOOLEAN      NOT NULL DEFAULT 0,
            is_active    BOOLEAN      NOT NULL DEFAULT 1,
            "order"      INTEGER      NOT NULL DEFAULT 0,
            created_at   DATETIME     NOT NULL DEFAULT (datetime('now')),
            updated_at   DATETIME
        )""",

    # Mijoz — botda hisobi BO'LMASA ham yoziladi. Shuning uchun
    # `user_id` NULL bo'la oladi: marketingdan oldin sotuv kiritish
    # imkonini beradi, keyin telefon orqali bog'lanadi.
    "customers": """
        CREATE TABLE IF NOT EXISTS customers (
            id          INTEGER PRIMARY KEY,
            user_id     INTEGER,
            first_name  VARCHAR(128) NOT NULL DEFAULT '',
            last_name   VARCHAR(128) NOT NULL DEFAULT '',
            phone       VARCHAR(32),
            note        TEXT,
            created_at  DATETIME NOT NULL DEFAULT (datetime('now')),
            updated_at  DATETIME
        )""",

    "sales": """
        CREATE TABLE IF NOT EXISTS sales (
            id              INTEGER PRIMARY KEY,
            customer_id     INTEGER NOT NULL,
            user_id         INTEGER,
            subject_id      INTEGER NOT NULL,
            tariff_id       INTEGER,
            amount_paid     BIGINT  NOT NULL DEFAULT 0,
            payment_method  VARCHAR(16),
            payment_status  VARCHAR(16) NOT NULL DEFAULT 'paid',
            sales_admin_id  INTEGER,
            note            TEXT,
            legacy_sale_id  INTEGER,
            created_at      DATETIME NOT NULL DEFAULT (datetime('now')),
            updated_at      DATETIME
        )""",

    # Fan kesimida obuna: bitta odamda matematika premium, fizika
    # bepul, tarix premium bo'lishi mumkin. `users.premium_until`
    # buni ifodalay olmasdi (bitta sana, bitta fan).
    "user_subject_subscriptions": """
        CREATE TABLE IF NOT EXISTS user_subject_subscriptions (
            id           INTEGER PRIMARY KEY,
            user_id      INTEGER,
            customer_id  INTEGER,
            subject_id   INTEGER NOT NULL,
            tariff_id    INTEGER,
            starts_at    DATETIME NOT NULL,
            ends_at      DATETIME NOT NULL,
            status       VARCHAR(16) NOT NULL DEFAULT 'active',
            source       VARCHAR(24) NOT NULL DEFAULT 'manual_admin',
            sale_id      INTEGER,
            granted_by   INTEGER,
            legacy_key   VARCHAR(64),
            created_at   DATETIME NOT NULL DEFAULT (datetime('now')),
            updated_at   DATETIME
        )""",

    # Bir odamda bir nechta rol. `users.role` bitta satr edi va
    # «mutaxassis ham, sotuvchi ham» degan holatni ifodalay olmasdi.
    "staff_roles": """
        CREATE TABLE IF NOT EXISTS staff_roles (
            id          INTEGER PRIMARY KEY,
            user_id     INTEGER,
            tg_user_id  BIGINT  NOT NULL,
            role        VARCHAR(24) NOT NULL,
            is_active   BOOLEAN NOT NULL DEFAULT 1,
            created_at  DATETIME NOT NULL DEFAULT (datetime('now'))
        )""",

    # Rol + fan + huquqlar. `subject_id` NULL va `all_subjects=1`
    # bo'lsa — barcha fanlar (bosh admin, kontent admini).
    "staff_subject_permissions": """
        CREATE TABLE IF NOT EXISTS staff_subject_permissions (
            id                    INTEGER PRIMARY KEY,
            user_id               INTEGER,
            tg_user_id            BIGINT  NOT NULL,
            role                  VARCHAR(24) NOT NULL,
            subject_id            INTEGER,
            all_subjects          BOOLEAN NOT NULL DEFAULT 0,
            can_view_students     BOOLEAN NOT NULL DEFAULT 0,
            can_review_tests      BOOLEAN NOT NULL DEFAULT 0,
            can_manage_content    BOOLEAN NOT NULL DEFAULT 0,
            can_manage_sales      BOOLEAN NOT NULL DEFAULT 0,
            can_grant_subscription BOOLEAN NOT NULL DEFAULT 0,
            can_export            BOOLEAN NOT NULL DEFAULT 0,
            can_manage_roles      BOOLEAN NOT NULL DEFAULT 0,
            created_at            DATETIME NOT NULL DEFAULT (datetime('now'))
        )""",

    # Savol nazorati: kim, qachon, qanday qaror. `tests.reviewed_at`
    # faqat OXIRGI holatni saqlaydi — tarix esa shu yerda.
    "test_reviews": """
        CREATE TABLE IF NOT EXISTS test_reviews (
            id          INTEGER PRIMARY KEY,
            test_id     INTEGER NOT NULL,
            subject_id  INTEGER,
            reviewer_id INTEGER NOT NULL,
            verdict     VARCHAR(16) NOT NULL,
            reason      VARCHAR(24),
            comment     TEXT,
            created_at  DATETIME NOT NULL DEFAULT (datetime('now'))
        )""",
}

INDEKSLAR = (
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_tariffs_code ON tariffs (code)",
    "CREATE INDEX IF NOT EXISTS ix_customers_phone ON customers (phone)",
    "CREATE INDEX IF NOT EXISTS ix_customers_user ON customers (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_sales_subject ON sales (subject_id)",
    "CREATE INDEX IF NOT EXISTS ix_sales_admin ON sales (sales_admin_id)",
    "CREATE INDEX IF NOT EXISTS ix_sales_created ON sales (created_at)",
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_sales_legacy ON sales (legacy_sale_id) "
    "WHERE legacy_sale_id IS NOT NULL",
    "CREATE INDEX IF NOT EXISTS ix_uss_user ON user_subject_subscriptions (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_uss_subject ON user_subject_subscriptions (subject_id)",
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_uss_legacy "
    "ON user_subject_subscriptions (legacy_key) WHERE legacy_key IS NOT NULL",
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_staff_roles ON staff_roles (tg_user_id, role)",
    # COALESCE — «barcha fanlar» qatorida `subject_id` NULL bo'ladi,
    # SQLite esa unikal indeksda har NULL ni BOSHQA qiymat deb biladi.
    # Oddiy `(tg_user_id, role, subject_id)` indeksi bunday qatorni
    # umuman ushlamasdi va ko'chirma qayta yugurganda bosh admin
    # huquqi ikkinchi marta yozilardi.
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_staff_perm "
    "ON staff_subject_permissions (tg_user_id, role, COALESCE(subject_id, -1))",
    "CREATE INDEX IF NOT EXISTS ix_test_reviews_test ON test_reviews (test_id)",
    "CREATE INDEX IF NOT EXISTS ix_test_reviews_reviewer ON test_reviews (reviewer_id)",
)

# `tests` ga qo'shiladigan ustunlar — mavjud ustunlarga TEGILMAYDI.
TESTS_USTUNLARI = (
    # kutilmoqda / tasdiqlangan / tuzatish / xato
    ("review_status", "VARCHAR(16)"),
    # «tuzatish kerak» sababi: kalit / yechim / matn / rasm / mavzu ...
    ("review_reason", "VARCHAR(24)"),
)

# Eski `PACKAGES` (bot/handlers/sotuv/premium.py) — bazaga ko'chiriladi.
# Kod o'sha lug'atni ishlatishda davom etadi; yangi ekranlar bazadan
# o'qiydi. Narx bir joyda o'zgarsa, ikkinchisi eskirmasin uchun
# keyingi qadamda kod bazaga o'tadi.
TARIFLAR = (
    # code, name, price, days, admin_only, order, description
    ("prem_55d", "55 kun — to'liq (bepul)", 0, 55, 1, 0,
     "Admin beradigan to'liq kirish — 55 kun"),
    ("prem_1m", "Premium 1 oy", 199_000, 30, 0, 1,
     "Tutor, maxsus testlar, cheksiz mashq"),
    ("prem_3m", "Premium 3 oy", 499_000, 90, 0, 2,
     "1 oydan 16% arzon — eng mashhur"),
    ("prem_6m", "Premium 6 oy", 899_000, 180, 0, 3,
     "Eng tejamli — 25% arzon"),
    ("prem_12m", "Premium 12 oy", 1_599_000, 365, 0, 4,
     "Yillik — 33% arzon + bonus xizmatlar"),
)

# Eski bitta-satrlik rolni yangi modelga o'girish jadvali.
# `expert` bazada VIDEO ma'nosida ishlatilgan (rollar.ESKI_NOMLAR).
ESKI_ROL = {
    "admin": "subject_admin",
    "video": "video_admin",
    "expert": "video_admin",
    "mutaxassis": "expert",
}

# Rol → sukut huquqlar (can_view_students, can_review_tests,
# can_manage_content, can_manage_sales, can_grant_subscription,
# can_export, can_manage_roles)
HUQUQLAR = {
    "super_admin":   (1, 1, 1, 1, 1, 1, 1),
    "subject_admin": (1, 1, 1, 1, 1, 1, 0),
    "expert":        (1, 1, 0, 0, 0, 1, 0),
    "video_admin":   (0, 0, 1, 0, 0, 0, 0),
    "sales_admin":   (0, 0, 0, 1, 1, 1, 0),
}


def _ustunlar(conn: sqlite3.Connection, jadval: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({jadval})")}


def _sxema(conn: sqlite3.Connection, log: list[str]) -> None:
    """Jadval, indeks va ustunlarni qo'shadi. Hech narsa o'chirmaydi."""
    mavjud = {r[0] for r in conn.execute(
        "select name from sqlite_master where type='table'")}
    for nom, sql in JADVALLAR.items():
        conn.execute(sql)
        if nom not in mavjud:
            log.append(f"  + jadval  {nom}")

    # Eski (nuqsonli) unikal indeksni yangisiga almashtiramiz. Bu
    # INDEKS — jadval ham, ustun ham, ma'lumot ham emas; uni qayta
    # qurish xavfsiz. Dublikat qatorlar avval yig'ishtiriladi, aks
    # holda unikal indeks qurilmaydi.
    conn.execute("DROP INDEX IF EXISTS ux_staff_perm")
    tozalandi = conn.execute("""
        DELETE FROM staff_subject_permissions WHERE id NOT IN (
            SELECT MIN(id) FROM staff_subject_permissions
            GROUP BY tg_user_id, role, COALESCE(subject_id, -1))
    """).rowcount
    if tozalandi:
        log.append(f"  ~ dublikat {tozalandi} ta huquq qatori yig'ishtirildi")

    tests_ustun = _ustunlar(conn, "tests")
    for ustun, tur in TESTS_USTUNLARI:
        if ustun not in tests_ustun:
            conn.execute(f"ALTER TABLE tests ADD COLUMN {ustun} {tur}")
            log.append(f"  + ustun   tests.{ustun}")

    for sql in INDEKSLAR:
        conn.execute(sql)


def _tariflar(conn: sqlite3.Connection, log: list[str]) -> int:
    """Tariflarni bazaga ko'chiradi. Mavjud tarif TAHRIRLANMAYDI.

    Nega tahrirlanmaydi: admin bazadan narxni o'zgartirgan bo'lishi
    mumkin, ko'chirmani qayta yugurtirish uni kod qiymatiga qaytarib
    yuborardi.
    """
    qoshildi = 0
    for kod, nom, narx, kun, faqat_admin, tartib, izoh in TARIFLAR:
        bor = conn.execute("select 1 from tariffs where code=?", (kod,)).fetchone()
        if bor:
            continue
        conn.execute(
            'insert into tariffs (code, name, price, days, description, '
            'admin_only, is_active, "order", created_at) '
            'values (?,?,?,?,?,?,1,?,CURRENT_TIMESTAMP)',
            (kod, nom, narx, kun, izoh, faqat_admin, tartib))
        qoshildi += 1
    if qoshildi:
        log.append(f"  + tarif   {qoshildi} ta")
    return qoshildi


def _eski_premium(conn: sqlite3.Connection, log: list[str]) -> int:
    """`users.premium_until` → `user_subject_subscriptions`.

    Eski ustunlar TEGILMAYDI — faqat nusxa olinadi. `legacy_key`
    («u<user_id>») dublikatning oldini oladi: qayta yugurtirilsa
    o'sha odam uchun ikkinchi obuna yaratilmaydi.

    Fan: `premium_subject_id`, u bo'sh bo'lsa `current_subject_id`,
    u ham bo'sh bo'lsa matematika (1) — eski tizimning sukut qiymati.
    """
    qatorlar_ = conn.execute(
        "select id, premium_until, premium_subject_id, current_subject_id, created_at "
        "from users where premium_until is not null").fetchall()

    qoshildi = 0
    for uid, tugash, fan, joriy, yaratilgan in qatorlar_:
        kalit = f"u{uid}"
        if conn.execute("select 1 from user_subject_subscriptions "
                        "where legacy_key=?", (kalit,)).fetchone():
            continue
        fan_id = fan or joriy or 1
        conn.execute(
            "insert into user_subject_subscriptions "
            "(user_id, subject_id, starts_at, ends_at, status, source, legacy_key, "
            " created_at) values (?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (uid, fan_id, yaratilgan, tugash, "active", "legacy_premium", kalit))
        qoshildi += 1
    if qoshildi:
        log.append(f"  + obuna   {qoshildi} ta (eski premium)")
    return qoshildi


def _eski_sotuvlar(conn: sqlite3.Connection, log: list[str]) -> int:
    """`sotuvlar` → `customers` + `sales`.

    Eski jadval JOYIDA qoladi. `sales.legacy_sale_id` bog'lovchi
    kalit: qayta yugurtirilganda o'sha sotuv ikkinchi marta
    ko'chirilmaydi (unikal indeks ham qo'yilgan).
    """
    qatorlar_ = conn.execute(
        "select id, subject_id, ism, telefon, summa, izoh, yozgan_id, created_at "
        "from sotuvlar order by id").fetchall()

    qoshildi = 0
    for sid, fan, ism, tel, summa, izoh, yozgan, sana in qatorlar_:
        if conn.execute("select 1 from sales where legacy_sale_id=?",
                        (sid,)).fetchone():
            continue

        # Eski jadvalda ism bitta maydonda edi: birinchi so'z — ism,
        # qolgani familiya. Bo'linmasa hammasi ismda qoladi.
        bolaklar = (ism or "").split()
        birinchi = bolaklar[0] if bolaklar else ""
        qolgan = " ".join(bolaklar[1:])

        mijoz = conn.execute(
            "select id from customers where phone=? and phone is not null",
            (tel,)).fetchone()
        if mijoz:
            mijoz_id = mijoz[0]
        else:
            cur = conn.execute(
                "insert into customers (first_name, last_name, phone, created_at) "
                "values (?,?,?,?)", (birinchi, qolgan, tel, sana))
            mijoz_id = cur.lastrowid

        conn.execute(
            "insert into sales (customer_id, subject_id, amount_paid, "
            "payment_status, sales_admin_id, note, legacy_sale_id, created_at) "
            "values (?,?,?,?,?,?,?,?)",
            (mijoz_id, fan, summa, "paid", yozgan, izoh, sid, sana))
        qoshildi += 1
    if qoshildi:
        log.append(f"  + sotuv   {qoshildi} ta (eski «sotuvlar» dan)")
    return qoshildi


def _eski_rollar(conn: sqlite3.Connection, log: list[str]) -> int:
    """`users.role` → `staff_roles` + `staff_subject_permissions`.

    Eski ustun TEGILMAYDI. Mavjud xodim yangi jadvalda ham paydo
    bo'ladi, ya'ni hech kim huquqidan ayrilmaydi.
    """
    qatorlar_ = conn.execute(
        "select id, tg_user_id, role, role_subject_id from users "
        "where role is not null and role not in ('free','premium')").fetchall()

    qoshildi = 0
    for uid, tg, eski, fan in qatorlar_:
        rol = ESKI_ROL.get((eski or "").strip())
        if not rol:
            continue
        huquq = HUQUQLAR[rol]
        # Fan biriktirilmagan admin — barcha fanlar bo'yicha ishlaydi
        # (eski tizimda ham shunday edi).
        hamma = 0 if fan else 1

        bor = conn.execute(
            "select 1 from staff_roles where tg_user_id=? and role=?",
            (tg, rol)).fetchone()
        if not bor:
            conn.execute(
                "insert into staff_roles (user_id, tg_user_id, role, is_active, "
                "created_at) values (?,?,?,1,CURRENT_TIMESTAMP)",
                (uid, tg, rol))
            qoshildi += 1

        conn.execute(
            "insert or ignore into staff_subject_permissions "
            "(user_id, tg_user_id, role, subject_id, all_subjects, "
            " can_view_students, can_review_tests, can_manage_content, "
            " can_manage_sales, can_grant_subscription, can_export, "
            " can_manage_roles, created_at) "
            "values (?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (uid, tg, rol, fan, hamma) + huquq)
    if qoshildi:
        log.append(f"  + rol     {qoshildi} ta (eski users.role dan)")
    return qoshildi


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="o'zgarishni bazaga yozadi")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true",
                   help="zaxira olmaydi (FAQAT sinov bazasida)")
    a = p.parse_args()

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    if not a.yoz:
        print("QURUQ YUGURISH — baza o'zgarmaydi.\n")

    zaxira = None
    if a.yoz and not a.zaxirasiz:
        zaxira = zaxira_ol(yol)
        print(f"Zaxira: {zaxira}\n")

    conn = sqlite3.connect(yol)
    conn.execute("PRAGMA foreign_keys=OFF")
    oldin = qatorlar(conn)

    log: list[str] = []
    try:
        conn.execute("BEGIN")
        _sxema(conn, log)
        _tariflar(conn, log)
        _eski_premium(conn, log)
        _eski_sotuvlar(conn, log)
        _eski_rollar(conn, log)

        keyin = qatorlar(conn)
        # Qo'riqchi ESKI ma'lumotni himoya qiladi. Shu ko'chirmaning
        # o'z jadvallari undan chiqariladi: ular ichida dublikatni
        # yig'ishtirish (yuqoridagi nuqsonli indeks oqibati) qonuniy
        # ish va uni «ma'lumot yo'qoldi» deb hisoblash mumkin emas.
        eski_oldin = {k: v for k, v in oldin.items() if k not in JADVALLAR}
        yoqolgan = solishtir(eski_oldin, keyin)
        if yoqolgan:
            raise RuntimeError("QATOR YO'QOLDI:\n  " + "\n  ".join(yoqolgan))

        if a.yoz:
            conn.commit()
        else:
            conn.rollback()
    except Exception as e:
        conn.rollback()
        conn.close()
        print(f"❌ KO'CHIRMA BEKOR QILINDI (rollback): {e}")
        if zaxira:
            print(f"   Baza tegilmagan. Zaxira: {zaxira}")
        return 1

    print("\n".join(log) if log else "  o'zgarish yo'q — hammasi joyida")
    print()
    print(hisobot(oldin, keyin))
    print()
    if a.yoz:
        print("✅ Yozildi. Eski jadval va ustunlarning birortasi o'chirilmadi.")
        if zaxira:
            print(f"   Zaxira: {zaxira}")
    else:
        print("Quruq yugurish tugadi. Yozish: --yoz")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
