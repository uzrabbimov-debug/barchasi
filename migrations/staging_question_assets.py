# -*- coding: utf-8 -*-
"""FAQAT STAGING: savol illyustratsiyasi uchun additive sxema.

PRODUCTION BAZAGA QO'LLANMAYDI. Skript `data/ai_ustoz.db` ni (va nomi
`ai_ustoz.db` bilan boshlanadigan har qanday faylni) rad etadi hamda faqat
staging belgisi — `history_uzzehn_staging` jadvali — bor bazada ishlaydi.
ORM modeli (`bot/database.py`) va `init_db` ga ustun QO'SHILMAGAN: aks holda
production'da `init_db` uni zaxirasiz avtomatik qo'shib yuborardi.

Nima qo'shiladi (hech narsa o'chirilmaydi, o'zgartirilmaydi):
    question_assets  — yangi jadval
    tests.has_visual        INTEGER NOT NULL DEFAULT 0
    tests.primary_asset_id  INTEGER NULL

`tests.image_path` ga TEGILMAYDI: u «tayyor savol kartasi» (savol+variant rasmda).
Illyustratsiya esa savol matni va variantlardan ALOHIDA ko'rsatiladi.

    python migrations/staging_question_assets.py data/tarix_uzzehn_pilot/staging.db
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
PRODUCTION = (ILDIZ / "data" / "ai_ustoz.db").resolve()
STAGING_BELGISI = "history_uzzehn_staging"

QUESTION_ASSETS = """
CREATE TABLE IF NOT EXISTS question_assets (
    id                       INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id              INTEGER NOT NULL REFERENCES tests(id),
    asset_type               VARCHAR(32) NOT NULL,
    asset_path               VARCHAR(256) NOT NULL,
    source_pdf               VARCHAR(256),
    source_page              INTEGER,
    source_region            TEXT,
    crop_verified            INTEGER NOT NULL DEFAULT 0,
    readability_verified     INTEGER NOT NULL DEFAULT 0,
    source_fidelity_verified INTEGER NOT NULL DEFAULT 0,
    redraw                   INTEGER NOT NULL DEFAULT 0,
    redraw_reason            TEXT,
    created_at               TEXT NOT NULL DEFAULT (datetime('now'))
)"""
TESTS_USTUNLARI = (
    ("has_visual", "INTEGER NOT NULL DEFAULT 0"),
    ("primary_asset_id", "INTEGER NULL REFERENCES question_assets(id)"),
)


class ProductionRadEtildi(RuntimeError):
    pass


def sxema(conn: sqlite3.Connection) -> dict[str, list[str]]:
    return {n: [f"{c[1]} {c[2]}{' NOT NULL' if c[3] else ''}{f' DEFAULT {c[4]}' if c[4] is not None else ''}"
                for c in conn.execute(f'pragma table_info("{n}")')]
            for (n,) in conn.execute("select name from sqlite_master where type='table' "
                                     "and name not like 'sqlite_%' order by name")}


def sxema_farqi(oldin: dict, keyin: dict) -> dict:
    return {
        "added_tables": {t: keyin[t] for t in sorted(set(keyin) - set(oldin))},
        "dropped_tables": sorted(set(oldin) - set(keyin)),
        "added_columns": {t: [c for c in keyin[t] if c not in oldin[t]]
                          for t in sorted(set(oldin) & set(keyin)) if [c for c in keyin[t] if c not in oldin[t]]},
        "removed_or_changed_columns": {t: [c for c in oldin[t] if c not in keyin[t]]
                                       for t in sorted(set(oldin) & set(keyin))
                                       if [c for c in oldin[t] if c not in keyin[t]]},
    }


def _tekshir_staging(yol: Path, conn: sqlite3.Connection) -> None:
    yol = yol.resolve()
    if yol == PRODUCTION or yol.name.startswith("ai_ustoz.db"):
        raise ProductionRadEtildi(f"production baza rad etildi: {yol}")
    belgi = conn.execute("select 1 from sqlite_master where type='table' and name=?", (STAGING_BELGISI,)).fetchone()
    if not belgi:
        raise ProductionRadEtildi(f"{yol}: staging belgisi ({STAGING_BELGISI}) yo'q — qo'llanmaydi")


def qollash(yol: str | Path) -> dict:
    """Idempotent. Qaytaradi: {before, after, diff, row_counts_unchanged}."""
    yol = Path(yol)
    if yol.resolve() == PRODUCTION or yol.name.startswith("ai_ustoz.db"):
        raise ProductionRadEtildi(f"production baza rad etildi: {yol.resolve()}")
    if not yol.exists():
        raise FileNotFoundError(yol)
    conn = sqlite3.connect(yol)
    try:
        _tekshir_staging(yol, conn)
        oldin = sxema(conn)
        qator_oldin = {t: conn.execute(f'select count(*) from "{t}"').fetchone()[0] for t in oldin}
        with conn:
            conn.execute(QUESTION_ASSETS)
            conn.execute("CREATE INDEX IF NOT EXISTS ix_question_assets_question_id ON question_assets(question_id)")
            bor = {c[1] for c in conn.execute("pragma table_info(tests)")}
            for nom, tur in TESTS_USTUNLARI:
                if nom not in bor:
                    conn.execute(f"ALTER TABLE tests ADD COLUMN {nom} {tur}")
        keyin = sxema(conn)
        qator_keyin = {t: conn.execute(f'select count(*) from "{t}"').fetchone()[0] for t in oldin}
        return {"before": oldin, "after": keyin, "diff": sxema_farqi(oldin, keyin),
                "row_counts_unchanged": qator_oldin == qator_keyin}
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    natija = qollash(sys.argv[1])
    print(json.dumps({"diff": natija["diff"], "row_counts_unchanged": natija["row_counts_unchanged"]},
                     ensure_ascii=False, indent=1))
