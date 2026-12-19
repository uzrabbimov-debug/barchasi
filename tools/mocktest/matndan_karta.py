# -*- coding: utf-8 -*-
"""Matn qatlami bor PDF'dan savol kartalarini CHIZADI (kesmaydi).

    venv/bin/python -m tools.mocktest.matndan_karta \
        "mocktestlar/Tarix/Tarix-MOCK-...pdf" --slug tarix-mock-2026-03-22 --jami 45

Nega kesish emas. Ikki ustunli hujjatda savollar ustunlar bo'ylab qat'iy
oqmaydi (32-savol o'ng ustunda, 33–36 esa chapda), ichki ro'yxatlar esa
savol raqamiga o'xshaydi. Kesish chegaralarini taxmin qilish o'rniga
matnni o'qib, botning o'z kartasini chizamiz — natija bir xil ko'rinishda,
o'lchami kichik va formulalar buzilmaydi.

Savol chegarasi RAQAM bo'yicha topiladi: 1..N raqamlari ustun chetida
turgan «12.» ko'rinishidagi so'zlar. Ichki ro'yxatlar (1. 2. 3. 4. ketma-ket,
zich joylashgan) chetlab o'tiladi.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot.services import latex_render                   # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHIQISH_ILDIZ = Path("data/mock_rasm")

RAQAM_RE = re.compile(r"^(\d{1,2})\.$")
VARIANT_RE = re.compile(r"\b([A-F])\)\s*")

# Ustun cheti shu piksel ichida bo'lsa — savol raqami hisoblanadi.
# Bir ustundagi raqamlar bir necha piksel siljiydi, shuning uchun
# chegara keng: 36 va 49 bitta ustun hisoblanishi kerak.
CHET_ANIQLIGI = 20

# Yaqin x qiymatlari bitta ustunga birlashtiriladi
KLASTER_ORALIQ = 20
# Ichki ro'yxat alomati: qo'shni raqamlar shundan yaqin bo'lsa
ZICH = 26


def _ustun_chetlari(hujjat) -> list[float]:
    """Ustunlarning chap chetlarini topadi (bir yoki ikki ustun).

    x qiymatlari KLASTERLANADI. Sabab: bir xil ustundagi savol raqamlari
    ham bir necha piksel siljiydi (36, 41, 49 …). Ilgari «eng ko'p
    uchraydigan uchta x» olinardi va shu siljish uchinchi «ustun» bo'lib
    qolardi — natijada matn tor yo'lakdan o'qilib, savol o'rniga
    «1. ti be A C» kabi axlat chiqardi.
    """
    xlar: dict[int, int] = {}
    for bet in hujjat:
        for x0, _y0, _x1, _y1, soz, *_ in bet.get_text("words"):
            if RAQAM_RE.match(soz):
                xlar[round(x0)] = xlar.get(round(x0), 0) + 1

    # Yaqin x larni bitta ustunga birlashtiramiz
    klasterlar: list[list[int]] = []
    for x in sorted(xlar):
        if klasterlar and x - klasterlar[-1][-1] <= KLASTER_ORALIQ:
            klasterlar[-1].append(x)
        else:
            klasterlar.append([x])

    chetlar = [min(k) for k in klasterlar
               if sum(xlar[x] for x in k) >= 2]
    return chetlar or [min(xlar)] if xlar else []


def _savollar(hujjat, jami: int) -> dict[int, str]:
    """{savol_raqami: matn} — butun hujjat bo'yicha."""
    chetlar = _ustun_chetlari(hujjat)

    # 1) Nomzodlarni yig'amiz
    nomzodlar = []          # (bet, ustun, y, raqam)
    for bet_raqami, bet in enumerate(hujjat):
        sozlar = bet.get_text("words")
        for i, (x0, y0, _x1, _y1, soz, *_) in enumerate(sozlar):
            mos = RAQAM_RE.match(soz)
            if not mos:
                continue
            # Sana («28.08.2026») uch bo'lakka bo'linadi va ikkitasi savol
            # raqamiga o'xshaydi. Keyingi so'z ham «NN.» bo'lsa — sana.
            keyingi = sozlar[i + 1][4] if i + 1 < len(sozlar) else ""
            if RAQAM_RE.match(keyingi):
                continue
            raqam = int(mos.group(1))
            if not 1 <= raqam <= jami:
                continue
            yaqin = [i for i, c in enumerate(chetlar) if abs(x0 - c) <= CHET_ANIQLIGI]
            if yaqin:
                nomzodlar.append((bet_raqami, yaqin[0], y0, raqam))

    # 2) Ichki ro'yxatlarni chetlab o'tamiz: zich joylashgan ketma-ket
    #    raqamlar (1. 2. 3. …) savol boshi bo'la olmaydi
    nomzodlar.sort(key=lambda t: (t[0], t[1], t[2]))
    toza = []
    for i, n in enumerate(nomzodlar):
        oldingi = nomzodlar[i - 1] if i else None
        keyingi = nomzodlar[i + 1] if i + 1 < len(nomzodlar) else None
        zich_qoshni = 0
        for qoshni in (oldingi, keyingi):
            if (qoshni and qoshni[0] == n[0] and qoshni[1] == n[1]
                    and abs(qoshni[2] - n[2]) < ZICH):
                zich_qoshni += 1
        if zich_qoshni < 2:          # ikki tomondan zich — ro'yxat ichida
            toza.append(n)

    # 3) Har raqam uchun bitta nomzod: takror bo'lsa keyingisi tanlanadi
    boshlar: dict[int, tuple] = {}
    for n in toza:
        boshlar.setdefault(n[3], n)

    # 4) Matnni yig'amiz: nomzoddan keyingi nomzodgacha (o'sha ustunda)
    natija: dict[int, str] = {}
    for raqam, (bet_raqami, ustun, y, _r) in boshlar.items():
        bet = hujjat[bet_raqami]
        chap = chetlar[ustun] - 4
        ong = (chetlar[ustun + 1] - 6) if ustun + 1 < len(chetlar) else bet.rect.width

        # Shu ustundagi keyingi savol boshi
        past = bet.rect.height
        for boshqa in toza:
            if (boshqa[0] == bet_raqami and boshqa[1] == ustun
                    and y < boshqa[2] < past):
                past = boshqa[2]

        quti = fitz.Rect(chap, y + 1, ong, past - 2)
        matn = bet.get_textbox(quti).strip()
        natija[raqam] = re.sub(r"\s*\n\s*", " ", matn)

    return natija


