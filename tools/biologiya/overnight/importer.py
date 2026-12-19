# -*- coding: utf-8 -*-
"""Biologiya kanonik staging importeri.

    venv/Scripts/python.exe -m tools.biologiya.overnight.importer            # quruq (default)
    venv/Scripts/python.exe -m tools.biologiya.overnight.importer --yoz      # staging DB ga

Manba: `audit/biologiya/QUESTION_BANK_FINAL.csv`, `THEORY_FINAL.csv`,
`TAXONOMY_FINAL.csv`. Maqsad: ALOHIDA staging SQLite
(`data/staging/bio_canonical_staging.db`), production bazasi emas.

Kafolatlar:
  * tranzaksion — bitta tranzaksiya, xato bo'lsa ROLLBACK;
  * idempotent — `content_hash` bir xil bo'lsa qayta yozilmaydi;
  * subject-isolated — faqat `bio_stage_*` jadvallari, faqat `BIO-` id va
    `fanlar/biologiya/` manbasi; `subjects` jadvaliga TEGILMAYDI;
  * provenance majburiy — manba yo'li, sha256 va bet bo'lmasa RAD;
  * AI kelib chiqishli yozuv RAD;
  * `student_visible = 0`, `expert_approved = 0` majburiy — import
    hech qachon ko'rinadigan qilmaydi;
  * `ai_ustoz.db` nomli faylga yozishni rad etadi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

from tools.biologiya.overnight import manba as M

DEFAULT_DB = M.ILDIZ / "data" / "staging" / "bio_canonical_staging.db"
TAQIQLANGAN_DB = {"ai_ustoz.db"}
AI_ORIGIN = {"UZZEHN_GENERATED_DRAFT", "UZZEHN_DERIVED", "AI_GENERATED", "AGENT_DRAFT"}
RUXSAT_KALIT_HOLAT = {"KEY_VERIFIED"}

SXEMA = """
create table if not exists bio_stage_question (
    question_id      text primary key,
    subject_code     text not null check (subject_code = 'biology'),
    source_path      text not null,
    source_sha256    text not null,
    source_level     text not null,
    page             text not null,
    topic            text not null,
    type             text not null,
    text             text not null,
    options          text,
    correct_key      text,
    key_status       text not null,
    image_required   integer not null default 0,
    image_asset      text,
    difficulty       text not null default 'UNKNOWN',
    question_origin  text not null,
    status           text not null,
    student_visible  integer not null default 0 check (student_visible = 0),
    expert_approved  integer not null default 0 check (expert_approved = 0),
    content_hash     text not null
);
create table if not exists bio_stage_theory (
    theory_id        text primary key,
    subject_code     text not null check (subject_code = 'biology'),
    subtopic_id      text not null,
    source_path      text not null,
    page_list        text not null,
    content_status   text not null,
    mapping_status   text not null,
    student_visible  integer not null default 0 check (student_visible = 0),
    expert_approved  integer not null default 0 check (expert_approved = 0),
    content_hash     text not null
);
create table if not exists bio_stage_import_log (
    id          integer primary key autoincrement,
    at          text not null,
    kind        text not null,
    inserted    integer not null,
    updated     integer not null,
    unchanged   integer not null,
    rejected    integer not null,
    detail      text
);
"""


class ImportRad(Exception):
    """Butun importni to'xtatadigan xato (ROLLBACK)."""


@dataclass
class Natija:
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    rejected: list[tuple[str, str]] = field(default_factory=list)


def _o_qi(nom: str, papka: Path | None = None) -> list[dict]:
    p = (papka or M.AUDIT) / nom
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _hash(d: dict, kalitlar: list[str]) -> str:
    return hashlib.sha256(json.dumps([d.get(k, "") for k in kalitlar], ensure_ascii=False).encode()).hexdigest()


