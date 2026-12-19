# -*- coding: utf-8 -*-
"""O'qitish dvigateli — QO'SHIMCHA ko'chirma (hech narsa o'chmaydi).

NIMA QILADI

  1. Zaxira oladi (`data/ai_ustoz.db.bak_...`).
  2. Ko'chirmadan oldingi qator sanog'ini yozib oladi.
  3. BITTA tranzaksiyada yangi jadvallarni yaratadi:
        user_skill_mastery   — mahorat darajasidagi o'zlashtirish
        skill_prerequisites  — mahoratlar orasidagi asos grafi
        lesson_blocks        — 2-5 daqiqalik mikro bloklar
        learning_images      — rasm/sxema + MANBA (yo'qolmasin)
        attempt_errors       — xato toifasi va intervention
        flashcards           — termin kartochkalari
        flashcard_reviews    — kartochka takrori
        diagnostic_runs      — adaptiv tashxis sessiyasi
        study_sessions       — «bugungi dars» sessiyasi
     va `method_types` ga uchta ustun qo'shadi:
        competency      — 17 ta kompetensiyadan biri (mahorat turi)
        is_calculation  — hisoblash talab qiladimi
        needs_image     — rasmsiz berib bo'lmaydimi
  4. Qator sanog'ini qayta oladi va SOLISHTIRADI. Eski jadvalda
     bitta qator kamaysa — tranzaksiya orqaga qaytariladi.

NEGA YANGI «skills» JADVALI YO'Q. Mahorat uchun mavjud
`method_types` ishlatiladi (Bo'lim → Mavzu → Qism mavzu → Usul
turi) — u aynan shu daraja. Parallel taksonomiya yaratish
11 563 qatorli jadvalning nusxasini yasab, ikkalasini bir-biriga
moslashtirish muammosini tug'dirardi. Shuning uchun `skill_id`
hamma joyda `method_types.id` ga ishora qiladi.

HECH NARSA O'CHIRILMAYDI. `users`, `tests`, `test_attempts`,
`user_topic_progress`, `mock_*`, `subjects`, `topics`, `lessons`,
`sales` — hammasi tegilmasdan qoladi. DROP / TRUNCATE yo'q.

IDEMPOTENT. Jadvallar `IF NOT EXISTS`, ustunlar esa
`PRAGMA table_info` bilan tekshiriladi — ikki marta yugurtirish
natijasi bir xil.

    venv/Scripts/python.exe migrations/oquv_dvigatel_20260909.py         # quruq
    venv/Scripts/python.exe migrations/oquv_dvigatel_20260909.py --yoz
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

JADVALLAR = {
    # Mahorat darajasidagi o'zlashtirish. `UserTopicProgress` ni
    # ALMASHTIRMAYDI — u mavzu darajasida ishlashda davom etadi.
    "user_skill_mastery": """
        CREATE TABLE IF NOT EXISTS user_skill_mastery (
            id              INTEGER PRIMARY KEY,
            user_id         INTEGER NOT NULL REFERENCES users(id),
            subject_id      INTEGER NOT NULL REFERENCES subjects(id),
            skill_id        INTEGER NOT NULL REFERENCES method_types(id),
            mastery_score   FLOAT   NOT NULL DEFAULT 0,
            confidence      FLOAT   NOT NULL DEFAULT 0,
            state           VARCHAR(16) NOT NULL DEFAULT 'unknown',
            urinish         INTEGER NOT NULL DEFAULT 0,
            togri           INTEGER NOT NULL DEFAULT 0,
            yechim_korilgan INTEGER NOT NULL DEFAULT 0,
            ketma_ket_togri INTEGER NOT NULL DEFAULT 0,
            last_attempt_at DATETIME,
            next_review_at  DATETIME,
            review_bosqich  INTEGER NOT NULL DEFAULT 0,
            updated_at      DATETIME NOT NULL DEFAULT (datetime('now')),
            UNIQUE (user_id, skill_id)
        )
    """,
    # Asos grafi. Sikl kiritilishi mumkin bo'lgani uchun o'qish
    # tomonida chuqurlik cheklangan (`zanjir.MAKS_CHUQUR`).
    "skill_prerequisites": """
        CREATE TABLE IF NOT EXISTS skill_prerequisites (
            id                    INTEGER PRIMARY KEY,
            skill_id              INTEGER NOT NULL REFERENCES method_types(id),
            prerequisite_skill_id INTEGER NOT NULL REFERENCES method_types(id),
            importance            INTEGER NOT NULL DEFAULT 3,
            created_at            DATETIME NOT NULL DEFAULT (datetime('now')),
            UNIQUE (skill_id, prerequisite_skill_id)
        )
    """,
    # Rasm MANBASI majburiy: manbasiz rasmni keyin qayta tekshirib
    # bo'lmaydi va uni savolda ishlatish mumkin emas.
    "learning_images": """
        CREATE TABLE IF NOT EXISTS learning_images (
            id           INTEGER PRIMARY KEY,
            subject_id   INTEGER NOT NULL REFERENCES subjects(id),
            topic_id     INTEGER REFERENCES topics(id),
            subtopic_id  INTEGER REFERENCES subtopics(id),
            skill_id     INTEGER REFERENCES method_types(id),
            path         VARCHAR(512) NOT NULL,
            tg_file_id   VARCHAR(256),
            caption      TEXT,
            labels       TEXT,
            manba        VARCHAR(256) NOT NULL,
            huquq        VARCHAR(256),
            tekshirgan   INTEGER,
            created_at   DATETIME NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "lesson_blocks": """
        CREATE TABLE IF NOT EXISTS lesson_blocks (
            id           INTEGER PRIMARY KEY,
            lesson_id    INTEGER REFERENCES lessons(id),
            topic_id     INTEGER REFERENCES topics(id),
            subtopic_id  INTEGER REFERENCES subtopics(id),
            skill_id     INTEGER REFERENCES method_types(id),
            kind         VARCHAR(24) NOT NULL,
            "order"      INTEGER NOT NULL DEFAULT 0,
            title        VARCHAR(256),
            body         TEXT,
            image_id     INTEGER REFERENCES learning_images(id),
            test_id      INTEGER REFERENCES tests(id),
            davomiylik   INTEGER NOT NULL DEFAULT 60,
            manba        VARCHAR(256),
            is_published BOOLEAN NOT NULL DEFAULT 0,
            created_at   DATETIME NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "attempt_errors": """
        CREATE TABLE IF NOT EXISTS attempt_errors (
            id           INTEGER PRIMARY KEY,
            attempt_id   INTEGER NOT NULL REFERENCES test_attempts(id),
            user_id      INTEGER NOT NULL REFERENCES users(id),
            subject_id   INTEGER NOT NULL REFERENCES subjects(id),
            skill_id     INTEGER REFERENCES method_types(id),
            category     VARCHAR(24) NOT NULL,
            ai_taklif    VARCHAR(24),
            intervention VARCHAR(24),
            bajarildi    BOOLEAN NOT NULL DEFAULT 0,
            izoh         TEXT,
            created_at   DATETIME NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "flashcards": """
        CREATE TABLE IF NOT EXISTS flashcards (
            id           INTEGER PRIMARY KEY,
            subject_id   INTEGER NOT NULL REFERENCES subjects(id),
            topic_id     INTEGER REFERENCES topics(id),
            subtopic_id  INTEGER REFERENCES subtopics(id),
            skill_id     INTEGER REFERENCES method_types(id),
            front        TEXT NOT NULL,
            back         TEXT NOT NULL,
            difficulty   INTEGER NOT NULL DEFAULT 2,
            manba        VARCHAR(256) NOT NULL,
            is_published BOOLEAN NOT NULL DEFAULT 0,
            created_at   DATETIME NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "flashcard_reviews": """
        CREATE TABLE IF NOT EXISTS flashcard_reviews (
            id             INTEGER PRIMARY KEY,
            user_id        INTEGER NOT NULL REFERENCES users(id),
            flashcard_id   INTEGER NOT NULL REFERENCES flashcards(id),
            rating         INTEGER NOT NULL,
            bosqich        INTEGER NOT NULL DEFAULT 0,
            reviewed_at    DATETIME NOT NULL DEFAULT (datetime('now')),
            next_review_at DATETIME
        )
    """,
    "diagnostic_runs": """
        CREATE TABLE IF NOT EXISTS diagnostic_runs (
            id          INTEGER PRIMARY KEY,
            user_id     INTEGER NOT NULL REFERENCES users(id),
            subject_id  INTEGER NOT NULL REFERENCES subjects(id),
            bosqich     VARCHAR(16) NOT NULL DEFAULT 'bolim',
            holat       VARCHAR(16) NOT NULL DEFAULT 'ochiq',
            holat_json  TEXT,
            natija_json TEXT,
            started_at  DATETIME NOT NULL DEFAULT (datetime('now')),
            finished_at DATETIME
        )
    """,
    "study_sessions": """
        CREATE TABLE IF NOT EXISTS study_sessions (
            id                  INTEGER PRIMARY KEY,
            user_id             INTEGER NOT NULL REFERENCES users(id),
            subject_id          INTEGER NOT NULL REFERENCES subjects(id),
            reja_json           TEXT,
            qadam               INTEGER NOT NULL DEFAULT 0,
            savol_soni          INTEGER NOT NULL DEFAULT 0,
            togri_soni          INTEGER NOT NULL DEFAULT 0,
            ketma_ket_xato      INTEGER NOT NULL DEFAULT 0,
            oxirgi_kompetensiya VARCHAR(32),
            bir_xil_ketma_ket   INTEGER NOT NULL DEFAULT 0,
            boshlangich_foiz    FLOAT NOT NULL DEFAULT 0,
            holat               VARCHAR(16) NOT NULL DEFAULT 'ochiq',
            started_at          DATETIME NOT NULL DEFAULT (datetime('now')),
            finished_at         DATETIME
        )
    """,
}

INDEKSLAR = (
    "CREATE INDEX IF NOT EXISTS ix_usm_user ON user_skill_mastery (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_usm_skill ON user_skill_mastery (skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_usm_state ON user_skill_mastery (state)",
    "CREATE INDEX IF NOT EXISTS ix_usm_review ON user_skill_mastery (next_review_at)",
    "CREATE INDEX IF NOT EXISTS ix_sp_skill ON skill_prerequisites (skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_sp_prereq ON skill_prerequisites (prerequisite_skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_lb_skill ON lesson_blocks (skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_lb_topic ON lesson_blocks (topic_id)",
    "CREATE INDEX IF NOT EXISTS ix_lb_pub ON lesson_blocks (is_published)",
    "CREATE INDEX IF NOT EXISTS ix_li_subject ON learning_images (subject_id)",
    "CREATE INDEX IF NOT EXISTS ix_li_skill ON learning_images (skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_ae_user ON attempt_errors (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_ae_cat ON attempt_errors (category)",
    "CREATE INDEX IF NOT EXISTS ix_ae_skill ON attempt_errors (skill_id)",
    "CREATE INDEX IF NOT EXISTS ix_fc_subject ON flashcards (subject_id)",
    "CREATE INDEX IF NOT EXISTS ix_fc_pub ON flashcards (is_published)",
    "CREATE INDEX IF NOT EXISTS ix_fcr_user ON flashcard_reviews (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_fcr_next ON flashcard_reviews (next_review_at)",
    "CREATE INDEX IF NOT EXISTS ix_dr_user ON diagnostic_runs (user_id, holat)",
    "CREATE INDEX IF NOT EXISTS ix_ss_user ON study_sessions (user_id, holat)",
)

# Mavjud jadvalga qo'shiladigan ustunlar: (jadval, ustun, ta'rif)
USTUNLAR = (
    # Mahorat turi — 17 ta kompetensiyadan biri. NULL qolsa savol
    # tanlash va xato tasnifi umumiy qoidaga tushadi (buziluv yo'q).
    ("method_types", "competency", "VARCHAR(32)"),
    ("method_types", "is_calculation", "BOOLEAN NOT NULL DEFAULT 0"),
    ("method_types", "needs_image", "BOOLEAN NOT NULL DEFAULT 0"),
)


def _ustunlar(conn: sqlite3.Connection, jadval: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({jadval})")}


def ishla(conn: sqlite3.Connection) -> list[str]:
    """Sxemani qo'llaydi va nima qilinganini qaytaradi."""
    qadamlar = []
    bor = {r[0] for r in conn.execute(
        "select name from sqlite_master where type='table'")}

    for nom, sql in JADVALLAR.items():
        conn.execute(sql)
        qadamlar.append(f"{'yaratildi' if nom not in bor else 'bor edi':10s} jadval  {nom}")

    for sql in INDEKSLAR:
        conn.execute(sql)
    qadamlar.append(f"{'qo‘yildi':10s} indeks  {len(INDEKSLAR)} ta")

    for jadval, ustun, tarif in USTUNLAR:
        if jadval not in bor:
            qadamlar.append(f"{'yo‘q':10s} jadval  {jadval} (ustun qo'shilmadi)")
            continue
        if ustun in _ustunlar(conn, jadval):
            qadamlar.append(f"{'bor edi':10s} ustun   {jadval}.{ustun}")
            continue
        conn.execute(f"ALTER TABLE {jadval} ADD COLUMN {ustun} {tarif}")
        qadamlar.append(f"{'qo‘shildi':10s} ustun   {jadval}.{ustun}")

    return qadamlar


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="o'zgarishni bazaga yozadi")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    if a.yoz:
        nusxa = zaxira_ol(yol)
        print(f"Zaxira: {nusxa}")

    conn = sqlite3.connect(yol)
    try:
        oldin = qatorlar(conn)
        conn.execute("BEGIN")
        qadamlar = ishla(conn)

        if not a.yoz:
            conn.rollback()
            print("QURUQ YUGURISH — hech narsa yozilmadi\n")
            print("\n".join(qadamlar))
            print("\nYozish uchun: --yoz")
            return 0

        keyin = qatorlar(conn)
        xatolar = solishtir(oldin, keyin)
        if xatolar:
            conn.rollback()
            print("KO'CHIRMA BEKOR QILINDI — ma'lumot yo'qoldi:")
            print("\n".join(xatolar))
            return 2

        conn.commit()
        print("\n".join(qadamlar))
        print()
        print(hisobot(oldin, qatorlar(conn)))
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