def _savol_joylari(hujjat, jami: int) -> dict[int, tuple]:
    """{raqam: (bet, ustun, y_boshi, y_oxiri)} — kesish uchun chegaralar."""
    chetlar = _ustun_chetlari(hujjat)
    nomzodlar = []
    for bet_raqami, bet in enumerate(hujjat):
        sozlar = bet.get_text("words")
        for i, (x0, y0, _x1, _y1, soz, *_) in enumerate(sozlar):
            mos = RAQAM_RE.match(soz)
            if not mos:
                continue
            keyingi = sozlar[i + 1][4] if i + 1 < len(sozlar) else ""
            if RAQAM_RE.match(keyingi):
                continue
            raqam = int(mos.group(1))
            if not 1 <= raqam <= jami:
                continue
            yaqin = [j for j, c in enumerate(chetlar) if abs(x0 - c) <= CHET_ANIQLIGI]
            if yaqin:
                nomzodlar.append((bet_raqami, yaqin[0], y0, raqam))

    nomzodlar.sort(key=lambda t: (t[0], t[1], t[2]))
    toza = []
    for i, n in enumerate(nomzodlar):
        oldingi = nomzodlar[i - 1] if i else None
        keyingi = nomzodlar[i + 1] if i + 1 < len(nomzodlar) else None
        zich = sum(1 for q in (oldingi, keyingi)
                   if q and q[0] == n[0] and q[1] == n[1] and abs(q[2] - n[2]) < ZICH)
        if zich < 2:
            toza.append(n)

    boshlar = {}
    for n in toza:
        boshlar.setdefault(n[3], n)

    joylar = {}
    for raqam, (bet_raqami, ustun, y, _r) in boshlar.items():
        bet = hujjat[bet_raqami]
        past = bet.rect.height
        for boshqa in toza:
            # Faqat KEYINGI raqamli savol chegara bo'la oladi. Chizma
            # ichidagi «1.», «2.» kabi raqamlar ham savol boshiga
            # o'xshaydi — ular chegara deb olinsa, savol yarmidan
            # kesiladi (masalan moslashtirish chizmasi).
            if (boshqa[0] == bet_raqami and boshqa[1] == ustun
                    and boshqa[3] > raqam and y < boshqa[2] < past):
                past = boshqa[2]
        joylar[raqam] = (bet_raqami, ustun, y, past)
    return joylar


def _variant_oxiri(bet, chap, ong, yuqori, past):
    """Savolning O'Z variantlari tugagan `y`.

    Savol ustunning oxirgisi bo'lsa, kesim bet tagigacha cho'ziladi va
    unga qo'shni ustundan oshib tushgan begona jadval-matnlar ham
    tushadi. Shuning uchun birinchi variantlar bloki topiladi va kesim
    o'sha yerda tugaydi. Variantlari uzun (bir necha qatorli) savollar
    uchun bloklar to'rtta belgi yig'ilgunicha qo'shib boriladi.
    """
    belgilar = sorted((w[1], w[3]) for w in bet.get_text("words")
                      if chap - 4 <= w[0] <= ong and yuqori <= w[1] <= past
                      and re.match(r"^[A-F]\)", w[4]))
    if len(belgilar) < 2:
        return None

    oxiri, soni = belgilar[0][1], 1
    for y0, y1 in belgilar[1:]:
        if y0 - oxiri > BLOK_ORALIQ and soni >= 4:
            break
        oxiri, soni = y1, soni + 1
    return oxiri


