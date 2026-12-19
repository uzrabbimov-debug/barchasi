# -*- coding: utf-8 -*-
"""BIOLOGIYA FINAL CLEAN BANK — audit → tuzatish → metodik QA → toza staging.

Kirish: audit/biologiya/10000_UNIQUE_QUESTION_BANK.csv (+ instances: variantlar lug'ati).
Har bir tuzatish manbadan (bet, satr, koordinata dalili bilan) va FINAL_CORRECTIONS.csv ga yoziladi.
Hech narsa to'qilmaydi: yangi savol faqat manbadagi, ajratishda yo'qolgan savol (dalil bilan);
kalit faqat manba satridan; AI/diagnostik yechim alohida ustunda va hech qachon SOURCE_KEY emas.

Ishga tushirish:  python -m tools.biologiya.final.build [--no-db]
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.biologiya.final import answers as A
from tools.biologiya.final import formula as F
from tools.biologiya.final import media as MD
from tools.biologiya.final import pages as P
from tools.biologiya.final import textqa as TQ
from tools.biologiya.final import twincol as T
from tools.biologiya.final.crosswalk import X as CROSSWALK
from tools.biologiya.final.mapping import MAPPED, Mapper
from tools.biologiya.final.textqa import clean
from tools.biologiya.overnight import manba as M

AUDIT = M.AUDIT
HERE = Path(__file__).parent
DB = M.ILDIZ / "data" / "rebuild" / "biologiya_final_clean.db"
TEXT_LAYER = {"drs07a", "drs08b", "drs09a", "drs09b", "drs10a", "drs11a", "drs1011"}
OCR_BOOKS = {"drs06a", "drs08a"}
LETTERS = "abdefghijk"
TIER_RANK = {"TIER_A": 0, "TIER_B": 1, "TIER_C": 2, "TIER_D": 3, "": 4}
BUILD_VERSION = "biology-final-clean/1"


def rcsv(nom, base=AUDIT):
    with open(base / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def wcsv(nom, rows, cols):
    with open(AUDIT / nom, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in cols})


def ap(s: str) -> str:
    return re.sub(r"[‘’ʻʼ`´]", "'", s or "")


def nkey(s: str) -> str:
    s = TQ.homoglyph_fix(s or "")[0].lower().replace("\xad", "")
    s = re.sub(r"[‘’'`ʻʼ*^°′“”\"«»]", "", s)
    return re.sub(r"[^\w]", "", s)


def new_id(*parts) -> str:
    return "BIO-Q-" + hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12]


# ====================================================================== kontekst
class Ctx:
    def __init__(self):
        self.corr: list[dict] = []
        self.log: list[str] = []

    def fix(self, q: dict, field: str, new, reason: str, evidence: str, cls: str = "AUTO_FIXED_FROM_SOURCE"):
        old = q.get(field)
        if old == new:
            return
        enc = (lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, (dict, list)) else str(v or ""))
        self.corr.append({
            "correction_id": f"FC-{len(self.corr) + 1:05d}", "question_id": q["question_id"], "field": field,
            "source_file": q["source_path"], "source_hash": q["source_hash"], "page": q["source_page"],
            "question_no": q["source_question_no"], "original": enc(old), "corrected": enc(new),
            "reason": reason, "evidence": evidence, "fix_class": cls})
        q[field] = new
        q["corrections"].append(f"{field}:{cls}")


# ====================================================================== PASS 1 — yuklash
def load() -> list[dict]:
    U = rcsv("10000_UNIQUE_QUESTION_BANK.csv")
    I = {r["instance_id"]: r for r in rcsv("10000_SOURCE_QUESTION_INSTANCES.csv")}
    out = []
    for u in U:
        mem = u["member_instance_ids"].split()
        inst = I[mem[0]]
        opts = json.loads(inst["options_json"] or "{}")
        try:
            right = json.loads(inst["right_json"]) if inst["right_json"].startswith("{") else {}
        except ValueError:
            right = {}
        q = dict(u)
        q.update(origin="BANK_10K", book=u["mapping_book"], text=u["question_text_original"],
                 text_before=u["question_text_original"], options=opts, right=right,
                 source_key=u["source_correct_key"], key_evidence=u["key_evidence"],
                 key_status_before=u["key_status"], tier_before=u["tier"], status_before=u["status"],
                 members=mem, corrections=[], blockers=[], expert_reasons=[], qa={}, duplicate_of="",
                 computed_diagnostic_key="", diagnostic_verdict="", diagnostic_note="",
                 answer_status="", source_answer_excerpt="", excerpt_evidence="",
                 image_ready=False, question_line=None)
        out.append(q)
    return out


def sibling(q: dict, **kw) -> dict:
    """Manbada topilgan, ajratishda yo'qolgan savol uchun yozuv (manba maydonlari qo'shni savoldan)."""
    n = {k: q[k] for k in ("source_id", "source_path", "source_hash", "source_level", "book", "edition", "year",
                           "mapping_book", "extraction_method", "verification_status", "cross_source_status",
                           "sources")}
    n.update(origin="RECOVERED_FROM_SOURCE", instances="0", source_count="1", member_instance_ids="", members=[],
             tier="", tier_before="", status_before="", key_status_before="", source_correct_key="",
             source_section="", taxonomy_section="", topic_id="", subtopic_id="", mapping_status="",
             mapping_evidence="", mapping_candidates="", right_json="", open_answer="", explanation="",
             source_quote_reference="", image_required="0", image_path="", image_page="", image_status="",
             diagram_required="0", difficulty_source="", difficulty_level_5="UNKNOWN", flags="",
             ai_computed_check="", student_visible="0", expert_approved="0", options={}, right={},
             source_key="", key_evidence="", corrections=[], blockers=[], expert_reasons=[], qa={},
             duplicate_of="", computed_diagnostic_key="", diagnostic_verdict="", diagnostic_note="",
             answer_status="", source_answer_excerpt="", excerpt_evidence="", image_ready=False,
             question_line=None, text_before="", activation_blockers="", expert_status="", status="",
             activation_candidate="0", content_hash="")
    n.update(kw)
    n["question_text_original"] = n["text"]
    n["mapping_page"] = n["source_page"]
    return n


# ====================================================================== PASS 2 — matn QA
SOFT_CACHE: dict = {}


def soft_pairs(kod: str) -> list[tuple[str, str]]:
    """Kitobdagi «so‘z­» (yumshoq defis) + keyingi satr boshi juftlari."""
    if kod not in SOFT_CACHE:
        pairs = set()
        for pg, lines in P.page_lines(kod).items():
            for i, s in enumerate(lines[:-1]):
                if s.rstrip().endswith("\xad"):
                    a = re.findall(r"[\w‘’'ʻʼ]+", s.rstrip()[:-1])
                    b = re.findall(r"[\w‘’'ʻʼ]+", lines[i + 1])
                    if a and b:
                        pairs.add((a[-1], b[0]))
        SOFT_CACHE[kod] = sorted(pairs)
    return SOFT_CACHE[kod]


ETH_COUNT: dict[str, int] = {}


def pass_text(qs: list[dict], ctx: Ctx, rec: TQ.Recover) -> list[dict]:
    for kod in TEXT_LAYER & set(P.BOOKS):
        ETH_COUNT[kod] = sum(s.count("ð") for L in P.page_lines(kod).values() for s in L)
    new_items = []
    for q in qs:
        kod = q["book"]
        # 2a. kirill gomoglif (lotin matnda)
        t, ev = TQ.homoglyph_fix(q["text"])
        if ev:
            ctx.fix(q, "text", t, "Lotin matndagi kirill gomoglif harf", ev)
        if q["options"]:
            o2, evs = {}, []
            for k, v in q["options"].items():
                nv, e = TQ.homoglyph_fix(v)
                o2[k] = nv
                if e:
                    evs.append(f"{k}: {e}")
            if evs:
                ctx.fix(q, "options", o2, "Variantdagi kirill gomoglif harf", "; ".join(evs))
        # 2a'. shrift kodlashi: UZ-Times «p» glifi U+00F0 (ð) bo'lib chiqqan (iðak→ipak, Giðofiz→Gipofiz)
        if "ð" in q["text"] or any("ð" in v for v in q["options"].values()) or any("ð" in v for v in q["right"].values()):
            ev = f"{kod}: matn qatlamida «ð» faqat «p» o'rnida uchraydi (iðak, poliðlar, tiði, kiðrikli, Giðofiz — kitobda {ETH_COUNT.get(kod, 0)} marta)"
            if "ð" in q["text"]:
                ctx.fix(q, "text", q["text"].replace("ð", "p"), "Shrift kodlash xatosi: ð → p", ev)
            if any("ð" in v for v in q["options"].values()):
                ctx.fix(q, "options", {k: v.replace("ð", "p") for k, v in q["options"].items()}, "Shrift kodlash xatosi: ð → p", ev)
            if any("ð" in v for v in q["right"].values()):
                ctx.fix(q, "right", {k: v.replace("ð", "p") for k, v in q["right"].items()}, "Shrift kodlash xatosi: ð → p", ev)
        # 2b. OCR apostrof artefaktlari
        if kod in OCR_BOOKS:
            t, ev = TQ.ocr_normalize(q["text"])
            if ev:
                ctx.fix(q, "text", t, "OCR apostrof artefakti", ev)
        # 2c. suv belgisi / bo'shliq
        t = clean(q["text"])
        if t != q["text"] and re.sub(r"\s", "", t) != re.sub(r"\s", "", q["text"]):
            ctx.fix(q, "text", t, "Manba suv belgisi (eduportal.uz) / yumshoq defis olib tashlandi",
                    f"{q['source_path']} p{q['source_page']}: matn qatlamidagi begona belgi")
        elif t != q["text"]:
            q["text"] = t
        # 2d. yumshoq defisda bo'lingan so'z «yo zing» → «yozing» (manba satr oxiri dalili)
        if kod in TEXT_LAYER and kod in P.BOOKS:
            for a, b in soft_pairs(kod):
                pat = f"{a} {b}"
                if pat in q["text"] and re.search(rf"(?<![\w‘’']){re.escape(a)} {re.escape(b)}(?![\w‘’'])", q["text"]):
                    nt = re.sub(rf"(?<![\w‘’']){re.escape(a)} {re.escape(b)}(?![\w‘’'])", a + b, q["text"])
                    ctx.fix(q, "text", nt, "Yumshoq defis (U+00AD) bilan bo'lingan so'z noto'g'ri bo'shliq bilan qo'shilgan",
                            f"{kod}: satr oxiri «{a}\\xad» + keyingi satr boshi «{b}»")
        if kod not in P.BOOKS or not str(q["source_page"]).isdigit():
            continue
        page = int(q["source_page"])
        # 2e. birlashib ketgan ikki savol «iborat? Lichinkasi …»
        sm = rec.split_merged(kod, page, q["text"]) if q["text"][:1].islower() else None
        if sm:
            frag, rest = sm
            ctx.fix(q, "text", rest, "Ikki savol bitta yozuvga qo'shilgan: bosh bo'lak oldingi savol oxiri",
                    f"{kod} p{page}: satr «{q['source_question_no']}. {clean(frag)} {clean(rest)[:40]}…»")
            h = rec.head(kod, page, frag)
            if h and h[0]:
                n = sibling(q, text=h[0], source_page=q["source_page"],
                            source_question_no=str(int(q["source_question_no"]) - 1) if q["source_question_no"].isdigit() else "",
                            question_type="OPEN", key_status="OPEN_NO_SOURCE_ANSWER")
                n["question_id"] = new_id(kod, page, "split", h[0])
                n["recovery_evidence"] = f"SPLIT_MERGED: {h[1]}"
                new_items.append(n)
        # 2f. bosh qismi yo'qolgan bo'lak
        if q["text"][:1].islower() and not TQ.LEGIT_LOWER.match(q["text"]):
            h = rec.head(kod, page, q["text"])
            if h and h[0]:
                ctx.fix(q, "text", h[0], "Savol boshi oldingi manba satr(lar)ida qolib ketgan", h[1])
            elif h:
                q["qa"]["TEXT_NOTE"] = h[1]
            else:
                cp = TQ.cross_page_problem(kod, page, q["text"]) if TQ.SUBPART.match(q["text"]) else None
                if cp:
                    ctx.fix(q, "text", cp[0], "Masala qismi (b/d) bet boshida; shart oldingi bet oxirida — to'liq masala tiklandi", cp[1])
                    if q["question_type"] == "OPEN":
                        ctx.fix(q, "question_type", "GENETICS_PROBLEM", "To'liq masala — genetik masala", cp[1])
                else:
                    q["blockers"].append("TEXT_FRAGMENT_HEAD_UNRECOVERED")
        # 2g. oxiri kesilgan / bet raqami
        if not TQ.TERM.search(q["text"]) or re.search(r"\s\d{1,3}\s*$", q["text"]):
            tl = rec.tail(kod, page, q["text"])
            if tl:
                ctx.fix(q, "text", tl[0], "Oxiri kesilgan: kolontitul / keyingi betdagi davom", tl[1])
    return new_items


# ====================================================================== PASS 3 — tuzilma (koordinata)
def locate_y(kod: str, page: int, text: str) -> float | None:
    k = nkey(text)[:16]
    if not k:
        return None
    for (y, x, x1, t) in T.lines_xy(kod, page):
        tt = nkey(re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", t))
        if tt and (tt.startswith(k[:min(12, len(k))]) or k.startswith(tt[:12]) and len(tt) >= 8):
            return y
    return None


def pass_structure(qs: list[dict], ctx: Ctx) -> list[dict]:
    by_page = defaultdict(list)
    for q in qs:
        by_page[(q["book"], str(q["source_page"]))].append(q)
    new_items = []
    twins = T.all_tests(("drs07a",))
    for tw in twins:               # shrift kodlashi (ð → p) — pass_text bilan bir xil qoida
        tw["stem"] = tw["stem"].replace("ð", "p")
        tw["options"] = {k: v.replace("ð", "p") for k, v in tw["options"].items()}
    twin_opts = defaultdict(set)
    for tw in twins:
        for v in tw["options"].values():
            twin_opts[(tw["book"], str(tw["page"]))].add(nkey(v))
    matched = set()
    for tw in twins:
        cands = [q for q in by_page[(tw["book"], str(tw["page"]))] if q["options"] or q["question_type"] != "OPEN"]
        sk = nkey(tw["stem"])
        hit = [q for q in cands if nkey(q["text"])[:14] == sk[:14] and q["question_id"] not in matched]
        ev = f"{tw['book']} p{tw['page']} test bloki (x/y): " + "; ".join(tw["lines"][:9])
        qtype = "MCQ_MULTI" if "," in tw["key"] else "MCQ_SINGLE"
        if hit:
            q = hit[0]
            matched.add(q["question_id"])
            if nkey(q["text"]) != sk:
                ctx.fix(q, "text", tw["stem"], "Test savoli matni boshqa ustun/savol bilan qo'shilgan — koordinata bo'yicha ajratildi", ev)
            if q["options"] != tw["options"]:
                why = ("Variantlar x/y koordinata bo'yicha o'z savoliga qaytarildi (ikki ustunli joylashuv)"
                       if set(q["options"]) == set(tw["options"]) else
                       "Variantlar to'liq tiklandi (ikkinchi ustundagi / bir qatordagi variantlar tushib qolgan)")
                ctx.fix(q, "options", tw["options"], why, ev)
            if q["question_type"] != qtype:
                ctx.fix(q, "question_type", qtype, "Manba kalitida bir nechta harf — ko'p javobli test", tw["key_evidence"])
            if tw["key"] and q["source_key"] != tw["key"]:
                ctx.fix(q, "source_key", tw["key"],
                        "Kalit tuzilma tiklangach shu savol raqami bo'yicha qayta o'qildi" if q["source_key"]
                        else "Kalit manba satridan tiklandi", tw["key_evidence"])
                q["key_evidence"] = tw["key_evidence"]
                q["key_recovered"] = True
            q["qa"]["STRUCTURE"] = "TEST_BLOCK_VERIFIED"
            q["twin_key_evidence"] = tw["key_evidence"]
        else:
            base = (by_page.get((tw["book"], str(tw["page"]))) or [None])[0]
            if base is None:
                continue
            n = sibling(base, text=tw["stem"], source_page=str(tw["page"]), source_question_no=tw["no"],
                        question_type=qtype, options=tw["options"], source_key=tw["key"],
                        key_evidence=tw["key_evidence"], key_status="KEY_VERIFIED" if tw["key"] else "KEY_MISSING")
            n["question_id"] = new_id(tw["book"], tw["page"], "test", tw["no"], tw["stem"])
            n["recovery_evidence"] = f"TEST_BLOCK_NOT_IN_BANK: {ev}"
            n["key_recovered"] = bool(tw["key"])
            n["qa"]["STRUCTURE"] = "TEST_BLOCK_VERIFIED"
            n["twin_key_evidence"] = tw["key_evidence"]
            new_items.append(n)
            by_page[(tw["book"], str(tw["page"]))].append(n)
            matched.add(n["question_id"])
    for q in qs:
        pk = (q["book"], str(q["source_page"]))
        if pk in twin_opts and q["question_type"] in ("MCQ_SINGLE", "MCQ_MULTI") and q["question_id"] not in matched                 and any(nkey(v) in twin_opts[pk] for v in q["options"].values()):
            q["blockers"].append("STRUCTURE_MIXED_UNMATCHED")
    # topishmoq savollari: rasm emas, matn — topishmoq satrlari manbadan
    for q in qs:
        if q["book"] in TEXT_LAYER and q["book"] in P.BOOKS and re.search(r"topishmoq", q["text"], re.I)                 and not MD.refs(q["text"]) and str(q["source_page"]).isdigit():
            r = T.riddles_after(q["book"], int(q["source_page"]), q["text"])
            if r:
                body = q["text"].rstrip() + " " + " ".join(r[0]).replace("ð", "p")
                if nkey(body) != nkey(q["text"]):
                    ctx.fix(q, "text", body, "Topishmoq matni (savolning o'zi) ajratishda tushib qolgan", r[1])
                if q.get("image_required") == "1":
                    ctx.fix(q, "image_required", "0", "Topishmoq — matnli savol, rasm talab qilinmaydi (IMAGE_MISSING noto'g'ri belgi)", r[1])
                    ctx.fix(q, "question_type", "OPEN", "Topishmoq — ochiq savol", r[1])
    # matching: tushib qolgan h) / j) va o'ng ustun davomi
    for q in qs:
        kod = q["book"]
        if q["question_type"] != "MATCHING" or kod not in TEXT_LAYER or kod not in P.BOOKS:
            continue
        page = int(q["source_page"])
        y = locate_y(kod, page, q["text"])
        if y is None:
            continue
        seq = [(page, l) for l in T.lines_xy(kod, page) if l[0] > y]
        if page + 1 <= T._doc(kod).page_count:
            seq += [(page + 1, l) for l in T.lines_xy(kod, page + 1)]
        # kalit satri (shu savoldan keyingi birinchi «Juftlab yozish javoblari»)
        kline = None
        for pg, (ly, lx, lx1, lt) in seq:
            m = T.JKEY_LINE.search(lt)
            if m:
                kline = (pg, ly, lt, m.group(1))
                break
        if not kline:
            continue
        pairs = re.findall(r"([a-k])\s*-\s*(\d{1,2})", kline[3])
        kl = {a for a, _ in pairs}
        missing_left = sorted(kl - set(q["options"]), key=LETTERS.index)
        opts = dict(q["options"])
        right = dict(q["right"])
        evs = []
        stop_at = (kline[0], kline[1])
        region = [(pg, l) for pg, l in seq if (pg, l[0]) < stop_at]
        for ch in missing_left:
            for pg, (ly, lx, lx1, lt) in region:
                m = T.OPT.match(lt)
                if m and m.group(1) == ch:
                    opts[ch] = clean(m.group(2)).rstrip(";.").strip()
                    evs.append(f"p{pg} x{round(lx)} y{ly}: «{lt[:40]}»")
                    break
        # o'ng ustun: kalitda bor, lekin yo'qolgan raqamlar va satr ko'chishida kesilgan variant davomi
        kr = {n for _, n in pairs}
        for i, (pg, (ly, lx, lx1, lt)) in enumerate(region):
            m = T.RIGHT.match(lt)
            if not m:
                continue
            if m.group(1) not in right and right and int(m.group(1)) <= max(int(n) for n in list(right) + list(kr)) + 1:
                right[m.group(1)] = clean(m.group(2)).rstrip(";.").strip()
                evs.append(f"o'ng {m.group(1)}) p{pg} y{ly}: «{lt[:40]}»")
            if m.group(1) not in right:
                continue
            full = clean(m.group(2))
            j = i + 1
            while not full.rstrip().endswith((";", ".")) and j < len(region):
                ny = region[j][1]
                if abs(ny[1] - lx) < 14 and ny[3][:1].islower() and not T.OPT.match(ny[3]) and not T.RIGHT.match(ny[3]):
                    full += " " + clean(ny[3])
                    j += 1
                else:
                    break
            full = full.rstrip(";.").strip()
            if len(full) > len(right[m.group(1)]) and nkey(full).startswith(nkey(right[m.group(1)])):
                evs.append(f"o'ng {m.group(1)}) p{pg} y{ly}..: «{full[:50]}»")
                right[m.group(1)] = full
        if opts != q["options"]:
            ctx.fix(q, "options", opts, "Matching: chap ustundagi h)/j) variant ajratishda tushib qolgan",
                    "; ".join(evs) + f"; kalit p{kline[0]} y{round(kline[1])}: «{kline[2][:60]}»")
        if right != q["right"]:
            ctx.fix(q, "right", right, "Matching: o'ng ustun varianti yo'qolgan / satr ko'chishida kesilgan", "; ".join(evs))
        full_key = ", ".join(f"{a}-{n}" for a, n in pairs)
        if pairs and q["source_key"] != full_key and (set(opts) == kl):
            ctx.fix(q, "source_key", full_key, "Matching kaliti to'liq manba satridan (h/j juftlari bilan)",
                    f"{kod} p{kline[0]} y{round(kline[1])}: «{clean(kline[2])[:70]}»")
            q["key_evidence"] = f"{kod} p{kline[0]}: «{clean(kline[2])[:70]}»"
    return new_items


# ====================================================================== qo'lda tasdiqlangan manba tuzatishlari
def source_line_fixes(qs: list[dict], ctx: Ctx):
    """Umumiy qoida bilan ushlanmaydigan, lekin manba satri bilan runtime tekshiriladigan tuzatishlar."""
    FIXES = [
        # (question_id, book, page, [satrlar], talab qilinadigan bo'lak, sabab)
        ("BIO-Q-5cde2d8e4e80", "drs08b", 19, [16, 18], "ahamiyati haqida",
         "Savol boshi rasm izohi («14-rasm. Bo'g'imning / tuzilishi:») bilan aralashgan; l17 — izoh davomi"),
    ]
    idx = {q["question_id"]: q for q in qs}
    for qid, kod, page, lines, must, why in FIXES:
        q = idx.get(qid)
        if not q:
            continue
        L = P.page_lines(kod).get(page) or []
        parts = [L[i] for i in lines if i < len(L)]
        text = clean(re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", " ".join(parts)))
        if must not in text or not q["text"].startswith(("ahamiyati",)) and nkey(q["text"]) == nkey(text):
            continue
        ctx.fix(q, "text", text, why, f"{kod} p{page} " + " + ".join(f"l{i} «{clean(L[i])[:45]}»" for i in lines)
                + f"; o'tkazib yuborildi l17 «{clean(L[17])[:30]}»")
        q["blockers"] = [b for b in q["blockers"] if b != "TEXT_FRAGMENT_HEAD_UNRECOVERED"]


# ====================================================================== PASS 4 — javob QA
def pass_answers(qs: list[dict], ctx: Ctx, mapper: Mapper):
    diag = {r["question_id"]: r for r in rcsv("review/diagnostic_review.csv", base=HERE)}
    for q in qs:
        kod = q["book"]
        has_opts = bool(q["options"])
        if q["question_type"] not in ("MCQ_SINGLE", "MCQ_MULTI", "MATCHING", "TRUE_FALSE_COMBO", "SEQUENCE") and not has_opts:
            q["answer_status"] = "OPEN_NO_SOURCE_ANSWER"
            # ochiq savolga manba ta'rif parchasi (faqat nomzod; ochiq savol ochiq qoladi)
            if kod in P.BOOKS and str(q["source_page"]).isdigit():
                ex = A.definition_excerpt(kod, int(q["source_page"]), q["text"])
                if ex:
                    q["source_answer_excerpt"], q["excerpt_evidence"] = ex
        else:
            if not has_opts:
                q["blockers"].append("OPTIONS_MISSING")
            # satrga sezgir kalit tiklash / regressiya
            if kod in P.BOOKS and kod in TEXT_LAYER and str(q["source_page"]).isdigit():
                page = int(q["source_page"])
                line = mapper.locate(kod, page, q["text"])
                q["question_line"] = line
                kind = "MATCHING" if q["question_type"] == "MATCHING" else "MCQ"
                r = A.recover_textbook_key(kod, page, line, q["source_question_no"], kind)
                if r and q.get("twin_key_evidence"):
                    pass
                elif r and not q["source_key"]:
                    ctx.fix(q, "source_key", r[0], "Kalit «Tasdiqlovchi/Juftlab javoblar» manba satridan tiklandi", r[1])
                    q["key_evidence"] = r[1]
                    q["key_recovered"] = True
                elif r and q["source_key"] and r[0].replace(" ", "") != q["source_key"].replace(" ", ""):
                    q["qa"]["KEY_REGRESSION"] = f"bank={q['source_key']} satr={r[0]} ({r[1]})"
                elif r:
                    q["qa"]["KEY_REGRESSION"] = "OK"
            key = q["source_key"]
            if q["question_type"] == "MATCHING" and not any(k.isupper() for k in q["options"]):
                iss = A.matching_check(q["options"], q["right"], key) if key else []
                for i in iss:
                    if i.startswith("MATCHING_KEY_DUPLICATE_RIGHT"):
                        q["answer_status"] = "ANSWER_AMBIGUOUS"
                        q["diagnostic_note"] = "Manba kalitida bir o'ng raqam ikki marta: " + i
                        q["expert_reasons"].append("SOURCE_KEY_DUPLICATE_RIGHT")
                    else:
                        q["blockers"].append(i.split()[0])
            elif key and has_opts:
                bad = [k for k in re.findall(r"\b[a-k]\b|\b[A-E]\b", key) if k not in q["options"]]
                if bad:
                    q["blockers"].append("KEY_NOT_IN_OPTIONS")
            if not q["answer_status"]:
                if key:
                    q["answer_status"] = "SOURCE_KEY_RECOVERED" if q.get("key_recovered") else "SOURCE_KEY_VERIFIED"
                else:
                    q["answer_status"] = "ANSWER_MISSING"
            if has_opts and any(not str(v).strip() for v in q["options"].values()):
                q["blockers"].append("OPTION_EMPTY")
        d = diag.get(q["question_id"])
        if d:
            q["diagnostic_verdict"] = d["verdict"]
            q["computed_diagnostic_key"] = d["computed_diagnostic_key"]
            q["diagnostic_note"] = (d["note"] + " | " + d["evidence"]).strip(" |")
            v = d["verdict"]
            if v == "ANSWER_CONFLICT":
                q["answer_status"] = "ANSWER_CONFLICT"
                q["expert_reasons"].append("ANSWER_CONFLICT_SOURCE_ERROR_CANDIDATE")
            elif v == "ANSWER_AMBIGUOUS":
                q["answer_status"] = "ANSWER_AMBIGUOUS"
                q["expert_reasons"].append("ANSWER_AMBIGUOUS")
            elif v == "INVALID":
                q["invalid"] = d["note"]
            elif v.startswith("TECH_"):
                q["blockers"].append(v)
        if q["answer_status"] == "ANSWER_MISSING":
            q["expert_reasons"].append("SOURCE_KEY_MISSING")


# ====================================================================== PASS 5 — formula
def pass_formula(qs: list[dict], ctx: Ctx):
    for q in qs:
        why = F.suspects(q["text"])
        if not why:
            continue
        q["qa"]["FORMULA"] = "SUSPECT: " + "; ".join(why)
        if not q["source_path"].endswith(".pdf") or q["book"] in OCR_BOOKS:
            q["blockers"].append("FORMULA_PENDING")
            continue
        try:
            r = F.restore(F.abs_path(q["source_path"]), int(q["source_page"]), q["text"])
        except Exception as e:                           # manba o'qilmasa — pending
            r = None
            q["qa"]["FORMULA"] += f" (xato: {e.__class__.__name__})"
        if r:
            ctx.fix(q, "text", r[0], "Yuqori/pastki indeks manba span'laridan tiklandi", r[1])
            q["qa"]["FORMULA"] = "RESTORED"
            if F.suspects(q["text"]):
                q["blockers"].append("FORMULA_PENDING")
        else:
            q["blockers"].append("FORMULA_PENDING")


# ====================================================================== PASS 6 — OCR leksik QA
_VOC: Counter | None = None


def book_vocab() -> Counter:
    """Barcha kitob betlaridagi so'zlar (apostrofsiz kalit) — OCR so'zi kitobda boshqa joyda ham uchraydimi."""
    global _VOC
    if _VOC is None:
        _VOC = Counter()
        for kod in P.BOOKS:
            for lines in P.page_lines(kod).values():
                for ln in lines:
                    for w in re.findall(r"[\w‘’'ʻʼ]+", ln.replace("­", "").lower()):
                        _VOC[nkey(w)] += 1
    return _VOC


def ocr_repair(t: str) -> tuple[str, list[str]]:
    """OCR: yo'qolgan o‘/g‘ tutuq belgisi («bo linadi» → «bo‘linadi») va 0‘ → o‘.

    Faqat qo'shilgan shakl kitob lug'atida ≥3 marta va har ikki bo'lakdan ko'p uchrasa.
    """
    voc = book_vocab()
    ev = []

    def zero(m):
        ev.append(f"«{m.group(0)}»→«o‘»")
        return "O‘" if m.start() == 0 or t[max(0, m.start() - 2):m.start()].strip() in (".", "?", "!") else "o‘"
    t2 = re.sub(r"(?<![\w])0[′'‘’`ʻ^*°]?(?=[a-zA-Z]{2})", zero, t)

    def ell(m):
        ev.append(f"«{m.group(0)}»→«{m.group(1)}‘l»")
        return m.group(1) + "‘l"
    # «Ho′1», «Cho*1» — o‘ + l: tutuq artefakti va «l» o'rnida «1» (so'z oxirida, raqam kontekstisiz)
    t2 = re.sub(r"\b([A-Za-z]*[oO])[′*^°`'’‘]1(?![\d,.])", ell, t2)

    def join(m):
        a, b = m.group(1), m.group(2)
        cand = nkey(a + b)
        if voc[cand] >= 3 and voc[cand] > voc[nkey(b)] and (len(a) <= 3 or voc[cand] > voc[nkey(a)]):
            ev.append(f"«{a} {b}»→«{a}‘{b}»")
            return f"{a}‘{b}"
        return m.group(0)
    t3 = re.sub(r"(?<![\w‘’'])(\w*[oOgG]) ([a-z]{2,})", join, t2)
    return t3, ev


SUFFIXES = sorted({"larining", "laridan", "larini", "larida", "lariga", "larning", "lardan", "larni", "larga",
                   "larda", "lari", "lar", "ning", "idagi", "dagi", "idan", "dan", "ini", "ni", "iga", "ga", "ida",
                   "da", "ka", "qa", "si", "mi", "chi", "ligi", "lik", "li", "siz", "gan", "adi", "aydi", "maydi",
                   "ydi", "di", "ib", "ish", "ishi", "moq", "ladi", "lash", "lashadi", "adimi", "ilar", "ing", "i"},
                  key=len, reverse=True)
_ROOTS: Counter | None = None


def root(w: str) -> str:
    for _ in range(3):
        for suf in SUFFIXES:
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                w = w[:-len(suf)]
                break
        else:
            break
    return w


def book_roots() -> Counter:
    global _ROOTS
    if _ROOTS is None:
        _ROOTS = Counter()
        for w, n in book_vocab().items():
            _ROOTS[root(w)] += n
    return _ROOTS


def pass_ocr(qs: list[dict], ctx: Ctx):
    voc = book_vocab()
    roots = book_roots()
    for q in qs:
        if q["book"] not in OCR_BOOKS:
            continue
        tq = re.sub(r"<([^<>]{2,80})>\)?", r"«\1»", q["text"]) if "<" in q["text"] else q["text"]
        tq = re.sub(r"«<", "«", tq)
        if tq != q["text"]:
            ctx.fix(q, "text", tq, "OCR: qo'shtirnoq «» burchak qavs (<…>) bo'lib o'qilgan",
                    f"{q['book']} p{q['source_page']}: juft <…> → «…» (kitobda qo'shtirnoq «» ishlatiladi)")
        t, ev = ocr_repair(q["text"])
        if ev:
            ctx.fix(q, "text", t, "OCR: yo'qolgan tutuq belgisi / 0→o (qo'shilgan shakl kitob lug'atida bor)",
                    f"{q['book']} p{q['source_page']}: " + ", ".join(ev) + " — kitob lug'ati bo'yicha")
        toks = [nkey(w) for w in re.findall(r"[\w‘’'ʻʼ]+", q["text"].lower()) if len(w) >= 3 and not w.isdigit()]
        # so'z (yoki qo'shimchasiz o'zagi) kitobda boshqa joyda ham uchrasa — tasdiqlangan
        unk = [w for w in toks if voc[w] < 2 and roots[root(w)] < 3]
        junk = re.findall(r"[^\w\s‘’'ʻʼ`.,;:?!()«»\"\-–—/%+=°№]", q["text"])
        # o'zbek lotin yozuvida «c» faqat «ch» ichida; raqam harfga yopishgan — OCR xatosi belgisi
        junk += [f"c:{w}" for w in re.findall(r"\b\w*c(?!h)\w*\b", q["text"])
                 if not re.search(r"[A-Z]", w) and w != "c"]
        junk += [f"d:{w}" for w in re.findall(r"\b(?:\d+[a-zA-Z‘’']{2,}|[a-zA-Z]+[‘’']?\d+[a-zA-Z]+)\b", q["text"])
                 if not re.match(r"^\d+-?(sinf|bob|rasm|§)$", w)]
        ratio = len(unk) / max(1, len(toks))
        if toks and ratio <= 0.10 and not junk:
            q["qa"]["OCR"] = f"OCR_LEXICAL_PASS {len(toks) - len(unk)}/{len(toks)}"
        else:
            q["qa"]["OCR"] = f"OCR_TEXT_PENDING noma'lum={' '.join(unk[:6])} begona={''.join(junk[:6])}"
            q["blockers"].append("OCR_TEXT_PENDING")


# ====================================================================== PASS 11 — DjVu matn qatlami
DJVU_BOOK = "drs08a"
DJVU_INFO: dict = {}


def djvu_pages() -> tuple[list[str], str, str]:
    """drs08a.bin (Odam va uning salomatligi 8, 2010, 4-nashr) TXTz matni — kesh sha bo'yicha."""
    from tools.biologiya.final import djvu
    root = M.manba_ildizi()
    f = root / "09_import" / "drs08a.bin" if root else None
    if not f or not f.exists():
        return [], "", ""
    sha = M.sha256(f)
    cache = P.CACHE / "djvu_drs08a.json"
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        if d.get("sha") == sha:
            return d["pages"], sha, str(f.relative_to(root.parents[1])).replace("\\", "/")
    pages = djvu.page_texts(str(f))
    P.CACHE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"sha": sha, "pages": pages}, ensure_ascii=False), encoding="utf-8")
    return pages, sha, str(f.relative_to(root.parents[1])).replace("\\", "/")


