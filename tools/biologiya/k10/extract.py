# -*- coding: utf-8 -*-
"""Har manba uchun savol instansiyalarini chiqaruvchi handler'lar.

Har handler: (source_row) -> dict(pages_processed, instances[], images[], notes[], status)
Xato bitta manbani to'xtatadi, butun ishni emas (build.py da try/except).
Natija generated/biology/cache/<source_id>.json da keshlanadi (sha256 + versiya).
"""
from __future__ import annotations

import html as htmlmod
import json
import re
from pathlib import Path

from tools.biologiya.k10 import detect as D
from tools.biologiya.k10.layout import bet_satrlari, ocr_satrlari
from tools.biologiya.overnight import manba as M
from tools.biologiya.overnight import nmt_parser

VERSION = "k10-extract/1.3"
GEN = M.ILDIZ / "generated" / "biology"
OCR_NEW = GEN / "ocr"


def _src() -> Path:
    return M.manba_ildizi()


# ------------------------------------------------------------------ atom -> instansiya
def atom_row(a: D.Atom, meta: dict, method: str, verification: str) -> dict:
    opts = a.options or {}
    return {
        "kind": a.kind, "source_page": a.page, "source_question_no": a.no,
        "source_section": a.paragraph, "zone": a.zone,
        "question_text_original": a.text,
        "options": opts, "right": a.right or {},
        "source_correct_key": a.key or "", "key_evidence": a.key_evidence or "",
        "open_answer": "", "explanation": "", "source_quote_reference": a.key_evidence or "",
        "flags": list(a.flags),
        "extraction_method": method, "verification_status": verification,
    }


# ------------------------------------------------------------------ matnli PDF darslik
def textbook_pdf(row: dict) -> dict:
    import fitz
    p = _src().parents[1] / row["path"]
    d = fitz.open(str(p))
    try:
        sahifalar = [(i + 1, bet_satrlari(d[i])) for i in range(d.page_count)]
        bo_sh = sum(1 for _, s in sahifalar if not s)
    finally:
        d.close()
    atoms = D.ajrat(sahifalar)
    level = row["source_level"]
    ocrish = row["path"].endswith("drs1011.pdf")          # 1990 skan — matn qatlami OCR sifatida
    method = "PDF_TEXT_LAYER_OCR_QUALITY" if ocrish else "PDF_TEXT_LAYER"
    ver = "OCR_DRAFT" if ocrish else "SOURCE_TEXT_EXTRACTED"
    return {"pages_processed": len(sahifalar), "empty_pages": bo_sh,
            "instances": [atom_row(a, row, method, ver) for a in atoms],
            "status": "OK" if level else "OK"}


# ------------------------------------------------------------------ skan darslik (OCR)
def _ocr_pages(kod: str) -> dict[int, dict]:
    out: dict[int, dict] = {}
    old = _src() / "06_ocr" / kod
    if old.exists():
        for p in old.glob("p*.json"):
            r = json.loads(p.read_text(encoding="utf-8"))
            out[r["pdf_bet"]] = {"src": "06_ocr (oldingi OCR_DRAFT)", "rec": r}
    new = OCR_NEW / kod
    if new.exists():
        for p in new.glob("p*.json"):
            r = json.loads(p.read_text(encoding="utf-8"))
            out[r["pdf_bet"]] = {"src": "generated/biology/ocr (RapidOCR, OCR_DRAFT)", "rec": r}
    return out


def _old_ocr_satrlar(rec: dict) -> list[str]:
    # 06_ocr formatida width yo'q — quti koordinatalaridan taxminiy
    xs = [p[0] for b in rec.get("bloklar", []) for p in b["quti"]]
    rec = dict(rec)
    rec["width"] = max(xs) + 50 if xs else 1000
    for b in rec.get("bloklar", []):
        b.setdefault("ocr_text", b.get("normal_text", ""))
    return ocr_satrlari(rec)


