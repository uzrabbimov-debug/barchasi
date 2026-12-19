"""Savol chizmasini bet hududini kesib oladi.

Nega xref bo'yicha emas: INOVAda bitta chizma ko'pincha bir nechta
mayda rasmdan yig'ilgan (magnit maydon belgilari, o'q boshlari,
nuqta harflari). Ularni alohida-alohida olish chizmani parchalaydi,
o'lcham bo'yicha filtrlash esa haqiqiy chizmani bezak deb tashlaydi.

Shuning uchun savol matni qatorlari orasidagi bo'sh yo'lak topiladi
va u yerda grafik element bo'lsa — o'sha hudud butunligicha, 300 DPI
da kesib olinadi. Shunda chizmaning hech bir qismi kesilmaydi.
"""
from __future__ import annotations

import fitz

# Chizma hududi shu balandlikdan past bo'lsa — bu satrlar orasidagi
# oddiy bo'shliq, chizma emas. Chegara past: magnit maydon belgilari
# (23 pt) va gorizontal chizmalar (prujina, brusok) ham chizma bo'ladi,
# yo'lakda grafik element borligi baribir talab qilinadi.
ENG_PAST = 17.0
# Bet ustunlari (pt): chap va o'ng matn maydoni.
USTUNLAR = {"chap": (24.0, 300.0), "ong": (302.0, 578.0)}
# Kesishda chizma atrofida qoldiriladi — chekka belgilar kesilmasin.
# 3 pt yetarli emas edi: `5` va `R` kabi yorliqlar chegaraga tegib
# turardi. Tight crop taqiqlanadi, minimal xavfsiz yostiq 6 pt.
YOSTIQ = 6.0
# Manba beti 450 DPI da render qilinadi: chizma yorliqlari (`t, s`,
# `v, m/s`) betda haqiqiy matn sifatida turadi va yuqori zichlikda
# aniq chiqadi. 300 DPI da ular yumshoq ko'rinardi.
DPI = 450


def _grafik_elementlar(bet: fitz.Page) -> list[fitz.Rect]:
    """Betdagi barcha grafik elementlar: rasm ham, vektor chiziq ham."""
    qutilar = []
    for tasvir in bet.get_images(full=True):
        joylar = list(bet.get_image_rects(tasvir[0]))
        # Bir xil rasm betda uch va undan ko'p marta takrorlansa — bu
        # bezak: INOVAda savol raqami ustunning boshida kichik rasm
        # sifatida chizilgan va u chizma deb o'qilardi.
        if len(joylar) >= 3:
            continue
        qutilar += joylar
    for chizma in bet.get_drawings():
        quti = fitz.Rect(chizma["rect"])
        if not (quti.is_empty or quti.is_infinite):
            qutilar.append(quti)
    return qutilar


def _harflarsiz(elementlar: list[fitz.Rect], bet: fitz.Page) -> list[fitz.Rect]:
    """Matn ustidagi vektor konturlarni grafik ro'yxatdan chiqaradi.

    `get_drawings()` harflarning o'z konturini ham qaytaradi: ustun
    boshidagi sarlavha («7. Gapni to'g'ri...») chizma deb o'qilib,
    soxta hudud hosil qilgan edi. Raster rasm hech qachon tashlanmaydi
    — chizma ichidagi yorliq matni uni yo'qotib qo'ymasin. Vektor
    element esa matn qatorlari bilan yarmidan ko'p qoplansa, u chizma
    emas, matnning o'zi.
    """
    rasterlar = []
    for tasvir in bet.get_images(full=True):
        rasterlar += [fitz.Rect(q) for q in bet.get_image_rects(tasvir[0])]
    qatorlar = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") == 0:
            qatorlar += [fitz.Rect(q["bbox"]) for q in blok["lines"]]

    natija = []
    for element in elementlar:
        if any(element in r or (element & r).get_area()
               > element.get_area() * 0.9 for r in rasterlar):
            natija.append(element)
            continue
        maydon = max(element.get_area(), 1e-6)
        matnda = sum((element & q).get_area() for q in qatorlar)
        if matnda < maydon * 0.5:
            natija.append(element)
    return natija


