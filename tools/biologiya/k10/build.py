# -*- coding: utf-8 -*-
"""Biologiya 10k — real manbadan savol banki (maksimal, to'qimasiz).

    venv/Scripts/python.exe -m tools.biologiya.k10.build            # hamma pass
    venv/Scripts/python.exe -m tools.biologiya.k10.build --no-images

Manba (`fanlar/biologiya`) faqat o'qiladi. Kesh: generated/biology/cache,
checkpoint: runtime/biology_10000_checkpoint.json. Chiqish: audit/biologiya/10000_*.

Qoidalar: AI draft kanonikka kirmaydi; variant/kalit/rasm/daraja to'qilmaydi;
OCR hech qachon avtomatik SOURCE_VERIFIED bo'lmaydi; dublikat unique sonni oshirmaydi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import traceback
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from tools.biologiya.k10 import extract as X
from tools.biologiya.overnight import manba as M

AUDIT = M.AUDIT
CACHE = X.GEN / "cache"
CKPT = M.ILDIZ / "runtime" / "biology_10000_checkpoint.json"
TARGET = 10000
PRIORITY = {"A": 1, "B": 2, "C": 3, "D": 4}
NEG = re.compile(r"\b(emas|yo.q|noto.g.ri|xos emas)\b", re.I)
from difflib import SequenceMatcher  # noqa: E402


# ================================================================== yordamchi
def rcsv(nom: str) -> list[dict]:
    with open(AUDIT / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def wcsv(nom: str, rows: list[dict], cols: list[str]) -> None:
    AUDIT.mkdir(parents=True, exist_ok=True)
    with open(AUDIT / nom, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in cols})


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def tok(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-zа-яёқғўҳ0-9]+", M.norm(s)) if len(w) >= 3]


def checkpoint(state: dict) -> None:
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    state["timestamp"] = datetime.now().isoformat(timespec="seconds")
    tmp = CKPT.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(CKPT)


# ================================================================== PASS 1/2/7 — manbalar
def run_sources(inv: list[dict], force: bool = False) -> tuple[dict, list[dict]]:
    CACHE.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict] = {}
    log = []
    state = json.loads(CKPT.read_text(encoding="utf-8")) if CKPT.exists() else {}
    state.setdefault("errors", [])
    queue = [r for r in inv if r["path"].startswith("fanlar/biologiya/")]
    state["remaining_queue"] = [r["source_id"] for r in queue]
    for r in queue:
        h = X.handler_for(r)
        entry = {"source_id": r["source_id"], "path": r["path"], "handler": h or "NONE", "status": "",
                 "pages_processed": 0, "instances": 0, "note": ""}
        if h is None:
            if r["source_type"].startswith("AI_"):
                entry.update(status="AI_EXCLUDED", note="AI draft — kanonik manba emas (§5)")
            elif r["format"] in ("png", "jpg", "jpeg"):
                entry.update(status="SCANNED_NO_QUESTIONS", note="OCR sahifa rasmi (hosila), savol matni OCR json'da")
            elif r["format"] in ("json", "jsonl", "xlsx", "md", "sha256", "gitkeep", "none"):
                entry.update(status="SCANNED_DERIVED_NO_NEW_SOURCE",
                             note="hosila hisobot/metadata; savollari asl manbadan (nmt/AI) olingan — qayta sanalmaydi")
            else:
                entry.update(status="SCANNED_NO_HANDLER")
            results[r["source_id"]] = {**entry, "instances": []}
            log.append(entry)
            continue
        ck = CACHE / f"{r['source_id']}.json"
        extra_sig = ""
        if h == "TEXTBOOK_SCAN":                 # OCR o'sib borayotgan bo'lishi mumkin
            kod = Path(r["path"]).stem
            n_new = len(list((X.OCR_NEW / kod).glob("p*.json"))) if (X.OCR_NEW / kod).exists() else 0
            extra_sig = f"ocr{n_new}"
        sig = f"{r['sha256']}|{X.VERSION}|{extra_sig}"
        res = None
        if ck.exists() and not force:
            c = json.loads(ck.read_text(encoding="utf-8"))
            if c.get("sig") == sig:
                res = c["res"]
        if res is None:
            t0 = time.time()
            try:
                res = X.HANDLERS[h](r)
            except Exception as e:                               # §30: bitta fayl — butun ish emas
                res = {"pages_processed": 0, "instances": [], "status": "ERROR",
                       "note": repr(e)[:200], "tb": traceback.format_exc()[-600:]}
                state["errors"].append({"source_id": r["source_id"], "path": r["path"], "error": repr(e)[:200]})
            res["seconds"] = round(time.time() - t0, 1)
            ck.write_text(json.dumps({"sig": sig, "res": res}, ensure_ascii=False), encoding="utf-8")
        entry.update(status=res.get("status", ""), pages_processed=res.get("pages_processed", 0),
                     instances=len(res.get("instances", [])), note=res.get("note", ""))
        results[r["source_id"]] = {**entry, "instances": res.get("instances", []), "res": res}
        log.append(entry)
        state["remaining_queue"] = [x for x in state["remaining_queue"] if x != r["source_id"]]
        state["sources_scanned"] = len(log)
        state["pages_processed"] = sum(e["pages_processed"] for e in log)
        state["question_instances"] = sum(e["instances"] for e in log)
        checkpoint(state)
    return results, log


# ================================================================== turlar
GEN_RX = re.compile(r"(genotip|fenotip|allel|duragay|chatishtir|gomozigot|geterozigot|irsiylan|morganid|"
                    r"autosoma|epista|komplementar|letal|F1|F2|dominant|retsessiv)", re.I)
ECO_RX = re.compile(r"(populyatsiya|populatsiya|ekologik piramida|biomassa|zichlig|trofik|produtsent|konsument)", re.I)
IMG_RX = re.compile(r"(\d{1,3}\s*[-–]\s*rasm|rasmda|rasmdan|rasmga|rasmni|diagramma|sxema|shajara|grafik|tasvirlangan)", re.I)
TAB_RX = re.compile(r"jadval", re.I)
NUM_RX = re.compile(r"(hisoblang|necha|nechta|miqdorini|sonini|massasini|\d+\s*%|\bkJ\b|\bnm\b)", re.I)
COMBO = re.compile(r"^\s*\d+(\s*,\s*\d+)+\s*$")
MATCHV = re.compile(r"^\s*(?:[a-dI]{1,3}\s*[-–−]\s*\d|[a-d]\s*[-–−])", re.I)


def qtype(i: dict) -> str:
    k = i["kind"]
    t = i["question_text_original"]
    opts = list((i.get("options") or {}).values())
    if k == "MATCHING":
        return "MATCHING"
    if k == "SEQUENCE":
        return "SEQUENCE"
    if k == "SHARED_SCALE":
        return "OTHER"
    if k == "TEST" and opts:
        if all(MATCHV.match(o) for o in opts):
            return "MATCHING"
        if all(COMBO.match(o) for o in opts):
            return "SEQUENCE" if re.search(r"(ketma-?ketlig|tartib)", t, re.I) else "TRUE_FALSE_COMBO"
        if IMG_RX.search(t):
            return "IMAGE_BASED"
        if TAB_RX.search(t):
            return "TABLE_BASED"
        if GEN_RX.search(t) and NUM_RX.search(t):
            return "GENETICS_PROBLEM"
        return "MCQ_SINGLE"
    # ochiq
    if GEN_RX.search(t) and (NUM_RX.search(t) or re.search(r"chatishtir", t, re.I)):
        return "GENETICS_PROBLEM"
    if ECO_RX.search(t) and NUM_RX.search(t) and re.search(r"\d", t):
        return "ECOLOGY_PROBLEM"
    if re.search(r"\d", t) and re.search(r"(hisoblang|aniqlang|toping)", t, re.I) and NUM_RX.search(t):
        return "OPEN_NUMERIC"
    if IMG_RX.search(t):
        return "IMAGE_BASED"
    if TAB_RX.search(t):
        return "TABLE_BASED"
    if re.search(r"(guruhlarga|tasniflang|klassifikatsiya|sinflang)", t, re.I):
        return "CLASSIFICATION"
    if re.search(r"(nima uchun|nega\b|sababi|sabab)", t, re.I):
        return "CAUSE_EFFECT"
    if re.search(r"to.g.rimi yoki noto.g.ri|to.g.ri yoki noto.g.ri", t, re.I):
        return "TRUE_FALSE"
    return "OPEN"


OPEN_TYPES = {"OPEN", "OPEN_NUMERIC", "CAUSE_EFFECT", "CLASSIFICATION", "TRUE_FALSE", "ECOLOGY_PROBLEM"}


def key_status(i: dict, t: str) -> str:
    k = i.get("source_correct_key", "")
    opts = i.get("options") or {}
    if i["kind"] in ("MATCHING", "SEQUENCE"):
        if not k:
            return "KEY_MISSING"
        pairs = dict(x.split("-", 1) for x in k.split(", ") if "-" in x)
        right = i.get("right") or {}
        if pairs and set(pairs) == set(opts) and (not right or set(pairs.values()) <= set(right)):
            return "KEY_VERIFIED"
        return "KEY_AMBIGUOUS"
    if k:
        return "KEY_VERIFIED" if k in opts else "KEY_AMBIGUOUS"
    if not opts:
        return "OPEN_NO_SOURCE_ANSWER"
    return "KEY_MISSING"


# ================================================================== xaritalash (PASS 5)
class Mapper:
    def __init__(self):
        self.tax = {r["topic_id"]: r for r in rcsv("TAXONOMY_FINAL.csv")}
        self.units = defaultdict(list)            # book -> [(start,end,subtopic)]
        for t in rcsv("THEORY_FINAL.csv"):
            if t["source_id"] and t["content_status"] in ("EXPERT_REVIEW", "MAPPING_PENDING"):
                self.units[t["source_id"]].append((int(t["source_page_start"]), int(t["source_page_end"]),
                                                   t["subtopic_id"], t["content_status"]))
        self.sub_names = {k: v for k, v in self.tax.items() if v["level"] == "qismiy"}
        self.agent = {}
        eq = M.manba_ildizi() / "05_taksonomiya" / "_ekspert_qarorlar.json"
        if eq.exists():
            for x in json.loads(eq.read_text(encoding="utf-8")).get("qarorlar", []):
                self.agent[x["question_id"]] = x

    def map(self, book: str, page, section: str, nmt_key: str | None) -> dict:
        out = {"topic_id": "", "subtopic_id": "", "taxonomy_section": "", "mapping_status": "NO_MAPPING",
               "mapping_evidence": "", "mapping_candidates": ""}
        if nmt_key and nmt_key in self.agent:
            a = self.agent[nmt_key]
            out.update(mapping_status="MAPPING_PENDING",
                       mapping_candidates=f"{a.get('agent_subtopic_id')} (agent taklifi, ekspert yo'q)",
                       mapping_evidence="_ekspert_qarorlar.json AGENT_PROPOSED")
            return out
        try:
            p = int(page)
        except (TypeError, ValueError):
            return out
        cands = sorted({s for (a, b, s, st) in self.units.get(book, []) if a <= p <= b})
        if not cands:
            cands = sorted({s for (a, b, s, st) in self.units.get(book, []) if a <= p - 1 <= b})
            ev_extra = " (oldingi bet)"
        else:
            ev_extra = ""
        if len(cands) == 1:
            s = cands[0]
            out.update(topic_id=s.rsplit(".", 1)[0], subtopic_id=s, taxonomy_section=s[:3],
                       mapping_status="STRONG_SOURCE_MAPPING",
                       mapping_evidence=f"{book} p{p}{ev_extra} ∈ nazariya birligi bet oralig'i (THEORY_FINAL; mapping ekspert kutadi)")
            return out
        if cands:
            topics = sorted({c.rsplit(".", 1)[0] for c in cands})
            out["mapping_candidates"] = " ".join(cands)
            if len(topics) == 1:
                out.update(topic_id=topics[0], taxonomy_section=topics[0][:3], mapping_status="MAPPING_PENDING",
                           mapping_evidence=f"{book} p{p}: bir mavzuning {len(cands)} qismiy birligi — qismiy aniq emas")
            else:
                out.update(mapping_status="MAPPING_PENDING",
                           mapping_evidence=f"{book} p{p}: {len(topics)} mavzuga to'g'ri keladi")
            return out
        # paragraf sarlavhasi bo'yicha nomzod (faqat nomzod, kanonik emas)
        if section:
            sw = set(w[:6] for w in M.sozlar(section, 5))
            best, score = None, 0.0
            for sid, r in self.sub_names.items():
                nw = set(w[:6] for w in M.sozlar(r["topic_name"], 5))
                if nw and sw:
                    j = len(nw & sw) / len(nw | sw)
                    if j > score:
                        best, score = sid, j
            if best and score >= 0.34:
                out.update(mapping_status="MAPPING_PENDING", mapping_candidates=f"{best} (sarlavha so'zlari J={score:.2f})",
                           mapping_evidence="§ sarlavhasi ↔ taksonomiya nomi (keyword — publish uchun yetarli emas)")
        return out


# ================================================================== dublikat (PASS 6)
def content_key(i: dict) -> str:
    opts = sorted(M.norm(v) for v in (i.get("options") or {}).values())
    right = sorted(M.norm(v) for v in (i.get("right") or {}).values())
    return sha(M.norm(i["question_text_original"]) + "||" + "|".join(opts) + "||" + "|".join(right))


def group_duplicates(inst: list[dict]) -> tuple[dict, list[dict]]:
    """instance_id -> group_id. Exact hash + near (token Jaccard >= 0.85, rare-token blocking)."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    by_hash = defaultdict(list)
    for i in inst:
        parent[i["instance_id"]] = i["instance_id"]
        by_hash[i["content_hash"]].append(i["instance_id"])
    pairs = []
    for h, ids in by_hash.items():
        for x in ids[1:]:
            union(ids[0], x)
            pairs.append((ids[0], x, 1.0, "EXACT"))
    # near
    toks = {i["instance_id"]: set(tok(i["question_text_original"] + " " + " ".join((i.get("options") or {}).values())))
            for i in inst}
    stems = {k: {t[:5] for t in v} for k, v in toks.items()}
    full = {i["instance_id"]: M.norm(i["question_text_original"] + " " + " ".join((i.get("options") or {}).values()))
            for i in inst}
    toks = stems
    df = Counter(t for s in toks.values() for t in s)
    blocks = defaultdict(list)
    kind = {i["instance_id"]: ("OPEN" if not i.get("options") else "CLOSED") for i in inst}
    for iid, s in toks.items():
        rare = sorted(s, key=lambda t: (df[t], t))[:3]
        for t in rare:
            blocks[(kind[iid], t)].append(iid)
    seen = set()
    for key, ids in blocks.items():
        if len(ids) > 300:
            continue
        for a_i in range(len(ids)):
            for b_i in range(a_i + 1, len(ids)):
                a, b = ids[a_i], ids[b_i]
                if (a, b) in seen or find(a) == find(b):
                    continue
                seen.add((a, b))
                sa, sb = stems[a], stems[b]
                if not sa or not sb:
                    continue
                if NEG.search(full[a]) is not None and NEG.search(full[b]) is None or \
                        NEG.search(full[a]) is None and NEG.search(full[b]) is not None:
                    continue                                   # «xos» ≠ «xos emas»
                j = len(sa & sb) / len(sa | sb)
                r = 0.0
                if j < 0.85 and j >= 0.5 and abs(len(full[a]) - len(full[b])) < 0.2 * max(len(full[a]), len(full[b])):
                    r = SequenceMatcher(None, full[a], full[b]).ratio()
                if j >= 0.85 or r >= 0.93:
                    union(a, b)
                    pairs.append((a, b, round(max(j, r), 3), "NEAR"))
    gid = {x: find(x) for x in parent}
    return gid, [{"a": a, "b": b, "sim": s, "kind": k} for a, b, s, k in pairs]


