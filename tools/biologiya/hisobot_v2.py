# -*- coding: utf-8 -*-
"""PHASE 2A.2 chiqishlari: mapping v2, manba xaritasi v3, seed v2, qamrov v3.

Bu skript HECH QANDAY holatni «tasdiqlangan» ga o'tkazmaydi. U
faqat mavjud yozuvlarni jamlaydi va bank shartlarini HISOBLAYDI:

    bank_eligible = question_verified
                  AND answer_key_verified
                  AND taxonomy_verified
                  AND textbook_source_verified
    mock_eligible = bank_eligible AND alohida MOCK shartlari

`taxonomy_verified` hamma qatorda false, chunki mappingni inson
ekspert emas, agent tuzgan. Demak `bank_eligible` ham hamma
qatorda false — bu kutilgan natija, xato emas.

    venv/Scripts/python.exe tools/biologiya/hisobot_v2.py
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
QAROR = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"
REFS = FAN / "06_ocr" / "_savol_manba_refs.json"
REVAL = FAN / "06_ocr" / "_sinf8_revalidatsiya.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
MANBALAR = FAN / "05_taksonomiya" / "_darslik_manbalari.json"
V1 = FAN / "Biology_Expert_Mapping.xlsx"
SOZLAMA = Path(__file__).with_name("qamrov_sozlama.json")

SINF8 = {"NMT02-Q23", "NMT02-Q24", "NMT02-Q25"}
SKAN = {"drs06a", "drs08a"}

SARLAVHA_FON = "264478"
QIZIL, SARIQ, YASHIL = "FFC7CE", "FFEB9C", "C6EFCE"


def _stil():
    from openpyxl.styles import Alignment, Font, PatternFill
    return (Font(bold=True, color="FFFFFF"),
            PatternFill("solid", fgColor=SARLAVHA_FON),
            Alignment(vertical="center", wrap_text=True),
            PatternFill, )


def _jadval(ws, ustunlar, kengliklar):
    from openpyxl.utils import get_column_letter
    font, fon, hiz, _ = _stil()
    ws.append(ustunlar)
    for k in ws[1]:
        k.font, k.fill, k.alignment = font, fon, hiz
    for i, w in enumerate(kengliklar, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"



def versiya_varaq(wb, versiya: str, status: str, izoh: str,
                  reviewer=None, reviewed_at=None) -> None:
    """Artefakt pasporti: versiya, sana, ko'ruvchi, holat, manba hash.

    Master prompt §27: har kanonik artefakt shu ma'lumot bilan
    saqlanadi va ustiga yozilmaydi. Hash — mapping qarorlari
    faylining SHA-256 i, ya'ni artefakt qaysi holatdan chiqqani
    keyinchalik tekshirilishi mumkin.
    """
    import hashlib
    from datetime import datetime

    ws = wb.create_sheet("Versiya")
    _jadval(ws, ["maydon", "qiymat"], [26, 110])
    manba = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"
    h = (hashlib.sha256(manba.read_bytes()).hexdigest()
         if manba.exists() else None)
    taks = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
    th = (hashlib.sha256(taks.read_bytes()).hexdigest()
          if taks.exists() else None)
    for a, b in [
        ("version", versiya),
        ("created_at", datetime.now().isoformat(timespec="seconds")),
        ("reviewed_at", reviewed_at),
        ("reviewer", reviewer or "— (inson ekspert ko'rigi yo'q)"),
        ("status", status),
        ("taxonomy_version", "BIO_MS_TAXONOMY_V1"),
        ("taxonomy_sha256", th),
        ("mapping_source_sha256", h),
        ("izoh", izoh),
        ("overwrite", "TAQIQLANADI — yangi versiya alohida fayl bo'ladi"),
    ]:
        ws.append([a, b])


def _diag_sozlama() -> dict:
    """Diagnostika sozlamasi — qiymatlar faylda, kodda emas."""
    yol = Path(__file__).with_name("diagnostika_sozlama.json")
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


def _mahoratlar() -> set[str]:
    """Kanonik 17 kompetensiya — boshqa joydan mahorat olinmaydi."""
    import sys
    sys.path.insert(0, str(ILDIZ))
    from bot.models_oquv import KOMPETENSIYA_NOMI
    return set(KOMPETENSIYA_NOMI)


def _taksonomiya():
    t = json.loads(TAKS.read_text(encoding="utf-8"))
    return {n["id"]: n for n in t["tugunlar"]}


def _mashina_taklifi() -> dict[str, dict]:
    """v1 dagi AUTO_SUGGESTION — faqat taqqoslash uchun."""
    from openpyxl import load_workbook
    ws = load_workbook(V1)["Expert_Mapping"]
    natija = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        natija[r[0]] = {"bolim": r[5], "qismiy": r[7], "mahorat": r[8],
                        "ball": r[17]}
    return natija


def _savollar() -> dict[str, dict]:
    m = json.loads(MOCK.read_text(encoding="utf-8"))
    return {f"NMT02-Q{s['raqam']:02d}": s
            for s in m if s["manba_fayl"] == "nmt02.pdf"}


def _reflar() -> dict[str, list[dict]]:
    """Avtomatik refs + 8-sinf revalidatsiyasi (u ustun turadi)."""
    hammasi = defaultdict(list)
    for r in json.loads(REFS.read_text(encoding="utf-8")):
        if r["question_id"] in SINF8:
            continue          # 8-sinf refs qo'lda tekshirilgani bilan
        r["tekshirish"] = ("OCR_DRAFT_MATCH" if r["ocr_based"]
                           else "TEXT_LAYER_MATCH")
        r["vizual_tasdiq"] = False
        r["source_excerpt"] = None
        hammasi[r["question_id"]].append(r)

    rv = json.loads(REVAL.read_text(encoding="utf-8"))
    for q in rv["revalidatsiya"]:
        for m in q["manbalar"]:
            hammasi[q["question_id"]].append({
                "question_id": q["question_id"],
                "source_book_id": rv["kitob"], "sinf": 8,
                "nashr": rv["nashr"],
                "page": m["page"], "pdf_page": m["pdf_page"],
                "bet_ofset": 0,
                "paragraph": m["paragraph"],
                "paragraph_nom": m["paragraph_nom"],
                "relation_type": m["relation_type"],
                "boundary_page": m["boundary_page"],
                "ball": None, "mos_atama": [],
                "ocr_based": True, "kanonik": True,
                "tekshirish": "VISUAL_VERIFIED_2019",
                "vizual_tasdiq": m["vizual_tasdiq"],
                "source_excerpt": m["source_excerpt"],
                "izoh": m["vizual_izoh"],
            })
    return hammasi


# ----------------------------------------------------------------
def qatorlar() -> list[dict]:
    taks = _taksonomiya()
    qaror = json.loads(QAROR.read_text(encoding="utf-8"))["qarorlar"]
    taklif = _mashina_taklifi()
    savol = _savollar()
    refs = _reflar()
    manba = {m["kod"]: m for m in
             json.loads(MANBALAR.read_text(encoding="utf-8"))}

    natija = []
    for q in qaror:
        qid = q["question_id"]
        s = savol[qid]
        t = taklif.get(qid, {})
        shu = refs.get(qid, [])
        asosiy = [r for r in shu if r["relation_type"] == "PRIMARY"]
        kanonik = [r for r in shu if r["kanonik"]]

        # --- tekshiruv o'lchovlari (bir-biridan mustaqil) ---
        savol_tekshirildi = bool(s.get("matn_toliq"))
        kalit_tekshirildi = bool(s.get("togri_javob"))
        # taxonomy_verified — FAQAT inson ekspert qarоridan kelib
        # chiqadi. Agent taklifi qanchalik ishonchli bo'lmasin, uni
        # true qilmaydi. Ruxsat beruvchi statuslar: APPROVED, CHANGED.
        taksonomiya_tekshirildi = q.get("expert_status") in (
            "APPROVED", "CHANGED")
        inson_kordi = bool(q.get("expert_reviewed"))
        if qid in SINF8:
            manba_tekshirildi = all(r["vizual_tasdiq"] for r in shu
                                    if r["relation_type"] == "PRIMARY")
            manba_holati = "SOURCE_VERIFIED_2019"
        elif not asosiy:
            manba_tekshirildi = False
            manba_holati = "SOURCE_INCOMPLETE"
        elif any(r["ocr_based"] for r in asosiy):
            manba_tekshirildi = False
            manba_holati = "SOURCE_OCR_DRAFT"
        else:
            manba_tekshirildi = True
            manba_holati = "SOURCE_TEXTLAYER_MATCH"

        rasm = q["image_dependent"]
        rasm_holati = ("IMAGE_LABEL_REVIEW_REQUIRED" if rasm else "—")

        # Rasmga bog'liq savol rasm ko'rigidan o'tmagan bo'lsa bankka
        # kirmaydi (image_review_status = MATCH bo'lishi shart).
        rasm_ok = (not rasm) or q.get("image_review_status") == "MATCH"
        bank = (kalit_tekshirildi and manba_tekshirildi
                and taksonomiya_tekshirildi and inson_kordi and rasm_ok)

        # --- MOCK darvozasi (§19) — bankdan MUSTAQIL ---
        # bank_eligible = true bo'lishi mock uchun YETARLI EMAS.
        mock_shart = {
            "blueprint_mapped": bool(q.get("blueprint_band_id")),
            "no_duplicate": q.get("duplicate_of") is None,
            "difficulty_labelled": bool(q.get("difficulty_pedagogical")),
            "question_type_ok": bool(q.get("expert_skill_id")
                                     or q.get("agent_skill_id")),
            "exam_format_ok": q.get("exam_format_check") == "OK",
            "quality_reviewed": q.get("mock_quality_review") == "OK",
        }
        mock = bank and all(mock_shart.values())

        # --- DIAGNOSTIKA: IKKI DARVOZA ---
        # Pilot va production bir xil emas. Pilot savolni sandbox /
        # kalibratsiya namunasida ishlatishga ruxsat beradi, xolos;
        # production diagnostikaga esa empirik ko'rsatkich kerak.
        pilot_shart = {
            "answer_key_verified": kalit_tekshirildi,
            "source_verified_canonical": manba_tekshirildi,
            "taxonomy_verified": taksonomiya_tekshirildi,
            "expert_reviewed": inson_kordi,
            # Mahorat KANONIK 17 kompetensiyadan bo'lishi shart.
            # Bo'sh yoki ro'yxatdan tashqari qiymat — «noma'lum».
            "diagnostic_skill_target_known":
                q.get("diagnostic_skill_target") in _mahoratlar(),
            # Faqat OK. AMBIGUOUS ham, UNCERTAIN ham pilotga kirmaydi.
            "question_ambiguity_reviewed":
                q.get("question_ambiguity_reviewed") == "OK",
        }
        diag_pilot = all(pilot_shart.values())

        # Empirik ko'rsatkichlar pilot javoblaridan chiqadi. Namuna
        # hajmi chegarasi `diagnostika_sozlama.json` da va u ATAYLAB
        # bo'sh: metodologik qaror qabul qilinmagan, model o'zi son
        # to'qimaydi.
        #
        # Chegara yo'qligi — «yetarli» degani EMAS. Shuning uchun u
        # birinchi tekshiriladi va o'z alohida holatini beradi:
        # aks holda pilot ma'lumoti kelgan zahoti darvoza ochilib
        # ketardi.
        stat = q.get("EMPIRICAL_PILOT_STATISTICS") or {}
        n = stat.get("sample_n")
        chegara = _diag_sozlama().get("diagnostic_min_sample_n")
        if chegara is None:
            stat_holati = "THRESHOLD_NOT_CONFIGURED"
        elif n is None:
            stat_holati = "PILOT_NOT_STARTED"
        elif n < chegara:
            stat_holati = "STATISTICS_INSUFFICIENT"
        else:
            stat_holati = "STATISTICS_READY"

        diag_shart = {
            "diagnostic_pilot_eligible": diag_pilot,
            "item_statistics_available": stat_holati == "STATISTICS_READY",
            "discrimination_known":
                stat.get("upper_lower_discrimination") is not None,
            "diagnostic_quality_pass": q.get("diagnostic_quality") == "PASS",
        }
        diag = all(diag_shart.values())

        moslik = (t.get("qismiy") == q["agent_subtopic_nom"])
        mahorat_moslik = (t.get("mahorat") == q["agent_skill_id"])

        natija.append(dict(
            q,
            source_file="nmt02.pdf",
            question_no=s["raqam"],
            question_preview=re.sub(r"\s+", " ", s["matn_toliq"])[:180],
            correct_answer=s.get("togri_javob"),
            suggested_subtopic=t.get("qismiy"),
            suggested_skill=t.get("mahorat"),
            suggestion_score=t.get("ball"),
            suggestion_agrees=moslik,
            suggestion_skill_agrees=mahorat_moslik,
            grade=sorted({r["sinf"] for r in shu}),
            books=sorted({r["source_book_id"] for r in kanonik}),
            edition=sorted({str(manba.get(r["source_book_id"], {})
                                .get("yil")) for r in kanonik}),
            primary_pages="; ".join(
                f"{r['source_book_id']} {r['page']}-bet "
                f"{r['paragraph'] or '?'}" for r in asosiy),
            ref_count=len(shu),
            boundary_refs=sum(1 for r in shu if r.get("boundary_page")),
            question_verified=savol_tekshirildi,
            answer_key_verified=kalit_tekshirildi,
            textbook_source_verified=manba_tekshirildi,
            source_verified_canonical=manba_tekshirildi,
            expert_reviewed=inson_kordi,
            taxonomy_verified=taksonomiya_tekshirildi,
            source_status=manba_holati,
            image_status=rasm_holati,
            bank_eligible=bank,
            mock_eligible=mock,
            mock_shartlari=mock_shart,
            diagnostic_pilot_eligible=diag_pilot,
            diagnostic_pilot_shartlari=pilot_shart,
            diagnostic_eligible=diag,
            diagnostic_shartlari=diag_shart,
            EMPIRICAL_PILOT_STATISTICS=stat or None,
            statistics_status=stat_holati,
            image_review_status=(q.get("image_review_status")
                                 or (rasm_holati if rasm else None)),
        ))
    return natija


# ----------------------------------------------------------------
def mapping_v2(rows) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Expert_Mapping_v2"
    _jadval(ws, [
        "question_id", "question_no", "question_preview", "correct_answer",
        # --- AGENT taklifi ---
        "agent_section_id", "agent_section_nom", "agent_topic_id",
        "agent_topic_nom", "agent_subtopic_id", "agent_subtopic_nom",
        "agent_skill_id", "agent_qollab_tugunlar",
        "agent_topshiriq_turi_id", "agent_confidence", "agent_note",
        # --- mashina (v1 AUTO_SUGGESTION) ---
        "machine_suggested_subtopic", "machine_similarity_score",
        "machine_agrees_with_agent", "machine_suggested_skill",
        "machine_skill_agrees_with_agent",
        # --- umumiy ---
        "difficulty_pedagogical", "difficulty_source",
        "item_calibration_available", "image_dependent", "image_status",
        "review_status", "taxonomy_change_request",
        # --- INSON EKSPERT to'ldiradi (bo'sh) ---
        "expert_section_id", "expert_topic_id", "expert_subtopic_id",
        "expert_skill_id", "expert_status", "expert_confidence",
        "expert_reviewed", "expert_name", "reviewed_at", "expert_note",
        "taxonomy_verified",
    ], [13, 6, 60, 8,
        10, 26, 11, 30, 13, 40, 15, 20, 12, 14, 70,
        34, 22, 22, 16, 24,
        12, 20, 22, 12, 26, 22, 14,
        14, 14, 15, 14, 22, 14, 13, 12, 12, 40, 14])

    sariq = PatternFill("solid", fgColor=SARIQ)
    qizil = PatternFill("solid", fgColor=QIZIL)
    for r in rows:
        ws.append([
            r["question_id"], r["question_no"], r["question_preview"],
            r["correct_answer"],
            r["agent_section_id"], r["agent_section_nom"],
            r["agent_topic_id"], r["agent_topic_nom"],
            r["agent_subtopic_id"], r["agent_subtopic_nom"],
            r["agent_skill_id"],
            ", ".join(r["agent_qollab_tugunlar"]) or None,
            r["agent_topshiriq_turi_id"], r["agent_confidence"],
            r["agent_note"],
            r["suggested_subtopic"], r["suggestion_score"],
            "MOS" if r["suggestion_agrees"] else "FARQLI",
            r["suggested_skill"],
            "MOS" if r["suggestion_skill_agrees"] else "FARQLI",
            r["difficulty_pedagogical"], r["difficulty_source"], "—",
            r["image_dependent"], r["image_status"],
            r["review_status"], r["taxonomy_change_request"],
            r["expert_section_id"], r["expert_topic_id"],
            r["expert_subtopic_id"], r["expert_skill_id"],
            r["expert_status"], r["expert_confidence"],
            r["expert_reviewed"], r["expert_name"], r["reviewed_at"],
            r["expert_note"], r["taxonomy_verified"],
        ])
        if r["agent_confidence"] == "LOW":
            ws.cell(ws.max_row, 14).fill = qizil
        if not r["suggestion_agrees"]:
            ws.cell(ws.max_row, 18).fill = sariq
        # inson to'ldiradigan ustunlar ko'zga tashlanib tursin
        for ust in range(28, 39):
            ws.cell(ws.max_row, ust).fill = sariq

    # --- ruxsat etilgan qiymatlar ---
    ws2 = wb.create_sheet("Ruxsat_etilgan_qiymatlar")
    _jadval(ws2, ["maydon", "qiymat", "izoh"], [26, 34, 74])
    import sys
    sys.path.insert(0, str(ILDIZ))
    from bot.models_oquv import KOMPETENSIYA_NOMI
    for k, v in KOMPETENSIYA_NOMI.items():
        ws2.append(["agent_skill_id", k,
                    f"{v} — kanonik model: bot/models_oquv.py"])
    for v, izoh in [
        ("AGENT_PROPOSED", "agent taklif qildi, inson ekspert ko'rmagan"),
        ("SECOND_REVIEW_REQUIRED", "agent ishonchi LOW — ikkinchi ko'rik"),
    ]:
        ws2.append(["review_status", v, izoh])
    for v, izoh in [
        ("APPROVED", "agent taklifi to'g'ri — taxonomy_verified mumkin"),
        ("CHANGED", "ekspert boshqa tugun tanladi — taxonomy_verified mumkin"),
        ("UNCERTAIN", "ekspert hal qila olmadi — taxonomy_verified = false"),
        ("TAXONOMY_GAP", "mos tugun yo'q — TCR ochiladi, verified = false"),
        ("SOURCE_REVIEW_REQUIRED", "avval manba tekshirilsin — verified = "
                                   "false"),
    ]:
        ws2.append(["expert_status", v, izoh])
    ws2.append(["machine_similarity_score", "0.00–1.00",
                "so'z ustma-ustligi. BU CONFIDENCE EMAS va "
                "CORRECTNESS EMAS: 1.00 ballli 5 taklifdan 4 tasi xato "
                "chiqqan. Faqat ekspertga yordamchi."])
    for v, izoh in [
        ("EASY", "pedagogik baho"), ("MEDIUM", "pedagogik baho"),
        ("HARD", "pedagogik baho"),
    ]:
        ws2.append(["difficulty_pedagogical", v, izoh])
    ws2.append(["item_calibration_available", "false",
                "ITEM_CALIBRATION_AVAILABLE = false; spec04 da item "
                "darajasidagi kalibratsiya yo'q"])

    # --- taksonomiya o'zgartirish so'rovlari ---
    ws3 = wb.create_sheet("Taxonomy_Change_Request")
    _jadval(ws3, ["id", "holat", "daraja", "ota_taklif", "taklif_nom",
                  "sabab", "yaratgan", "yaratilgan", "qaror", "izoh"],
            [9, 10, 9, 12, 40, 76, 11, 12, 10, 60])
    tcr = json.loads(QAROR.read_text(
        encoding="utf-8"))["ozgartirish_talablari"]
    for c in tcr:
        ws3.append([c["id"], c["holat"], c["daraja"], c["ota_taklif"],
                    c["taklif_nom"], c["sabab"], c["yaratgan"],
                    c["yaratilgan"], c["qaror"], c["izoh"]])

    versiya_varaq(wb, "BIO_EXPERT_MAPPING_V2_DRAFT", "AGENT_PROPOSED",
                  "Agent taklifi. Inson ekspert tasdiqlamagan, "
                  "shuning uchun kanonik emas.")
    yol = FAN / "Biology_Expert_Mapping_v2.xlsx"
    wb.save(yol)
    return yol


def source_map_v3(rows) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill

    refs = _reflar()
    manba = {m["kod"]: m for m in
             json.loads(MANBALAR.read_text(encoding="utf-8"))}
    wb = Workbook()
    ws = wb.active
    ws.title = "question_source_refs"
    _jadval(ws, ["question_id", "source_book_id", "darslik_nomi", "sinf",
                 "edition_year", "canonical_edition", "page", "pdf_page",
                 "paragraph", "paragraph_nom", "relation_type",
                 "BOUNDARY_PAGE", "source_excerpt", "tekshirish_usuli",
                 "visual_verified", "ocr_based", "moslik_balli",
                 "mos_atamalar", "izoh"],
            [13, 12, 40, 6, 12, 16, 7, 9, 11, 34, 15, 13, 66, 20, 14, 10,
             11, 40, 66])

    sariq = PatternFill("solid", fgColor=SARIQ)
    yashil = PatternFill("solid", fgColor=YASHIL)
    for r in rows:
        for x in refs[r["question_id"]]:
            k = manba.get(x["source_book_id"], {})
            ws.append([
                x["question_id"], x["source_book_id"], k.get("nom"),
                x["sinf"], x["nashr"], x["kanonik"], x["page"],
                x.get("pdf_page"), x["paragraph"], x["paragraph_nom"],
                x["relation_type"], x.get("boundary_page"),
                x.get("source_excerpt"), x["tekshirish"],
                x["vizual_tasdiq"], x["ocr_based"], x.get("ball"),
                ", ".join(x.get("mos_atama") or [])[:120], x["izoh"],
            ])
            if x["vizual_tasdiq"]:
                ws.cell(ws.max_row, 15).fill = yashil
            if x.get("boundary_page"):
                ws.cell(ws.max_row, 12).fill = sariq

    ws2 = wb.create_sheet("Savol_boyicha")
    _jadval(ws2, ["question_id", "ref_soni", "PRIMARY", "SUPPORTING",
                  "BOUNDARY_PAGE", "CITATION_ONLY", "kitoblar",
                  "nashrlar", "source_status", "textbook_source_verified"],
            [13, 10, 10, 13, 15, 15, 24, 14, 26, 22])
    for r in rows:
        c = Counter(x["relation_type"] for x in refs[r["question_id"]])
        ws2.append([r["question_id"], r["ref_count"], c["PRIMARY"],
                    c["SUPPORTING"], c["BOUNDARY_PAGE"],
                    c["CITATION_ONLY"], ", ".join(r["books"]),
                    ", ".join(r["edition"]), r["source_status"],
                    r["textbook_source_verified"]])

    ws3 = wb.create_sheet("Darsliklar")
    _jadval(ws3, ["kod", "nom", "sinf", "yil", "nashriyot", "matn_qatlami",
                  "holat", "sha256"], [10, 46, 6, 7, 30, 14, 20, 66])
    for m in json.loads(MANBALAR.read_text(encoding="utf-8")):
        holat = ("REFERENCE_ONLY" if m["kod"] == "drs08b"
                 else "OCR_DRAFT" if m["kod"] in SKAN else "TEXT_LAYER")
        ws3.append([m["kod"], m.get("nom"), m.get("sinf"), m.get("yil"),
                    m.get("nashriyot"), m.get("matn_qatlami"), holat,
                    m.get("sha256")])

    versiya_varaq(wb, "BIO_SOURCE_MAP_V3", "PARTIALLY_VERIFIED",
                  "8-sinf 3 savoli vizual tasdiqlangan; 6-sinf 7 savoli "
                  "OCR_DRAFT bosqichida.")
    yol = FAN / "Biology_Source_Map_v3.xlsx"
    wb.save(yol)
    return yol


def seed_v2(rows) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Question_Seed_v2"
    _jadval(ws, ["question_id", "question_no", "correct_answer",
                 "agent_subtopic_id", "agent_skill_id",
                 "difficulty_pedagogical", "question_verified",
                 "answer_key_verified", "taxonomy_verified",
                 "source_verified_canonical", "image_dependent",
                 "bank_eligible", "mock_eligible",
                 "diagnostic_pilot_eligible", "diagnostic_eligible",
                 "statistics_status",
                 "bank_bloklovchi_sabab", "mock_bloklovchi_shart",
                 "diagnostic_pilot_bloklovchi_shart",
                 "diagnostic_bloklovchi_shart"],
            [13, 6, 8, 15, 15, 12, 14, 15, 14, 22, 12, 12, 12, 24, 15,
             20, 76, 60, 60, 60])
    qizil = PatternFill("solid", fgColor=QIZIL)
    for r in rows:
        sabab = []
        if not r["answer_key_verified"]:
            sabab.append("answer_key_verified = false")
        if not r["source_verified_canonical"]:
            sabab.append(f"manba holati {r['source_status']}")
        if not r["expert_reviewed"]:
            sabab.append("expert_reviewed = false — inson ko'rigi yo'q")
        if not r["taxonomy_verified"]:
            sabab.append("taxonomy_verified = false")
        if r["image_dependent"] and r.get("image_review_status") != "MATCH":
            sabab.append("rasm ko'rigi hal bo'lmagan")
        if r.get("second_review_required"):
            sabab.append("expert_confidence LOW — ikkinchi ko'rik shart")
        mock_sabab = [k for k, v in r["mock_shartlari"].items() if not v]
        pilot_sabab = [k for k, v in r["diagnostic_pilot_shartlari"].items()
                       if not v]
        diag_sabab = [k for k, v in r["diagnostic_shartlari"].items()
                      if not v]
        ws.append([r["question_id"], r["question_no"],
                   r["correct_answer"], r["agent_subtopic_id"],
                   r["agent_skill_id"], r["difficulty_pedagogical"],
                   r["question_verified"], r["answer_key_verified"],
                   r["taxonomy_verified"], r["source_verified_canonical"],
                   r["image_dependent"], r["bank_eligible"],
                   r["mock_eligible"], r["diagnostic_pilot_eligible"],
                   r["diagnostic_eligible"], r["statistics_status"],
                   "; ".join(sabab), ", ".join(mock_sabab),
                   ", ".join(pilot_sabab), ", ".join(diag_sabab)])
        for ust in (12, 13, 14, 15):
            ws.cell(ws.max_row, ust).fill = qizil

    ws2 = wb.create_sheet("Shartlar")
    _jadval(ws2, ["shart", "ta'rif"], [30, 100])
    for a, b in [
        ("bank_eligible", "question_verified AND answer_key_verified AND "
                          "taxonomy_verified AND textbook_source_verified "
                          "AND NOT image_dependent(tekshirilmagan)"),
        ("mock_eligible", "bank_eligible AND blueprint_mapped AND "
                          "no_duplicate AND difficulty_labelled AND "
                          "question_type_ok AND exam_format_ok AND "
                          "quality_reviewed — BANKDAN MUSTAQIL darvoza"),
        ("diagnostic_pilot_eligible",
         "answer_key_verified AND source_verified_canonical AND "
         "taxonomy_verified AND expert_reviewed AND "
         "diagnostic_skill_target_known AND question_ambiguity_reviewed. "
         "Ruxsat beradi: SANDBOX, PILOT, KALIBRATSIYA NAMUNASI. "
         "Production diagnostikaga EMAS."),
        ("diagnostic_eligible",
         "diagnostic_pilot_eligible AND item_statistics_available AND "
         "discrimination_known AND diagnostic_quality_pass. Empirik "
         "ko'rsatkich pilot javoblaridan chiqadi."),
        ("EMPIRICAL_PILOT_STATISTICS",
         "sample_n, p_value, empirical_difficulty, "
         "item_total_correlation, upper_lower_discrimination, "
         "response_time_median. Bu ko'rsatkichlar HECH QACHON Rasch "
         "yoki rasmiy kalibratsiya deb nomlanmaydi."),
        ("statistics_status",
         "PILOT_NOT_STARTED / STATISTICS_INSUFFICIENT / "
         "STATISTICS_READY. Chegara "
         "diagnostika_sozlama.json dagi diagnostic_min_sample_n da; "
         "u ATAYLAB bo'sh — metodologik qaror kutilmoqda."),
        ("pilot izolyatsiyasi",
         "Pilot savol o'zlashtirish, reyting, sertifikat va adaptiv "
         "yo'lga ta'sir qilmaydi."),
        ("nmt01", "INVENTAR_ONLY — javob kaliti yo'q, bankka kirmaydi"),
    ]:
        ws2.append([a, b])

    versiya_varaq(wb, "BIO_QUESTION_SEED_V2", "GATED",
                  "Barcha darvozalar yopiq: inson ko'rigi yo'q.")
    yol = FAN / "Biology_Question_Seed_v2.xlsx"
    wb.save(yol)
    return yol


def coverage_v3(rows) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill

    taks = _taksonomiya()
    sz = json.loads(SOZLAMA.read_text(encoding="utf-8"))
    qismiylar = [n for n in taks.values() if n["daraja"] == "qismiy"]

    # savol sanog'i: PRIMARY + qo'llab (qo'llab alohida ustunda)
    asosiy = Counter(r["agent_subtopic_id"] for r in rows)
    qollab = Counter(k for r in rows for k in r["agent_qollab_tugunlar"])
    mavzu_daraja = Counter(r["agent_topic_id"] for r in rows)

    wb = Workbook()
    ws = wb.active
    ws.title = "Coverage_v3"
    _jadval(ws, ["subtopic_id", "topic_id", "section_id", "subtopic_nom",
                 "question_primary_count", "question_supporting_count",
                 "theory_count", "textbook_page_count", "image_count",
                 "mock_count", "diagnostic_count", "bank_eligible_count",
                 "holat", "izoh"],
            [15, 11, 10, 54, 20, 22, 12, 19, 11, 11, 16, 19, 14, 56])
    qz = PatternFill("solid", fgColor=QIZIL)
    sr = PatternFill("solid", fgColor=SARIQ)
    ys = PatternFill("solid", fgColor=YASHIL)

    sanoq = Counter()
    for n in qismiylar:
        mav = n["ota"]
        bol = taks[mav]["ota"]
        a, q = asosiy[n["id"]], qollab[n["id"]]
        if a <= sz["qizil_maks"]:
            holat, fill = "QIZIL", qz
        elif a <= sz["sariq_maks"]:
            holat, fill = "SARIQ", sr
        elif a <= sz["och_yashil_maks"]:
            holat, fill = "OCH_YASHIL", ys
        else:
            holat, fill = "YASHIL", ys
        sanoq[holat] += 1
        ws.append([n["id"], mav, bol, n["nom"], a, q, 0, 0, 0, 0, 0, 0,
                   holat,
                   "" if a else "hech bir tasdiqlangan savol biriktirilmagan"])
        ws.cell(ws.max_row, 13).fill = fill

    # B08/B09 — mavzu darajasidagi tugunlar (qismiy mavzusi yo'q)
    ws2 = wb.create_sheet("Topic_level_nodes")
    _jadval(ws2, ["topic_id", "section_id", "topic_nom",
                  "qismiy_mavzu_soni", "topshiriq_turi_count", "izoh"],
            [11, 10, 70, 18, 20, 66])
    turi = Counter(r["agent_topshiriq_turi_id"] for r in rows
                   if r["agent_topshiriq_turi_id"])
    for n in taks.values():
        if n["daraja"] != "mavzu":
            continue
        bolalar = sum(1 for x in qismiylar if x["ota"] == n["id"])
        if bolalar:
            continue
        ws2.append([n["id"], n["ota"], n["nom"], 0, turi[n["id"]],
                    "spec01 da bu mavzuga qismiy mavzular berilmagan — "
                    "sun'iy tugun qo'shilmadi (B08/B09 topshiriq turi)"])

    ws3 = wb.create_sheet("Darajalar")
    _jadval(ws3, ["o'lchov", "son", "izoh"], [42, 10, 80])
    for a, b, c in [
        ("taxonomy_nodes (jami)", len(taks),
         "9 bo'lim + 30 mavzu + 196 qismiy"),
        ("sections", 9, "BIO_MS_TAXONOMY_V1 freeze"),
        ("topics", 30, ""),
        ("subtopics", 196, ""),
        ("topics without subtopics", 6, "B08.M01 va B09.M01–M05"),
        ("coverage rows (Coverage_v3)", len(qismiylar),
         "har qismiy mavzuga bitta qator — 196"),
        ("mapped questions", len(rows), "nmt02, 30 ta"),
        ("distinct subtopics touched (PRIMARY)", len(asosiy), ""),
        ("distinct subtopics touched (+SUPPORTING)",
         len(set(asosiy) | set(qollab)), ""),
        ("distinct topics touched", len(mavzu_daraja), ""),
    ]:
        ws3.append([a, b, c])
    ws3.append([])
    for k, v in sz.items():
        ws3.append([f"sozlama: {k}", v, "qamrov_sozlama.json"])
    ws3.append([])
    for k, v in sanoq.items():
        ws3.append([f"holat: {k}", v, "196 qismiy mavzudan"])

    versiya_varaq(wb, "BIO_COVERAGE_V3", "AGENT_PROPOSED",
                  "Agent taklifi sanalgan. Tasdiqlangan qamrov uchun "
                  "Coverage v4 ga qarang.")
    yol = FAN / "Biology_Coverage_Gap_v3.xlsx"
    wb.save(yol)
    return yol


def main() -> int:
    rows = qatorlar()
    for f in (mapping_v2, source_map_v3, seed_v2, coverage_v3):
        yol = f(rows)
        print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    print()
    print("savol:", len(rows),
          "| bank_eligible:", sum(r["bank_eligible"] for r in rows),
          "| mock_eligible:", sum(r["mock_eligible"] for r in rows))
    print("mashina taklifi mos:",
          sum(r["suggestion_agrees"] for r in rows), "/", len(rows),
          "| mahorat mos:",
          sum(r["suggestion_skill_agrees"] for r in rows), "/", len(rows))
    print("source_status:", dict(Counter(r["source_status"] for r in rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
