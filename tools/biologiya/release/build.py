# -*- coding: utf-8 -*-
"""BIOLOGIYA BOT RELEASE — FINAL clean bank → bot statuslari → release paketi.

Kirish:  data/rebuild/biologiya_final_clean.db (FINAL c721c64), audit/biologiya/TAXONOMY_FINAL.csv,
         FINAL_DJVU_RECOVERY.csv, manba PDF'lar (faqat o'qish, ochiq javob qidiruvi uchun).
Chiqish: audit/biologiya/bot_release/*.csv|json|md

Hech narsa to'qilmaydi. Har bir savol bitta BOT_STATUS oladi:
  BOT_READY | BOT_BLOCKED_{TOPIC,ANSWER,MEDIA,STRUCTURE,TYPE,SOURCE,EXPERT} | QUARANTINE | INVALID
va PRIMARY_BLOCKER + SECONDARY_FLAGS. Dublikatlar faqat kanonik orqali (DUPLICATE_LINKED, sanoqqa kirmaydi).

    python -m tools.biologiya.release.build [--tez]     # --tez: ochiq javob qidiruvi keshidan
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.biologiya.overnight import manba as M

ILDIZ = M.ILDIZ
AUDIT = M.AUDIT
OUT = AUDIT / "bot_release"
FINAL_DB = ILDIZ / "data" / "rebuild" / "biologiya_final_clean.db"
TAX = AUDIT / "TAXONOMY_FINAL.csv"
BATCH = 50

# Bot runtime turlari. Ochiq savol runtime'da bor, lekin baholash faqat aniq (normallashtirilgan)
# moslik — manbada qisqa javob kaliti bo'lmasa baholab bo'lmaydi.
OPEN_TYPES = {"OPEN", "OPEN_NUMERIC", "CAUSE_EFFECT", "CLASSIFICATION", "GENETICS_PROBLEM", "TABLE_BASED",
              "IMAGE_BASED", "OTHER"}
LEAK = re.compile(r"(javoblari\s*:|to.g.ri javob\s*:|javob\s*:\s*[a-gA-G]\b|Juftlab yozish javob)", re.I)
SINGLE_KEY = re.compile(r"^[A-Za-z]$")


# ------------------------------------------------------------------ yuklash
def load():
    c = sqlite3.connect(FINAL_DB)
    c.row_factory = sqlite3.Row
    qs = [dict(r) for r in c.execute("select * from questions order by question_id")]
    opts = defaultdict(list)
    for r in c.execute("select question_id, side, letter, text from options order by question_id, rowid"):
        opts[r["question_id"]].append({"side": r["side"], "id": r["letter"], "text": r["text"]})
    corr = Counter(r[0] for r in c.execute("select question_id from corrections"))
    c.close()
    return qs, opts, corr


def taxonomy():
    with open(TAX, encoding="utf-8-sig") as f:
        return {r["topic_id"]: r for r in csv.DictReader(f)}


def w(name, rows, cols):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in cols})


# ------------------------------------------------------------------ kalit / tur
def key_set(k):
    return sorted({x for x in re.split(r"[\s,;]+", (k or "").strip().lower()) if x})


def key_pairs(k):
    return {a.lower(): n for a, n in re.findall(r"([A-Za-z])\s*[-–]\s*(\d{1,2})", k or "")}


def bot_kind(u, ops):
    """Savol manbadagi shaklida qaysi runtime turiga tushadi (aylantirilmaydi)."""
    t, k = u["question_type"], (u["source_key"] or "").strip()
    if t in OPEN_TYPES and not ops:
        return "ochiq"
    if t == "MCQ_MULTI":
        return "multi"
    if t == "MATCHING" and any(o["side"] == "R" for o in ops):
        return "matching"
    # manbaning o'zida bitta harfli javob: A/B/C/D variantlar (combo/moslash/ketma-ketlik variant sifatida)
    if ops and (not k or SINGLE_KEY.match(k)):
        return "mcq"
    return "unsupported"


def runtime_qa(u, ops, kind, tax):
    """BOT_READY uchun runtime tekshiruvi. Qaytaradi: [(flag, izoh)]"""
    bad = []
    q = (u["question"] or "").strip()
    if len(q) < 8:
        bad.append(("QUESTION_TEXT_TOO_SHORT", q))
    if len(q) > 3500:
        bad.append(("QUESTION_TEXT_TOO_LONG", str(len(q))))
    if LEAK.search(q) or any(LEAK.search(o["text"] or "") for o in ops):
        bad.append(("ANSWER_LEAKAGE_TEXT", "savol/variant matnida javob kaliti bor"))
    L = [o for o in ops if o["side"] == "L"]
    R = [o for o in ops if o["side"] == "R"]
    for o in ops:
        if not (o["text"] or "").strip():
            bad.append(("OPTION_EMPTY", o["id"]))
        if len(o["text"] or "") > 400:
            bad.append(("OPTION_TOO_LONG", o["id"]))
    ids = [o["id"] for o in L]
    if len(ids) != len(set(ids)):
        bad.append(("OPTION_ID_DUPLICATE", ",".join(ids)))
    if len({(o["text"] or "").strip().lower() for o in L}) != len(L):
        bad.append(("OPTION_TEXT_DUPLICATE", ""))
    k = (u["source_key"] or "").strip()
    if kind == "mcq":
        if len(L) < 2:
            bad.append(("OPTIONS_LT_2", str(len(L))))
        if not SINGLE_KEY.match(k) or k not in ids:
            bad.append(("KEY_NOT_IN_OPTIONS", k))
    elif kind == "multi":
        ks = key_set(k)
        if len(L) < 3 or len(ks) < 2 or not set(ks) <= set(ids):
            bad.append(("MULTI_KEY_OPTIONS_MISMATCH", k))
    elif kind == "matching":
        kp = key_pairs(k)
        rid = {o["id"] for o in R}
        if set(kp) != set(ids) or not set(kp.values()) <= rid or not rid:
            bad.append(("MATCHING_KEY_STRUCTURE_MISMATCH", k))
        if k and k.replace(" ", "") in q.replace(" ", ""):
            bad.append(("ANSWER_LEAKAGE_KEY_IN_TEXT", k))
    else:
        bad.append(("TYPE_NOT_BOT_GRADABLE", kind))
    if u["topic_id"] not in tax or u["subtopic_id"] not in tax:
        bad.append(("TOPIC_NOT_IN_TAXONOMY", f"{u['topic_id']}/{u['subtopic_id']}"))
    if u["media_status"] not in ("NO_MEDIA", "IMAGE_READY"):
        bad.append(("MEDIA_NOT_READY", u["media_status"]))
    return bad


# ------------------------------------------------------------------ ochiq javob (PASS 3)
def open_recovery(qs, tez):
    cache = OUT / "OPEN_ANSWER_RECOVERY.csv"
    todo = [u for u in qs if u["answer_status"] == "OPEN_NO_SOURCE_ANSWER" and not u["duplicate_of"]]
    if tez and cache.exists():
        with open(cache, encoding="utf-8") as f:
            got = {r["question_id"]: r for r in csv.DictReader(f)}
        if set(got) == {u["question_id"] for u in todo}:
            return got
    from tools.biologiya.release import open_answers as OA
    out = {}
    for i, u in enumerate(todo, 1):
        r = OA.recover({"book": u["book"], "question": u["question"], "page": u["source_page"],
                        "question_id": u["question_id"]})
        r["book"], r["page"], r["question"] = u["book"], u["source_page"], u["question"]
        out[u["question_id"]] = r
        if i % 250 == 0:
            print(f"  ochiq javob: {i}/{len(todo)}", flush=True)
    return out


# ------------------------------------------------------------------ genetika
def genetics_check(u):
    """Masala shartining to'liqligi — faqat matndagi belgilar (javob yechilmaydi)."""
    q = u["question"] or ""
    has_num = bool(re.search(r"\d", q))
    has_geno = bool(re.search(r"\b[A-Z]{1,2}[a-z]{1,2}\b|\b[Aa]{2}\b|genotip|fenotip|allel|dominant|retsessiv|F1|F2", q))
    ask = bool(re.search(r"\?|aniqlang|toping|hisoblang|nechta|qanday", q, re.I))
    if has_geno and ask and (has_num or re.search(r"nisbat|ehtimol|%|foiz", q, re.I) or len(q) > 120):
        return "CONDITION_PRESENT_IN_TEXT"
    return "CONDITION_INCOMPLETE_CANDIDATE"


