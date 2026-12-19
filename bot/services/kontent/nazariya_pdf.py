# -*- coding: utf-8 -*-
"""Qism-mavzu nazariyasi — tayyor PDF qo'llanmadan.

Nega. Ilgari mavzuda video bo'lmasa, tushuntirish model (API) orqali
yozilardi. Lekin bizda allaqachon **qo'l bilan tekshirilgan** nazariya
bor: `tools/materials/nazariya_pdf.py` har qism-mavzu uchun qo'llanma
yasagan (`data/nazariya_tex/qism-<id>_<nom>.pdf`). Model yozgan matn
bilan solishtirganda u aniqroq: formulalar kitobdagidek, misollar shu
qismning o'z savollaridan.

Shuning uchun tartib shunday:

    1. Qism-mavzuning PDF qo'llanmasi bor           → shu ko'rsatiladi
    2. Yo'q bo'lsa                                  → model tushuntirishi

PDF betlari rasmga aylantiriladi (telefonda ochish shart emas) va
`data/cache/nazariya/` ga yoziladi — ikkinchi marta qayta chizilmaydi.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

from sqlalchemy import select

from bot.database import Subtopic

log = logging.getLogger(__name__)

# parents[3]: <ildiz>/bot/services/<guruh>/<fayl>.py — modul mavzu
# papkasiga ko'chganda qavat bittaga chuqurlashdi.
ILDIZ = Path(__file__).resolve().parents[3]
PAPKA = ILDIZ / "data" / "nazariya_tex"
KESH = ILDIZ / "data" / "cache" / "nazariya"

# Qo'llanma boshida nazariya, keyin masalalar turadi. Hammasini
# yubormaymiz: chatni to'ldiradi va o'quvchi charchaydi.
#
# NEGA 6 EMAS, 12. 2026-09-05 da tarix varaqlari qo'shildi. Bitta MS qism
# mavzusiga darslikning bir necha darsi to'g'ri keladi (masalan qism 384 ga
# 30- va 31-varaqlar), ular bitta PDFga birlashtiriladi va 8-10 betgacha
# chiqadi — 6 da kesilsa nazariyaning yarmi yo'qoladi. Matematikaga ta'siri
# yo'q: o'lchab ko'rildi, 109 ta qo'llanmadan 108 tasi 2-4 bet, bittasi
# 7 bet.
#
# 17.09.2026: tarix PREMIUM qo'llanmasi (336 dars) qo'yildi — eng uzuni 16
# bet (9-sinf «Qo'ng'irotlar davrida Xiva me'morchiligi»). 12 da oxirgi
# betlari jimgina kesilardi. 10 dan ko'p bet albom emas, varaqlash bilan
# chiqadi (`journey._betlarni_yubor`), shuning uchun chat to'lmaydi.
MAKS_BET = 16
DPI = 150


# QISM -> FAYL INDEKSI.
#
# Matematikada bitta qo'llanma bitta qism mavzuga tegishli va fayl nomining
# o'zi kifoya. Tarixda esa nazariya DARS bo'yicha yozilgan: «Nil vodiysi va
# uning aholisi» darsining ichida 4 ta qism mavzu bor va nazariya ularning
# hammasiga bir xil. Har qismga nusxa qo'yish deploy arxivini bir necha
# o'n megabaytga shishiradi (o'lchandi, 05.09.2026), shuning uchun fayl
# BITTA yoziladi va qaysi qismlarga tegishli ekani shu indeksda turadi.
INDEKS = PAPKA / "qism_indeks.json"
_indeks_kesh: tuple[float, dict[int, str]] | None = None


def _indeks() -> dict[int, str]:
    """{subtopic_id: fayl nomi}. Fayl o'zgarsa qayta o'qiladi."""
    global _indeks_kesh
    try:
        vaqt = INDEKS.stat().st_mtime
    except OSError:
        return {}
    if _indeks_kesh is None or _indeks_kesh[0] != vaqt:
        try:
            xom = json.loads(INDEKS.read_text(encoding="utf-8"))
            _indeks_kesh = (vaqt, {int(k): v for k, v in xom.items()})
        except (ValueError, OSError):
            log.exception("nazariya indeksi o'qilmadi: %s", INDEKS)
            return {}
    return _indeks_kesh[1]


def qism_fayli(subtopic_id: int) -> Path | None:
    """Shu qism-mavzuning qo'llanmasi (bo'lsa)."""
    if not PAPKA.exists():
        return None
    for fayl in PAPKA.glob(f"qism-{subtopic_id}_*.pdf"):
        return fayl
    nom = _indeks().get(subtopic_id)
    if nom:
        fayl = PAPKA / nom
        if fayl.exists():
            return fayl
    return None


async def mavzu_qismlari(session, topic_id: int) -> list[tuple[Subtopic, Path]]:
    """Mavzuning qo'llanmasi bor qism-mavzulari."""
    qismlar = (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()
    natija = []
    for q in qismlar:
        fayl = qism_fayli(q.id)
        if fayl is not None:
            natija.append((q, fayl))
    return natija


def _betlarni_chiz(fayl: Path, subtopic_id: int) -> list[bytes]:
    import fitz

    KESH.mkdir(parents=True, exist_ok=True)
    hujjat = fitz.open(fayl)
    matritsa = fitz.Matrix(DPI / 72, DPI / 72)
    rasmlar: list[bytes] = []
    try:
        for raqam in range(min(hujjat.page_count, MAKS_BET)):
            kesh = KESH / f"q{subtopic_id}-{raqam + 1}.png"
            if kesh.exists():
                rasmlar.append(kesh.read_bytes())
                continue
            png = hujjat.load_page(raqam).get_pixmap(matrix=matritsa).tobytes("png")
            kesh.write_bytes(png)
            rasmlar.append(png)
    finally:
        hujjat.close()
    return rasmlar


async def qism_rasmlari(subtopic_id: int) -> list[bytes]:
    """Qism-mavzu qo'llanmasi betlari — PNG ro'yxati.

    Chizish CPU ishi: `to_thread` da bajariladi, aks holda bot shu
    paytda boshqa hech kimga javob bera olmaydi.
    """
    fayl = qism_fayli(subtopic_id)
    if fayl is None:
        return []
    import asyncio

    try:
        return await asyncio.to_thread(_betlarni_chiz, fayl, subtopic_id)
    except ImportError:
        # PyMuPDF o'rnatilmagan — betlarni chiza olmaymiz. Chaqiruvchi
        # buni bilib, PDF faylning O'ZINI yuboradi (o'quvchi telefonda
        # ochib o'qiydi). Xato ovozsiz yutilmasin:
        log.error("PyMuPDF yo'q — nazariya betlari chizilmadi. "
                  "O'rnating: pip install pymupdf")
        return []
    except Exception:
        log.exception("Nazariya PDF betlari chizilmadi: %s", fayl)
        return []
