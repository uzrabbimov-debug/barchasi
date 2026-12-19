# -*- coding: utf-8 -*-
"""Kitob sahifalarini RASM qilib berish — original PDF brauzerga hech qachon yuborilmaydi.

Nega (04.10.2026). Birinchi reader PDF baytlarini (Range) brauzerga berardi va PDF.js chizardi.
Windows'da Internet Download Manager kabi yuklovchilar bunday javobni ushlab, «Скачать» oynasini
chiqardi (Edge'da fetch 206 o'rniga bo'sh 204 oldi). `Content-Disposition: inline` buni
ishonchli to'smaydi. Endi:

    • PDF faqat serverdagi yopiq omborda;
    • brauzer `/api/kitoblar/{id}/sahifa/{n}?w=<kenglik>` dan BITTA sahifaning WebP rasmini oladi
      (Telegram imzosi + o'qish chiptasi + kitobga ruxsat);
    • rasmga server tomonda juda shaffof watermark («@bot · User ID: N») yoziladi.

Kesh: toza (watermarksiz) sahifa rasmi yopiq omborning `_kesh/` papkasida — bir sahifa bir
kenglikda bir marta chiziladi. Watermark har so'rovda ustiga qo'yiladi (har o'quvchiga o'ziniki).
Kenglik qat'iy pog'onalarga yaxlitlanadi — ixtiyoriy kenglik bilan keshni to'ldirib bo'lmaydi.
"""
from __future__ import annotations

import io
import os
import threading
from functools import lru_cache
from pathlib import Path

from bot.services.kitob import ombor

KENGLIKLAR = (480, 720, 960, 1280, 1600, 2000, 2400)
SIFAT = 82
# Bir vaqtda ko'pi bilan shuncha sahifa chiziladi — server CPU/RAM himoyasi
_CHIZISH = threading.BoundedSemaphore(3)
# Kesh hajmi chegarasi (production diski 96% band edi, 04.10.2026). Oshsa — eng eski
# fayllar 80% gacha o'chiriladi; bu faqat qayta chiziladigan kesh, asl PDF ga tegilmaydi.
KESH_MAKS = int(os.environ.get("KITOB_KESH_MB", "400")) * 1024 * 1024
_TEKSHIRUV_HAR = 40
_yozuvlar = 0
_kesh_qulf = threading.Lock()


def kesh_tozala(maks: int | None = None) -> int:
    """Kesh `maks` dan oshsa eng eski fayllarni o'chiradi. Qaytaradi: o'chirilgan fayllar soni."""
    maks = KESH_MAKS if maks is None else maks
    ildiz = ombor.toliq_yol("_kesh")
    if not ildiz.is_dir():
        return 0
    fayllar = [(f.stat().st_mtime, f.stat().st_size, f) for f in ildiz.rglob("*.webp")]
    jami = sum(x[1] for x in fayllar)
    if jami <= maks:
        return 0
    soni = 0
    for _, hajm, f in sorted(fayllar):
        if jami <= maks * 0.8:
            break
        f.unlink(missing_ok=True)
        jami -= hajm
        soni += 1
    return soni


def kenglik_pogona(w: int) -> int:
    for k in KENGLIKLAR:
        if w <= k:
            return k
    return KENGLIKLAR[-1]


@lru_cache(maxsize=64)
def olchamlar(nisbiy: str, sha: str) -> tuple[tuple[float, float], ...]:
    """Har sahifaning (kenglik, balandlik) nuqtalarda. `sha` — kesh kaliti (versiya almashsa yangilanadi)."""
    import fitz

    with fitz.open(ombor.toliq_yol(nisbiy)) as d:
        return tuple((round(p.rect.width, 2), round(p.rect.height, 2)) for p in d)


def _kesh_yol(asset_id: int, kenglik: int, n: int) -> Path:
    return ombor.toliq_yol(f"_kesh/{asset_id}/{kenglik}/{n}.webp")


def toza_sahifa(asset_id: int, nisbiy: str, n: int, kenglik: int) -> bytes:
    """Watermarksiz sahifa rasmi (WebP), keshdan yoki yangi chizilib."""
    kesh = _kesh_yol(asset_id, kenglik, n)
    if kesh.is_file():
        return kesh.read_bytes()
    import fitz
    from PIL import Image

    with _CHIZISH:
        if kesh.is_file():                      # navbatda turganda boshqasi chizib qo'ygan
            return kesh.read_bytes()
        with fitz.open(ombor.toliq_yol(nisbiy)) as d:
            p = d[n - 1]
            m = kenglik / (p.rect.width or 1)
            pix = p.get_pixmap(matrix=fitz.Matrix(m, m), alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=SIFAT, method=4)
    data = buf.getvalue()
    kesh.parent.mkdir(parents=True, exist_ok=True)
    vaqt = kesh.with_suffix(f".{threading.get_ident()}.tmp")
    vaqt.write_bytes(data)
    vaqt.replace(kesh)
    global _yozuvlar
    with _kesh_qulf:
        _yozuvlar += 1
        tekshir = _yozuvlar % _TEKSHIRUV_HAR == 0
    if tekshir:
        kesh_tozala()
    return data


def _shrift(olcham: int):
    from PIL import ImageFont

    for nom in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(nom, olcham)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=olcham)
    except TypeError:                           # Pillow < 10.1
        return ImageFont.load_default()


def watermark_qoy(webp: bytes, matn: str) -> bytes:
    """Qiya, takrorlanuvchi, juda shaffof yozuv — o'qishga xalaqit bermaydi."""
    from PIL import Image, ImageDraw

    asl = Image.open(io.BytesIO(webp)).convert("RGB")
    w, h = asl.size
    olcham = max(12, w // 34)
    shrift = _shrift(olcham)
    qatlam = Image.new("L", (w * 2, h * 2), 0)
    chiz = ImageDraw.Draw(qatlam)
    qadam_x, qadam_y = olcham * 16, olcham * 7
    for i, y in enumerate(range(0, h * 2, qadam_y)):
        for x in range(-(i % 2) * qadam_x // 2, w * 2, qadam_x):
            chiz.text((x, y), matn, fill=255, font=shrift)
    qatlam = qatlam.rotate(28, center=(w, h)).crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    kulrang = Image.new("RGB", (w, h), (90, 90, 90))
    asl.paste(kulrang, (0, 0), qatlam.point(lambda v: v * 20 // 255))      # ~8% shaffoflik
    buf = io.BytesIO()
    asl.save(buf, "WEBP", quality=SIFAT, method=4)
    return buf.getvalue()


def sahifa_rasmi(asset_id: int, nisbiy: str, n: int, kenglik: int, watermark: str | None) -> bytes:
    data = toza_sahifa(asset_id, nisbiy, n, kenglik_pogona(kenglik))
    return watermark_qoy(data, watermark) if watermark else data
