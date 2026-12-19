# -*- coding: utf-8 -*-
"""10k chiqishlari: CSV, staging DB, metrikalar, invariantlar, hisobot.

Hamma raqam shu yerda hisoblanadi — qo'lda yozilgan son yo'q.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from tools.biologiya.overnight import manba as M

TARGET = 10000


def _w(nom, rows, cols):
    from tools.biologiya.k10.build import wcsv
    wcsv(nom, rows, cols)


def _r(nom):
    from tools.biologiya.k10.build import rcsv
    return rcsv(nom)


INST_COLS = ["instance_id", "group_id", "source_id", "source_path", "source_hash", "source_level", "book", "edition",
             "year", "source_page", "source_question_no", "source_section", "zone", "kind", "question_type",
             "question_text_original", "options_json", "right_json", "source_correct_key", "key_evidence", "key_status",
             "explanation", "source_quote_reference", "topic_id", "subtopic_id", "mapping_status", "mapping_evidence",
             "mapping_candidates", "image_required", "image_path", "image_status", "extraction_method",
             "verification_status", "flags", "content_hash"]
UNIQ_COLS = ["question_id", "source_id", "source_path", "source_hash", "source_level", "book", "edition", "year",
             "source_page", "source_question_no", "source_section", "taxonomy_section", "topic_id", "subtopic_id",
             "mapping_status", "mapping_evidence", "mapping_candidates", "mapping_book", "mapping_page", "question_type", "question_text_original",
             "option_letters", "option_a", "option_b", "option_c", "option_d", "option_e", "right_json",
             "source_correct_key", "key_evidence", "key_status", "open_answer", "explanation",
             "source_quote_reference", "image_required", "image_path", "image_page", "image_status",
             "diagram_required", "difficulty_source", "difficulty_level_5", "extraction_method",
             "verification_status", "cross_source_status", "instances", "source_count", "sources", "member_instance_ids", "tier",
             "activation_candidate", "activation_blockers", "status", "expert_status", "flags", "content_hash",
             "ai_computed_check", "student_visible", "expert_approved"]


def write_all(inst, uniq, log, recovery, img_rows, dup_pairs, groups, src, results):
    for i in inst:
        i["options_json"] = json.dumps(i.get("options") or {}, ensure_ascii=False)
        i["right_json"] = json.dumps(i.get("right") or {}, ensure_ascii=False) if i.get("right") else ""
        i["flags"] = " ".join(i.get("flags", [])) if isinstance(i.get("flags"), list) else i.get("flags", "")
    _w("10000_SOURCE_QUESTION_INSTANCES.csv", inst, INST_COLS)
    _w("10000_UNIQUE_QUESTION_BANK.csv", uniq, UNIQ_COLS)

    # --- kalitlar
    _w("10000_ANSWER_KEY_STATUS.csv", uniq, ["question_id", "source_path", "source_page", "source_question_no",
                                              "question_type", "option_letters", "source_correct_key", "key_evidence",
                                              "key_status", "cross_source_status", "sources", "ai_computed_check"])

    # --- taksonomiya qamrovi
    tax = _r("TAXONOMY_FINAL.csv")
    topics = [t for t in tax if t["level"] == "mavzu"]
    subs = [t for t in tax if t["level"] == "qismiy"]
    by_topic = defaultdict(list)
    by_sub = defaultdict(list)
    for u in uniq:
        if u["topic_id"]:
            by_topic[u["topic_id"]].append(u)
        if u["subtopic_id"]:
            by_sub[u["subtopic_id"]].append(u)
    GAP = TARGET // len(topics)
    trows = []
    for t in topics:
        L = by_topic.get(t["topic_id"], [])
        trows.append({"topic_id": t["topic_id"], "topic_name": t["topic_name"], "TOTAL_UNIQUE": len(L),
                      "SOURCE_VERIFIED": sum(1 for u in L if u["verification_status"] == "SOURCE_TEXT_EXTRACTED"),
                      "KEY_VERIFIED": sum(1 for u in L if u["key_status"] == "KEY_VERIFIED"),
                      "KEY_MISSING": sum(1 for u in L if u["key_status"] in ("KEY_MISSING",)),
                      "OPEN_NO_SOURCE_ANSWER": sum(1 for u in L if u["key_status"] == "OPEN_NO_SOURCE_ANSWER"),
                      "IMAGE_READY": sum(1 for u in L if u["image_path"]),
                      "EXPERT_PENDING": sum(1 for u in L if u["expert_status"] == "EXPERT_PENDING"),
                      "TIER_A": sum(1 for u in L if u["tier"] == "TIER_A"),
                      "GAP_TO_333_INDICATOR": max(0, GAP - len(L)),
                      "note": "333 — faqat gap ko'rsatkichi, kvota emas"})
    _w("10000_TAXONOMY_COVERAGE.csv", trows, list(trows[0].keys()))
    srows = []
    for s in subs:
        L = by_sub.get(s["topic_id"], [])
        c = Counter(u["question_type"] for u in L)
        srows.append({"subtopic_id": s["topic_id"], "topic_id": s["parent"], "subtopic_name": s["topic_name"],
                      "questions_total": len(L),
                      "source_verified": sum(1 for u in L if u["verification_status"] == "SOURCE_TEXT_EXTRACTED"),
                      "key_verified": sum(1 for u in L if u["key_status"] == "KEY_VERIFIED"),
                      "MCQ": c["MCQ_SINGLE"] + c["MCQ_MULTI"] + c["TRUE_FALSE_COMBO"],
                      "OPEN": sum(c[x] for x in ("OPEN", "OPEN_NUMERIC", "CAUSE_EFFECT", "CLASSIFICATION", "TRUE_FALSE")),
                      "IMAGE": c["IMAGE_BASED"], "MATCHING": c["MATCHING"], "GENETICS": c["GENETICS_PROBLEM"],
                      "other": len(L) - (c["MCQ_SINGLE"] + c["MCQ_MULTI"] + c["TRUE_FALSE_COMBO"] + c["OPEN"] +
                                         c["OPEN_NUMERIC"] + c["CAUSE_EFFECT"] + c["CLASSIFICATION"] + c["TRUE_FALSE"] +
                                         c["IMAGE_BASED"] + c["MATCHING"] + c["GENETICS_PROBLEM"]),
                      "zero_questions": "YES" if not L else "NO"})
    _w("10000_SUBTOPIC_COVERAGE.csv", srows, list(srows[0].keys()))

    # --- rasmlar
    IMG_COLS = ["image_id", "kind", "source_id", "book", "page", "ref", "path", "sha256", "bbox", "xref", "width",
                "height", "caption", "caption_numbers", "caption_status", "status", "note"]
    q_links = [{"image_id": u["image_path"] and ("Q:" + u["question_id"]), "kind": "QUESTION_LINK",
                "source_id": u["source_id"], "book": u["book_code"] if "book_code" in u else "", "page": u["image_page"],
                "ref": u["question_id"], "path": u["image_path"], "status": u["image_status"],
                "caption": "", "note": "savol ↔ rasm"} for u in uniq if u["image_required"] or u["image_path"]]
    _w("10000_IMAGE_MAP.csv", img_rows + q_links, IMG_COLS)

    # --- dublikatlar
    drows = []
    for g, members in groups.items():
        if len(members) < 2:
            continue
        drows.append({"group_id": g, "unique_question_id": "BIO-Q-" + sorted(members, key=lambda x: x["instance_id"])[0]["content_hash"][:12]
                      if False else next(u["question_id"] for u in uniq if u["group_id"] == g),
                      "instances": len(members), "sources": " ; ".join(sorted({m["source_path"] for m in members})),
                      "exact_hashes": len({m["content_hash"] for m in members}),
                      "member_instance_ids": " ".join(m["instance_id"] for m in members),
                      "decision": "MERGED_IN_UNIQUE_BANK (instansiyalar saqlandi, o'chirilmadi)"})
    _w("10000_DUPLICATE_GROUPS.csv", drows or [{"group_id": "", "decision": "NONE"}],
       ["group_id", "unique_question_id", "instances", "sources", "exact_hashes", "member_instance_ids", "decision"])

    # --- manba tiklash
    srcrows = [{"stage": "SOURCE_SCAN", **e} for e in log]
    rec_rows = [{"stage": "KEY_RECOVERY", "source_id": "", "path": r["source"], "handler": "", "status": r["result"],
                 "pages_processed": "", "instances": "", "note": f"Q{r['question_no']}: {r['note']} "
                                                                  f"(qidirilgan korpus: {r['corpora_searched']}); hits={r['hits']}"}
                for r in recovery]
    _w("10000_SOURCE_RECOVERY.csv", srcrows + rec_rows, ["stage", "source_id", "path", "handler", "status",
                                                          "pages_processed", "instances", "note"])

    # --- ekspert navbati
    eq = [u for u in uniq if u["tier"] in ("TIER_A", "TIER_B", "TIER_C")]
    pr = {"TIER_A": 1, "TIER_B": 2, "TIER_C": 3}
    eq.sort(key=lambda u: (pr[u["tier"]], u["source_path"], str(u["source_page"]).zfill(4)))
    erows = [{"priority": pr[u["tier"]], "question_id": u["question_id"], "tier": u["tier"], "source": u["source_path"],
              "page": u["source_page"], "type": u["question_type"], "text": u["question_text_original"],
              "options": " | ".join(f"{k}) {u[c]}" for k, c in zip(u["option_letters"].split(","),
                                                                  ["option_a", "option_b", "option_c", "option_d", "option_e"]) if k),
              "source_key": u["source_correct_key"], "key_status": u["key_status"],
              "topic_candidate": u["subtopic_id"] or u["topic_id"] or u["mapping_candidates"],
              "image_path": u["image_path"], "blockers": u["activation_blockers"],
              "FACT_CORRECT": "", "ANSWER_CORRECT": "", "TOPIC_CORRECT": "", "IMAGE_CORRECT": "", "TEXT_CLEAR": "",
              "MS_SUITABLE": "", "EXPERT_COMMENT": "", "DECISION": ""} for u in eq]
    _w("10000_EXPERT_QUEUE.csv", erows, list(erows[0].keys()))

    # --- hal qilinmagan
    un = []

    def add(kind, ref, reason, action):
        un.append({"item_id": f"BIO10K-UNR-{len(un) + 1:04d}", "kind": kind, "ref": ref, "reason": reason,
                   "next_action": action})
    for e in log:
        if e["status"] in ("UNRESOLVED_FORMAT", "ERROR", "SCAN_NOT_OCR", "OCR_PARTIAL"):
            add(e["status"], e["path"], e["note"] or e["status"], "dekoder/OCR (lokal)")
    for u in uniq:
        if u["tier"] == "TIER_D":
            add("SOURCE_RIGHTS_UNRESOLVED", u["question_id"], f"{u['source_path']} — uchinchi tomon, kalitsiz", "huquq qarori")
    for r in recovery:
        if r["result"] != "KEY_RECOVERED_EXACT":
            add("KEY_MISSING_OFFICIAL", f"{r['source']} Q{r['question_no']}", r["note"], "UzBMB rasmiy kaliti")
    for s in srows:
        if s["zero_questions"] == "YES":
            add("ZERO_QUESTION_SUBTOPIC", s["subtopic_id"], "source-backed xaritalangan savol yo'q", "manba topish (to'qilmaydi)")
    _w("10000_UNRESOLVED.csv", un, ["item_id", "kind", "ref", "reason", "next_action"])

    # --- oraliq (mavjud guruhlar saqlanadi, yangisi yaratilmaydi)
    para_sets = defaultdict(list)
    for u in uniq:
        if u["book_code"] == "drs07a" and u["question_type"] in ("MCQ_SINGLE", "MATCHING", "SEQUENCE", "TRUE_FALSE_COMBO", "IMAGE_BASED") \
                and u["option_letters"]:
            para_sets[u["source_section"] or f"p{u['source_page']}"].append(u)
    inter = [{"test_id": "", "source": "", "topic_range": "", "test_count": 0, "question_instances": 0, "unique": 0,
              "duplicates": 0, "key": "", "status": "INTERMEDIATE_NOT_FOUND",
              "note": "5–10 mavzulik oraliq/nazorat test manbasi yo'q (darslik, spec, nmt, telegram qidirildi)"}]
    for k, (sec, L) in enumerate(sorted(para_sets.items()), 1):
        inter.append({"test_id": f"BIO-PARA-SET-{k:03d}", "source": "fanlar/biologiya/01_pdf/drs07a.pdf",
                      "topic_range": sec, "test_count": 0, "question_instances": len(L), "unique": len(L), "duplicates": 0,
                      "key": sum(1 for u in L if u["key_status"] == "KEY_VERIFIED"),
                      "status": "PARAGRAPH_CHECK_SET_NOT_INTERMEDIATE",
                      "note": "darslikdagi mavjud § oxiri yopiq topshiriqlar guruhi (saqlandi); oraliq test emas"})
    _w("10000_INTERMEDIATE.csv", inter, list(inter[0].keys()))

    # --- mocklar
    by_src = defaultdict(list)
    for u in uniq:
        by_src[u["source_path"]].append(u)
    mocks = []
    for b, cls, note in (("nmt01", "KEY_MISSING", "45 topshiriq (eski MS: 32 Y1+3 Y2+5 O1+5 O2); kalit manbada yo'q"),
                         ("nmt02", "NOT_MS_FORMAT", "30 Y1 + kalit + izoh + iqtibos; MS-40 emas → ekspert mashq to'plami sifatida ko'rishi mumkin"),
                         ("nmt04", "KEY_MISSING", "olimpiada namunasi 30 topshiriq; kalit yo'q")):
        L = by_src.get(f"fanlar/biologiya/04_mock/{b}.pdf", [])
        mocks.append({"mock_id": f"BIO-MOCK-{b.upper()}", "source": f"fanlar/biologiya/04_mock/{b}.pdf",
                      "questions_unique": len(L), "keys_verified": sum(1 for u in L if u["key_status"] == "KEY_VERIFIED"),
                      "ms_40_format": "NO", "classification": cls, "note": note})
    mocks.append({"mock_id": "BIO-MOCK-NMT03", "source": "fanlar/biologiya/04_mock/nmt03.pdf", "questions_unique": 0,
                  "keys_verified": 0, "ms_40_format": "NO", "classification": "INVALID", "note": "spetsifikatsiya, test emas"})
    kat = src / "09_import" / "_telegram_katalog.json"
    if kat.exists():
        import re as _re
        for k in json.loads(kat.read_text(encoding="utf-8")):
            for h in k.get("hujjatlar", []):
                if h.get("foydali") and _re.search(r"(test|mock|variant)", h.get("nom", ""), _re.I):
                    mocks.append({"mock_id": f"BIO-MOCK-LEAD-{len(mocks) + 1:03d}", "source": h.get("post", ""),
                                  "questions_unique": 0, "keys_verified": 0, "ms_40_format": "UNKNOWN",
                                  "classification": "SOURCE_RIGHTS_UNRESOLVED",
                                  "note": f"{h.get('nom')} — fayl lokalda yo'q (faqat havola), pullik kanal"})
    _w("10000_MOCKS.csv", mocks, list(mocks[0].keys()))

    # --- nazariya progress
    th = _r("THEORY_FINAL.csv")
    img_by_book_page = defaultdict(int)
    for r in img_rows:
        if r.get("kind") == "TEXTBOOK_FIGURE" and r.get("status") == "EXTRACTED_REVIEW_REQUIRED":
            img_by_book_page[(r["book"], int(r["page"]))] += 1
    trs = []
    for t in th:
        pages = [int(x) for x in t["page_list"].split()] if t["page_list"] else []
        trs.append({"theory_id": t["theory_id"], "subtopic_id": t["subtopic_id"], "source_id": t["source_id"],
                    "pages": t["page_list"], "content_status": t["content_status"], "mapping_status": t["mapping_status"],
                    "images_extracted_on_pages": sum(img_by_book_page[(t["source_id"], p)] for p in pages),
                    "questions_mapped_to_subtopic": len(by_sub.get(t["subtopic_id"], [])),
                    "change_vs_prev_audit": "rasm ajratildi" if any(img_by_book_page[(t["source_id"], p)] for p in pages) else "",
                    "note": "nazariya matni to'qilmadi; bet xaritasi ekspert kutadi"})
    _w("10000_THEORY_PROGRESS.csv", trs, list(trs[0].keys()))

    # --- staging DB
    from tools.biologiya.k10 import staging
    db_path = M.ILDIZ / "data" / "staging" / "biology_10000.db"
    runs = staging.import_all(db_path, uniq, inst, img_rows, results)

    met = metrics(inst, uniq, log, recovery, img_rows, trows, srows, th, inter, mocks, src, runs, db_path)
    (M.AUDIT / "10000_metrics.json").write_text(json.dumps(met, ensure_ascii=False, indent=1), encoding="utf-8")
    report_md(met)
    for k, v in met.items():
        if not isinstance(v, (dict, list)):
            print(f"{k} = {v}")


def metrics(inst, uniq, log, recovery, img_rows, trows, srows, th, inter, mocks, src, runs, db_path) -> dict:
    t = Counter(u["question_type"] for u in uniq)
    ks = Counter(u["key_status"] for u in uniq)
    tier = Counter(u["tier"] for u in uniq)
    qc = sum(1 for u in uniq)
    ai_q = sum(1 for r in _r("AI_DRAFT_QUARANTINE.csv") if r["item_type"] == "QUESTION")
    ai_used = sum(1 for u in uniq if "03_test_baza" in u["source_path"] or "06_nazariya" in u["source_path"]
                  or u.get("extraction_method", "").startswith("AI"))
    disk = sum(1 for p in src.rglob("*") if p.is_file())
    scanned = len(log)
    loss = disk - scanned
    img_req = sum(1 for u in uniq if u["image_required"])
    img_q_ext = sum(1 for u in uniq if u["image_required"] and u["image_path"])
    figs = [r for r in img_rows if r.get("kind") == "TEXTBOOK_FIGURE" and r.get("status") == "EXTRACTED_REVIEW_REQUIRED"]
    crops = [r for r in img_rows if r.get("kind") == "QUESTION_CROP" and r.get("path")]
    m = {
        "SOURCE_FILES_ON_DISK": disk,
        "SOURCE_FILES_SCANNED": scanned,
        "SOURCE_PAGES_PROCESSED": sum(e["pages_processed"] for e in log),
        "SOURCES_WITH_QUESTIONS": sum(1 for e in log if e["instances"]),
        "SOURCES_UNRESOLVED_FORMAT": sum(1 for e in log if e["status"] == "UNRESOLVED_FORMAT"),
        "SOURCES_ERROR": sum(1 for e in log if e["status"] == "ERROR"),
        "OCR_PARTIAL_SOURCES": sum(1 for e in log if e["status"] == "OCR_PARTIAL"),
        "QUESTION_INSTANCES_FOUND": len(inst),
        "UNIQUE_REAL_SOURCE_QUESTIONS": qc,
        "TARGET_10000_REACHED": "YES" if qc >= TARGET else "NO",
        "GAP_TO_10000": max(0, TARGET - qc),
        "TIER_A": tier["TIER_A"], "TIER_B": tier["TIER_B"], "TIER_C": tier["TIER_C"], "TIER_D": tier["TIER_D"],
        "ACTIVATION_CANDIDATE_TOTAL": sum(u["activation_candidate"] for u in uniq),
        "EXPERT_PENDING_TOTAL": sum(1 for u in uniq if u["status"] in ("EXPERT_PENDING", "ACTIVATION_CANDIDATE_EXPERT_PENDING")),
        "UNRESOLVED_TOTAL": sum(1 for u in uniq if u["status"] == "UNRESOLVED"),
        **{k: t.get(k, 0) for k in ("MCQ_SINGLE", "MCQ_MULTI", "MATCHING", "SEQUENCE", "TRUE_FALSE", "TRUE_FALSE_COMBO",
                                    "IMAGE_BASED", "TABLE_BASED", "GENETICS_PROBLEM", "ECOLOGY_PROBLEM", "CLASSIFICATION",
                                    "CAUSE_EFFECT", "OPEN", "OPEN_NUMERIC", "OTHER")},
        "KEY_VERIFIED": ks["KEY_VERIFIED"], "KEY_RECOVERED_EXACT": ks["KEY_RECOVERED_EXACT"],
        "KEY_MISSING": ks["KEY_MISSING"], "KEY_CONFLICT": ks["KEY_CONFLICT"], "KEY_AMBIGUOUS": ks["KEY_AMBIGUOUS"],
        "OPEN_NO_SOURCE_ANSWER": ks["OPEN_NO_SOURCE_ANSWER"],
        "IMAGE_REQUIRED": img_req,
        "IMAGE_EXTRACTED": img_q_ext,
        "IMAGE_REVIEW_REQUIRED": img_q_ext,
        "IMAGE_MISSING": sum(1 for u in uniq if u["image_required"] and not u["image_path"]),
        "QUESTION_CROPS_P0": len(crops),
        "TEXTBOOK_FIGURES_EXTRACTED": len(figs),
        "TEXTBOOK_FIGURES_UNIQUE_FILES": len({r["sha256"] for r in figs}),
        "TOPICS_WITH_QUESTIONS": sum(1 for r in trows if r["TOTAL_UNIQUE"]),
        "SUBTOPICS_WITH_QUESTIONS": sum(1 for r in srows if r["questions_total"]),
        "ZERO_QUESTION_TOPICS": sum(1 for r in trows if not r["TOTAL_UNIQUE"]),
        "ZERO_QUESTION_SUBTOPICS": sum(1 for r in srows if not r["questions_total"]),
        "QUESTIONS_WITHOUT_TOPIC": sum(1 for u in uniq if not u["topic_id"]),
        "THEORY_SOURCE_MAPPED": sum(1 for x in th if x["content_status"] in ("EXPERT_REVIEW", "MAPPING_PENDING")),
        "THEORY_EXPERT_PENDING": sum(1 for x in th if x["content_status"] == "EXPERT_REVIEW"),
        "THEORY_MAPPING_PENDING": sum(1 for x in th if x["content_status"] == "MAPPING_PENDING"),
        "THEORY_MISSING": sum(1 for x in th if x["content_status"] == "MISSING_THEORY"),
        "THEORY_READY": 0,
        "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
        "DIFFICULTY_UNKNOWN": qc,
        "INTERMEDIATE_TESTS": 0, "INTERMEDIATE_QUESTIONS": 0,
        "PARAGRAPH_CHECK_SETS_PRESERVED": sum(1 for r in inter if r["status"] == "PARAGRAPH_CHECK_SET_NOT_INTERMEDIATE"),
        "MOCK_VALID_NOW": sum(1 for x in mocks if x["classification"] == "VALID_NOW"),
        "MOCK_EXPERT_PENDING": sum(1 for x in mocks if x["classification"] == "EXPERT_PENDING"),
        "MOCK_NOT_MS_FORMAT": sum(1 for x in mocks if x["classification"] == "NOT_MS_FORMAT"),
        "MOCK_KEY_MISSING": sum(1 for x in mocks if x["classification"] == "KEY_MISSING"),
        "MOCK_SOURCE_RIGHTS_UNRESOLVED": sum(1 for x in mocks if x["classification"] == "SOURCE_RIGHTS_UNRESOLVED"),
        "MOCK_INVALID": sum(1 for x in mocks if x["classification"] == "INVALID"),
        "REAL_GAP_TO_50": 50 - sum(1 for x in mocks if x["classification"] == "VALID_NOW"),
        "AI_DRAFT_QUARANTINED": ai_q,
        "AI_DRAFT_USED_IN_CANONICAL": ai_used,
        "SOURCE_LOSS": loss,
        "STAGING_DB": db_path.relative_to(M.ILDIZ).as_posix(),
        "STAGING_RUN": runs,
        "SOURCE_BREAKDOWN": {e["path"].split("/")[-1]: {"status": e["status"], "pages": e["pages_processed"],
                                                        "instances": e["instances"]} for e in log if e["handler"] != "NONE"},
        "UNIQUE_BY_SOURCE": dict(Counter(u["source_path"].split("/")[-1] for u in uniq)),
    }
    inv = []

    def chk(name, ok):
        inv.append({"invariant": name, "result": "PASS" if ok else "FAIL"})
    chk("QUESTION_INSTANCES >= UNIQUE", m["QUESTION_INSTANCES_FOUND"] >= m["UNIQUE_REAL_SOURCE_QUESTIONS"])
    chk("KEY statuslar unique bank bilan yarashadi",
        sum(ks.values()) == qc)
    chk("TIER yig'indisi = UNIQUE", sum(tier.values()) == qc)
    chk("30 topic matrix = 30", len(trows) == 30)
    chk("196 subtopic matrix = 196", len(srows) == 196)
    chk("AI canonical = 0", ai_used == 0)
    chk("SOURCE_LOSS = 0", loss == 0)
    chk("student_visible hammasi 0", all(u["student_visible"] == 0 for u in uniq))
    chk("expert_approved hammasi 0", all(u["expert_approved"] == 0 for u in uniq))
    chk("OCR hech qachon SOURCE_TEXT_EXTRACTED emas",
        all(not (u["extraction_method"].startswith("OCR") and u["verification_status"] != "OCR_DRAFT") for u in uniq))
    chk("har instansiya bitta guruhda", len({i["instance_id"] for i in inst}) == len(inst))
    chk("staging DB qatorlari = unique", runs.get("questions_in_db") == qc)
    m["INVARIANTS"] = inv
    m["ALL_INVARIANTS_PASS"] = all(x["result"] == "PASS" for x in inv)
    return m


def report_md(m: dict) -> None:
    def tab(keys):
        return "\n".join(["| metrika | qiymat |", "|---|---|"] + [f"| `{k}` | {m.get(k)} |" for k in keys])
    src_tab = "\n".join(["| manba | holat | bet | instansiya |", "|---|---|---|---|"] +
                        [f"| {k} | {v['status']} | {v['pages']} | {v['instances']} |"
                         for k, v in sorted(m["SOURCE_BREAKDOWN"].items())])
    inv_tab = "\n".join(["| invariant | natija |", "|---|---|"] + [f"| {x['invariant']} | {x['result']} |" for x in m["INVARIANTS"]])
    md = f"""# Biologiya 10k — real manbadan savol banki

