# -*- coding: utf-8 -*-
"""Savol yechimi — avval bazadan, bo'lmasa AI dan (va bazaga saqlanadi).

Nega kesh muhim. Yechim so'ralganda har safar AI ga murojaat qilish uch
narsani buzadi: pul ketadi, javob kutish sekin, va bir xil savolga har
gal boshqacha yechim chiqadi. Shuning uchun yechim BIR MARTA yoziladi va
`tests.explanation` ga saqlanadi — keyingi safar shu o'quvchi ham,
boshqasi ham tayyor matnni oladi.

Bazada holat: 30 699 / 30 715 savolda tushuntirish bor, shundan ~2 158
tasi juda qisqa (shablon). Ya'ni AI amalda faqat shu qisqa qolganlarga
chaqiriladi.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from bot.database import Test

log = logging.getLogger(__name__)

# Shundan qisqa tushuntirish «yechim» hisoblanmaydi — «Javob: B» kabi
# shablon matnlar shu chegaradan o'tmaydi.
MIN_UZUNLIK = 40

# Shablon matnlar: bazada shunday yozuvlar bor, ular yechim emas
SHABLONLAR = ("keyinroq", "tushuntirish yo'q", "izoh yo'q")

# Import paytida ba'zi savollarda yechimning faqat OXIRGI jumlasi
# saqlanib qolgan: «Tekshirish: …», «Boshqacha aytganda …». O'quvchi
# uchun bu yechim emas — u o'rtasidan boshlanadi va asosiy hisob
# ko'rinmaydi. Shunday matn to'liq yechim bilan almashtiriladi.
BOLAK_BOSHLARI = (
    "tekshirish:", "tekshiramiz:", "boshqacha aytganda", "demak,",
    "shuning uchun", "shunday qilib", "javob:", "natija:",
)
# Bo'lak deb qarash uchun yuqori chegara: uzun matn o'zi to'liq yechim
BOLAK_MAKS = 200


@dataclass
class Yechim:
    matn: str
    manba: str          # "baza" | "ai" | "yoq"

    @property
    def bormi(self) -> bool:
        return bool(self.matn.strip())


def _bolakmi(matn: str) -> bool:
    """Yechimning o'rtasidan boshlanadigan bo'lakmi.

    «Tekshirish: |Δr| ≤ s sharti bajarildi» — bu yechimning oxirgi
    jumlasi: savolda so'ralgan asosiy hisob unda yo'q.
    """
    past = matn.lower().lstrip()
    if len(matn) > BOLAK_MAKS:
        return False
    return any(past.startswith(b) for b in BOLAK_BOSHLARI)


def _yaroqli(matn: str | None) -> bool:
    """Bazadagi tushuntirish yechim sifatida yetarlimi."""
    m = (matn or "").strip()
    if len(m) < MIN_UZUNLIK:
        return False
    past = m.lower()
    if any(sh in past for sh in SHABLONLAR):
        return False
    return not _bolakmi(m)


async def yechim_ol(session, test: Test) -> Yechim:
    """Savolning yechimi. Bazada yaroqlisi bo'lsa — o'sha, aks holda AI.

    AI yozgan yechim darhol bazaga saqlanadi: ikkinchi marta so'ralganda
    model qayta chaqirilmaydi.
    """
    if _yaroqli(test.explanation):
        return Yechim(test.explanation.strip(), "baza")

    from bot.services import ai as ai_service

    if not ai_service.is_available():
        # AI yo'q bo'lsa ham bor narsani beramiz — bo'shdan ko'ra yaxshi
        return Yechim((test.explanation or "").strip(), "baza"
                      if (test.explanation or "").strip() else "yoq")

    variantlar = ""
    try:
        variantlar = "\n".join(
            f"{o['id']}) {o['text']}" for o in (test.options or []))
    except Exception:
        pass

    sorov = (
        "Quyidagi test savolining yechimini yoz.\n\n"
        f"Savol: {test.question_text}\n{variantlar}\n"
        f"To'g'ri javob: {test.correct_option_id}\n\n"
        "Talablar:\n"
        "1. Qadam-baqadam, lekin qisqa — 80 so'zdan oshmasin.\n"
        "2. Formulani yoz va sonlarni qo'yib ko'rsat.\n"
        "3. «To'g'ri javob B» deb takrorlash shart emas — YECHIM kerak.\n"
        "4. O'zbek tilida, sodda."
    )

    matn = ""
    try:
        javob = await ai_service.chat_tutor(sorov)
        if javob:
            matn = (javob.get("text") if isinstance(javob, dict)
                    else str(javob)).strip()
    except Exception as e:
        log.warning("Yechim olinmadi (test %s): %s", test.id, e)

    if not matn:
        return Yechim((test.explanation or "").strip(), "yoq")

    # Keshga yozamiz — keyingi safar AI chaqirilmaydi
    test.explanation = matn
    await session.commit()
    log.info("Yechim bazaga saqlandi: test %s", test.id)
    return Yechim(matn, "ai")
