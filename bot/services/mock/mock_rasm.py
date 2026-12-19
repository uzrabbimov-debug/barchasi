# -*- coding: utf-8 -*-
"""Savol kartasini telefon ekraniga moslaydi.

Muammo. Karta A4 betdan kesiladi. Bet eni ~500 punkt, telefon eni esa
~380 piksel — karta butunicha siqilganda 10 punktlik shrift 7 punktga
tushadi va savol o'qilmaydi. Rasmni kattalashtirib bo'lmaydi: kenglik
ekran bilan chegaralangan.

Yechim. Kartada eni har xil bo'laklar bor: matn qatorlari tor, chizma
keng. Ular bo'sh satrlar bilan ajralgan. Har bo'lakni ALOHIDA rasm qilib,
har birini o'z eniga qarab ekranga cho'zsak — tor matn bo'lagi ikki
barobar kattalashadi, chizma esa o'z o'lchamida qoladi.

Cheklov: bo'lak eng keng bo'lakdan ko'pi bilan `MAX_KATTALASH` barobar
katta ko'rsatiladi. Aks holda «2.» degan yolg'iz qator butun ekranni
egallab, kartaning mantig'i buziladi.

⚠️ Faqat Pillow ishlatiladi, numpy YO'Q. Bu modul bot va webapp import
zanjirida turadi: serverda bo'lmagan kutubxona butun botni ishga
tushmaydigan qilib qo'yadi (aynan shunday bo'lgan — numpy tufayli
`webapp.server` yuklanmay, yangilanish zaxiradan tiklangan).

Bo'laklar diskda keshlanadi: `data/mock_rasm/<slug>/telefon/NN_0.png`.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

# Piksel shundan qorong'i bo'lsa — mazmun
SIYOH = 150

# Bo'laklarni ajratuvchi eng kichik bo'sh satr balandligi (piksel, 200 dpi).
# Savol ichidagi qatorlar orasi ~10 px, mantiqiy bloklar orasi ~25+.
BOSH_SATR = 22

# Juda ingichka bo'lak (chiziq, nuqta) alohida chiqmasin
MIN_BALANDLIK = 16

# Bo'lak eng keng bo'lakdan shuncha barobardan ko'p kattalashtirilmaydi
MAX_KATTALASH = 2.0

# Yig'ma kartaning eni (piksel). Telegram rasmni suhbat kengligiga
# siqadi — 900 px shrift aniq chiqishi uchun yetarli, fayl esa yengil.
KARTA_ENI = 900


@dataclass
class Bolak:
    """Kartaning bitta bo'lagi: fayl va ekranda qanday kenglik olishi."""
    fayl: Path
    kenglik: int
    balandlik: int
    ulush: float          # ekran enidan necha foiz (0–100)


def _niqob(rasm: Image.Image) -> Image.Image:
    """Mazmun oq, fon qora bo'lgan niqob (`L` rejimi)."""
    return rasm.convert("L").point(lambda v: 255 if v < SIYOH else 0)


def _qator_profili(niqob: Image.Image) -> list[int]:
    """Har satrda mazmun bor-yo'qligi (0/1).

    `resize((1, h))` satr bo'yicha o'rtacha qiymat beradi — bu numpy'siz
    eng tez yo'l: bir necha million pikselni Python sikliga solmaydi.
    """
    ustun = niqob.resize((1, niqob.height), Image.BOX)
    return [1 if p else 0 for p in ustun.tobytes()]


def _ustun_chegarasi(niqob: Image.Image, y0: int, y1: int) -> tuple[int, int]:
    """Berilgan satrlar oralig'idagi mazmunning chap va o'ng cheti."""
    bolak = niqob.crop((0, y0, niqob.width, y1))
    quti = bolak.getbbox()                 # qora fon => bbox = mazmun
    if quti is None:
        return 0, niqob.width
    return quti[0], quti[2]


def _bandlar(niqob: Image.Image) -> list[tuple[int, int]]:
    """Mazmunli satr oraliqlari (bo'sh satrlar bo'yicha ajratilgan)."""
    profil = _qator_profili(niqob)
    oraliqlar: list[list[int]] = []
    bosh = 0
    for y, bor in enumerate(profil):
        if bor:
            if bosh >= BOSH_SATR or not oraliqlar:
                oraliqlar.append([y, y + 1])
            else:
                oraliqlar[-1][1] = y + 1
            bosh = 0
        else:
            bosh += 1
    return [(a, b) for a, b in oraliqlar if b - a >= MIN_BALANDLIK]


# Bo'lak shundan tor bo'lsa (eng keng bo'lakka nisbatan) va past bo'lsa,
# u mustaqil ma'noga ega emas: savol raqami, yolg'iz «A) 6» qatori va
# hokazo. Bunday bo'lak qo'shnisiga qo'shiladi — aks holda kartada bir
# nechta yarim bo'sh yo'lakcha paydo bo'ladi.
MAYDA_ULUSH = 0.55
MAYDA_BALANDLIK = 70