def _qatorlar_boshi(bet, chap, ong, yuqori, belgi_y):
    """Variantlar blokining sharti qayerdan boshlanishini topadi.

    Ustunning yuqorisida oldingi savolning qoldig'i turishi mumkin,
    shuning uchun `belgi_y` dan yuqoriga qarab yuriladi va birinchi
    katta bo'shliqda to'xtaladi. Matn qatorlari bilan birga chizma
    to'rtburchaklari ham hisobga olinadi: moslashtirish savollarida
    mazmun matn emas, aynan chizmalarda bo'ladi.
    """
    boaklar = [(round(w[1], 1), round(w[3], 1))
               for w in bet.get_text("words")
               if chap - 4 <= w[0] <= ong and yuqori <= w[1] < belgi_y]
    for chizma in bet.get_drawings():
        r = chizma["rect"]
        if (chap - 4 <= r.x0 <= ong and r.height > 2
                and yuqori <= r.y0 < belgi_y):
            boaklar.append((round(r.y0, 1), round(min(r.y1, belgi_y), 1)))

    if not boaklar:
        return belgi_y

    boaklar.sort()
    boshi = boaklar[-1][0]
    oxirgi_past = boaklar[-1][1]
    for y0, y1 in reversed(boaklar[:-1]):
        if boshi - y1 > QATOR_TANAFFUS:
            break
        boshi = min(boshi, y0)
        oxirgi_past = max(oxirgi_past, y1)
    return max(yuqori, boshi - 4)


def _variant_bloki(bet, chap, ong, yuqori, past):
    """Sohadagi OXIRGI variantlar bloki: (boshi, oxiri) yoki None.

    Ustunning yuqorisida ko'pincha oldingi savolning quyrug'i turadi.
    Shuning uchun barcha `A)`…`F)` belgilari bloklarga ajratiladi va
    faqat eng oxirgisi — ya'ni bizning savolimizniki — olinadi; kesim
    esa undan oldingi blok tugagan joydan boshlanadi, shunda savolning
    sharti (masalan kursiv parcha) ham rasmga tushadi.
    """
    belgilar = []
    for x0, y0, _x1, y1, soz, *_ in bet.get_text("words"):
        if not (chap - 4 <= x0 <= ong and yuqori <= y0 <= past):
            continue
        if re.match(r"^[A-F]\)", soz):
            belgilar.append((y0, y1))
    if not belgilar:
        return None

    belgilar.sort()
    bloklar = [[belgilar[0]]]
    for b in belgilar[1:]:
        if b[0] - bloklar[-1][-1][1] > BLOK_ORALIQ:
            bloklar.append([])
        bloklar[-1].append(b)

    oxirgi = bloklar[-1]
    if len(bloklar) > 1:
        boshi = bloklar[-2][-1][1] + 6
    else:
        boshi = _qatorlar_boshi(bet, chap, ong, yuqori, oxirgi[0][0])
    return boshi, oxirgi[-1][1]


def _savol_va_variantlar(matn: str, raqam: int) -> tuple[str, list[dict]]:
    """Matndan savol va A–F variantlarini ajratadi."""
    matn = re.sub(rf"^{raqam}\.\s*", "", matn.strip())
    boluvchilar = list(VARIANT_RE.finditer(matn))
    if not boluvchilar:
        return matn, []

    savol = matn[:boluvchilar[0].start()].strip()
    variantlar = []
    for i, m in enumerate(boluvchilar):
        oxiri = boluvchilar[i + 1].start() if i + 1 < len(boluvchilar) else len(matn)
        variantlar.append({"id": m.group(1),
                           "text": matn[m.end():oxiri].strip()})
    return savol, variantlar


# ---------------------------------------------------------------------------
# Piksel kesish
# ---------------------------------------------------------------------------

# Pastki kolontitul («Tarixchi Karimov Rufat · @karimovta») savol matniga
# qo'shilib ketmasin — bet oxiridan shu qadar joy tashlanadi
KOLONTITUL = 34

# Ikki variant bloki orasidagi eng kichik bo'shliq (punkt)
BLOK_ORALIQ = 46

# Savol matni ichidagi qatorlar orasi shundan kichik bo'ladi;
# undan katta bo'shliq — qo'shni savol bilan chegara
QATOR_TANAFFUS = 9


