# -*- coding: utf-8 -*-
"""Xato NEGA bo'ldi va endi nima qilinadi.

«Noto'g'ri» degan bitta bit o'quvchiga hech narsa o'rgatmaydi:
terminni chalkashtirgan bilan hisobda adashgan bir xil muomala
ko'rardi va ikkalasiga ham xuddi o'sha video qayta berilardi.

Tasnif QOIDAGA asoslangan (rule-based) — bu ataylab. AI tasnifi
faqat yordamchi bo'lib `AttemptError.ai_taklif` da alohida yoziladi
va o'quvchi nima ko'rishini O'ZGARTIRMAYDI. Sabab: AI xato toifasini
noto'g'ri aytsa, o'quvchi butunlay boshqa mavzuga yuboriladi va buni
hech kim sezmaydi.

Qoidalar tartibi muhim — birinchi mos kelgani yutadi.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from bot.models_oquv import (ANIQLANMAGAN, BILIM_BOSHLIGI, ETIBORSIZLIK,
                             GENETIK_MASALA, GENETIKA_USUL_XATO, GRAFIK_TAHLIL,
                             HISOB_XATO, HISOBLASH, JADVAL_TAHLIL, KETMA_KETLIK,
                             KETMA_KETLIK_XATO, KLASSIFIKATSIYA,
                             KLASSIFIKATSIYA_XATO, RASM_TAHLIL, RASM_XATO,
                             SABAB_OQIBAT, SABAB_OQIBAT_XATO, TERMIN,
                             TERMIN_ARALASHUVI, TUZILISH, TUZILISH_FUNKSIYA,
                             TUZILISH_FUNKSIYA_XATO, VAQT_XATO, XATO_NOMI)

# Savolni o'qishga ham yetmaydigan vaqt — javob tasodifiy tanlangan.
TEZ_JAVOB_SONIYA = 6
# Bu vaqtdan uzun javob — o'quvchi ulgurmadi (mock/vaqtli rejimda).
UZOQ_JAVOB_SONIYA = 180

# Kompetensiya → shu turdagi savoldagi xatoning tabiiy toifasi
KOMPETENSIYA_XATOSI = {
    TERMIN: TERMIN_ARALASHUVI,
    TUZILISH: TUZILISH_FUNKSIYA_XATO,
    TUZILISH_FUNKSIYA: TUZILISH_FUNKSIYA_XATO,
    KETMA_KETLIK: KETMA_KETLIK_XATO,
    SABAB_OQIBAT: SABAB_OQIBAT_XATO,
    KLASSIFIKATSIYA: KLASSIFIKATSIYA_XATO,
    RASM_TAHLIL: RASM_XATO,
    JADVAL_TAHLIL: RASM_XATO,
    GRAFIK_TAHLIL: RASM_XATO,
    HISOBLASH: HISOB_XATO,
    GENETIK_MASALA: GENETIKA_USUL_XATO,
}

# Xato toifasi → keyingi harakat
INTERVENTION = {
    BILIM_BOSHLIGI: "nazariya",
    TERMIN_ARALASHUVI: "kartochka",
    TUZILISH_FUNKSIYA_XATO: "rasm_dars",
    KETMA_KETLIK_XATO: "jarayon_sxema",
    SABAB_OQIBAT_XATO: "nazariya",
    KLASSIFIKATSIYA_XATO: "jadval",
    RASM_XATO: "rasm_dars",
    HISOB_XATO: "formula",
    GENETIKA_USUL_XATO: "genetika_qadam",
    ETIBORSIZLIK: "oxshash_savol",
    VAQT_XATO: "vaqtli_mashq",
    ANIQLANMAGAN: "nazariya",
}

INTERVENTION_NOMI = {
    "nazariya": "📖 Nazariyani qayta ko'rish",
    "kartochka": "🃏 Terminlar kartochkasi",
    "rasm_dars": "🖼 Rasmli mini dars",
    "jarayon_sxema": "🔄 Jarayon sxemasi",
    "jadval": "📊 Taqqoslash jadvali",
    "formula": "🧮 Formula + ishlangan misol",
    "genetika_qadam": "🧬 Bosqichma-bosqich genetika misoli",
    "oxshash_savol": "🎯 O'xshash savol",
    "vaqtli_mashq": "⏱ Vaqtli mashq",
}


@dataclass(frozen=True)
class Tasnif:
    category: str
    intervention: str

    @property
    def nomi(self) -> str:
        return XATO_NOMI.get(self.category, self.category)

    @property
    def harakat_nomi(self) -> str:
        return INTERVENTION_NOMI.get(self.intervention, self.intervention)


def tasnifla(
    *,
    competency: Optional[str] = None,
    time_seconds: Optional[int] = None,
    solution_used: bool = False,
    mastery_score: Optional[float] = None,
    bilmayman: bool = False,
    vaqtli_rejim: bool = False,
) -> Tasnif:
    """Xatoni toifaga ajratadi.

    `bilmayman` — o'quvchi «🤷 Bilmayman» tugmasini bosgan. Bu
    tasodifiy javobdan ANIQROQ signal: u bilim bo'shlig'i, ya'ni
    e'tiborsizlik emas.
    """
    # 1. Ochiq tan olingan bilmaslik — eng ishonchli signal
    if bilmayman:
        return _tasnif(BILIM_BOSHLIGI)

    # 2. Vaqt. Faqat vaqtli rejimda (mock, timed practice): oddiy
    #    darsda uzoq o'ylash xato emas, aksincha.
    if vaqtli_rejim and time_seconds and time_seconds >= UZOQ_JAVOB_SONIYA:
        return _tasnif(VAQT_XATO)

    # 3. Juda tez javob + mahorat allaqachon yaxshi → e'tiborsizlik.
    #    Mahorat past bo'lsa tez javob e'tiborsizlik emas, bilmaslik.
    if (
        time_seconds is not None
        and time_seconds <= TEZ_JAVOB_SONIYA
        and not solution_used
        and (mastery_score or 0.0) >= 70.0
    ):
        return _tasnif(ETIBORSIZLIK)

    # 4. Savol turiga xos toifa
    if competency and competency in KOMPETENSIYA_XATOSI:
        return _tasnif(KOMPETENSIYA_XATOSI[competency])

    # 5. Mahorat juda past — asosiy tushuncha yo'q
    if mastery_score is not None and mastery_score < 40.0:
        return _tasnif(BILIM_BOSHLIGI)

    return _tasnif(ANIQLANMAGAN)


def _tasnif(category: str) -> Tasnif:
    return Tasnif(category=category, intervention=INTERVENTION.get(category, "nazariya"))


async def yoz(
    session,
    *,
    attempt_id: int,
    user_id: int,
    subject_id: int,
    skill_id: Optional[int],
    tasnif: Tasnif,
    ai_taklif: Optional[str] = None,
    izoh: Optional[str] = None,
):
    """Tasnifni bazaga yozadi (tahlil va intervention uchun)."""
    from bot.models_oquv import AttemptError

    row = AttemptError(
        attempt_id=attempt_id, user_id=user_id, subject_id=subject_id,
        skill_id=skill_id, category=tasnif.category,
        intervention=tasnif.intervention, ai_taklif=ai_taklif, izoh=izoh,
    )
    session.add(row)
    await session.flush()
    return row