def _birlashtir(qutilar: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
    """Mayda bo'laklarni keyingisiga (bo'lmasa oldingisiga) qo'shadi."""
    if len(qutilar) < 2:
        return qutilar

    eng_keng = max(x1 - x0 for x0, _y0, x1, _y1 in qutilar)
    natija: list[list[int]] = []
    kutayotgan: list[int] | None = None

    for quti in qutilar:
        x0, y0, x1, y1 = quti
        joriy = [x0, y0, x1, y1]
        if kutayotgan is not None:
            joriy = [min(kutayotgan[0], x0), min(kutayotgan[1], y0),
                     max(kutayotgan[2], x1), max(kutayotgan[3], y1)]
            kutayotgan = None

        mayda = ((joriy[2] - joriy[0]) < eng_keng * MAYDA_ULUSH
                 and (joriy[3] - joriy[1]) < MAYDA_BALANDLIK)
        if mayda:
            kutayotgan = joriy          # keyingisi bilan qo'shiladi
        else:
            natija.append(joriy)

    if kutayotgan is not None:
        if natija:                      # oxirgi mayda bo'lak — oldingisiga
            oldingi = natija[-1]
            natija[-1] = [min(oldingi[0], kutayotgan[0]),
                          min(oldingi[1], kutayotgan[1]),
                          max(oldingi[2], kutayotgan[2]),
                          max(oldingi[3], kutayotgan[3])]
        else:
            natija.append(kutayotgan)

    return [tuple(q) for q in natija]


def bolaklar(rasm_yoli: Path, kesh_papka: Path | None = None) -> list[Bolak]:
    """Kartani bo'laklarga ajratadi (keshdan oladi yoki yasaydi).

    Bo'lak bittagina chiqsa ham ro'yxat qaytadi — chaqiruvchi uchun bitta
    yo'l bo'lgani ma'qul.
    """
    rasm_yoli = Path(rasm_yoli)
    kesh_papka = kesh_papka or (rasm_yoli.parent / "telefon")
    nom = rasm_yoli.stem

    rasm = Image.open(rasm_yoli).convert("RGB")
    niqob = _niqob(rasm)
    oraliqlar = _bandlar(niqob)
    if not oraliqlar:
        return [Bolak(rasm_yoli, rasm.width, rasm.height, 100.0)]

    qutilar = []
    for y0, y1 in oraliqlar:
        x0, x1 = _ustun_chegarasi(niqob, y0, y1)
        if x1 > x0:
            qutilar.append((x0, y0, x1, y1))

    if not qutilar:
        return [Bolak(rasm_yoli, rasm.width, rasm.height, 100.0)]

    qutilar = _birlashtir(qutilar)
    eng_keng = max(x1 - x0 for x0, _y0, x1, _y1 in qutilar)
    natija: list[Bolak] = []
    kesh_papka.mkdir(parents=True, exist_ok=True)

    for i, (x0, y0, x1, y1) in enumerate(qutilar):
        fayl = kesh_papka / f"{nom}_{i}.png"
        if not fayl.exists() or fayl.stat().st_mtime < rasm_yoli.stat().st_mtime:
            h = 10                                   # kichik oq hoshiya
            bolak = rasm.crop((max(0, x0 - h), max(0, y0 - h),
                               min(rasm.width, x1 + h),
                               min(rasm.height, y1 + h)))
            bolak.save(fayl, optimize=True)

        kenglik = x1 - x0
        ulush = min(100.0, round(kenglik / eng_keng * 100 * MAX_KATTALASH, 1))
        olcham = Image.open(fayl).size
        natija.append(Bolak(fayl, olcham[0], olcham[1], ulush))

    return natija


def telefon_kartasi(rasm_yoli: Path, kesh_papka: Path | None = None) -> Path:
    """Bo'laklardan bitta tik karta yasaydi (bot suhbati uchun).

    Telegram bitta rasm yuboradi, shuning uchun bo'laklar shu yerda
    yig'iladi: har biri o'z ulushiga qarab cho'ziladi va ustma-ust
    joylanadi. Natijada matn kartaning butun enini egallaydi va
    telefonda ikki barobar kattaroq ko'rinadi.
    """
    rasm_yoli = Path(rasm_yoli)
    kesh_papka = kesh_papka or (rasm_yoli.parent / "telefon")
    natija = kesh_papka / f"{rasm_yoli.stem}_karta.png"
    if natija.exists() and natija.stat().st_mtime >= rasm_yoli.stat().st_mtime:
        return natija

    qismlar = bolaklar(rasm_yoli, kesh_papka)
    if len(qismlar) < 2:
        return rasm_yoli                      # bo'lishdan foyda yo'q

    oraliq = 14
    rasmlar = []
    for b in qismlar:
        eni = max(40, int(KARTA_ENI * min(100.0, b.ulush) / 100))
        im = Image.open(b.fayl)
        rasmlar.append(im.resize((eni, max(1, int(im.height * eni / im.width)))))

    balandlik = sum(r.height for r in rasmlar) + oraliq * (len(rasmlar) - 1)
    tuval = Image.new("RGB", (KARTA_ENI, balandlik + 2 * oraliq), "white")
    y = oraliq
    for r in rasmlar:
        tuval.paste(r, (0, y))
        y += r.height + oraliq

    kesh_papka.mkdir(parents=True, exist_ok=True)
    tuval.save(natija, optimize=True)
    return natija


def telefon_bolaklari(rasm_yoli: Path, k: float = 1.0) -> list[Bolak]:
    """Mini App uchun: imkoni bo'lsa — telefon eniga qayta terilgan matn
    (`mock_terish`), aks holda odatiy bo'laklar.

    `k` — Mini App'dagi shrift o'lchami (A−/A+): matn shunga yarasha
    tor qilib teriladi. Qayta terish `data/mock_rasm/.qayta_terish`
    (hammasi) yoki `data/mock_rasm/<mock>/.qayta_terish` (bitta mock)
    fayli bor bo'lsagina ishlaydi; xatolik bo'lsa jimgina eski usulga
    qaytadi — savolsiz qolishdan ko'ra kichik karta yaxshi.
    """
    try:
        from . import mock_terish
        if mock_terish.yoqilganmi(rasm_yoli):
            terilgan = mock_terish.terilgan(rasm_yoli, k)
            if terilgan:
                return [Bolak(f, w, h, u) for f, w, h, u in terilgan]
    except Exception:
        pass
    return bolaklar(rasm_yoli)
