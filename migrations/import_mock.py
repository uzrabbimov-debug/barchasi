# -*- coding: utf-8 -*-
"""Mock variantlarini serverdagi bazaga import qilish.

    python -m migrations.import_mock

Ikki qat'iy qoida:

1. **Admin sozlamalari saqlanadi.** Mock allaqachon bazada bo'lsa,
   `is_published`, `timer_mode`, `entry_mode`, `access_level`,
   `analysis_level`, `max_attempts` TEGILMAYDI. Aks holda har yangilashda
   admin qo'lda qo'ygan holat nolga qaytardi va e'lon qilingan mock
   o'z-o'zidan yopilib qolardi.
2. **Urinishlar tegilmaydi.** `mock_attempts` / `mock_answers` ga bu
   skript yozmaydi ham, o'chirmaydi ham.
"""
from __future__ import annotations

import gzip
import json
import re
import sqlite3
import sys
from pathlib import Path

from bot.config import settings

if hasattr(sys.stdout, "reconfigure"):      # Windows konsoli cp1251 bo'lishi mumkin
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MANBA = Path("migrations/mock_export.json.gz")

# Import qayta yozmaydigan ustunlar — bularni admin bot ichidan boshqaradi
ADMIN_USTUNLARI = {
    "is_published", "timer_mode", "entry_mode",
    "access_level", "analysis_level", "max_attempts",
    "keyboard_mode", "code", "code_active_until",
    "result_mode", "result_chat", "closed_at",
}

# Yangi variant birinchi marta tushganda beriladigan qiymatlar.
# `is_published = 0` — mock O'ZI OCHILMAYDI: admin ko'rib chiqib,
# `/mockadmin` dan e'lon qiladi. Tekshirilmagan variant o'quvchiga
# ketib qolishidan ko'ra bir tugma bosilgani yaxshi.
BOSHLANGICH = {
    "is_published": 0,
    "timer_mode": "timed",
    "entry_mode": "both",
    "access_level": "free",
    "analysis_level": "premium",
    "max_attempts": 0,
    "keyboard_mode": "auto",
    "is_manual": 0,
}


def _baza_yoli() -> Path:
    """`sqlite+aiosqlite:///data/ai_ustoz.db` -> `data/ai_ustoz.db`."""
    url = settings.DATABASE_URL
    return Path(url.split("///")[-1]) if "///" in url else Path("data/ai_ustoz.db")


def _ustunlar(db: sqlite3.Connection, jadval: str) -> list[str]:
    return [r[1] for r in db.execute(f"PRAGMA table_info({jadval})")]


# Jadvallar shu yerda yaratiladi, `init_db` da emas: serverdagi
# `bot/database.py` bu yerdagidan eskiroq bo'lishi mumkin va uni
# almashtirish xavfli. Yangilanish faqat mock jadvallariga tegadi.
JADVALLAR = [
    """CREATE TABLE IF NOT EXISTS mock_attempts (
        id              INTEGER PRIMARY KEY,
        user_id         INTEGER NOT NULL,
        mock_id         INTEGER NOT NULL,
        entry_mode      VARCHAR(16) NOT NULL DEFAULT 'submit',
        timer_mode      VARCHAR(16) NOT NULL DEFAULT 'timed',
        current_slot    INTEGER NOT NULL DEFAULT 1,
        ball            FLOAT NOT NULL DEFAULT 0,
        max_ball        FLOAT NOT NULL DEFAULT 100,
        percent         FLOAT NOT NULL DEFAULT 0,
        level           VARCHAR(8),
        correct_count   INTEGER NOT NULL DEFAULT 0,
        wrong_count     INTEGER NOT NULL DEFAULT 0,
        blank_count     INTEGER NOT NULL DEFAULT 0,
        rasch_theta     FLOAT,
        rasch_xato      FLOAT,
        rasch_kutilgan  FLOAT,
        warned          VARCHAR(32),
        t_ball          FLOAT,
        t_guruh         INTEGER NOT NULL DEFAULT 0,
        is_finished     BOOLEAN NOT NULL DEFAULT 0,
        timed_out       BOOLEAN NOT NULL DEFAULT 0,
        started_at      DATETIME NOT NULL,
        finished_at     DATETIME,
        total_seconds   INTEGER NOT NULL DEFAULT 0,
        ai_feedback     TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS mock_answers (
        id          INTEGER PRIMARY KEY,
        attempt_id  INTEGER NOT NULL,
        slot_no     INTEGER NOT NULL,
        part        VARCHAR(2) NOT NULL DEFAULT '',
        answer_raw  TEXT,
        is_correct  BOOLEAN NOT NULL DEFAULT 0,
        ball_earned FLOAT NOT NULL DEFAULT 0,
        seconds     INTEGER NOT NULL DEFAULT 0,
        flagged     BOOLEAN NOT NULL DEFAULT 0,
        answered_at DATETIME NOT NULL
    )""",
    # Eski bazada jadval allaqachon bo'lsa — ustunni qo'shamiz
    "ALTER TABLE mock_attempts ADD COLUMN warned VARCHAR(32)",
    # Rasmiy shkala: T-ball va u hisoblangan paytdagi guruh hajmi
    "ALTER TABLE mock_attempts ADD COLUMN t_ball FLOAT",
    "ALTER TABLE mock_attempts ADD COLUMN t_guruh INTEGER NOT NULL DEFAULT 0",
    "CREATE INDEX IF NOT EXISTS ix_mock_attempts_user ON mock_attempts (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_mock_attempts_mock ON mock_attempts (mock_id)",
    "CREATE INDEX IF NOT EXISTS ix_mock_answers_attempt ON mock_answers (attempt_id)",
]

