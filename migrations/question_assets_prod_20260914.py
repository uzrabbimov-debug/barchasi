# -*- coding: utf-8 -*-
"""Media sxemasi — PRODUCTION uchun additive migratsiya (dry-run + checkpoint).

Nima qo'shiladi (faqat CREATE TABLE / ADD COLUMN / CREATE INDEX):
    question_assets                    — yangi jadval
    tests.has_visual        INTEGER NOT NULL DEFAULT 0
    tests.primary_asset_id  INTEGER NULL
    ix_question_assets_question_id     — indeks
DROP / DELETE / TRUNCATE / RECREATE yo'q. `tests.image_path` ga tegilmaydi.
ORM modeli o'zgarmaydi — eski kod yangi ustunlarni ko'rmaydi va ishlayveradi.

    # 1) dry-run: production'ning NUSXASIDA hamma tekshiruv (production faqat o'qiladi)
    python migrations/question_assets_prod_20260914.py dry-run data/ai_ustoz.db

    # 2) production — FAQAT alohida checkpoint MA'QULidan keyin:
    python migrations/question_assets_prod_20260914.py apply data/ai_ustoz.db --tasdiq CHECKPOINT_MEDIA_20260914

Dry-run bosqichlari:
    backup          sqlite backup() (WAL ichidagi tranzaksiyalar ham) + integrity_check
    rollback_test   BEGIN → DDL → ROLLBACK → sxema aynan oldingidek
    migration       DDL commit → diff faqat qo'shimcha, qator sonlari o'zgarmagan
    idempotency     ikkinchi yurish — diff bo'sh
    old_code        joriy ORM (yangi ustunlarsiz) bilan SELECT va INSERT (tranzaksiya ichida, rollback)
    restore_test    zaxiradan tiklangan nusxa zaxira bilan bayt-bayt bir xil
Eski savollar ko'rinishi (bot/Mini App) alohida: `tools/qbank/tarix_uzzehn_eski_regression.py`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from migrations.staging_question_assets import QUESTION_ASSETS, TESTS_USTUNLARI, sxema, sxema_farqi  # noqa: E402

TASDIQ = "CHECKPOINT_MEDIA_20260914"
TAQIQ = ("DROP", "DELETE", "TRUNCATE", "RECREATE", "REPLACE", "UPDATE")


def _xesh(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def ddl(conn: sqlite3.Connection) -> list[str]:
    """Bajariladigan buyruqlar (idempotent: bor narsa qayta qo'shilmaydi)."""
    buyruqlar = [QUESTION_ASSETS.strip(),
                 "CREATE INDEX IF NOT EXISTS ix_question_assets_question_id ON question_assets(question_id)"]
    bor = {c[1] for c in conn.execute("pragma table_info(tests)")}
    buyruqlar += [f"ALTER TABLE tests ADD COLUMN {nom} {tur}" for nom, tur in TESTS_USTUNLARI if nom not in bor]
    for b in buyruqlar:
        bosh = b.split()[0].upper()
        assert bosh in ("CREATE", "ALTER") and not any(f" {t} " in f" {b.upper()} " for t in TAQIQ if t != "REPLACE"), b
    return buyruqlar


def _qatorlar(conn) -> dict:
    return {t: conn.execute(f'select count(*) from "{t}"').fetchone()[0] for t in sxema(conn)}


def _backup(manba: Path, nishon: Path) -> None:
    src = sqlite3.connect(f"file:{manba.as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(nishon)
    src.backup(dst)
    dst.close()
    src.close()


def _qollash(conn: sqlite3.Connection) -> list[str]:
    buyruqlar = ddl(conn)
    conn.execute("BEGIN IMMEDIATE")
    try:
        for b in buyruqlar:
            conn.execute(b)
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return buyruqlar


def dry_run(prod: Path) -> dict:
    papka = Path(tempfile.mkdtemp(prefix="uzzehn_media_dryrun_"))
    hisobot: dict = {"production": str(prod), "boshlandi": datetime.now().isoformat(timespec="seconds")}
    prod_xesh_oldin = _xesh(prod)

    zaxira, nusxa = papka / "zaxira.db", papka / "nusxa.db"
    _backup(prod, zaxira)
    _backup(zaxira, nusxa)
    z = sqlite3.connect(zaxira)
    hisobot["backup"] = {"integrity": z.execute("pragma integrity_check").fetchone()[0],
                         "sha256": _xesh(zaxira), "ok": True}
    z.close()
    hisobot["backup"]["ok"] = hisobot["backup"]["integrity"] == "ok"

    conn = sqlite3.connect(nusxa, isolation_level=None)
    oldin, qator_oldin = sxema(conn), _qatorlar(conn)

    # rollback_test
    buyruqlar = ddl(conn)
    conn.execute("BEGIN IMMEDIATE")
    for b in buyruqlar:
        conn.execute(b)
    ichida = sxema(conn)
    conn.execute("ROLLBACK")
    hisobot["rollback_test"] = {"ddl_visible_in_tx": "question_assets" in ichida,
                                "schema_restored": sxema(conn) == oldin, "rows_restored": _qatorlar(conn) == qator_oldin}
    hisobot["rollback_test"]["ok"] = all(hisobot["rollback_test"].values())

    # migration
    bajarildi = _qollash(conn)
    keyin = sxema(conn)
    farq = sxema_farqi(oldin, keyin)
    hisobot["migration"] = {"statements": bajarildi, "diff": farq,
                            "rows_unchanged": {t: n for t, n in qator_oldin.items()} == {t: n for t, n in _qatorlar(conn).items() if t in qator_oldin},
                            "integrity": conn.execute("pragma integrity_check").fetchone()[0]}
    hisobot["migration"]["ok"] = (not farq["dropped_tables"] and not farq["removed_or_changed_columns"]
                                  and hisobot["migration"]["rows_unchanged"] and hisobot["migration"]["integrity"] == "ok"
                                  and conn.execute("select count(*) from tests where has_visual != 0 or primary_asset_id is not null").fetchone()[0] == 0)

    # idempotency
    ikkinchi = _qollash(conn)
    hisobot["idempotency"] = {"statements": ikkinchi[:2] + ikkinchi[2:], "diff_empty": sxema(conn) == keyin}
    hisobot["idempotency"]["ok"] = hisobot["idempotency"]["diff_empty"] and len(ikkinchi) == 2
    conn.close()

    # old_code — joriy ORM (has_visual/primary_asset_id ni bilmaydi)
    hisobot["old_code"] = _eski_kod(nusxa)

    # restore_test
    tiklangan = papka / "tiklangan.db"
    shutil.copyfile(zaxira, tiklangan)
    t = sqlite3.connect(tiklangan)
    hisobot["restore_test"] = {"sha256_equal_backup": _xesh(tiklangan) == hisobot["backup"]["sha256"],
                               "schema_equal_before": sxema(t) == oldin}
    t.close()
    hisobot["restore_test"]["ok"] = all(hisobot["restore_test"].values())

    hisobot["production_untouched"] = _xesh(prod) == prod_xesh_oldin
    hisobot["papka"] = str(papka)
    hisobot["nusxa_migrated"] = str(nusxa)
    hisobot["zaxira"] = str(zaxira)
    hisobot["PASS"] = all(hisobot[k]["ok"] for k in ("backup", "rollback_test", "migration", "idempotency",
                                                       "old_code", "restore_test")) and hisobot["production_untouched"]
    return hisobot


def _eski_kod(yol: Path) -> dict:
    import subprocess
    kod = r"""
import asyncio, json, os, sys
sys.path.insert(0, os.environ["ILDIZ"])
from sqlalchemy import select, func
from bot.database import SessionLocal, Test, Topic, init_db
async def main():
    out = {}
    await init_db()                                    # bot startup yo'li yangi sxemada yiqilmasin
    async with SessionLocal() as s:
        out["select_tests"] = (await s.execute(select(func.count(Test.id)))).scalar()
        t = (await s.execute(select(Test).where(Test.image_path.is_not(None)).limit(1))).scalar_one_or_none()
        out["image_path_row_loaded"] = bool(t and t.image_path)
        topic = (await s.execute(select(Topic).limit(1))).scalar_one()
        yangi = Test(topic_id=topic.id, question_text="compat", options=[{"id": "A", "text": "1"}],
                     correct_option_id="A", explanation="", source="compat", is_published=False)
        s.add(yangi)
        await s.flush()
        from sqlalchemy import text
        out["orm_insert_defaults"] = list((await s.execute(text(
            "select has_visual, primary_asset_id from tests where id=:i"), {"i": yangi.id})).one())
        await s.rollback()
    print(json.dumps(out))
asyncio.run(main())
"""
    import os
    env = dict(os.environ, DATABASE_URL=f"sqlite+aiosqlite:///{yol.as_posix()}", ILDIZ=str(ILDIZ), BOT_TOKEN="1:sinov")
    r = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, env=env, cwd=ILDIZ, timeout=300)
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"ok": False, "stderr": r.stderr[-2000:]}
    out["ok"] = out["select_tests"] > 0 and out["orm_insert_defaults"] == [0, None]
    return out


