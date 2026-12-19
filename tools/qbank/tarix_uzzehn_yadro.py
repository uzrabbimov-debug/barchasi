# -*- coding: utf-8 -*-
"""UZZEHN tarix quvuri yadrosi: manba skeleti va bitta savolning manba tekshiruvi.

Pilot (`tarix_uzzehn_pilot.py`) va batch'lar shu yerdagi AYNAN bir qoidadan
foydalanadi — savol yozuvchi (agent yoki odam) ham `tarix_uzzehn_item_check.py`
orqali shu tekshiruvni o'zi yurgizadi.

MANBA SKELETI. Qo'llanma PDF matnida «ϐ» ligaturasi (f), satr oxiridagi
«sha‑\\nharga» bo'linishi va besh xil apostrof bor. Solishtirish «skelet» bilan:
faqat harf va raqamlar, kichik harfda. Parcha skeleti bet skeletining ICHIDA
bo'lishi shart — taxminiy o'xshashlik emas.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
TALABAGA_TAQIQ = re.compile(r"darslik|qo.llanma|\d+\s*[-‑]\s*bet|manba", re.I)
SAVOL_TURLARI = {
    "DEFINITION_TO_TERM", "TERM_TO_DEFINITION", "PERSON_TO_ACTION", "DATE_EVENT", "EVENT_DATE", "CAUSE_EFFECT",
    "SEQUENCE", "COMPARE", "SOURCE_INTERPRETATION", "MAP_LOCATION", "IMAGE_IDENTIFICATION", "FACT_RECALL",
    "PLACE_EVENT", "TIMELINE_GAP",
    # pilot (14.09.2026) turlari
    "NUMBER", "EVENT_TO_DATE", "MAP", "CHRONOLOGY",
}
RASM_TALAB_TURLARI = {"IMAGE_IDENTIFICATION", "MAP_LOCATION", "TIMELINE_GAP", "MAP"}


def skelet(s: str) -> str:
    # «ϐ»/«ϔ» NFKC dan OLDIN almashtiriladi: NFKC «ϐ» ni yunoncha «β» ga
    # aylantiradi va keyingi replace uni ko'rmay qoladi (8 ta soxta
    # SOURCE_CONFLICT shu sababli chiqqan edi).
    s = (s or "").replace("ϐ", "f").replace("ϔ", "f")
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def bet_matnlari(pdf: str, a: int, b: int) -> dict[int, str]:
    import fitz                                                 # noqa: PLC0415
    d = fitz.open(str(ILDIZ / pdf))
    return {p: d[p - 1].get_text() for p in range(a, b + 1)}


def bet_rasmlari(pdf: str, bet: int) -> list[dict]:
    """`visual.img` indeksi shu ro'yxat bo'yicha (eni > 60 pt rastrlar, PDF tartibida)."""
    import fitz                                                 # noqa: PLC0415
    d = fitz.open(str(ILDIZ / pdf))
    return [i for i in d[bet - 1].get_image_info(xrefs=True) if fitz.Rect(i["bbox"]).width > 60]


def tekshir_item(it: dict, bet_sk: dict[int, str], hammasi: str) -> tuple[list[str], list[int]]:
    """Bitta savol. Qaytaradi: (xato kodlari, parcha topilgan betlar)."""
    xato = []
    ex = skelet(it["excerpt"])
    topildi = [p for p, s in bet_sk.items() if ex and ex in s]
    if not topildi:
        xato.append("EXCERPT_NOT_IN_SOURCE")
    elif it["page"] not in topildi:
        xato.append(f"EXCERPT_PAGE_MISMATCH:{it['page']}->{topildi}")
    for a in it.get("anchors") or [it["correct"]]:
        if skelet(a) not in hammasi:
            xato.append(f"ANSWER_ANCHOR_MISSING:{a[:40]}")
    d_anc = it.get("d_anchors") or [[d] for d in it["distractors"]]
    if len(d_anc) != len(it["distractors"]):
        xato.append("D_ANCHORS_COUNT")
    for anc in d_anc:
        for a in anc:
            if skelet(a) not in hammasi:
                xato.append(f"DISTRACTOR_ANCHOR_MISSING:{a[:40]}")
    for son in re.findall(r"\d+(?:,\d+)?", it["expl"]):
        if skelet(son) not in hammasi:
            xato.append(f"EXPLANATION_NUMBER_NOT_IN_SOURCE:{son}")
    variantlar = [it["correct"], *it["distractors"]]
    if len(variantlar) != 4 or len({skelet(v) for v in variantlar}) != 4:
        xato.append("OPTIONS_NOT_UNIQUE")
    # «mil. avv.», «I. Karimov», «lot.» — gap oxiri emas.
    tozalangan = re.sub(r"\b(mil|avv|lot|[A-Z])\.", "", it["expl"].strip())
    jumla = len(re.findall(r"[.!?](\s|$)", tozalangan))
    if not 1 <= jumla <= 3:
        xato.append(f"EXPLANATION_SENTENCES:{jumla}")
    matnlar = {"stem": it["stem"], "correct": it["correct"], "expl": it["expl"],
               **{f"d{i}": d for i, d in enumerate(it["distractors"])}}
    for maydon, matn in matnlar.items():
        if TALABAGA_TAQIQ.search(matn):
            xato.append(f"SOURCE_NAME_STUDENT_FACING:{maydon}")
    if it.get("t") not in SAVOL_TURLARI:
        xato.append(f"UNKNOWN_QUESTION_TYPE:{it.get('t')}")
    if it.get("t") in RASM_TALAB_TURLARI and not it.get("visual"):
        xato.append("VISUAL_REQUIRED_TYPE_WITHOUT_VISUAL")
    if re.search(r"\b(rasm|xarita|sxema)(da|dagi|ga)\b", it["stem"], re.I) and not it.get("visual"):
        xato.append("STEM_MENTIONS_IMAGE_WITHOUT_VISUAL")
    if "belgi" in (it.get("visual") or {}):
        xato.append("INPAINT_FORBIDDEN")
    return xato, topildi