# `mock_tests` ga admin sozlamalari ustunlari (jadval quvur tomonidan
# yaratilgan bo'lishi mumkin — unda bu ustunlar yo'q)
YANGI_USTUNLAR = {
    "is_published": "BOOLEAN DEFAULT 0",
    "timer_mode": "VARCHAR(16) DEFAULT 'timed'",
    "entry_mode": "VARCHAR(16) DEFAULT 'both'",
    "access_level": "VARCHAR(16) DEFAULT 'free'",
    "analysis_level": "VARCHAR(16) DEFAULT 'premium'",
    "max_attempts": "INTEGER DEFAULT 0",
    "code": "VARCHAR(16)",
    "code_active_until": "DATETIME",
    "keyboard_mode": "VARCHAR(8) DEFAULT 'auto'",
    "is_manual": "BOOLEAN DEFAULT 0",
    "created_by": "INTEGER",
    "result_mode": "VARCHAR(16) DEFAULT 'instant'",
    "result_chat": "VARCHAR(64)",
    "closed_at": "DATETIME",
}

# `mock_test_items` ga keyin qo'shilgan ustunlar (jadval eski bazada
# ularsiz yaratilgan bo'lishi mumkin)
ITEM_USTUNLARI = {
    "band_count": "INTEGER NOT NULL DEFAULT 1",
}

MOCK_TESTS_JADVAL = """CREATE TABLE IF NOT EXISTS mock_tests (
    id              INTEGER PRIMARY KEY,
    slug            TEXT NOT NULL,
    name            TEXT NOT NULL,
    subject_id      INTEGER NOT NULL,
    difficulty      TEXT NOT NULL,
    version         INTEGER NOT NULL DEFAULT 1,
    total_ball      REAL NOT NULL,
    question_count  INTEGER NOT NULL,
    time_limit_min  INTEGER NOT NULL DEFAULT 150,
    variant_path    TEXT,
    solution_path   TEXT,
    qc_rounds       INTEGER,
    qc_fixed        INTEGER,
    qc_replaced     INTEGER,
    created_at      TEXT
)"""

MOCK_ITEMS_JADVAL = """CREATE TABLE IF NOT EXISTS mock_test_items (
    mock_id          INTEGER NOT NULL,
    slot_no          INTEGER NOT NULL,
    question_id      INTEGER,
    test_kind        TEXT NOT NULL,
    ball             TEXT NOT NULL DEFAULT '',
    band_count       INTEGER NOT NULL DEFAULT 1,
    section          TEXT,
    cognitive_level  TEXT,
    difficulty_level TEXT,
    method_type_id   INTEGER,
    answer_key       TEXT NOT NULL,
    source_ref       TEXT,
    derived          INTEGER NOT NULL DEFAULT 0,
    subtopic_id      INTEGER,
    PRIMARY KEY (mock_id, slot_no)
)"""


# Kalitdagi `a) … ; b) …` bandlari — `mock_engine._QISM_RE` bilan bir xil.
_BAND_RE = re.compile(r"([abcd])\)\s*(.*?)(?=;\s*[abcd]\)|$)", re.S)


def _band_count_tikla(db: sqlite3.Connection, mock_idlar: list) -> None:
    """Ochiq savollarning `band_count` ini kalitdan qayta hisoblaydi."""
    if "band_count" not in _ustunlar(db, "mock_test_items"):
        return
    shart, arg = "", []
    if mock_idlar:
        shart = f" WHERE mock_id IN ({','.join('?' * len(mock_idlar))})"
        arg = list(mock_idlar)
    qatorlar = db.execute(
        "SELECT mock_id, slot_no, test_kind, ball, answer_key "
        "FROM mock_test_items" + shart, arg).fetchall()
    for mock_id, slot_no, test_kind, ball, answer_key in qatorlar:
        if test_kind in ("Y-1", "Y-2"):
            n = 1
        else:
            n = len({m.group(1) for m in _BAND_RE.finditer(answer_key or "")})
            if not n:
                n = len([b for b in str(ball or "").split("+") if b.strip()]) or 1
        db.execute("UPDATE mock_test_items SET band_count=? "
                   "WHERE mock_id=? AND slot_no=?", (n, mock_id, slot_no))


