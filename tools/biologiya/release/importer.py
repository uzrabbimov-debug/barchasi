# -*- coding: utf-8 -*-
"""RELEASE_MANIFEST.csv → LOKAL bot bazasi (release candidate). FAQAT LOKAL.

    python -m tools.biologiya.release.importer                 # dry-run (hech narsa yozilmaydi)
    python -m tools.biologiya.release.importer --apply         # lokal bazaga yozadi
    python -m tools.biologiya.release.importer --apply --db data/rebuild/x.db

Xavfsizlik:
  * baza nomi `ai_ustoz.db` bo'lsa yoki `data/rebuild/` dan tashqarida bo'lsa — RAD;
  * sxema `bot.database.init_db` bilan alohida jarayonda yaratiladi (DATABASE_URL shu faylga);
  * yozishdan oldin zaxira (sqlite backup API — WAL oxirgi tranzaksiyasi ham kiradi);
  * bitta tranzaksiya: xato bo'lsa hammasi rollback;
  * idempotent: savol `tests.source = 'bio:<question_id>'` bo'yicha topiladi;
    ikkinchi --apply UNEXPECTED_INSERT=0 beradi.
  * Fan (subjects.id=7, biology) production'dagi qiymatda — `is_active=0` O'ZGARTIRILMAYDI.
  * Mavzu tuzilmasi TAXONOMY_FINAL.csv dan (kod B04.M03 …): topics=mavzu, subtopics=qismiy,
    method_types=har qismiyga bitta tuzilmaviy yozuv (nomi qismiy nomi; mahorat to'qilmaydi).
"""
from __future__ import annotations

import csv
import json
import os
import sqlite3
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from tools.biologiya.overnight import manba as M

ILDIZ = M.ILDIZ
OUT = M.AUDIT / "bot_release"
DEFAULT_DB = ILDIZ / "data" / "rebuild" / "biologiya_bot_release_candidate.db"
BIO = {"id": 7, "code": "biology", "name_uz_lat": "Biologiya", "name_uz_cyr": "Биология", "icon": "🧬",
       "order": 7, "is_active": 0}
TAG = "bio:"
VIEWS = {
    "bot_ready": "select t.* from tests t where t.source like 'bio:%' and t.is_published = 1",
    "bot_blocked": "select * from bio_release_status where bot_status != 'BOT_READY'",
    "bot_blocked_topic": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_TOPIC'",
    "bot_blocked_answer": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_ANSWER'",
    "bot_blocked_media": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_MEDIA'",
    "bot_blocked_structure": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_STRUCTURE'",
    "bot_blocked_type": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_TYPE'",
    "bot_blocked_expert": "select * from bio_release_status where bot_status = 'BOT_BLOCKED_EXPERT'",
}


def guard(db: Path) -> Path:
    db = db.resolve()
    if db.name == "ai_ustoz.db":
        raise SystemExit("RAD: ai_ustoz.db — production nomli baza. Faqat release candidate bazasi.")
    if (ILDIZ / "data" / "rebuild").resolve() not in db.parents:
        raise SystemExit(f"RAD: baza data/rebuild/ ichida bo'lishi kerak: {db}")
    return db


