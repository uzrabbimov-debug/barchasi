# -*- coding: utf-8 -*-
"""Fan materiallarining YAGONA yo'l registri.

MUAMMO. Material yo'llari kodda tarqoq va qattiq yozilgan edi:
`mavzularboyicha/` (571 chaqiruv), `materials/` (445), `fanlar/` (49),
`oquv_materiallari/`, `telegram_pdf/`, `mocktestlar/`… Papka nomi
o'zgarsa, ularni bittalab topib chiqish kerak bo'lardi va bittasi
albatta unutilardi — buni faqat jonli botda rasm ochilmay qolgani
bilan bilib olardik.

ENDI qoida shu yerda:

    data/fanlar/<fan>/<kategoriya>/

va kod `fan_yoli("matematika", PDF)` deb so'raydi. Papka ko'chsa,
bitta fayl tahrirlanadi.

MUVOZIY YASHASH DAVRI. Eski papkalar birdaniga yo'q bo'lmaydi:
ko'chirish nusxa → tekshirish → havolani almashtirish → arxiv
tartibida boradi. Shu sababli `mavjud_yol()` avval yangi joyga
qaraydi, topilmasa ESKI joyga tushadi va ogohlantiradi. Ya'ni
ko'chirish yarim bo'lgan paytda ham bot ishlashda davom etadi.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Iterable, Optional

log = logging.getLogger(__name__)

# Repo ildizi — bu fayldan uch pog'ona yuqorida
# (bot/services/kontent/fan_yollari.py).
ILDIZ = Path(__file__).resolve().parents[3]

# Materiallar ildizi. `.env` dagi UZZEHN_FANLAR_ROOT bilan
# almashtirilishi mumkin — server va ish mashinasida joy har xil
# bo'lishi mumkin.
FANLAR_ILDIZI = Path(
    os.environ.get("UZZEHN_FANLAR_ROOT", str(ILDIZ / "data" / "fanlar")))

# ─────────────────────────── fanlar ───────────────────────────
#
# Kalit — papka nomi, qiymat — `subjects.code`. Ikkalasi ATAYLAB
# ajratilgan: papka nomi lotin harfi va pastki chiziqdan iborat
# bo'lishi kerak (Windows, git va shell uchun), `code` esa bazadagi
# tarixiy qiymat.
FAN_PAPKALARI = {
    "matematika": "math",
    "fizika": "physics",
    "tarix": "history",
    "biologiya": "biology",
    "ona_tili": "ona_tili",
}
KOD_PAPKASI = {kod: papka for papka, kod in FAN_PAPKALARI.items()}

# ─────────────────────────── kategoriyalar ───────────────────────────

PDF = "01_pdf"
QOLLANMA = "02_qollanma"
TEST_BAZA = "03_test_baza"
MOCK = "04_mock"
TAKSONOMIYA = "05_taksonomiya"
NAZARIYA = "06_nazariya"
RASMLAR = "07_rasmlar"
VIDEO = "08_video"
IMPORT = "09_import"
ARXIV = "99_archive"

KATEGORIYALAR = (PDF, QOLLANMA, TEST_BAZA, MOCK, TAKSONOMIYA,
                 NAZARIYA, RASMLAR, VIDEO, IMPORT, ARXIV)

KATEGORIYA_IZOHI = {
    PDF: "Original PDF darslik va test variantlar",
    QOLLANMA: "Qo'llanma va konspekt",
    TEST_BAZA: "Test banki",
    MOCK: "Milliy sertifikat mock testlari",
    TAKSONOMIYA: "Bo'lim / mavzu / qism mavzu / usul turi",
    NAZARIYA: "Nazariya, formula, qoida",
    RASMLAR: "Rasm, grafik, savol kesimi",
    VIDEO: "Video mapping va manifest",
    IMPORT: "Hali qayta ishlanmagan yangi material",
    ARXIV: "Eskirgan, dublikat, legacy",
}

# Yangi material FAQAT shu yerga tushadi. Tasdiqlanmagan fayl
# kanonik papkaga to'g'ridan-to'g'ri qo'yilmaydi (13-bo'lim qoidasi).
KIRISH_KATEGORIYASI = IMPORT

# ─────────────────────── eski joylar (ko'chirish davri) ───────────────────────
#
# Ko'chirish tugagunicha material eski joyda ham turishi mumkin.
# Ro'yxat FAQAT o'qish uchun: yangi fayl bu yerga yozilmaydi.
ESKI_ILDIZLAR = (
    ILDIZ / "fanlar",
    ILDIZ / "mavzularboyicha",
    ILDIZ / "materials",
    ILDIZ / "oquv_materiallari",
    ILDIZ / "qollanmalar",
    ILDIZ / "telegram_pdf",
    ILDIZ / "telegram_qollanma",
    ILDIZ / "mocktestlar",
    ILDIZ / "fizika_mavzular",
)


def fan_papkasi(fan: str) -> str:
    """«math», «Matematika», «matematika» → «matematika».

    Uch xil yozilish keladi: bazadagi `code`, ekrandagi nom va papka
    nomi. Chaqiruvchi qaysi birini uzatganini bilishi shart emas.
    """
    xom = (fan or "").strip().lower().replace(" ", "_").replace("'", "")
    if xom in FAN_PAPKALARI:
        return xom
    if xom in KOD_PAPKASI:
        return KOD_PAPKASI[xom]
    # «Matematika (Milliy Sertifikat)» kabi nomlar
    for papka in FAN_PAPKALARI:
        if xom.startswith(papka):
            return papka
    raise ValueError(f"Noma'lum fan: {fan!r}")


def fan_ildizi(fan: str) -> Path:
    return FANLAR_ILDIZI / fan_papkasi(fan)


def fan_yoli(fan: str, kategoriya: str) -> Path:
    """`data/fanlar/matematika/01_pdf` kabi yo'l.

    Papka MAVJUD bo'lishi shart emas — bu yo'lni hisoblaydi, disk
    bilan ishlamaydi. Yaratish uchun `papkalarni_qur()`.
    """
    if kategoriya not in KATEGORIYALAR:
        raise ValueError(f"Noma'lum kategoriya: {kategoriya!r}")
    return fan_ildizi(fan) / kategoriya


def import_yoli(fan: str) -> Path:
    """Yangi material shu yerga tushadi."""
    return fan_yoli(fan, KIRISH_KATEGORIYASI)


def arxiv_yoli(fan: str, guruh: Optional[str] = None) -> Path:
    """`99_archive/` yoki `99_archive/<guruh>/` (masalan `duplicates`)."""
    yol = fan_yoli(fan, ARXIV)
    return yol / guruh if guruh else yol


def papkalarni_qur(fanlar: Optional[Iterable[str]] = None) -> list[Path]:
    """Standart papka daraxtini yaratadi. Mavjudiga tegmaydi.

    Qaytaradi: YANGI yaratilgan papkalar ro'yxati.
    """
    yangilar = []
    for fan in (fanlar or FAN_PAPKALARI):
        for kategoriya in KATEGORIYALAR:
            yol = fan_yoli(fan, kategoriya)
            if not yol.exists():
                yol.mkdir(parents=True, exist_ok=True)
                yangilar.append(yol)
    return yangilar


def mavjud_yol(nisbiy: str) -> Optional[Path]:
    """Faylni avval YANGI joydan, topilmasa eskisidan izlaydi.

    Ko'chirish davrida kerak: havola yangilangan, lekin fayl hali
    ko'chirilmagan (yoki aksincha) bo'lgan paytda bot ishlashda
    davom etsin. Ko'chirish tugagach bu funksiya faqat birinchi
    shoxdan qaytadi va ogohlantirish yozilmaydi.

    `None` qaytsa — fayl umuman yo'q.
    """
    nomzod = FANLAR_ILDIZI / nisbiy
    if nomzod.exists():
        return nomzod

    nomzod = ILDIZ / nisbiy
    if nomzod.exists():
        return nomzod

    nom = Path(nisbiy).name
    for eski in ESKI_ILDIZLAR:
        if not eski.exists():
            continue
        topildi = next(eski.rglob(nom), None)
        if topildi is not None:
            log.warning("Material hali ko'chirilmagan: %s → %s", nisbiy, topildi)
            return topildi
    return None