# ================================================================== asosiy
def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-images", action="store_true")
    a = ap.parse_args(argv)
    src = M.manba_ildizi()
    assert src, "fanlar/biologiya topilmadi"
    inv = rcsv("SOURCE_INVENTORY.csv")
    inv_by = {r["source_id"]: r for r in inv}

    # PASS 1/2/7
    results, log = run_sources(inv, force=a.force)

    # instansiyalar
    mapper = Mapper()
    inst: list[dict] = []
    for sid, res in results.items():
        r = inv_by[sid]
        book = Path(r["path"]).stem
        for k, i in enumerate(res.get("instances", []), 1):
            i = dict(i)
            i["instance_id"] = f"BIO-I-{sid[7:]}-{k:04d}"
            i["source_id"] = sid
            i["source_path"] = r["path"]
            i["source_hash"] = r["sha256"]
            i["source_level"] = r["source_level"]
            i["book"] = r["title"] or book
            i["edition"] = r["edition"]
            i["year"] = r["year"]
            i["book_code"] = book
            i["question_type"] = qtype(i)
            i["key_status"] = key_status(i, i["question_type"])
            nmt_key = None
            if book in ("nmt01", "nmt02", "nmt04"):
                nmt_key = f"{book.upper()}-Q{int(i['source_question_no']):02d}"
            i.update(mapper.map(book, i["source_page"], i.get("source_section", ""), nmt_key))
            i["content_hash"] = content_key(i)
            inst.append(i)

    # PASS 3 — kalit tiklash (nmt01/nmt04)
    recovery = key_recovery(inst, src)
    rec_by = {r["instance_id"]: r for r in recovery}
    for i in inst:
        rr = rec_by.get(i["instance_id"])
        if rr and rr["result"] == "KEY_RECOVERED_EXACT":
            i["key_status"] = "KEY_RECOVERED_EXACT"

    # PASS 4 — rasmlar
    img_rows, qimg = ([], {}) if a.no_images else images_pass(inst, src, inv)
    for i in inst:
        i["image_required"] = 1 if (i["question_type"] == "IMAGE_BASED" or IMG_RX.search(i["question_text_original"])) else 0
        q = qimg.get(i["instance_id"])
        i["image_path"] = q["path"] if q else ""
        i["image_page"] = q.get("page", "") if q else ""
        i["image_status"] = (q["status"] if q else ("IMAGE_MISSING" if i["image_required"] else ""))
        if i["image_required"] and not q:
            i["image_status"] = "IMAGE_MAPPING_PENDING" if i["verification_status"] == "OCR_DRAFT" else "IMAGE_MISSING"
        i["diagram_required"] = 1 if re.search(r"(diagramma|sxema|grafik|shajara)", i["question_text_original"], re.I) else 0

    # PASS 6 — dublikat
    gid, dup_pairs = group_duplicates(inst)
    groups = defaultdict(list)
    for i in inst:
        i["group_id"] = gid[i["instance_id"]]
        groups[i["group_id"]].append(i)

    uniq = build_unique(groups)
    # PASS 8 — sifat / tier
    for u in uniq:
        tier_of(u)

    write_outputs(inst, uniq, log, recovery, img_rows, dup_pairs, groups, src, results)
    return 0


