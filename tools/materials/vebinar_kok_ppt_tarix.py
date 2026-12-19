# -*- coding: utf-8 -*-
"""Tarix vebinari — matematika/fizika bilan bir xil shablonda, PPTX.

    python tools/materials/vebinar_kok_ppt_tarix.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vebinar_kok_ppt as Q                      # noqa: E402
from vebinar_tarix import olcha as tarix_olcha   # noqa: E402

Q.FAN = "TARIX"
Q.USTOZ = "Karimov Rufat"
Q.ADMIN = "@nnadminnn"
Q.olcha = tarix_olcha

# Tarixdan shogird sertifikatlari hali yig'ilmagan — «Ijtimoiy isbot»
# slaydi avtomatik tushib qoladi.
Q.SERTIFIKATLAR = []

Q.KURS_TARKIBI = [
    "Jonli darslar — har kuni, yozuvi bilan",
    "Sabab-natija zanjiri bo'yicha xronologiya",
    "Mavzu qo'llanmalari va xaritalar (PDF)",
    "Milliy sertifikat formatidagi testlar — tahlili bilan",
    "Eng ko'p adashtiradigan joylar tahlili",
]

# 45 savol xaritasi — rasmiy spetsifikatsiyadan
# (mavzularboyicha/tarix/Tarix-spets.pdf):
#   1-20  siyosiy tarix · 21-26 ijtimoiy-iqtisodiy · 27-32 madaniy
#   33-35 moslashtirish · 36-45 ochiq savollar
Q.XARITA_45 = (
    # 1-20 — siyosiy tarix (yopiq)
    ["Qadimgi Sharq: Misr, Mesopotamiya, Ahamoniylar"] * 2
    + ["Qadimgi Yunoniston va Rim"] * 2
    + ["Qadimgi O'rta Osiyo: Baqtriya, Xorazm, Qang', Kushon"] * 2
    + ["Ilk o'rta asrlar: Eftallar, Turk xoqonligi"] * 2
    + ["Arab xalifaligi davrida Movarounnahr"]
    + ["Somoniylar, G'aznaviylar, Qoraxoniylar, Xorazmshohlar"] * 2
    + ["Amir Temur va temuriylar davri"] * 2
    + ["O'rta asrlarda Yevropa va Osiyo"] * 2
    + ["Shayboniylar va uch xonlik"] * 2
    + ["XVI-XIX asrlarda Yevropa, Amerika, Osiyo"] * 2
    + ["Turkiston Rossiya imperiyasi tarkibida"]
    # 21-26 — ijtimoiy-iqtisodiy tarix (yopiq)
    + ["Qadimgi va o'rta asrlar iqtisodiyoti, Buyuk ipak yo'li"] * 2
    + ["Yangi davr: industrial jamiyat va savdo"] * 2
    + ["Turkistonda yer-suv siyosati va soliqlar"]
    + ["Sovet davri va mustaqillik iqtisodiyoti"]
    # 27-32 — madaniy tarix (yopiq)
    + ["Qadimgi dunyo madaniyati"] * 2
    + ["O'rta Osiyo Uyg'onish davri madaniyati"] * 2
    + ["Temuriylar davri me'morchiligi va ilm-fani"]
    + ["Jadidchilik va mustaqillik davri madaniyati"]
    # 33-35 — moslashtirish
    + ["Moslashtirish: shaxs, sana, voqea"] * 3
    # 36-44 — ochiq savollar (siyosiy tarix)
    + ["Ochiq savol: siyosiy tarix, manba tahlili"] * 9
    # 45 — ochiq savol (ijtimoiy-iqtisodiy tarix)
    + ["Ochiq savol: ijtimoiy-iqtisodiy tarix"]
)
assert len(Q.XARITA_45) == 45, len(Q.XARITA_45)

Q.FORMULA_PAPKA = Q.ILDIZ / "brand" / "vebinar" / "_formula_kok_tarix"
Q.CHIQISH = Q.ILDIZ / "brand" / "vebinar" / "Tarix-vebinar.pptx"


if __name__ == "__main__":
    Q.qur()
