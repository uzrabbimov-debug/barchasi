# -*- coding: utf-8 -*-
"""UZZEHN tarix — G08 B1 production infra: snapshot, media tekshiruvi, taksonomiya, draft import, post-QA.

Hech qayerda DROP / DELETE / TRUNCATE / RECREATE yo'q. Yozuvlar:
    Phase A  media DDL — `question_assets_prod_20260914.py apply` (bu fayl faqat tekshiradi: `verify-a`)
    Phase B  `topics`: tarix `order`+1 siljitish (faqat display tartibi), 2 ta INSERT, 458 nomi
    Phase C  `tests` + `question_assets` + `history_uzzehn_drafts` — faqat INSERT, is_published=0

    python migrations/tarix_uzzehn_g08b1_infra_20260914.py snapshot  DB --out DIR
    python migrations/tarix_uzzehn_g08b1_infra_20260914.py verify-a  DB --snap DIR
    python migrations/tarix_uzzehn_g08b1_infra_20260914.py taxonomy  DB --snap DIR [--dry | --tasdiq CHECKPOINT_TAXONOMY_20260914]
    python migrations/tarix_uzzehn_g08b1_infra_20260914.py import    DB --snap DIR --payload JSON [--dry | --tasdiq CHECKPOINT_DRAFT_IMPORT_20260914]
    python migrations/tarix_uzzehn_g08b1_infra_20260914.py postqa    DB --snap DIR --payload JSON

ORDER IDENTITY GATE (server kodi auditi, 14.09.2026): `topics.order` jonli kodda faqat saralash va
nisbiy qo'shnilik (`order > x` limit 1) uchun; callback/FSM/JSON/boshqa jadvalda saqlanmaydi.
Tartib raqamiga bog'langan migratsiyalar (`tarix_har_mavzu_20_yukla` ≤49, `tarix_varaqni_nazariyaga_qoy`
≤51) siljish chegarasidan (107, 225) past — ta'sirlanmaydi. Tafsilot: CHECKPOINT hisobotida.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
TARIX = 5
TASDIQ_B = "CHECKPOINT_TAXONOMY_20260914"
TASDIQ_C = "CHECKPOINT_DRAFT_IMPORT_20260914"

TUGUNLAR = [
    {"excel": "8-005", "code": "trd_8_004a", "after_code": "trd_8_004", "before_code": "trd_8_005", "section_no": 81,
     "name": "Jaloliddin Manguberdi Xorazmshohlar davlatini tiklash yo‘lida"},
    {"excel": "10-1a", "code": "trd_10_001a", "after_code": "trd_10_001", "before_code": "trd_10_002", "section_no": 101,
     "name": "Rossiya imperiyasi bosqini arafasida Buxoro amirligi, Qo‘qon va Xiva xonliklaridagi "
             "ijtimoiy-siyosiy va iqtisodiy ahvol"},
]
# 81/101-bo'limlarda name_uz_cyr = name_uz_lat (25/25, 33/33) — kirill manbasi yo'q, konvensiya saqlanadi.
RENAME = {"id": 458, "code": "trd_8_017", "old": "Temuriylar davrida Movarounnahr va",
          "new": "Temuriylar davrida Movarounnahr va Xuroson",
          "source": "08-sinf_Ozbekiston_tarixi_PREMIUM_QOLLANMA.pdf: mundarija (2-bet) va 135-bet sarlavhasi"}
TEST_MAZMUN = ("id", "topic_id", "question_text", "options", "correct_option_id", "explanation", "difficulty",
               "source", "is_premium_only", "is_published", "answer_kind", "open_answer", "image_path")
TOPIC_ID = ("id", "code", "subject_id", "section_no", "section", "icon", "target_goal", "description")
DRAFTS = """CREATE TABLE IF NOT EXISTS history_uzzehn_drafts (
    item_id          TEXT PRIMARY KEY,
    batch_id         TEXT NOT NULL,
    test_id          INTEGER REFERENCES tests(id),
    asset_id         INTEGER REFERENCES question_assets(id),
    status           TEXT NOT NULL,
    workflow         TEXT NOT NULL,
    review_flags     TEXT,
    expert_approved  INTEGER NOT NULL DEFAULT 0,
    expert_decision  TEXT CHECK (expert_decision IN ('APPROVE','REJECT','EDIT_REQUIRED')),
    expert_note      TEXT,
    expert_by        INTEGER,
    expert_at        TEXT,
    question_type    TEXT,
    question_skill   TEXT,
    difficulty       TEXT,
    visual_class     TEXT,
    dedup_status     TEXT,
    dedup_recheck    TEXT,
    mapping_status   TEXT,
    excel_topic      TEXT,
    source_document  TEXT,
    source_page      INTEGER,
    source_excerpt   TEXT,
    source_fact_id   TEXT,
    payload          TEXT NOT NULL,
    created_at       TEXT NOT NULL
)"""


# ------------------------------------------------------------------ yordamchilar

def ulan(db: str) -> sqlite3.Connection:
    c = sqlite3.connect(db, isolation_level=None, timeout=60)
    c.execute("pragma busy_timeout=60000")
    return c


def fayl_xesh(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for bo in iter(lambda: f.read(1 << 20), b""):
            h.update(bo)
    return h.hexdigest()


def qatorlar(c) -> dict:
    return {n: c.execute(f'select count(*) from "{n}"').fetchone()[0]
            for (n,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")}


def sxema(c) -> list:
    return sorted([list(r) for r in c.execute("select type, name, tbl_name, coalesce(sql,'') from sqlite_master "
                                               "where name not like 'sqlite_%'")])


def jadval_xesh(c, sql: str, p=()) -> str:
    h = hashlib.sha256()
    for r in c.execute(sql, p):
        h.update(json.dumps(r, ensure_ascii=False, default=str).encode())
    return h.hexdigest()


def topic_id_jadvallar(c) -> list[str]:
    out = []
    for (n,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
        if n != "topics" and any(col[1] == "topic_id" for col in c.execute(f'pragma table_info("{n}")')):
            out.append(n)
    return sorted(out)


def izlar(c, maks: dict | None = None) -> dict:
    """Mavjud ma'lumot barmoq izi. `maks` — snapshot paytidagi max id (keyin qo'shilgan qatorlar hisobga kirmaydi)."""
    if maks is None:
        maks = {t: c.execute(f'select coalesce(max(rowid),0) from "{t}"').fetchone()[0]
                for t in ("tests", "test_attempts", "topics", "user_topic_progress", "user_subject_subscriptions")}
    tarix_test = "select id from tests where topic_id in (select id from topics where subject_id=5)"
    return {
        "maks": maks,
        "tests_content_old": jadval_xesh(c, f"select {','.join(TEST_MAZMUN)} from tests where id<=? order by id",
                                         (maks["tests"],)),
        "tests_published_old": c.execute("select count(*) from tests where id<=? and is_published=1",
                                         (maks["tests"],)).fetchone()[0],
        "history_tests_old": c.execute(f"select count(*) from tests where id<=? and id in ({tarix_test})",
                                       (maks["tests"],)).fetchone()[0],
        "history_results_old": jadval_xesh(c, f"select * from test_attempts where rowid<=? and test_id in ({tarix_test}) "
                                              "order by rowid", (maks["test_attempts"],)),
        "progress": jadval_xesh(c, "select * from user_topic_progress order by rowid"),
        "progress_count": c.execute("select count(*) from user_topic_progress").fetchone()[0],
        "subscriptions": jadval_xesh(c, "select * from user_subject_subscriptions order by rowid"),
        "topics_identity": jadval_xesh(c, f"select {','.join(TOPIC_ID)} from topics where id<=? order by id",
                                       (maks["topics"],)),
        "topics_names": jadval_xesh(c, "select id, name_uz_lat, name_uz_cyr from topics where id<=? and id!=? order by id",
                                    (maks["topics"], RENAME["id"])),
        "topics_order_other_subjects": jadval_xesh(c, 'select id, "order" from topics where subject_id!=5 order by id'),
        "history_topic_sequence": [r[0] for r in c.execute(
            'select id from topics where subject_id=5 and id<=? order by "order", id', (maks["topics"],))],
    }


def _yoz(yol: Path, d) -> None:
    yol.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


def _oqi(yol: Path):
    return json.loads(yol.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ snapshot

def snapshot(db: str, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    zaxira = out / "ai_ustoz.db"
    if zaxira.exists():
        raise SystemExit(f"{zaxira} allaqachon bor — ustiga yozilmaydi")
    src = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=60)
    dst = sqlite3.connect(zaxira)
    src.backup(dst)
    dst.close()
    src.close()
    z = sqlite3.connect(f"file:{zaxira}?mode=ro", uri=True)
    d = {"db": db, "at": datetime.now().isoformat(timespec="seconds"), "backup": str(zaxira),
         "backup_sha256": fayl_xesh(zaxira), "backup_integrity": z.execute("pragma integrity_check").fetchone()[0],
         "rows": qatorlar(z), "schema": sxema(z), "izlar": izlar(z)}
    (out / "schema.sql").write_text("\n;\n".join(r[3] for r in d["schema"] if r[3]), encoding="utf-8")
    z.close()
    # Jonli bazadagi qator sonlari zaxira bilan bir xilmi (zaxira buzilmagan va to'liq).
    jonli = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=60)
    d["live_rows_equal_backup"] = {t: n for t, n in qatorlar(jonli).items() if d["rows"].get(t) != n}
    jonli.close()
    d["PASS"] = d["backup_integrity"] == "ok"
    _yoz(out / "snapshot.json", d)
    return {k: v for k, v in d.items() if k not in ("schema", "izlar")}


def _kamaygan(oldin: dict, keyin: dict) -> dict:
    return {t: [n, keyin.get(t)] for t, n in oldin.items() if keyin.get(t) is None or keyin[t] < n}


# ------------------------------------------------------------------ Phase A tekshiruvi

def verify_a(db: str, snap: Path) -> dict:
    s = _oqi(snap / "snapshot.json")
    c = ulan(db)
    oldin = {r[1]: r for r in map(tuple, s["schema"])}
    hozir = {r[1]: r for r in map(tuple, sxema(c))}
    yangi = sorted(set(hozir) - set(oldin))
    yoqolgan = sorted(set(oldin) - set(hozir))
    ozgargan = sorted(n for n in oldin if n in hozir and oldin[n][3] != hozir[n][3])
    tests_cols = [col[1] for col in c.execute("pragma table_info(tests)")]
    iz = izlar(c, s["izlar"]["maks"])
    rows = qatorlar(c)
    d = {
        "integrity": c.execute("pragma integrity_check").fetchone()[0],
        "new_objects": yangi, "dropped_objects": yoqolgan, "changed_objects": ozgargan,
        "tests_new_columns": [x for x in tests_cols if x in ("has_visual", "primary_asset_id")],
        "tests_nonzero_media": c.execute("select count(*) from tests where has_visual!=0 or primary_asset_id is not null")
                                .fetchone()[0] if "has_visual" in tests_cols else None,
        "row_decrease": _kamaygan(s["rows"], rows),
        "old_tests_content_unchanged": iz["tests_content_old"] == s["izlar"]["tests_content_old"],
        "old_published_unchanged": iz["tests_published_old"] == s["izlar"]["tests_published_old"],
        "history_results_unchanged": iz["history_results_old"] == s["izlar"]["history_results_old"],
    }
    d["PASS"] = (d["integrity"] == "ok" and not yoqolgan and ozgargan in ([], ["tests"])
                 and set(yangi) <= {"question_assets", "ix_question_assets_question_id"}
                 and d["tests_new_columns"] == ["has_visual", "primary_asset_id"] and d["tests_nonzero_media"] == 0
                 and not d["row_decrease"] and d["old_tests_content_unchanged"] and d["old_published_unchanged"]
                 and d["history_results_unchanged"])
    c.close()
    return d


# ------------------------------------------------------------------ Phase B

def _tarix_tartib(c) -> list[tuple]:
    return c.execute('select id, code, "order", section_no from topics where subject_id=5 order by "order", id').fetchall()


def _ref_sanoq(c, jadvallar) -> dict:
    return {t: c.execute(f'select topic_id, count(*) from "{t}" group by topic_id order by topic_id').fetchall()
            for t in jadvallar}


def _boshqa_jadval_xesh(c) -> dict:
    return {n: jadval_xesh(c, f'select * from "{n}" order by rowid')
            for (n,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' "
                                  "and name != 'topics'")}


def taxonomy(db: str, snap: Path, tasdiq: str | None, dry: bool) -> dict:
    if not dry and tasdiq != TASDIQ_B:
        raise SystemExit(f"--tasdiq {TASDIQ_B} yoki --dry kerak")
    c = ulan(db)
    bor = [t["code"] for t in TUGUNLAR if c.execute("select 1 from topics where code=?", (t["code"],)).fetchone()]
    r458 = c.execute("select code, name_uz_lat, name_uz_cyr from topics where id=?", (RENAME["id"],)).fetchone()
    if bor or r458[1] == RENAME["new"]:
        return {"ALREADY_APPLIED": {"nodes": bor, "458": r458}, "PASS": len(bor) == 2 and r458[1] == RENAME["new"]}
    if r458[0] != RENAME["code"] or r458[1] != RENAME["old"]:
        raise SystemExit(f"458 kutilgan holatda emas: {r458}")

    # Ta'sirlanadigan qatorlarning alohida zaxirasi
    min_joy = min(c.execute('select "order" from topics where code=?', (t["after_code"],)).fetchone()[0] + 1
                  for t in TUGUNLAR)
    zaxira = {"at": datetime.now().isoformat(timespec="seconds"),
              "affected_order_rows": c.execute('select id, code, "order" from topics where subject_id=5 and "order">=? '
                                               'order by id', (min_joy,)).fetchall(),
              "topic_458": c.execute("select * from topics where id=?", (RENAME["id"],)).fetchone(),
              "restore_sql_note": 'UPDATE topics SET "order"=? WHERE id=? (har qator uchun); yangi tugunlar kod bo\'yicha'}
    if not dry:
        _yoz(snap / "taxonomy_affected_rows_backup.json", zaxira)

    jadvallar = topic_id_jadvallar(c)
    c.execute("BEGIN IMMEDIATE")
    try:
        oldin_topics = {r[0]: r for r in c.execute("select * from topics")}
        oldin_iz = izlar(c)
        oldin_tartib = _tarix_tartib(c)
        oldin_ref = _ref_sanoq(c, jadvallar)
        oldin_boshqa = _boshqa_jadval_xesh(c)
        oldin_fk = c.execute("pragma foreign_key_check").fetchall()
        oldin_dup = c.execute('select count(*) from (select "order" from topics where subject_id=5 and section_no>0 '
                              'group by "order" having count(*)>1)').fetchone()[0]
        siljidi, qoshildi = {}, {}
        for t in TUGUNLAR:
            after = c.execute('select id, "order", icon, target_goal, section_no, section, subject_id from topics '
                              'where code=?', (t["after_code"],)).fetchone()
            assert after and after[4] == t["section_no"] and after[6] == TARIX, (t, after)
            joy = after[1] + 1
            cur = c.execute('update topics set "order"="order"+1 where subject_id=? and "order">=?', (TARIX, joy))
            siljidi[t["excel"]] = cur.rowcount
            cur = c.execute('insert into topics (code, name_uz_lat, name_uz_cyr, description, icon, "order", target_goal, '
                            'subject_id, section_no, section) values (?,?,?,?,?,?,?,?,?,?)',
                            (t["code"], t["name"], t["name"], None, after[2], joy, after[3], TARIX, after[4], after[5]))
            qoshildi[t["excel"]] = {"id": cur.lastrowid, "code": t["code"], "order": joy}
        c.execute("update topics set name_uz_lat=?, name_uz_cyr=? where id=? and code=? and name_uz_lat=?",
                  (RENAME["new"], RENAME["new"], RENAME["id"], RENAME["code"], RENAME["old"]))

        # ---- tekshiruvlar (tranzaksiya ichida)
        keyin_topics = {r[0]: r for r in c.execute("select * from topics")}
        cols = [col[1] for col in c.execute("pragma table_info(topics)")]
        ix = {n: cols.index(n) for n in cols}
        v = {}
        v["topic_count"] = len(keyin_topics) == len(oldin_topics) + 2
        v["stable_ids"] = set(oldin_topics) <= set(keyin_topics)
        v["stable_codes_section_fields"] = all(
            all(oldin_topics[i][ix[k]] == keyin_topics[i][ix[k]] for k in TOPIC_ID) for i in oldin_topics)
        v["names_unchanged_except_458"] = all(
            oldin_topics[i][ix["name_uz_lat"]] == keyin_topics[i][ix["name_uz_lat"]]
            and oldin_topics[i][ix["name_uz_cyr"]] == keyin_topics[i][ix["name_uz_cyr"]]
            for i in oldin_topics if i != RENAME["id"])
        v["topic_458_renamed_lat_cyr"] = (keyin_topics[RENAME["id"]][ix["name_uz_lat"]] == RENAME["new"]
                                          and keyin_topics[RENAME["id"]][ix["name_uz_cyr"]] == RENAME["new"])
        v["other_subjects_order_unchanged"] = all(
            oldin_topics[i][ix["order"]] == keyin_topics[i][ix["order"]]
            for i in oldin_topics if oldin_topics[i][ix["subject_id"]] != TARIX)
        yangi_idlar = {q["id"] for q in qoshildi.values()}
        keyin_tartib = _tarix_tartib(c)
        v["history_relative_order_preserved"] = [r[0] for r in keyin_tartib if r[0] not in yangi_idlar] == \
                                                [r[0] for r in oldin_tartib]
        v["history_orders_unique_section_gt0"] = c.execute(
            'select count(*) from (select "order" from topics where subject_id=5 and section_no>0 group by "order" '
            'having count(*)>1)').fetchone()[0] == oldin_dup == 0
        joylashuv = {}
        for t in TUGUNLAR:
            bolim = [r[1] for r in keyin_tartib if r[3] == t["section_no"]]
            k = bolim.index(t["code"])
            joylashuv[t["excel"]] = [bolim[k - 1], bolim[k], bolim[k + 1]]
        v["nodes_positioned"] = all(joylashuv[t["excel"]] == [t["after_code"], t["code"], t["before_code"]]
                                    for t in TUGUNLAR)
        v["question_video_progress_mapping_unchanged"] = _ref_sanoq(c, jadvallar) == oldin_ref
        v["all_other_tables_unchanged"] = _boshqa_jadval_xesh(c) == oldin_boshqa
        v["fk_integrity"] = c.execute("pragma foreign_key_check").fetchall() == oldin_fk
        v["quick_check"] = c.execute("pragma quick_check").fetchone()[0] == "ok"
        v["menu_ordering"] = v["history_relative_order_preserved"] and v["nodes_positioned"]
        iz = izlar(c, oldin_iz["maks"])
        v["progress_references_unchanged"] = iz["progress"] == oldin_iz["progress"]
        v["topic_id_tables_checked"] = jadvallar
        otdi = all(x for k, x in v.items() if k != "topic_id_tables_checked")
        d = {"dry": dry, "rows_shifted": siljidi, "inserted": qoshildi, "positions": joylashuv, "validate": v,
             "rename_458": {"from": RENAME["old"], "to": RENAME["new"], "source": RENAME["source"]},
             "PASS": otdi}
        if dry or not otdi:
            c.execute("ROLLBACK")
            d["transaction"] = "ROLLBACK"
        else:
            c.execute("COMMIT")
            d["transaction"] = "COMMIT"
    except Exception:
        c.execute("ROLLBACK")
        raise
    c.close()
    if not dry and not d["PASS"]:
        raise SystemExit("Phase B validatsiya PASS emas — ROLLBACK:\n" + json.dumps(d, ensure_ascii=False, indent=1))
    return d


# ------------------------------------------------------------------ Phase C

def _draft_qator(y: dict, test_id, asset_id, hozir: str) -> tuple:
    return (y["item_id"], y["batch_id"], test_id, asset_id, y["status"], y["workflow"], ";".join(y["review_flags"]),
            y["question_type"], y["question_skill"], y["difficulty"], y["visual_class"], y["dedup_status"],
            json.dumps(y.get("dedup_recheck", []), ensure_ascii=False), y["mapping_status"],
            f"{y['grade']}-{y['excel_topic_id']}", y["source_document"], y["source_page"], y["source_excerpt"],
            y["source_fact_id"], json.dumps(y, ensure_ascii=False), hozir)


def import_drafts(db: str, snap: Path, payload_f: Path, tasdiq: str | None, dry: bool) -> dict:
    if not dry and tasdiq != TASDIQ_C:
        raise SystemExit(f"--tasdiq {TASDIQ_C} yoki --dry kerak")
    P = _oqi(payload_f)
    c = ulan(db)
    tests_cols = {col[1] for col in c.execute("pragma table_info(tests)")}
    if not {"has_visual", "primary_asset_id"} <= tests_cols or not c.execute(
            "select 1 from sqlite_master where name='question_assets'").fetchone():
        raise SystemExit("Phase A (media) qo'llanmagan — import yo'q")
    if not all(c.execute("select 1 from topics where code=?", (t["code"],)).fetchone() for t in TUGUNLAR):
        raise SystemExit("Phase B (taksonomiya) qo'llanmagan — import yo'q")

    # Dublikat qayta tekshiruvi server banki eksporti bo'yicha qilingan — bank o'shandan beri o'zgarmaganmi
    bank = c.execute("select count(*), coalesce(max(x.id),0) from tests x join topics t on t.id=x.topic_id "
                     "where t.subject_id=5 and x.source not like 'HUZ\\_%' escape '\\'").fetchone()
    bank_ok = list(bank) == [P["bank_at_recheck"]["count"], P["bank_at_recheck"]["max_id"]]
    muammo = []
    if not bank_ok:
        muammo.append(f"BANK_CHANGED_SINCE_DEDUP_RECHECK:{list(bank)}!={P['bank_at_recheck']}")
    for y in P["items"]:
        if y["import"]:
            t = c.execute("select code, subject_id from topics where id=?", (y["production_topic_id"],)).fetchone()
            if not t or t[0] != y["topic_code"] or t[1] != TARIX:
                muammo.append(f"TOPIC_MISMATCH:{y['item_id']}:{t}")
            if y.get("asset_path"):
                f = ILDIZ / y["asset_path"]
                if not f.exists() or fayl_xesh(f) != y["asset_sha256"]:
                    muammo.append(f"ASSET_MISSING_OR_CHANGED:{y['asset_path']}")
        if y.get("expert_approved") not in (False, 0, None):
            muammo.append(f"EXPERT_APPROVED_SET:{y['item_id']}")
    if muammo:
        raise SystemExit("Import oldi tekshiruvi PASS emas:\n" + "\n".join(muammo))

    hozir = str(datetime.now())
    c.execute("BEGIN IMMEDIATE")
    try:
        oldin_rows = qatorlar(c)
        oldin_iz = izlar(c)
        c.execute(DRAFTS)
        mavjud = {r[0] for r in c.execute("select item_id from history_uzzehn_drafts")}
        keyingi_test = c.execute("select coalesce(max(id),0) from tests").fetchone()[0]
        keyingi_asset = c.execute("select coalesce(max(id),0) from question_assets").fetchone()[0]
        yangi_test, yangi_asset, qatorlar_d = [], [], 0
        for y in P["items"]:
            if y["item_id"] in mavjud:
                continue
            test_id = asset_id = None
            if y["import"]:
                keyingi_test += 1
                test_id = keyingi_test
                tasdiq_uch = bool(y.get("asset_path")) and y["crop_verified"] and y["readability_verified"] \
                    and y["source_fidelity_verified"]
                if y.get("asset_path"):
                    keyingi_asset += 1
                    asset_id = keyingi_asset
                c.execute("""insert into tests (id, topic_id, question_text, options, correct_option_id, explanation,
                                 difficulty, source, is_premium_only, is_published, is_ai_generated, total_attempts,
                                 correct_attempts, created_at, method_type_id, reviewed_at, reviewed_by, answer_kind,
                                 open_answer, review_status, review_reason, image_path, has_visual, primary_asset_id)
                             values (?,?,?,?,?,?,?,?,0,0,0,0,0,?,NULL,NULL,NULL,'mcq',NULL,NULL,NULL,NULL,?,?)""",
                          (test_id, y["production_topic_id"], y["question_text"],
                           json.dumps(y["options"], ensure_ascii=False), y["correct_option_id"], y["explanation"],
                           y["difficulty_value"], y["source_short"], hozir, int(tasdiq_uch), asset_id))
                yangi_test.append(test_id)
                if asset_id:
                    c.execute("""insert into question_assets (id, question_id, asset_type, asset_path, source_pdf,
                                     source_page, source_region, crop_verified, readability_verified,
                                     source_fidelity_verified, redraw, redraw_reason, created_at)
                                 values (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                              (asset_id, test_id, y["asset_type"], y["asset_path"], y["source_pdf"],
                               y["image_source_page"], json.dumps(y["source_region"], ensure_ascii=False),
                               int(y["crop_verified"]), int(y["readability_verified"]),
                               int(y["source_fidelity_verified"]), int(y["redraw"]), y["redraw_reason"], hozir))
                    yangi_asset.append(asset_id)
            c.execute("insert into history_uzzehn_drafts (item_id, batch_id, test_id, asset_id, status, workflow, "
                      "review_flags, question_type, question_skill, difficulty, visual_class, dedup_status, "
                      "dedup_recheck, mapping_status, excel_topic, source_document, source_page, source_excerpt, "
                      "source_fact_id, payload, created_at) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      _draft_qator(y, test_id, asset_id, hozir))
            qatorlar_d += 1

        keyin_rows = qatorlar(c)
        iz = izlar(c, oldin_iz["maks"])
        kutilgan = sum(1 for y in P["items"] if y["import"] and y["item_id"] not in mavjud)
        v = {
            "tests_added": keyin_rows["tests"] - oldin_rows["tests"] == kutilgan == len(yangi_test),
            "assets_added": keyin_rows["question_assets"] - oldin_rows["question_assets"] == len(yangi_asset),
            "drafts_added": keyin_rows["history_uzzehn_drafts"] - oldin_rows.get("history_uzzehn_drafts", 0) == qatorlar_d,
            "other_tables_row_counts_unchanged": all(keyin_rows[t] == n for t, n in oldin_rows.items()
                                                     if t not in ("tests", "question_assets", "history_uzzehn_drafts")),
            "new_published_0": c.execute("select count(*) from tests x join history_uzzehn_drafts d on d.test_id=x.id "
                                         "where x.is_published!=0").fetchone()[0] == 0,
            "new_expert_approved_0": c.execute("select count(*) from history_uzzehn_drafts where expert_approved!=0 "
                                               "or expert_decision is not null").fetchone()[0] == 0,
            "new_review_status_null": c.execute("select count(*) from tests x join history_uzzehn_drafts d on "
                                                "d.test_id=x.id where x.review_status is not null").fetchone()[0] == 0,
            "old_tests_content_unchanged": iz["tests_content_old"] == oldin_iz["tests_content_old"],
            "old_published_unchanged": iz["tests_published_old"] == oldin_iz["tests_published_old"],
            "history_results_unchanged": iz["history_results_old"] == oldin_iz["history_results_old"],
            "progress_unchanged": iz["progress"] == oldin_iz["progress"],
            "subscriptions_unchanged": iz["subscriptions"] == oldin_iz["subscriptions"],
            "asset_links_consistent": c.execute(
                "select count(*) from tests x join history_uzzehn_drafts d on d.test_id=x.id left join question_assets a "
                "on a.id=x.primary_asset_id where (x.primary_asset_id is not null and (a.id is null or a.question_id!=x.id))"
                " or (x.has_visual=1 and x.primary_asset_id is null)").fetchone()[0] == 0,
            "quick_check": c.execute("pragma quick_check").fetchone()[0] == "ok",
        }
        otdi = all(v.values())
        per_batch = dict(c.execute("select batch_id, count(test_id) from history_uzzehn_drafts group by batch_id"))
        d = {"dry": dry, "tests_inserted": len(yangi_test), "assets_inserted": len(yangi_asset),
             "draft_rows": qatorlar_d, "per_batch_tests": per_batch,
             "test_id_range": [min(yangi_test), max(yangi_test)] if yangi_test else None,
             "validate": v, "PASS": otdi}
        if dry or not otdi:
            c.execute("ROLLBACK")
            d["transaction"] = "ROLLBACK"
        else:
            c.execute("COMMIT")
            d["transaction"] = "COMMIT"
    except Exception:
        c.execute("ROLLBACK")
        raise
    c.close()
    if not dry and not d["PASS"]:
        raise SystemExit("Phase C validatsiya PASS emas — ROLLBACK:\n" + json.dumps(d, ensure_ascii=False, indent=1))
    return d


# ------------------------------------------------------------------ post-QA

def postqa(db: str, snap: Path, payload_f: Path) -> dict:
    s = _oqi(snap / "snapshot.json")
    P = _oqi(payload_f)
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=60)
    iz = izlar(c, s["izlar"]["maks"])
    rows = qatorlar(c)
    yangi = "select test_id from history_uzzehn_drafts where test_id is not null"
    d = {
        "integrity": c.execute("pragma integrity_check").fetchone()[0],
        "row_decrease": _kamaygan(s["rows"], rows),
        "rows_added": {t: rows[t] - s["rows"].get(t, 0) for t in rows if rows[t] != s["rows"].get(t, 0)},
        "draft_by_batch": dict(c.execute("select batch_id, count(test_id) from history_uzzehn_drafts group by batch_id")),
        "draft_imported": c.execute(f"select count(*) from tests where id in ({yangi})").fetchone()[0],
        "draft_expected": sum(1 for y in P["items"] if y["import"]),
        "not_imported_queue": c.execute("select item_id, workflow, review_flags from history_uzzehn_drafts "
                                        "where test_id is null").fetchall(),
        "new_published": c.execute(f"select count(*) from tests where id in ({yangi}) and is_published!=0").fetchone()[0],
        "new_expert_approved": c.execute("select count(*) from history_uzzehn_drafts where expert_approved!=0").fetchone()[0],
        # O'quvchi yo'llari faqat is_published=1 savolni tanlaydi (server auditi) — yangi savol hech bir ro'yxatga tushmaydi.
        "student_visibility_new": c.execute(f"select count(*) from tests where id in ({yangi}) and is_published=1")
                                   .fetchone()[0],
        "new_topics": c.execute('select id, code, "order", section_no, name_uz_lat from topics where code in (?,?)',
                                (TUGUNLAR[0]["code"], TUGUNLAR[1]["code"])).fetchall(),
        "new_topics_published_tests": c.execute("select count(*) from tests x join topics t on t.id=x.topic_id where "
                                                "t.code in (?,?) and x.is_published=1",
                                                (TUGUNLAR[0]["code"], TUGUNLAR[1]["code"])).fetchone()[0],
        "topic_458": c.execute("select id, code, name_uz_lat, name_uz_cyr from topics where id=458").fetchone(),
        "old_history_questions": c.execute("select count(*) from tests x join topics t on t.id=x.topic_id where "
                                           f"t.subject_id=5 and x.id not in ({yangi})").fetchone()[0],
        "old_history_published": c.execute("select count(*) from tests x join topics t on t.id=x.topic_id where "
                                           f"t.subject_id=5 and x.is_published=1 and x.id not in ({yangi})").fetchone()[0],
        "old_tests_content_unchanged": iz["tests_content_old"] == s["izlar"]["tests_content_old"],
        "old_published_unchanged": iz["tests_published_old"] == s["izlar"]["tests_published_old"],
        "history_results_unchanged": iz["history_results_old"] == s["izlar"]["history_results_old"],
        "progress_unchanged": iz["progress"] == s["izlar"]["progress"],
        "progress_count": [s["izlar"]["progress_count"], iz["progress_count"]],
        "subscriptions_unchanged": iz["subscriptions"] == s["izlar"]["subscriptions"],
        "topics_identity_unchanged": iz["topics_identity"] == s["izlar"]["topics_identity"],
        "topic_names_unchanged_except_458": iz["topics_names"] == s["izlar"]["topics_names"],
        "other_subjects_order_unchanged": iz["topics_order_other_subjects"] == s["izlar"]["topics_order_other_subjects"],
        "history_relative_order_preserved": [i for i in iz["history_topic_sequence"]] == s["izlar"]["history_topic_sequence"],
        "progress_refs_to_new": c.execute(f"select count(*) from user_topic_progress where topic_id in "
                                          "(select id from topics where code in (?,?))",
                                          (TUGUNLAR[0]["code"], TUGUNLAR[1]["code"])).fetchone()[0],
        "attempts_on_new_tests": c.execute(f"select count(*) from test_attempts where test_id in ({yangi})").fetchone()[0],
        "assets_files_present": all((ILDIZ / p).exists() for (p,) in c.execute(
            "select a.asset_path from question_assets a join history_uzzehn_drafts d on d.asset_id=a.id")),
        "data_deleted": sum(n - (rows.get(t) or 0) for t, n in s["rows"].items() if (rows.get(t) or 0) < n),
    }
    c.close()
    d["PASS"] = (d["integrity"] == "ok" and not d["row_decrease"] and d["data_deleted"] == 0
                 and d["draft_imported"] == d["draft_expected"] and d["new_published"] == 0
                 and d["new_expert_approved"] == 0 and d["student_visibility_new"] == 0
                 and d["old_tests_content_unchanged"] and d["old_published_unchanged"] and d["history_results_unchanged"]
                 and d["topics_identity_unchanged"] and d["topic_names_unchanged_except_458"]
                 and d["other_subjects_order_unchanged"] and d["history_relative_order_preserved"]
                 and d["attempts_on_new_tests"] == 0 and d["assets_files_present"])
    return d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rejim", choices=["snapshot", "verify-a", "taxonomy", "import", "postqa"])
    ap.add_argument("db")
    ap.add_argument("--out")
    ap.add_argument("--snap")
    ap.add_argument("--payload")
    ap.add_argument("--tasdiq")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.rejim == "snapshot":
        r = snapshot(a.db, Path(a.out))
    elif a.rejim == "verify-a":
        r = verify_a(a.db, Path(a.snap))
    elif a.rejim == "taxonomy":
        r = taxonomy(a.db, Path(a.snap), a.tasdiq, a.dry)
    elif a.rejim == "import":
        r = import_drafts(a.db, Path(a.snap), Path(a.payload), a.tasdiq, a.dry)
    else:
        r = postqa(a.db, Path(a.snap), Path(a.payload))
    matn = json.dumps(r, ensure_ascii=False, indent=1, default=str)
    if a.json:
        Path(a.json).write_text(matn, encoding="utf-8")
    print(matn)
    if isinstance(r, dict) and r.get("PASS") is False:
        sys.exit(2)
