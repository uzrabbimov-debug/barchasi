# -*- coding: utf-8 -*-
"""Natijalar matritsasini rasm qilib chizadi (admin uchun).

Nega rasm. Bir xil jadval Excel'da ham bor (`mock_excel`, «Savol kesimi»
varag'i), lekin uni ko'rish uchun faylni yuklab, ochib, gorizontal
aylantirish kerak — telefonda bu amalda qilinmaydi. Mock kuni admin
natijani bir qarashda ko'rmoqchi: kim yiqildi va qaysi savol hammani
yiqitdi. Rasm suhbatning o'zida ochiladi.

Excel qolaveradi — u ishlash uchun (saralash, filtr, jurnalga ko'chirish),
rasm esa ko'rish uchun. Ikkalasi bitta manbadan chiziladi:
`store.qatnashchi_javoblari`.

Tuzilishi:

    ┌────────────┬─────┬─────┬─────┬── … ──┐
    │ Ism        │  1  │  2  │  3  │  36a  │  ← tepada topshiriq raqami
    ├────────────┼─────┼─────┼─────┼── … ──┤
    │ 1. Aliyev  │  ✓  │  ✗  │  –  │   ✓   │  ← qatorlar qatnashchilar
    │ 2. Valiyev │  ✓  │  ✓  │  ✗  │   –   │
    ├────────────┼─────┼─────┼─────┼── … ──┤
    │ To'g'ri, % │  92 │  41 │  78 │   55  │  ← qaysi savol qiyin kelgan
    └────────────┴─────┴─────┴─────┴── … ──┘

⚠️ Faqat Pillow ishlatiladi. Bu modul bot import zanjirida turadi —
serverda bo'lmagan kutubxona (numpy, matplotlib) butun botni ishga
tushmaydigan qilib qo'yadi; loyihada aynan shunday bo'lgan.
"""
from __future__ import annotations

import io

from PIL import Image, ImageDraw
from sqlalchemy.ext.asyncio import AsyncSession

from bot.mock_models import MockTest
from bot.services import mock_store as store
from bot.services.kontent.latex_render import _load_font, shrift_bormi

# ── o'lchamlar (piksel) ─────────────────────────────────────────────────
ISM_ENI = 210             # chapdagi ism ustuni
KATAK_ENI_MIN = 28        # topshiriq ustuni — belgi sig'masa kengayadi
QATOR = 26                # bitta qatnashchi qatori
SARLAVHA = 30             # topshiriq raqamlari qatori
CHEKKA = 14
BOSH = 54                 # mock nomi va sanog'i

# ── ranglar (mock_excel dagi bilan bir xil) ─────────────────────────────
FON = (255, 255, 255)
NAVY = (27, 39, 72)
KULRANG = (107, 118, 144)
CHIZIQ = (203, 213, 225)
SARLAVHA_FON = (221, 235, 247)
ZEBRA = (248, 250, 252)

RANG = {
    "togri": ((198, 239, 206), (23, 106, 63)),
    "xato": ((255, 199, 206), (155, 30, 40)),
    "bosh": ((237, 237, 237), (140, 148, 163)),
}
QIZIL_MATN = RANG["xato"][1]


def _qisqart(matn: str, shrift, eni: int) -> str:
    """Ism ustunga sig'masa oxirini kesib «…» qo'yadi."""
    if shrift.getlength(matn) <= eni:
        return matn
    while matn and shrift.getlength(matn + "…") > eni:
        matn = matn[:-1]
    return matn + "…"


def _markaz(d: ImageDraw.ImageDraw, matn: str, shrift,
            x: int, y: int, kenglik: int, balandlik: int, rang) -> None:
    w = shrift.getlength(matn)
    d.text((x + (kenglik - w) / 2, y + (balandlik - shrift.size) / 2 - 1),
           matn, font=shrift, fill=rang)


def _nishon(d: ImageDraw.ImageDraw, holat: str,
            cx: float, cy: float, rang) -> None:
    """Katak belgisini CHIZADI, shrift bilan yozmaydi.

    Nega chiziladi. ✓ va ✗ (U+2713/U+2717) Arial'da yo'q — Windows'da ham,
    ko'p Linux serverida ham katak o'rniga «tofu» to'rtburchak chiqadi.
    Butun matritsaning mazmuni shu ikki belgida, shuning uchun ular
    shriftga bog'liq bo'lmasligi kerak.
    """
    if holat == "togri":
        d.line([(cx - 5, cy), (cx - 1.5, cy + 4), (cx + 5, cy - 5)],
               fill=rang, width=2, joint="curve")
    elif holat == "xato":
        d.line([(cx - 4, cy - 4), (cx + 4, cy + 4)], fill=rang, width=2)
        d.line([(cx - 4, cy + 4), (cx + 4, cy - 4)], fill=rang, width=2)
    else:                                    # javobsiz
        d.line([(cx - 4, cy), (cx + 4, cy)], fill=rang, width=2)


