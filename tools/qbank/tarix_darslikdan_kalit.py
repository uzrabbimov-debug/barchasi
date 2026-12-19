# -*- coding: utf-8 -*-
"""6-sinf test to'plamlariga javob kalitini RASMIY DARSLIKDAN qo'yish.

NEGA. `Milliy Sertifikat testi 6-sinf.pdf`, `…6-sinfdan.pdf` (2 nusxa) va
`MILLIY SERTIFIKAT TESTI. 6-SINF.MOCK.pdf` da savol bor, kalit YO'Q — bu
fayllarda javob umuman belgilanmagan (o'lchandi 05.09.2026: 0 kalit).
Shu sababli 6-sinfning 30 mavzusidan 16 tasi botda bo'sh qolgan edi.

Kalit QAYERDAN. Har bir javob `6-sinf Qadimgi dunyo tarixi. Yangi darslik
kitob.pdf` — ya'ni fanning RASMIY darsligi — matnidan iqtibos bilan
tasdiqlangan. Tasdiq topilmagan savol bu yerga KIRITILMAGAN: taxminiy
javob botda noto'g'ri baholanadi va o'quvchini chalg'itadi.

Ishlatilishi (partiya JSON larini joyida yangilaydi):
    python tools/qbank/tarix_darslikdan_kalit.py <partiya.json> ...
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# {savol matnining boshi: (javob, darslikdagi tasdiq)}
KALITLAR = {
    "manzilgohlardan qaysi biri boshqalariga qaraganda qadimiyroq":
        ("B", "darslik 13-bet: Teshiktosh — neandertal (o'rta paleolit); "
              "18-bet: Machay — mezolit; 15-bet: Altamira — so'nggi paleolit; "
              "Maykop esa bronza davri. Eng qadimgisi Teshiktosh"),
    "Ibodatxona qoldiqlari topilgan manzilgoh qaysi hududda":
        ("C", "darslik 23-bet: «Jarqo'tonda … ibodatxona qoldiqlari … "
              "o'rganilgan»; 22-bet: Jarqo'ton «hozirgi Sherobod yaqinida "
              "(Surxondaryo viloyati)»"),
    "Temir davriga oid to'g'ri mulahozani":
        ("B", "darslik 26-bet, 5-§ «O'rta Osiyo temir asriga o'tish "
              "davrida». Qolgan uchtasi boshqa davrga oid: doimiy turarjoy — "
              "neolit (20-bet), hayvonni qo'lga o'rgatish — mezolit, Nil "
              "vohasi — Qadimgi Misr"),
    "qaysi hududda sun'iy sug'orishga asoslangan dehqonchilik":
        ("C", "darslik 21-bet: «O'rta Osiyo janubida sun'iy sug'orishga "
              "asoslangan dehqonchilik vujudga keldi»"),
    "Mezolit davriga tegishli bo'lgan manzilgohlarni":
        ("C", "darslik 18-bet: «O'rta Osiyodagi mezolit davriga oid "
              "manzilgohlar — Obishir (Farg'ona vodiysi), Qo'shilish "
              "(Toshkent vohasi), Machay (Surxondaryo viloyati)». "
              "Selengur — ilk paleolit, shuning uchun A emas"),
    "Neolit davriga oid bo'lmagam voqeani":
        ("D", "darslik 21-22-bet: «ENEOLIT DAVRIDA INSON: … xom g'ishtni; "
              "ko'p xonali uylarni … yaratdi» — ko'p xonali xom g'isht "
              "uylari neolit emas, eneolit davriga oid"),
    "ikki qismdan iborat bo'lgan qal'a va uning atrofida jamoa":
        ("B", "darslik 22-23-bet: «Jarqo'ton bronza davriga oid shahar "
              "ko'rinishiga ega qal'a bo'lib, uning ichi va atrofida jamoa "
              "a'zolari bo'lmish hunarmand va dehqonlarning uylari "
              "joylashgan»"),
    "Qaysi javobda atamalar o'zaro muvofiq emas":
        ("D", "darslik 10-bet: «Neolit — yangi tosh davri», «Eneolit — "
              "mis-tosh davri». Ya'ni «eneolit – yangi tosh davri» noto'g'ri"),
    # ── 06.09.2026, 6-sinf to'plamlari (MOCK, BMBA 1-5§, TMS testi) ──
    "Quyidagi urushlardan qaysi biri qadimgi dunyo tarixida":
        ("B", "darslik 99-bet: Plateya jangi (mil. avv. 479) — yunon-fors "
              "urushlari; Kosovo, Vena, Levon urushlari qadimgi dunyoga "
              "kirmaydi"),
    "Bu hudud salavkiylar davlati tarkibida":
        ("C", "darslik 129-bet: «Termiz yaqinidagi Amudaryoning o'ng "
              "qirg'og'ida joylashgan Kampirtepa qal'asi … qal'a "
              "Makedoniyalik Aleksandrning Sug'diyonaga yurishlari davrida "
              "Oks – Amudaryodan o'tish joyida qurilgan»"),
    "yirik dengiz bo'yi shahri to'g'ri ko'rsatilgan":
        ("D", "darslik 54-bet: «O'rta Yer dengizi sohilida Tir, Sidon, "
              "Ugarit» — Umma va Uruk Mesopotamiyada, Xersonis Qora dengizda"),
    "Misrda o'rta podsholik hukmronligi davrida sodir":
        ("D", "darslik 32-bet: «O'rta podsholik fir'avnlari … Mil. avv. XVIII "
              "asr oxirida ko'chmanchi giksos qabilalari Misrga hujum qildi»; "
              "Nubiya va Liviyaga yurish esa QADIMGI podsholik davriga oid"),

    "1896-yilda qanday voqea":
        ("A", "darslik 104-bet: «1896-yilda Olimpiya o'yinlari qayta tiklandi»"),
    "Buyuk muzlik davri uchun muhim":
        ("D", "darslik 12-13-bet: muzlik davri odamlarni yangicha iqlim va "
              "turmush tarziga moslashishga majbur qildi"),
    "Mil. avv. 337-yilda Spartadan tashqari":
        ("C", "darslik 102-bet: «Spartadan tashqari barcha yunon shahar-"
              "davlatlarining vakillari Korinfga yig'iladi»"),
    "Hindistonda tabaqalar qanday nomlangan":
        ("D", "darslik 60-bet: «kastalar — qadimgi hindlar … to'rt tabaqaga "
              "ajratilgan edi»"),
    "Uning taklifi bilan dehqonlarning qarzlari":
        ("A", "darslik 96-97-bet: «Solon islohotlari … aristokratiya "
              "demokratiyaga almashtirildi»"),
    "Qaysi davlatda Quyosh, yulduzlar va sayyoralar":
        ("B", "darslik 62-bet: hindlar «quyosh, yulduzlar va sayyoralar "
              "harakatini o'rgangan … yil uzunligini aniqlash»"),
    "Qaysi davlat shaharlarida tabiblarga ta'lim":
        ("D", "darslik 42-bet: «Misr shaharlarida tabiblarga ta'lim beruvchi "
              "maxsus maktablar bo'lgan»"),
    "Qadimgi yunon mifologiyasida mahoratli me'mor":
        ("B", "darslik 108-bet: «Dedal Minos degan podsho uchun labirint "
              "saroyini barpo etgan»"),
    "Qadimgi dunyo tarixida tarixchi bo'lmagan yunon faylasuflarini":
        ("D", "Gerodot(1), Strabon(3), Kvint Kursiy Ruf(8) — tarixchilar; "
              "qolgan faylasuflar: Geraklit, Demokrit, Suqrot, Platon"),
}


def _tekis(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def main(yollar: list[str]) -> int:
    jami = 0
    for y in yollar:
        p = Path(y)
        d = json.loads(p.read_text(encoding="utf-8"))
        n = 0
        for x in d["savollar"]:
            if x.get("answer_key"):
                continue
            m = _tekis(x.get("matn"))
            for bosh, (harf, izoh) in KALITLAR.items():
                if not m.startswith(bosh) and bosh not in m:
                    continue
                if harf not in (x.get("variantlar") or {}):
                    break
                x["answer_key"] = harf
                x["kalit_manbasi"] = "rasmiy darslik"
                x["kalit_izohi"] = izoh
                n += 1
                break
        if n:
            p.write_text(json.dumps(d, ensure_ascii=False, indent=1),
                         encoding="utf-8")
        print(f"{p.name}: {n} ta kalit qo'yildi")
        jami += n
    print("Jami:", jami)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