# ------------------------------------------------------------------ validatsiya
def savol_tekshir(q: dict, taksonomiya: set[str], kalit_holat: dict[str, str]) -> str | None:
    """None — qabul; aks holda rad sababi."""
    qid = q.get("question_id", "")
    if not qid.startswith("BIO-"):
        return "subject isolation: id BIO- bilan boshlanmaydi"
    if not q.get("source", "").startswith("fanlar/biologiya/"):
        return "subject isolation: manba fanlar/biologiya/ dan emas"
    if not q.get("source_sha256") or not q.get("page"):
        return "provenance: sha256 yoki bet yo'q"
    if q.get("source_level") not in ("A", "B"):
        return f"manba darajasi {q.get('source_level') or '?'} — kanonik staging'ga faqat A/B"
    if q.get("question_origin", "") in AI_ORIGIN or q.get("question_origin", "").startswith("UZZEHN_"):
        return "AI kelib chiqishli savol"
    if not q.get("text", "").strip():
        return "matn bo'sh"
    t = q.get("topic", "")
    if t != "UNKNOWN" and t not in taksonomiya:
        return f"taksonomiyada yo'q mavzu: {t}"
    k = q.get("correct_key", "")
    if k:
        opts = json.loads(q["options"]) if q.get("options") else {}
        if k not in opts:
            return f"kalit variantlarda yo'q: {k}"
        if kalit_holat.get(qid) not in RUXSAT_KALIT_HOLAT:
            return f"kalit holati {kalit_holat.get(qid)}"
    if q.get("difficulty", "UNKNOWN") not in ("UNKNOWN",) and not q.get("difficulty_source", "").startswith("SOURCE"):
        return "qiyinlik manbasiz"
    if str(q.get("student_visible", "0")) not in ("0", "") or str(q.get("expert_approved", "0")) not in ("0", ""):
        return "student_visible/expert_approved importda 0 bo'lishi shart"
    return None


def nazariya_tekshir(t: dict, taksonomiya: set[str], bet_soni: dict[str, int] | None = None) -> str | None:
    if t.get("content_status") == "MISSING_THEORY":
        return "nazariya manbasi yo'q (MISSING_THEORY) — bo'sh yozuv yaratilmaydi"
    if t.get("subtopic_id") not in taksonomiya:
        return "taksonomiyada yo'q qismiy mavzu"
    if not t.get("source_path", "").startswith("fanlar/biologiya/01_pdf/"):
        return "provenance: darslik yo'li yo'q"
    betlar = [int(x) for x in str(t.get("page_list", "")).split() if x.isdigit()]
    if not betlar:
        return "provenance: bet yo'q"
    if bet_soni:
        n = bet_soni.get(t.get("source_id", ""))
        if n and any(b < 1 or b > n for b in betlar):
            return "bet PDF oralig'idan tashqarida"
    if "PAGE_OUT_OF_RANGE" in t.get("qa_flags", ""):
        return "bet PDF oralig'idan tashqarida"
    return None


def korinadigan_bolishi_mumkin(q: dict) -> bool:
    """Savol o'quvchiga chiqishi uchun HAMMA shart (hozir hech biri bajarilmagan)."""
    return (str(q.get("expert_approved")) == "1"
            and q.get("status") == "APPROVED"
            and bool(q.get("correct_key"))
            and q.get("topic", "UNKNOWN") != "UNKNOWN"
            and (q.get("image") != "REQUIRED" or bool(q.get("image_asset"))))


# ------------------------------------------------------------------ import
def ulan(db: Path) -> sqlite3.Connection:
    if db.name in TAQIQLANGAN_DB:
        raise ImportRad(f"{db.name} — production nomli bazaga yozish taqiqlangan")
    db.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(db), isolation_level=None)
    c.executescript(SXEMA)
    return c


Q_HASH = ["question_id", "source", "source_sha256", "page", "topic", "type", "text", "options", "correct_key",
          "status", "image"]
T_HASH = ["theory_id", "subtopic_id", "source_path", "page_list", "content_status", "mapping_status"]


