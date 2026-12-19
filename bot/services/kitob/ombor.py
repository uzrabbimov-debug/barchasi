# -*- coding: utf-8 -*-
"""Kitob fayllari uchun YOPIQ ombor.

Ombor `webapp/static` dan TASHQARIDA (`data/kitoblar_private/`): uni hech qaysi
`StaticFiles` mount ko'rmaydi, ya'ni `/static/...` kabi to'g'ridan-to'g'ri URL yo'q.
Fayl faqat `webapp/kitob_api.py` dagi avtorizatsiyali endpoint orqali o'qiladi.

Joylashuv: `<ildiz>/<book_id>/<kind>_v<versiya>.<kengaytma>`. Fayl hech qachon ustidan
yozilmaydi — yangi versiya yangi fayl (PDF almashtirishda eskisi qoladi).

`KITOB_OMBOR` muhit o'zgaruvchisi ildizni almashtiradi (testlar va staging uchun).
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import BinaryIO

ILDIZ_STANDART = Path(__file__).resolve().parents[3] / "data" / "kitoblar_private"

PDF_MAKS = 300 * 1024 * 1024          # 300 MB — eng katta darslik 90 MB
MUQOVA_MAKS = 8 * 1024 * 1024
MUQOVA_MIME = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


class OmborXatosi(ValueError):
    """Fayl qabul qilinmadi (tur, hajm, buzuq PDF)."""


def ildiz() -> Path:
    return Path(os.environ.get("KITOB_OMBOR") or ILDIZ_STANDART)


def toliq_yol(nisbiy: str) -> Path:
    """Bazadagi nisbiy yo'l -> haqiqiy fayl. Ombordan tashqariga chiqishni to'sadi."""
    asos = ildiz().resolve()
    yol = (asos / nisbiy).resolve()
    if asos != yol and asos not in yol.parents:
        raise OmborXatosi("yo'l ombordan tashqarida")
    return yol


def _nusxa_hash(manba: BinaryIO, nishon: Path, maks: int) -> tuple[str, int]:
    h, hajm = hashlib.sha256(), 0
    nishon.parent.mkdir(parents=True, exist_ok=True)
    vaqtinchalik = nishon.with_suffix(nishon.suffix + ".yuklanmoqda")
    try:
        with open(vaqtinchalik, "wb") as f:
            while True:
                bolak = manba.read(1024 * 1024)
                if not bolak:
                    break
                hajm += len(bolak)
                if hajm > maks:
                    raise OmborXatosi(f"fayl juda katta (> {maks // (1024 * 1024)} MB)")
                h.update(bolak)
                f.write(bolak)
        if nishon.exists():                       # versiya fayli hech qachon ustidan yozilmaydi
            raise OmborXatosi(f"fayl allaqachon bor: {nishon.name}")
        os.replace(vaqtinchalik, nishon)
    finally:
        vaqtinchalik.unlink(missing_ok=True)
    return h.hexdigest(), hajm


def pdf_sahifalar(yol: Path) -> int:
    """PDF ni ochib sahifalarini sanaydi; buzuq yoki shifrlangan bo'lsa — OmborXatosi."""
    import fitz

    try:
        with fitz.open(yol) as d:
            if d.needs_pass:
                raise OmborXatosi("PDF parol bilan himoyalangan")
            n = d.page_count
    except OmborXatosi:
        raise
    except Exception as e:  # noqa: BLE001 — fitz turli xato beradi
        raise OmborXatosi(f"PDF ochilmadi: {e}") from e
    if n < 1:
        raise OmborXatosi("PDF da sahifa yo'q")
    return n


def pdf_saqla(manba: BinaryIO, book_id: int, versiya: int) -> dict:
    nisbiy = f"{book_id}/pdf_v{versiya}.pdf"
    yol = toliq_yol(nisbiy)
    bosh = manba.read(5)
    if bosh != b"%PDF-":
        raise OmborXatosi("bu PDF fayl emas")
    import io

    sha, hajm = _nusxa_hash(_Birlashtir(io.BytesIO(bosh), manba), yol, PDF_MAKS)
    try:
        sahifa = pdf_sahifalar(yol)
    except OmborXatosi:
        yol.unlink(missing_ok=True)
        raise
    return {"storage_path": nisbiy, "sha256": sha, "size_bytes": hajm, "mime": "application/pdf",
            "page_count": sahifa}


def muqova_saqla(manba: BinaryIO, book_id: int, versiya: int, mime: str) -> dict:
    kengaytma = MUQOVA_MIME.get((mime or "").lower())
    if not kengaytma:
        raise OmborXatosi("muqova JPG, PNG yoki WEBP bo'lishi kerak")
    nisbiy = f"{book_id}/cover_v{versiya}.{kengaytma}"
    sha, hajm = _nusxa_hash(manba, toliq_yol(nisbiy), MUQOVA_MAKS)
    return {"storage_path": nisbiy, "sha256": sha, "size_bytes": hajm, "mime": mime.lower()}


def muqova_pdfdan(book_id: int, pdf_nisbiy: str, versiya: int) -> dict:
    """Muqova yuklanmasa — PDF ning 1-sahifasidan (kitobning o'z muqovasi, o'ylab topilmaydi)."""
    import io

    import fitz

    with fitz.open(toliq_yol(pdf_nisbiy)) as d:
        sahifa = d[0]
        kenglik = sahifa.rect.width or 1
        pix = sahifa.get_pixmap(matrix=fitz.Matrix(360 / kenglik, 360 / kenglik), alpha=False)
        jpg = pix.tobytes("jpeg", jpg_quality=82)
    return muqova_saqla(io.BytesIO(jpg), book_id, versiya, "image/jpeg")


class _Birlashtir:
    """Ikki oqimni bitta `read()` ga ulaydi (PDF sarlavhasini tekshirgandan keyin)."""

    def __init__(self, *oqimlar):
        self._oqimlar = list(oqimlar)

    def read(self, n: int = -1) -> bytes:
        while self._oqimlar:
            b = self._oqimlar[0].read(n)
            if b:
                return b
            self._oqimlar.pop(0)
        return b""
