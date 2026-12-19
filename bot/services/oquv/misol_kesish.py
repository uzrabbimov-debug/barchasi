# -*- coding: utf-8 -*-
"""Usul turiga mos ishlangan misolni yechim PDF idan kesib oladi.

Nega. Har mavzu uchun `fanlar/<fan>/yechimlar/.../*.pdf` da to'liq
qo'llanma bor: unda usul turlari sarlavha bilan ajratilgan —

    1) Sonni xona qo'shiluvchilariga yoyish
    2) Ikki xonali sonni 10a+b ko'rinishida yozish

O'quvchi testda «Bilmadim» bosganda unga aynan SHU savol usuliga tegishli
bo'lak kerak: butun 23 betlik qo'llanma emas, bitta misol. Video hali
yuklanmagan usullar uchun shu bo'lak videoning o'rnini bosadi.

Kesish matn qatlami bo'yicha: sarlavha topiladi, keyingi sarlavhagacha
bo'lgan joy rasmga chiziladi. Natija `data/cache/misol/` ga saqlanadi.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from pathlib import Path

log = logging.getLogger(__name__)

# parents[3]: <ildiz>/bot/services/<guruh>/<fayl>.py — modul mavzu
# papkasiga ko'chganda qavat bittaga chuqurlashdi.
ILDIZ = Path(__file__).resolve().parents[3]
FANLAR = ILDIZ / "fanlar"
KESH = ILDIZ / "data" / "cache" / "misol"

FAN_PAPKA = {1: "matematika", 4: "fizika", 5: "tarix"}

DPI = 150
# Bo'lak shundan uzun bo'lsa — kesib qo'yamiz: o'quvchiga bir misol
# kerak, sakkiz bet emas.
MAKS_BALANDLIK = 2600      # nuqta (≈ 3.5 bet)
CHET = 6                   # sarlavha ustidagi zaxira joy


def _sodda(matn: str) -> str:
    """Taqqoslash uchun: apostrof, harf registri va bo'shliq farqi yo'qoladi."""
    t = unicodedata.normalize("NFKD", matn or "").lower()
    t = t.replace("’", "'").replace("‘", "'").replace("`", "'")
    t = re.sub(r"[^a-z0-9']+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def yechim_fayli(subject_id: int, topic_id: int) -> Path | None:
    """Mavzuning yechim qo'llanmasi."""
    papka = FANLAR / FAN_PAPKA.get(subject_id, "") / "yechimlar"
    if not papka.exists():
        return None
    for mavzu in papka.rglob(f"topic-{topic_id}_*"):
        for pdf in sorted(mavzu.glob("*.pdf")):
            return pdf
    return None


def _sarlavhalar(hujjat) -> list[tuple[int, float, str]]:
    """PDF dagi «N) Usul nomi» sarlavhalari: (bet, y, nom)."""
    naqsh = re.compile(r"^\d+\)\s+(.{4,120})$")
    topilgan: list[tuple[int, float, str]] = []
    for raqam in range(hujjat.page_count):
        bet = hujjat.load_page(raqam)
        for blok in bet.get_text("dict").get("blocks", []):
            for qator in blok.get("lines", []):
                matn = "".join(b.get("text", "") for b in qator.get("spans", []))
                moslik = naqsh.match(matn.strip())
                if moslik:
                    topilgan.append((raqam, qator["bbox"][1], moslik.group(1)))
    return topilgan


