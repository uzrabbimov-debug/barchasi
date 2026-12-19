# -*- coding: utf-8 -*-
"""«Fizika milliy sertifikat savollari» (Nurmatov S.) PDF'ini ajratadi.

MANBA. `mavzularboyicha/fizika/Ruziyev Akram Fizika milliy
sertifikat/Fizika kitoblar/Fizika Milliy sertifikat
savollari.-разблокирован.pdf` -- 83 bet, LaTeX'da terilgan, matn
qatlami toza. JAVOB KALITI YO'Q (butun kitob bo'yicha tekshirildi):
har bir javob mustaqil yechib topiladi.

AJRATISH BELGILARI (o'lchangan, taxmin emas):
  * savol boshi -- 12pt, chap chetga chiqib turadi (x < 50);
  * davomi     -- 12pt, x ~ 57.6;
  * variant    -- `A)`..`D)`, alohida qator bo'lagi;
  * bo'lim     -- 14.3pt sarlavha;
  * grafik yorlig'i -- 9.8pt YOKI vektor chizma bbox ichida;
  * suv belgisi -- 62pt; kolontitul -- y < 25; kolonsahifa -- pastda.

NEGA JOYLASHUV BO'YICHA. `get_text()` grafik yorliqlarini savol
matni ichiga aralashtirib yuboradi («... o‘zgarishi tasvirlangan.
0 10 20 30 40 v, m/s t, s A B C») -- bunday matn savol sifatida
yaroqsiz. Yorliqlar chizmaning O'ZIGA tegishli va alohida
saqlanadi: chizmani qayta chizishda aynan shular kerak bo'ladi.

    venv/Scripts/python.exe tools/qbank/nurmatov_ajrat.py --sanoq
    venv/Scripts/python.exe tools/qbank/nurmatov_ajrat.py --bet 2
    venv/Scripts/python.exe tools/qbank/nurmatov_ajrat.py --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
MANBA = (ILDIZ / "mavzularboyicha" / "fizika"
         / "Ruziyev Akram Fizika milliy sertifikat" / "Fizika kitoblar"
         / "Fizika Milliy sertifikat savollari.-разблокирован.pdf")
CHIQISH = ILDIZ / "tasks" / "nurmatov" / "xom_savollar.json"

MANBA_NOMI = "Nurmatov S. - Fizika milliy sertifikat savollari"

# Mundarijadagi bo'lim nomlari -- 14.3pt sarlavha sifatida uchraydi.
BOLIMLAR = {
    "Kinematika", "Dinamika", "Saqlanish qonunlari", "Statika",
    "Bosim. Gidro va aerodinamika",
    "Mexanik tebranishlar va to‘lqinlar", "Molekulyar fizika",
    "Termodinamika", "Elektrostatika",
    "O‘zgarmas tok qonunlari. Turli muhitlarda elektr toki",
    "Elektromagnetizm", "Optika va yorug‘likni to‘lqin xossalari",
    "Nisbiylik nazariyasi va kvant fizikasi",
    "Atom va yadro fizikasi", "33-35 -savollar", "Ochiq savollar",
}

SAVOL_BOSHI = re.compile(r"^(\d{1,3})\s+(\S.*)$", re.S)
# «33-35 -savollar» moslashtirish bo'limida variantlar A-F.
VARIANT = re.compile(r"^([A-F])\)\s*(.*)$", re.S)
# Kasr yoki izotop belgisi bilan boshlangan savolda raqam YOLG'IZ
# qatorda qoladi (49-bet 8-savol, 65-bet 3- va 10-savol, 68-bet).
YOLGIZ_RAQAM = re.compile(r"^(\d{1,3})$")
KOLONTITUL = ("Fizika milliy sertifikat savollari", "Nurmatov Sohibjon",
              "@IDEAL_MATH")
# Kolonsahifa qoidasi YO'Q: bu kitobda sahifa raqami matn qatlamiga
# tushmaydi (o'lchandi -- y>700 da birorta yolg'iz raqam topilmadi).
# Bunday qoida 69-bet pastidagi «17» blok boshini o'chirib yuborgan edi.
# Futer ikki bo'lakda chiqadi: «Pop tumani ... 9-maktab» va telefon.
FUTER = ("Pop tumani",)
TELEFON = re.compile(r"^\+?9{0,2}8?9\d[\d\s]{6,}$")

CHAP_CHET = 50.0        # savol raqami shu chizidan chapda boshlanadi
# «33-35 -savollar» -- MOSLASHTIRISH bloklari: bitta umumiy shart va
# grafik, keyin 3 ta kichik topshiriq, hammasi BITTA A-F ro'yxatini
# bo'lishadi. Blok boshi x~42, kichik topshiriq x~69..75, davomi esa
# x=64.0 yoki 89.7 -- shuning uchun oraliq tor olingan (o'lchandi:
# 64.0 dagi «424 C temperaturali...» qatori savol emas).
MOSLASH_BOLIM = "33-35 -savollar"
MOSLASH_ORALIQ = (66.0, 80.0)
KICHIK_SHRIFT = 11.0    # undan kichigi -- grafik yorlig'i
TODA_CHETI = 6.0        # yo'llarni bitta chizmaga yig'ish yaqinligi
YORLIQ_CHETI = 18.0     # o'q nomi ramka TASHQARISIDA turadi
YORLIQ_UZUN = 14        # undan uzun matn o'q yorlig'i emas -- savol


def _yaqin(a, b, chet: float) -> bool:
    """Ikki to'rtburchak `chet` masofada tegib turibdimi.

    `Rect.intersects()` ISHLATILMAYDI: u yuzasi nol bo'lgan
    to'rtburchak uchun doim `False` qaytaradi, bu kitobdagi
    grafiklar esa aynan nol qalinlikdagi chiziqlardan iborat
    (2-betdagi to'r chiziqlari: `w=0.0 h=120.7`). Shu sabab
    to'dalar yig'ilmay, chizma bitta egri chiziqqa qisqarib
    qolgan edi. Shu sababdan `|` amali ham ishlatilmaydi -- u
    ham bo'sh to'rtburchakni e'tiborsiz qoldiradi; birlashma
    `_qamrov()` da qo'lda hisoblanadi.
    """
    return (a[0] - chet <= b[2] and b[0] - chet <= a[2]
            and a[1] - chet <= b[3] and b[1] - chet <= a[3])


def _qamrov(a, b):
    """Ikki to'rtburchakni qamrab oluvchi to'rtburchak."""
    return (min(a[0], b[0]), min(a[1], b[1]),
            max(a[2], b[2]), max(a[3], b[3]))


def _yorliq(q, quti):
    """Chizma yorlig'i yoki indeks bo'lagi -- joyi bilan saqlanadi."""
    return {"matn": q["matn"], "x": round(q["bbox"][0], 1),
            "y": round(q["bbox"][1], 1),
            "olcham": round(q["olcham"], 1), "quti": quti}


def _chizma_qutilar(bet) -> list:
    """Vektor yo'llarni tegib turgan to'dalarga birlashtiradi.

    Har to'da -- bitta grafik yoki sxema.
    """
    qutilar = []          # [quti, shu to'dadagi yo'llar soni]
    for y in bet.get_drawings():
        r = tuple(fitz.Rect(y["rect"]))
        if r[2] - r[0] > bet.rect.width - 40:
            continue            # kolontitul ostidagi ajratuvchi chiziq
        qutilar.append([r, 1])

    ozgardi = True
    while ozgardi:
        ozgardi = False
        for i in range(len(qutilar)):
            for j in range(i + 1, len(qutilar)):
                if _yaqin(qutilar[i][0], qutilar[j][0], TODA_CHETI):
                    qutilar[i] = [_qamrov(qutilar[i][0], qutilar[j][0]),
                                  qutilar[i][1] + qutilar[j][1]]
                    del qutilar[j]
                    ozgardi = True
                    break
            if ozgardi:
                break
    # Kasr chizig'i (1 yo'l) yoki vektor ustidagi strelka (2 yo'l)
    # chizma emas. O'lcham sharti IKKI TOMONGA emas, BIRIGA
    # qo'yiladi: 5-betdagi erkin tushish chizmasi tik va tor (eni
    # atigi 18 pt), «eni>25 va bo'yi>25» sharti uni tashlab
    # yuborgan, natijada yorliqlari savol matniga tushgan edi.
    return [q for q, n in qutilar
            if n >= 3 and max(q[2] - q[0], q[3] - q[1]) > 25]


def _qatorlar(bet):
    """Betdagi matn qatorlari: (y, x0, x1, olcham, matn)."""
    top = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok["type"] != 0:
            continue
        for q in blok["lines"]:
            matn = "".join(s["text"] for s in q["spans"]).strip()
            if not matn:
                continue
            olcham = max(s["size"] for s in q["spans"])
            b = q["bbox"]
            top.append({"y": b[1], "x0": b[0], "x1": b[2],
                        "olcham": olcham, "matn": matn,
                        "bbox": tuple(b)})
    top.sort(key=lambda r: (round(r["y"], 1), r["x0"]))
    return top


def _keraksiz(q, balandlik) -> bool:
    """Suv belgisi, kolontitul, kolonsahifa, futer."""
    if q["olcham"] > 40:
        return True
    if q["y"] < 25 and q["matn"] in KOLONTITUL:
        return True
    if q["matn"].startswith(FUTER):
        return True
    if TELEFON.match(q["matn"]) and q["y"] > balandlik - 60:
        return True
    return False


def bet_ajrat(bet, joriy_bolim, joriy=None):
    """Bitta betdan savollarni ajratadi. Qaytadi: (savollar, bolim).

    IKKI BOSQICH. Avval savol boshlari topiladi, keyin qolgan
    qatorlar y bo'yicha taqsimlanadi. Bir bosqichli oqim yaramaydi:
    izotop belgisi `²⁰⁹₈₄Po` da massa soni savol
    raqamidan 1,3 pt YUQORIDA turadi, ya'ni saralashda savol
    boshidan OLDIN keladi va oldingi savolga yopishib qolardi.
    """
    kelgan = joriy        # oldingi betdan davom etayotgan savol
    qutilar = _chizma_qutilar(bet)
    qatorlar = [q for q in _qatorlar(bet)
                if not _keraksiz(q, bet.rect.height)]

    # --- 1-bosqich: bo'lim sarlavhasi va savol boshlari ---
    boshlar = []          # (qator indeksi, savol raqami, qoldiq matn)
    # `bolim1` -- 1-bosqichning O'Z hisobi. `joriy_bolim` ga tegilmaydi:
    # u 2-bosqichga betning KIRISH holati bo'lib yetib borishi kerak.
    bolim1 = joriy_bolim
    for i, q in enumerate(qatorlar):
        if q["olcham"] > 13 and q["matn"] in BOLIMLAR:
            boshlar.append((i, None, q["matn"]))
            bolim1 = q["matn"]
            continue
        if q["olcham"] < KICHIK_SHRIFT:
            continue
        chap = q["x0"] < CHAP_CHET
        if not chap and bolim1 == MOSLASH_BOLIM:
            chap = MOSLASH_ORALIQ[0] <= q["x0"] <= MOSLASH_ORALIQ[1]
        if not chap:
            continue
        m = YOLGIZ_RAQAM.match(q["matn"])
        if m:
            # Raqam yolg'iz turibdi: matn qo'shni ustunda yoki
            # keyingi qatorda (kasr, izotop belgisi bilan boshlangan).
            boshlar.append((i, int(m.group(1)), ""))
            continue
        m = SAVOL_BOSHI.match(q["matn"])
        if m:
            boshlar.append((i, int(m.group(1)), m.group(2).strip()))

    savollar = []
    # `joriy` OLDINGI betdan kelishi mumkin: savol bet oxirida
    # boshlanib, chizmasi va variantlari keyingi betda bo'ladi
    # (4-bet 31-savol, 8-bet 28-savol...). Har betda nolga
    # qaytarilsa, ular variantsiz qolardi -- 29 ta savolda.
    chegara = {i: n for i, n, _ in boshlar}

    # --- 2-bosqich: qatorlarni taqsimlash ---
    for i, q in enumerate(qatorlar):
        matn = q["matn"]

        if i in chegara:
            n = chegara[i]
            if n is None:                       # bo'lim sarlavhasi
                joriy_bolim = matn
                continue
            bosh = next(b for b in boshlar if b[0] == i)[2]
            blok_boshi = (joriy_bolim == MOSLASH_BOLIM
                          and q["x0"] < CHAP_CHET)
            joriy = {"raqam": n, "bolim": joriy_bolim,
                     "bet": bet.number + 1,
                     "matn": [bosh] if bosh else [],
                     "variantlar": [], "chizma_yorliq": [],
                     "belgi": [], "y0": q["y"],
                     "blok_boshi": blok_boshi}
            savollar.append(joriy)
            continue

        if joriy is None:
            continue

        # Chizma yonidagi kichik shrift -- o'q raqami. Chizmadan
        # UZOQDAGI kichik shrift esa indeks/daraja (izotopning massa
        # soni), u matnga tegishli va YO'QOTILMAYDI.
        yaqin = next((k for k, r in enumerate(qutilar)
                      if _yaqin(r, q["bbox"], YORLIQ_CHETI)), None)
        if q["olcham"] < KICHIK_SHRIFT:
            if yaqin is not None:
                joriy["chizma_yorliq"].append(_yorliq(q, yaqin))
            else:
                joriy["belgi"].append(_yorliq(q, None))
            continue

        m = VARIANT.match(matn)
        if m:
            # LUG'AT EMAS, RO'YXAT: manbada takror harf uchraydi
            # (19-bet 24-savol «A, C, C, D»; 67-bet 27-savol
            # «A, B, C, B»). Lug'at ikkinchisini jimgina yutib,
            # variantni YO'QOTAR edi. Tartib ham manbadagicha
            # qoladi -- 7-band bo'yicha variantlar surilmaydi.
            joriy["variantlar"].append(
                {"harf": m.group(1), "matn": m.group(2).strip()})
            continue

        # O'q nomi («v, m/s», «t, s») 12pt bo'lib ramka tashqarisida
        # turadi. Uzun matn hech qachon yorliq emas -- aks holda
        # chizma tagidagi savol matni yutilardi.
        if yaqin is not None and len(matn) <= YORLIQ_UZUN:
            joriy["chizma_yorliq"].append(_yorliq(q, yaqin))
            continue

        joriy["matn"].append(matn)

    # Chizmalarni y bo'yicha savolga biriktirish
    # Chizmani savolga biriktirish. Betning YUQORISIDAGI chizma
    # oldingi betdan davom etayotgan savolga tegishli (4-bet
    # 31-savolning rasmi 5-betda).
    for r in qutilar:
        oldingi = [s for s in savollar if s["y0"] <= r[1] + 4]
        egasi = oldingi[-1] if oldingi else kelgan
        if egasi is not None:
            egasi.setdefault("chizma_quti", []).append(
                [round(v, 1) for v in r])

    return savollar, joriy_bolim, joriy


def _moslash_bloklarini_yig(savollar) -> None:
    """Moslashtirish blokidagi umumiy shart va A-F ro'yxatini ulashadi.

    Blokda variantlar bir marta, o'ng ustunda beriladi va UCHALA
    kichik topshiriqqa tegishli. Oqim ularni y bo'yicha bo'lib
    yuborar edi (13-savolga A,B; 14-ga C; 15-ga D; 16-ga E,F).
    Blok boshi -- x chap chetdagi element; keyingi blok boshigacha
    bo'lganlar shu blokka kiradi.
    """
    blok = None
    for s in savollar:
        if s["bolim"] != MOSLASH_BOLIM:
            blok = None
            continue
        if s.get("blok_boshi"):
            blok = s
            s["umumiy_shart"] = s["matn"]
            continue
        if blok is None:
            continue
        blok["variantlar"].extend(s["variantlar"])
        s["variantlar"] = []
        s["blok"] = blok["raqam"]
    # Ikkinchi o'tish: yig'ilgan ro'yxatni a'zolarga tarqatish
    blok = None
    for s in savollar:
        if s["bolim"] != MOSLASH_BOLIM:
            continue
        if s.get("blok_boshi"):
            blok = s
        elif blok is not None:
            s["variantlar"] = list(blok["variantlar"])
            s["umumiy_shart"] = blok["matn"]
            s["chizma_quti"] = blok.get("chizma_quti", [])
            s["chizma_yorliq"] = blok["chizma_yorliq"]


ILDIZ_BOLAK = re.compile(r"√\s*√|\s√\s|√\s*$")


def nuqsonlarni_belgila(savollar) -> None:
    """Har savolga `nuqson` ro'yxatini qo'yadi (25-band).

    Nuqson TUZATILMAYDI -- 27-band bo'yicha manba matni qayta
    yozilmaydi, taxmin ham qilinmaydi. Faqat belgilanadi, keyin
    qo'lda ko'riladi.
    """
    for s in savollar:
        n = []
        harflar = _harflar(s)
        if len(harflar) != len(set(harflar)):
            n.append("takror_harf")          # manba xatosi
        if not s["variantlar"] and s["bolim"] != "Ochiq savollar":
            n.append("variantsiz")           # manbada variant yo'q
        if ILDIZ_BOLAK.search(s["matn"]):
            # Ildiz belgisi PDF'da alohida bo'lak bo'lib turadi va
            # ostidagi son bilan bog'lanmaydi: «... (m) √ √ 2 2».
            # Qaysi son qaysi ildiz ostida ekanini TAXMIN qilib
            # bo'lmaydi -- joyi bo'yicha qo'lda tiklanadi.
            n.append("ildiz_bolakli")
        if s.get("belgi"):
            n.append("indeks_bolakli")       # izotop massa soni h.k.
        if n:
            s["nuqson"] = n


def _harflar(s) -> list:
    return [v["harf"] for v in s["variantlar"]]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bet", type=int, default=None)
    p.add_argument("--sanoq", action="store_true")
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    d = fitz.open(MANBA)
    hammasi = []
    bolim = "(sarlavhasiz)"
    betlar = ([a.bet - 1] if a.bet
              else range(1, d.page_count))     # 1-bet mundarija
    ochiq = None
    for i in betlar:
        s, bolim, ochiq = bet_ajrat(d[i], bolim, ochiq)
        hammasi.extend(s)

    _moslash_bloklarini_yig(hammasi)
    # Matn shu yerda birlashtiriladi: nuqson belgilash ham, chiqish
    # ham tayyor satr bilan ishlaydi.
    for s in hammasi:
        if not isinstance(s["matn"], str):
            s["matn"] = " ".join(s["matn"])
    nuqsonlarni_belgila(hammasi)

    if a.bet:
        for s in hammasi:
            print("\n--- %d-savol (%s, %d-bet) ---"
                  % (s["raqam"], s["bolim"], s["bet"]))
            print("   MATN:", " ".join(s["matn"])[:200])
            for v in s["variantlar"]:
                print("   %s) %s" % (v["harf"], v["matn"]))
            if s.get("chizma_quti"):
                print("   CHIZMA:", s["chizma_quti"],
                      "yorliq:", len(s["chizma_yorliq"]))
        return 0

    tolliq = [s for s in hammasi if len(s["variantlar"]) == 4]
    chala = [s for s in hammasi if 0 < len(s["variantlar"]) < 4]
    variantsiz = [s for s in hammasi if not s["variantlar"]]
    chizmali = [s for s in hammasi if s.get("chizma_quti")]

    print("ajratilgan savol:      %d" % len(hammasi))
    print("  4 variantli (yopiq): %d" % len(tolliq))
    print("  chala variantli:     %d" % len(chala))
    print("  variantsiz (ochiq):  %d" % len(variantsiz))
    print("  chizmasi bor:        %d" % len(chizmali))
    print("\nbo'limlar bo'yicha:")
    hisob = {}
    for s in hammasi:
        hisob[s["bolim"]] = hisob.get(s["bolim"], 0) + 1
    for k, v in hisob.items():
        print("   %-56s %4d" % (k[:56], v))
    if chala:
        print("\nCHALA VARIANTLI (qo'lda ko'rish kerak):")
        for s in chala[:15]:
            print("   %d-bet %3d-savol: %s"
                  % (s["bet"], s["raqam"], _harflar(s)))
    takror = [s for s in hammasi
              if len(_harflar(s)) != len(set(_harflar(s)))]
    if takror:
        print("\nTAKROR HARFLI (manbadagi xato -- TUZATILMAYDI, "
              "faqat belgilanadi):")
        for s in takror:
            print("   %d-bet %3d-savol: %s"
                  % (s["bet"], s["raqam"], _harflar(s)))

    if a.yoz:
        CHIQISH.parent.mkdir(parents=True, exist_ok=True)
        for s in hammasi:
            s["manba"] = MANBA_NOMI
        CHIQISH.write_text(
            json.dumps(hammasi, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print("\nyozildi: %s" % CHIQISH.relative_to(ILDIZ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
