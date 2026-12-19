# -*- coding: utf-8 -*-
"""Sotuv yozuvi — bir qatorlik matnni ism, telefon va summaga ajratadi.

NEGA ALOHIDA MODUL. Ajratish qoidasi bot bilan bog'liq emas va aynan
shu joyda xato bo'ladi: admin telefonda yozadi, probel qo'yadi,
nomerni turlicha yozadi («+998 90 123 45 67», «901234567»,
«+998901234567»), summani ham («200000», «200 000», «200.000»).
Handler ichida bo'lsa buni sinash uchun butun dispatcher kerak
bo'lardi.

TARTIB MUHIM. Avval TELEFON ajratiladi, keyin SUMMA, qolgani — ism.
Teskarisi ishlamaydi: telefon ham raqam va summa qidiruvi uni
yutib yuborardi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# O'zbek raqami: +998 bilan yoki busiz, orasida probel/tire bo'lishi
# mumkin. 9 xonali «901234567» ko'rinishi ham qabul qilinadi.
TELEFON_NAQSH = re.compile(
    r"(?:\+?998[\s\-()]*)?(\d{2})[\s\-()]*(\d{3})[\s\-()]*(\d{2})[\s\-()]*(\d{2})")

# Summa: raqam guruhlari probel, nuqta yoki vergul bilan ajratilgan.
SUMMA_NAQSH = re.compile(r"\d[\d\s.,]*\d|\d")

# Summa shundan kichik bo'lsa «ming» deb tushuniladi: admin «200»
# desa 200 so'm emas, 200 000 so'm nazarda tutilgan.
MING_CHEGARA = 1000


@dataclass
class SotuvMatni:
    """Ajratilgan qismlar. `xato` bo'lsa qolganiga ishonmang."""

    ism: str = ""
    telefon: str = ""
    summa: int = 0
    xato: str = ""

    @property
    def toliqmi(self) -> bool:
        return bool(self.ism and self.telefon and self.summa and not self.xato)


def telefonni_tozala(xom: str) -> str:
    """«+998 90 123 45 67» → «+998901234567».

    Bir ko'rinishga keltiramiz: aks holda bitta odam ikki xil yozilib,
    ro'yxatda ikki marta chiqadi.
    """
    raqamlar = re.sub(r"\D", "", xom or "")
    if len(raqamlar) == 9:
        raqamlar = "998" + raqamlar
    if len(raqamlar) == 12 and raqamlar.startswith("998"):
        return "+" + raqamlar
    return ("+" + raqamlar) if raqamlar else ""


def _summani_oqi(xom: str) -> int:
    faqat_raqam = re.sub(r"\D", "", xom or "")
    if not faqat_raqam:
        return 0
    son = int(faqat_raqam)
    # «200» → 200 000. Hech kim kursga 200 so'm to'lamaydi, lekin
    # «200 ming» deb yozish odatiy.
    if 0 < son < MING_CHEGARA:
        son *= 1000
    return son


def ajrat(matn: str) -> SotuvMatni:
    """Bir qatorlik xabarni ism / telefon / summaga bo'ladi."""
    xom = " ".join((matn or "").split())
    if not xom:
        return SotuvMatni(xato="Bo'sh xabar")

    tel_mos = TELEFON_NAQSH.search(xom)
    if not tel_mos:
        return SotuvMatni(xato="Telefon raqami topilmadi")
    telefon = telefonni_tozala(tel_mos.group(0))
    if len(telefon) != 13:
        return SotuvMatni(xato="Telefon raqami to'liq emas")

    qolgan = (xom[:tel_mos.start()] + " " + xom[tel_mos.end():]).strip()

    summa_mos = SUMMA_NAQSH.search(qolgan)
    if not summa_mos:
        return SotuvMatni(ism=" ".join(qolgan.split()), telefon=telefon,
                          xato="Summa topilmadi")
    summa = _summani_oqi(summa_mos.group(0))
    if summa <= 0:
        return SotuvMatni(ism=" ".join(qolgan.split()), telefon=telefon,
                          xato="Summa topilmadi")

    ism_xom = (qolgan[:summa_mos.start()] + " "
               + qolgan[summa_mos.end():]).strip()
    # Ismda qolgan tinish belgilari kerak emas.
    ism = " ".join(ism_xom.replace(",", " ").replace("-", " ").split())
    if not ism:
        return SotuvMatni(telefon=telefon, summa=summa,
                          xato="Ism topilmadi")

    return SotuvMatni(ism=ism[:128], telefon=telefon, summa=summa)


def pul(son: int) -> str:
    """200000 → «200 000 so'm»."""
    return f"{son:,}".replace(",", " ") + " so'm"