async def yasa(session: AsyncSession, mock: MockTest) -> bytes | None:
    """Matritsani PNG bayt sifatida qaytaradi.

    Hech kim yakunlamagan bo'lsa yoki serverda TTF shrift bo'lmasa —
    `None`. Chaqiruvchi shunda Excel'ga qaytadi: bo'sh yoki o'qib
    bo'lmaydigan rasm yuborishdan ko'ra fayl berish yaxshiroq.
    """
    if not shrift_bormi():
        return None

    qatnashchilar = await store.qatnashchilar(session, mock.id)
    if not qatnashchilar:
        return None

    poz = store.pozitsiyalar_yasa(await store.slotlar(session, mock.id))
    belgilar = [p.belgi for p in poz]
    if not belgilar:
        return None

    f_bosh = _load_font(True, 20)
    f_izoh = _load_font(False, 12)
    f_ism = _load_font(False, 13)
    f_kichik = _load_font(True, 11)

    # Ustun eni eng uzun belgiga qarab — «36a» uch belgi
    katak_eni = max(KATAK_ENI_MIN,
                    int(max(f_kichik.getlength(b) for b in belgilar)) + 8)

    eni = CHEKKA * 2 + ISM_ENI + katak_eni * len(belgilar)
    balandlik = (CHEKKA * 2 + BOSH + SARLAVHA
                 + QATOR * (len(qatnashchilar) + 1))   # +1 — foiz qatori

    rasm = Image.new("RGB", (eni, balandlik), FON)
    d = ImageDraw.Draw(rasm)

    # ── bosh qism ───────────────────────────────────────────────────────
    d.text((CHEKKA, CHEKKA), mock.name[:70], font=f_bosh, fill=NAVY)
    izoh_y = CHEKKA + 29
    sanoq = f"{len(qatnashchilar)} qatnashchi · {len(belgilar)} topshiriq"
    d.text((CHEKKA, izoh_y), sanoq, font=f_izoh, fill=KULRANG)

    # Izohdagi nishonlar ham chiziladi — katakdagilar bilan bir xil bo'lsin
    x_izoh = CHEKKA + f_izoh.getlength(sanoq) + 26
    for holat, nom in (("togri", "to'g'ri"), ("xato", "noto'g'ri"),
                       ("bosh", "javobsiz")):
        _nishon(d, holat, x_izoh, izoh_y + f_izoh.size / 2, RANG[holat][1])
        d.text((x_izoh + 10, izoh_y), nom, font=f_izoh, fill=KULRANG)
        x_izoh += 10 + f_izoh.getlength(nom) + 22

    tepa = CHEKKA + BOSH                 # jadvalning yuqori chekkasi
    x_katak = CHEKKA + ISM_ENI

    # ── sarlavha qatori: topshiriq raqamlari ────────────────────────────
    d.rectangle([CHEKKA, tepa, eni - CHEKKA, tepa + SARLAVHA], fill=SARLAVHA_FON)
    _markaz(d, "Ism", f_kichik, CHEKKA, tepa, ISM_ENI, SARLAVHA, NAVY)
    for i, belgi in enumerate(belgilar):
        _markaz(d, belgi, f_kichik, x_katak + i * katak_eni, tepa,
                katak_eni, SARLAVHA, NAVY)

    # ── qatnashchilar ───────────────────────────────────────────────────
    togri_sanoq = {b: 0 for b in belgilar}
    y = tepa + SARLAVHA

    for nomer, q in enumerate(qatnashchilar):
        javoblar = await store.qatnashchi_javoblari(session, q["urinish_id"])
        xarita = {j["belgi"]: j for j in javoblar}

        if nomer % 2:
            d.rectangle([CHEKKA, y, eni - CHEKKA, y + QATOR], fill=ZEBRA)

        ism = _qisqart(f"{q['orin']}. {q['ism']}", f_ism, ISM_ENI - 12)
        d.text((CHEKKA + 6, y + (QATOR - f_ism.size) / 2 - 1),
               ism, font=f_ism, fill=NAVY)

        for i, belgi in enumerate(belgilar):
            j = xarita.get(belgi)
            holat = j["holat"] if j else "bosh"
            fon, matn_rang = RANG.get(holat, RANG["bosh"])
            x = x_katak + i * katak_eni
            d.rectangle([x + 1, y + 1, x + katak_eni - 1, y + QATOR - 1], fill=fon)
            _nishon(d, holat, x + katak_eni / 2, y + QATOR / 2, matn_rang)
            if holat == "togri":
                togri_sanoq[belgi] += 1

        y += QATOR

    # ── oxirgi qator: topshiriqni to'g'ri ishlaganlar foizi ─────────────
    d.rectangle([CHEKKA, y, eni - CHEKKA, y + QATOR], fill=SARLAVHA_FON)
    d.text((CHEKKA + 6, y + (QATOR - f_kichik.size) / 2 - 1),
           "To'g'ri ishlagan, %", font=f_kichik, fill=NAVY)
    for i, belgi in enumerate(belgilar):
        foiz = round(100 * togri_sanoq[belgi] / len(qatnashchilar))
        # Yarmidan kami to'g'ri ishlagan savol ko'zga tashlansin
        _markaz(d, str(foiz), f_kichik, x_katak + i * katak_eni, y,
                katak_eni, QATOR, QIZIL_MATN if foiz < 50 else NAVY)
    past = y + QATOR

    # ── to'r ────────────────────────────────────────────────────────────
    for i in range(len(belgilar) + 1):
        x = x_katak + i * katak_eni
        d.line([(x, tepa), (x, past)], fill=CHIZIQ)
    d.line([(CHEKKA, tepa), (CHEKKA, past)], fill=CHIZIQ)
    d.line([(eni - CHEKKA, tepa), (eni - CHEKKA, past)], fill=CHIZIQ)

    yy = tepa
    for _ in range(len(qatnashchilar) + 2):      # sarlavha + qatorlar + foiz
        d.line([(CHEKKA, yy), (eni - CHEKKA, yy)], fill=CHIZIQ)
        yy += SARLAVHA if yy == tepa else QATOR
    d.line([(CHEKKA, past), (eni - CHEKKA, past)], fill=CHIZIQ)

    xotira = io.BytesIO()
    rasm.save(xotira, format="PNG", optimize=True)
    return xotira.getvalue()


def fayl_nomi(mock: MockTest) -> str:
    tozalangan = "".join(ch if ch.isalnum() or ch in "-_" else "_"
                         for ch in (mock.slug or mock.name))
    return f"{tozalangan}_matritsa.png"