def scanned_pdf(row: dict) -> dict:
    kod = Path(row["path"]).stem
    pages = _ocr_pages(kod)
    total = M.pdf_bet_soni(_src().parents[1] / row["path"]) or 0
    sahifalar = []
    for b in sorted(pages):
        rec = pages[b]["rec"]
        satr = ocr_satrlari(rec) if "width" in rec else _old_ocr_satrlar(rec)
        sahifalar.append((b, satr))
    atoms = D.ajrat(sahifalar)
    inst = [atom_row(a, row, "OCR_RAPIDOCR", "OCR_DRAFT") for a in atoms]
    return {"pages_processed": len(sahifalar), "pages_total": total,
            "ocr_missing_pages": total - len(sahifalar), "instances": inst,
            "status": "OK" if len(sahifalar) == total else "OCR_PARTIAL"}


# ------------------------------------------------------------------ UzBMB namunaviy testlar
def nmt_pdf(row: dict) -> dict:
    p = _src().parents[1] / row["path"]
    kutil = {"nmt01": 45, "nmt02": 30, "nmt04": 30}[p.stem]
    qs = nmt_parser.ajrat(p, kutilgan=kutil)
    inst = []
    for q in qs:
        kind = "OPEN" if q.ochiq else ("TEST" if len(q.variantlar) == 4 else "SHARED_SCALE")
        inst.append({
            "kind": kind, "source_page": q.betlar[0], "source_pages": q.betlar,
            "source_question_no": str(q.raqam), "source_section": "", "zone": "",
            "question_text_original": q.stem,
            "options": q.variantlar, "right": {},
            "source_correct_key": q.kalit or "",
            "key_evidence": (f"PDF «To‘g‘ri javob: {q.kalit}»" if q.kalit else ""),
            "open_answer": "", "explanation": q.izoh, "source_quote_reference": q.manba_matn,
            "flags": (["OPTION_D_EXPLANATION_SPLIT_HEURISTIC"] if p.stem == "nmt02" else [])
                     + ([f"OPEN_PARTS:{','.join(q.ochiq_qismlar)}"] if q.ochiq_qismlar else [])
                     + ([f"SOURCE_BALL:{q.ball}"] if q.ball else []),
            "extraction_method": "PDF_TEXT_LAYER_NMT_PARSER", "verification_status": "SOURCE_TEXT_EXTRACTED",
        })
    return {"pages_processed": M.pdf_bet_soni(p) or 0, "instances": inst, "status": "OK"}


# ------------------------------------------------------------------ boshqa PDF (spec, dastur)
def other_pdf(row: dict) -> dict:
    import fitz
    p = _src().parents[1] / row["path"]
    d = fitz.open(str(p))
    try:
        sahifalar = [(i + 1, bet_satrlari(d[i])) for i in range(d.page_count)]
    finally:
        d.close()
    bo_sh = sum(1 for _, s in sahifalar if not s)
    if bo_sh == len(sahifalar):
        kod = p.stem
        pages = _ocr_pages(kod)
        if pages:
            sahifalar = [(b, ocr_satrlari(pages[b]["rec"])) for b in sorted(pages)]
            return {"pages_processed": len(sahifalar), "instances": [], "status": "OCR_ONLY_NO_QUESTIONS",
                    "note": "skan hujjat; savol emas (spetsifikatsiya/statistika)"}
        return {"pages_processed": 0, "instances": [], "status": "SCAN_NOT_OCR"}
    atoms = [a for a in D.ajrat(sahifalar) if a.kind in ("TEST", "MATCHING", "SEQUENCE")]
    # spec/dastur hujjatlarida «?»li satrlar maqsad/izoh — savol emas; faqat variantli test bo'lsa olinadi
    return {"pages_processed": len(sahifalar),
            "instances": [atom_row(a, row, "PDF_TEXT_LAYER", "SOURCE_TEXT_EXTRACTED") for a in atoms],
            "status": "OK_SPEC_DOC"}