def apply(prod: Path, tasdiq: str | None) -> dict:
    if tasdiq != TASDIQ:
        raise SystemExit(f"Production migratsiya checkpoint tasdig'isiz bajarilmaydi (--tasdiq {TASDIQ}).")
    dr = dry_run(prod)
    if not dr["PASS"]:
        raise SystemExit("Dry-run PASS emas — production'ga qo'llanmaydi:\n" + json.dumps(dr, ensure_ascii=False, indent=1))
    zaxira = prod.with_name(f"{prod.name}.bak_media_{datetime.now():%Y%m%d_%H%M%S}")
    _backup(prod, zaxira)
    conn = sqlite3.connect(prod, isolation_level=None)
    oldin = sxema(conn)
    bajarildi = _qollash(conn)
    farq = sxema_farqi(oldin, sxema(conn))
    conn.close()
    return {"backup": str(zaxira), "statements": bajarildi, "diff": farq}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rejim", choices=["dry-run", "apply"])
    ap.add_argument("baza")
    ap.add_argument("--tasdiq")
    ap.add_argument("--json")
    a = ap.parse_args()
    natija = dry_run(Path(a.baza)) if a.rejim == "dry-run" else apply(Path(a.baza), a.tasdiq)
    matn = json.dumps(natija, ensure_ascii=False, indent=1)
    if a.json:
        Path(a.json).write_text(matn, encoding="utf-8")
    print(matn)
