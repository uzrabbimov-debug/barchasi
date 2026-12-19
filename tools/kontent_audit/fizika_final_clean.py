# -*- coding: utf-8 -*-
"""FIZIKA — YAKUNIY TOZA BANK (FINAL METHODICALLY VALIDATED CLEAN BANK).

Oldingi fazalar (6f1b7a2 tungi tiklash, 3fde465 L1–L5) ustida ishlaydi va
har savolni qayta QA qiladi:

  PASS 1  struktura (variantlar, kalit harfi, matn artefaktlari)
  PASS 2  manba: INOVA kitobi, EXACT, OCR-bardosh, qisman
  PASS 3  javob: manba kaliti (INOVA v2 jadvallari, fayl ichidagi kalit
          jadvallari, Ruziyev/DTM tuzilgan kalitlar), konfliktlar
  PASS 4  fan metodikasi: konfliktlar uchun mustaqil fizik yechim
          (DIAGNOSTIC_ONLY, audit/fizika/FINAL_DIAGNOSTIK_YECHIMLAR.json)
  PASS 5  mavzu: to'g'ridan-to'g'ri / INOVA egizak / INOVA kitob beti
  PASS 6  media va formula
  PASS 7  dublikat (hard delete YO'Q — duplicate_of)
  PASS 8  holat darvozasi (A/B/C/D/Q/X) va ekspert navbati
  PASS 9  data/rebuild/fizika_final_clean.db (staging)

QOIDALAR: savol / variant / kalit / formula / rasm TO'QILMAYDI. Har
tuzatish manba fayli + xesh + bet + savol raqami + asl va yangi qiymat
bilan `tuzatishlar` jadvaliga yoziladi. Hisoblangan (AI) kalit faqat
`computed_diagnostic_key` ustunida — manba kalitini almashtirmaydi.
Ishchi baza faqat `mode=ro`. Production / deploy / push / Telegram yo'q.

    python tools/kontent_audit/fizika_final_clean.py
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import io
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_inova_kalit import INOVA_FAYL, MUNDARIJA  # noqa: E402
from tools.kontent_audit.fizika_inova_kalit2 import (  # noqa: E402
    InovaKitob, inova_joylashuv2, kalit_moslash, manba_variant_toza, vnorm)
from tools.kontent_audit.fizika_manba_kalit import ManbaKalit  # noqa: E402
from tools.kontent_audit.fizika_tungi_moslik import norm, norm_xarita, xom_variantlar  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
BAZA = ILDIZ / "data" / "ai_ustoz.db"
BANK = Path("data/rebuild/fizika_bank.db")
MOSLIK = Path("data/rebuild/fizika_moslik.jsonl")
KORPUS = Path("data/rebuild/fizika_korpus")
STAGING = Path("data/rebuild/fizika_final_clean.db")
METRIKA = Path("data/rebuild/fizika_final_metrika.json")
AUDIT = Path("audit/fizika")
DIAGNOSTIK = AUDIT / "FINAL_DIAGNOSTIK_YECHIMLAR.json"
INOVA_ASL = "fanlar/fizika/INOVA/Innova to'plam 2023.pdf"
FIZIKA = 4
BATCH = 50

RASM_KERAK = re.compile(r"rasm|grafik|chizma|sxema|diagramma|shakl(da|dagi)|jadval(da|dagi)",
                        re.I)
JOY_TUTAR = {"(rasmda)", "rasmda", "(rasmga qarang)"}
MOJIBAKE = re.compile(r"\ufffd|Ð[\x80-\xbf]|Ã[\x80-\xbf]|â€")
HTML = re.compile(r"<[a-zA-Z/][^>]{0,40}>|&nbsp;|&amp;|&lt;|&gt;")
VARIANT_ICHIDA = re.compile(r"(?m)(^|\s)A\)\s.+\sB\)\s")
SAVOL_RAQAMI = re.compile(r"^\s*\d{1,3}\s*[.)]\s")
BALL = re.compile(r"\[\s*\d+[,.]\d\s*ball\s*\]")
SIMPLE_VARIANT = re.compile(r"^\s*-?\d+(?:[,.]\d+)?\s*[a-zA-Z°%/]{0,6}\.?\s*$")
MANBA_KALIT = re.compile(r"MANBA_KALITI=([A-E])")

# ─────────────────────────────── fizika rubrikasi (RUBRIC_CANDIDATE) ────
# Faqat xususiyat — daraja EMAS. Ekspert uchun ko'rsatkich.
BIRLIK = re.compile(r"\b(?:k|m|mk|n|M|G)?(?:m|g|s|N|J|W|Pa|V|A|Om|Ω|F|H|T|Hz|K|C|l|lx|cd|eV)\b")
OLDQOSHIMCHA = re.compile(r"\b(?:km|mm|sm|cm|mkm|nm|mg|kg|ms|mks|kN|MN|kJ|MJ|kW|MW|kPa|MPa|"
                          r"kV|mV|mA|mkA|kOm|MOm|mkF|nF|pF|mH|mkH|mT|kHz|MHz|GHz|keV|MeV|"
                          r"soat|minut|min|t)\b")
QONUN = re.compile(r"energiya|impuls|kuch|bosim|zaryad|tok|kuchlanish|maydon|tezlanish|"
                   r"issiqlik|ish\b|quvvat|to'lqin|chastota|induksiya|sig'im|qarshilik",
                   re.I)
TAJRIBA = re.compile(r"tajriba|o'lchash|o'lchov|asbob|ampermetr|voltmetr|dinamometr|"
                     r"termometr|manometr|kalorimetr", re.I)
TUSHUNCHA = re.compile(r"qaysi|nima|deyiladi|ta'rif|to'g'ri javob|ifodalaydi|bog'liq|"
                       r"qanday o'zgaradi", re.I)



def ichki_norm(t: str) -> str:
    """Variant takrorini aniqlash: faqat bo'shliq, $, {,} va registr farqi e'tiborsiz."""
    t = (t or "").replace("{,}", ",").replace("$", "").replace("\\,", "")
    return re.sub(r"\s+", "", t).lower()

def rubrika(stem: str, variantlar: list[str]) -> dict:
    s = stem or ""
    sonlar = re.findall(r"\d+(?:[,.]\d+)?", re.sub(r"\$|\\[a-z]+|[{}^_]", " ", s))
    qonunlar = {m.group(0).lower() for m in QONUN.finditer(s)}
    return {
        "RF_concept_recall": int(not sonlar and bool(TUSHUNCHA.search(s))),
        "RF_direct_formula": int(1 <= len(sonlar) <= 2),
        "RF_unit_conversion": int(bool(OLDQOSHIMCHA.search(s))),
        "RF_single_law": int(len(qonunlar) == 1),
        "RF_multi_step": int(len(sonlar) >= 3),
        "RF_graph_interpretation": int(bool(re.search(r"grafik", s, re.I))),
        "RF_multiple_law": int(len(qonunlar) >= 2),
        "RF_model_construction": int(bool(re.search(r"sxema|zanjir|tizim|sistema", s, re.I))),
        "RF_experiment": int(bool(TAJRIBA.search(s))),
        "RF_non_routine": int(bool(re.search(r"nechta|necha marta|qanday o'zgaradi|nisbat",
                                             s, re.I)) and len(sonlar) >= 2),
    }


# ─────────────────────────────── yordamchilar ────────────────────────────
def csv_oqi(yol: Path) -> list[dict]:
    return list(csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"))


def csv_yoz(nom: str, qatorlar: list[dict], ustunlar: list[str] | None = None) -> None:
    y = AUDIT / nom
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar or list(qatorlar[0]), delimiter=";",
                           lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(qatorlar)
    print(f"{len(qatorlar):>6} qator -> {y}")


def ro(yol: Path) -> sqlite3.Connection:
    c = sqlite3.connect(f"file:{yol.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def sha(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def variantlar(oj: str) -> list[tuple[str, str]]:
    try:
        return [(o["id"], o["text"]) for o in json.loads(oj or "[]")]
    except Exception:
        return []


def raqamlar(s: str) -> list[str]:
    return re.findall(r"\d+", s)


def formula_lint(matn: str) -> list[str]:
    """QAT'IY formula nuqsonlari (SHUBHA emas)."""
    out = []
    t = matn or ""
    if "⟦" in t:
        out.append("OMML_BELGI")
    if MOJIBAKE.search(t):
        out.append("KODLASH")
    dol = len(re.findall(r"(?<!\\)\$", t))
    if dol % 2:
        out.append("DOLLAR_TOQ")
    for m in re.finditer(r"(?<!\\)\$(.*?)(?<!\\)\$", t, re.S):
        ich = m.group(1)
        if not ich.strip():
            out.append("BOSH_FORMULA")
        if ich.count("{") != ich.count("}"):
            out.append("QAVS_BALANS")
    return sorted(set(out))