def _hoshiya_kes(rasm):
    """Rasmning bo'sh chetlarini oladi (mazmun kesilmaydi)."""
    import numpy as np

    a = np.array(rasm.convert("L"))
    siyoh = a < 150
    # Chegara 1 piksel: tekshiruvchi skript ham har qanday to'q pikselni
    # «mazmun» deb sanaydi. Ikki xil chegara ishlatilsa, tozalangan rasm
    # baribir «kesilgan» deb belgilanadi.
    qatorlar = np.where(siyoh.sum(axis=1) >= 1)[0]
    ustunlar = np.where(siyoh.sum(axis=0) >= 1)[0]
    if qatorlar.size == 0 or ustunlar.size == 0:
        return rasm
    from PIL import Image

    # Bet oxiridagi kolontitul («Tarixchi Karimov Rufat · …») savoldan
    # katta bo'shliq bilan ajralgan yupqa qator bo'ladi. Uni tashlaymiz:
    # aks holda rasm ikki barobar cho'ziladi va savol telefonda kichrayadi.
    pastki = int(qatorlar[-1])
    uzilishlar = np.where(np.diff(qatorlar) > 150)[0]
    if uzilishlar.size and pastki - int(qatorlar[uzilishlar[-1] + 1]) < 60:
        pastki = int(qatorlar[uzilishlar[-1]])

    kesilgan = rasm.crop((int(ustunlar[0]), int(qatorlar[0]),
                          int(ustunlar[-1]) + 1, pastki + 1))
    # Doimiy oq hoshiya: Telegramda matn chetga yopishmasin va
    # tekshiruvchi skript «kesilgan» deb belgilamasin.
    h = 14
    quti = Image.new("RGB", (kesilgan.width + 2 * h, kesilgan.height + 2 * h), "white")
    quti.paste(kesilgan, (h, h))
    return quti


def _quti_rasmi(bet, quti, dpi: int):
    """PDF sohasini rasm qilib qaytaradi."""
    from PIL import Image

    olcham = dpi / 72.0
    piksel = bet.get_pixmap(dpi=dpi, clip=quti)
    return Image.frombytes("RGB", (piksel.width, piksel.height), piksel.samples)


def _davomi_qutisi(hujjat, joylar, bet_raqami: int, ustun: int, raqam: int,
                   chetlar):
    """Variantlar qayerda davom etayotganini topadi.

    Ikki holat bor:
      • keyingi ustunning yuqorisida — ko'p uchraydigan holat;
      • keyingi betning birinchi ustunida — savol bet oxirida tugasa.

    Ikkalasida ham kesim VARIANTLAR TUGAGAN joyda to'xtaydi: aks holda
    rasmga qo'shni savol ham tushib, balandligi ikki-uch barobar oshadi.
    """
    nomzod_joylar = []
    if ustun + 1 < len(chetlar):
        nomzod_joylar.append((bet_raqami, ustun + 1))
    if bet_raqami + 1 < hujjat.page_count:
        nomzod_joylar.append((bet_raqami + 1, 0))

    for b_raqam, u in nomzod_joylar:
        bet = hujjat[b_raqam]
        chap = chetlar[u] - 8
        ong = (chetlar[u + 1] - 8) if u + 1 < len(chetlar) else bet.rect.width - 8

        # Shu ustundagi birinchi savol boshi — undan nariga o'tmaymiz
        chegara = bet.rect.height - KOLONTITUL
        for r, (bb, uu, yy, _p) in joylar.items():
            if bb == b_raqam and uu == u and r != raqam:
                chegara = min(chegara, yy - 4)

        blok = _variant_bloki(bet, chap, ong, 30, chegara)
        if blok:
            boshi, oxiri = blok
            return b_raqam, fitz.Rect(chap, max(30, boshi), ong,
                                      min(oxiri + 8, chegara))

    return None


_KOLONTITUL_KESH: dict = {}


def _kolontitul_chegarasi(hujjat) -> float:
    """Betlarning pastki kolontituli boshlanadigan `y`.

    Har hujjatda o'z kolontituli bor («Tarixchi Karimov Rufat · …»,
    «t.me/…»). U savolning bir qismi emas, lekin kesimga tushib qoladi
    va kartani chalkashtiradi. Uni matn bo'yicha topamiz: pastki
    bo'lakda takrorlanadigan (kamida uch betda uchraydigan) qatorlar —
    kolontitul.
    """
    kesh = _KOLONTITUL_KESH.get(id(hujjat))
    if kesh is not None:
        return kesh

    uchrash: dict = {}
    for bet in hujjat:
        chegara = bet.rect.height - 90
        qatorlar: dict = {}
        for x0, y0, _x1, _y1, soz, *_ in bet.get_text("words"):
            if y0 >= chegara:
                qatorlar.setdefault(round(y0), []).append(soz)
        for y0, sozlar in qatorlar.items():
            uchrash.setdefault(" ".join(sozlar), []).append(y0)

    ylar = [min(v) for matn, v in uchrash.items() if len(v) >= 3 and matn.strip()]
    # +4: pastdagi qatorning dumlari («g», «y») kesilmasin,
    # lekin kolontitul harflarining tepasi ham tushmasin
    natija = (min(ylar) + 4) if ylar else (hujjat[0].rect.height - KOLONTITUL)
    _KOLONTITUL_KESH[id(hujjat)] = natija
    return natija