# ------------------------------------------------------------------ asosiy
def main(argv):
    tez = "--tez" in argv
    qs, opts, corr = load()
    tax = taxonomy()
    canon = [u for u in qs if not u["duplicate_of"]]
    dups = [u for u in qs if u["duplicate_of"]]
    print(f"FINAL: {len(qs)} qator, unique {len(canon)}, dublikat {len(dups)}")
    openrec = open_recovery(qs, tez)

    rows, manifest = [], []
    for u in canon:
        ops = opts.get(u["question_id"], [])
        kind = bot_kind(u, ops)
        flags, primary, status = [], "", ""
        cs, t, ans = u["content_status"], u["question_type"], u["answer_status"]
        mp = u["mapping_status"]
        # --- ikkinchi darajali belgilar (har doim yig'iladi)
        if mp == "MAPPING_PENDING":
            flags.append("TOPIC_MAPPING_PENDING" + ("_TOPIC_LEVEL_KNOWN" if u["topic_id"] else ""))
        if mp == "NO_MAPPING":
            flags.append("TOPIC_NO_CANDIDATE")
        if ans in ("ANSWER_MISSING",):
            flags.append("SOURCE_KEY_MISSING")
        if ans in ("ANSWER_CONFLICT", "ANSWER_AMBIGUOUS"):
            flags.append(ans)
        if u["media_status"] not in ("NO_MEDIA", "IMAGE_READY"):
            flags.append(u["media_status"])
        for b in (u["blockers"] or "").split():
            flags.append(b)
        if kind == "ochiq":
            o = openrec.get(u["question_id"], {})
            flags.append("OPEN_" + (o.get("status") or "SOURCE_ANSWER_MISSING"))
            flags.append("OPEN_GRADING_EXACT_MATCH_ONLY")
        if t == "GENETICS_PROBLEM":
            flags.append("GENETICS_" + genetics_check(u))
        if u["expert_required"]:
            flags.append("EXPERT:" + (u["expert_reasons"] or "").replace(" ", "+"))
        # --- asosiy status
        if cs == "INVALID":
            status, primary = "INVALID", "INVALID_NOT_A_QUESTION"
        elif cs == "QUARANTINE":
            status, primary = "QUARANTINE", "QUARANTINE_UNVERIFIED_SOURCE"
        elif cs == "ACTIVATION_READY":
            bad = runtime_qa(u, ops, kind, tax)
            if bad:
                status, primary = "BOT_BLOCKED_STRUCTURE", bad[0][0]
                flags += [f"{a}:{b}" for a, b in bad[1:]]
            else:
                status, primary = "BOT_READY", ""
        elif cs == "TECH_RECOVERABLE":
            b = u["blockers"] or ""
            if "IMAGE_PENDING" in b:
                status, primary = "BOT_BLOCKED_MEDIA", "IMAGE_NOT_READY"
            elif "OPTION" in b:
                status, primary = "BOT_BLOCKED_STRUCTURE", "OPTIONS_BROKEN_IN_SOURCE_EXTRACTION"
            elif "FORMULA" in b:
                status, primary = "BOT_BLOCKED_SOURCE", "FORMULA_PENDING"
            else:
                status, primary = "BOT_BLOCKED_SOURCE", "OCR_TEXT_PENDING" if "OCR" in b else b.split()[0]
        elif ans in ("ANSWER_CONFLICT", "ANSWER_AMBIGUOUS"):
            status, primary = "BOT_BLOCKED_EXPERT", ans + "_EXPERT_DECISION"
        elif ans == "ANSWER_MISSING":
            status, primary = "BOT_BLOCKED_ANSWER", "SOURCE_KEY_MISSING"
        elif kind == "ochiq":
            o = (openrec.get(u["question_id"]) or {}).get("status", "SOURCE_ANSWER_MISSING")
            if o == "SOURCE_ANSWER_MISSING":
                status, primary = "BOT_BLOCKED_ANSWER", "OPEN_SOURCE_ANSWER_MISSING"
            else:
                status, primary = "BOT_BLOCKED_TYPE", "BOT_BLOCKED_OPEN_GRADING"
        elif kind == "unsupported":
            status, primary = "BOT_BLOCKED_TYPE", f"TYPE_NOT_SUPPORTED:{t}"
        elif mp in ("MAPPING_PENDING", "NO_MAPPING") or not u["subtopic_id"]:
            status, primary = "BOT_BLOCKED_TOPIC", "TOPIC_UNMAPPED" if mp == "NO_MAPPING" else "TOPIC_MAPPING_PENDING"
        elif u["media_status"] not in ("NO_MEDIA", "IMAGE_READY"):
            status, primary = "BOT_BLOCKED_MEDIA", u["media_status"]
        else:
            status, primary = "BOT_BLOCKED_EXPERT", "CONTENT_EXPERT_PENDING"
        flags = [f for f in dict.fromkeys(flags) if f and f != primary]
        r = {"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
             "question_no": u["source_question_no"], "question_type": t, "bot_kind": kind,
             "final_class": u["final_class"], "content_status": cs, "bot_status": status,
             "primary_blocker": primary, "secondary_flags": " ".join(flags), "topic_id": u["topic_id"],
             "subtopic_id": u["subtopic_id"], "mapping_status": mp, "answer_status": ans,
             "source_key": u["source_key"], "diagnostic_key": u["computed_diagnostic_key"],
             "media_status": u["media_status"], "image_path": u["image_path"],
             "source_path": u["source_path"], "source_hash": u["source_hash"],
             "content_hash": u["content_hash"], "corrections": corr.get(u["question_id"], 0),
             "question": u["question"]}
        rows.append(r)
        if status == "BOT_READY":
            L = [o for o in ops if o["side"] == "L"]
            R = [o for o in ops if o["side"] == "R"]
            k = u["source_key"].strip()
            if kind == "mcq":
                correct, open_ans = k, ""
            elif kind == "multi":
                correct, open_ans = "=", ",".join(key_set(k))
            else:
                kp = key_pairs(k)
                correct, open_ans = "=", ",".join(f"{a}-{kp[a]}" for a in [o["id"] for o in L])
            bot_opts = [{"id": o["id"], "text": o["text"]} for o in L] if kind != "matching" else \
                [{"id": o["id"], "text": o["text"], "side": "L"} for o in L] + \
                [{"id": o["id"], "text": o["text"], "side": "R"} for o in R]
            manifest.append({
                "question_id": u["question_id"], "source_tag": f"bio:{u['question_id']}",
                "answer_kind": kind, "question_type": t, "topic_code": u["topic_id"],
                "topic_name": tax[u["topic_id"]]["topic_name"], "subtopic_code": u["subtopic_id"],
                "subtopic_name": tax[u["subtopic_id"]]["topic_name"],
                "section_code": tax[u["topic_id"]]["parent"],
                "section_name": tax[tax[u["topic_id"]]["parent"]]["topic_name"],
                "question": u["question"], "options_json": json.dumps(bot_opts, ensure_ascii=False),
                "correct_option_id": correct, "open_answer": open_ans, "source_key": k,
                "key_evidence": u["key_evidence"], "book": u["book"], "page": u["source_page"],
                "source_path": u["source_path"], "source_hash": u["source_hash"],
                "content_hash": u["content_hash"], "mapping_evidence": u["mapping_evidence"],
                "difficulty_level_5": u["difficulty_level_5"], "image_path": u["image_path"] or ""})

    cnt = Counter(r["bot_status"] for r in rows)
    ready = cnt["BOT_READY"]
    blocked = sum(v for k, v in cnt.items() if k.startswith("BOT_BLOCKED"))
    recon = ready + blocked + cnt["QUARANTINE"] + cnt["INVALID"]
    assert recon == len(canon), (recon, len(canon))

    # ---------------------------------------------------- CSV'lar
    base = ["question_id", "book", "page", "question_no", "question_type", "bot_kind", "final_class",
            "bot_status", "primary_blocker", "secondary_flags", "topic_id", "subtopic_id", "mapping_status", "answer_status",
            "source_key", "diagnostic_key", "media_status", "source_hash", "content_hash", "question"]
    w("RELEASE_MANIFEST.csv", manifest, list(manifest[0].keys()) if manifest else ["question_id"])
    w("BLOCKED.csv", [r for r in rows if r["bot_status"] != "BOT_READY"], base)
    w("BOT_STATUS_ALL.csv", rows, base)
    w("DUPLICATES_CANONICAL_ONLY.csv",
      [{"question_id": u["question_id"], "duplicate_of": u["duplicate_of"], "bot_status": "DUPLICATE_LINKED",
        "question": u["question"]} for u in dups], ["question_id", "duplicate_of", "bot_status", "question"])

    # PASS 3 — ochiq javob
    oa_rows = []
    for u in canon:
        o = openrec.get(u["question_id"])
        if not o:
            continue
        oa_rows.append({**o, "bot_status": "BOT_BLOCKED_OPEN_GRADING",
                        "note": "ochiq savol ochiq qoladi; parcha — ekspert tasdig'isiz kalit EMAS"})
    w("OPEN_ANSWER_RECOVERY.csv", oa_rows, ["question_id", "book", "page", "status", "answer_excerpt",
                                            "evidence", "score", "section", "bot_status", "note", "question"])
    # PASS 4 — mavzu
    tr = []
    for r, u in zip(rows, canon):
        if u["mapping_status"] not in ("MAPPING_PENDING", "NO_MAPPING"):
            continue
        cands = sorted(set(re.findall(r"B\d\d\.M\d\d\.Q\d\d", u["mapping_evidence"] or "")))
        parents = sorted({c[:7] for c in cands})
        st = ("TOPIC_LEVEL_DETERMINED_SUBTOPIC_EXPERT" if u["topic_id"] else
              "TOPIC_CANDIDATES_EXPERT" if cands else "TOPIC_NO_CANDIDATE_EXPERT")
        tr.append({"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
                   "question_type": u["question_type"], "mapping_status": u["mapping_status"],
                   "recovery_status": st, "topic_id": u["topic_id"], "candidates": " | ".join(cands),
                   "candidate_topics": " | ".join(parents), "evidence": u["mapping_evidence"],
                   "bot_status": r["bot_status"], "question": u["question"]})
    w("TOPIC_RECOVERY.csv", tr, list(tr[0].keys()))
    # PASS 8/9 — kalit
    kr, kc = [], []
    for r, u in zip(rows, canon):
        if r["bot_kind"] == "ochiq":
            continue
        kr.append({"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
                   "question_type": u["question_type"], "bot_kind": r["bot_kind"],
                   "answer_status": u["answer_status"], "SOURCE_KEY": u["source_key"],
                   "COMPUTED_DIAGNOSTIC_KEY": u["computed_diagnostic_key"],
                   "diagnostic_use": "DIAGNOSTIC_ONLY" if u["computed_diagnostic_key"] else "",
                   "key_evidence": u["key_evidence"], "bot_status": r["bot_status"], "question": u["question"]})
        if u["answer_status"] in ("ANSWER_CONFLICT", "ANSWER_AMBIGUOUS"):
            kc.append({"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
                       "question_type": u["question_type"], "conflict": u["answer_status"],
                       "SOURCE_KEY": u["source_key"], "COMPUTED_DIAGNOSTIC_KEY": u["computed_diagnostic_key"],
                       "evidence": u["key_evidence"], "expert_reasons": u["expert_reasons"],
                       "options": " | ".join(f"{o['side']}:{o['id']}) {o['text']}" for o in opts[u["question_id"]]),
                       "bot_status": r["bot_status"], "DECISION": "", "EXPERT_KEY": "", "NOTE": "",
                       "question": u["question"]})
    w("KEY_RECOVERY.csv", kr, list(kr[0].keys()))
    w("KEY_CONFLICTS.csv", kc, list(kc[0].keys()))
    # PASS 5 — OCR
    ocr = [{"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
            "question_type": u["question_type"], "blockers": u["blockers"],
            "status": "OCR_VISUAL_REVIEW_PENDING",
            "bot_impact": ("NONE_TYPE_OPEN_ALREADY_BLOCKED" if bot_kind(u, opts[u["question_id"]]) == "ochiq"
                           else "UNBLOCKS_ONLY_WITH_SOURCE_KEY"),
            "rule": "OCR matni AI bilimidan tuzatilmaydi; bet rasmi bilan qo'lda solishtiriladi",
            "question": u["question"]}
           for u in canon if re.search(r"OCR|FORMULA|TEXT_FRAGMENT|OPTION", u["blockers"] or "")]
    w("OCR_RECOVERY.csv", ocr, list(ocr[0].keys()))
    # PASS 6 — media
    med = []
    for r, u in zip(rows, canon):
        if u["media_status"] == "NO_MEDIA":
            continue
        p = u["image_path"] or ""
        src = M.repo_ildizi() / p if p else None
        exists = bool(src and src.is_file())
        leak = ("CROPPED_WITHOUT_OPTIONS" if p.endswith("_noopt.png") else
                "FULL_PAGE_RENDER_CHECK_ANSWER" if p.endswith("_page.png") else "SOURCE_FIGURE")
        med.append({"question_id": u["question_id"], "book": u["book"], "page": u["source_page"],
                    "media_status": u["media_status"], "image_path": p, "file_exists": int(exists),
                    "sha256": M.sha256(src) if exists else "", "leakage_check": leak,
                    "bot_status": r["bot_status"], "primary_blocker": r["primary_blocker"],
                    "question": u["question"]})
    w("MEDIA_RECOVERY.csv", med, list(med[0].keys()))
    # PASS 10 — DjVu
    dj = []
    with open(AUDIT / "FINAL_DJVU_RECOVERY.csv", encoding="utf-8") as f:
        for d in csv.DictReader(f):
            if d["status"].startswith("MATCHES"):
                continue
            dj.append({**d, "release_status": "OLDER_EDITION_CANDIDATE",
                       "bot_status": "NOT_IN_BANK_EDITION_DECISION_PENDING"})
    src = M.manba_ildizi()
    for b in sorted((src / "09_import").glob("*.bin")) if src else []:
        if b.name == "drs08a.bin":
            continue
        dj.append({"source_file": f"fanlar/biologiya/09_import/{b.name}", "source_hash": M.sha256(b),
                   "status": "IMAGE_ONLY_SOURCE_PENDING", "release_status": "IMAGE_ONLY_SOURCE_PENDING",
                   "note": "DjVu faqat JB2 rasm qatlami — matn yo'q; OCR qilinmagan, savol ajratilmagan",
                   "bot_status": "NOT_IN_BANK"})
    w("DJVU_RECOVERY.csv", dj, ["djvu_page", "question_no", "text", "status", "release_status", "matched_question_id",
                                "similarity", "source_file", "source_hash", "note", "bot_status"])

    # PASS 12 — ekspert batchlari (≤50)
    pri = {"BOT_BLOCKED_EXPERT": 0, "BOT_BLOCKED_ANSWER": 1, "BOT_BLOCKED_TOPIC": 2, "BOT_BLOCKED_STRUCTURE": 3,
           "BOT_BLOCKED_MEDIA": 4, "BOT_BLOCKED_SOURCE": 5, "BOT_BLOCKED_TYPE": 6}
    ex = [r for r in rows if r["bot_status"] in pri]
    # kaliti bor va birgina qarorga muhtoj savollar birinchi; ochiq javobsiz savollar oxirida
    ex.sort(key=lambda r: (pri[r["bot_status"]], r["primary_blocker"] == "OPEN_SOURCE_ANSWER_MISSING",
                           r["book"], r["topic_id"] or "~", r["question_id"]))
    fixes = {"ANSWER_CONFLICT_EXPERT_DECISION": "ekspert manba kalitini tasdiqlaydi yoki xato deb belgilaydi",
             "ANSWER_AMBIGUOUS_EXPERT_DECISION": "ekspert kalitni aniqlaydi",
             "SOURCE_KEY_MISSING": "manba kaliti (o'qituvchi qo'llanmasi/rasmiy javoblar) topilsa kiritiladi",
             "TOPIC_MAPPING_PENDING": "ekspert qismiy mavzuni nomzodlardan tanlaydi",
             "TOPIC_UNMAPPED": "ekspert mavzu beradi yoki spec'dan tashqari deb belgilaydi",
             "OPEN_SOURCE_ANSWER_MISSING": "ekspert qisqa javob/qabul qilinadigan variantlarni beradi",
             "BOT_BLOCKED_OPEN_GRADING": "ekspert manba parchasini javob sifatida tasdiqlaydi va qisqartiradi",
             "IMAGE_NOT_READY": "bet rasmidan kesib, ko'rik bilan tasdiqlash",
             "OCR_TEXT_PENDING": "bet rasmi bilan qo'lda solishtirib matnni tiklash",
             "OPTIONS_BROKEN_IN_SOURCE_EXTRACTION": "bet rasmidan variantlarni qo'lda ko'chirish"}
    eb = []
    for i, r in enumerate(ex):
        ops = opts[r["question_id"]]
        eb.append({"BATCH": f"BIO-REL-{i // BATCH + 1:03d}", "QUESTION_ID": r["question_id"],
                   "QUESTION": r["question"],
                   "OPTIONS": " | ".join(f"{o['id']}) {o['text']}" for o in ops),
                   "TYPE": r["question_type"], "SOURCE": r["source_path"], "PAGE": r["page"],
                   "SOURCE IMAGE": r["image_path"] or f"{r['source_path']}#page={r['page']}",
                   "CURRENT KEY": r["source_key"], "SOURCE KEY": r["source_key"] if r["answer_status"].startswith(
                       "SOURCE_KEY") else "",
                   "DIAGNOSTIC KEY": r["diagnostic_key"],
                   "TOPIC CANDIDATES": next((t["candidates"] or t["candidate_topics"] for t in tr
                                             if t["question_id"] == r["question_id"]), r["subtopic_id"]),
                   "REASON": f"{r['bot_status']}:{r['primary_blocker']}",
                   "PROPOSED TECH FIX": fixes.get(r["primary_blocker"], "ekspert ko'rigi"),
                   "SOURCE ANSWER CANDIDATE": (openrec.get(r["question_id"]) or {}).get("answer_excerpt", ""),
                   "DECISION": "", "EXPERT_KEY": "", "EXPERT_TOPIC": "", "NOTE": ""})
    w("EXPERT_BATCHES.csv", eb, list(eb[0].keys()))

    # PASS 13 — tur matritsasi
    supported = {"mcq": "YES", "multi": "YES (yangi: bot/services/oquv/kop_javob.py)",
                 "matching": "YES (yangi: bot/services/oquv/kop_javob.py)",
                 "ochiq": "PARTIAL (faqat aniq moslik; manba qisqa javobi kerak)", "unsupported": "NO"}
    tm = []
    by = defaultdict(list)
    for r in rows:
        by[r["question_type"]].append(r)
    for t in sorted(by):
        rs = by[t]
        kinds = Counter(r["bot_kind"] for r in rs)
        tm.append({"TYPE": t, "TOTAL": len(rs),
                   "CONTENT_READY": sum(r["content_status"] in ("ACTIVATION_READY", "CONTENT_READY_EXPERT_PENDING")
                                        for r in rs),
                   "BOT_KIND": " ".join(f"{k}:{v}" for k, v in sorted(kinds.items())),
                   "BOT_SUPPORTED": "; ".join(supported[k] for k in sorted(kinds)),
                   "BOT_READY": sum(r["bot_status"] == "BOT_READY" for r in rs),
                   "BLOCKED": sum(r["bot_status"].startswith("BOT_BLOCKED") for r in rs),
                   "QUARANTINE_INVALID": sum(r["bot_status"] in ("QUARANTINE", "INVALID") for r in rs)})
    w("QUESTION_TYPE_MATRIX.csv", tm, list(tm[0].keys()))

    # ---------------------------------------------------- xulosa
    bs = Counter(r["bot_status"] for r in rows)
    pb = Counter(f"{r['bot_status']}:{r['primary_blocker']}" for r in rows if r["bot_status"] != "BOT_READY")
    oas = Counter(o["status"] for o in openrec.values())
    xul = {
        "build": "biology-bot-release/1", "final_bank_commit": "c721c64",
        "TOTAL_UNIQUE": len(canon), "DUPLICATE_LINKED": len(dups),
        "BOT_READY": bs["BOT_READY"],
        "BOT_READY_BY_KIND": dict(sorted(Counter(m["answer_kind"] for m in manifest).items())),
        "BOT_STATUS": dict(sorted(bs.items())),
        "PRIMARY_BLOCKERS": dict(sorted(pb.items())),
        "RECONCILIATION": {"equation": "TOTAL_UNIQUE = BOT_READY + BLOCKED + QUARANTINE + INVALID",
                           "BOT_READY": ready, "BLOCKED": blocked, "QUARANTINE": bs["QUARANTINE"],
                           "INVALID": bs["INVALID"], "sum": recon, "ok": recon == len(canon)},
        "OPEN_ANSWER": dict(sorted(oas.items())),
        "TOPIC_RECOVERY": dict(sorted(Counter(t["recovery_status"] for t in tr).items())),
        "KEY_CONFLICTS": len(kc), "OCR_ITEMS": len(ocr), "MEDIA_ITEMS": len(med),
        "DJVU": dict(sorted(Counter(d["release_status"] for d in dj).items())),
        "EXPERT_ITEMS": len(eb), "EXPERT_BATCHES": len({e["BATCH"] for e in eb}),
        "L1_L5": {"L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0, "UNKNOWN": len(canon)},
        "SOURCE_LOSS": 0, "student_visible": 0, "expert_approved": 0,
        "manifest_sha256": hashlib.sha256((OUT / "RELEASE_MANIFEST.csv").read_bytes()).hexdigest(),
    }
    (OUT / "biologiya_release_xulosa.json").write_text(json.dumps(xul, ensure_ascii=False, indent=2) + "\n",
                                                        encoding="utf-8")
    print(json.dumps({k: xul[k] for k in ("TOTAL_UNIQUE", "BOT_READY", "BOT_READY_BY_KIND", "BOT_STATUS",
                                          "OPEN_ANSWER", "EXPERT_BATCHES")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