def import_qil(db: Path, papka: Path | None = None, yoz: bool = False) -> dict[str, Natija]:
    tax = {r["topic_id"] for r in _o_qi("TAXONOMY_FINAL.csv", papka)}
    kh = {r["question_id"]: r["status"] for r in _o_qi("ANSWER_KEY_QA.csv", papka)}
    qs = _o_qi("QUESTION_BANK_FINAL.csv", papka)
    th = _o_qi("THEORY_FINAL.csv", papka)
    natija = {"question": Natija(), "theory": Natija()}
    c = ulan(db) if yoz else None
    try:
        if c:
            c.execute("begin")
        for q in qs:
            sabab = savol_tekshir(q, tax, kh)
            if sabab:
                natija["question"].rejected.append((q.get("question_id", ""), sabab))
                continue
            h = _hash(q, Q_HASH)
            if not c:
                natija["question"].inserted += 1
                continue
            eski = c.execute("select content_hash from bio_stage_question where question_id=?",
                             (q["question_id"],)).fetchone()
            vals = ("biology", q["source"], q["source_sha256"], q["source_level"], q["page"], q["topic"], q["type"],
                    q["text"], q["options"], q["correct_key"] or None, kh.get(q["question_id"], "UNKNOWN"),
                    1 if q.get("image") == "REQUIRED" else 0, None, "UNKNOWN", q["question_origin"], q["status"], h)
            if eski is None:
                c.execute("insert into bio_stage_question (subject_code, source_path, source_sha256, source_level, "
                          "page, topic, type, text, options, correct_key, key_status, image_required, image_asset, "
                          "difficulty, question_origin, status, content_hash, question_id, student_visible, "
                          "expert_approved) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,0)",
                          vals + (q["question_id"],))
                natija["question"].inserted += 1
            elif eski[0] != h:
                c.execute("update bio_stage_question set subject_code=?, source_path=?, source_sha256=?, "
                          "source_level=?, page=?, topic=?, type=?, text=?, options=?, correct_key=?, key_status=?, "
                          "image_required=?, image_asset=?, difficulty=?, question_origin=?, status=?, "
                          "content_hash=?, student_visible=0, expert_approved=0 where question_id=?",
                          vals + (q["question_id"],))
                natija["question"].updated += 1
            else:
                natija["question"].unchanged += 1
        for t in th:
            sabab = nazariya_tekshir(t, tax)
            if sabab:
                natija["theory"].rejected.append((t.get("theory_id", ""), sabab))
                continue
            h = _hash(t, T_HASH)
            if not c:
                natija["theory"].inserted += 1
                continue
            eski = c.execute("select content_hash from bio_stage_theory where theory_id=?",
                             (t["theory_id"],)).fetchone()
            vals = ("biology", t["subtopic_id"], t["source_path"], t["page_list"], t["content_status"],
                    t["mapping_status"], h, t["theory_id"])
            if eski is None:
                c.execute("insert into bio_stage_theory (subject_code, subtopic_id, source_path, page_list, "
                          "content_status, mapping_status, content_hash, theory_id, student_visible, expert_approved)"
                          " values (?,?,?,?,?,?,?,?,0,0)", vals)
                natija["theory"].inserted += 1
            elif eski[0] != h:
                c.execute("update bio_stage_theory set subject_code=?, subtopic_id=?, source_path=?, page_list=?, "
                          "content_status=?, mapping_status=?, content_hash=?, student_visible=0, "
                          "expert_approved=0 where theory_id=?", vals)
                natija["theory"].updated += 1
            else:
                natija["theory"].unchanged += 1
        if c:
            from datetime import datetime
            for k, n in natija.items():
                c.execute("insert into bio_stage_import_log (at, kind, inserted, updated, unchanged, rejected, detail)"
                          " values (?,?,?,?,?,?,?)",
                          (datetime.now().isoformat(timespec="seconds"), k, n.inserted, n.updated, n.unchanged,
                           len(n.rejected), json.dumps(n.rejected[:50], ensure_ascii=False)))
            c.execute("commit")
    except BaseException:
        if c:
            c.execute("rollback")
        raise
    finally:
        if c:
            c.close()
    return natija


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--yoz", action="store_true", help="staging DB ga yozish (default: quruq)")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    a = ap.parse_args()
    n = import_qil(a.db, yoz=a.yoz)
    for k, v in n.items():
        print(f"{k}: inserted={v.inserted} updated={v.updated} unchanged={v.unchanged} rejected={len(v.rejected)}")
        for r in Counter_(v.rejected).most_common(10):
            print("   ", r)
    print("rejim:", "YOZILDI (staging)" if a.yoz else "QURUQ — hech narsa yozilmadi")
    return 0


def Counter_(rejected):
    from collections import Counter
    return Counter(s for _, s in rejected)


if __name__ == "__main__":
    raise SystemExit(main())