# ------------------------------------------------------------------ Telegram snapshot
def telegram_html(row: dict) -> dict:
    p = _src().parents[1] / row["path"]
    s = p.read_text(encoding="utf-8", errors="replace")
    inst = []
    for m in re.finditer(r'<div class="tgme_widget_message_poll js-poll">(.*?)</div>\s*</a>', s, re.S):
        blok = m.group(1)
        sq = re.search(r'tgme_widget_message_poll_question">(.*?)</div>', blok, re.S)
        href = re.search(r'tgme_widget_message_poll_options" href="([^"]+)"', blok)
        opts = [htmlmod.unescape(re.sub("<[^>]+>", "", o)).strip()
                for o in re.findall(r'tgme_widget_message_poll_option_text">(.*?)</div>', blok, re.S)]
        matn = htmlmod.unescape(re.sub(r"<[^>]+>", " ", sq.group(1))).strip() if sq else ""
        inst.append({
            "kind": "TEST", "source_page": href.group(1) if href else "", "source_question_no": "",
            "source_section": "", "zone": "", "question_text_original": re.sub(r"\s+", " ", matn),
            "options": {chr(97 + i): o for i, o in enumerate(opts)}, "right": {},
            "source_correct_key": "", "key_evidence": "", "open_answer": "", "explanation": "",
            "source_quote_reference": href.group(1) if href else "",
            "flags": ["TELEGRAM_POLL", "VOTE_PERCENT_IS_NOT_KEY", "SOURCE_RIGHTS_UNRESOLVED"],
            "extraction_method": "HTML_SNAPSHOT", "verification_status": "THIRD_PARTY_SNAPSHOT",
        })
    return {"pages_processed": 1, "instances": inst, "status": "OK"}


# ------------------------------------------------------------------ DjVu
def djvu_bin(row: dict) -> dict:
    import struct
    p = _src().parents[1] / row["path"]
    b = p.read_bytes()
    if b[:8] != b"AT&TFORM":
        return {"pages_processed": 0, "instances": [], "status": "UNRESOLVED_FORMAT", "note": "DjVu magic yo'q"}
    # chunk hisobi (faqat o'qish)
    cnt: dict = {}

    def walk(off, end):
        while off + 8 <= end:
            cid = b[off:off + 4].decode("latin1")
            ln = struct.unpack(">I", b[off + 4:off + 8])[0]
            if cid == "FORM":
                sub = b[off + 8:off + 12].decode("latin1")
                cnt["FORM:" + sub] = cnt.get("FORM:" + sub, 0) + 1
                walk(off + 12, off + 8 + ln)
            else:
                cnt[cid] = cnt.get(cid, 0) + 1
            off += 8 + ln + (ln & 1)
    walk(4, len(b))
    pages = cnt.get("FORM:DJVU", 0)
    txt = cnt.get("TXTz", 0)
    return {"pages_processed": 0, "pages_total": pages, "instances": [], "status": "UNRESOLVED_FORMAT",
            "note": (f"DjVu {pages} bet; TXTz matn qatlami {txt} bet (BZZ siqilgan). " if txt else
                     f"DjVu {pages} bet; matn qatlami yo'q (faqat JB2/IW44 rasm). ")
            + "Lokal dekoder yo'q: ddjvu/djvutxt/mutool o'rnatilmagan, WinDjView statik (CLI yo'q), "
              "ABBYY FineCmd GUI ochib qotdi (sinab ko'rildi, to'xtatildi)."}


HANDLERS = {
    "TEXTBOOK_TEXT": textbook_pdf, "TEXTBOOK_SCAN": scanned_pdf, "NMT": nmt_pdf, "OTHER_PDF": other_pdf,
    "TELEGRAM": telegram_html, "DJVU": djvu_bin,
}


def handler_for(row: dict) -> str | None:
    path = row["path"]
    st = row["status"]
    if st.startswith("AI_GENERATED") or row["source_type"] in ("AI_GENERATED_QUESTIONS", "AI_DERIVED_THEORY",
                                                                  "AI_CONTENT_GENERATOR_CODE", "AI_DRAFT_METADATA"):
        return None
    if path.endswith(".bin"):
        return "DJVU"
    if path.endswith(".html") and "/09_import/tg" in path:
        return "TELEGRAM"
    if path.endswith(".pdf"):
        stem = Path(path).stem
        if stem in ("nmt01", "nmt02", "nmt04"):
            return "NMT"
        if stem in ("drs06a", "drs08a"):
            return "TEXTBOOK_SCAN"
        if row["source_type"] in ("TEXTBOOK", "TEXTBOOK_ARCHIVE"):
            return "TEXTBOOK_TEXT"
        return "OTHER_PDF"
    return None