def _matn_qatorlari(bet: fitz.Page, ustun: tuple[float, float]) -> list[fitz.Rect]:
    qatorlar = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            quti = fitz.Rect(qator["bbox"])
            if ustun[0] - 6 <= quti.x0 < ustun[1]:
                qatorlar.append(quti)
    qatorlar.sort(key=lambda q: q.y0)
    return qatorlar


# Chizma yorlig'i qisqa bo'ladi (`5`, `A`, `R`, `ω`, `v₀`). Undan
# kengroq matn — savolning o'z matni, hududga qo'shilmaydi.
ENG_KENG_YORLIQ = 46.0


def _yorliqlar_bilan(bet: fitz.Page, quti: fitz.Rect,
                     savol_qatorlari: list[fitz.Rect],
                     yolak: fitz.Rect) -> fitz.Rect:
    """Chizmaga tegishli qisqa matn yorliqlarini hududga qo'shadi.

    Yorliq PDFda alohida matn obyekti bo'lishi mumkin va grafik
    elementlar konvertidan tashqarida qoladi — shunda `5` yoki `R`
    kesilib ketadi. Bu yerda hudud yorliqlar to'xtaguncha kengayadi.
    """
    savol_qutilari = [fitz.Rect(q) for q in savol_qatorlari]
    for _ in range(4):  # kengayish yangi yorliqni ochishi mumkin
        kengaydi = False
        for blok in bet.get_text("dict")["blocks"]:
            if blok.get("type") != 0:
                continue
            for qator in blok["lines"]:
                matn = "".join(s["text"] for s in qator["spans"]).strip()
                if not matn:
                    continue
                yorliq = fitz.Rect(qator["bbox"])
                if yorliq.width > ENG_KENG_YORLIQ:
                    continue  # savol matni, yorliq emas
                if any(yorliq.intersects(s) for s in savol_qutilari):
                    continue
                # Yorliq shu yo'lakning o'zida bo'lsin: aks holda
                # kengayish zanjiri butun ustunni yutib yuboradi.
                if not yolak.contains(fitz.Point(yorliq.x0, yorliq.y0 + 1)):
                    continue
                if not yorliq.intersects(quti) or quti.contains(yorliq):
                    continue
                quti |= yorliq
                kengaydi = True
        if not kengaydi:
            break
    return quti