def create_schema(db: Path) -> None:
    env = dict(os.environ, DATABASE_URL=f"sqlite+aiosqlite:///{db.as_posix()}", BOT_TOKEN="1:lokal")
    code = "import asyncio; from bot.database import init_db; asyncio.run(init_db())"
    r = subprocess.run([sys.executable, "-c", code], cwd=ILDIZ, env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("init_db xato:\n" + r.stderr[-2000:])


def backup(db: Path) -> Path | None:
    if not db.exists():
        return None
    dst = db.with_name(db.stem + ".backup_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".db")
    src = sqlite3.connect(db)
    out = sqlite3.connect(dst)
    with out:
        src.backup(out)
    src.close()
    out.close()
    return dst


def read_csv(name):
    with open(OUT / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def taxonomy():
    with open(M.AUDIT / "TAXONOMY_FINAL.csv", encoding="utf-8-sig") as f:
        return {r["topic_id"]: r for r in csv.DictReader(f)}


def _one(c, sql, args=()):
    r = c.execute(sql, args).fetchone()
    return r[0] if r else None


def run(c: sqlite3.Connection, manifest, statuses, tax) -> Counter:
    n = Counter()
    # ── fan
    row = c.execute("select code, is_active from subjects where id = ?", (BIO["id"],)).fetchone()
    if row is None:
        c.execute('insert into subjects (id, code, name_uz_lat, name_uz_cyr, icon, "order", is_active, created_at) '
                  "values (?,?,?,?,?,?,?,?)", (BIO["id"], BIO["code"], BIO["name_uz_lat"], BIO["name_uz_cyr"],
                                               BIO["icon"], BIO["order"], BIO["is_active"], "2026-09-19 00:00:00"))
        n["SUBJECT_INSERT"] += 1
    elif row[0] != "biology":
        raise SystemExit(f"RAD: subjects.id=7 boshqa fan: {row[0]}")
    # ── mavzu / qismiy / tuzilmaviy method_type
    topic_ids, sub_ids, mt_ids = {}, {}, {}
    need = sorted({(m["topic_code"], m["subtopic_code"]) for m in manifest})
    for tcode in sorted({t for t, _ in need}):
        tid = _one(c, "select id from topics where code = ?", (tcode,))
        tr = tax[tcode]
        sec = tax[tr["parent"]]
        if tid is None:
            cur = c.execute('insert into topics (code, name_uz_lat, name_uz_cyr, description, icon, "order", '
                            "target_goal, subject_id, section_no, section) values (?,?,?,?,?,?,?,?,?,?)",
                            (tcode, tr["topic_name"], tr["topic_name"],
                             f"TAXONOMY_FINAL {tcode} ({tr['source']} p{tr['source_page']})", "🧬",
                             int(tcode[1:3]) * 100 + int(tcode[5:7]), "both", BIO["id"], int(tcode[1:3]),
                             sec["topic_name"]))
            tid = cur.lastrowid
            n["TOPIC_INSERT"] += 1
        else:
            n["TOPIC_UNCHANGED"] += 1
        topic_ids[tcode] = tid
    for tcode, scode in need:
        tid = topic_ids[tcode]
        name = tax[scode]["topic_name"]
        sid = _one(c, "select id from subtopics where topic_id = ? and name = ?", (tid, name))
        if sid is None:
            sid = c.execute('insert into subtopics (topic_id, name, "order", description, created_at) '
                            "values (?,?,?,?,?)", (tid, name, int(scode[-2:]), f"TAXONOMY_FINAL {scode}",
                                                   "2026-09-19 00:00:00")).lastrowid
            n["SUBTOPIC_INSERT"] += 1
        sub_ids[scode] = sid
        mid = _one(c, "select id from method_types where subtopic_id = ? and name = ?", (sid, name))
        if mid is None:
            mid = c.execute('insert into method_types (subtopic_id, topic_id, section_no, name, "order", '
                            "name_locked, is_calculation, needs_image, created_at) values (?,?,?,?,?,?,?,?,?)",
                            (sid, tid, int(tcode[1:3]), name, 0, 1, 0, 0, "2026-09-19 00:00:00")).lastrowid
            n["METHOD_TYPE_INSERT"] += 1
        mt_ids[scode] = mid
    # ── savollar
    for m in manifest:
        tag = TAG + m["question_id"]
        vals = {
            "topic_id": topic_ids[m["topic_code"]], "method_type_id": mt_ids[m["subtopic_code"]],
            "question_text": m["question"], "options": m["options_json"],
            "correct_option_id": m["correct_option_id"],
            "explanation": f"Manba: {m['book']}, {m['page']}-bet. {m['key_evidence']}",
            "answer_kind": m["answer_kind"], "open_answer": m["open_answer"] or None,
            "image_path": m["image_path"] or None, "difficulty": 0.0, "source": tag,
            "is_premium_only": 0, "is_published": 1, "is_ai_generated": 0,
            "review_status": None,
        }
        row = c.execute("select id, topic_id, method_type_id, question_text, options, correct_option_id, "
                        "explanation, answer_kind, open_answer, image_path, difficulty, source, is_premium_only, "
                        "is_published, is_ai_generated, review_status from tests where source = ?",
                        (tag,)).fetchall()
        if len(row) > 1:
            n["ERROR_DUPLICATE_SOURCE_TAG"] += 1
            continue
        if not row:
            cols = list(vals) + ["total_attempts", "correct_attempts", "created_at"]
            c.execute(f"insert into tests ({', '.join(cols)}) values ({', '.join('?' * len(cols))})",
                      list(vals.values()) + [0, 0, "2026-09-19 00:00:00"])
            n["INSERT"] += 1
            continue
        cur = dict(zip(["id"] + list(vals), row[0]))
        diff = {k: v for k, v in vals.items() if cur[k] != v and not (k == "options" and
                                                                       json.loads(cur[k]) == json.loads(v))}
        if diff:
            c.execute(f"update tests set {', '.join(f'{k} = ?' for k in diff)} where id = ?",
                      list(diff.values()) + [cur["id"]])
            n["UPDATE"] += 1
        else:
            n["UNCHANGED"] += 1
    # ── bloklanganlar: tests ga YOZILMAYDI, faqat status jadvali
    c.execute("create table if not exists bio_release_status (question_id text primary key, bot_status text, "
              "primary_blocker text, secondary_flags text, question_type text, book text, page text)")
    old = {r[0]: r[1:] for r in c.execute("select * from bio_release_status")}
    for s in statuses:
        v = (s["bot_status"], s["primary_blocker"], s["secondary_flags"], s["question_type"], s["book"], s["page"])
        if old.get(s["question_id"]) != v:
            c.execute("insert or replace into bio_release_status values (?,?,?,?,?,?,?)", (s["question_id"], *v))
        if s["bot_status"] != "BOT_READY":
            n["SKIPPED_NOT_READY"] += 1
        if s["bot_status"].startswith("BOT_BLOCKED"):
            n["BLOCKED"] += 1
    # ready ro'yxatidan chiqib ketgan eski savol bo'lsa — nashrdan olinadi (o'chirilmaydi)
    keep = {TAG + m["question_id"] for m in manifest}
    for tid, src in c.execute("select id, source from tests where source like 'bio:%' and is_published = 1").fetchall():
        if src not in keep:
            c.execute("update tests set is_published = 0 where id = ?", (tid,))
            n["UNPUBLISHED_NOT_READY"] += 1
    for v, sql in VIEWS.items():
        c.execute(f"drop view if exists {v}")
        c.execute(f"create view {v} as {sql}")
    return n


def checks(c):
    return {"quick_check": c.execute("pragma quick_check").fetchone()[0],
            "integrity_check": c.execute("pragma integrity_check").fetchone()[0],
            "foreign_key_violations": len(c.execute("pragma foreign_key_check").fetchall())}


def main(argv):
    apply = "--apply" in argv
    db = guard(Path(argv[argv.index("--db") + 1]) if "--db" in argv else DEFAULT_DB)
    manifest = read_csv("RELEASE_MANIFEST.csv")
    statuses = read_csv("BOT_STATUS_ALL.csv")
    tax = taxonomy()
    rep = {"mode": "APPLY" if apply else "DRY_RUN", "db": str(db.relative_to(ILDIZ)).replace("\\", "/"),
           "manifest_rows": len(manifest), "status_rows": len(statuses)}
    work = db
    if not apply:
        # dry-run: zaxira nusxada ishlaydi va rollback — asl bazaga tegilmaydi
        work = db.with_name(db.stem + ".dryrun.db")
        if work.exists():
            work.unlink()
        if db.exists():
            s, d = sqlite3.connect(db), sqlite3.connect(work)
            with d:
                s.backup(d)
            s.close()
            d.close()
    existed = work.exists()
    if not existed:
        create_schema(work)
    rep["schema_created"] = not existed
    if apply:
        b = backup(db) if existed else None
        rep["backup"] = str(b.relative_to(ILDIZ)).replace("\\", "/") if b else ""
    c = sqlite3.connect(work)
    c.execute("pragma foreign_keys = on")
    before = c.execute("select count(*) from tests where source like 'bio:%'").fetchone()[0]
    try:
        c.execute("begin")
        n = run(c, manifest, statuses, tax)
        if n["ERROR_DUPLICATE_SOURCE_TAG"]:
            raise RuntimeError("dublikat source tegi")
        if apply:
            c.execute("commit")
        else:
            c.execute("rollback")
    except Exception as e:  # noqa: BLE001
        c.execute("rollback")
        n = Counter({"ERROR": 1})
        rep["error"] = repr(e)
    rep.update({"INSERT": n["INSERT"], "UPDATE": n["UPDATE"], "UNCHANGED": n["UNCHANGED"],
                "SKIPPED": n["SKIPPED_NOT_READY"], "BLOCKED": n["BLOCKED"], "ERROR": n["ERROR"],
                "UNPUBLISHED_NOT_READY": n["UNPUBLISHED_NOT_READY"],
                "taxonomy": {k: n[k] for k in ("SUBJECT_INSERT", "TOPIC_INSERT", "TOPIC_UNCHANGED",
                                               "SUBTOPIC_INSERT", "METHOD_TYPE_INSERT")},
                "bio_tests_before": before,
                "UNEXPECTED_INSERT": n["INSERT"] if before >= len(manifest) else 0})
    rep["pragma"] = checks(c)
    if apply:
        rep["after"] = {
            "bio_tests": c.execute("select count(*) from tests where source like 'bio:%'").fetchone()[0],
            "bot_ready_view": c.execute("select count(*) from bot_ready").fetchone()[0],
            "by_kind": dict(c.execute("select answer_kind, count(*) from tests where source like 'bio:%' "
                                      "group by 1 order by 1").fetchall()),
            "biology_is_active": c.execute("select is_active from subjects where id = 7").fetchone()[0],
            "blocked_views": {v: c.execute(f"select count(*) from {v}").fetchone()[0]
                              for v in VIEWS if v != "bot_ready"},
        }
    c.close()
    if not apply and work.exists():
        for suf in ("", "-wal", "-shm"):
            p = Path(str(work) + suf)
            if p.exists():
                p.unlink()
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if "--no-report" not in argv:
        if not apply:
            (OUT / "IMPORT_DRY_RUN.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n",
                                                     encoding="utf-8")
        else:
            f = OUT / "LOCAL_APPLY.json"
            runs = json.loads(f.read_text(encoding="utf-8")).get("runs", []) if f.exists() and before else []
            runs.append(rep)
            f.write_text(json.dumps({"runs": runs}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 1 if rep.get("ERROR") else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
