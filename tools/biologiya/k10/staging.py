# -*- coding: utf-8 -*-
"""data/staging/biology_10000.db — lokal staging (production EMAS).

Tranzaksion (bitta BEGIN…COMMIT, xato → ROLLBACK), idempotent (id + content_hash upsert),
deterministik (tartiblangan kirish), subject-isolated (faqat bio_* id, subject_code='biology').
AI manba va provenance'siz yozuv RAD. student_visible / expert_approved CHECK(=0).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime
from pathlib import Path

TAQIQ = {"ai_ustoz.db"}
SCHEMA = """
create table if not exists sources (source_id text primary key, path text not null, sha256 text not null,
  level text not null, handler text, status text, pages_processed integer, instances integer);
create table if not exists taxonomy (node_id text primary key, level text, parent text, name text, source text, source_page text);
create table if not exists questions (
  question_id text primary key, subject_code text not null check (subject_code='biology'),
  source_id text not null, source_path text not null, source_hash text not null, source_page text not null,
  question_type text not null, question_text_original text not null, topic_id text, subtopic_id text,
  mapping_status text not null, key_status text not null, tier text not null, verification_status text not null,
  image_required integer not null default 0, difficulty_level_5 text not null default 'UNKNOWN',
  student_visible integer not null default 0 check (student_visible = 0),
  expert_approved integer not null default 0 check (expert_approved = 0),
  content_hash text not null, last_run text);
create table if not exists options (question_id text not null, letter text not null, text text not null,
  side text not null default 'L', primary key (question_id, side, letter));
create table if not exists answers (question_id text primary key, source_key text, key_status text not null,
  key_evidence text, ai_computed_check text);
create table if not exists question_sources (question_id text not null, instance_id text not null,
  source_path text not null, source_page text, primary key (question_id, instance_id));
create table if not exists images (image_id text primary key, kind text, source_id text, page text, path text,
  sha256 text, caption text, status text);
create table if not exists question_images (question_id text not null, image_path text not null, status text,
  primary key (question_id, image_path));
create table if not exists theory (theory_id text primary key, subtopic_id text, source_path text, page_list text,
  content_status text, student_visible integer not null default 0 check (student_visible=0));
create table if not exists difficulty_evidence (question_id text primary key, evidence text, level text not null default 'UNKNOWN');
create table if not exists expert_queue (question_id text primary key, tier text, blockers text, decision text);
create table if not exists unresolved (ref text primary key, kind text, reason text);
create table if not exists duplicates (instance_id text primary key, question_id text not null);
create table if not exists import_runs (id integer primary key autoincrement, at text, questions_inserted integer,
  questions_updated integer, questions_unchanged integer, rejected integer, detail text);
