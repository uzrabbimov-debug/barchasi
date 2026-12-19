# -*- coding: utf-8 -*-
"""Biologiya — to'liq manba auditi va import-ready paket.

    venv/Scripts/python.exe -m tools.biologiya.overnight.build

Manba papkasi (`fanlar/biologiya`, gitignored) FAQAT o'qiladi. Natija:
`audit/biologiya/*.csv`, `BIOLOGY_COMPLETION_REPORT.md`, `metrics.json`.

Qat'iy qoidalar (UZZEHN, 2026-09-19 overnight prompt):
  * taksonomiya / nazariya / savol / javob / qiyinlik / rasm TO'QILMAYDI;
  * AI yozgan draft (UZZEHN_GENERATED_DRAFT, UZZEHN_DERIVED) kanonik
    kontent sifatida hisoblanmaydi — karantin ro'yxatida saqlanadi;
  * manba topilmasa — MISSING / UNKNOWN, sababi bilan;
  * "0" yashirilmaydi.
"""
from __future__ import annotations

import csv
import html as htmlmod
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from tools.biologiya.overnight import manba as M
from tools.biologiya.overnight import nmt_parser

SANA = "2026-09-19"
TAX_SHA_KUTILGAN = "b0fb8eda83fa076e1abe3738a21cfc319c6f08a9b62580ebdcb1ee62149ec30e"
MS_SAVOL = 40            # spec01: 40 ta Rasch topshiriq (+3 O2 yozma)
MOCK_MAQSAD = 50

# ------------------------------------------------------------------ yozish
def yoz_csv(nom: str, qatorlar: list[dict], ustunlar: list[str]) -> Path:
    M.AUDIT.mkdir(parents=True, exist_ok=True)
    yol = M.AUDIT / nom
    with open(yol, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar, extrasaction="raise")
        w.writeheader()
        for q in qatorlar:
            w.writerow({k: ("" if q.get(k) is None else q.get(k)) for k in ustunlar})
    return yol


def _j(x) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True)


# ================================================================== 1. INVENTAR
DARSLIK_META = {
    # kod: (title, author, publisher, year, edition_note, language)
    "drs06a": ("Biologiya (Botanika) 6-sinf", "O'. Pratov va boshqalar", "O'zbekiston, Toshkent", "2017", "MOS (skan, matn qatlami yo'q)", "uz-Latn"),
    "drs07a": ("Biologiya (Zoologiya) 7-sinf", "O. Mavlonov", "O'zbekiston milliy ensiklopediyasi", "2017", "MOS", "uz-Latn"),
    "drs08a": ("Biologiya (Odam va uning salomatligi) 8-sinf", "O. Mavlonov, T. Tilavov, B. Aminov", "O'qituvchi, Toshkent", "2019", "MOS (skan, matn qatlami yo'q)", "uz-Latn"),
    "drs08b": ("Odam va uning salomatligi 8-sinf", "B. Aminov, T. Tilavov, O. Mavlonov", "O'qituvchi, Toshkent", "2014", "NASHR FARQI — nmt02 2019-nashrga iqtibos qiladi", "uz-Latn"),
    "drs09a": ("Biologiya (Sitologiya va genetika asoslari) 9-sinf", "A. Zikiryayev, A. To'xtayev", "Ziyouz nusxasi", "2014", "NASHR FARQI — nmt02 2019-nashrga iqtibos qiladi", "uz-Latn"),
    "drs09b": ("Biologiya 9-sinf (oliygoh nusxasi)", "A. Zikiryayev va boshqalar", "oliygoh.uz", "UNKNOWN", "yil ko'rsatilmagan", "uz-Latn"),
    "drs10a": ("Biologiya 10-sinf", "J. Tolipova, M. Umaraliyev", "Ziyouz nusxasi", "2017", "NASHR FARQI — nmt02 A. G'afurov 10-sinf (Sharq, 2017) ga iqtibos qiladi", "uz-Latn"),
    "drs11a": ("Biologiya 11-sinf", "A. G'afurov va boshqalar", "Sharq, Toshkent", "2018", "MOS", "uz-Latn"),
    "drs1011": ("Umumiy biologiya 10-11 sinf", "Yu. I. Polyanskiy", "Ziyouz nusxasi", "1990", "ESKIRGAN (1990) — arxiv", "uz"),
}
IMPORT_META: dict[str, dict] = {}


def _import_manifest(src: Path) -> None:
    p = src / "09_import" / "_manifest.json"
    if p.exists():
        for x in json.loads(p.read_text(encoding="utf-8")):
            IMPORT_META[x["nomzod"]["id"]] = x


def _tasnif(rel: str, src: Path) -> dict:
    """Bitta fayl uchun (source_type, level, status, title, …)."""
    r = rel.replace("\\", "/")
    nom = Path(r).name
    stem = Path(r).stem
    d: dict = {"source_type": "OTHER", "source_level": "D", "status": "INVENTORIED",
               "title": "", "author": "", "publisher": "", "year": "", "edition": "", "language": ""}
    if nom == ".gitkeep":
        d.update(source_type="PLACEHOLDER", status="EMPTY_PLACEHOLDER")
    elif r.startswith("01_pdf/") and nom.endswith(".pdf"):
        t = DARSLIK_META.get(stem)
        d.update(source_type="TEXTBOOK", source_level="A", status="CANONICAL_SOURCE")
        if t:
            d.update(title=t[0], author=t[1], publisher=t[2], year=t[3], edition=t[4], language=t[5])
        if stem in ("drs06a", "drs08a"):
            d["status"] = "CANONICAL_SOURCE_SCAN_OCR_PARTIAL"
    elif r.startswith("99_archive/"):
        t = DARSLIK_META.get(stem)
        d.update(source_type="TEXTBOOK_ARCHIVE", source_level="C", status="ARCHIVE_OUTDATED")
        if t:
            d.update(title=t[0], author=t[1], publisher=t[2], year=t[3], edition=t[4], language=t[5])
    elif r.startswith("05_taksonomiya/") and nom.endswith(".pdf"):
        meta = IMPORT_META.get(stem, {}).get("nomzod", {})
        d.update(source_type="OFFICIAL_SPEC" if stem.startswith("spec") else "OFFICIAL_CURRICULUM",
                 source_level="A", status="CANONICAL_SOURCE", title=meta.get("nom", ""),
                 publisher=meta.get("manba", ""), year=str(meta.get("yil", "")), language="uz-Latn")
        if stem == "spec04":
            d["status"] = "CANONICAL_SOURCE_SCAN_NOT_OCR"
    elif r.startswith("04_mock/") and nom.endswith(".pdf"):
        meta = IMPORT_META.get(stem, {}).get("nomzod", {})
        d.update(source_type="OFFICIAL_SAMPLE_TEST", source_level="A", status="CANONICAL_SOURCE",
                 title=meta.get("nom", ""), publisher=meta.get("manba", ""),
                 year=str(meta.get("yil", "")), language="uz-Latn")
        if stem == "nmt03":
            d.update(source_type="OFFICIAL_SPEC", status="MISCLASSIFIED_SPEC_NOT_TEST")
    elif r.startswith("09_import/"):
        meta = IMPORT_META.get(stem, {})
        nz = meta.get("nomzod", {})
        if nom.endswith(".bin"):
            d.update(source_type="TEXTBOOK_DJVU", source_level="A", status="REJECTED_FORMAT_DJVU_UNCONVERTED",
                     title=nz.get("nom", ""), publisher=nz.get("manba", ""), year=str(nz.get("yil", "")))
        elif nom.endswith(".html"):
            d.update(source_type="TELEGRAM_CHANNEL_SNAPSHOT", source_level="D", status="LEAD_ONLY_COPYRIGHT_UNVERIFIED",
                     title=nz.get("nom", ""), publisher=nz.get("manba", ""))
        elif stem == "spec02":
            d.update(source_type="OFFICIAL_SPEC", source_level="A", status="DUPLICATE_OF_spec01",
                     title=nz.get("nom", ""), publisher=nz.get("manba", ""), year=str(nz.get("yil", "")))
        else:
            d.update(source_type="IMPORT_METADATA", source_level="C", status="METADATA")
    elif r.startswith("03_test_baza/draft/"):
        d.update(source_type="AI_GENERATED_QUESTIONS", source_level="D", status="AI_GENERATED_EXCLUDED")
    elif r.startswith("03_test_baza/"):
        d.update(source_type="AI_DRAFT_METADATA", source_level="D", status="METADATA")
    elif r.startswith("06_nazariya/"):
        d.update(source_type="AI_DERIVED_THEORY", source_level="D", status="AI_GENERATED_EXCLUDED")
    elif r.startswith("06_ocr/"):
        if nom.endswith(".png"):
            d.update(source_type="OCR_PAGE_IMAGE", source_level="C", status="DERIVED_PAGE_RENDER")
        else:
            d.update(source_type="OCR_TEXT", source_level="C", status="OCR_DRAFT_UNREVIEWED")
    elif r.startswith("04_mock/"):
        d.update(source_type="EXTRACTION_JSON", source_level="C", status="DERIVED_PARTIAL_EXTRACT")
    elif r.startswith("05_taksonomiya/"):
        if stem == "BIO_MS_TAXONOMY_V1":
            d.update(source_type="TAXONOMY_JSON", source_level="C", status="MECHANICAL_PARSE_OF_spec01")
        else:
            d.update(source_type="TAXONOMY_METADATA", source_level="C", status="METADATA")
    elif r.startswith("tools/biologiya/kontent/"):
        d.update(source_type="AI_CONTENT_GENERATOR_CODE", source_level="D", status="AI_GENERATED_EXCLUDED")
    elif nom.endswith((".xlsx", ".md")) or r.startswith("data/"):
        d.update(source_type="DERIVED_REPORT", source_level="C", status="REPORT")
    return d


