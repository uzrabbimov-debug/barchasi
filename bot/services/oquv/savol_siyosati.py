"""Savol o'quvchiga chiqadimi — YAGONA qaror joyi.

Ilgari har bir tanlov yo'li o'z shartini yozardi va ular bir-biriga mos
emas edi:

* `savol_tanlash` faqat o'zining asosiy so'rovida AI savolini kesardi,
  adaptiv/takrorlash/mock yo'llari esa kesmasdi — ya'ni bitta o'quvchi
  bir ekranda ko'rmaydigan savolni ikkinchi ekranda ko'rardi;
* mutaxassis «xato» yoki «tuzatish kerak» deb belgilagan savol
  (`tests.review_status`) hech qayerda filtrlanmasdi — rad etilgan
  savol o'quvchiga chiqaverardi;
* `savol_tanlash._ball` sifat bonusini `review_status == "ok"` bilan
  tekshirardi, holbuki panel «tasdiq» yozadi — bonus hech qachon
  ishlamasdi (o'lik shart).

Shu sababli shart shu modulda bitta marta yoziladi va hamma yo'l shu
yerdan chaqiradi. Savol MATNI hech qachon o'zgartirilmaydi — bu modul
faqat «chiqadimi/chiqmaydimi» degan savolga javob beradi.
"""
from __future__ import annotations

from sqlalchemy import or_

from bot.database import Test
from bot.models_sotuv import TASDIQ, TUZATISH, XATO

#: Mutaxassis rad etgan holatlar — bu savollar o'quvchiga CHIQMAYDI.
RAD_HOLATLAR = (TUZATISH, XATO)

#: Tasdiqlangan savolga beriladigan tanlov balli ustamasi.
TASDIQ_BONUSI = 8.0


def sql_sharti(*, ai_ruxsat: bool = False) -> list:
    """Savol so'roviga qo'shiladigan shartlar ro'yxati.

    `select(Test).where(*savol_siyosati.sql_sharti())` ko'rinishida
    ishlatiladi. `is_published` shartini chaqiruvchi o'zi qo'shadi —
    ba'zi ekranlar (mutaxassis paneli) nashr etilmaganini ham ko'radi.

    `ai_ruxsat=True` — faqat AI savoli ataylab kerak bo'lgan admin
    ekranlari uchun.
    """
    shart = [or_(Test.review_status.is_(None),
                 Test.review_status.not_in(RAD_HOLATLAR))]
    if not ai_ruxsat:
        shart.append(or_(Test.is_ai_generated.is_(None),
                         Test.is_ai_generated.is_(False)))
    return shart


def yaroqlimi(test, *, ai_ruxsat: bool = False) -> bool:
    """Tayyor obyekt uchun xuddi shu qaror (so'rovdan keyingi tekshiruv).

    Xato daftari, katta takror, mock kabi «id bo'yicha bitta savolni
    olib keldim» yo'llarida ishlatiladi.
    """
    if test is None:
        return False
    if (getattr(test, "review_status", None) or "") in RAD_HOLATLAR:
        return False
    if not ai_ruxsat and getattr(test, "is_ai_generated", False):
        return False
    return True


def sifat_bonusi(test) -> float:
    """Mutaxassis tasdiqlagan savol tanlovda biroz ustun turadi."""
    return TASDIQ_BONUSI if getattr(test, "review_status", None) == TASDIQ else 0.0