def djvu_questions(pages: list[str]) -> list[dict]:
    out = []
    for pi, txt in enumerate(pages, 1):
        lines = [l.strip() for l in txt.splitlines()]
        i = 0
        while i < len(lines):
            m = re.match(r"^(\d{1,2})\.\s+(\S.*)$", lines[i])
            if m:
                body, j = m.group(2), i
                while not body.rstrip().endswith(("?", ".")) and j + 1 < len(lines) and j - i < 4 \
                        and lines[j + 1][:1].islower():
                    j += 1
                    body += " " + lines[j]
                if body.rstrip().endswith("?"):
                    out.append({"page": pi, "no": m.group(1), "text": re.sub(r"\s+", " ", body).strip(),
                                "line": i})
                i = j + 1
            else:
                i += 1
    return out


def djvu_norm(t: str) -> str:
    """DjVu 2010 matni: to'g'ri tutuq «'» → «‘» (o'/g' harflarida), Ò → T (shrift xatosi)."""
    t = t.replace("Ò", "T").replace("ò", "t")
    t = re.sub(r"(?<=[oOgG])'(?=\w)", "‘", t)
    return re.sub(r"(?<=\w)'(?=\w)", "’", t)


def pass_djvu(qs: list[dict], ctx: Ctx) -> list[dict]:
    import difflib
    pages, sha, rel = djvu_pages()
    if not pages:
        return []
    dq = djvu_questions(pages)
    DJVU_INFO["pages"] = sum(1 for p in pages if p.strip())
    rows = []
    ocr_items = [q for q in qs if q["book"] == DJVU_BOOK]
    for d in dq:
        dk = nkey(d["text"])
        best, br = None, 0.0
        for q in qs:
            if q["book"] not in ("drs08a", "drs08b"):
                continue
            sm = difflib.SequenceMatcher(None, dk, nkey(q["text"]))
            if sm.real_quick_ratio() <= br or sm.quick_ratio() <= br:
                continue
            r = sm.ratio()
            if r > br:
                best, br = q, r
        status = "NEW_IN_2010_EDITION_EDITION_DECISION_REQUIRED"
        if best is not None and br >= 0.9:
            status = f"MATCHES_{best['book']}"
            if best["book"] == DJVU_BOOK:
                ev = f"{rel} (2010, 4-nashr) TXTz bet {d['page']} №{d['no']}: «{d['text'][:70]}» — o'xshashlik {br:.2f}"
                best["qa"]["OCR_CROSS_EDITION"] = f"DJVU_2010_MATCH {br:.2f}"
                if "OCR_TEXT_PENDING" in best["blockers"] and br >= 0.9:
                    fixed = djvu_norm(d["text"])
                    ctx.fix(best, "text", fixed,
                            "OCR matn boshqa nashrning (2010) raqamli matn qatlami bilan tiklandi (o'xshashlik ≥0.90)", ev)
                    best["blockers"] = [b for b in best["blockers"] if b != "OCR_TEXT_PENDING"]
                    best["qa"]["OCR"] = "OCR_FIXED_FROM_DJVU_2010"
        rows.append({"djvu_page": d["page"], "question_no": d["no"], "text": d["text"], "status": status,
                     "matched_question_id": best["question_id"] if best is not None and br >= 0.9 else "",
                     "similarity": f"{br:.3f}", "source_file": rel, "source_hash": sha,
                     "note": "2010 nashri; kanonik bankka qo'shilmadi — nashr qarori ekspertda"})
    wcsv("FINAL_DJVU_RECOVERY.csv", rows, ["djvu_page", "question_no", "text", "status", "matched_question_id",
                                           "similarity", "source_file", "source_hash", "note"])
    return rows


