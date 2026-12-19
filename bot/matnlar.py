# -*- coding: utf-8 -*-
"""Fanga moslashadigan iliq ohang — bitta joyda.

Nega bu fayl bor. Botda matnlar handler ichida inline yozilgan edi:
«Topilmadi» 66 marta, «🔒 Premium kerak» 5 marta, va hech biri fan bilan
gaplashmasdi — matematikachi ham, tarixchi ham bir xil quruq javob olardi.
Brend qoidasi esa (`brand/BRAND.md` § 4) do'st va ustoz ohangini talab qiladi.

Bu yerda uch narsa turadi:

1. `OHANG` — har fan uchun so'z boyligi (masala/formula/sana), maqtov va
   dalda. Yangi fan qo'shilsa shu jadvalga bitta qator qo'shiladi, handlerlar
   tegilmaydi.
2. `topilmadi()` — xatolik xabari doim «nima bo'ldi + endi nima qilish»
   shaklida chiqsin. Quruq «Topilmadi» foydalanuvchini boshi berk ko'chada
   qoldiradi.
3. `qulf()` — premium taklifi fanning o'z tilida.

Fan `code` bo'yicha topiladi (`subjects.code`): math, physics, history,
english. Noma'lum kod uchun neytral ohang qaytadi — bot hech qachon
KeyError bilan yiqilmasin.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Ohang:
    """Bitta fanning gapirish uslubi."""

    kod: str
    nom: str
    emoji: str
    # «Bitta topshiriq» fanda nima deb ataladi: masala / savol / topshiriq
    birlik: str
    # To'g'ri javobdan keyingi maqtovlar — har safar boshqasi tanlanadi
    maqtov: tuple[str, ...]
    # Noto'g'ri javobdan keyingi dalda: aybla emas, yo'l ko'rsat
    dalda: tuple[str, ...]
    # Premium/kurs taklifida shu fanda nima berilishi
    kurs_foydasi: str
    # Uzoq tanaffusdan keyin qaytarish uchun bitta jumla
    qaytish: str

    def maqta(self) -> str:
        return random.choice(self.maqtov)

    def dalda_ber(self) -> str:
        return random.choice(self.dalda)


NEYTRAL = Ohang(
    kod="",
    nom="Bilim",
    emoji="📚",
    birlik="savol",
    maqtov=("Zo'r! 🔥", "Aniq topdingiz! 🎯", "Barakalla! 👏", "Ajoyib! ✨"),
    dalda=(
        "Hechqisi yo'q — birga qaraymiz 💪",
        "Bu ham tajriba, yechimni ko'ramiz 👀",
        "Mayli, keyingisida albatta 📚",
    ),
    kurs_foydasi="video darslar, to'liq yechim va cheksiz mashq",
    qaytish="Qaytganingizdan xursandmiz — kaltalashtirmay davom etamiz.",
)

OHANG: dict[str, Ohang] = {
    "math": Ohang(
        kod="math",
        nom="Matematika",
        emoji="🧮",
        birlik="masala",
        maqtov=(
            "Yo'lni to'g'ri tanladingiz! 🎯",
            "Masala yechildi — aniq hisob! 🔥",
            "Mana bu matematik fikrlash 👏",
            "Qadamma-qadam to'g'ri bordingiz ✨",
        ),
        dalda=(
            "Hisobda bitta qadam chalkashdi — yechimni birga ko'ramiz 💪",
            "Bunday masalada shoshilmaslik kerak, yo'lini ko'rsataman 👀",
            "Formulani eslatib qo'yaman, keyingisida osonroq bo'ladi 📐",
        ),
        kurs_foydasi="har masalaning qadamma-qadam yechimi va video tahlili",
        qaytish="Matematika kunda 20 daqiqadan ham qo'ldan ketmaydi — davom etamiz.",
    ),
    "physics": Ohang(
        kod="physics",
        nom="Fizika",
        emoji="⚛️",
        birlik="masala",
        maqtov=(
            "Formulani to'g'ri qo'lladingiz! ⚛️",
            "Birliklar joyida — aniq javob! 🔥",
            "Hodisani to'g'ri tushundingiz 👏",
            "Fizik ma'noni ushladingiz ✨",
        ),
        dalda=(
            "Formulaga qaytamiz — qaysi kattalik izlanayotganini birga aniqlaymiz 💪",
            "Bunda ko'pincha birlik chalkashadi, yechimni ko'ring 👀",
            "Hodisani rasm bilan tasavvur qiling, keyin formula o'zi chiqadi ⚛️",
        ),
        kurs_foydasi="har mavzuning formulalar xaritasi va tajriba videolari",
        qaytish="Fizikada uzilish sezilmaydi — bitta mavzudan qaytib kiramiz.",
    ),
    "history": Ohang(
        kod="history",
        nom="Tarix",
        emoji="📜",
        birlik="savol",
        maqtov=(
            "Sanani aniq esladingiz! 📜",
            "Voqealar ketma-ketligi to'g'ri! 🔥",
            "Tarixni mahkam ushlab turibsiz 👏",
            "Ajoyib xotira ✨",
        ),
        dalda=(
            "Sanalar chalkashishi tabiiy — birga tartibga solamiz 💪",
            "Voqeani sababi bilan eslasangiz mahkam yodda qoladi 👀",
            "Bu davrni bir marta ko'rib chiqamiz, keyingisida esingizda bo'ladi 📜",
        ),
        kurs_foydasi="davrlar bo'yicha vaqt chizig'i va qisqa video takrorlar",
        qaytish="Tarixda takror — asosiy qurol. Qayerda to'xtagan bo'lsak, o'shandan.",
    ),
    "geography": Ohang(
        kod="geography",
        nom="Geografiya",
        emoji="🌍",
        birlik="savol",
        maqtov=(
            "Xaritada aniq topdingiz! 🌍",
            "Masshtab va yo'nalish joyida — zo'r! 🔥",
            "Joyni ko'z oldingizga keltirdingiz 👏",
            "Geografik fikrlash sezilyapti ✨",
        ),
        dalda=(
            "Xaritaga bir qarab olamiz — joy o'zi esga tushadi 💪",
            "Bu yerda ko'pincha azimut yoki vaqt mintaqasi chalkashadi, izohni ko'ring 👀",
            "Hududni qo'shnilari bilan eslasangiz, mahkam qoladi 🗺",
        ),
        kurs_foydasi="xaritali mashqlar, masshtab va vaqt hisoblari bo'yicha video tahlillar",
        qaytish="Geografiyada xarita esdan chiqmaydi — bitta mavzudan qaytamiz.",
    ),
    "biology": Ohang(
        kod="biology",
        nom="Biologiya",
        emoji="🧬",
        birlik="savol",
        maqtov=(
            "Jarayonni to'g'ri tushundingiz! 🧬",
            "Atamani aniq topdingiz — zo'r! 🔥",
            "Tirik tabiat qonuniyatini ushladingiz 👏",
            "Ajoyib! ✨",
        ),
        dalda=(
            "Jarayonni bosqichma-bosqich ko'rib chiqamiz 💪",
            "O'xshash atamalar chalkashtiradi — izohni o'qing 👀",
            "Rasm yoki sxema bilan eslasangiz osonroq bo'ladi 🔬",
        ),
        kurs_foydasi="mavzular bo'yicha sxemalar va Milliy sertifikat savollari tahlili",
        qaytish="Biologiyada bilim zanjir kabi — uzilgan joydan davom etamiz.",
    ),
    "english": Ohang(
        kod="english",
        nom="Ingliz tili",
        emoji="🇬🇧",
        birlik="topshiriq",
        maqtov=(
            "Grammatikani to'g'ri ishlatdingiz! 🇬🇧",
            "Aniq tanlov — zo'r! 🔥",
            "So'z boyligingiz sezilyapti 👏",
            "Ajoyib! ✨",
        ),
        dalda=(
            "Qoidani birga eslaymiz — keyingisida o'zi chiqadi 💪",
            "Bu yerda ko'p xato qilinadi, izohni ko'ring 👀",
            "So'zni jumla ichida eslab qolish osonroq 📖",
        ),
        kurs_foydasi="CEFR bo'yicha bosqichma-bosqich darslar va speaking mashqi",
        qaytish="Til kunda ozdan mashq bilan qoladi — davom etamiz.",
    ),
}


def ohang(fan) -> Ohang:
    """Fan obyekti, kodi yoki `None` dan ohang oladi.

    Handlerlarda fan ba'zan `Subject`, ba'zan `str`, ba'zan umuman yo'q —
    shu uchta holni ham shu yerda yutamiz, chaqiruv joyi toza qolsin.
    """
    if fan is None:
        return NEYTRAL
    kod = fan if isinstance(fan, str) else getattr(fan, "code", "") or ""
    return OHANG.get(kod, NEYTRAL)


# ─────────────────────── xatolik xabarlari ───────────────────────
#
# Qoida: har xatolik uch qismdan iborat — nima bo'ldi, nega bo'ldi (agar
# ma'lum bo'lsa), endi nima qilish. Uchinchisi eng muhimi: usiz odam
# botni buzuq deb o'ylaydi.

def topilmadi(nima: str, keyingi: str = "") -> str:
    """«X topilmadi» o'rniga yo'l ko'rsatadigan xabar.

    `nima` — nima topilmagani ("Mavzu", "Savol"), kichik harf bilan
    davom etadigan qilib yoziladi.
    """
    keyingi = keyingi or ("Bosh menyudan qaytadan tanlang. "
                          "Takrorlansa — adminga yozing, tez tuzatamiz.")
    return f"🔎 {nima} topilmadi.\n{keyingi}"


def eskirdi(nima: str = "Bu tugma") -> str:
    """Eski xabardagi tugma bosilganda."""
    return (f"⏳ {nima} eskirgan.\n"
            "Yangi xabarni oching yoki bosh menyudan qayta boshlang.")


def xatolik(qadam: str = "") -> str:
    """Kutilmagan texnik nosozlik. Texnik matn foydalanuvchiga ko'rsatilmaydi."""
    qayer = f" ({qadam})" if qadam else ""
    return (f"😔 Kechirasiz, biz tomonda nosozlik bo'ldi{qayer}.\n"
            "Bir daqiqadan keyin qayta urinib ko'ring — muammo qolsa, "
            "adminga yozing, tez hal qilamiz.")