def _belgilar(bet, quti) -> set:
    """Sohadagi variant harflari (A, B, …)."""
    return {w[4][0] for w in bet.get_text("words")
            if quti.x0 - 4 <= w[0] <= quti.x1 and quti.y0 <= w[1] <= quti.y1
            and re.match(r"^[A-F]\)", w[4])}


def _ong_kengaytir(bet, chap, ong, yuqori, quyi) -> float:
    """Mazmun ustundan kengroq bo'lsa, kesimning o'ng chetini suradi.

    Faqat ustun chegarasini KESIB O'TGAN qatorlar kengaytiriladi: shunda
    butun bet kengligida yozilgan savol ham, keng jadval ham to'liq
    tushadi, lekin qo'shni ustundagi begona savol tushmaydi (uning
    so'zlari chegaradan keyin boshlanadi, uni kesib o'tmaydi).
    """
    qatorlar: dict = {}
    for x0, y0, x1, _y1, *_ in bet.get_text("words"):
        if yuqori <= y0 <= quyi and x1 > chap - 4:
            qatorlar.setdefault(round(y0), []).append((x0, x1))

    chekka = ong
    for sozlar in qatorlar.values():
        if not any(x0 < ong < x1 for x0, x1 in sozlar):
            continue
        chekka = max(chekka, max(x1 for x0, x1 in sozlar if x0 >= chap - 4))
    return min(chekka + 6, bet.rect.width - 8)


def _soha_matni(bet, quti) -> str:
    """Kesim ichidagi matn — savol turini shu bo'yicha aniqlaymiz."""
    sozlar = [w for w in bet.get_text("words")
              if quti.x0 - 4 <= w[0] <= quti.x1 and quti.y0 <= w[1] <= quti.y1]
    sozlar.sort(key=lambda w: (round(w[1], 1), w[0]))
    return " ".join(w[4] for w in sozlar)


BLOK_BOSHI_RE = re.compile(r"^(\d+-\d+-test|Topshiriqlar)")


def _blok_boshlari(bet, chap, ong) -> list:
    """Moslashtirish blokining kirish qatorlari («33-35-test …»).

    Bu qator keyingi savollar guruhiga tegishli. Oldingi savolning
    kesimi unga yetib bormasligi kerak — aks holda kartada begona
    ko'rsatma paydo bo'ladi va kesim qo'shni ustunga ham cho'ziladi.
    """
    return sorted(w[1] for w in bet.get_text("words")
                  if chap - 4 <= w[0] <= ong and BLOK_BOSHI_RE.match(w[4]))