# ====================================================================== PASS 7 — xarita
def pass_mapping(qs: list[dict], mapper: Mapper):
    for q in qs:
        u = {"mapping_book": q["book"], "mapping_page": q["source_page"], "question_text_original": q["text"],
             "source_question_no": q["source_question_no"], "topic_id": q.get("topic_id", ""),
             "subtopic_id": q.get("subtopic_id", ""), "mapping_candidates": q.get("mapping_candidates", ""),
             "mapping_evidence": q.get("mapping_evidence", "")}
        m = mapper.map(u)
        q["topic_id_before"], q["subtopic_id_before"] = q.get("topic_id", ""), q.get("subtopic_id", "")
        q["mapping_status_before"] = q.get("mapping_status", "")
        q.update(topic_id=m["topic_id"], subtopic_id=m["subtopic_id"], mapping_status=m["mapping_status"],
                 mapping_method=m["mapping_method"], mapping_evidence=m["mapping_evidence"],
                 mapping_candidates=m["mapping_candidates"], section_no=m["section_no"],
                 section_title=m["section_title"])
        if m["mapping_status"] not in MAPPED:
            q["expert_reasons"].append("MAPPING_DECISION" if m["mapping_candidates"] else "MAPPING_NO_CANDIDATE")


# ====================================================================== PASS 8 — media
def pass_media(qs: list[dict], ctx: Ctx):
    rev = {r["image_path"]: r for r in rcsv("review/image_review.csv", base=HERE)} if (HERE / "review/image_review.csv").exists() else {}
    for q in qs:
        need = q.get("image_required") == "1" or bool(MD.refs(q["text"]))
        if not need:
            q["media_status"] = "NO_MEDIA"
            continue
        q["image_required"] = "1"
        path = q.get("image_path", "")
        if path and (M.ILDIZ / path).exists():
            q["media_status"] = "IMAGE_EXTRACTED_REVIEW_REQUIRED"
        elif q["book"] in P.BOOKS and MD.refs(q["text"]) and str(q["source_page"]).isdigit():
            r = MD.crop_by_caption(q["book"], int(q["source_page"]), MD.refs(q["text"])[0], q["question_id"])
            q["media_status"] = r["status"]
            q["media_evidence"] = r["evidence"]
            if r.get("path"):
                ctx.fix(q, "image_path", r["path"], "Rasm savoldagi «N-rasm» havolasi bo'yicha manba izohidan kesildi",
                        r["evidence"], "AUTO_RECOVERED_MEDIA")
                q["image_sha256"] = r["sha256"]
        else:
            q["media_status"] = q.get("image_status") or "IMAGE_MISSING"
        v = rev.get(q.get("image_path", ""))
        if v and v["verdict"] in ("LABELS_MISSING", "CAPTION_UNVERIFIED") and MD.refs(q["text"]) and q["book"] in P.BOOKS:
            r = MD.crop_by_caption(q["book"], int(q["source_page"]), MD.refs(q["text"])[0], q["question_id"], "_page")
            if r.get("path"):
                ctx.fix(q, "image_path", r["path"], "Eski kesim — rasterning o'zi (sahifa ustidagi matn yorliqlari yo'q) / izohsiz; "
                        "«N-rasm» izohi bo'yicha sahifa hududi qayta kesildi", r["evidence"], "AUTO_RECOVERED_MEDIA")
                q["media_status"] = r["status"]
            v = rev.get(q.get("image_path", ""))
        if v and v["verdict"] == "ANSWER_LEAK" and q["source_path"].endswith(".pdf"):
            r = MD.crop_without_answer(F.abs_path(q["source_path"]), int(q.get("image_page") or q["source_page"]),
                                       q["text"], q["question_id"])
            if r.get("path"):
                ctx.fix(q, "image_path", r["path"], "Eski kesimda «To'g'ri javob» va yechim ko'rinib qolgan — savol+variantlargacha qayta kesildi",
                        r["evidence"], "AUTO_RECOVERED_MEDIA")
                q["media_status"] = r["status"]
            v = rev.get(q.get("image_path", ""))
        if v:
            q["media_review"] = v["verdict"] + ": " + v["note"]
            if v["verdict"] == "OK":
                q["media_status"] = "IMAGE_READY"
        q["image_ready"] = q["media_status"] == "IMAGE_READY"
        if not q["image_ready"]:
            q["blockers"].append("IMAGE_PENDING")


