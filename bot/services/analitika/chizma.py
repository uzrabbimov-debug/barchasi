# -*- coding: utf-8 -*-
"""Tahlil chizmalari — raqam o'rniga ko'z bilan solishtiriladigan ustun.

Nega kerak. Tahlil ekranlari raqam qatori bo'lib chiqardi:

    ➗ Matematika — 75.0%   javob 4 · 👥 2
    🏛 Tarix — 25.0%        javob 4 · 👥 2

Raqam bor, lekin qaysi fan oqsayotgani bir qarashda ko'rinmaydi.
Chizmada ustun uzunligi farqni o'zi aytadi.

Pillow bilan chiziladi — matplotlib EMAS. Sabab: Pillow allaqachon
`requirements.txt` da va test kartochkasi shu bilan chizilyapti, ya'ni
shrift topish yo'li serverda sinalgan. matplotlib qo'shilsa ~50 MB va
yana bitta shrift muammosi bo'lardi.

SHRIFT YO'Q BO'LSA — `None` qaytadi, chizma umuman yuborilmaydi va
ekran eski matn ko'rinishida qoladi. Bo'sh kulrang rasm yuborilmaydi:
`latex_render.shrift_bormi()` izohidagi tuzoq aynan shu.

Fan chalkashligi: bu modul FAN ARALASHTIRMAYDI. Har chaqiruvda bitta
fanning ma'lumoti keladi yoki fanlar KESIMI keladi (har fan alohida
ustun) — aralash o'rtacha foiz hech qachon hisoblanmaydi.
"""
from __future__ import annotations

import io
import logging
import re
from dataclasses import dataclass
from typing import Optional, Sequence

log = logging.getLogger(__name__)

# ── o'lchamlar ────────────────────────────────────────────────────
KENGLIK = 1000
CHET = 40
SARLAVHA_O = 46          # sarlavha shrifti
IZOH_O = 24
YOZUV_O = 28
USTUN_BALAND = 30        # ustun yo'g'onligi
NOM_BALAND = 36          # nom qatori (ustun USTIDA turadi)
USTUN_ORALIQ = 26

# ── ranglar (RGB) ─────────────────────────────────────────────────
FON = (255, 255, 255)
SARLAVHA_RANG = (17, 24, 39)
IZOH_RANG = (107, 114, 128)
CHIZIQ = (229, 231, 235)
BO_SH = (243, 244, 246)          # ustun izi
YAXSHI = (22, 163, 74)           # ≥70%
O_RTA = (217, 119, 6)            # 40–69%
YOMON = (220, 38, 38)            # <40%
NEYTRAL = (37, 99, 235)          # foiz emas, son


@dataclass
class Qator:
    """Bitta ustun: nomi, uzunligi va o'ngdagi yozuvi."""
    nom: str
    qiymat: float              # 0..100 (foiz) yoki xohlagan son
    yozuv: str = ""            # o'ngda ko'rinadigan matn; bo'sh bo'lsa avtomatik
    foizmi: bool = True        # rangni foiz shkalasi bo'yicha tanlash


def _rang(q: Qator) -> tuple:
    if not q.foizmi:
        return NEYTRAL
    if q.qiymat >= 70:
        return YAXSHI
    if q.qiymat >= 40:
        return O_RTA
    return YOMON


_EMOJI = re.compile(
    "[🀀-🫿←-⇿⌀-➿️⬀-⯿]")


def _tozala(matn: str) -> str:
    """Emojini olib tashlaydi.

    Arial ham, DejaVuSans ham emoji glifini bilmaydi — Pillow ularning
    o'rniga bo'sh kvadrat («tofu») chizadi va sarlavha buzilib ko'rinadi.
    Ekran MATNIDA emoji qoladi, faqat rasmda olinadi.
    """
    return _EMOJI.sub("", matn).replace("  ", " ").strip()


def _qisqart(matn: str, chizgich, shrift, eng_kop: int) -> str:
    """Nom ustunga sig'masa oxirini «…» qiladi."""
    if chizgich.textlength(matn, font=shrift) <= eng_kop:
        return matn
    while matn and chizgich.textlength(matn + "…", font=shrift) > eng_kop:
        matn = matn[:-1]
    return matn + "…"