def _kesim_sohalari(hujjat, jami: int) -> dict:
    """{raqam: (bet, ustun, Rect)} — har savolning o'z sohasi.

    Sohalar avval to'liq hisoblanadi, chunki savolning davomini qidirish
    uchun qaysi joy qaysi savolga tegishli ekanini bilish kerak.
    """
    chetlar = _ustun_chetlari(hujjat)
    matnlar = _savollar(hujjat, jami)
    joylar = _savol_joylari(hujjat, jami)

    sohalar = {}
    for raqam, (bet_raqami, ustun, y, past) in joylar.items():
        bet = hujjat[bet_raqami]
        matn = matnlar.get(raqam, "")

        chap = max(0, chetlar[ustun] - 8)
        ustun_ongi = ((chetlar[ustun + 1] - 8) if ustun + 1 < len(chetlar)
                      else bet.rect.width - 8)
        quyi = min(past, _kolontitul_chegarasi(hujjat))
        # Moslashtirish blokining kirish qatori keyingi savollarniki
        for blok_y in _blok_boshlari(bet, chap, ustun_ongi):
            if y < blok_y < quyi:
                quyi = blok_y - 4

        # Ochiq savol butun bet kengligida yoziladi (javob chizig'i ham) —
        # ustun chetida kesilsa, shartning o'ng yarmi yo'qoladi. Turini
        # kengaytirilgan soha matni bo'yicha aniqlaymiz: ustun matnida
        # `Javob:` chetda qolib ketgan bo'lishi mumkin.
        keng_sinov = _ong_kengaytir(bet, chap, ustun_ongi, max(0, y - 12), quyi)
        ochiq = "Javob" in _soha_matni(
            bet, fitz.Rect(chap, max(0, y - 12), keng_sinov, quyi))
        ong = bet.rect.width - 8 if ochiq else ustun_ongi

        # Savol ustundagi oxirgisi bo'lsa `past` bet tagiga teng bo'ladi;
        # variantlar shu ustunda bo'lsa, kesim ular tugagan joyda uziladi,
        # aks holda qo'shni savolning jadvali ham rasmga tushadi.
        if VARIANT_RE.search(matn):
            belgi_oxiri = _variant_oxiri(bet, chap, ong, y, quyi)
            if belgi_oxiri and belgi_oxiri + 8 < quyi:
                quyi = belgi_oxiri + 8

        yuqori = max(0, y - 12)
        quti = fitz.Rect(chap, yuqori, ong, max(yuqori + 10, quyi - 6))
        # Jadval ustundan kengroq bo'lsa kesim kengaytiriladi — lekin
        # faqat savolning davomi boshqa ustunda bo'lmaganda. Aks holda
        # qo'shni ustundan yarim so'zlar («Kon…», «Ye…») tushib qoladi.
        keng_x1 = ong if ochiq else _ong_kengaytir(bet, chap, ong,
                                                   quti.y0, quti.y1)
        sohalar[raqam] = (bet_raqami, ustun, quti, keng_x1)
    return sohalar


def _bosh_bandlar(hujjat, sohalar, chetlar, bet_raqami: int, ustun: int):
    """Ustunning hech bir savolga tegishli bo'lmagan bo'laklari."""
    bet = hujjat[bet_raqami]
    band = [(30.0, _kolontitul_chegarasi(hujjat))]
    for _r, (b, u, quti, _k) in sohalar.items():
        if b != bet_raqami or u != ustun:
            continue
        yangi = []
        for y0, y1 in band:
            if quti.y1 <= y0 or quti.y0 >= y1:
                yangi.append((y0, y1))
                continue
            if y0 < quti.y0:
                yangi.append((y0, quti.y0))
            if quti.y1 < y1:
                yangi.append((quti.y1, y1))
        band = yangi
    return [b for b in band if b[1] - b[0] > 20]


def _davom_topish(hujjat, sohalar, chetlar, raqam: int, kerak: set):
    """Savolning davomi (yetishmayotgan variantlar) qayerdaligini topadi.

    Davom odatda keyingi ustunning yuqorisida bo'ladi, lekin sahifa
    to'lganda keyingi betga yoki boshqa savoldan keyingi bo'sh bandga
    tushishi mumkin. Shuning uchun o'qish tartibida keyingi bo'sh
    bandlar birma-bir tekshiriladi.
    """
    bet_raqami, ustun, _quti, _keng = sohalar[raqam]
    tartib = [(bet_raqami, u) for u in range(ustun + 1, len(chetlar))]
    for b in range(bet_raqami + 1, min(bet_raqami + 3, hujjat.page_count)):
        tartib += [(b, u) for u in range(len(chetlar))]

    for b_raqam, u in tartib:
        bet = hujjat[b_raqam]
        chap = max(0, chetlar[u] - 8)
        ong = ((chetlar[u + 1] - 8) if u + 1 < len(chetlar)
               else bet.rect.width - 8)
        for y0, y1 in _bosh_bandlar(hujjat, sohalar, chetlar, b_raqam, u):
            blok = _variant_bloki(bet, chap, ong, y0, y1)
            if not blok:
                continue
            boshi, oxiri = blok
            quti = fitz.Rect(chap, max(y0, boshi), ong, min(oxiri + 8, y1))
            if kerak and not (kerak & _belgilar(bet, quti)):
                continue
            quti.x1 = _ong_kengaytir(bet, chap, ong, quti.y0, quti.y1)
            return b_raqam, quti
    return None


def _ochiq_davomi(hujjat, sohalar, chetlar, raqam: int):
    """Bet oxirida uzilib qolgan ochiq savolning davomi keyingi betda.

    Ochiq savolda variant yo'q, shuning uchun «A) topilmadi» qoidasi
    ishlamaydi. Bunday savol bet tagida tugagan bo'lsa va kesimida
    `Javob:` qatori bo'lmasa — qolgani keyingi betning boshida.
    """
    bet_raqami, _ustun, quti, _keng = sohalar[raqam]
    bet = hujjat[bet_raqami]
    if quti.y1 < _kolontitul_chegarasi(hujjat) - 12:
        return None
    if bet_raqami + 1 >= hujjat.page_count:
        return None

    keyingi = hujjat[bet_raqami + 1]
    bandlar = _bosh_bandlar(hujjat, sohalar, chetlar, bet_raqami + 1, 0)
    if not bandlar:
        return None
    y0, y1 = bandlar[0]
    if y0 > 120:                       # bet boshi emas — davomi emas
        return None
    # Yuqoridagi kolontitul (bet sarlavhasi) kesimga tushmasin
    return bet_raqami + 1, fitz.Rect(28, max(52, y0), keyingi.rect.width - 8, y1)