def key_recovery(inst: list[dict], src: Path) -> list[dict]:
    """nmt01/nmt04 kalitlarini boshqa lokal manbalarda aniq matn bo'yicha qidirish."""
    targets = [i for i in inst if i["book_code"] in ("nmt01", "nmt04") and i["key_status"] in ("KEY_MISSING",)]
    corpora: list[tuple[str, str]] = []
    root = src.parents[1]
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if "/03_test_baza/" in rel or "/06_nazariya/" in rel or p.stem in ("nmt01", "nmt04"):
            continue
        try:
            if p.suffix == ".pdf":
                txt = "\n".join(M.pdf_betlar(str(p)))
            elif p.suffix in (".html", ".json", ".md", ".txt", ".csv"):
                txt = p.read_text(encoding="utf-8", errors="replace")
                if rel.endswith("04_mock/_mock_savollar.json"):
                    continue                                   # nmt01 ning o'z hosilasi (kalitsiz)
            elif p.suffix == ".xlsx":
                import openpyxl
                wb = openpyxl.load_workbook(p, read_only=True)
                txt = "\n".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True)
                                for c in row if c)
                wb.close()
            else:
                continue
        except Exception:
            continue
        corpora.append((rel, M.norm(txt)))
    ocr = X.OCR_NEW
    if ocr.exists():
        for p in ocr.rglob("p*.json"):
            r = json.loads(p.read_text(encoding="utf-8"))
            corpora.append((p.relative_to(M.ILDIZ).as_posix(), M.norm(" ".join(b["ocr_text"] for b in r["bloklar"]))))
    out = []
    for i in targets:
        stem = M.norm(i["question_text_original"])
        frag = stem[10:70] if len(stem) > 80 else stem[:50]
        hits = [rel for rel, t in corpora if frag and frag in t]
        out.append({"instance_id": i["instance_id"], "source": i["source_path"], "question_no": i["source_question_no"],
                    "search_fragment": frag, "corpora_searched": len(corpora),
                    "hits": " ; ".join(hits[:5]), "result": "KEY_MISSING" if not hits else "MATCH_WITHOUT_KEY",
                    "note": "aniq matn boshqa manbada topilmadi" if not hits else
                    "matn boshqa hosila faylda bor, lekin kalit yo'q"})
    return out