def ustun(sarlavha: str, qatorlar: Sequence[Qator],
          izoh: str = "") -> Optional[bytes]:
    """Gorizontal ustunli chizma → PNG baytlari.

    `None` qaytadi: shrift yo'q, Pillow yo'q yoki chiziladigan qator
    yo'q. Chaqiruvchi shunda eski matn ekranini ko'rsatadi.
    """
    if not qatorlar:
        return None
    try:
        from PIL import Image, ImageDraw
    except Exception:
        log.warning("Pillow yo'q — chizma o'tkazib yuborildi")
        return None

    from bot.services.kontent.latex_render import _load_font, shrift_bormi

    if not shrift_bormi():
        # Bo'sh kulrang rasm yuborgandan ko'ra chizmasiz qolgan yaxshi.
        log.warning("Shrift yo'q — chizma o'rniga matn ekrani qoladi")
        return None

    sh_sarlavha = _load_font(True, SARLAVHA_O)
    sh_yozuv = _load_font(False, YOZUV_O)
    sh_nom = _load_font(True, YOZUV_O)
    sh_izoh = _load_font(False, IZOH_O)

    QATOR_BALAND = NOM_BALAND + USTUN_BALAND + USTUN_ORALIQ
    tepa = CHET + SARLAVHA_O + (IZOH_O + 14 if izoh else 0) + 24
    balandlik = tepa + len(qatorlar) * QATOR_BALAND + CHET

    rasm = Image.new("RGB", (KENGLIK, balandlik), FON)
    ch = ImageDraw.Draw(rasm)

    ch.text((CHET, CHET), _tozala(sarlavha), font=sh_sarlavha, fill=SARLAVHA_RANG)
    y = CHET + SARLAVHA_O + 12
    if izoh:
        ch.text((CHET, y), _tozala(izoh), font=sh_izoh, fill=IZOH_RANG)
        y += IZOH_O + 14
    ch.line([(CHET, y + 6), (KENGLIK - CHET, y + 6)], fill=CHIZIQ, width=2)

    eng_katta = max((q.qiymat for q in qatorlar), default=0) or 1
    # Foizli chizmada shkala har doim 100 — ikki ekranni solishtirsa
    # bo'ladi. Son bo'lsa shkala eng katta qiymatga moslashadi.
    shkala = 100.0 if all(q.foizmi for q in qatorlar) else eng_katta

    # O'ngdagi yozuv joyi ENG UZUN yozuvga qarab o'lchanadi. Qat'iy son
    # qo'yilsa «75% · 4 javob · 2 o'quvchi» kabi qator kesilib qolardi.
    yozuvlar = [_tozala(q.yozuv) or (f"{q.qiymat:.0f}%" if q.foizmi else f"{q.qiymat:.0f}")
                for q in qatorlar]
    ong = int(max(ch.textlength(t, font=sh_yozuv) for t in yozuvlar)) + 24
    eni = max(160, KENGLIK - 2 * CHET - ong)
    y = tepa

    for nechanchi, q in enumerate(qatorlar):
        # Nom USTUN USTIDA, butun kenglikda: mavzu nomlari uzun bo'ladi
        # («Eng qadimgi odamlarning rivojlanish bosqichlari») va chap
        # ustunga sig'masdi — uchta so'zdan keyin «…» bo'lib ketardi.
        ch.text((CHET, y), _qisqart(_tozala(q.nom), ch, sh_nom, KENGLIK - 2 * CHET),
                font=sh_nom, fill=SARLAVHA_RANG)
        yb = y + NOM_BALAND

        ch.rounded_rectangle([CHET, yb, CHET + eni, yb + USTUN_BALAND],
                             radius=6, fill=BO_SH)
        ulush = max(0.0, min(1.0, (q.qiymat or 0) / shkala))
        if ulush > 0:
            kengligi = max(8, int(eni * ulush))
            ch.rounded_rectangle([CHET, yb, CHET + kengligi, yb + USTUN_BALAND],
                                 radius=6, fill=_rang(q))

        yozuv = yozuvlar[nechanchi]
        ch.text((KENGLIK - CHET - ch.textlength(yozuv, font=sh_yozuv),
                 yb + (USTUN_BALAND - YOZUV_O) // 2 - 2),
                yozuv, font=sh_yozuv, fill=SARLAVHA_RANG)
        y += QATOR_BALAND

    xotira = io.BytesIO()
    rasm.save(xotira, format="PNG", optimize=True)
    return xotira.getvalue()