"""


class StagingRad(Exception):
    pass


def reject_reason(u: dict) -> str | None:
    if not u["question_id"].startswith("BIO-Q-"):
        return "subject isolation"
    if not u["source_path"].startswith("fanlar/biologiya/"):
        return "manba fanlar/biologiya dan emas"
    if "/03_test_baza/" in u["source_path"] or "/06_nazariya/" in u["source_path"]:
        return "AI manba"
    if not u["source_hash"] or str(u["source_page"]) == "":
        return "provenance yo'q"
    if str(u.get("student_visible", 0)) != "0" or str(u.get("expert_approved", 0)) != "0":
        return "visible/approved 0 bo'lishi shart"
    return None


def import_all(db: Path, uniq: list[dict], inst: list[dict], img_rows: list[dict], results: dict) -> dict:
    if db.name in TAQIQ:
        raise StagingRad("production nomli baza taqiqlangan")
    db.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(db), isolation_level=None)
    c.executescript(SCHEMA)
    cols = [r[1] for r in c.execute("pragma table_info(questions)")]
    if "last_run" not in cols:
        c.execute("alter table questions add column last_run text")
    run_id = hashlib.sha256("|".join(sorted(u["question_id"] + u["content_hash"] for u in uniq)).encode()).hexdigest()[:16]
    stat = {"questions_inserted": 0, "questions_updated": 0, "questions_unchanged": 0, "rejected": 0}
    try:
        c.execute("begin")
        from tools.biologiya.k10.build import rcsv
        for t in rcsv("TAXONOMY_FINAL.csv"):
            c.execute("insert or replace into taxonomy values (?,?,?,?,?,?)",
                      (t["topic_id"], t["level"], t["parent"], t["topic_name"], t["source"], t["source_page"]))
        for sid, r in sorted(results.items()):
            c.execute("insert or replace into sources values (?,?,?,?,?,?,?,?)",
                      (sid, r["path"], "", "", r.get("handler"), r.get("status"), r.get("pages_processed", 0),
                       len(r.get("instances", []))))
        for u in sorted(uniq, key=lambda x: x["question_id"]):
            why = reject_reason(u)
            if why:
                stat["rejected"] += 1
                continue
            h = hashlib.sha256(json.dumps([u[k] for k in ("content_hash", "topic_id", "subtopic_id", "mapping_status",
                                                            "key_status", "tier", "image_path")],
                                          ensure_ascii=False).encode()).hexdigest()
            old = c.execute("select content_hash from questions where question_id=?", (u["question_id"],)).fetchone()
            vals = ("biology", u["source_id"], u["source_path"], u["source_hash"], str(u["source_page"]),
                    u["question_type"], u["question_text_original"], u["topic_id"], u["subtopic_id"],
                    u["mapping_status"], u["key_status"], u["tier"], u["verification_status"],
                    int(u["image_required"]), "UNKNOWN", h)
            if old is None:
                c.execute("insert into questions (subject_code, source_id, source_path, source_hash, source_page, "
                          "question_type, question_text_original, topic_id, subtopic_id, mapping_status, key_status, "
                          "tier, verification_status, image_required, difficulty_level_5, content_hash, question_id) "
                          "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", vals + (u["question_id"],))
                stat["questions_inserted"] += 1
            elif old[0] != h:
                c.execute("update questions set subject_code=?, source_id=?, source_path=?, source_hash=?, "
                          "source_page=?, question_type=?, question_text_original=?, topic_id=?, subtopic_id=?, "
                          "mapping_status=?, key_status=?, tier=?, verification_status=?, image_required=?, "
                          "difficulty_level_5=?, content_hash=? where question_id=?", vals + (u["question_id"],))
                stat["questions_updated"] += 1
            else:
                stat["questions_unchanged"] += 1
            c.execute("update questions set last_run=? where question_id=?", (run_id, u["question_id"]))
            for side, col in (("L", "options_json"), ("R", "right_json")):
                if u.get(col):
                    for letter, text in json.loads(u[col]).items():
                        c.execute("insert or replace into options values (?,?,?,?)", (u["question_id"], letter, text, side))
            c.execute("insert or replace into answers values (?,?,?,?,?)",
                      (u["question_id"], u["source_correct_key"] or None, u["key_status"], u["key_evidence"], None))
            for iid in u["member_instance_ids"].split():
                c.execute("insert or replace into question_sources values (?,?,?,?)",
                          (u["question_id"], iid, u["source_path"], str(u["source_page"])))
                c.execute("insert or replace into duplicates values (?,?)", (iid, u["question_id"]))
            if u["image_path"]:
                c.execute("insert or replace into question_images values (?,?,?)",
                          (u["question_id"], u["image_path"], u["image_status"]))
            c.execute("insert or replace into difficulty_evidence values (?,?,?)",
                      (u["question_id"], "manbada L1–L5 yo'q", "UNKNOWN"))
            c.execute("insert or replace into expert_queue values (?,?,?,?)",
                      (u["question_id"], u["tier"], u["activation_blockers"], None))
            if u["tier"] == "TIER_D":
                c.execute("insert or replace into unresolved values (?,?,?)",
                          (u["question_id"], "SOURCE_RIGHTS_UNRESOLVED", u["source_path"]))
        for r in sorted(img_rows, key=lambda x: str(x.get("image_id"))):
            if r.get("image_id") and r.get("path"):
                c.execute("insert or replace into images values (?,?,?,?,?,?,?,?)",
                          (r["image_id"], r.get("kind"), r.get("source_id"), str(r.get("page", "")), r["path"],
                           r.get("sha256", ""), r.get("caption", ""), r.get("status")))
        for t in rcsv("THEORY_FINAL.csv"):
            if t["content_status"] != "MISSING_THEORY":
                c.execute("insert or replace into theory (theory_id, subtopic_id, source_path, page_list, content_status) "
                          "values (?,?,?,?,?)", (t["theory_id"], t["subtopic_id"], t["source_path"], t["page_list"],
                                                 t["content_status"]))
        c.execute("insert into import_runs (at, questions_inserted, questions_updated, questions_unchanged, rejected, detail)"
                  " values (?,?,?,?,?,?)", (datetime.now().isoformat(timespec="seconds"), stat["questions_inserted"],
                                            stat["questions_updated"], stat["questions_unchanged"], stat["rejected"], ""))
        c.execute("commit")
    except BaseException:
        c.execute("rollback")
        raise
    finally:
        n = c.execute("select count(*) from questions where last_run=?", (run_id,)).fetchone()[0]
        stale = c.execute("select count(*) from questions where last_run is null or last_run<>?", (run_id,)).fetchone()[0]
        c.close()
    stat["questions_in_db"] = n
    stat["superseded_rows_kept"] = stale
    stat["run_id"] = run_id
    return stat