def chizma_hududlari(bet: fitz.Page, ustun_nomi: str,
                     ydan: float, ygacha: float) -> list[fitz.Rect]:
    """Ustunning berilgan oralig'idagi chizma hududlarini qaytaradi."""
    ustun = USTUNLAR[ustun_nomi]
    qatorlar = [q for q in _matn_qatorlari(bet, ustun)
                if q.y1 > ydan and q.y0 < ygacha]
    elementlar = _harflarsiz(_grafik_elementlar(bet), bet)

    # Matn qatorlari orasidagi bo'sh yo'laklar.
    chegaralar = [ydan] + [q.y1 for q in qatorlar] + [ygacha]
    boshlari = [ydan] + [q.y0 for q in qatorlar] + [ygacha]
    hududlar = []
    for i in range(len(qatorlar) + 1):
        yuqori = chegaralar[i]
        past = boshlari[i + 1] if i + 1 < len(boshlari) else ygacha
        if past - yuqori < ENG_PAST:
            continue
        yolak = fitz.Rect(ustun[0], yuqori, ustun[1], past)
        # Yo'lakka TEGIB turgan har bir element olinadi va hudud uning
        # to'liq o'lchamigacha kengaytiriladi. «50% ichida» sharti
        # chizmaning yo'lakdan chiqib turgan qismini kesib tashlardi.
        # Chizma yo'lakdan bir oz chiqib turishi mumkin (yorliq, o'q
        # boshi) — shuning uchun tekshiruv yo'lagi biroz kengroq.
        keng_yolak = fitz.Rect(ustun[0], yuqori - 2, ustun[1], past + 10)
        # Element yo'lakning ichida bo'lsin: bet bo'yi cho'zilgan
        # ajratuvchi chiziq butun ustunni hududga aylantirib yuboradi.
        # Sinov keng yo'lakda o'tkaziladi — chizmaning yo'lakdan
        # chiqib turgan qismi baribir to'liq olinadi.
        ichkilar = [e for e in elementlar
                    if e.intersects(yolak)
                    and (e & keng_yolak).get_area() > e.get_area() * 0.5]
        if not ichkilar:
            continue
        quti = fitz.Rect(ichkilar[0])
        for e in ichkilar[1:]:
            quti |= e
        # Chizmaga tegishli yorliqlar (`5`, `A`, `R`, `ω`) alohida matn
        # obyekti bo'lishi mumkin va grafik elementlar konvertidan
        # tashqarida qoladi. Ular ham hududga qo'shiladi.
        quti = _yorliqlar_bilan(bet, quti, qatorlar, keng_yolak)
        # Xavfsizlik yostig'i har tomondan. Ustun chegarasidan chiqmaydi,
        # lekin chizmaning o'zi hech qachon kesilmaydi.
        # Yostiq qo'shni savol matnini ichkariga tortmasin: u faqat
        # bo'sh joyni egallaydi. Chizmaning o'zi hech qachon kesilmaydi.
        # Chegara faqat KENG qator (savol matni) bo'yicha olinadi:
        # tor qator — bu chizma yorlig'i, u to'sqinlik emas, aksincha
        # hududga qo'shiladi. Qator yostiq zonasiga bir necha o'ndan
        # punkt kirib tursa ham chegara hisoblanadi, aks holda yostiq
        # savol matnining yarmini kesib crop ichiga olib kirardi.
        keng = [q for q in qatorlar if q.width > ENG_KENG_YORLIQ]
        ustki = max([min(q.y1, quti.y0) for q in keng if q.y0 < quti.y0]
                    or [0.0])
        ostki = min([max(q.y0, quti.y1) for q in keng if q.y1 > quti.y1]
                    or [bet.rect.y1])
        quti.x0 = min(quti.x0, max(ustun[0], quti.x0 - YOSTIQ))
        # Qo'shni matn qatoridan uzoqlashtirishga urinish (`ustki + 1.5`)
        # 11- va 18-savol chizmasini kesib qo'ydi: ular matn qatoriga
        # tegib turadi. Chegara aynan qator tagida.
        quti.y0 = min(quti.y0, max(ustki, quti.y0 - YOSTIQ))
        quti.x1 = max(quti.x1, min(ustun[1], quti.x1 + YOSTIQ))
        quti.y1 = max(quti.y1, min(ostki, quti.y1 + YOSTIQ))
        # Yostiqdan keyin chetga tegib qolgan tor yorliq (`v⃗`, `t₁`)
        # to'liq olinadi — yarim harf chizmani o'qishga xalal beradi.
        for qator in qatorlar:
            if qator.width > ENG_KENG_YORLIQ or not qator.intersects(quti):
                continue
            ulush = (qator & quti).get_area() / max(qator.get_area(), 1e-6)
            if ulush < 0.98 and ustki <= qator.y0 and qator.y1 <= ostki:
                quti |= qator
        if quti.height < ENG_PAST or quti.width < 30:
            continue
        hududlar.append(quti)
    return hududlar


def _manba_sifati(bet: fitz.Page, hudud: fitz.Rect) -> tuple[str, float]:
    """Hududdagi asl rasmlarning haqiqiy zichligini baholaydi.

    Crop 300 DPI da render qilinadi, lekin bu manbaning o'z sifatini
    oshirmaydi: asl rasm past pikselli bo'lsa, natija ham xira chiqadi.
    Shuning uchun asl zichlik alohida o'lchanadi.
    """
    eng_past = None
    for tasvir in bet.get_images(full=True):
        for quti in bet.get_image_rects(tasvir[0]):
            if not quti.intersects(hudud):
                continue
            if (quti & hudud).get_area() < quti.get_area() * 0.5:
                continue
            if quti.width < 1:
                continue
            dpi = tasvir[2] / (quti.width / 72)
            eng_past = dpi if eng_past is None else min(eng_past, dpi)
    if eng_past is None:
        # Hududda raster yo'q — chizma vektor chiziqlardan iborat,
        # ya'ni istalgan zichlikda toza chiqadi.
        return "VECTOR_SOURCE", float(DPI)
    return ("LOW" if eng_past < 150 else "OK"), round(eng_past, 1)