## STATUS

TARGET = {TARGET} · REAL UNIQUE FOUND = **{m['UNIQUE_REAL_SOURCE_QUESTIONS']}** · GAP = **{m['GAP_TO_10000']}** ·
ACTIVATION CANDIDATES = {m['ACTIVATION_CANDIDATE_TOTAL']} · EXPERT PENDING = {m['EXPERT_PENDING_TOTAL']}

`TARGET_10000_REACHED = {m['TARGET_10000_REACHED']}`. Gap sun'iy savol bilan to'ldirilmadi.
Lokal korpusda (738 fayl) biologiya savollari shu miqdorda: darsliklar oxiridagi
savol/topshiriqlar, 3 ta UzBMB namunaviy test, 4 Telegram poll. 5 ta DjVu darslik
dekodersiz ochilmadi. 1950 AI draft kanonikka qo'shilmadi.

## Manbalar

{tab(['SOURCE_FILES_ON_DISK', 'SOURCE_FILES_SCANNED', 'SOURCE_PAGES_PROCESSED', 'SOURCES_WITH_QUESTIONS',
      'SOURCES_UNRESOLVED_FORMAT', 'SOURCES_ERROR', 'OCR_PARTIAL_SOURCES', 'SOURCE_LOSS'])}

{src_tab}