def _mos_sarlavha(sarlavhalar, usul_nomi: str) -> int | None:
    """Usul nomiga eng mos sarlavha indeksi.

    Avval to'liq moslik, keyin «biri ikkinchisining ichida», oxirida
    umumiy so'zlar soni bo'yicha. Hech biri yetarli bo'lmasa None —
    noto'g'ri misol ko'rsatgandan ko'ra ko'rsatmagan yaxshi.
    """
    maqsad = _sodda(usul_nomi)
    if not maqsad:
        return None

    for i, (_, _, nom) in enumerate(sarlavhalar):
        if _sodda(nom) == maqsad:
            return i

    for i, (_, _, nom) in enumerate(sarlavhalar):
        s = _sodda(nom)
        if s and (s in maqsad or maqsad in s):
            return i

    maqsad_sozlar = set(maqsad.split())
    eng_yaxshi, eng_ball = None, 0.0
    for i, (_, _, nom) in enumerate(sarlavhalar):
        sozlar = set(_sodda(nom).split())
        if not sozlar:
            continue
        umumiy = len(sozlar & maqsad_sozlar)
        ball = umumiy / max(len(sozlar), len(maqsad_sozlar))
        if ball > eng_ball:
            eng_yaxshi, eng_ball = i, ball
    # Yarmidan kami mos bo'lsa — bu boshqa usul
    return eng_yaxshi if eng_ball >= 0.5 else None


def _kes(fayl: Path, usul_nomi: str, kalit: str) -> list[bytes]:
    import fitz

    hujjat = fitz.open(fayl)
    try:
        sarlavhalar = _sarlavhalar(hujjat)
        indeks = _mos_sarlavha(sarlavhalar, usul_nomi)
        if indeks is None:
            return []

        bet_raqam, y_bosh, _ = sarlavhalar[indeks]
        # Keyingi sarlavha — bo'lakning oxiri
        if indeks + 1 < len(sarlavhalar):
            oxirgi_bet, y_oxir, _ = sarlavhalar[indeks + 1]
        else:
            oxirgi_bet, y_oxir = hujjat.page_count - 1, None

        matritsa = fitz.Matrix(DPI / 72, DPI / 72)
        rasmlar: list[bytes] = []
        balandlik = 0.0

        for raqam in range(bet_raqam, min(oxirgi_bet + 1, hujjat.page_count)):
            bet = hujjat.load_page(raqam)
            quti = bet.rect
            yuqori = max(quti.y0, y_bosh - CHET) if raqam == bet_raqam else quti.y0
            past = (y_oxir if (raqam == oxirgi_bet and y_oxir is not None)
                    else quti.y1)
            # Juda ingichka kesim — bu keyingi betning tepasidagi bir
            # necha piksel, ichida hech narsa yo'q. Yubormaymiz.
            if past - yuqori < 60:
                continue

            balandlik += past - yuqori
            if balandlik > MAKS_BALANDLIK:
                past = max(yuqori + 20, past - (balandlik - MAKS_BALANDLIK))

            kesim = fitz.Rect(quti.x0, yuqori, quti.x1, past)
            png = bet.get_pixmap(matrix=matritsa, clip=kesim).tobytes("png")
            rasmlar.append(png)
            if balandlik >= MAKS_BALANDLIK:
                break

        if rasmlar:
            KESH.mkdir(parents=True, exist_ok=True)
            for i, png in enumerate(rasmlar):
                (KESH / f"{kalit}-{i + 1}.png").write_bytes(png)
        return rasmlar
    finally:
        hujjat.close()


async def usul_misoli(subject_id: int, topic_id: int,
                      usul_nomi: str, usul_id: int) -> list[bytes]:
    """Usul turiga mos ishlangan misol — rasm(lar).

    Bo'sh ro'yxat qaytishi normal holat: yechim qo'llanmasi yo'q yoki
    mos sarlavha topilmadi. Chaqiruvchi shunda matnli tushuntirishga
    o'tadi.
    """
    kalit = f"u{usul_id}"
    kesh_fayllar = sorted(KESH.glob(f"{kalit}-*.png")) if KESH.exists() else []
    if kesh_fayllar:
        return [f.read_bytes() for f in kesh_fayllar]

    fayl = yechim_fayli(subject_id, topic_id)
    if fayl is None:
        return []

    import asyncio

    try:
        return await asyncio.to_thread(_kes, fayl, usul_nomi, kalit)
    except ImportError:
        log.error("PyMuPDF yo'q — misol kesilmadi. pip install pymupdf")
        return []
    except Exception:
        log.exception("Misol kesilmadi: %s (%s)", fayl, usul_nomi)
        return []