def images_pass(inst: list[dict], src: Path, inv: list[dict]):
    from tools.biologiya.k10 import images as IM
    rows, qimg = [], {}
    root = src.parents[1]
    # P0: rasmiy savollar
    by_book = defaultdict(list)
    for i in inst:
        if i["book_code"] in ("nmt01", "nmt02", "nmt04"):
            by_book[i["book_code"]].append(i)
    for book, lst in by_book.items():
        lst.sort(key=lambda x: int(x["source_question_no"]))
        pdf = src / "04_mock" / f"{book}.pdf"
        for k, i in enumerate(lst):
            if not (IMG_RX.search(i["question_text_original"]) or i["question_type"] == "IMAGE_BASED"):
                continue
            nxt = lst[k + 1]["question_text_original"] if k + 1 < len(lst) else None
            try:
                r = IM.crop_question(pdf, int(i["source_page"]), i["question_text_original"], nxt, i["instance_id"])
            except Exception as e:
                r = {"status": "IMAGE_MAPPING_PENDING", "note": repr(e)[:120]}
            r.update(image_id=f"BIO-IMG-Q-{i['instance_id'][6:]}", source_id=i["source_id"], page=i["source_page"],
                     kind="QUESTION_CROP", ref=i["instance_id"], caption="(savol hududi kesimi)")
            rows.append(r)
            if r.get("path"):
                qimg[i["instance_id"]] = r
    # darslik ichki rasmlari
    cap_index = defaultdict(list)
    for r in inv:
        if r["source_type"] == "TEXTBOOK" and r["path"].endswith(".pdf") and Path(r["path"]).stem not in ("drs06a", "drs08a"):
            book = Path(r["path"]).stem
            try:
                emb = IM.embedded_images(root / r["path"], book)
            except Exception as e:
                rows.append({"image_id": "", "source_id": r["source_id"], "status": "EXTRACT_ERROR", "note": repr(e)[:120]})
                continue
            for k, e in enumerate(emb, 1):
                e["image_id"] = f"BIO-IMG-{book}-{e['page']:03d}-{k:03d}"
                e["kind"] = "TEXTBOOK_FIGURE"
                e["ref"] = ""
                e["book"] = book
                rows.append(e)
                if e.get("caption_status") == "CAPTION_SINGLE_ON_PAGE":
                    n = e["caption_numbers"]
                    cap_index[(book, n)].append(e)
    # darslik savollaridagi «N-rasm» → rasm
    for i in inst:
        if i["image_required"] if "image_required" in i else False:
            pass
        m = re.search(r"(\d{1,3})\s*(?:va\s*\d{1,3}\s*)?[-–]\s*rasm", i["question_text_original"])
        if m and i["instance_id"] not in qimg:
            hits = cap_index.get((i["book_code"], m.group(1)), [])
            if len(hits) == 1:
                h = hits[0]
                qimg[i["instance_id"]] = {"path": h["path"], "page": h["page"], "status": "EXTRACTED_REVIEW_REQUIRED",
                                          "image_id": h["image_id"]}
    return rows, qimg