def inventar(src: Path) -> list[dict]:
    _import_manifest(src)
    repo = M.repo_ildizi()
    fayllar: list[tuple[str, Path]] = []
    for p in sorted(src.rglob("*")):
        if p.is_file():
            fayllar.append((p.relative_to(src).as_posix(), p))
    for extra in ("data/fanlar/biologiya", "tools/biologiya/kontent"):
        base = repo / extra
        if base.is_dir():
            for p in sorted(base.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    fayllar.append((p.relative_to(repo).as_posix(), p))
    qatorlar = []
    for i, (rel, p) in enumerate(fayllar, 1):
        t = _tasnif(rel, src)
        fmt = p.suffix.lower().lstrip(".") or "none"
        bet = M.pdf_bet_soni(p) if fmt == "pdf" else None
        rasm = video = None
        if fmt == "pdf" and bet:
            rasm = sum(M.pdf_rasm_soni(str(p)))
        elif fmt in ("png", "jpg", "jpeg", "svg"):
            rasm = 1
        elif fmt == "html":
            s = p.read_text(encoding="utf-8", errors="replace")
            rasm = s.count("tgme_widget_message_photo_wrap")
            video = s.count("tgme_widget_message_video_player")
        elif fmt in ("mp4", "mov", "webm"):
            video = 1
        qatorlar.append({
            "source_id": f"BIOSRC-{i:04d}",
            "path": ("fanlar/biologiya/" + rel) if not rel.startswith(("data/", "tools/")) else rel,
            "sha256": M.sha256(p), "size": p.stat().st_size, "format": fmt,
            **t,
            "page_count": bet, "question_count": None, "theory_pages": None,
            "image_count": rasm, "video_count": video,
        })
    return qatorlar


# ================================================================== 2. TAKSONOMIYA
def taksonomiya(src: Path) -> tuple[list[dict], dict, list[dict]]:
    tp = src / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
    sha = M.sha256(tp)
    t = json.loads(tp.read_text(encoding="utf-8"))
    spec = src / "05_taksonomiya" / "spec01.pdf"
    spec_sha = M.sha256(spec)
    betlar = M.pdf_betlar(str(spec))
    spec_norm = M.norm(" ".join(betlar))
    spec_bet_norm = [M.norm(b) for b in betlar]
    qatorlar = []
    for n in t["tugunlar"]:
        nom = n["nom"]
        soz = M.sozlar(nom, 4)
        bet = n["manba"].get("bet")
        # dalil: tugun nomining so'zlari spec01 ko'rsatilgan betida (yoki hujjatda)
        # uchraydimi — so'z o'zagi (6 harf) bo'yicha
        def ulush(matn: str) -> float:
            if not soz:
                return 1.0
            return sum(1 for w in soz if w[:6] in matn) / len(soz)
        u_bet = ulush(spec_bet_norm[bet - 1]) if bet and 0 < bet <= len(betlar) else 0.0
        u_hujjat = ulush(spec_norm)
        # nom sahifa ustunlariga bo'linib ketgan bo'lishi mumkin, shuning uchun hujjat bo'yicha ham
        if u_bet >= 0.8:
            st = "VERIFIED_IN_SOURCE_PAGE"
        elif u_hujjat >= 0.8:
            st = "VERIFIED_IN_SOURCE_DOC"
        else:
            st = "NOT_FOUND_IN_SOURCE"
        izoh = []
        if n.get("korib_chiqish") and n["korib_chiqish"] != "OK":
            izoh.append(f"korib_chiqish={n['korib_chiqish']}")
        qatorlar.append({
            "topic_id": n["id"], "topic_name": nom, "level": n["daraja"],
            "parent": n.get("ota") or "", "section": n["id"][:3],
            "source": "spec01.pdf", "source_sha256": spec_sha, "source_page": bet,
            "source_method": n["manba"].get("usul", ""),
            "evidence_page_match": round(u_bet, 3), "evidence_doc_match": round(u_hujjat, 3),
            "status": st, "mapping_notes": "; ".join(izoh),
        })
    # ma'lum TCR / TAXONOMY_GAP yozuvlari (oldingi batch hujjatlaridan, izoh sifatida)
    tcr = {
        "B05.M01": "TAXONOMY_GAP: endokrin sistema uchun alohida qismiy tugun yo'q (Batch checkpoint 12c, navbat #5) — EXPERT_REQUIRED",
        "B07.M04": "TAXONOMY_GAP: drs11a 35-§ (filogenez umumiy tavsifi) uchun tugun yo'q — EXPERT_REQUIRED",
        "B04.M02.Q04": "SOURCE_BLOCKED: oilalar tavsifi mavjud 8 darslikda topilmadi (5-sinf Botanika DjVu konvertatsiya qilinmagan)",
    }
    for q in qatorlar:
        if q["topic_id"] in tcr:
            q["mapping_notes"] = "; ".join(x for x in (q["mapping_notes"], tcr[q["topic_id"]]) if x)
    meta = {"versiya": t["versiya"], "sha256": sha, "sha_lock_ok": sha == TAX_SHA_KUTILGAN,
            "soni": t["soni"], "spec_sha256": spec_sha,
            "spec_manifest_sha_ok": t.get("manba_sha256") == spec_sha}

    # boshqa taksonomiya nomzodlari bilan solishtirish
    comp = []
    comp.append({"candidate": "BIO_MS_TAXONOMY_V1.json", "source_authority": "A (spec01 UzBMB 2025, mexanik parse)",
                 "version": t["versiya"], "date": t.get("yaratilgan", ""),
                 "topic_count": f"bolim={t['soni']['bolim']}; mavzu={t['soni']['mavzu']}; qismiy={t['soni']['qismiy']}",
                 "coverage": "MS imtihonining barcha 9 bo'limi", "decision": "CANONICAL (manba dalili bilan)"})
    sp = src / "05_taksonomiya" / "_spec_taksonomiya.json"
    if sp.exists():
        s = json.loads(sp.read_text(encoding="utf-8"))
        mat = s.get("imtihon_matritsasi", [])
        comp.append({"candidate": "_spec_taksonomiya.json", "source_authority": "A (spec01 IV-bo'lim)",
                     "version": "", "date": "", "topic_count": f"imtihon_bolimi={len(mat)}; savol={sum(x.get('savol_soni', 0) for x in mat)}",
                     "coverage": "savol raqami → bo'lim matritsasi", "decision": "BLUEPRINT (taksonomiya emas)"})
    db = src / "05_taksonomiya" / "_dastur_boblar.json"
    if db.exists():
        dd = json.loads(db.read_text(encoding="utf-8"))
        comp.append({"candidate": "_dastur_boblar.json", "source_authority": "A (dast06–dast11 o'quv dasturlari)",
                     "version": "", "date": "", "topic_count": f"yozuv={len(dd) if isinstance(dd, list) else len(dd.keys())}",
                     "coverage": "6,7,8,9,11-sinf (10-sinf dasturi yo'q)", "decision": "CROSS_REFERENCE (MS taksonomiyasi emas)"})
    mu = src / "05_taksonomiya" / "_darslik_mundarija.json"
    if mu.exists():
        mm = json.loads(mu.read_text(encoding="utf-8"))
        comp.append({"candidate": "_darslik_mundarija.json", "source_authority": "A (darslik mundarijalari)",
                     "version": "", "date": "", "topic_count": f"paragraf={sum(1 for x in mm if x['tur']=='paragraf')}; bob={sum(1 for x in mm if x['tur']=='bob')}",
                     "coverage": "drs07a/08b/09a/09b/10a/11a", "decision": "THEORY_LOCATOR (taksonomiya emas)"})
    comp.append({"candidate": "Biologiya_taksonomiya.xlsx", "source_authority": "C (hosila hisobot)", "version": "",
                 "date": "", "topic_count": "", "coverage": "", "decision": "DERIVED — V1 dan"})
    comp.append({"candidate": "DB topics(subject_id=7)", "source_authority": "C", "version": "", "date": "",
                 "topic_count": "0", "coverage": "bo'sh", "decision": "EMPTY"})
    return qatorlar, meta, comp


# ================================================================== 3. NAZARIYA
FORMULA = re.compile(r"\b(?:[A-Z][a-z]?\d{0,2}){2,}\b")
KIMYO_OK = re.compile(r"\d")
RASM_REF = re.compile(r"\b(\d{1,3})\s*[-–]\s*rasm", re.I)
JADVAL_REF = re.compile(r"\b(\d{1,2})\s*[-–]\s*jadval", re.I)
KIRILL = re.compile(r"[а-яА-ЯёЁ]")
STOP = {"organizmlar", "organizmlarning", "ularning", "hamda", "asosiy", "umumiy", "xususiyatlari",
        "ahamiyati", "tuzilishi", "o'zaro", "ozaro", "haqida", "qonuniyatlar", "biologik"}


def _ocr_bet(src: Path, kod: str, bet: int) -> str | None:
    p = src / "06_ocr" / kod / f"p{bet:03d}.json"
    if not p.exists():
        return None
    y = json.loads(p.read_text(encoding="utf-8"))
    return " ".join(b.get("normal_text", "") for b in y.get("bloklar", []))


SKAN = {"drs06a", "drs08a"}


def _bet_matn(src: Path, kod: str, bet: int) -> str | None:
    if kod in SKAN:
        return _ocr_bet(src, kod, bet)
    p = src / "01_pdf" / f"{kod}.pdf"
    if not p.exists():
        return None
    bb = M.pdf_betlar(str(p))
    return bb[bet - 1] if 0 < bet <= len(bb) else None


def _paragraflar(src: Path) -> dict[str, list[dict]]:
    """kod → [{belgi, nom, pdf_bet}] (kitob beti + ofset)."""
    natija: dict[str, list[dict]] = defaultdict(list)
    mu = src / "05_taksonomiya" / "_darslik_mundarija.json"
    if not mu.exists():
        return natija
    for b in json.loads(mu.read_text(encoding="utf-8")):
        if b["tur"] != "paragraf" or not b.get("bet"):
            continue
        kod = b["darslik"]
        natija[kod].append({"belgi": b["belgi"], "nom": b["nom"], "kitob_bet": b["bet"]})
    for kod, lst in natija.items():
        of = _ofset(src, kod)
        for x in lst:
            x["pdf_bet"] = x["kitob_bet"] + of
        lst.sort(key=lambda z: z["pdf_bet"])
    return natija


def _ofset(src: Path, kod: str) -> int:
    p = src / "01_pdf" / f"{kod}.pdf"
    if not p.exists():
        return 0
    nom = []
    for i, t in enumerate(M.pdf_betlar(str(p))):
        for m in re.finditer(r"^\s*(\d{1,3})\s*$", t, re.M):
            n = int(m.group(1))
            if abs(i + 1 - n) <= 12:
                nom.append(i + 1 - n)
    if not nom:
        return 0
    nom.sort()
    return nom[len(nom) // 2]


def nazariya(src: Path, tax: list[dict]) -> tuple[list[dict], list[dict]]:
    """Har qismiy tugun uchun darslik bet oralig'i (real nazariya manbasi).

    06_nazariya dagi AI matni ISHLATILMAYDI; undan faqat agent taklif
    qilgan (kitob, bet) ko'rsatkichlari olinadi va darslik betida
    mexanik tekshiriladi.
    """
    qismiy = [q for q in tax if q["level"] == "qismiy"]
    fayllar = {p.stem: p for p in (src / "06_nazariya").rglob("*.json") if p.parent.name == "subtopics"}
    parag = _paragraflar(src)
    bet_egasi: dict[tuple[str, int], list[str]] = defaultdict(list)
    birliklar = []
    ai_quarantine = []
    for q in qismiy:
        sid = q["topic_id"]
        p = fayllar.get(sid)
        if not p:
            birliklar.append({"sid": sid, "q": q, "refs": {}, "terms": [], "ai": None})
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        refs: dict[str, set[int]] = defaultdict(set)
        terms: list[tuple[str, str, int]] = []
        for tm in d.get("terminlar", []):
            if tm.get("kitob") and tm.get("bet"):
                refs[tm["kitob"]].add(int(tm["bet"]))
                terms.append((tm["termin"], tm["kitob"], int(tm["bet"])))
        for b in d.get("bloklar", []):
            for x in b.get("betlar", []) or []:
                if b.get("kitob"):
                    refs[b["kitob"]].add(int(x))
        birliklar.append({"sid": sid, "q": q, "refs": refs, "terms": terms, "ai": d, "path": p})
        for kod, bs in refs.items():
            for b in bs:
                bet_egasi[(kod, b)].append(sid)
        ai_quarantine.append({
            "item_type": "THEORY_TEXT", "item_id": sid,
            "path": "fanlar/biologiya/" + p.relative_to(src).as_posix(),
            "sha256": M.sha256(p), "origin": d.get("content_origin", "UZZEHN_DERIVED"),
            "review_status": d.get("review_status", "AGENT_DRAFT"),
            "block_count": len(d.get("bloklar", [])), "term_count": len(d.get("terminlar", [])),
            "decision": "EXCLUDED_AI_GENERATED — faqat bet ko'rsatkichi audit dalili sifatida ishlatildi",
        })

    qatorlar = []
    n = 0
    for u in birliklar:
        q = u["q"]
        if not u["refs"]:
            n += 1
            qatorlar.append({
                "theory_id": f"BIO-TH-{n:04d}", "topic_id": q["parent"], "subtopic_id": u["sid"],
                "topic_name": q["topic_name"], "source_id": "", "source_path": "",
                "source_page_start": "", "source_page_end": "", "page_list": "", "section_title": "",
                "image_count": 0, "diagram_count": 0, "formula_count": 0, "table_count": 0,
                "term_checked": 0, "term_matched": 0, "term_match_rate": "", "topic_keyword_rate": "",
                "qa_flags": "NO_SOURCE_PAGES", "content_status": "MISSING_THEORY",
                "mapping_status": "MISSING", "expert_status": "EXPERT_REQUIRED",
                "notes": "manbada bet topilmadi (SOURCE_BLOCKED yoki qamralmagan)"})
            continue
        # har kitob alohida birlik
        for kod, bs in sorted(u["refs"].items(), key=lambda kv: -len(kv[1])):
            n += 1
            bs = sorted(bs)
            pdf = src / "01_pdf" / f"{kod}.pdf"
            bet_soni = M.pdf_bet_soni(pdf) if pdf.exists() else 0
            flags = []
            yoq = [b for b in bs if not bet_soni or b > bet_soni or b < 1]
            if yoq:
                flags.append(f"PAGE_OUT_OF_RANGE:{yoq}")
            bosh, oxir = bs[0], bs[-1]
            bosh_joy = [b for b in range(bosh, oxir + 1) if b not in bs]
            if bosh_joy:
                flags.append(f"PAGE_GAP:{len(bosh_joy)}")
            shared = sorted({s for b in bs for s in bet_egasi[(kod, b)] if s != u["sid"]})
            if shared:
                flags.append(f"SHARED_PAGES_WITH:{len(shared)}")
            # term dalili
            tt = [t for t in u["terms"] if t[1] == kod]
            mos = 0
            ocr_yoq = 0
            for termin, _, b in tt:
                matn = _bet_matn(src, kod, b)
                if matn is None:
                    ocr_yoq += 1
                    continue
                nm = M.norm(matn)
                ss = M.sozlar(termin, 4) or [M.norm(termin)]
                if all(w[:6] in nm for w in ss):
                    mos += 1
            if ocr_yoq:
                flags.append(f"NO_TEXT_LAYER_OR_OCR:{ocr_yoq}")
            tekshirilgan = len(tt) - ocr_yoq
            rate = (mos / tekshirilgan) if tekshirilgan else None
            # sahifa belgilari
            rasm = diag = form = jad = 0
            kir = rep = 0
            if pdf.exists():
                rs = M.pdf_rasm_soni(str(pdf))
            else:
                rs = ()
            for b in bs:
                matn = _bet_matn(src, kod, b) or ""
                if kod not in SKAN and 0 < b <= len(rs):
                    rasm += rs[b - 1]
                diag += len(set(RASM_REF.findall(matn)))
                jad += len(set(JADVAL_REF.findall(matn)))
                form += sum(1 for f in FORMULA.findall(matn) if KIMYO_OK.search(f))
                kir += len(KIRILL.findall(matn))
                rep += matn.count("�")
            if kir:
                flags.append(f"CYRILLIC_CHARS_IN_LATIN_TEXT:{kir}")
            if rep:
                flags.append(f"REPLACEMENT_CHAR:{rep}")
            if form:
                flags.append("FORMULA_SUBSCRIPT_FLATTENED_IN_TEXT_LAYER")
            if kod in SKAN:
                flags.append("SCAN_IMAGES_NOT_COUNTED")
            par = [x for x in parag.get(kod, []) if bosh >= x["pdf_bet"] - 0 or oxir >= x["pdf_bet"]]
            sarlavha = ""
            tegishli = [x for x in parag.get(kod, []) if x["pdf_bet"] <= oxir]
            if tegishli:
                ichida = [x for x in tegishli if x["pdf_bet"] >= bosh]
                oldin = [x for x in tegishli if x["pdf_bet"] < bosh]
                tanlov = ([oldin[-1]] if oldin else []) + ichida
                sarlavha = " | ".join(f"{x['belgi']} {x['nom']}" for x in tanlov)
                if len(tanlov) > 1:
                    flags.append(f"MULTI_PARAGRAPH:{len(tanlov)}")
            elif kod in SKAN:
                sarlavha = "UNKNOWN (skan mundarijasida kitob beti yo'q)"
            # ikkinchi, mustaqil dalil: rasmiy tugun nomi (spec01) so'zlari shu betlarda
            birlik_matn = M.norm(" ".join((_bet_matn(src, kod, b) or "") for b in bs))
            kw = [w for w in M.sozlar(q["topic_name"], 5) if w not in STOP]
            kw_rate = (sum(1 for w in kw if w[:6] in birlik_matn) / len(kw)) if kw and birlik_matn else None
            if yoq:
                cs, ms = "MAPPING_PENDING", "PAGE_INVALID"
            elif rate is not None and rate >= 0.8:
                cs, ms = "EXPERT_REVIEW", "SOURCE_PAGES_VERIFIED_AGENT_PROPOSED"
            elif rate is None and kw_rate is not None and kw_rate >= 0.6:
                cs, ms = "EXPERT_REVIEW", "SOURCE_PAGES_KEYWORD_VERIFIED_AGENT_PROPOSED"
            elif rate is None:
                cs, ms = "MAPPING_PENDING", "UNVERIFIABLE_NO_TERM_EVIDENCE"
            else:
                cs, ms = "MAPPING_PENDING", "TERM_EVIDENCE_WEAK"
            qatorlar.append({
                "theory_id": f"BIO-TH-{n:04d}", "topic_id": q["parent"], "subtopic_id": u["sid"],
                "topic_name": q["topic_name"], "source_id": kod,
                "source_path": f"fanlar/biologiya/01_pdf/{kod}.pdf",
                "source_page_start": bosh, "source_page_end": oxir, "page_list": " ".join(map(str, bs)),
                "section_title": sarlavha,
                "image_count": rasm if kod not in SKAN else "UNKNOWN_SCAN", "diagram_count": diag,
                "formula_count": form, "table_count": jad,
                "term_checked": tekshirilgan, "term_matched": mos,
                "term_match_rate": "" if rate is None else round(rate, 3),
                "topic_keyword_rate": "" if kw_rate is None else round(kw_rate, 3),
                "qa_flags": "; ".join(flags), "content_status": cs, "mapping_status": ms,
                "expert_status": "EXPERT_REQUIRED",
                "notes": "bet raqami = PDF beti (1-indeks); matn darslikdan, AI qayta yozmagan"})
    return qatorlar, ai_quarantine


# ================================================================== 4. SAVOLLAR
RASM_SOZ = re.compile(r"\b(rasm\w*|diagramma\w*|sxema\w*|shajara\w*|grafik\w*|tasvirlang\w*)", re.I)
JADVAL_SOZ = re.compile(r"\bjadval\w*", re.I)
GENETIKA = re.compile(r"(genotip|fenotip|allel|duragay|chatishtir|gomozigot|geterozigot|irsiyla|morganid|X\s*xromosoma|autosoma|epista|komplementar|letal)", re.I)
EKOLOGIYA = re.compile(r"(populyatsiya|populatsiya|ekologik piramida|biomassa|zichlig|trofik|produtsent|konsument)", re.I)
HISOB = re.compile(r"(\d+\s*%|\bnechta|\bnecha\b|sonini|miqdorini|massasini|\bkJ\b|\bnm\b)", re.I)
TOPLAM_VARIANT = re.compile(r"^\s*\d+(\s*,\s*\d+)+\s*$")
MOSLASH = re.compile(r"^\s*(?:[a-dI]{1,3}\s*[-–−]\s*\d|[a-d]\s*[-–−])", re.I)


def _savol_turi(stem: str, variantlar: dict, ochiq: bool, rasm: bool) -> str:
    if ochiq:
        if GENETIKA.search(stem):
            return "GENETICS_PROBLEM"
        if EKOLOGIYA.search(stem):
            return "ECOLOGY_PROBLEM"
        return "OPEN"
    if not variantlar:
        return "OTHER"
    v = list(variantlar.values())
    if all(MOSLASH.match(x) for x in v):
        return "MATCHING"
    if all(TOPLAM_VARIANT.match(x) for x in v):
        # «1, 2, 3, 4» tartib bo'lsa — ketma-ketlik
        if all(len(set(x.replace(" ", "").split(","))) == len(x.replace(" ", "").split(",")) >= 3 for x in v) and \
                re.search(r"(ketma-?ketlig|tartib)", stem, re.I):
            return "SEQUENCE"
        return "TRUE_FALSE_COMBO"
    if rasm:
        return "IMAGE_BASED"
    if JADVAL_SOZ.search(stem):
        return "TABLE"
    if GENETIKA.search(stem) and HISOB.search(stem):
        return "GENETICS_PROBLEM"
    return "MCQ_SINGLE"


def _ms_turi(fayl: str, raqam: int) -> str:
    """Manba hujjatidagi o'z tasnifi (bor bo'lsa)."""
    if fayl == "nmt01.pdf":
        # nmt01 tuzilmasi: 1–32 Y1, 33–35 Y2, 36–40 O1, 41–45 O2 (hujjat ichidagi joylashuv)
        if raqam <= 32:
            return "Y1"
        if raqam <= 35:
            return "Y2"
        if raqam <= 40:
            return "O1"
        return "O2"
    return ""


def telegram_savollar(src: Path) -> list[dict]:
    natija = []
    for p in sorted((src / "09_import").glob("tg*.html")):
        s = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'<div class="tgme_widget_message_poll js-poll">(.*?)</div>\s*</a>', s, re.S):
            blok = m.group(1)
            sq = re.search(r'tgme_widget_message_poll_question">(.*?)</div>', blok, re.S)
            tur = re.search(r'tgme_widget_message_poll_type">(.*?)</div>', blok, re.S)
            href = re.search(r'tgme_widget_message_poll_options" href="([^"]+)"', blok)
            opts = [htmlmod.unescape(re.sub("<[^>]+>", "", o)).strip()
                    for o in re.findall(r'tgme_widget_message_poll_option_text">(.*?)</div>', blok, re.S)]
            natija.append({
                "fayl": p.name, "post": href.group(1) if href else "",
                "savol": htmlmod.unescape(re.sub("<[^>]+>", " ", sq.group(1))).strip() if sq else "",
                "tur": htmlmod.unescape(tur.group(1)).strip() if tur else "",
                "variantlar": opts,
            })
    return natija


def savollar(src: Path, inv_by_path: dict) -> tuple[list[dict], dict]:
    mock_dir = src / "04_mock"
    kutilgan = {"nmt01.pdf": 45, "nmt02.pdf": 30, "nmt04.pdf": 30}
    # agent mapping (faqat taklif)
    agent_map = {}
    eq = src / "05_taksonomiya" / "_ekspert_qarorlar.json"
    if eq.exists():
        for x in json.loads(eq.read_text(encoding="utf-8")).get("qarorlar", []):
            agent_map[x["question_id"]] = x
    qatorlar = []
    parsed: dict[str, list] = {}
    for fayl, k in kutilgan.items():
        p = mock_dir / fayl
        qs = nmt_parser.ajrat(p, kutilgan=k)
        parsed[fayl] = qs
        sid = inv_by_path.get(f"fanlar/biologiya/04_mock/{fayl}", {})
        rasm_bet = M.pdf_rasm_soni(str(p))
        chizma_bet = M.pdf_chizma_soni(str(p))
        baza_rasm = min(rasm_bet) if rasm_bet else 0
        for q in qs:
            qid = f"BIO-{Path(fayl).stem.upper()}-Q{q.raqam:02d}"
            stem = q.stem
            rasm_kerak = bool(RASM_SOZ.search(stem)) or any(
                RASM_SOZ.search(v or "") for v in q.variantlar.values())
            bet_rasm = sum(max(0, rasm_bet[b - 1] - baza_rasm) for b in q.betlar)
            bet_chizma = sum(chizma_bet[b - 1] for b in q.betlar)
            turi = _savol_turi(stem, q.variantlar, q.ochiq, rasm_kerak)
            am = agent_map.get(f"NMT02-Q{q.raqam:02d}") if fayl == "nmt02.pdf" else None
            kalit = q.kalit if q.kalit else ""
            kalit_manba = "SOURCE_PDF_ANSWER_LINE" if q.kalit else ""
            flags = []
            if not q.ochiq and len(q.variantlar) != 4:
                flags.append("OPTIONS_NOT_SEPARABLE_SHARED_SCALE")
            if fayl == "nmt02.pdf":
                flags.append("OPTION_D_EXPLANATION_SPLIT_HEURISTIC")
            if "�" in stem:
                flags.append("REPLACEMENT_CHAR")
            if KIRILL.search(stem + " ".join(q.variantlar.values())):
                flags.append("CYRILLIC_CHAR_IN_LATIN_TEXT")
            if "ﬁ" in stem or any("ﬁ" in v for v in q.variantlar.values()):
                flags.append("LIGATURE_fi_IN_SOURCE")
            if re.search(r"\b(C6H12O6|H3PO4|CO2|H2O|O2)\b", stem + " ".join(q.variantlar.values())):
                flags.append("FORMULA_SUBSCRIPT_FLATTENED")
            qatorlar.append({
                "question_id": qid, "source_id": sid.get("source_id", ""),
                "source": f"fanlar/biologiya/04_mock/{fayl}", "source_sha256": sid.get("sha256", ""),
                "source_level": "A", "page": " ".join(map(str, q.betlar)), "source_question_no": q.raqam,
                "ms_format_type": _ms_turi(fayl, q.raqam),
                "topic": "UNKNOWN", "subtopic": "",
                "topic_proposed_by_agent": (am or {}).get("agent_topic_id", "") or "",
                "subtopic_proposed_by_agent": (am or {}).get("agent_subtopic_id", "") or "",
                "topic_mapping_status": "AGENT_PROPOSED_EXPERT_PENDING" if am else "MAPPING_PENDING",
                "type": turi, "text": stem,
                "options": _j(q.variantlar) if q.variantlar else "",
                "correct_key": kalit, "key_source": kalit_manba,
                "open_answer": "" if not q.ochiq else "KEY_MISSING (manbada javob yo'q)",
                "open_answer_parts": ",".join(q.ochiq_qismlar),
                "explanation_source": q.izoh, "textbook_citation_in_source": q.manba_matn,
                "source_score_ball": q.ball or "",
                "image": "REQUIRED" if rasm_kerak else "",
                "image_evidence": f"embedded_images={bet_rasm}; vector_paths={bet_chizma}",
                "diagram": "REQUIRED" if rasm_kerak and bet_rasm == 0 and bet_chizma > 0 else "",
                "difficulty": "UNKNOWN",
                "difficulty_source": "NONE (manbada L1–L5 yo'q; ball ≠ daraja)",
                "verification": "SOURCE_TEXT_EXTRACTED",
                "qa_flags": "; ".join(flags),
                "question_origin": "OFFICIAL_SOURCE",
                "student_visible": 0, "expert_approved": 0,
                "status": "",  # quyida
            })
    # Telegram poll'lari (D daraja, kalit yo'q)
    tg = telegram_savollar(src)
    for i, t in enumerate(tg, 1):
        sid = inv_by_path.get(f"fanlar/biologiya/09_import/{t['fayl']}", {})
        variant = {chr(65 + j): v for j, v in enumerate(t["variantlar"])}
        qatorlar.append({
            "question_id": f"BIO-TG-{Path(t['fayl']).stem.upper()}-P{i:03d}", "source_id": sid.get("source_id", ""),
            "source": f"fanlar/biologiya/09_import/{t['fayl']}", "source_sha256": sid.get("sha256", ""),
            "source_level": "D", "page": t["post"], "source_question_no": "",
            "ms_format_type": "", "topic": "UNKNOWN", "subtopic": "",
            "topic_proposed_by_agent": "", "subtopic_proposed_by_agent": "",
            "topic_mapping_status": "MAPPING_PENDING",
            "type": "MCQ_SINGLE" if t["tur"].lower().endswith("quiz") else "OTHER",
            "text": t["savol"], "options": _j(variant), "correct_key": "", "key_source": "",
            "open_answer": "", "open_answer_parts": "", "explanation_source": "",
            "textbook_citation_in_source": "", "source_score_ball": "",
            "image": "", "image_evidence": "", "diagram": "", "difficulty": "UNKNOWN",
            "difficulty_source": "NONE", "verification": "THIRD_PARTY_SNAPSHOT",
            "qa_flags": f"telegram_{t['tur']}; ovoz foizi kalit emas; mualliflik huquqi tekshirilmagan",
            "question_origin": "THIRD_PARTY_TELEGRAM", "student_visible": 0, "expert_approved": 0,
            "status": "",
        })
    # status
    for q in qatorlar:
        if q["source_level"] == "D":
            q["status"] = "SOURCE_UNRESOLVED"
        elif not q["correct_key"]:
            q["status"] = "KEY_MISSING"
        else:
            q["status"] = "EXPERT_PENDING"
    return qatorlar, parsed


def ai_savollar(src: Path) -> list[dict]:
    natija = []
    for p in sorted((src / "03_test_baza" / "draft").glob("*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            d = json.loads(line)
            natija.append({
                "item_type": "QUESTION", "item_id": d["question_id"],
                "path": "fanlar/biologiya/" + p.relative_to(src).as_posix(), "sha256": "",
                "origin": d.get("question_origin", ""), "review_status": d.get("review_status", ""),
                "block_count": "", "term_count": "",
                "decision": "EXCLUDED_AI_GENERATED — §7: AI yozgan savol real bankka kirmaydi; o'chirilmadi",
                "subtopic_id": d.get("subtopic_id", ""),
            })
    return natija


# ================================================================== 5. JAVOB QA
def javob_qa(src: Path, qs: list[dict]) -> list[dict]:
    eski = {}
    ms = src / "04_mock" / "_mock_savollar.json"
    if ms.exists():
        for x in json.loads(ms.read_text(encoding="utf-8")):
            eski[(x["manba_fayl"], x["raqam"])] = x.get("togri_javob")
    seed = {}
    try:
        import openpyxl
        for fayl, varaq, kol in (("Biology_Verified_Question_Seed.xlsx", "Verified_Seed", "correct_answer"),
                                  ("Biology_Expert_Mapping_v2.xlsx", "Expert_Mapping_v2", "correct_answer")):
            p = src / fayl
            if not p.exists():
                continue
            wb = openpyxl.load_workbook(p, read_only=True)
            ws = wb[varaq]
            rows = list(ws.iter_rows(values_only=True))
            h = list(rows[0])
            for r in rows[1:]:
                if r and r[0]:
                    seed.setdefault(r[0], {})[fayl] = r[h.index(kol)]
            wb.close()
    except ImportError:
        pass
    natija = []
    for q in qs:
        m = re.match(r"BIO-(NMT\d\d)-Q(\d\d)", q["question_id"])
        db_key = ""
        extra = []
        if m:
            fayl = m.group(1).lower() + ".pdf"
            n = int(m.group(2))
            db_key = eski.get((fayl, n)) or ""
            for f, v in seed.get(f"{m.group(1)}-Q{m.group(2)}", {}).items():
                extra.append(f"{f}={v}")
                if v and q["correct_key"] and v != q["correct_key"]:
                    extra.append("CONFLICT")
        sk = q["correct_key"]
        opts = json.loads(q["options"]) if q["options"] else {}
        if q["source_level"] == "D":
            st = "SOURCE_AMBIGUOUS"
        elif not sk:
            st = "KEY_MISSING"
        elif sk not in opts:
            st = "KEY_INVALID"
        elif (db_key and db_key != sk) or "CONFLICT" in extra:
            st = "KEY_CONFLICT"
        else:
            st = "KEY_VERIFIED"
        natija.append({
            "question_id": q["question_id"], "source": q["source"], "page": q["page"],
            "source_key": sk, "source_key_evidence": q["key_source"],
            "db_key": db_key, "db_key_source": "04_mock/_mock_savollar.json" if db_key else "",
            "other_derived_keys": "; ".join(x for x in extra if x != "CONFLICT"),
            "conflict": "YES" if st == "KEY_CONFLICT" else "NO",
            "missing": "YES" if st == "KEY_MISSING" else "NO",
            "invalid": "YES" if st == "KEY_INVALID" else "NO",
            "status": st,
            "note": "kalit AI bilan to'ldirilmagan" if st in ("KEY_MISSING", "SOURCE_AMBIGUOUS") else "",
        })
    return natija


# ================================================================== 6. RASM QA
def rasm_qa(qs: list[dict], th: list[dict], src: Path) -> list[dict]:
    natija = []
    rasm_papka = src / "07_rasmlar"
    ekstrakt = [p for p in rasm_papka.rglob("*") if p.is_file() and p.name != ".gitkeep"] if rasm_papka.exists() else []
    n = 0
    for q in qs:
        if q["image"] != "REQUIRED":
            continue
        n += 1
        ev = q["image_evidence"]
        emb = int(re.search(r"embedded_images=(\d+)", ev).group(1))
        vec = int(re.search(r"vector_paths=(\d+)", ev).group(1))
        if emb or vec > 3:
            st, quality = "SOURCE_PRESENT_EXTRACTION_PENDING", "UNKNOWN (crop qilinmagan)"
        else:
            st, quality = "IMAGE_MISSING", "—"
        natija.append({
            "visual_id": f"BIO-VIS-{n:04d}", "kind": "QUESTION_IMAGE", "ref_id": q["question_id"],
            "source": q["source"], "page": q["page"], "topic": q["topic"],
            "image": "", "caption": "", "evidence": ev,
            "mapping": q["topic_mapping_status"], "quality": quality, "missing": "YES" if st == "IMAGE_MISSING" else "NO",
            "status": st, "note": "07_rasmlar bo'sh — crop/label inson ko'rigida" if not ekstrakt else ""})
    for t in th:
        if not t["diagram_count"] or t["content_status"] == "MISSING_THEORY":
            continue
        n += 1
        natija.append({
            "visual_id": f"BIO-VIS-{n:04d}", "kind": "THEORY_FIGURE_SET", "ref_id": t["theory_id"],
            "source": t["source_path"], "page": t["page_list"], "topic": t["subtopic_id"],
            "image": "", "caption": f"{t['diagram_count']} ta «N-rasm» havolasi",
            "evidence": f"embedded_images={t['image_count']}; figure_refs={t['diagram_count']}; table_refs={t['table_count']}",
            "mapping": t["mapping_status"], "quality": "UNKNOWN (crop qilinmagan)",
            "missing": "NO", "status": "SOURCE_PRESENT_EXTRACTION_PENDING",
            "note": "rasm darslik betida bor; alohida fayl + caption + label hali yo'q"})
    return natija


# ================================================================== 7. VIDEO
def video_qidir(repo: Path, src: Path) -> dict:
    natija = {"08_video_files": 0, "db_lessons_bio": 0, "telegram_video_posts": 0, "file_id_mentions": 0}
    v = src / "08_video"
    if v.exists():
        natija["08_video_files"] = sum(1 for p in v.rglob("*") if p.is_file() and p.name != ".gitkeep")
    db = repo / "data" / "ai_ustoz.db"
    if db.exists():
        c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        try:
            natija["db_lessons_bio"] = c.execute(
                "select count(*) from lessons l join topics t on t.id=l.topic_id "
                "join subjects s on s.id=t.subject_id where s.code='biology'").fetchone()[0]
        except sqlite3.Error:
            natija["db_lessons_bio"] = "UNKNOWN"
        finally:
            c.close()
    for p in (src / "09_import").glob("tg*.html"):
        natija["telegram_video_posts"] += p.read_text(encoding="utf-8", errors="replace").count("tgme_widget_message_video_player")
    return natija


def db_holat(repo: Path) -> dict:
    db = repo / "data" / "ai_ustoz.db"
    if not db.exists():
        return {"db": "MISSING"}
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        r = c.execute("select id, is_active from subjects where code='biology'").fetchone()
        top = c.execute("select count(*) from topics where subject_id=?", (r[0],)).fetchone()[0] if r else 0
        tests = c.execute("select count(*) from tests t join topics p on p.id=t.topic_id where p.subject_id=?",
                          (r[0],)).fetchone()[0] if r else 0
        return {"db": "data/ai_ustoz.db (lokal, read-only)", "subject_id": r[0] if r else None,
                "is_active": r[1] if r else None, "topics": top, "tests": tests}
    finally:
        c.close()


# ================================================================== MAIN
def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    src = M.manba_ildizi()
    if src is None:
        print("MANBA TOPILMADI: fanlar/biologiya — BIO_SRC ni ko'rsating")
        return 2
    repo = M.repo_ildizi()
    print("manba:", src)

    inv = inventar(src)
    inv_by_path = {r["path"]: r for r in inv}

    tax, tax_meta, tax_comp = taksonomiya(src)
    th, th_ai = nazariya(src, tax)
    qs, parsed = savollar(src, inv_by_path)
    ai_q = ai_savollar(src)
    aq = javob_qa(src, qs)
    aq_by = {a["question_id"]: a for a in aq}
    for q in qs:
        a = aq_by[q["question_id"]]
        if a["status"] == "KEY_CONFLICT":
            q["status"] = "KEY_CONFLICT"
        elif a["status"] == "KEY_INVALID":
            q["status"] = "KEY_INVALID"
    vis = rasm_qa(qs, th, src)
    vid = video_qidir(repo, src)
    dbh = db_holat(repo)

    # inventarga savol / nazariya sonlari
    qsoni = Counter(q["source"] for q in qs)
    thsoni = defaultdict(set)
    for t in th:
        if t["source_path"]:
            for b in str(t["page_list"]).split():
                thsoni[t["source_path"]].add(int(b))
    ai_soni = Counter(a["path"] for a in ai_q)
    for r in inv:
        if r["path"] in qsoni:
            r["question_count"] = qsoni[r["path"]]
        elif r["path"] in ai_soni:
            r["question_count"] = ai_soni[r["path"]]
        if r["path"] in thsoni:
            r["theory_pages"] = len(thsoni[r["path"]])
    # nmt03 — savol yo'q (spec hujjati)
    for r in inv:
        if r["path"].endswith("04_mock/nmt03.pdf"):
            r["question_count"] = 0

    # ---------------------------------------------------------- yozish
    INV_COLS = ["source_id", "path", "sha256", "size", "format", "source_type", "title", "author", "publisher",
                "year", "edition", "language", "page_count", "question_count", "theory_pages", "image_count",
                "video_count", "source_level", "status"]
    yoz_csv("SOURCE_INVENTORY.csv", inv, INV_COLS)
    yoz_csv("TAXONOMY_FINAL.csv", tax, ["topic_id", "topic_name", "level", "parent", "section", "source",
                                        "source_sha256", "source_page", "source_method", "evidence_page_match",
                                        "evidence_doc_match", "status", "mapping_notes"])
    yoz_csv("TAXONOMY_COMPARISON.csv", tax_comp, ["candidate", "source_authority", "version", "date",
                                                  "topic_count", "coverage", "decision"])
    TH_COLS = ["theory_id", "topic_id", "subtopic_id", "topic_name", "source_id", "source_path",
               "source_page_start", "source_page_end", "page_list", "section_title", "image_count",
               "diagram_count", "formula_count", "table_count", "term_checked", "term_matched",
               "term_match_rate", "topic_keyword_rate", "qa_flags", "content_status", "mapping_status", "expert_status", "notes"]
    yoz_csv("THEORY_FINAL.csv", th, TH_COLS)
    upl = []
    sha_of = {r["path"]: r["sha256"] for r in inv}
    for t in th:
        if t["content_status"] == "MISSING_THEORY":
            continue
        upl.append({"theory_id": t["theory_id"], "subtopic_id": t["subtopic_id"],
                    "source_path": t["source_path"], "source_sha256": sha_of.get(t["source_path"], ""),
                    "pdf_pages": t["page_list"],
                    "planned_asset": f"bio/theory/{t['subtopic_id']}_{t['source_id']}_p{t['source_page_start']}-{t['source_page_end']}.pdf",
                    "render_method": "PDF page extract (asl betlar, qayta yozilmaydi)",
                    "telegram_file_id": "", "upload_status": "BLOCKED_EXPERT_REVIEW",
                    "blocker": "mapping agent taklifi; ekspert tasdig'i yo'q" if t["content_status"] == "EXPERT_REVIEW"
                    else f"mapping: {t['mapping_status']}"})
    yoz_csv("THEORY_UPLOAD_MANIFEST.csv", upl, ["theory_id", "subtopic_id", "source_path", "source_sha256",
                                                 "pdf_pages", "planned_asset", "render_method",
                                                 "telegram_file_id", "upload_status", "blocker"])
    tep = []
    for t in th:
        tep.append({"theory_id": t["theory_id"], "topic": t["topic_id"], "subtopic": t["subtopic_id"],
                    "subtopic_name": t["topic_name"], "source": t["source_path"],
                    "pages": t["page_list"], "title": t["section_title"],
                    "coverage": f"term_match={t['term_matched']}/{t['term_checked']}; topic_keyword_rate={t['topic_keyword_rate']}",
                    "image": t["image_count"], "diagram": t["diagram_count"], "mapping": t["mapping_status"],
                    "qa_flags": t["qa_flags"],
                    "THEORY_CORRECT": "", "THEORY_COMPLETE": "", "TOPIC_CORRECT": "", "IMAGES_CORRECT": "",
                    "MS_SUITABLE": "", "MISSING_SECTION": "", "COMMENT": "", "DECISION": ""})
    yoz_csv("THEORY_EXPERT_REVIEW_PACKAGE.csv", tep, list(tep[0].keys()))

    Q_COLS = ["question_id", "source_id", "source", "source_sha256", "source_level", "page", "source_question_no",
              "ms_format_type", "topic", "subtopic", "topic_proposed_by_agent", "subtopic_proposed_by_agent",
              "topic_mapping_status", "type", "text", "options", "correct_key", "key_source", "open_answer",
              "open_answer_parts", "explanation_source", "textbook_citation_in_source", "source_score_ball",
              "image", "image_evidence", "diagram", "difficulty", "difficulty_source", "verification", "qa_flags",
              "question_origin", "student_visible", "expert_approved", "status"]
    yoz_csv("QUESTION_BANK_FINAL.csv", qs, Q_COLS)
    yoz_csv("ANSWER_KEY_QA.csv", aq, list(aq[0].keys()))
    yoz_csv("IMAGE_DIAGRAM_QA.csv", vis, ["visual_id", "kind", "ref_id", "source", "page", "topic", "image",
                                           "caption", "evidence", "mapping", "quality", "missing", "status", "note"])
    AIQ_COLS = ["item_type", "item_id", "path", "sha256", "origin", "review_status", "block_count",
                "term_count", "decision"]
    yoz_csv("AI_DRAFT_QUARANTINE.csv", th_ai + ai_q, AIQ_COLS)

    # ---------------------------------------------------------- takrorlar
    dup = takrorlar(qs)
    yoz_csv("DUPLICATE_QA.csv", dup, ["pair_id", "question_a", "question_b", "similarity", "kind", "decision"])

    # ---------------------------------------------------------- qiyinlik
    diff = [{"question_id": q["question_id"], "topic": q["topic"], "source_difficulty": "",
             "source_score_ball": q["source_score_ball"], "level": "UNKNOWN",
             "reason": "manbada L1–L5 yoki Rasch parametri yo'q; ball og'irlik, daraja emas; spec04 Rasch skan, OCR qilinmagan"}
            for q in qs]
    yoz_csv("DIFFICULTY_FINAL.csv", diff, ["question_id", "topic", "source_difficulty", "source_score_ball",
                                           "level", "reason"])

    # ---------------------------------------------------------- oraliq test
    inter = [{"test_id": "", "source": "", "topic_range": "", "test_count": 0, "question_instances": 0,
              "unique": 0, "duplicates": 0, "key": "", "image": "", "topic_mapping": "", "difficulty": "",
              "expert_status": "",
              "status": "MISSING_SOURCE",
              "note": "fanlar/biologiya, data/, DB, telegram snapshot'larida 5–10 mavzulik real oraliq test topilmadi; "
                      "AI draft (03_test_baza) hisoblanmaydi"}]
    yoz_csv("INTERMEDIATE_FINAL.csv", inter, list(inter[0].keys()))

    # ---------------------------------------------------------- mock
    mocks = mock_tasnif(qs, aq_by, src)
    yoz_csv("MOCK_FINAL.csv", mocks, ["mock_id", "source", "questions", "keys_verified", "format",
                                      "ms_40_compatible", "classification", "blockers"])

    # ---------------------------------------------------------- video
    top_rows = [t for t in tax if t["level"] == "mavzu"]
    videos = [{"topic_id": t["topic_id"], "topic_name": t["topic_name"], "video_source": "",
               "file_id": "", "status": "MISSING_VIDEO",
               "evidence": f"08_video fayl={vid['08_video_files']}; DB lessons(bio)={vid['db_lessons_bio']}; "
                           f"telegram snapshot video post={vid['telegram_video_posts']} (uchinchi tomon, mavzusiz)"}
              for t in top_rows]
    yoz_csv("VIDEO_FINAL.csv", videos, list(videos[0].keys()))

    # ---------------------------------------------------------- ekspert paketi
    ep = []
    for q in qs:
        if q["source_level"] != "A":
            continue
        ep.append({"question_id": q["question_id"], "source": q["source"], "page": q["page"],
                   "source_question_no": q["source_question_no"], "type": q["type"], "text": q["text"],
                   "options": q["options"], "source_key": q["correct_key"], "key_status": aq_by[q["question_id"]]["status"],
                   "explanation_source": q["explanation_source"],
                   "topic_proposed_by_agent": q["topic_proposed_by_agent"],
                   "subtopic_proposed_by_agent": q["subtopic_proposed_by_agent"],
                   "image": q["image"], "qa_flags": q["qa_flags"],
                   "FACT_CORRECT": "", "ANSWER_CORRECT": "", "IMAGE_CORRECT": "", "TOPIC_CORRECT": "",
                   "DIFFICULTY_CORRECT": "", "MS_SUITABLE": "", "TEXT_CLEAR": "", "EXPERT_COMMENT": "",
                   "PROPOSED_FIX": "", "DECISION": ""})
    yoz_csv("EXPERT_REVIEW_PACKAGE.csv", ep, list(ep[0].keys()))

    # ---------------------------------------------------------- hal qilinmagan
    unres = hal_qilinmagan(src, inv, qs, th)
    yoz_csv("SOURCE_UNRESOLVED.csv", unres, ["item_id", "kind", "path_or_ref", "reason", "impact", "next_action"])

    # ---------------------------------------------------------- matritsa
    mat, sub_mat = matritsa(tax, th, qs, mocks)
    MAT_COLS = ["topic_id", "topic_name", "subtopic_count", "theory_status", "theory_source", "video_status",
                "usable_questions", "source_verified_questions", "agent_proposed_mapped_questions", "MCQ", "open",
                "image_questions", "L1", "L2", "L3", "L4", "L5", "intermediate", "mock", "expert_pending",
                "source_unresolved", "activation_blockers", "status"]
    yoz_csv("CONTENT_ACTIVATION_MATRIX.csv", mat, MAT_COLS)
    yoz_csv("SUBTOPIC_THEORY_MATRIX.csv", sub_mat, list(sub_mat[0].keys()))

    # ---------------------------------------------------------- MISSING matritsalar (§21)
    yoz_csv("MISSING_THEORY_MATRIX.csv",
            [{"subtopic_id": s["subtopic_id"], "topic_id": s["topic_id"], "theory_status": s["theory_status"],
              "reason": s["reason"]} for s in sub_mat if s["theory_status"] != "EXPERT_REVIEW"] or
            [{"subtopic_id": "", "topic_id": "", "theory_status": "", "reason": "yo'q"}],
            ["subtopic_id", "topic_id", "theory_status", "reason"])
    yoz_csv("MISSING_QUESTION_MATRIX.csv",
            [{"topic_id": m["topic_id"], "usable_questions": m["usable_questions"],
              "source_verified_questions": m["source_verified_questions"],
              "ms_blueprint_share": "", "reason": m["activation_blockers"]} for m in mat],
            ["topic_id", "usable_questions", "source_verified_questions", "ms_blueprint_share", "reason"])
    yoz_csv("MISSING_VIDEO_MATRIX.csv", [{"topic_id": v["topic_id"], "status": v["status"], "reason": v["evidence"]}
                                          for v in videos], ["topic_id", "status", "reason"])
    yoz_csv("MISSING_MOCK_MATRIX.csv", [{"slot": i, "status": "MISSING",
                                          "reason": "real, kalitli, MS-40 formatdagi mock manbasi yo'q"}
                                         for i in range(1, MOCK_MAQSAD + 1)], ["slot", "status", "reason"])
    yoz_csv("MISSING_SOURCE_MATRIX.csv", [u for u in unres if u["kind"].startswith("MISSING")] or
            [{"item_id": "", "kind": "", "path_or_ref": "", "reason": "", "impact": "", "next_action": ""}],
            ["item_id", "kind", "path_or_ref", "reason", "impact", "next_action"])

    # ---------------------------------------------------------- metrikalar
    met = metrikalar(inv, tax, tax_meta, th, qs, aq, vis, diff, inter, mocks, videos, mat, ai_q, th_ai, dup,
                     src, dbh, parsed)
    (M.AUDIT / "metrics.json").write_text(json.dumps(met, ensure_ascii=False, indent=1), encoding="utf-8")
    from tools.biologiya.overnight import hisobot
    hisobot.yoz(met, tax_meta, dbh, vid, mocks, unres)
    for k, v in met.items():
        if not isinstance(v, (dict, list)):
            print(f"{k} = {v}")
    return 0


# ------------------------------------------------------------------ yordamchi
def takrorlar(qs: list[dict]) -> list[dict]:
    import hashlib
    from difflib import SequenceMatcher
    rows = []
    real = [q for q in qs]
    kalit = {}
    for q in real:
        h = hashlib.sha256(M.norm(q["text"] + q["options"]).encode()).hexdigest()
        kalit.setdefault(h, []).append(q["question_id"])
    n = 0
    for h, ids in kalit.items():
        if len(ids) > 1:
            for b in ids[1:]:
                n += 1
                rows.append({"pair_id": f"DUP-{n:04d}", "question_a": ids[0], "question_b": b,
                             "similarity": 1.0, "kind": "EXACT_HASH", "decision": "REVIEW (avtomatik o'chirilmaydi)"})
    matn = [(q["question_id"], M.norm(q["text"] + " " + " ".join(json.loads(q["options"]).values() if q["options"] else [])))
            for q in real]
    for i in range(len(matn)):
        for j in range(i + 1, len(matn)):
            a, b = matn[i][1], matn[j][1]
            if not a or not b or abs(len(a) - len(b)) > 0.4 * max(len(a), len(b)):
                continue
            r = SequenceMatcher(None, a, b).ratio()
            if r >= 0.85 and r < 1.0:
                n += 1
                rows.append({"pair_id": f"DUP-{n:04d}", "question_a": matn[i][0], "question_b": matn[j][0],
                             "similarity": round(r, 3), "kind": "NEAR_DUPLICATE",
                             "decision": "REVIEW (avtomatik o'chirilmaydi)"})
    if not rows:
        rows.append({"pair_id": "", "question_a": "", "question_b": "", "similarity": "",
                     "kind": "NONE", "decision": "exact=0, near(>=0.85)=0"})
    return rows


def mock_tasnif(qs, aq_by, src) -> list[dict]:
    by = defaultdict(list)
    for q in qs:
        by[q["source"]].append(q)
    out = []
    for srcp, lst in sorted(by.items()):
        if "/09_import/tg" in srcp:
            continue
        kv = sum(1 for q in lst if aq_by[q["question_id"]]["status"] == "KEY_VERIFIED")
        stem = Path(srcp).stem
        if stem == "nmt01":
            fmt = "45 topshiriq: 32 Y1 + 3 Y2 + 5 O1 + 5 O2 (eski MS formati)"
            comp = "NO (spec01: 40 Rasch + 3 O2)"
            cls = "SOURCE_MISSING"
            bl = "javob kaliti manbada yo'q (0/45); Y2 33–34 umumiy shkala; mavzu mapping yo'q"
        elif stem == "nmt02":
            fmt = "30 Y1 (2021 namuna, izoh+kalit+darslik iqtibosi bilan)"
            comp = "NO (Y2/O1 yo'q, 30 ≠ 40)"
            cls = "EXPERT_PENDING"
            bl = "format MS-40 emas; ekspert mock sifatida qabul qilishi yoki mashq to'plami deb belgilashi kerak; " + f"{sum(1 for q in lst if q['correct_key'] == 'A')}/30 kalit = A (manba shunday)"
        elif stem == "nmt04":
            fmt = "30 topshiriq: 20 yopiq + 10 ochiq (olimpiada namunasi)"
            comp = "NO"
            cls = "SOURCE_MISSING"
            bl = "javob kaliti manbada yo'q (0/30); olimpiada, MS emas"
        else:
            fmt, comp, cls, bl = "", "", "INVALID", ""
        out.append({"mock_id": f"BIO-MOCK-{stem.upper()}", "source": srcp, "questions": len(lst),
                    "keys_verified": kv, "format": fmt, "ms_40_compatible": comp, "classification": cls,
                    "blockers": bl})
    out.append({"mock_id": "BIO-MOCK-NMT03", "source": "fanlar/biologiya/04_mock/nmt03.pdf", "questions": 0,
                "keys_verified": 0, "format": "test varianti tafsiloti (spetsifikatsiya), savol yo'q",
                "ms_40_compatible": "NO", "classification": "INVALID",
                "blockers": "04_mock ga noto'g'ri joylangan spec hujjati"})
    kat = src / "09_import" / "_telegram_katalog.json"
    if kat.exists():
        for k in json.loads(kat.read_text(encoding="utf-8")):
            for h in k.get("hujjatlar", []):
                if h.get("foydali") and re.search(r"(test|mock|variant)", h.get("nom", ""), re.I):
                    out.append({"mock_id": f"BIO-MOCK-LEAD-{len(out)+1:03d}", "source": h.get("post", ""),
                                "questions": 0, "keys_verified": 0, "format": h.get("nom", ""),
                                "ms_40_compatible": "UNKNOWN", "classification": "SOURCE_MISSING",
                                "blockers": "fayl yuklanmagan (faqat havola); " + h.get("izoh", "")})
    return out


def hal_qilinmagan(src, inv, qs, th) -> list[dict]:
    u = []

    def add(kind, ref, reason, impact, nxt):
        u.append({"item_id": f"BIO-UNR-{len(u)+1:03d}", "kind": kind, "path_or_ref": ref, "reason": reason,
                  "impact": impact, "next_action": nxt})
    for r in inv:
        if r["status"] == "REJECTED_FORMAT_DJVU_UNCONVERTED":
            add("SOURCE_UNRESOLVED_FORMAT", r["path"], f"DjVu, konvertatsiya qilinmagan: {r['title']}",
                "5-sinf Botanika (B04.M02.Q04 oilalar) va eski nashrlar ishlatilmaydi", "djvu→pdf + OCR (lokal)")
        if r["status"] == "CANONICAL_SOURCE_SCAN_NOT_OCR":
            add("SOURCE_UNRESOLVED_SCAN", r["path"], "spec04 Rasch statistikasi skan, matn chiqmaydi",
                "L1–L5 / qiyinlik manbasi yo'q", "OCR + ekspert o'qishi")
        if r["status"] == "LEAD_ONLY_COPYRIGHT_UNVERIFIED":
            add("SOURCE_UNRESOLVED_COPYRIGHT", r["path"], "uchinchi tomon Telegram kanali snapshot'i",
                "poll savollari kalitsiz, huquq tekshirilmagan", "egasi/huquq qarori")
    ocr_kutilgan = {"drs06a": 144, "drs08a": 192}
    for kod, n in ocr_kutilgan.items():
        d = src / "06_ocr" / kod
        k = len(list(d.glob("p*.json"))) if d.exists() else 0
        add("SOURCE_UNRESOLVED_OCR", f"fanlar/biologiya/01_pdf/{kod}.pdf",
            f"skan darslik; OCR {k}/{n} bet, OCR_DRAFT (inson ko'rmagan)",
            "shu kitobdagi nazariya bet dalili qisman", "qolgan betlar OCR + ko'rik")
    add("MISSING_SOURCE_EDITION", "A. G'afurov, Biologiya 10-sinf, Sharq 2017",
        "nmt02 iqtibos qiladi; lokalda faqat Tolipova 10-sinf (drs10a)", "nmt02 savollarining darslik beti tekshirilmaydi",
        "rasmiy nashrni lokalga qo'shish")
    add("MISSING_SOURCE_EDITION", "A. Zikiryayev, Biologiya 9-sinf, 2019",
        "nmt02 iqtibos qiladi; lokalda 2014 (drs09a) va yilsiz (drs09b)", "bet raqami farq qilishi mumkin", "2019-nashr")
    add("MISSING_SOURCE", "Biologiya 5-sinf (PDF)", "faqat DjVu (drs05a.bin)", "B01/B04 boshlang'ich mavzular", "konvertatsiya")
    add("MISSING_SOURCE", "10-sinf o'quv dasturi", "dast06–dast11 orasida dast10 yo'q", "10-sinf mavzulari dastur bilan solishtirilmaydi", "rasmiy dasturni qo'shish")
    add("MISSING_ANSWER_KEY", "fanlar/biologiya/04_mock/nmt01.pdf", "45 savol, kalit manbada yo'q",
        "mock/bank sifatida ishlatib bo'lmaydi", "UzBMB rasmiy kaliti")
    add("MISSING_ANSWER_KEY", "fanlar/biologiya/04_mock/nmt04.pdf", "30 savol, kalit manbada yo'q",
        "ishlatib bo'lmaydi", "rasmiy kalit")
    add("MISSING_DIFFICULTY", "L1–L5", "hech bir manbada L1–L5 yo'q", "qiyinlik UNKNOWN", "Rasch kalibratsiya / ekspert")
    add("MISSING_INTERMEDIATE", "oraliq testlar", "real manba topilmadi", "INTERMEDIATE=0", "manba topish")
    add("MISSING_VIDEO", "video", "08_video bo'sh, DB da biologiya darsi yo'q", "VIDEO=0", "video manbasi")
    add("MISSING_MOCK", "MS-40 mock", "kalitli rasmiy MS-40 mock yo'q", "MOCK_VALID_NOW=0", "rasmiy mocklar")
    for t in th:
        if t["content_status"] == "MISSING_THEORY":
            add("MISSING_THEORY", t["subtopic_id"], t["notes"], "nazariya yo'q", "manba topish (to'qilmaydi)")
    add("TAXONOMY_GAP", "B05.M01 / endokrin", "qismiy tugun yo'q", "endokrin nazariya/savol bog'lanmaydi", "ekspert TCR")
    add("TAXONOMY_GAP", "B07.M04 / drs11a 35-§", "tugun yo'q", "35-§ bog'lanmaydi", "ekspert TCR")
    add("OUT_OF_SCOPE_NOT_EXTRACTED", "darslik § oxiridagi savollar",
        "ochiq savollar, variant va kalit yo'q — test topshirig'i emas", "bankka kirmaydi", "—")
    return u


def matritsa(tax, th, qs, mocks):
    mavzular = [t for t in tax if t["level"] == "mavzu"]
    qismiy = defaultdict(list)
    for t in tax:
        if t["level"] == "qismiy":
            qismiy[t["parent"]].append(t["topic_id"])
    th_by = defaultdict(list)
    for t in th:
        th_by[t["subtopic_id"]].append(t)
    sub_rows = []
    for mv in mavzular:
        for sid in qismiy[mv["topic_id"]]:
            us = th_by.get(sid, [])
            sts = {u["content_status"] for u in us}
            if "EXPERT_REVIEW" in sts:
                st = "EXPERT_REVIEW"
            elif "MAPPING_PENDING" in sts:
                st = "MAPPING_PENDING"
            else:
                st = "MISSING_THEORY"
            sub_rows.append({"subtopic_id": sid, "topic_id": mv["topic_id"], "theory_status": st,
                             "theory_units": len([u for u in us if u["source_id"]]),
                             "sources": " ".join(sorted({u["source_id"] for u in us if u["source_id"]})),
                             "reason": "" if st == "EXPERT_REVIEW" else
                             "; ".join(sorted({(u["mapping_status"] + ":" + u["qa_flags"]) for u in us})) or "manba beti yo'q"})
    rows = []
    for mv in mavzular:
        tid = mv["topic_id"]
        subs = [s for s in sub_rows if s["topic_id"] == tid]
        n = len(subs)
        er = sum(1 for s in subs if s["theory_status"] == "EXPERT_REVIEW")
        mp = sum(1 for s in subs if s["theory_status"] == "MAPPING_PENDING")
        ms = sum(1 for s in subs if s["theory_status"] == "MISSING_THEORY")
        if n == 0:
            th_st = "MISSING_THEORY (spec01 da qismiy tugun yo'q — topshiriq turi mavzusi)"
        elif ms == n:
            th_st = "MISSING_THEORY"
        else:
            th_st = f"EXPERT_REVIEW {er}/{n}; MAPPING_PENDING {mp}/{n}; MISSING {ms}/{n}"
        srcs = " ".join(sorted({x for s in subs for x in s["sources"].split()}))
        prop = [q for q in qs if q["topic_proposed_by_agent"] == tid]
        bl = []
        if not er:
            bl.append("nazariya ekspert ko'rigiga tayyor emas")
        else:
            bl.append("nazariya mapping ekspert tasdig'ini kutmoqda")
        bl.append("tasdiqlangan savol 0")
        bl.append("video 0")
        bl.append("L1–L5 manbasi yo'q")
        if tid in ("B05.M01", "B07.M04"):
            bl.append("TAXONOMY_GAP")
        rows.append({
            "topic_id": tid, "topic_name": mv["topic_name"], "subtopic_count": n,
            "theory_status": th_st, "theory_source": srcs, "video_status": "MISSING_VIDEO",
            "usable_questions": 0, "source_verified_questions": 0,
            "agent_proposed_mapped_questions": len(prop),
            "MCQ": sum(1 for q in prop if q["options"]), "open": sum(1 for q in prop if not q["options"]),
            "image_questions": sum(1 for q in prop if q["image"] == "REQUIRED"),
            "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0, "intermediate": 0, "mock": 0,
            "expert_pending": len(prop) + er,
            "source_unresolved": mp + ms,
            "activation_blockers": "; ".join(bl),
            # PARTIAL: real nazariya manbasi topilgan (ekspert ko'rigida), lekin
            # ishlatiladigan savol/video yo'q. CRITICAL_GAP: nazariya manbasi ham yo'q.
            "status": "PARTIAL" if er else "CRITICAL_GAP",
        })
    return rows, sub_rows


def metrikalar(inv, tax, tax_meta, th, qs, aq, vis, diff, inter, mocks, videos, mat, ai_q, th_ai, dup,
               src, dbh, parsed) -> dict:
    real = [q for q in qs if q["source_level"] == "A"]
    tg = [q for q in qs if q["source_level"] == "D"]
    ks = Counter(a["status"] for a in aq)
    th_st = Counter(t["content_status"] for t in th)
    qismiy_ids = [t["topic_id"] for t in tax if t["level"] == "qismiy"]
    sub_status = {}
    for sid in qismiy_ids:
        us = [t for t in th if t["subtopic_id"] == sid]
        s = {u["content_status"] for u in us}
        sub_status[sid] = "EXPERT_REVIEW" if "EXPERT_REVIEW" in s else ("MAPPING_PENDING" if "MAPPING_PENDING" in s else "MISSING_THEORY")
    ss = Counter(sub_status.values())
    mc = Counter(m["classification"] for m in mocks)
    tax_ok = all(t["status"].startswith("VERIFIED") for t in tax) and tax_meta["sha_lock_ok"]
    # source loss: inventardagi fayllar diskdagi bilan teng, parse qilingan savol kutilgan son
    disk = sum(1 for p in src.rglob("*") if p.is_file())
    inv_src = sum(1 for r in inv if r["path"].startswith("fanlar/biologiya/"))
    loss = (disk - inv_src) + sum(abs(len(parsed[f]) - k) for f, k in
                                  (("nmt01.pdf", 45), ("nmt02.pdf", 30), ("nmt04.pdf", 30)))
    mock_ids_ai = len(ai_q)
    return {
        "DATE": SANA,
        "TOTAL_SOURCE_FILES": len(inv),
        "TOTAL_SOURCE_BYTES": sum(r["size"] for r in inv),
        "SOURCE_LEVEL_A_FILES": sum(1 for r in inv if r["source_level"] == "A"),
        "SOURCE_LEVEL_B_FILES": sum(1 for r in inv if r["source_level"] == "B"),
        "SOURCE_LEVEL_C_FILES": sum(1 for r in inv if r["source_level"] == "C"),
        "SOURCE_LEVEL_D_FILES": sum(1 for r in inv if r["source_level"] == "D"),
        "CANONICAL_TAXONOMY_READY": "YES" if tax_ok else "NO",
        "TAXONOMY_VERSION": tax_meta["versiya"],
        "TAXONOMY_SHA_LOCK_OK": tax_meta["sha_lock_ok"],
        "TAXONOMY_NODES_VERIFIED_IN_SOURCE": sum(1 for t in tax if t["status"].startswith("VERIFIED")),
        "TAXONOMY_NODES_TOTAL": len(tax),
        "TOTAL_SECTIONS": sum(1 for t in tax if t["level"] == "bolim"),
        "TOTAL_TOPICS": sum(1 for t in tax if t["level"] == "mavzu"),
        "TOTAL_SUBTOPICS": len(qismiy_ids),
        "THEORY_UNITS": len(th),
        "THEORY_READY": th_st.get("CONTENT_READY", 0),
        "THEORY_UPLOAD_PENDING": th_st.get("CONTENT_READY_UPLOAD_PENDING", 0),
        "THEORY_MAPPING_PENDING": th_st.get("MAPPING_PENDING", 0),
        "THEORY_EXPERT_PENDING": th_st.get("EXPERT_REVIEW", 0),
        "THEORY_MISSING": th_st.get("MISSING_THEORY", 0),
        "SUBTOPICS_THEORY_EXPERT_REVIEW": ss.get("EXPERT_REVIEW", 0),
        "SUBTOPICS_THEORY_MAPPING_PENDING": ss.get("MAPPING_PENDING", 0),
        "SUBTOPICS_THEORY_MISSING": ss.get("MISSING_THEORY", 0),
        "TOPICS_WITHOUT_SUBTOPICS_THEORY_MISSING": sum(1 for m in mat if m["subtopic_count"] == 0),
        "AI_THEORY_UNITS_EXCLUDED": len(th_ai),
        "QUESTIONS_TOTAL": len(qs),
        "QUESTIONS_OFFICIAL_A": len(real),
        "QUESTIONS_TELEGRAM_D": len(tg),
        "QUESTIONS_SOURCE_VERIFIED": len(real),
        "QUESTIONS_USABLE": 0,
        "QUESTIONS_EXPERT_PENDING": sum(1 for q in qs if q["status"] == "EXPERT_PENDING"),
        "QUESTIONS_KEY_MISSING_STATUS": sum(1 for q in qs if q["status"] == "KEY_MISSING"),
        "QUESTIONS_UNRESOLVED": sum(1 for q in qs if q["status"] == "SOURCE_UNRESOLVED"),
        "AI_DRAFT_QUESTIONS_EXCLUDED": mock_ids_ai,
        "QUESTION_TYPES": dict(Counter(q["type"] for q in qs)),
        "KEY_VERIFIED": ks.get("KEY_VERIFIED", 0),
        "KEY_MISSING": ks.get("KEY_MISSING", 0),
        "KEY_CONFLICT": ks.get("KEY_CONFLICT", 0),
        "KEY_INVALID": ks.get("KEY_INVALID", 0),
        "KEY_SOURCE_AMBIGUOUS": ks.get("SOURCE_AMBIGUOUS", 0),
        "IMAGE_REQUIRED": len(vis),
        "IMAGE_REQUIRED_QUESTIONS": sum(1 for v in vis if v["kind"] == "QUESTION_IMAGE"),
        "IMAGE_REQUIRED_THEORY_UNITS": sum(1 for v in vis if v["kind"] == "THEORY_FIGURE_SET"),
        "IMAGE_READY": sum(1 for v in vis if v["status"] == "READY"),
        "IMAGE_SOURCE_PRESENT_EXTRACTION_PENDING": sum(1 for v in vis if v["status"] == "SOURCE_PRESENT_EXTRACTION_PENDING"),
        "IMAGE_MISSING": sum(1 for v in vis if v["status"] == "IMAGE_MISSING"),
        "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
        "DIFFICULTY_UNKNOWN": sum(1 for d in diff if d["level"] == "UNKNOWN"),
        "INTERMEDIATE_TESTS": 0, "INTERMEDIATE_QUESTIONS": 0,
        "MOCK_VALID_NOW": mc.get("VALID_NOW", 0),
        "MOCK_TECH_FIX": mc.get("TECH_FIX", 0),
        "MOCK_EXPERT_PENDING": mc.get("EXPERT_PENDING", 0),
        "MOCK_SOURCE_MISSING": mc.get("SOURCE_MISSING", 0),
        "MOCK_INVALID": mc.get("INVALID", 0),
        "MOCK_DUPLICATE": mc.get("DUPLICATE", 0),
        "REAL_GAP_TO_50": MOCK_MAQSAD - mc.get("VALID_NOW", 0),
        "REAL_GAP_TO_50_IF_PENDING_APPROVED": MOCK_MAQSAD - mc.get("VALID_NOW", 0) - mc.get("TECH_FIX", 0) - mc.get("EXPERT_PENDING", 0),
        "VIDEO_READY": sum(1 for v in videos if v["status"] == "CANONICAL_READY"),
        "VIDEO_MAPPING_PENDING": sum(1 for v in videos if v["status"] == "MAPPING_PENDING"),
        "VIDEO_MISSING": sum(1 for v in videos if v["status"] == "MISSING_VIDEO"),
        "COMPLETE_TOPICS": sum(1 for m in mat if m["status"] == "COMPLETE"),
        "PARTIAL_TOPICS": sum(1 for m in mat if m["status"] == "PARTIAL"),
        "CRITICAL_GAP_TOPICS": sum(1 for m in mat if m["status"] == "CRITICAL_GAP"),
        "DUPLICATE_EXACT": sum(1 for d in dup if d["kind"] == "EXACT_HASH"),
        "DUPLICATE_NEAR": sum(1 for d in dup if d["kind"] == "NEAR_DUPLICATE"),
        "SOURCE_LOSS": loss,
        "SOURCE_FILES_ON_DISK": disk,
        "SOURCE_FILES_INVENTORIED": inv_src,
        "DB_STATE": dbh,
        "FINAL_STATUS": "NOT READY",
    }


if __name__ == "__main__":
    raise SystemExit(main())