def _toliqlik(matn: str, raqam: int) -> list:
    """Kesimda savolning barcha qismlari bormi — kamchiliklar ro'yxati.

    Piksel tekshiruvi kesilgan matnni ko'rmaydi: chetdagi oq hoshiya
    tufayli «kesilgan» belgisi ishlamaydi. Shuning uchun mazmunni matn
    qatlami bo'yicha tekshiramiz — kartada nima yozilganini bilamiz.
    """
    kam = []
    if not re.search(rf"(^|\s){raqam}\.", matn):
        kam.append("raqam")
    ochiq = "Javob" in matn
    if ochiq:
        for bolak in ("a)", "b)"):
            if not re.search(rf"\b{re.escape(bolak)}", matn):
                kam.append(bolak)
        if matn.count("Javob") < 2:
            kam.append("ikkinchi Javob")
    else:
        yoq = [h for h in "ABCD" if not re.search(rf"\b{h}\)", matn)]
        if len(yoq) > 2:                 # A–F li moslashtirishda B, D bo'lmasligi mumkin
            kam.append("variantlar: " + ",".join(yoq))
    return kam


def _birlashgan_quti(sohalar, raqam, bet_raqami, quti, davom):
    """Bir betdagi davomni asosiy kesim bilan bitta qutiga qo'shadi.

    Jadval ikki ustunga yoyilgan savolda (chapda jadvalning yarmi,
    o'ngda ikkinchi yarmi) ikkita alohida bo'lak chalkash ko'rinadi:
    sarlavha qatori chetidan kesiladi, jadval esa ikkiga bo'linadi.
    Oradagi maydon boshqa savolga tegishli bo'lmasa, bitta keng kesim
    olamiz — kartada savol qog'ozdagidek ko'rinadi.
    """
    d_bet, d_quti = davom
    if d_bet != bet_raqami:
        return None

    keng = fitz.Rect(quti.x0, min(quti.y0, d_quti.y0),
                     max(quti.x1, d_quti.x1), max(quti.y1, d_quti.y1))
    for r, (b, _u, boshqa, _k) in sohalar.items():
        if r == raqam or b != bet_raqami:
            continue
        if keng.intersects(boshqa):
            return None
    return keng