def build_unique(groups: dict) -> list[dict]:
    uniq = []
    for g, members in groups.items():
        members.sort(key=lambda x: (PRIORITY.get(x["source_level"], 9),
                                    0 if x["verification_status"] == "SOURCE_TEXT_EXTRACTED" else 1,
                                    x["source_path"], str(x["source_page"])))
        rep = members[0]
        srcs = sorted({m["source_path"] for m in members})
        keys = {m["source_correct_key"] for m in members if m["key_status"] in ("KEY_VERIFIED", "KEY_RECOVERED_EXACT")}
        # kalit tekshiruvi — variant matni bo'yicha (tartib farq qilishi mumkin)
        key_texts = set()
        for m in members:
            if m["key_status"] == "KEY_VERIFIED" and m.get("options") and m["source_correct_key"] in m["options"]:
                key_texts.add(M.norm(m["options"][m["source_correct_key"]]))
        if len(key_texts) > 1:
            ks = "KEY_CONFLICT"
        elif any(m["key_status"] == "KEY_VERIFIED" for m in members):
            ks = "KEY_VERIFIED"
        elif any(m["key_status"] == "KEY_RECOVERED_EXACT" for m in members):
            ks = "KEY_RECOVERED_EXACT"
        elif any(m["key_status"] == "KEY_AMBIGUOUS" for m in members):
            ks = "KEY_AMBIGUOUS"
        elif rep["key_status"] == "OPEN_NO_SOURCE_ANSWER":
            ks = "OPEN_NO_SOURCE_ANSWER"
        else:
            ks = "KEY_MISSING"
        exact = len({m["content_hash"] for m in members}) == 1
        if len(srcs) == 1:
            cross = "SINGLE_SOURCE"
        elif ks == "KEY_CONFLICT":
            cross = "MULTI_SOURCE_CONFLICT"
        elif exact:
            cross = "MULTI_SOURCE_CONFIRMED"
        else:
            cross = "AMBIGUOUS"
        # xarita: eng kuchli a'zo
        order = {"EXACT_SOURCE_MAPPING": 0, "STRONG_SOURCE_MAPPING": 1, "MAPPING_PENDING": 2, "NO_MAPPING": 3}
        best = sorted(members, key=lambda m: (order[m["mapping_status"]], 0 if m["topic_id"] else 1))[0]
        subs = {m["subtopic_id"] for m in members if m["mapping_status"] == "STRONG_SOURCE_MAPPING"}
        mapping = dict((k, best[k]) for k in ("topic_id", "subtopic_id", "taxonomy_section", "mapping_status",
                                              "mapping_evidence", "mapping_candidates"))
        mapping["mapping_book"] = best["book_code"]
        mapping["mapping_page"] = best["source_page"]
        if len(subs) > 1:
            mapping.update(subtopic_id="", mapping_status="MAPPING_PENDING",
                           mapping_evidence="a'zolar turli qismiy mavzuga: " + " ".join(sorted(subs)))
            tops = {s.rsplit(".", 1)[0] for s in subs}
            mapping["topic_id"] = tops.pop() if len(tops) == 1 else ""
        img = next((m for m in members if m.get("image_path")), None)
        u = {
            "question_id": "BIO-Q-" + rep["content_hash"][:12],
            "group_id": g, "instances": len(members), "source_count": len(srcs), "sources": " ; ".join(srcs),
            "member_instance_ids": " ".join(m["instance_id"] for m in members),
            "cross_source_status": cross,
            **{k: rep.get(k, "") for k in ("source_id", "source_path", "source_hash", "source_level", "book", "edition",
                                            "year", "book_code", "source_page", "source_question_no", "source_section",
                                            "question_type", "question_text_original", "explanation",
                                            "source_quote_reference", "extraction_method", "verification_status",
                                            "content_hash")},
            **mapping,
            "options_json": json.dumps(rep.get("options") or {}, ensure_ascii=False),
            "right_json": json.dumps(rep.get("right") or {}, ensure_ascii=False) if rep.get("right") else "",
            "option_letters": ",".join((rep.get("options") or {}).keys()),
            "source_correct_key": next((m["source_correct_key"] for m in members
                                        if m["key_status"] == "KEY_VERIFIED"), rep.get("source_correct_key", "")),
            "key_evidence": next((m["key_evidence"] for m in members if m["key_status"] == "KEY_VERIFIED"),
                                 rep.get("key_evidence", "")),
            "key_status": ks, "open_answer": "",
            "image_required": max(m.get("image_required", 0) for m in members),
            "image_path": img["image_path"] if img else "", "image_page": img["image_page"] if img else "",
            "image_status": img["image_status"] if img else next((m["image_status"] for m in members
                                                                   if m.get("image_status")), ""),
            "diagram_required": max(m.get("diagram_required", 0) for m in members),
            "difficulty_source": "", "difficulty_level_5": "UNKNOWN",
            "flags": " ".join(sorted({f for m in members for f in m.get("flags", [])})),
            "expert_status": "EXPERT_PENDING", "student_visible": 0, "expert_approved": 0,
            "ai_computed_check": "",
        }
        opts = list((rep.get("options") or {}).items())
        for idx, col in enumerate(["option_a", "option_b", "option_c", "option_d", "option_e"]):
            u[col] = opts[idx][1] if idx < len(opts) else ""
        uniq.append(u)
    uniq.sort(key=lambda u: (u["source_path"], str(u["source_page"]).zfill(4), u["question_id"]))
    return uniq