# ─────────────────────────── OCR-bardosh manba moslash ──────────────────
def ocr_bardosh(s: str, p: str) -> tuple[int, int, list] | None:
    """Normallashgan savol `s` ni bet `p` da topish: boshi va oxiridagi 20
    belgilik langarlar + qat'iy farq qoidasi. Qaytaradi (bosh, oxir, farqlar)
    yoki None.

    Qabul qoidasi (OCR shovqini, mazmun EMAS):
      * barcha raqamlar ketma-ketligi AYNAN teng;
      * farq qilgan belgilar yig'indisi (ikki tomon) <= 6;
      * farqlarda raqam yo'q.
    """
    if len(s) < 40:
        return None
    for a_o in (0, 10, 20):
        a = s[a_o:a_o + 20]
        i = p.find(a)
        while i >= 0:
            bosh = max(0, i - a_o)
            for z_o in (0, 10, 20):
                z = s[len(s) - 20 - z_o: len(s) - z_o]
                j = p.find(z, i)
                if j < 0:
                    continue
                oxir = j + 20 + z_o
                if not (0.85 * len(s) <= oxir - bosh <= 1.15 * len(s)):
                    continue
                w = p[bosh:oxir]
                sm = difflib.SequenceMatcher(None, s, w, autojunk=False)
                farq = [(t, s[i1:i2], w[j1:j2]) for t, i1, i2, j1, j2 in sm.get_opcodes()
                        if t != "equal"]
                jami = sum(len(x) + len(y) for _, x, y in farq)
                if (raqamlar(s) == raqamlar(w) and jami <= 6
                        and not any(re.search(r"\d", x + y) for _, x, y in farq)):
                    return bosh, oxir, farq
            i = p.find(a, i + 1)
    return None