def savol_rasmlari(hujjat, jami: int, dpi: int = 200) -> dict[int, "Image.Image"]:
    """Har savol uchun PDF'dan kesilgan rasm.

    Chegara matn qatlamidan olinadi. Variantlari boshqa ustunga o'tib
    ketgan savollarga davomi qo'shib qo'yiladi.
    """
    from PIL import Image

    chetlar = _ustun_chetlari(hujjat)
    matnlar = _savollar(hujjat, jami)
    sohalar = _kesim_sohalari(hujjat, jami)

    natija: dict[int, Image.Image] = {}
    for raqam, (bet_raqami, ustun, quti, keng_x1) in sohalar.items():
        bet = hujjat[bet_raqami]
        # Savol turi faqat kesim ichidagi matn bo'yicha aniqlanadi:
        # ustun bo'yicha yig'ilgan `matnlar` keyingi savollarning
        # qatorlarini ham qamrab oladi, u yerdagi `Javob:` esa yopiq
        # savolni ochiq deb ko'rsatib qo'yadi. Chizma ichidagi «b) …»
        # yorliqlari uchun ham shu sabab yagona mezon — `Javob:`.
        soha_matni = _soha_matni(bet, quti)
        ochiq = "Javob" in soha_matni

        # Ochiq savolda variant bo'lmaydi — «variant yo'q» davomi bor
        # degani emas. Yopiq savolda esa to'rttadan kam harf topilsa,
        # qolgani boshqa joyda davom etgan.
        davom = None
        keng_kesim = ochiq
        kerak = {"A", "B", "C", "D"} - _belgilar(bet, quti)

        # Ochiq savol ikki bo'lakli: a) va b). Kesimda ikkalasi ham
        # bo'lishi shart — b) keyingi betga o'tib ketgan bo'lsa, savol
        # yarim ko'rinadi va o'quvchi ikkinchi topshiriqni ko'rmaydi.
        toliq = "Javob" in soha_matni and re.search(r"\bb\)", soha_matni)
        if ochiq and not toliq:
            davom = _ochiq_davomi(hujjat, sohalar, chetlar, raqam)
        elif not ochiq and kerak:
            # Kesimda birorta ham variant harfi yo'q va savol bet
            # tagida uzilgan bo'lsa — bu ochiq savolning boshi bo'lishi
            # mumkin. Avval keyingi bet boshiga qaraymiz: u yerda
            # `Javob:` bo'lsa, savol ochiq deb qabul qilinadi.
            if len(kerak) == 4:
                nomzod = _ochiq_davomi(hujjat, sohalar, chetlar, raqam)
                if nomzod is not None:
                    n_bet, n_quti = nomzod
                    n_matn = _soha_matni(hujjat[n_bet], n_quti)
                    if "Javob" in n_matn or re.search(r"\ba\)", n_matn):
                        davom, keng_kesim = nomzod, True
            if davom is None:
                davom = _davom_topish(hujjat, sohalar, chetlar, raqam, kerak)

        asosiy = fitz.Rect(quti)
        if davom is None or keng_kesim:
            asosiy.x1 = max(asosiy.x1, keng_x1)

        if davom is not None:
            birlashgan = _birlashgan_quti(sohalar, raqam, bet_raqami,
                                          asosiy, davom)
            if birlashgan is not None:
                asosiy, davom = birlashgan, None

        bolaklar = [_quti_rasmi(bet, asosiy, dpi)]
        if davom is not None:
            d_bet, d_quti = davom
            bolaklar.append(_quti_rasmi(hujjat[d_bet], d_quti, dpi))

        bolaklar = [_hoshiya_kes(b) for b in bolaklar]
        kenglik = max(b.width for b in bolaklar)
        balandlik = sum(b.height for b in bolaklar) + 12 * (len(bolaklar) - 1)
        birlashgan = Image.new("RGB", (kenglik, balandlik), "white")
        y_joy = 0
        for b in bolaklar:
            birlashgan.paste(b, (0, y_joy))
            y_joy += b.height + 12
        natija[raqam] = birlashgan

        kesim_matni = " ".join([_soha_matni(bet, asosiy)]
                               + ([_soha_matni(hujjat[davom[0]], davom[1])]
                                  if davom else []))
        kam = _toliqlik(kesim_matni, raqam)
        if kam:
            print(f"  ⚠️ {raqam}-savol kartasida yo'q: {', '.join(kam)}")

    return natija


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--slug", required=True)
    p.add_argument("--jami", type=int, default=45)
    p.add_argument("--rejim", choices=("rasm", "chizma"), default="rasm",
                   help="rasm — PDF'dan kesiladi (jadval/chizma saqlanadi); "
                        "chizma — matndan qayta chiziladi")
    p.add_argument("--dpi", type=int, default=200)
    a = p.parse_args()

    hujjat = fitz.open(a.pdf)
    savollar = _savollar(hujjat, a.jami)
    print(f"Topilgan savollar: {len(savollar)}/{a.jami}")
    yoq = [n for n in range(1, a.jami + 1) if n not in savollar]
    if yoq:
        print(f"⚠️ Topilmadi: {yoq}")

    # Matn qatlami yo'q PDF (skanerlangan) shu vosita bilan kesilmaydi.
    # Bunday holda eski rasmlarni O'CHIRMAYMIZ: ular boshqa vosita
    # (`pdf_kesish`) bilan tayyorlangan bo'lishi mumkin — noto'g'ri
    # buyruq butun mockni yo'q qilib qo'ymasin.
    if not savollar:
        sys.exit("Bu PDF'da matn qatlami yo'q — `tools.mocktest.pdf_kesish` "
                 "ishlating. Mavjud rasmlar o'chirilmadi.")

    chiqish = CHIQISH_ILDIZ / a.slug
    chiqish.mkdir(parents=True, exist_ok=True)
    for eski in chiqish.glob("*.png"):
        eski.unlink()

    yozildi = 0
    if a.rejim == "rasm":
        for raqam, rasm in sorted(savol_rasmlari(hujjat, a.jami, a.dpi).items()):
            rasm.save(chiqish / f"{raqam:02d}.png", optimize=True)
            yozildi += 1
    else:
        for raqam in sorted(savollar):
            savol, variantlar = _savol_va_variantlar(savollar[raqam], raqam)
            if not savol:
                continue
            png = latex_render.render_test_card_png(f"{raqam}. {savol}", variantlar)
            if not png:
                print(f"  ! {raqam}-savol kartasi chizilmadi")
                continue
            (chiqish / f"{raqam:02d}.png").write_bytes(png)
            yozildi += 1

    print(f"\n✅ {yozildi} ta karta: {chiqish}")
    hujjat.close()


if __name__ == "__main__":
    main()