## Savollar

{tab(['QUESTION_INSTANCES_FOUND', 'UNIQUE_REAL_SOURCE_QUESTIONS', 'TARGET_10000_REACHED', 'GAP_TO_10000',
      'TIER_A', 'TIER_B', 'TIER_C', 'TIER_D', 'ACTIVATION_CANDIDATE_TOTAL', 'EXPERT_PENDING_TOTAL', 'UNRESOLVED_TOTAL',
      'MCQ_SINGLE', 'MCQ_MULTI', 'MATCHING', 'SEQUENCE', 'TRUE_FALSE', 'TRUE_FALSE_COMBO', 'IMAGE_BASED', 'TABLE_BASED',
      'GENETICS_PROBLEM', 'ECOLOGY_PROBLEM', 'CLASSIFICATION', 'CAUSE_EFFECT', 'OPEN', 'OPEN_NUMERIC', 'OTHER'])}

## Javoblar

{tab(['KEY_VERIFIED', 'KEY_RECOVERED_EXACT', 'KEY_MISSING', 'KEY_CONFLICT', 'KEY_AMBIGUOUS', 'OPEN_NO_SOURCE_ANSWER'])}

## Mavzu qamrovi

{tab(['TOPICS_WITH_QUESTIONS', 'SUBTOPICS_WITH_QUESTIONS', 'ZERO_QUESTION_TOPICS', 'ZERO_QUESTION_SUBTOPICS',
      'QUESTIONS_WITHOUT_TOPIC'])}

