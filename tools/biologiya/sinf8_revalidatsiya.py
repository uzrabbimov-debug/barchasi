# -*- coding: utf-8 -*-
"""8-sinf 3 savolining 2019-nashr bo'yicha majburiy qayta tekshiruvi.

NEGA MAJBURIY
Q23, Q24, Q25 havolasi 2019-nashrga ishora qiladi, lekin matn
qatlami faqat 2014-nashrda bor edi. 2014 dagi § raqamini 2019 ga
KO'CHIRIB YOZISH taqiqlangan: ikki nashr o'rtasida § raqamlari
siljigan (19 nomdan 17 tasi boshqa raqamda).

Shu sababli har savol 2019 PDF ning O'ZIDAN qidirildi:

    OCR matnidan atama topildi
      -> § chegaralari mundarijadan olindi
      -> sahifa PNG ko'z bilan ko'rildi (bet raqami, sarlavha,
         matn parchasi bir-biriga mos kelishi tekshirildi)

`source_excerpt` — sahifa RASMIDA ko'rilgan matn. OCR xatosi
bo'lgan joyda rasmdagi ko'rinish ustun.

CHEKLOV
`verified_text` to'ldirilmadi: bu — betning butun matni ekspert
tomonidan tasdiqlanishi, bu yerda esa faqat savolga tegishli
parcha tekshirildi. Shu sababli `ocr_status` hamon `OCR_DRAFT`.

    venv/Scripts/python.exe tools/biologiya/sinf8_revalidatsiya.py
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "06_ocr" / "_sinf8_revalidatsiya.json"

KITOB = "drs08a"
NASHR = 2019
KUN = date.today().isoformat()

# Betlar KITOB beti (drs08a uchun PDF beti = kitob beti; bu
# sahifa oyog'idagi raqamlar bo'yicha tekshirildi, ofset = 0).
REVALIDATSIYA = [
    {
        "question_id": "NMT02-Q23",
        "savol": "Odamda oshqozon shilliq qavatining yallig‘lanishi "
                 "kasalligi qanday ataladi? (javob: gastrit)",
        "manbalar": [
            {
                "page": 92, "pdf_page": 92,
                "paragraph": "29-§",
                "paragraph_nom": "Oshqozon-ichak kasalliklari va ularning "
                                 "oldini olish",
                "paragraf_oraliq": "90–94",
                "relation_type": "PRIMARY",
                "boundary_page": False,
                "source_excerpt":
                    "Spirtli ichimliklarni surunkali iste’mol qilish "
                    "oshqozon shilliq qavatining yallig‘lanishi – "
                    "gastritni paydo qiladi. Alkogol ta’sirida jigar "
                    "hujayralari yallig‘lanib, surunkali jigar kasalligi "
                    "– gepatit kelib chiqadi.",
                "region": "matn ustuni, 4-xatboshi («Spirtli ichimliklar "
                          "va chekishning ovqat hazm qilishga ta’siri»)",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "Sahifa PNG ko'rildi: oyoqda «92» raqami bor. Savol "
                    "chalg'ituvchilarining uchtasi ham (gepatit, sirroz, "
                    "pankreatit) AYNAN shu betda uchraydi — bu betning "
                    "manba ekanini kuchli tasdiqlaydi. «rinit» esa nafas "
                    "olish bo'limiga tegishli, ya'ni boshqa §.",
            },
        ],
    },
    {
        "question_id": "NMT02-Q24",
        "savol": "O‘pkasining tiriklik sig‘imi 3500 ml ga teng bo‘lgan "
                 "o‘smirning nafas olish sistemasi haqidagi noto‘g‘ri "
                 "fikrni aniqlang. (javob: B)",
        "manbalar": [
            {
                "page": 72, "pdf_page": 72,
                "paragraph": "23-§",
                "paragraph_nom": "Nafas olish organlarining tuzilishi",
                "paragraf_oraliq": "70–73",
                "relation_type": "PRIMARY",
                "boundary_page": False,
                "source_excerpt":
                    "Nafas olishda tashqi qovurg‘alararo va ko‘krak "
                    "diafragmasi muskullari qisqarib, qovurg‘alar "
                    "ko‘tarilishi tufayli ko‘krak qafasi kengayib, undagi "
                    "bosim havo bosimiga nisbatan pasayib ketadi "
                    "(47-rasm).",
                "region": "«Nafas olish harakatlari» kichik sarlavhasidan "
                          "keyingi 2-xatboshi, bet oxiri",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "Bu parcha A variantini to'g'ri deb tasdiqlaydi va B "
                    "variantining («ichki qovurg‘alararo muskullar "
                    "qisqarganda ko‘krak qafasi kengayadi») xato ekanini "
                    "ko'rsatadi.",
            },
            {
                "page": 73, "pdf_page": 73,
                "paragraph": "23-§",
                "paragraph_nom": "Nafas olish organlarining tuzilishi",
                "paragraf_oraliq": "70–73",
                "relation_type": "SUPPORTING",
                "boundary_page": False,
                "source_excerpt":
                    "…qovurg‘alararo muskullari qisqaradi. Qovurg‘alar "
                    "pastga tortilib, diafragma pardasi qorin bo‘shlig‘iga "
                    "osilib tushadi. Ko‘krak qafasining hajmi kichrayib, "
                    "undagi bosim atmosfera bosimidan yuqori bo‘lib "
                    "qoladi.",
                "region": "47-rasm ostidagi birinchi xatboshi",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "Nafas chiqarish yarmi — C va D variantlarining "
                    "manbasi. 47-rasm ham shu betda (a — nafas olish, "
                    "b, d — nafas chiqarish).",
            },
            {
                "page": 74, "pdf_page": 74,
                "paragraph": "24-§",
                "paragraph_nom": "O‘pkalar va to‘qimalarda gazlar "
                                 "almashinuvi",
                "paragraf_oraliq": "74–76",
                "relation_type": "BOUNDARY_PAGE",
                "boundary_page": True,
                "source_excerpt":
                    "Odatda, o‘pkaning tiriklik sig‘imi 3500 ml ga teng "
                    "bo‘ladi.",
                "region": "24-§ sarlavhasidan keyingi «O‘pkalarning "
                          "tiriklik sig‘imi» kichik bo'limi",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "24-§ AYNAN shu betning o'rtasidan boshlanadi, ya'ni "
                    "bet 23-§ va 24-§ o'rtasida. Savoldagi «3500 ml» "
                    "raqami shu yerdan; lekin savolning mazmuni nafas "
                    "olish mexanikasi, u 23-§ da. Shuning uchun bitta § "
                    "majburan primary qilib yozilmadi.",
            },
        ],
    },
    {
        "question_id": "NMT02-Q25",
        "savol": "Rasmda odam skeletining tarkibiy qismi berilgan. 2 "
                 "raqami bilan ko‘rsatilgan suyakka xos xususiyatlar… "
                 "(javob: A)",
        "manbalar": [
            {
                "page": 31, "pdf_page": 31,
                "paragraph": "10-§",
                "paragraph_nom": "Suyaklarning tuzilishi va o‘sishi",
                "paragraf_oraliq": "31–32",
                "relation_type": "PRIMARY",
                "boundary_page": True,
                "source_excerpt":
                    "Naysimon suyaklar, o‘z navbatida, 2 xil bo‘ladi: uzun "
                    "naysimon suyaklar (yelka, bilak, tirsak, son, boldir "
                    "suyaklari)… Naysimon suyaklarning kovagi yog‘simon "
                    "sariq ilik bilan, ko‘migidagi g‘ovak moddasi oralig‘i "
                    "esa qizil ilik bilan to‘lgan bo‘ladi.",
                "region": "10-§ sarlavhasi bet boshida; «Suyaklarning "
                          "tuzilishi» kichik bo'limi",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "10-§ bet boshidan boshlanadi (bet oyog'ida «31»). "
                    "Parcha C variantining nega xato ekanini ko'rsatadi: "
                    "C da sariq va qizil ilik o'rni almashtirilgan.",
            },
            {
                "page": 32, "pdf_page": 32,
                "paragraph": "10-§",
                "paragraph_nom": "Suyaklarning tuzilishi va o‘sishi",
                "paragraf_oraliq": "31–32",
                "relation_type": "SUPPORTING",
                "boundary_page": False,
                "source_excerpt":
                    "Suyaklarning kimyoviy tarkibi. …Anorganik "
                    "moddalarning asosiy qismini suyaklarni qattiq "
                    "qiladigan kalsiy karbonat va kalsiy fosfat tuzlari "
                    "tashkil etadi.",
                "region": "«Suyaklarning kimyoviy tarkibi» kichik bo'limi",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "A variantidagi «kalsiy karbonat va kalsiy fosfat» "
                    "aynan shu yerdan. D variantida ular «organik» deb "
                    "va «kaliy fosfat» deb buzib berilgan.",
            },
            {
                "page": 27, "pdf_page": 27,
                "paragraph": "9-§",
                "paragraph_nom": "Tayanch-harakatlanish sistemasining "
                                 "tuzilishi, funksiyasi va ahamiyati",
                "paragraf_oraliq": "27–30",
                "relation_type": "SUPPORTING",
                "boundary_page": True,
                "source_excerpt":
                    "…bosh, tana, qo‘l va oyoq hamda ularning kamar "
                    "skeletlariga ajratiladi (14-rasm). / 14-rasm. Odam "
                    "tanasi skeleti:",
                "region": "14-rasm — odam skeleti, raqamlangan izohlar",
                "vizual_tasdiq": True,
                "vizual_izoh":
                    "Darslikning skelet rasmi shu betda. LEKIN savoldagi "
                    "rasm darslik rasmining nusxasi ekani ISBOTLANMADI — "
                    "savol o'z chizmasini ishlatgan bo'lishi mumkin. "
                    "Shuning uchun rasm munosabati SUPPORTING, va savol "
                    "IMAGE_LABEL_REVIEW dan o'tmaguncha VERIFIED "
                    "bo'lmaydi.",
            },
        ],
    },
]


def main() -> int:
    yozuv = {
        "kitob": KITOB, "nashr": NASHR,
        "usul": "2019 PDF OCR_DRAFT + sahifa PNG vizual tekshiruvi",
        "tekshirgan": "AGENT — inson ekspert emas",
        "sana": KUN,
        "qoida": "2014-nashr (drs08b) REFERENCE_ONLY; undagi § raqami "
                 "bu yerga ko'chirilmadi.",
        "revalidatsiya": REVALIDATSIYA,
    }
    CHIQISH.write_text(json.dumps(yozuv, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}")
    for r in REVALIDATSIYA:
        print(f"   {r['question_id']}: " + "; ".join(
            f"{m['page']}-bet {m['paragraph']} [{m['relation_type']}]"
            for m in r["manbalar"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