def tier_of(u: dict) -> None:
    lvl = u["source_level"]
    ocr = u["verification_status"] == "OCR_DRAFT"
    mapped = u["mapping_status"] in ("EXACT_SOURCE_MAPPING", "STRONG_SOURCE_MAPPING")
    key_ok = u["key_status"] in ("KEY_VERIFIED", "KEY_RECOVERED_EXACT")
    img_ok = (not u["image_required"]) or bool(u["image_path"])
    letters = [x for x in u["option_letters"].split(",") if x]
    complete = bool(u["question_text_original"].strip()) and (not letters or len(letters) >= 2)
    conflict = u["cross_source_status"] == "MULTI_SOURCE_CONFLICT" or u["key_status"] == "KEY_CONFLICT"
    blockers = []
    if lvl in ("A", "B") and not ocr and key_ok and mapped and img_ok and complete and not conflict:
        tier = "TIER_A"
    elif lvl in ("A", "B") and not ocr:
        tier = "TIER_B"
    elif lvl in ("A", "B", "C"):
        tier = "TIER_C"
    else:
        tier = "TIER_D"
    if not key_ok:
        blockers.append(u["key_status"])
    if not mapped:
        blockers.append(u["mapping_status"])
    if not img_ok:
        blockers.append("IMAGE_REQUIRED_NOT_EXTRACTED")
    if ocr:
        blockers.append("OCR_DRAFT")
    if conflict:
        blockers.append("SOURCE_CONFLICT")
    if lvl == "D":
        blockers.append("SOURCE_RIGHTS_UNRESOLVED")
    u["tier"] = tier
    u["activation_candidate"] = 1 if tier == "TIER_A" else 0
    u["activation_blockers"] = " ".join(blockers)
    u["status"] = ("ACTIVATION_CANDIDATE_EXPERT_PENDING" if tier == "TIER_A" else
                   "UNRESOLVED" if tier == "TIER_D" else "EXPERT_PENDING")


# ================================================================== chiqishlar
from tools.biologiya.k10 import report as R  # noqa: E402


def write_outputs(inst, uniq, log, recovery, img_rows, dup_pairs, groups, src, results):
    R.write_all(inst, uniq, log, recovery, img_rows, dup_pairs, groups, src, results)


if __name__ == "__main__":
    raise SystemExit(main())