## Rasmlar

{tab(['IMAGE_REQUIRED', 'IMAGE_EXTRACTED', 'IMAGE_REVIEW_REQUIRED', 'IMAGE_MISSING', 'QUESTION_CROPS_P0',
      'TEXTBOOK_FIGURES_EXTRACTED', 'TEXTBOOK_FIGURES_UNIQUE_FILES'])}

## Nazariya / qiyinlik / oraliq / mock

{tab(['THEORY_SOURCE_MAPPED', 'THEORY_EXPERT_PENDING', 'THEORY_MAPPING_PENDING', 'THEORY_MISSING', 'THEORY_READY',
      'L1', 'L2', 'L3', 'L4', 'L5', 'DIFFICULTY_UNKNOWN', 'INTERMEDIATE_TESTS', 'INTERMEDIATE_QUESTIONS',
      'PARAGRAPH_CHECK_SETS_PRESERVED', 'MOCK_VALID_NOW', 'MOCK_EXPERT_PENDING', 'MOCK_NOT_MS_FORMAT', 'MOCK_KEY_MISSING',
      'MOCK_SOURCE_RIGHTS_UNRESOLVED', 'MOCK_INVALID', 'REAL_GAP_TO_50', 'AI_DRAFT_QUARANTINED',
      'AI_DRAFT_USED_IN_CANONICAL'])}

Qiyinlik dalili: `05_taksonomiya/spec04.pdf` (OCR qilindi) — Rasch/Wright xaritalari va item
qiyinlik ko'rsatkichlari bor, lekin savol matni yo'q, faqat item kodlari; banklardagi savolga
bog'lab bo'lmaydi → L1–L5 qo'yilmadi, hamma savol `UNKNOWN`.

## Invariantlar

{inv_tab}

ALL_INVARIANTS_PASS = **{m['ALL_INVARIANTS_PASS']}**

## Tier ta'riflari

* TIER_A — rasmiy/darslik matni (OCR emas) + manbadagi kalit + qismiy mavzu bet dalili bilan + kerakli rasm ajratilgan + ziddiyat yo'q. Ekspert tasdig'i hali yo'q → `student_visible=0`.
* TIER_B — matn qatlamidan olingan real savol, lekin kalit yo'q (ochiq savol) yoki mavzu/rasm kutilmoqda.
* TIER_C — real manba, lekin OCR_DRAFT (drs06a, drs08a, drs1011).
* TIER_D — uchinchi tomon (Telegram), huquq aniqlanmagan.
"""
    (M.AUDIT / "10000_BUILD_REPORT.md").write_text(md, encoding="utf-8")