def _chegaradagi_matn(bet: fitz.Page, hudud: fitz.Rect) -> int:
    """Kesish chizig'iga tegib turgan matn bo'laklari soni.

    Chizma labeli (nuqta harfi, birlik, son) crop chetida qolsa,
    yarmi kesilib ketgan bo'lishi mumkin — CROP QA shu signalni oladi.
    """
    soni = 0
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            # Bo'sh qator yorliq emas — u kesilsa ham ma'lumot yo'qolmaydi.
            if not "".join(s["text"] for s in qator["spans"]).strip():
                continue
            quti = fitz.Rect(qator["bbox"])
            if not quti.intersects(hudud):
                continue
            ulush = (quti & hudud).get_area() / max(quti.get_area(), 1e-6)
            # Yarmi kesilgan yorliq: qatorning katta qismi hudud ichida,
            # lekin to'liq emas. Chetidan bir oz tegib turgan qo'shni
            # savol matni (ulush kichik) kesilgan yorliq emas.
            if 0.20 <= ulush < 0.98:
                soni += 1
    return soni


def saqla(bet: fitz.Page, hudud: fitz.Rect, yol,
          chegara_tekshir: bool = True) -> dict:
    """Hududni PNG qilib saqlaydi va metadata qaytaradi."""
    if not yol.exists():
        bet.get_pixmap(clip=hudud, dpi=DPI).save(yol)
    sifat, manba_dpi = _manba_sifati(bet, hudud)
    return {
        "fayl": yol.name,
        # Manbadagi o'lcham punktda — ko'rsatish eni bundan hisoblanadi.
        "source_width_pt": round(hudud.width, 1),
        "source_height_pt": round(hudud.height, 1),
        "en": round(hudud.width, 1),
        "bal": round(hudud.height, 1),
        "bet": bet.number + 1,
        "bbox": [round(v, 1) for v in (hudud.x0, hudud.y0, hudud.x1, hudud.y1)],
        "piksel": [round(hudud.width / 72 * DPI), round(hudud.height / 72 * DPI)],
        "crop_dpi": DPI,
        "source_quality": sifat,
        "source_dpi": manba_dpi,
        # Savol hududida chegara tekshiruvi ma'nosiz: hudud
        # keyingi savol boshida tugaydi va u yerda matn bo'lishi
        # tabiiy. Tekshiruv faqat chizma uchun.
        "chegarada_matn": _chegaradagi_matn(bet, hudud)
        if chegara_tekshir else 0,
        "diagram_mode": "ORIGINAL_CROP",
        "diagram_review_status": "KUTILMOQDA",
    }


def savol_hududi(bet: fitz.Page, ustun_nomi: str,
                 ydan: float, ygacha: float) -> fitz.Rect | None:
    """Savolning butun hududi — matn va chizma birgalikda.

    Matn qatlamidan ishonchli tiklab bo'lmaydigan savollar uchun:
    vektor belgisi (combining arrow) va ustma-ust kasrlar PDF matnida
    tartibsiz keladi, `_{...}` bo'lib o'qiladi va savol ma'nosi
    buziladi. Bunday savol asl ko'rinishida rasm sifatida olinadi.
    """
    ustun = USTUNLAR[ustun_nomi]
    qatorlar = [q for q in _matn_qatorlari(bet, ustun)
                if q.y1 > ydan and q.y0 < ygacha]
    if not qatorlar:
        return None
    quti = fitz.Rect(qatorlar[0])
    for q in qatorlar[1:]:
        quti |= q
    for element in _grafik_elementlar(bet):
        if element.y1 > ydan and element.y0 < ygacha and                 ustun[0] - 6 <= element.x0 < ustun[1]:
            quti |= element
    quti.x0 = max(ustun[0], quti.x0 - YOSTIQ)
    quti.y0 = max(ydan - 1, quti.y0 - YOSTIQ)
    quti.x1 = min(ustun[1], quti.x1 + YOSTIQ)
    quti.y1 = min(ygacha + 1, quti.y1 + YOSTIQ)
    return quti if quti.height > 8 and quti.width > 30 else None