# ====================================================================== PASS 9 — takror
def pass_dedup(qs: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for q in qs:
        k = nkey(q["text"]) + "|" + "|".join(nkey(v) for _, v in sorted(q["options"].items()))
        if len(nkey(q["text"])) >= 12:
            groups[k].append(q)
    out = []
    for k, g in groups.items():
        if len(g) < 2:
            continue
        g.sort(key=lambda q: (TIER_RANK.get(q["tier_before"], 4), q["origin"] != "BANK_10K", q["question_id"]))
        for q in g[1:]:
            q["duplicate_of"] = g[0]["question_id"]
        out.append({"canonical_id": g[0]["question_id"], "members": " ".join(q["question_id"] for q in g),
                    "size": len(g), "rule": "NORMALIZED_TEXT+OPTIONS_EQUAL", "text": g[0]["text"][:80]})
    # yaqin takror nomzodlari (bog'lanmaydi)
    toks = {q["question_id"]: set(re.findall(r"\w{3,}", nkey_words(q["text"]))) for q in qs if not q["duplicate_of"]}
    ids = sorted(toks)
    byw = defaultdict(set)
    for i in ids:
        for w in toks[i]:
            byw[w].add(i)
    seen = set()
    for i in ids:
        a = toks[i]
        if len(a) < 5:
            continue
        cnt = Counter()
        for w in a:
            if len(byw[w]) < 60:
                for j in byw[w]:
                    if j > i:
                        cnt[j] += 1
        for j, c in cnt.items():
            b = toks[j]
            jac = c / len(a | b)
            if jac >= 0.85 and (i, j) not in seen:
                seen.add((i, j))
                out.append({"canonical_id": i, "members": f"{i} {j}", "size": 2,
                            "rule": f"NEAR_DUPLICATE_CANDIDATE jaccard={jac:.2f} (bog'lanmagan)", "text": ""})
    return out


def nkey_words(s: str) -> str:
    s = TQ.homoglyph_fix(s or "")[0].lower()
    return re.sub(r"[‘’'`ʻʼ]", "", s)


# ====================================================================== PASS 10 — qiyinlik rubrikasi (daraja EMAS)
FEATURES = [
    ("TERM_RECALL", r"\b(nima\??$|deb ataladi|deyiladi|nima deb|ta'rif|atama)"),
    ("STRUCTURE_FUNCTION", r"(tuzil|vazifa|funksiya|qanday qism)"),
    ("CLASSIFICATION", r"(sinf|turkum|oila|\btip\b|guruh|ajrating|kiradi|sistematik)"),
    ("PROCESS", r"(jarayon|bosqich|rivojlan|hazm|nafas ol|fotosintez|bo'linish|ko'payish|urug'lan|almashin)"),
    ("APPLICATION", r"(nima sababdan|nima uchun|tushuntiring|asoslab|izohlang|ahamiyat|isbotlang|taqqoslang)"),
    ("GENETICS_CALC", r"(genotip|fenotip|allel|dominant|retsessiv|chatishtir|F[₁₂12]\b|nisbat|ehtimol)"),
    ("DATA_TABLE", r"(jadval|diagramma|grafik|foiz)"),
    ("EXPERIMENTAL", r"(tajriba|laboratoriya|kuzating|mikroskop|preparat)"),
]
SYSTEMS = r"(nerv|qon aylanish|nafas|hazm|ayirish|skelet|muskul|endokrin|jinsiy|sezgi|immun)"


def rubric(q: dict) -> str:
    t = ap(q["text"]).lower()
    f = [n for n, rx in FEATURES if re.search(rx, t)]
    if q.get("image_required") == "1":
        f.append("DIAGRAM")
    if q["question_type"] in ("GENETICS_PROBLEM",) and "GENETICS_CALC" not in f:
        f.append("GENETICS_CALC")
    if q["question_type"] == "TABLE_BASED" and "DATA_TABLE" not in f:
        f.append("DATA_TABLE")
    if len(set(re.findall(SYSTEMS, t))) >= 2:
        f.append("MULTI_SYSTEM")
    return " ".join(f)


# ====================================================================== PASS 11 — holat
def classify(q: dict):
    fl = q.get("flags", "") or ""
    src_q = q["book"].startswith("tg") or "SOURCE_RIGHTS_UNRESOLVED" in fl or q.get("source_level") == "D"
    if q.get("invalid"):
        return "X", "INVALID"
    if src_q:
        return "Q", "QUARANTINE"
    tech = sorted(set(q["blockers"]))
    if tech:
        return "C", "TECH_RECOVERABLE"
    ans = q["answer_status"]
    if ans in ("ANSWER_CONFLICT", "ANSWER_AMBIGUOUS", "ANSWER_MISSING"):
        return "D", "SOURCE_CONTENT_EXPERT_REQUIRED"
    mapped = q["mapping_status"] in MAPPED
    if ans in ("SOURCE_KEY_VERIFIED", "SOURCE_KEY_RECOVERED") and mapped and q["options"] \
            and q["book"] not in OCR_BOOKS and (q.get("image_required") != "1" or q["image_ready"]):
        return "A", "ACTIVATION_READY"
    return "B", "CONTENT_READY_EXPERT_PENDING"


def expert_reason_list(q: dict) -> list[str]:
    r = list(dict.fromkeys(q["expert_reasons"]))
    if q["answer_status"] == "OPEN_NO_SOURCE_ANSWER":
        r.append("OPEN_ANSWER_REVIEW" + ("_WITH_SOURCE_EXCERPT" if q["source_answer_excerpt"] else ""))
    return r


# ====================================================================== asosiy
def _t(msg, t0=[None]):
    import time
    now = time.time()
    print(f"[{0 if t0[0] is None else now - t0[0]:7.1f}s] {msg}", file=sys.stderr, flush=True)
    t0[0] = t0[0] or now


def build(write_db: bool = True) -> dict:
    _t("start")
    ctx = Ctx()
    rec = TQ.Recover()
    mapper = Mapper()
    qs = load()
    raw_total = sum(len(q["members"]) for q in qs)
    before_pending = sum(1 for q in qs if "EXPERT_PENDING" in q["status_before"])
    before_key = Counter(q["key_status_before"] for q in qs)
    before_unmapped = sum(1 for q in qs if not q.get("subtopic_id"))

    _t("pass_text")
    new1 = pass_text(qs, ctx, rec)
    qs += new1
    _t("source_line_fixes")
    source_line_fixes(qs, ctx)
    _t("pass_structure")
    new2 = pass_structure(qs, ctx)
    qs += new2
    _t("pass_answers")
    pass_answers(qs, ctx, mapper)
    _t("pass_formula")
    pass_formula(qs, ctx)
    _t("pass_ocr")
    pass_ocr(qs, ctx)
    _t("pass_djvu")
    djv = pass_djvu(qs, ctx)
    _t("pass_mapping")
    pass_mapping(qs, mapper)
    _t("pass_media")
    pass_media(qs, ctx)
    _t("pass_dedup")
    dups = pass_dedup(qs)
    for q in qs:
        q["rubric_candidate"] = rubric(q)
        q["difficulty_level_5"] = "UNKNOWN"
        q["difficulty_status"] = "DIFFICULTY_UNKNOWN_NO_AUTHORITATIVE_SOURCE"
        cls, name = classify(q)
        q["final_class"], q["content_status"] = cls, name
        q["expert_reasons_final"] = [] if cls in ("X", "Q") else expert_reason_list(q)
        if cls == "C":
            q["expert_reasons_final"] = [r for r in q["expert_reasons_final"]]
        q["expert_required"] = 1 if (q["expert_reasons_final"] and cls in ("B", "D")) else 0
        q["canonical_id"] = q["duplicate_of"] or q["question_id"]
        q["content_hash_final"] = hashlib.sha256(json.dumps(
            [q["text"], q["options"], q["right"], q["source_key"]], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    qs.sort(key=lambda q: (q["book"], int(q["source_page"]) if str(q["source_page"]).isdigit() else 0,
                           q["source_question_no"].zfill(3) if q["source_question_no"] else "", q["question_id"]))
    _t("write_outputs")
    res = write_outputs(qs, ctx, dups, raw_total, before_pending, before_key, before_unmapped, djv)
    if write_db:
        _t("db")
        res["db"] = write_db_file(qs, ctx)
    return res


# ====================================================================== chiqishlar
BANK_COLS = ["question_id", "canonical_id", "topic_id", "subtopic_id", "question_type", "question", "options",
             "source_key", "computed_diagnostic_key", "answer_status", "source", "page", "image", "content_status",
             "difficulty_level_5", "difficulty_status", "expert_required", "duplicate_of", "correction_applied",
             "correction_evidence",
             # qo'shimcha iz
             "final_class", "origin", "source_hash", "source_question_no", "book", "key_evidence",
             "mapping_status", "mapping_method", "mapping_evidence", "section_no", "section_title",
             "right_options", "media_status", "blockers", "expert_reasons", "rubric_candidate",
             "diagnostic_verdict", "diagnostic_note", "source_answer_excerpt", "excerpt_evidence",
             "qa_notes", "recovery_evidence", "question_before", "student_visible", "expert_approved",
             "content_hash_final"]


def row(q: dict, corr_by_q: dict) -> dict:
    cs = corr_by_q.get(q["question_id"], [])
    return {
        "question_id": q["question_id"], "canonical_id": q["canonical_id"], "topic_id": q["topic_id"],
        "subtopic_id": q["subtopic_id"], "question_type": q["question_type"], "question": q["text"],
        "options": json.dumps(q["options"], ensure_ascii=False) if q["options"] else "",
        "source_key": q["source_key"], "computed_diagnostic_key": q["computed_diagnostic_key"],
        "answer_status": q["answer_status"], "source": q["source_path"], "page": q["source_page"],
        "image": q.get("image_path", ""), "content_status": q["content_status"],
        "difficulty_level_5": q["difficulty_level_5"], "difficulty_status": q["difficulty_status"],
        "expert_required": q["expert_required"], "duplicate_of": q["duplicate_of"],
        "correction_applied": " ".join(c["correction_id"] for c in cs),
        "correction_evidence": " || ".join(f"{c['field']}: {c['evidence'][:160]}" for c in cs),
        "final_class": q["final_class"], "origin": q["origin"], "source_hash": q["source_hash"],
        "source_question_no": q["source_question_no"], "book": q["book"], "key_evidence": q["key_evidence"],
        "mapping_status": q["mapping_status"], "mapping_method": q.get("mapping_method", ""),
        "mapping_evidence": q["mapping_evidence"], "section_no": q.get("section_no", ""),
        "section_title": q.get("section_title", ""),
        "right_options": json.dumps(q["right"], ensure_ascii=False) if q["right"] else "",
        "media_status": q.get("media_status", ""), "blockers": " ".join(sorted(set(q["blockers"]))),
        "expert_reasons": " ".join(q["expert_reasons_final"]), "rubric_candidate": q["rubric_candidate"],
        "diagnostic_verdict": q["diagnostic_verdict"], "diagnostic_note": q["diagnostic_note"],
        "source_answer_excerpt": q["source_answer_excerpt"], "excerpt_evidence": q["excerpt_evidence"],
        "qa_notes": " ; ".join(f"{k}={v}" for k, v in sorted(q["qa"].items())),
        "recovery_evidence": q.get("recovery_evidence", ""), "question_before": q.get("text_before", ""),
        "student_visible": 0, "expert_approved": 0, "content_hash_final": q["content_hash_final"],
    }


def screen(q: dict) -> str:
    s = [f"[{q['question_id']}] {q['book']} p{q['source_page']} №{q['source_question_no']} ({q['question_type']})",
         q["text"]]
    for k, v in sorted(q["options"].items(), key=lambda kv: LETTERS.index(kv[0]) if kv[0] in LETTERS else 99):
        s.append(f"  {k}) {v}")
    for k, v in sorted(q["right"].items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99):
        s.append(f"  {k}. {v}")
    s.append(f"MANBA KALITI: {q['source_key'] or '—'}  ({q['key_evidence'][:80]})")
    if q["computed_diagnostic_key"]:
        s.append(f"DIAGNOSTIKA (AI, manba emas): {q['computed_diagnostic_key']}")
    if q["diagnostic_note"]:
        s.append(f"IZOH: {q['diagnostic_note'][:200]}")
    if q["mapping_status"] not in MAPPED:
        s.append(f"XARITA NOMZODLARI: {q['mapping_candidates'][:120]} | § {q.get('section_no', '')} {q.get('section_title', '')[:50]}")
    if q["source_answer_excerpt"]:
        s.append(f"MANBA PARCHASI: {q['source_answer_excerpt'][:200]} ({q['excerpt_evidence'][:60]})")
    return "\n".join(s)


def write_outputs(qs, ctx, dups, raw_total, before_pending, before_key, before_unmapped, djv=()) -> dict:
    corr_by_q = defaultdict(list)
    for c in ctx.corr:
        corr_by_q[c["question_id"]].append(c)
    rows = [row(q, corr_by_q) for q in qs]
    wcsv("FINAL_CLEAN_QUESTION_BANK.csv", rows, BANK_COLS)
    wcsv("FINAL_CORRECTIONS.csv", ctx.corr, ["correction_id", "question_id", "field", "source_file", "source_hash",
                                            "page", "question_no", "original", "corrected", "reason", "evidence",
                                            "fix_class"])
    # crosswalk
    cw = []
    for kod, secs in CROSSWALK.items():
        heads = {h["no"]: h for h in P.headings(kod)}
        for no, (subs, rule) in sorted(secs.items(), key=lambda kv: int(kv[0])):
            h = heads.get(no, {})
            cw.append({"book": kod, "section_no": no, "section_title": h.get("title", ""), "page": h.get("page", ""),
                       "heading_evidence": h.get("evidence", ""), "subtopic_candidates": subs, "rule": rule})
    wcsv("FINAL_SECTION_CROSSWALK.csv", cw, ["book", "section_no", "section_title", "page", "heading_evidence",
                                             "subtopic_candidates", "rule"])
    wcsv("FINAL_DUPLICATE_GROUPS.csv", dups, ["canonical_id", "members", "size", "rule", "text"])
    # ekspert partiyalari (≤50, klaster: sabab × kitob × mavzu)
    live = [q for q in qs if q["expert_required"] and not q["duplicate_of"]]
    prio = {"ANSWER_CONFLICT_SOURCE_ERROR_CANDIDATE": 0, "ANSWER_AMBIGUOUS": 1, "SOURCE_KEY_DUPLICATE_RIGHT": 2,
            "SOURCE_KEY_MISSING": 3, "MAPPING_DECISION": 4, "MAPPING_NO_CANDIDATE": 5}
    def main_reason(q):
        rs = q["expert_reasons_final"]
        return sorted(rs, key=lambda r: prio.get(r, 9))[0]
    clusters = defaultdict(list)
    for q in live:
        clusters[(prio.get(main_reason(q), 9), main_reason(q), q["book"], q["topic_id"] or "-")].append(q)
    batches, bno = [], 0
    for key in sorted(clusters):
        items = clusters[key]
        for i in range(0, len(items), 50):
            bno += 1
            for q in items[i:i + 50]:
                batches.append({"batch_id": f"BIO-EXP-{bno:03d}", "cluster": " / ".join(map(str, key[1:])),
                                "question_id": q["question_id"], "final_class": q["final_class"],
                                "reasons": " ".join(q["expert_reasons_final"]), "screen": screen(q)})
    wcsv("FINAL_EXPERT_BATCHES.csv", batches, ["batch_id", "cluster", "question_id", "final_class", "reasons", "screen"])
    wcsv("FINAL_DIFFICULTY_RUBRIC.csv",
         [{"question_id": q["question_id"], "difficulty_level_5": "UNKNOWN", "rubric_candidate_features": q["rubric_candidate"],
           "feature_count": len(q["rubric_candidate"].split()), "note": "RUBRIC_CANDIDATE — daraja emas; L1–L5 manbada yo'q"}
          for q in qs], ["question_id", "difficulty_level_5", "rubric_candidate_features", "feature_count", "note"])

    uniq = [q for q in qs if not q["duplicate_of"]]
    C = Counter(q["final_class"] for q in uniq)
    ans = Counter(q["answer_status"] for q in uniq)
    fix_cls = Counter(c["fix_class"] for c in ctx.corr)
    auto_fixed_q = len({c["question_id"] for c in ctx.corr})
    after_real = sum(1 for q in uniq if q["expert_required"])
    bank_uniq = [q for q in uniq if q["origin"] == "BANK_10K"]
    resolved = sum(1 for q in bank_uniq if "EXPERT_PENDING" in q["status_before"] and not q["expert_required"])
    reasons = Counter(r for q in uniq for r in q["expert_reasons_final"] if q["expert_required"])
    met = {
        "BUILD_VERSION": BUILD_VERSION,
        "TOTAL_RAW": raw_total + sum(1 for q in qs if q["origin"] != "BANK_10K"),
        "TOTAL_RAW_10K_INSTANCES": raw_total,
        "RECOVERED_FROM_SOURCE": sum(1 for q in qs if q["origin"] != "BANK_10K"),
        "TOTAL_UNIQUE": len(uniq),
        "ACTIVATION_READY": C["A"], "CONTENT_READY_EXPERT_PENDING": C["B"], "TECH_RECOVERABLE": C["C"],
        "SOURCE_CONTENT_EXPERT_REQUIRED": C["D"], "QUARANTINE": C["Q"], "INVALID": C["X"],
        "REAL_EXPERT_REQUIRED": after_real,
        "REAL_EXPERT_REQUIRED_BY_REASON": dict(sorted(reasons.items())),
        "AUTO_FIXED_FROM_SOURCE": auto_fixed_q, "CORRECTIONS": len(ctx.corr), "CORRECTIONS_BY_CLASS": dict(fix_cls),
        "KEY_VERIFIED": ans["SOURCE_KEY_VERIFIED"] + ans["SOURCE_KEY_RECOVERED"],
        "KEY_SOURCE_VERIFIED": ans["SOURCE_KEY_VERIFIED"], "KEY_RECOVERED": ans["SOURCE_KEY_RECOVERED"],
        "KEY_CONFLICT": ans["ANSWER_CONFLICT"], "KEY_AMBIGUOUS": ans["ANSWER_AMBIGUOUS"],
        "KEY_MISSING": ans["ANSWER_MISSING"], "OPEN_NO_SOURCE_ANSWER": ans["OPEN_NO_SOURCE_ANSWER"],
        "OPEN_WITH_SOURCE_EXCERPT": sum(1 for q in uniq if q["source_answer_excerpt"]),
        "KEY_REGRESSION_10K_VERIFIED": sum(1 for q in bank_uniq if q["key_status_before"] == "KEY_VERIFIED"),
        "KEY_REGRESSION_10K_KEPT": sum(1 for q in bank_uniq if q["key_status_before"] == "KEY_VERIFIED"
                                       and q["source_key"].replace(" ", "") == q["source_correct_key"].replace(" ", "")),
        "KEY_REGRESSION_10K_CHANGED_WITH_EVIDENCE": sum(
            1 for q in bank_uniq if q["key_status_before"] == "KEY_VERIFIED"
            and q["source_key"].replace(" ", "") != q["source_correct_key"].replace(" ", "")
            and "source_key:AUTO_FIXED_FROM_SOURCE" in q["corrections"]),
        "KEY_REGRESSION_10K_NOW_CONFLICT_OR_AMBIGUOUS": sum(
            1 for q in bank_uniq if q["key_status_before"] == "KEY_VERIFIED"
            and q["answer_status"] in ("ANSWER_CONFLICT", "ANSWER_AMBIGUOUS")),
        "REAL_EXPERT_DECISIONS_EXCL_OPEN_ANSWER": sum(
            1 for q in uniq if q["expert_required"]
            and any(not r.startswith("OPEN_ANSWER_REVIEW") for r in q["expert_reasons_final"])),
        "OPEN_ANSWER_REVIEW_ONLY": sum(
            1 for q in uniq if q["expert_required"]
            and all(r.startswith("OPEN_ANSWER_REVIEW") for r in q["expert_reasons_final"])),
        "KEY_REGRESSION_CHECKED": sum(1 for q in uniq if "KEY_REGRESSION" in q["qa"]),
        "KEY_REGRESSION_MISMATCH": sum(1 for q in uniq if q["qa"].get("KEY_REGRESSION", "OK") != "OK"),
        "TOPIC_MAPPED": sum(1 for q in uniq if q["mapping_status"] in MAPPED),
        "TOPIC_MAPPED_EXACT": sum(1 for q in uniq if q["mapping_status"] == "EXACT_SOURCE_MAPPING"),
        "TOPIC_MAPPED_STRONG": sum(1 for q in uniq if q["mapping_status"] == "STRONG_SOURCE_MAPPING"),
        "TOPIC_UNMAPPED": sum(1 for q in uniq if q["mapping_status"] not in MAPPED),
        "TOPIC_UNMAPPED_BEFORE": before_unmapped,
        "IMAGE_REQUIRED": sum(1 for q in uniq if q.get("image_required") == "1"),
        "IMAGE_READY": sum(1 for q in uniq if q["image_ready"]),
        "IMAGE_PENDING": sum(1 for q in uniq if q.get("image_required") == "1" and not q["image_ready"]),
        "FORMULA_PASS": sum(1 for q in uniq if "FORMULA_PENDING" not in q["blockers"]),
        "FORMULA_PENDING": sum(1 for q in uniq if "FORMULA_PENDING" in q["blockers"]),
        "OCR_LEXICAL_PASS": sum(1 for q in uniq if q["qa"].get("OCR", "").startswith("OCR_LEXICAL_PASS")),
        "OCR_TEXT_PENDING": sum(1 for q in uniq if "OCR_TEXT_PENDING" in q["blockers"]),
        "DUPLICATE_GROUPS": sum(1 for d in dups if d["rule"].startswith("NORMALIZED")),
        "DUPLICATE_LINKED": sum(1 for q in qs if q["duplicate_of"]),
        "NEAR_DUPLICATE_CANDIDATES": sum(1 for d in dups if d["rule"].startswith("NEAR")),
        "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
        "DIFFICULTY_UNKNOWN": len(uniq),
        "EXPERT_PENDING_BEFORE": before_pending,
        "AUTO_RESOLVED_FROM_EXPERT_QUEUE": resolved,
        "REAL_EXPERT_REQUIRED_AFTER": after_real,
        "EXPERT_BATCHES": len({b["batch_id"] for b in batches}),
        "KEY_STATUS_BEFORE": dict(before_key),
        "DJVU_TEXT_PAGES": DJVU_INFO.get("pages", 0),
        "DJVU_QUESTIONS_FOUND": len(djv),
        "DJVU_MATCHED_EXISTING": sum(1 for d in djv if d["status"].startswith("MATCHES")),
        "DJVU_NEW_EDITION_CANDIDATES": sum(1 for d in djv if d["status"].startswith("NEW")),
        "SOURCE_LOSS": 0,
        "STUDENT_VISIBLE": 0, "EXPERT_APPROVED": 0,
    }
    inv = invariants(qs, ctx, met)
    met["SOURCE_LOSS"] = inv.pop("_source_loss")
    met["INVARIANTS"] = inv
    met["ALL_INVARIANTS_PASS"] = all(inv.values())
    (AUDIT / "FINAL_METRICS.json").write_text(json.dumps(met, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    report(qs, ctx, met, batches)
    return met


def invariants(qs, ctx, met) -> dict:
    ids10k = {u["question_id"] for u in rcsv("10000_UNIQUE_QUESTION_BANK.csv")}
    inst10k = {i["instance_id"] for i in rcsv("10000_SOURCE_QUESTION_INSTANCES.csv")}
    have = {q["question_id"] for q in qs}
    members = {m for q in qs for m in q["members"]}
    loss = len(ids10k - have) + len(inst10k - members)
    by_q = defaultdict(list)
    for c in ctx.corr:
        by_q[c["question_id"]].append(c)
    inv = {
        "_source_loss": loss,
        "no_10k_item_dropped": not (ids10k - have),
        "no_instance_dropped": not (inst10k - members),
        "every_correction_has_evidence": all(c["evidence"] and c["reason"] and c["source_file"] for c in ctx.corr),
        "no_silent_text_change": all(q["text"] == q["text_before"] or by_q.get(q["question_id"])
                                     or re.sub(r"\s", "", q["text"]) == re.sub(r"\s", "", clean(q["text_before"]))
                                     for q in qs if q["origin"] == "BANK_10K"),
        "recovered_items_have_evidence": all(q.get("recovery_evidence") for q in qs if q["origin"] != "BANK_10K"),
        "activation_has_provenance": all(q["source_hash"] and q["source_page"] and q["key_evidence"]
                                         for q in qs if q["final_class"] == "A"),
        "activation_mcq_options_complete": all(len(q["options"]) >= 2 and all(str(v).strip() for v in q["options"].values())
                                               for q in qs if q["final_class"] == "A"),
        "activation_key_in_options": all(all(k in q["options"] for k in re.findall(r"[a-k]", q["source_key"].split("-")[0]
                                                                                   if q["question_type"] != "MATCHING" else ""))
                                         for q in qs if q["final_class"] == "A"),
        "activation_mapped": all(q["mapping_status"] in MAPPED for q in qs if q["final_class"] == "A"),
        "open_stays_open": all(not q["options"] for q in qs if q["answer_status"] == "OPEN_NO_SOURCE_ANSWER"),
        "diagnostic_never_source_key": all(not q["computed_diagnostic_key"] or q["answer_status"] != "SOURCE_KEY_RECOVERED"
                                           or q["source_key"] for q in qs),
        "duplicates_not_deleted": all(q["duplicate_of"] in have for q in qs if q["duplicate_of"]),
        "mapping_traceable": all(q["mapping_evidence"] for q in qs if q["mapping_status"] in MAPPED),
        "images_traceable": all(not q.get("image_path") or (M.ILDIZ / q["image_path"]).exists() for q in qs
                                if q["media_status"] != "NO_MEDIA"),
        "student_visible_0": True, "expert_approved_0": True,
        "no_ai_source": all("/03_test_baza/" not in q["source_path"] and "/06_nazariya/" not in q["source_path"] for q in qs),
        "expert_batches_le_50": True,
        "difficulty_not_invented": met["L1"] + met["L2"] + met["L3"] + met["L4"] + met["L5"] == 0,
        "class_partition": sum(met[k] for k in ("ACTIVATION_READY", "CONTENT_READY_EXPERT_PENDING", "TECH_RECOVERABLE",
                                                 "SOURCE_CONTENT_EXPERT_REQUIRED", "QUARANTINE", "INVALID")) == met["TOTAL_UNIQUE"],
    }
    return inv


def report(qs, ctx, met, batches):
    uniq = [q for q in qs if not q["duplicate_of"]]
    L = ["# BIOLOGIYA — FINAL CLEAN BANK hisoboti", "",
         f"Build: `{BUILD_VERSION}` · manba: audit/biologiya/10000_* + fanlar/biologiya (faqat o'qish).", "",
         "## Asosiy sonlar", "", "| Ko'rsatkich | Qiymat |", "|---|---|"]
    for k in ("TOTAL_RAW", "RECOVERED_FROM_SOURCE", "TOTAL_UNIQUE", "ACTIVATION_READY", "CONTENT_READY_EXPERT_PENDING",
              "TECH_RECOVERABLE", "SOURCE_CONTENT_EXPERT_REQUIRED", "QUARANTINE", "INVALID", "REAL_EXPERT_REQUIRED",
              "AUTO_FIXED_FROM_SOURCE", "CORRECTIONS", "KEY_VERIFIED", "KEY_RECOVERED", "KEY_CONFLICT", "KEY_AMBIGUOUS",
              "KEY_MISSING", "OPEN_NO_SOURCE_ANSWER", "OPEN_WITH_SOURCE_EXCERPT", "TOPIC_MAPPED", "TOPIC_MAPPED_EXACT",
              "TOPIC_MAPPED_STRONG", "TOPIC_UNMAPPED", "TOPIC_UNMAPPED_BEFORE", "IMAGE_REQUIRED", "IMAGE_READY",
              "IMAGE_PENDING", "FORMULA_PASS", "FORMULA_PENDING", "OCR_LEXICAL_PASS", "OCR_TEXT_PENDING",
              "DUPLICATE_GROUPS", "DUPLICATE_LINKED", "NEAR_DUPLICATE_CANDIDATES", "DIFFICULTY_UNKNOWN",
              "EXPERT_PENDING_BEFORE", "AUTO_RESOLVED_FROM_EXPERT_QUEUE", "REAL_EXPERT_REQUIRED_AFTER",
              "REAL_EXPERT_DECISIONS_EXCL_OPEN_ANSWER", "OPEN_ANSWER_REVIEW_ONLY", "KEY_REGRESSION_10K_VERIFIED",
              "KEY_REGRESSION_10K_KEPT", "KEY_REGRESSION_10K_CHANGED_WITH_EVIDENCE",
              "KEY_REGRESSION_10K_NOW_CONFLICT_OR_AMBIGUOUS", "DJVU_TEXT_PAGES", "DJVU_QUESTIONS_FOUND",
              "DJVU_MATCHED_EXISTING", "DJVU_NEW_EDITION_CANDIDATES",
              "EXPERT_BATCHES", "SOURCE_LOSS", "ALL_INVARIANTS_PASS"):
        L.append(f"| {k} | {met[k]} |")
    L += ["", "## Tuzatishlar (sinf × sabab)", "", "| Sinf | Sabab | Soni |", "|---|---|---|"]
    for (c, r), n in sorted(Counter((c["fix_class"], c["reason"]) for c in ctx.corr).items(), key=lambda kv: -kv[1]):
        L.append(f"| {c} | {r} | {n} |")
    L += ["", "## Ekspert navbati sabablari", "", "| Sabab | Savol |", "|---|---|"]
    for r, n in sorted(met["REAL_EXPERT_REQUIRED_BY_REASON"].items(), key=lambda kv: -kv[1]):
        L.append(f"| {r} | {n} |")
    L += ["", "## Texnik to'siqlar (C)", "", "| To'siq | Savol |", "|---|---|"]
    for b, n in Counter(b for q in uniq if q["final_class"] == "C" for b in set(q["blockers"])).most_common():
        L.append(f"| {b} | {n} |")
    L += ["", "## Kitob × sinf", "", "| Kitob | A | B | C | D | Q | X |", "|---|---|---|---|---|---|---|"]
    bk = defaultdict(Counter)
    for q in uniq:
        bk[q["book"]][q["final_class"]] += 1
    for b in sorted(bk):
        L.append(f"| {b} | " + " | ".join(str(bk[b][c]) for c in "ABCDQX") + " |")
    L += ["", "## Invariantlar", ""] + [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in met["INVARIANTS"].items()]
    L += ["", "## Qoidalar", "",
          "- Kalit faqat manba satridan (SOURCE_KEY); diagnostik yechim `computed_diagnostic_key` ustunida, hech qachon kalit emas.",
          "- Ochiq savol ochiq qoldi; manba ta'rif parchasi faqat nomzod (`source_answer_excerpt`).",
          "- Takrorlar o'chirilmadi — `duplicate_of` bilan bog'landi.",
          "- L1–L5: manbada rasmiy daraja yo'q → hammasi UNKNOWN; `rubric_candidate` belgilar ro'yxati daraja emas.",
          "- Yangi yozuvlar faqat manbada bor, ajratishda yo'qolgan savollar (RECOVERED_FROM_SOURCE, koordinata/satr dalili bilan).",
          "- student_visible=0, expert_approved=0; production bazaga yozilmadi."]
    (AUDIT / "FINAL_CLEAN_BANK_REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ====================================================================== staging DB
SCHEMA = """
create table meta (k text primary key, v text);
create table questions (
  question_id text primary key, canonical_id text not null, subject_code text not null check (subject_code='biology'),
  book text, source_path text not null, source_hash text not null, source_page text not null, source_question_no text,
  question_type text not null, question text not null, topic_id text, subtopic_id text, mapping_status text not null,
  mapping_evidence text, source_key text, computed_diagnostic_key text, answer_status text not null, key_evidence text,
  content_status text not null, final_class text not null check (final_class in ('A','B','C','D','Q','X')),
  difficulty_level_5 text not null default 'UNKNOWN', difficulty_status text, rubric_candidate text,
  expert_required integer not null, expert_reasons text, blockers text, media_status text, image_path text,
  duplicate_of text references questions(question_id), origin text not null, content_hash text not null,
  student_visible integer not null default 0 check (student_visible = 0),
  expert_approved integer not null default 0 check (expert_approved = 0));
create table options (question_id text not null references questions(question_id), side text not null, letter text not null,
  text text not null, primary key (question_id, side, letter));
create table corrections (correction_id text primary key, question_id text not null references questions(question_id),
  field text, source_file text, source_hash text, page text, question_no text, original text, corrected text,
  reason text not null, evidence text not null, fix_class text);
create table expert_batches (batch_id text, question_id text references questions(question_id), cluster text, reasons text,
  screen text, primary key (batch_id, question_id));
create view activation_ready as select * from questions where final_class='A' and duplicate_of is null;
create view expert_pending as select * from questions where expert_required=1 and duplicate_of is null;
create view tech_recoverable as select * from questions where final_class='C' and duplicate_of is null;
create view quarantine as select * from questions where final_class='Q';
create view invalid as select * from questions where final_class='X';
create view difficulty_unknown as select * from questions where difficulty_level_5='UNKNOWN' and duplicate_of is null;
"""


def write_db_file(qs, ctx) -> dict:
    if "ai_ustoz" in DB.name or "production" in str(DB).lower():
        raise RuntimeError("production baza taqiqlangan")
    DB.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if DB.exists():
        backup = DB.with_suffix(".db.bak")
        shutil.copy2(DB, backup)
    tmp = DB.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()
    c = sqlite3.connect(str(tmp))
    c.execute("pragma foreign_keys=on")
    c.executescript(SCHEMA)
    with c:
        c.execute("insert into meta values ('build_version', ?)", (BUILD_VERSION,))
        # dublikat bo'lmaganlar avval (FK)
        for q in sorted(qs, key=lambda q: (bool(q["duplicate_of"]), q["question_id"])):
            c.execute("insert into questions values (" + ",".join("?" * 33) + ")", (
                q["question_id"], q["canonical_id"], "biology", q["book"], q["source_path"], q["source_hash"],
                str(q["source_page"]), q["source_question_no"], q["question_type"], q["text"], q["topic_id"],
                q["subtopic_id"], q["mapping_status"], q["mapping_evidence"], q["source_key"],
                q["computed_diagnostic_key"], q["answer_status"], q["key_evidence"], q["content_status"],
                q["final_class"], "UNKNOWN", q["difficulty_status"], q["rubric_candidate"], q["expert_required"],
                " ".join(q["expert_reasons_final"]), " ".join(sorted(set(q["blockers"]))), q.get("media_status", ""),
                q.get("image_path", ""), q["duplicate_of"] or None, q["origin"], q["content_hash_final"], 0, 0))
            for k, v in q["options"].items():
                c.execute("insert into options values (?,?,?,?)", (q["question_id"], "L", k, v))
            for k, v in q["right"].items():
                c.execute("insert into options values (?,?,?,?)", (q["question_id"], "R", k, v))
        for x in ctx.corr:
            c.execute("insert into corrections values (?,?,?,?,?,?,?,?,?,?,?,?)", tuple(x[k] for k in (
                "correction_id", "question_id", "field", "source_file", "source_hash", "page", "question_no",
                "original", "corrected", "reason", "evidence", "fix_class")))
        for b in rcsv("FINAL_EXPERT_BATCHES.csv"):
            c.execute("insert into expert_batches values (?,?,?,?,?)", (b["batch_id"], b["question_id"], b["cluster"],
                                                                     b["reasons"], b["screen"]))
    qc = c.execute("pragma quick_check").fetchone()[0]
    ic = c.execute("pragma integrity_check").fetchone()[0]
    fk = c.execute("pragma foreign_key_check").fetchall()
    views = {v: c.execute(f"select count(*) from {v}").fetchone()[0] for v in
             ("activation_ready", "expert_pending", "tech_recoverable", "quarantine", "invalid", "difficulty_unknown")}
    c.close()
    tmp.replace(DB)
    return {"path": str(DB.relative_to(M.ILDIZ)), "backup": str(backup.relative_to(M.ILDIZ)) if backup else "",
            "quick_check": qc, "integrity_check": ic, "foreign_key_violations": len(fk), "views": views}


if __name__ == "__main__":
    r = build(write_db="--no-db" not in sys.argv)
    print(json.dumps({k: v for k, v in r.items() if k not in ("INVARIANTS",)}, ensure_ascii=False, indent=1))
    print("INVARIANTS FAIL:", [k for k, v in r["INVARIANTS"].items() if not v])