def bekor() -> str:
    return "Bekor qilindi. Bosh menyudan istagan bo'limni tanlashingiz mumkin 🙂"


# ─────────────────────── qulflangan bo'limlar ───────────────────────

def qulf(nima: str, fan=None) -> str:
    """Kurs a'zolari uchun ochiq bo'lim — fanning o'z tilida iliq taklif."""
    o = ohang(fan)
    kimda = f"<b>{o.nom}</b> kursida" if o is not NEYTRAL else "Kursda"
    return (
        f"🔒 <b>{nima} — kurs a'zolari uchun</b>\n\n"
        f"{o.emoji} {kimda}: {o.kurs_foydasi}."
    )


def limit_tugadi(fan=None, ertaga: str = "") -> str:
    """Kunlik bepul limit tugaganda — dashnom emas, maqtov bilan."""
    o = ohang(fan)
    qoshimcha = ertaga or "Ertaga yana ochiladi."
    return (
        f"🎯 <b>Bugungi bepul {o.birlik}lar tugadi</b>\n\n"
        f"Bugun yaxshi ishladingiz — bu oson emas. {qoshimcha}\n\n"
        f"To'xtamasdan davom etmoqchi bo'lsangiz — 💎 <b>Bot Premium</b>: testlar cheksiz, "
        f"har xatoga izoh. Birinchi oy {__import__('bot.services.narxlar', fromlist=['som']).som('bot_premium_birinchi_oy')} so'm — /botpremium"
    )