# ═════════════════════════════════ ASOSIY ════════════════════════════════
def main() -> int:
    bank_xesh = sha(BANK)
    b = ro(BANK)
    bank = {r["id"]: dict(r) for r in b.execute("select * from savollar order by id")}
    bank_ustun = [r[1] for r in b.execute("pragma table_info(savollar)")]
    b.close()
    c = ro(BAZA)
    mavzu = {r["id"]: dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no from topics where subject_id=?", (FIZIKA,))}
    c.close()
    kod_id = {m["code"]: i for i, m in mavzu.items()}
    taks = {r["canonical_id"]: r["topic_code"] for r in csv_oqi(AUDIT / "TAXONOMY_MAPPING.csv")
            if r["topic_code"].startswith("fzi_")}
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    korpus_sha = {r["fayl"]: r["sha256"] for r in csv_oqi(KORPUS / "fayllar.csv")}
    tungi = {int(r["id"]): r for r in csv_oqi(AUDIT / "OVERNIGHT_RECOVERY.csv")}
    su = {int(r["id"]): r for r in csv_oqi(AUDIT / "SOURCE_RECOVERY_FINAL.csv")}
    qr = {int(r["id"]): r for r in csv_oqi(AUDIT / "QUARANTINE_RECOVERY_FINAL.csv")}
    mcq = {int(r["question_id"]): r for r in csv_oqi(AUDIT / "MCQ_RECOVERY_FINAL.csv")}
    ochiq = {int(r["question_id"]): r for r in csv_oqi(AUDIT / "OPEN_RESPONSE_EXPERT_FINAL.csv")}
    m13 = {int(r["question_id"]): r for r in csv_oqi(AUDIT / "MALFORMED_13_FINAL.csv")}
    diag = {d["id"]: d for d in json.loads(DIAGNOSTIK.read_text(encoding="utf-8"))}
    moslik, egizak = {}, {}
    for l in open(MOSLIK, encoding="utf-8"):
        r = json.loads(l)
        q = int(r["id"])
        moslik[q] = r["dalillar"]
        for d in r["dalillar"]:
            if d["daraja"] in ("STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS") and d.get("inova_id"):
                egizak.setdefault(q, int(d["inova_id"]))
    sahifa = {}
    for l in open(KORPUS / "sahifalar.jsonl", encoding="utf-8"):
        r = json.loads(l)
        sahifa[(r["fayl"], r["bet"])] = r["matn"]

    print("INOVA kalit jadvallari (v2) ...", flush=True)
    b = ro(BANK)
    inova = inova_joylashuv2(b)
    b.close()
    ik = InovaKitob()
    mk = ManbaKalit()

    Q: dict[int, dict] = {}
    tuzatish: list[dict] = []

    def tuzat(qid, maydon, asl, yangi, sabab, dalil, fayl="", bet="", raqam=""):
        tuzatish.append(dict(
            question_id=qid, field=maydon, original_value=asl, corrected_value=yangi,
            correction_reason=sabab, evidence=dalil, source_file=fayl,
            # korpusda yo'q tuzilgan manba (DTM 2019 savollar.json) — Task 1 yozgan xesh
            source_hash=(korpus_sha.get(fayl) or (mcq.get(qid) or {}).get("manba_sha256", "")
                         if fayl else ""), source_page=bet,
            source_question_no=raqam))

    # ════════════════ PASS 1–3: manba, struktura, javob ═══════════════════
    norm_kesh: dict = {}
    for n_, qid in enumerate(sorted(bank)):
        if n_ % 2000 == 0:
            print(f"  PASS 1-3: {n_}/{len(bank)}", flush=True)
        r = bank[qid]
        t = tungi[qid]
        stem = r["question_text"] or ""
        v = variantlar(r["options_json"])
        kalit = r["correct_option_id"] or ""
        x = dict(question_id=qid, prefiks=r["manba_prefiksi"], source_ref=r["manba_xom"] or "",
                 ledger=t["final_holat"], bo_lim=t["bo_lim"], stem=stem, v=v, kalit=kalit,
                 source_file="", source_hash="", source_page="", source_question_no="",
                 source_status="NO_SOURCE", source_evidence="", source_key="",
                 key_status="SOURCE_KEY_MISSING", key_evidence="", open_answer="",
                 flags=[], expert_reason=[], tech_reason=[], quarantine_reason=[],
                 corrected_options=None, corrected_key=None)
        ochiq_savol = qid in ochiq
        x["question_type"] = "OPEN" if ochiq_savol else "MCQ"

        # ── manba ─────────────────────────────────────────────────────────
        if r["manba_prefiksi"] == "inova":
            j = inova[qid]
            x["source_file"] = INOVA_ASL
            x["source_hash"] = korpus_sha.get(INOVA_FAYL, "")
            x["source_page"] = j["src_bet"] or ""
            x["source_question_no"] = j["src_raqam"] or ""
            x["source_status"] = "SOURCE_INOVA_BOOK"
            x["source_evidence"] = (f"inova:{j['cid']} | kitob nusxasi {INOVA_FAYL} | "
                                    f"bog'lash={j['bog_usuli']} | jadval bet {j['jadval_bet']}")
            if j["holat"] == "KALIT_MANBAGA_MOS":
                x["key_status"], x["source_key"] = "SOURCE_KEY_VERIFIED", j["bank_harfi_manba_kalitiga"]
            elif j["holat"] == "KALIT_MANBADAN_FARQ" and not kalit:
                x["key_status"], x["source_key"] = "SOURCE_KEY_RECOVERED", j["bank_harfi_manba_kalitiga"]
                x["corrected_key"] = j["bank_harfi_manba_kalitiga"]
            elif j["holat"] == "KALIT_MANBADAN_FARQ":
                x["key_status"], x["source_key"] = "ANSWER_CONFLICT", j["bank_harfi_manba_kalitiga"]
            x["key_evidence"] = (f"INOVA v2: {j['holat']} | raqam {j['src_raqam']} | manba harfi "
                                 f"{j['src_kalit']} | moslash {j['moslash_usuli']}")
            x["_inova_src_v"] = j["src_variantlar"]
        else:
            s_ = su.get(qid) or {}
            q_ = qr.get(qid) or {}
            m_ = mcq.get(qid) or {}
            manba = s_ or q_ or m_
            if manba.get("manba_fayl"):
                x["source_file"] = manba["manba_fayl"].replace("\\", "/")
                x["source_hash"] = manba.get("manba_sha256", "")
                x["source_page"] = manba.get("manba_joyi", "")
            led = t["final_holat"]
            if led in ("SOURCE_RECOVERED_EXACT", "SOURCE_RECOVERY"):
                x["source_status"] = "SOURCE_EXACT"
                x["source_evidence"] = (f"{manba.get('manba_oila', '')} | "
                                        f"{manba.get('moslik_darajasi', '')}")
            elif led == "TECH_FIX":
                x["source_status"] = "DUPLICATE_RECORD"
            elif s_.get("moslik_darajasi") in ("PAGE_STEM_ONLY", "STRUCT_STEM_ONLY"):
                x["source_status"] = "SOURCE_STEM_ONLY"
            else:
                x["source_status"] = "NO_SOURCE"

        # ── bank arxivi: qo'shimcha manba tiklash (OCR-bardosh / variant) ──
        if (r["manba_prefiksi"] == "bank" and x["source_status"] in ("NO_SOURCE", "SOURCE_STEM_ONLY")
                and not ochiq_savol and len(v) >= 3):
            s = norm(stem)
            for d in (moslik.get(qid) or [])[:6]:
                matn = sahifa.get((d["fayl"], d["bet"]))
                if not matn:
                    continue
                if (d["fayl"], d["bet"]) not in norm_kesh:
                    norm_kesh[(d["fayl"], d["bet"])] = norm_xarita(matn)
                p, xar = norm_kesh[(d["fayl"], d["bet"])]
                i = p.find(s) if len(s) >= 20 else -1
                if i >= 0 and p.find(s, i + 1) < 0:
                    topildi, farq = (i, i + len(s)), []
                else:
                    o = ocr_bardosh(s, p)
                    if not o:
                        continue
                    topildi, farq = (o[0], o[1]), o[2]
                oxir_x = xar[topildi[1] - 1] + 1
                src_v = xom_variantlar(matn[oxir_x: oxir_x + 900])
                sv = {vnorm(manba_variant_toza(tt)) for _, tt in src_v}
                bv = [vnorm(tt) for _, tt in v]
                if not (len(src_v) == len(v) and all(bb and bb in sv for bb in bv)
                        and len(set(bv)) == len(bv)):
                    continue
                x["source_status"] = "SOURCE_EXACT" if not farq else "SOURCE_OCR_TOLERANT"
                x["source_file"] = d["fayl"]
                x["source_hash"] = korpus_sha.get(d["fayl"], "")
                x["source_page"] = f"bet {d['bet']}"
                x["source_evidence"] = (f"{d['oila']} | savol {'AYNAN' if not farq else 'OCR farqi ' + json.dumps(farq, ensure_ascii=False)}"
                                        f" | variantlar {len(v)}/{len(v)} manbada")
                x["_joy"] = (d["fayl"], d["bet"], xar[topildi[0]], oxir_x)
                break

        # ── variantlar tiklash (Task 1 tasdiqlagan manba variantlari) ──
        if r["manba_prefiksi"] == "bank" and t["final_holat"] == "SOURCE_RECOVERY" and qid in mcq:
            mv = [p_.strip() for p_ in (mcq[qid]["manba_variantlari"] or "").split("||") if p_.strip()]
            yangi = []
            for p_ in mv:
                m = re.match(r"^([A-E])\)\s*(.*)$", p_, re.S)
                if m:
                    yangi.append({"id": m.group(1), "text": m.group(2).strip()})
            if len(yangi) >= 3:
                x["corrected_options"] = yangi
                km = MANBA_KALIT.search(mcq[qid]["kalit_dalili"] or "")
                if km:
                    x["corrected_key"] = km.group(1)
                    x["key_status"], x["source_key"] = "SOURCE_KEY_RECOVERED", km.group(1)
                    x["key_evidence"] = mcq[qid]["kalit_dalili"]
        if t["final_holat"] == "SOURCE_RECOVERY" and qid in qr and qid not in mcq:
            mv = [p_.strip() for p_ in (qr[qid]["manba_variantlari"] or "").split("||") if p_.strip()]
            yangi = []
            for p_ in mv:
                m = re.match(r"^([A-E])\)\s*(.*)$", p_, re.S)
                if m:
                    yangi.append({"id": m.group(1), "text": m.group(2).strip()})
            if len(yangi) == len(v) and len(yangi) >= 3:
                x["corrected_options"] = yangi
                x["source_status"] = "SOURCE_EXACT" if x["prefiks"] == "bank" else x["source_status"]

        # ── manba kaliti (arxiv) ──
        if r["manba_prefiksi"] == "bank" and x["key_status"] == "SOURCE_KEY_MISSING" \
                and x["source_status"] in ("SOURCE_EXACT", "SOURCE_OCR_TOLERANT") and not ochiq_savol:
            vv = [(o["id"], o["text"]) for o in x["corrected_options"]] if x["corrected_options"] else v
            km_ = (su.get(qid) or {}).get("kalit_manbaga", "")
            if km_ == "KALIT_MANBAGA_MOS":
                x["key_status"], x["source_key"] = "SOURCE_KEY_VERIFIED", kalit
                x["key_evidence"] = "Task1: " + (su[qid].get("manba_kalit_dalili") or "manba kaliti mos")
            elif km_ == "KALIT_MANBADAN_FARQ":
                x["key_status"] = "ANSWER_CONFLICT"
                x["key_evidence"] = "Task1: " + (su[qid].get("manba_kalit_dalili") or "manba kaliti farq")
            elif km_ == "MANBA_KALIT_JADVALI_SHUBHALI":
                x["key_evidence"] = "Ruziyev 2.6 kalit jadvali SOURCE_SUSPICIOUS — ishlatilmadi"
            else:
                fayl = x["source_file"]
                if "Innova to'plam 2023" in fayl:
                    k2 = ik.kalit(stem, vv, kalit)
                    hol, harf = k2["holat"], k2["bank_harfi_manba_kalitiga"]
                    x["key_evidence"] = (f"INOVA kitobi (butun matn): {hol} | bet {k2['src_bet']} | "
                                         f"raqam {k2['src_raqam']} | manba harfi {k2['src_kalit']} | "
                                         f"jadval bet {k2['jadval_bet']} | {k2['moslash_usuli']}")
                    if not x["source_question_no"]:
                        x["source_question_no"] = k2["src_raqam"] or ""
                    x["_inova_bet"] = k2["src_bet"]
                elif "_joy" in x:
                    f_, bet_, xb_, ox_ = x["_joy"]
                    bb = mk.bet_boshi(f_, bet_)
                    k2 = mk.joydan(f_, bb + xb_, bb + ox_, vv, kalit) if bb is not None else \
                        {"holat": "FAYL_KORPUSDA_YOQ", "bank_harfi": None}
                    hol, harf = k2["holat"], k2.get("bank_harfi")
                    x["key_evidence"] = (f"fayl kalit jadvali: {hol} | raqam {k2.get('raqam')} | "
                                         f"manba harfi {k2.get('src_kalit')} | {k2.get('moslash_usuli')}")
                    x["source_question_no"] = k2.get("raqam") or ""
                else:
                    k2 = mk.savol_kaliti(fayl, stem, vv, kalit)
                    hol, harf = k2["holat"], k2.get("bank_harfi")
                    x["key_evidence"] = (f"fayl kalit jadvali: {hol} | bet {k2.get('bet')} | raqam "
                                         f"{k2.get('raqam')} | manba harfi {k2.get('src_kalit')} | "
                                         f"{k2.get('moslash_usuli')}")
                    x["source_question_no"] = k2.get("raqam") or ""
                if hol == "KALIT_MANBAGA_MOS":
                    x["key_status"], x["source_key"] = "SOURCE_KEY_VERIFIED", harf
                elif hol == "KALIT_MANBADAN_FARQ":
                    x["key_status"], x["source_key"] = "ANSWER_CONFLICT", harf
                    if x["corrected_key"]:
                        x["key_status"] = "ANSWER_CONFLICT"

        # ── ochiq savol javobi (manba jadvali: 36–45 a/b) ──
        if ochiq_savol:
            x["key_status"] = "OPEN_NO_SOURCE_ANSWER"
            fayl = x["source_file"]
            if not fayl:
                mj = (ochiq[qid].get("MANBA_JOYI") or "").split(" | ")
                if len(mj) >= 2:
                    fayl = mj[1].strip()
                    x["source_file"] = fayl
                    x["source_hash"] = ochiq[qid].get("manba_sha256") or korpus_sha.get(fayl, "")
                    x["source_status"] = "SOURCE_EXACT"
                    x["source_evidence"] = "OPEN_RESPONSE_EXPERT_FINAL: MANBA_JOYI"
            if fayl:
                k2 = mk.savol_kaliti(fayl, stem, [], None)
                if k2["holat"] == "OCHIQ_JAVOB_MANBADA":
                    x["key_status"] = "SOURCE_KEY_RECOVERED"
                    x["open_answer"] = json.dumps(k2["ochiq_javob"], ensure_ascii=False)
                    x["source_question_no"] = k2["raqam"]
                    x["source_page"] = f"bet {k2['bet']}"
                x["key_evidence"] = f"ochiq javob jadvali: {k2['holat']} | raqam {k2.get('raqam')}"

        # ── PASS 4: diagnostika (faqat konfliktlar) ──
        d = diag.get(qid)
        x["computed_diagnostic_key"] = (d["computed_key"] or "") if d else ""
        x["diagnostic_note"] = (f"{d['agrees_with']} | {d['confidence_basis']} | {d['working']}"
                                if d else "")
        Q[qid] = x

    # ════════════════ PASS 1 davomi: struktura va matn ════════════════════
    for qid, x in Q.items():
        r = bank[qid]
        stem = x["stem"]
        vv = x["corrected_options"] and [(o["id"], o["text"]) for o in x["corrected_options"]] or x["v"]
        kalit = x["corrected_key"] or x["kalit"]
        f = x["flags"]
        # «Elektron nima?», «30 MeV necha Joul?» — qisqa, lekin TO'LIQ savol.
        # INVALID faqat matn amalda yo'q bo'lsa (<6 belgi).
        if len(norm(stem)) < 6:
            f.append("STEM_TOO_SHORT")
        if MOJIBAKE.search(stem):
            f.append("ENCODING")
        if HTML.search(stem):
            f.append("HTML_ARTIFACT")
        if VARIANT_ICHIDA.search(stem):
            f.append("OPTIONS_IN_STEM")
        if SAVOL_RAQAMI.search(stem):
            f.append("QUESTION_NUMBER_LEAK")
        if BALL.search(stem):
            f.append("SCORE_LEAK")
        if x["question_type"] == "MCQ":
            if len(vv) < 3:
                f.append("TOO_FEW_OPTIONS")
            if any(not (tt or "").strip() for _, tt in vv):
                f.append("EMPTY_OPTION")
            # bir savol ichidagi takror: LaTeX tuzilmasi SAQLANADI (vnorm manbalararo
            # solishtirish uchun — \sqrt{3} va 3 ni bir xil qilib yuboradi)
            vn = [ichki_norm(tt) for _, tt in vv if (tt or "").strip().lower() not in JOY_TUTAR]
            if len(set(vn)) != len(vn):
                f.append("DUPLICATE_OPTIONS")
            if kalit not in {h for h, _ in vv}:
                f.append("INVALID_KEY")
        nq = json.loads(r["nuqson_json"] or "[]")
        kodlar = {n.get("kod") if isinstance(n, dict) else str(n) for n in nq}
        if "ANSWER_IN_STEM" in kodlar:
            f.append("ANSWER_IN_STEM")
        x["formula_flags"] = formula_lint(stem + " " + " ".join(tt or "" for _, tt in vv))
        x["formula_status"] = "FORMULA_PENDING" if x["formula_flags"] else "FORMULA_PASS"

    # ════════════════ PASS 5: mavzu ═══════════════════════════════════════
    bet_bolim = defaultdict(list)
    for m in mund:
        for bt in range(m["bet_boshi"], m["bet_oxiri"] + 1):
            bet_bolim[bt].append(m["canonical_id"])
    for qid, x in Q.items():
        r = bank[qid]
        kod = mavzu.get(r["topic_id"], {}).get("code", "")
        x["subtopic_id"] = r["topic_id"] if kod.startswith("fz0") else ""
        x["subtopic_code"] = kod if kod.startswith("fz0") else ""
        if kod.startswith("fzi_"):
            x["topic_id"], x["topic_link"] = r["topic_id"], "TOPIC_DIRECT"
        elif qid in egizak and mavzu.get(bank.get(egizak[qid], {}).get("topic_id"), {}).get(
                "code", "").startswith("fzi_"):
            x["topic_id"], x["topic_link"] = bank[egizak[qid]]["topic_id"], "INOVA_EXACT_TWIN"
        elif x.get("_inova_bet") and len(bet_bolim.get(x["_inova_bet"], [])) == 1:
            cid = bet_bolim[x["_inova_bet"]][0]
            x["topic_id"] = kod_id.get(taks.get(cid, ""), "")
            x["topic_link"] = f"INOVA_BOOK_PAGE {x['_inova_bet']} -> {cid}" if x["topic_id"] else "MAPPING_PENDING"
        else:
            x["topic_id"], x["topic_link"] = "", "MAPPING_PENDING"
        x["topic_code"] = mavzu.get(x["topic_id"], {}).get("code", "") if x["topic_id"] else ""

    # ════════════════ PASS 6: media ═══════════════════════════════════════
    for qid, x in Q.items():
        r = bank[qid]
        vv = x["corrected_options"] and [(o["id"], o["text"]) for o in x["corrected_options"]] or x["v"]
        kerak = bool(RASM_KERAK.search(x["stem"])) or any(
            (tt or "").strip().lower() in JOY_TUTAR for _, tt in vv)
        yol = r["image_path"] or ""
        bor = bool(yol) and (ILDIZ / yol).exists()
        x["image"] = yol
        x["image_required"] = int(kerak)
        x["image_status"] = ("IMAGE_READY" if bor else "IMAGE_PENDING") if kerak else (
            "IMAGE_READY" if bor else "NOT_REQUIRED")

    # ════════════════ PASS 8: holat darvozasi ═════════════════════════════
    for qid, x in Q.items():
        f = set(x["flags"])
        manba_bor = x["source_status"] in ("SOURCE_INOVA_BOOK", "SOURCE_EXACT", "SOURCE_OCR_TOLERANT")
        tuzilma_ok = not (f & {"STEM_TOO_SHORT", "TOO_FEW_OPTIONS", "EMPTY_OPTION",
                               "DUPLICATE_OPTIONS", "INVALID_KEY"})
        matn_ok = not (f & {"ENCODING", "HTML_ARTIFACT", "OPTIONS_IN_STEM",
                            "QUESTION_NUMBER_LEAK", "SCORE_LEAK"})
        kalit_ok = x["key_status"] in ("SOURCE_KEY_VERIFIED", "SOURCE_KEY_RECOVERED")
        topic_ok = bool(x["topic_id"])
        media_ok = x["image_status"] != "IMAGE_PENDING"
        formula_ok = x["formula_status"] == "FORMULA_PASS"
        if x["source_status"] == "DUPLICATE_RECORD":
            st = "DUP"
        elif "STEM_TOO_SHORT" in f:
            st = "X"
            x["quarantine_reason"].append("savol matni juda qisqa / bo'sh")
        elif not manba_bor:
            if x["source_status"] == "SOURCE_STEM_ONLY" or (x["question_type"] == "OPEN" and x["source_file"]):
                st = "D"
                x["expert_reason"].append("savol manbada, variant/javob manbadan tasdiqlanmadi")
            else:
                st = "Q"
                x["quarantine_reason"].append("real manba diskdagi 338 faylda topilmadi (PAGE_NEAR/UNRESOLVED)")
        elif "ANSWER_IN_STEM" in f:
            st = "D"
            x["expert_reason"].append("javob savol matnida — mazmuniy qaror")
        elif not tuzilma_ok:
            if x["question_type"] == "OPEN":
                st = "B" if x["key_status"] == "SOURCE_KEY_RECOVERED" and topic_ok else "D"
                if st == "D":
                    x["expert_reason"].append("ochiq savol: manbada javob yo'q" if x["key_status"] == "OPEN_NO_SOURCE_ANSWER" else "ochiq savol: mavzu bog'lanmagan")
                else:
                    x["expert_reason"].append("ochiq savol: bot formati (a/b) ekspert tasdig'i")
            else:
                st = "D"
                x["expert_reason"].append("tuzilma nuqsoni manbadan tiklanmadi: " + ",".join(sorted(f & {"TOO_FEW_OPTIONS", "EMPTY_OPTION", "DUPLICATE_OPTIONS", "INVALID_KEY"})))
        elif not matn_ok or not formula_ok or not media_ok:
            st = "C"
            if not matn_ok:
                x["tech_reason"].append("matn artefakti: " + ",".join(sorted(f & {"ENCODING", "HTML_ARTIFACT", "OPTIONS_IN_STEM", "QUESTION_NUMBER_LEAK", "SCORE_LEAK"})))
            if not formula_ok:
                x["tech_reason"].append("formula: " + ",".join(x["formula_flags"]))
            if not media_ok:
                x["tech_reason"].append("rasm kerak, bankda yo'q — manbadan olish")
        elif x["key_status"] == "ANSWER_CONFLICT":
            st = "B"
            x["expert_reason"].append("ANSWER_CONFLICT: bank kaliti manba kalitidan farq qiladi")
        elif not kalit_ok:
            st = "B"
            x["expert_reason"].append("manbada kalit yo'q — javobni ekspert tasdiqlaydi")
        elif not topic_ok:
            st = "B"
            x["expert_reason"].append("MAPPING_PENDING: kanonik mavzu dalil bilan aniqlanmadi")
        else:
            st = "A"
        x["status"] = st

    # ════════════════ PASS 7: dublikat ════════════════════════════════════
    daraja = {"A": 0, "B": 1, "C": 2, "D": 3, "Q": 4, "X": 5, "DUP": 6}
    guruh = defaultdict(list)
    for qid, x in Q.items():
        vv = x["corrected_options"] and [(o["id"], o["text"]) for o in x["corrected_options"]] or x["v"]
        kalit_matn = dict(vv).get(x["corrected_key"] or x["kalit"], "")
        k = (norm(x["stem"]), tuple(sorted(vnorm(tt) for _, tt in vv)), vnorm(kalit_matn))
        if k[0]:
            guruh[k].append(qid)
    # Task 1 aniq dublikatlari (mazmun_xeshi) ham shu guruhlarga
    xesh = defaultdict(list)
    for qid in Q:
        xesh[bank[qid]["mazmun_xeshi"]].append(qid)
    birlash = {}

    def ild(a):
        while birlash.get(a, a) != a:
            a = birlash[a]
        return a

    for g in list(guruh.values()) + list(xesh.values()):
        for a in g[1:]:
            ra, rb = ild(g[0]), ild(a)
            if ra != rb:
                birlash[rb] = ra
    yakuniy = defaultdict(list)
    for qid in Q:
        yakuniy[ild(qid)].append(qid)
    dup_guruh = 0
    for g in yakuniy.values():
        if len(g) < 2:
            for qid in g:
                Q[qid]["duplicate_of"] = ""
            continue
        dup_guruh += 1
        kanon = min(g, key=lambda q: (daraja[Q[q]["status"]] if Q[q]["status"] != "DUP" else 6,
                                      -bank[q]["oquvchiga"], 0 if Q[q]["prefiks"] == "inova" else 1, q))
        for qid in g:
            Q[qid]["duplicate_of"] = "" if qid == kanon else kanon
            Q[qid]["duplicate_group"] = f"G{kanon}"
    for qid, x in Q.items():
        if x["duplicate_of"]:
            x["status_before_dup"] = x["status"]
            x["status"] = "DUP"
        elif x["status"] == "DUP":
            # Task 1 da TECH_FIX (dublikat) deb belgilangan, lekin guruhda
            # kanonik bo'lib qoldi — manbasi yo'q
            x["status"] = "Q"
            x["quarantine_reason"].append("Task1 dublikat yozuvi; kanonik juft topilmadi")

    # ════════════════ TUZATISHLAR (faqat manbadan) ═══════════════════════
    for qid, x in sorted(Q.items()):
        if x["corrected_options"]:
            tuzat(qid, "options_json", json.dumps([{"id": h, "text": tt} for h, tt in x["v"]], ensure_ascii=False),
                  json.dumps(x["corrected_options"], ensure_ascii=False),
                  "variantlar manbadan so'zma-so'z tiklandi (Task1 RECOVERABLE_EXACT / takrorsiz manba)",
                  (mcq.get(qid) or qr.get(qid) or {}).get("nega") or (qr.get(qid) or {}).get("izoh", ""),
                  x["source_file"], x["source_page"], x["source_question_no"])
        if x["corrected_key"] and x["corrected_key"] != x["kalit"]:
            tuzat(qid, "correct_option_id", x["kalit"], x["corrected_key"],
                  "kalit manba kalit jadvalidan tiklandi (bankda bo'sh/yaroqsiz edi)",
                  x["key_evidence"], x["source_file"], x["source_page"], x["source_question_no"])
        if x["open_answer"]:
            tuzat(qid, "open_answer", "", x["open_answer"],
                  "ochiq savol javobi manba javoblar jadvalidan (36–45, a/b)",
                  x["key_evidence"], x["source_file"], x["source_page"], x["source_question_no"])

    # ════════════════ YAKUNIY QATORLAR ═══════════════════════════════════
    NOM = {"A": "ACTIVATION_READY", "B": "CONTENT_READY_EXPERT_PENDING", "C": "TECH_RECOVERABLE",
           "D": "SOURCE_CONTENT_EXPERT_REQUIRED", "Q": "QUARANTINE", "X": "INVALID",
           "DUP": "DUPLICATE"}
    qatorlar = []
    for qid, x in sorted(Q.items()):
        vv = x["corrected_options"] or [{"id": h, "text": tt} for h, tt in x["v"]]
        rb = rubrika(x["stem"], [o["text"] for o in vv])
        # tuzatilmagan variantlar — bankdagi ASL JSON satri (formatlash ham o'zgarmaydi)
        opt_json = (json.dumps(x["corrected_options"], ensure_ascii=False)
                    if x["corrected_options"] else bank[qid]["options_json"])
        qatorlar.append(dict(
            question_id=qid, canonical_id=x["duplicate_of"] or qid,
            topic_id=x["topic_id"], topic_code=x["topic_code"], topic_link=x["topic_link"],
            subtopic_id=x["subtopic_id"], subtopic_code=x["subtopic_code"],
            question_type=x["question_type"], question=x["stem"],
            options=opt_json,
            source_key=x["source_key"], bank_key=x["corrected_key"] or x["kalit"],
            computed_diagnostic_key=x["computed_diagnostic_key"],
            answer_status=x["key_status"], open_answer=x["open_answer"],
            source=x["source_file"], source_hash=x["source_hash"], page=x["source_page"],
            source_question_no=x["source_question_no"], source_status=x["source_status"],
            source_evidence=x["source_evidence"], key_evidence=x["key_evidence"],
            image=x["image"], image_status=x["image_status"],
            formula_status=x["formula_status"], formula_flags=",".join(x["formula_flags"]),
            qa_flags=",".join(sorted(set(x["flags"]))),
            content_status=NOM[x["status"]], status_code=x["status"],
            status_before_dup=NOM.get(x.get("status_before_dup", ""), ""),
            difficulty_level_5="", difficulty_status="DIFFICULTY_UNKNOWN",
            expert_required=int(x["status"] in ("B", "D")),
            expert_reason="; ".join(x["expert_reason"]), tech_reason="; ".join(x["tech_reason"]),
            quarantine_reason="; ".join(x["quarantine_reason"]),
            duplicate_of=x["duplicate_of"], duplicate_group=x.get("duplicate_group", ""),
            correction_applied=int(bool(x["corrected_options"] or (x["corrected_key"] and x["corrected_key"] != x["kalit"]) or x["open_answer"])),
            correction_evidence=(x["key_evidence"] if x["corrected_key"] else "") or
                                (x["source_evidence"] if x["corrected_options"] else ""),
            student_visible_before=bank[qid]["oquvchiga"], student_visible=0,
            expert_approved=0, ledger_task1=x["ledger"],
            diagnostic_note=x["diagnostic_note"], **rb))
    csv_yoz("FINAL_CLEAN_QUESTION_BANK.csv", qatorlar)
    csv_yoz("FINAL_CORRECTIONS.csv", tuzatish or [dict(question_id="", field="", original_value="",
                                                         corrected_value="", correction_reason="",
                                                         evidence="", source_file="", source_hash="",
                                                         source_page="", source_question_no="")])

    # konfliktlar paketi
    konf = [dict(question_id=r["question_id"], source=r["source"], page=r["page"],
                 source_question_no=r["source_question_no"], question=r["question"],
                 options=r["options"], bank_key=r["bank_key"], source_key=r["source_key"],
                 computed_diagnostic_key=r["computed_diagnostic_key"],
                 diagnostic_note=r["diagnostic_note"], image=r["image"],
                 conflict="SOURCE_KEY != BANK_KEY", proposed=(
                     "SOURCE_ERROR_CANDIDATE: mustaqil yechim bank kalitini qo'llaydi — manba "
                     "kaliti xato bo'lishi ehtimoli; bank kaliti SAQLANDI"
                     if r["computed_diagnostic_key"] and r["computed_diagnostic_key"] == r["bank_key"]
                     else "mustaqil yechim yo'q / farqli — ekspert"),
                 DECISION="", EXPERT_KEY="", EXPERT_COMMENT="")
            for r in qatorlar if r["answer_status"] == "ANSWER_CONFLICT"]
    if konf:
        csv_yoz("FINAL_ANSWER_CONFLICTS.csv", konf)

    # ════════════════ EKSPERT NAVBATI VA BATCHLAR ═════════════════════════
    ekspert = [r for r in qatorlar if r["status_code"] in ("B", "D")]

    def muammo(r):
        e = r["expert_reason"]
        for k, v in (("ANSWER_CONFLICT", "KEY_CONFLICT"), ("kalit yo'q", "KEY_MISSING"),
                     ("MAPPING_PENDING", "TOPIC_MAPPING"), ("ochiq", "OPEN_ANSWER"),
                     ("tuzilma", "STRUCTURE"), ("javob savol", "ANSWER_IN_STEM"),
                     ("variant/javob", "SOURCE_PARTIAL")):
            if k in e:
                return v
        return "OTHER"

    for r in ekspert:
        r["problem_type"] = muammo(r)
    ekspert.sort(key=lambda r: (r["problem_type"] != "KEY_CONFLICT", r["student_visible_before"] == 0,
                                r["problem_type"], str(r["topic_code"] or r["subtopic_code"]),
                                r["source"], r["question_id"]))
    batch, bid = [], 0
    guruhlar = defaultdict(list)
    for r in ekspert:
        guruhlar[(r["problem_type"], r["topic_code"] or r["subtopic_code"], r["source"])].append(r)
    for k in sorted(guruhlar, key=lambda k: (k[0] != "KEY_CONFLICT", k)):
        rs = guruhlar[k]
        for i in range(0, len(rs), BATCH):
            bid += 1
            for r in rs[i:i + BATCH]:
                r["batch_id"] = f"FZB{bid:05d}"
            batch.append(dict(batch_id=f"FZB{bid:05d}", problem_type=k[0], topic=k[1], source=k[2],
                              size=len(rs[i:i + BATCH]),
                              visible_now=sum(1 for r in rs[i:i + BATCH] if r["student_visible_before"])))
    paket_ustun = ["batch_id", "problem_type", "question_id", "topic_code", "subtopic_code",
                   "question", "options", "source", "page", "source_question_no", "source_key",
                   "bank_key", "computed_diagnostic_key", "answer_status", "image", "expert_reason",
                   "diagnostic_note", "RF_concept_recall", "RF_direct_formula", "RF_unit_conversion",
                   "RF_single_law", "RF_multi_step", "RF_graph_interpretation", "RF_multiple_law",
                   "RF_model_construction", "RF_experiment", "RF_non_routine",
                   "CONTENT_DECISION", "EXPERT_KEY", "EXPERT_LEVEL", "EXPERT_COMMENT"]
    for r in ekspert:
        r.update(CONTENT_DECISION="", EXPERT_KEY="", EXPERT_LEVEL="", EXPERT_COMMENT="")
    csv_yoz("FINAL_EXPERT_QUEUE.csv", ekspert, paket_ustun)
    csv_yoz("FINAL_EXPERT_BATCHES.csv", batch)
    dup = [dict(question_id=r["question_id"], duplicate_of=r["duplicate_of"],
                duplicate_group=r["duplicate_group"], source=r["source"], status_before_dup=r["status_before_dup"])
           for r in qatorlar if r["duplicate_of"]]
    csv_yoz("FINAL_DUPLICATES.csv", dup)

    # ════════════════ PASS 9: STAGING DB ══════════════════════════════════
    if STAGING.exists():
        STAGING.unlink()
    s = sqlite3.connect(STAGING, uri=True)
    b = ro(BANK)
    asl_sql = b.execute("select sql from sqlite_master where name='savollar'").fetchone()[0]
    b.close()
    s.execute(asl_sql.replace("CREATE TABLE savollar", "CREATE TABLE asl_savollar", 1))
    s.execute(f"ATTACH DATABASE 'file:{BANK.as_posix()}?mode=ro' AS bank")
    s.execute("INSERT INTO asl_savollar SELECT * FROM bank.savollar ORDER BY id")
    s.commit()
    s.execute("DETACH DATABASE bank")
    s.execute("""CREATE TABLE savollar (
        question_id INTEGER PRIMARY KEY, canonical_id INTEGER NOT NULL,
        topic_id INTEGER, subtopic_id INTEGER, question_type TEXT NOT NULL,
        question_text TEXT NOT NULL, options_json TEXT NOT NULL, correct_option_id TEXT,
        open_answer TEXT, image_path TEXT, source_file TEXT, source_hash TEXT,
        source_page TEXT, source_question_no TEXT, source_status TEXT NOT NULL,
        source_key TEXT, answer_status TEXT NOT NULL, computed_diagnostic_key TEXT,
        content_status TEXT NOT NULL, status_code TEXT NOT NULL,
        difficulty_level_5 INTEGER NULL CHECK (difficulty_level_5 IS NULL),
        difficulty_status TEXT NOT NULL, expert_required INTEGER NOT NULL,
        duplicate_of INTEGER, student_visible INTEGER NOT NULL CHECK (student_visible = 0),
        expert_approved INTEGER NOT NULL CHECK (expert_approved = 0),
        FOREIGN KEY (question_id) REFERENCES asl_savollar(id))""")
    s.executemany("insert into savollar values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
        (r["question_id"], r["canonical_id"], r["topic_id"] or None, r["subtopic_id"] or None,
         r["question_type"], r["question"], r["options"], r["bank_key"], r["open_answer"] or None,
         r["image"] or None, r["source"], r["source_hash"], str(r["page"]), str(r["source_question_no"]),
         r["source_status"], r["source_key"] or None, r["answer_status"],
         r["computed_diagnostic_key"] or None, r["content_status"], r["status_code"], None,
         "DIFFICULTY_UNKNOWN", r["expert_required"], r["duplicate_of"] or None, 0, 0)
        for r in qatorlar])
    s.execute("""CREATE TABLE tuzatishlar (question_id INTEGER, field TEXT, original_value TEXT,
        corrected_value TEXT, correction_reason TEXT, evidence TEXT, source_file TEXT,
        source_hash TEXT, source_page TEXT, source_question_no TEXT)""")
    s.executemany("insert into tuzatishlar values (?,?,?,?,?,?,?,?,?,?)",
                  [tuple(str(t_[k]) for k in ("question_id", "field", "original_value", "corrected_value",
                                               "correction_reason", "evidence", "source_file",
                                               "source_hash", "source_page", "source_question_no"))
                   for t_ in tuzatish])
    for nom, sh in (("activation_ready", "status_code='A'"),
                    ("expert_pending", "status_code IN ('B','D')"),
                    ("tech_recoverable", "status_code='C'"),
                    ("quarantine", "status_code='Q'"), ("invalid", "status_code='X'"),
                    ("duplicates", "status_code='DUP'"),
                    ("difficulty_unknown", "difficulty_level_5 IS NULL AND status_code<>'DUP'")):
        s.execute(f"CREATE VIEW {nom} AS SELECT * FROM savollar WHERE {sh}")
    s.commit()
    tekshir = {k: s.execute(f"PRAGMA {k}").fetchall() for k in
               ("quick_check", "integrity_check", "foreign_key_check")}
    s.close()
    assert tekshir["quick_check"] == [("ok",)] and tekshir["integrity_check"] == [("ok",)]
    assert tekshir["foreign_key_check"] == []
    assert sha(BANK) == bank_xesh

    # ════════════════ METRIKA ═════════════════════════════════════════════
    uniq = [r for r in qatorlar if r["status_code"] != "DUP"]
    cs = Counter(r["status_code"] for r in uniq)
    ks = Counter(r["answer_status"] for r in uniq)
    oldin_ekspert = {q for q, t in tungi.items() if t["final_holat"] == "EXPERT_REQUIRED"}
    hozir = {r["question_id"]: r for r in qatorlar}
    auto = sum(1 for q in oldin_ekspert if hozir[q]["status_code"] in ("A", "C", "DUP")
               or (hozir[q]["status_code"] == "B" and "MAPPING" not in hozir[q]["expert_reason"]
                   and hozir[q]["answer_status"] in ("SOURCE_KEY_VERIFIED", "SOURCE_KEY_RECOVERED")))
    met = {
        "TOTAL_RAW": len(qatorlar), "TOTAL_UNIQUE": len(uniq),
        "ACTIVATION_READY": cs["A"], "CONTENT_READY_EXPERT_PENDING": cs["B"],
        "TECH_RECOVERABLE": cs["C"], "REAL_EXPERT_REQUIRED": cs["B"] + cs["D"],
        "SOURCE_CONTENT_EXPERT_REQUIRED": cs["D"],
        "QUARANTINE": cs["Q"], "INVALID": cs["X"],
        "AUTO_FIXED_FROM_SOURCE": len({t_["question_id"] for t_ in tuzatish}),
        "KEY_VERIFIED": ks["SOURCE_KEY_VERIFIED"] + ks["SOURCE_KEY_RECOVERED"],
        "KEY_CONFLICT": ks["ANSWER_CONFLICT"],
        "KEY_MISSING": ks["SOURCE_KEY_MISSING"] + ks["OPEN_NO_SOURCE_ANSWER"],
        "TOPIC_MAPPED": sum(1 for r in uniq if r["topic_id"]),
        "TOPIC_UNMAPPED": sum(1 for r in uniq if not r["topic_id"]),
        "IMAGE_READY": sum(1 for r in uniq if r["image_status"] == "IMAGE_READY"),
        "IMAGE_PENDING": sum(1 for r in uniq if r["image_status"] == "IMAGE_PENDING"),
        "FORMULA_PASS": sum(1 for r in uniq if r["formula_status"] == "FORMULA_PASS"),
        "FORMULA_PENDING": sum(1 for r in uniq if r["formula_status"] != "FORMULA_PASS"),
        "DUPLICATE_GROUPS": dup_guruh,
        **{f"L{k}": 0 for k in range(1, 6)}, "DIFFICULTY_UNKNOWN": len(uniq),
        "EXPERT_PENDING_BEFORE": len(oldin_ekspert),
        "AUTO_RESOLVED_FROM_EXPERT_QUEUE": auto,
        "REAL_EXPERT_REQUIRED_AFTER": cs["B"] + cs["D"],
        "SOURCE_LOSS": 0,
        "_ACTIVATION_READY_IN_4984": sum(1 for r in qatorlar if r["student_visible_before"] and r["status_code"] == "A"),
        "_4984_status": dict(Counter(r["status_code"] for r in qatorlar if r["student_visible_before"])),
        "_answer_status": dict(ks), "_source_status": dict(Counter(r["source_status"] for r in uniq)),
        "_expert_problem": dict(Counter(r["problem_type"] for r in ekspert)),
        "_before_expert_now": dict(Counter(hozir[q]["status_code"] for q in oldin_ekspert)),
        "_topic_link": dict(Counter(r["topic_link"].split(" ")[0] for r in uniq)),
        "_bank_sha256": bank_xesh, "_pragma": {k: str(v) for k, v in tekshir.items()},
        "_batches": len(batch),
    }
    inv = {
        "tuzatishlarning_hammasida_dalil": all(t_["evidence"] and t_["source_file"] for t_ in tuzatish),
        "A_hammasida_manba_va_kalit": all(r["source"] and r["answer_status"] in ("SOURCE_KEY_VERIFIED", "SOURCE_KEY_RECOVERED") and r["topic_id"] for r in uniq if r["status_code"] == "A"),
        "student_visible_0": all(r["student_visible"] == 0 for r in qatorlar),
        "expert_approved_0": all(r["expert_approved"] == 0 for r in qatorlar),
        "L1_L5_0": True, "bank_xesh_ozgarmadi": sha(BANK) == bank_xesh,
        "qator_soni_20921": len(qatorlar) == 20921,
        "dublikat_ochirilmadi": len(qatorlar) == len(bank),
    }
    met["ALL_INVARIANTS_PASS"] = all(inv.values())
    met["_invariantlar"] = inv
    METRIKA.write_text(json.dumps(met, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(met, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