def _sxemani_tayyorla(db: sqlite3.Connection) -> None:
    db.execute(MOCK_TESTS_JADVAL)
    db.execute(MOCK_ITEMS_JADVAL)
    for sql in JADVALLAR:
        try:
            db.execute(sql)
        except sqlite3.OperationalError as e:
            # `ALTER TABLE ... ADD COLUMN` yangi bazada «duplicate column»
            # beradi — ustun `CREATE TABLE` da allaqachon bor. Bu xato emas.
            if "duplicate column" not in str(e).lower():
                raise

    mavjud = _ustunlar(db, "mock_tests")
    for ustun, tur in YANGI_USTUNLAR.items():
        if ustun not in mavjud:
            db.execute(f"ALTER TABLE mock_tests ADD COLUMN {ustun} {tur}")

    # `mock_test_items` ham eski bazada ustunsiz qolishi mumkin. Ilgari bu
    # yerda faqat `mock_tests` yangilanardi — natijada mavjud bazaga
    # deploy qilinganda yangi ustun paydo bo'lmasdi.
    mavjud_item = _ustunlar(db, "mock_test_items")
    for ustun, tur in ITEM_USTUNLARI.items():
        if ustun not in mavjud_item:
            db.execute(f"ALTER TABLE mock_test_items ADD COLUMN {ustun} {tur}")
    db.commit()


def main() -> None:
    if not MANBA.exists():
        print(f"  ! {MANBA} yo'q — mock import o'tkazildi")
        return

    baza = _baza_yoli()
    if not baza.exists():
        raise SystemExit(f"✗ Baza topilmadi: {baza}. Avval init_db ishga tushirilsin.")

    with gzip.open(MANBA, "rt", encoding="utf-8") as f:
        malumot = json.load(f)

    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    _sxemani_tayyorla(db)

    yangi = yangilangan = saqlangan = 0

    for m in malumot.get("mock_tests", []):
        # Eksport eski bazadan olingan bo'lsa, admin ustunlari unda
        # bo'lmaydi — boshlang'ich qiymat qo'yamiz (jadvalda NOT NULL).
        for ustun, qiymat in BOSHLANGICH.items():
            m.setdefault(ustun, qiymat)

        ustunlar = [u for u in _ustunlar(db, "mock_tests") if u in m]
        mavjud = db.execute("SELECT * FROM mock_tests WHERE id = ?", (m["id"],)).fetchone()

        if mavjud is None:
            db.execute(
                f"INSERT INTO mock_tests ({','.join(ustunlar)}) "
                f"VALUES ({','.join('?' * len(ustunlar))})",
                [m[u] for u in ustunlar],
            )
            yangi += 1
        else:
            # Admin belgilagan sozlamalar ustiga yozilmaydi
            tegiladigan = [u for u in ustunlar if u not in ADMIN_USTUNLARI and u != "id"]
            db.execute(
                f"UPDATE mock_tests SET {','.join(f'{u}=?' for u in tegiladigan)} "
                f"WHERE id = ?",
                [m[u] for u in tegiladigan] + [m["id"]],
            )
            yangilangan += 1
            saqlangan += 1

    # Topshiriqlar to'liq almashtiriladi: variant o'zgargan bo'lsa eski
    # slotlar qolib ketmasin (mock ichida 45 ta pozitsiya bo'lishi shart).
    mock_idlar = [m["id"] for m in malumot.get("mock_tests", [])]
    if mock_idlar:
        db.execute(
            f"DELETE FROM mock_test_items WHERE mock_id IN "
            f"({','.join('?' * len(mock_idlar))})", mock_idlar)

    item_ustunlar = _ustunlar(db, "mock_test_items")
    items = malumot.get("mock_test_items", [])
    for it in items:
        u = [x for x in item_ustunlar if x in it]
        db.execute(
            f"INSERT INTO mock_test_items ({','.join(u)}) "
            f"VALUES ({','.join('?' * len(u))})",
            [it[x] for x in u],
        )

    # `band_count` eksportda bo'lmasligi mumkin — unda SQLite sukut 1 ni
    # qo'yadi va ochiq savolning ikkinchi bandi keshda yo'qoladi. Shuning
    # uchun import har safar uni kalitdan qayta hisoblaydi: deploy tartibi
    # muhim bo'lmasin va alohida migratsiya talab qilinmasin.
    _band_count_tikla(db, mock_idlar)

    db.commit()

    print(f"▶ Mock import: {yangi} yangi, {yangilangan} yangilangan variant "
          f"({saqlangan} tasida admin sozlamalari saqlandi), {len(items)} topshiriq")

    # Variant fayllari joyidami — botda savol ko'rsatish shularga bog'liq
    yoq = [y for y in malumot.get("_fayllar", []) if not Path(y).exists()]
    if yoq:
        print("  ! Variant fayli topilmadi (botda savol matni ko'rsatilmaydi, "
              "faqat javob varaqasi ishlaydi):")
        for y in yoq:
            print(f"    - {y}")


if __name__ == "__main__":
    main()
