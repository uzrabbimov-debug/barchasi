# -*- coding: utf-8 -*-
"""Tarix savolini usul turiga biriktirish — nomzod ko'rsatuvchi.

Tuzilma topilmasi (2026-08-22). Tarixda 4938 usul bor, lekin ular
BOG'LIQSIZ 4938 ta variant emas: atigi **20 ta noyob usul nomi** har
qism mavzuga qo'llangan (426 qism mavzu x ~12 tur).

Demak biriktirish ikki mustaqil savolga bo'linadi:

    1. Qaysi QISM MAVZU haqida?   (426 dan bittasi — mazmun bilimi)
    2. Qanday SAVOL TURI?         (20 dan bittasi — savol shaklidan)

Ikkinchisi savolning o'z matnidan ancha ishonchli aniqlanadi ("qaysi
yilda" -> sana, "kim" -> shaxs, "moslashtiring" -> Y-2). Birinchisi esa
mazmunni bilishni talab qiladi va yakuniy qarorni ODAM/AGENT qabul
qiladi — bu modul faqat NOMZOD ko'rsatadi.

QAT'IY: bu modul bazaga yozmaydi va o'zi qaror qabul qilmaydi.
`classify_reason` majburiy bo'lib qolaveradi — nega aynan shu usul.

    python tools/qbank/tarix_usul.py "Qaysi yilda Amir Temur vafot etgan?"
    python tools/qbank/tarix_usul.py --qism 384 "savol matni"
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5

# ── savol turi belgilari ─────────────────────────────────────────
# (usul nomidagi kalit, naqshlar, izoh) — naqsh topilsa shu tur.
# Tartib MUHIM: yuqoridagilar aniqroq (o'ziga xos so'z talab qiladi),
# pastdagilar umumiyroq. Birinchi mos kelgan tur qaytariladi.
#
# Naqshlar apostrofning HAR IKKI shakliga chidamli bo'lishi kerak: manba
# matnida `o'`, `o‘`, `o‗` uchraydi va normallashtirishdan OLDIN ham
# chaqirilishi mumkin.
A = r"['‘’‗ʻ]?"

BELGILAR: list[tuple[str, list[str], str]] = [
    ("Moslashtirish topshirig'i (Y-2)",
     [r"moslashtir", r"mos(lig|lik)ni aniqlang", r"juftlab",
      # «Quyidagi shaxslar va ular bilan bog'liq ma'lumotlar MOS RAVISHDA
      # berilgan javobni toping» — moslashtirish topshirig'ining eng keng
      # tarqalgan ikkinchi shakli (TMS.19-MART #2 da uchradi).
      r"mos ravishda", r"mos keluvchi", r"o[’'`]zaro mos"],
     "moslashtirish so'zi bor"),
    ("Eyler-Venn diagrammasi bilan ishlash",
     [r"eyler", r"venn", r"diagramma"],
     "Eyler-Venn diagrammasi tilga olingan"),
    ("Jadvalli test topshirig'i",
     [r"jadval"],
     "jadval bilan ishlash"),
    ("Xaritada joylashgan o'rni va hududini aniqlang (xaritali topshiriq)",
     [r"xarita", r"harita"],
     "xarita tilga olingan"),
    ("Tarixiy voqealarni mantiqiy davomiylikda to'g'ri qo'yish (izchillik)",
     [r"xronologik", r"ketma-ketlik", r"izchillik",
      r"avval(gi)? sodir", r"oldin bo" + A + r"lgan"],
     "xronologik tartib so'ralgan"),
    ("Yil hisobi: voqea sodir bo'lgan sana/davrni aniqlash",
     [r"qaysi yil", r"necha yil", r"qachon", r"yilda (yuz|sodir|bo)",
      r"sanani aniqlang", r"mil\.?\s*avv", r"yil hisobi", r"asrda"],
     "sana yoki yil so'ralgan"),
    ("Voqealarni bir-biri bilan bog'liqligini aniqlash (sabab-natija)",
     [r"sabab", r"natijasida", r"nega ", r"nima uchun", r"oqibat",
      # "…qaysi jarayon ORTIDA yuz bergan", "…ZAMIRIDA yotgan sabab"
      r"ortida yuz", r"zamirida",
      # "nima MAQSADDA", "qanday MAQSADIDA" — maqsad ham sabab-natija
      # bog'lanishi (rasmiy shablonda alohida tur yo'q).
      r"maqsadda", r"maqsadida", r"maqsadi(ni)? "],
     "sabab, maqsad yoki natija so'ralgan"),
    ("Tarixiy voqeani to'g'ri baholash (ahamiyatini aniqlash)",
     [r"ahamiyat", r"baholang", r"qanday rol", r"o" + A + r"rni(ni)? bahol"],
     "voqeaning ahamiyati so'ralgan"),
    ("Tarixiy voqea va davrlarni taqqoslash hamda farqlash",
     [r"taqqosla", r"farq", r"o" + A + r"xshash", r"umumiy jihat",
      r"nomuvofiq", r"mos kelmaydi", r"bo" + A + r"lmagan"],
     "taqqoslash yoki farqlash so'ralgan"),
    # `\bkim\b` ATAYLAB keng: tarixda "kim" deb boshlangan savol deyarli
    # doim shaxs haqida. U "asos solgan" (davlat tashkil topishi) bilan
    # to'qnashadi, shuning uchun shaxs ro'yxatda YUQORIDA turadi —
    # "Kim ... asos solgan?" savolining o'zagi shaxs, davlat emas.
    ("Tarixiy shaxs va uning faoliyatini bilish",
     [r"\bkim\b", r"qaysi (hukmdor|shaxs|sarkarda|podsho|olim|arbob)",
      r"tomonidan (asos|barpo|qurilgan)", r"davrida hukmronlik",
      r"faoliyati(ni)? ",
      # «Tarixiy SHAXSNI ANIQLANG. 1814-yilda Rossiyaning zodagon
      # oilasida tug'ilgan…» — savolning O'ZAGI shaxs, lekin tavsifda
      # «davlat tuzumi» kabi so'zlar uchraydi va savol noto'g'ri turga
      # tushardi. Topshiriq shakli («shaxsni aniqlang») tavsif ichidagi
      # tasodifiy so'zdan KUCHLIROQ belgi.
      r"shaxsni aniqlang", r"tarixiy shaxs", r"\bshaxsni\b"],
     "tarixiy shaxs so'ralgan"),
    ("Boshqaruv tartiblari va davlat tuzumini bilish",
     [r"boshqaruv", r"davlat tuzum", r"monarxiya", r"respublika tuzum",
      r"hokimiyat tuzilish", r"mahkama"],
     "davlat boshqaruvi so'ralgan"),
    ("Davlatlarning tashkil topishi, atalishi va ularga xos xususiyatlar",
     [r"tashkil top", r"barpo etilgan", r"qaysi davlat", r"davlati?ning nomi",
      r"asos solingan",
      # «Tarixiy DAVLATNI ANIQLANG. …» — shaxs shakli bilan bir xil
      # mantiq: topshiriq shakli tavsifdan kuchliroq belgi.
      r"davlatni aniqlang", r"tarixiy davlat"],
     "davlatning tashkil topishi so'ralgan"),
    ("Ijtimoiy tuzum, yer egaligi shakllari va soliqlarni bilish",
     [r"soliq", r"yer egaligi", r"ijara", r"dehqonchilik munosabat",
      r"ijtimoiy tabaqa", r"qullar"],
     "ijtimoiy-iqtisodiy tuzum so'ralgan"),
    ("Savdo aloqalari, manufaktura va sanoat jamiyatining vujudga kelishini tahlil qilish",
     [r"savdo", r"manufaktura", r"sanoat", r"karvon", r"bozor"],
     "savdo yoki sanoat so'ralgan"),
    ("Madaniy jarayon va yodgorlikni bilish",
     [r"yodgorlik", r"madaniyat", r"me" + A + r"mor", r"asar", r"kitob",
      r"masjid", r"madrasa", r"ansambl", r"majmua", r"maqbara", r"minora",
      r"obida", r"haykal", r"qal" + A + r"a", r"ibodatxona", r"rasadxona"],
     "madaniyat yoki yodgorlik so'ralgan"),
    ("Sivilizatsiya taraqqiyotiga qo'shilgan hissani tahlil qilish va baholash",
     [r"hissa", r"sivilizatsiya", r"taraqqiyotiga ta" + A + r"sir"],
     "sivilizatsiyaga qo'shilgan hissa so'ralgan"),
    ("Turli madaniy jarayonlarni o'zaro qiyoslash va xulosa chiqarish",
     [r"madaniy jarayon", r"qiyosla"],
     "madaniy jarayonlarni qiyoslash"),
    # Eng umumiy tur — hech bir naqsh mos kelmasa shu qoladi.
    ("Tarixiy voqea va jarayonni bilish (faktni eslab qolish)",
     [],
     "aniq belgi topilmadi — umumiy fakt savoli"),
]


def tur_aniqla(savol: str) -> tuple[str, str]:
    """(usul nomi, sabab). Hech qachon bo'sh qaytarmaydi."""
    past = (savol or "").lower()
    for nom, naqshlar, izoh in BELGILAR:
        for n in naqshlar:
            if re.search(n, past):
                return nom, izoh
    return BELGILAR[-1][0], BELGILAR[-1][2]


# ── qism mavzu nomzodlari ────────────────────────────────────────
STOP = {
    "qaysi", "qanday", "qachon", "nima", "necha", "kim", "aniqlang",
    "toping", "quyidagi", "berilgan", "bo'lgan", "bolgan", "uchun",
    "bilan", "haqida", "yilda", "yili", "asrda", "davrida", "sodir",
    "bergan", "yuz", "ta'sir", "tasir", "orasida", "hamda", "lekin",
    "ular", "uning", "shu", "bir", "ikki", "eng", "ham", "yoki",
}


def _sozlar(s: str) -> set[str]:
    xom = re.findall(r"[\w']+", (s or "").lower())
    return {w for w in xom if len(w) > 3 and w not in STOP}


def qism_nomzodlar(savol: str, limit: int = 8) -> list[dict]:
    """Savol matniga so'z mosligi bo'yicha qism mavzu nomzodlari.

    Aniq javob BERMAYDI. Tarixda bir savol bir necha qism mavzuga
    tegishli bo'lishi mumkin (masalan Amir Temur — ham siyosiy tarix,
    ham madaniyat); yakuniy tanlov odam/agent zimmasida.
    """
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kalitlar = _sozlar(savol)
    natija = []
    for r in db.execute(
        """SELECT st.id, st.name AS qism, t.id AS mavzu_id,
                  t.name_uz_lat AS mavzu, t.section AS bolim
             FROM subtopics st JOIN topics t ON t.id = st.topic_id
            WHERE t.subject_id = ?""", (FAN_ID,)):
        maydon = _sozlar(r["qism"]) | _sozlar(r["mavzu"])
        mos = kalitlar & maydon
        if mos:
            natija.append({"qism_id": r["id"], "qism": r["qism"],
                           "mavzu_id": r["mavzu_id"], "mavzu": r["mavzu"],
                           "bolim": r["bolim"], "ball": len(mos),
                           "mos": sorted(mos)})
    db.close()
    natija.sort(key=lambda x: -x["ball"])
    return natija[:limit]


def usul_id(qism_id: int, usul_nomi: str) -> int | None:
    """(qism mavzu, usul nomi) -> `method_types.id`.

    ZAXIRA QIDIRUV — mavzu darajasi. Rasmiy hujjat 20 ta usul nomining
    hammasini HAR qism mavzuga bermaydi. Ba'zilari (moslashtirish Y-2,
    jadvalli test, Eyler-Venn, xaritali topshiriq) har MAVZUGA bittadan
    biriktirilgan — 426 emas, 51 ta. Ular hujjatda mavzuning BIRINCHI
    qism mavzusiga yozilgan.

    Shu sababli «Qadimgi Misr» qism mavzusi uchun moslashtirish usuli
    topilmaydi, garchi «1.1 Qadimgi Sharq» mavzusida u bor. Zaxira
    qidiruvsiz bunday savol usulsiz qolardi — foydalanuvchi esa aynan
    to'liq usul darajasini so'ragan.
    """
    db = sqlite3.connect(BAZA)
    try:
        r = db.execute(
            "SELECT id FROM method_types WHERE subtopic_id=? AND name=?",
            (qism_id, usul_nomi)).fetchone()
        if r:
            return r[0]
        # Shu qism mavzu tegishli MAVZU ichida qidiramiz.
        r = db.execute(
            """SELECT m.id FROM method_types m
                WHERE m.name = ?
                  AND m.topic_id = (SELECT topic_id FROM subtopics WHERE id = ?)
                ORDER BY m.id LIMIT 1""", (usul_nomi, qism_id)).fetchone()
        return r[0] if r else None
    finally:
        db.close()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("savol")
    p.add_argument("--qism", type=int, help="qism mavzu id — usul id sini beradi")
    p.add_argument("--limit", type=int, default=8)
    a = p.parse_args()

    tur, sabab = tur_aniqla(a.savol)
    print("SAVOL TURI: %s\n   sabab: %s\n" % (tur, sabab))

    if a.qism:
        mid = usul_id(a.qism, tur)
        print("qism %d + shu tur -> method_type_id = %s" % (a.qism, mid))
        return 0

    nomzodlar = qism_nomzodlar(a.savol, a.limit)
    if not nomzodlar:
        print("Qism mavzu nomzodi topilmadi — savolni odam biriktirsin.")
        return 0
    print("QISM MAVZU NOMZODLARI:")
    for n in nomzodlar:
        mid = usul_id(n["qism_id"], tur)
        print("  [qism %4d] ball=%d  %s" % (n["qism_id"], n["ball"], n["qism"][:60]))
        print("       %s / %s" % (n["bolim"], n["mavzu"][:50]))
        print("       mos so'z: %s   -> method_type_id=%s" % (n["mos"], mid))
    return 0


if __name__ == "__main__":
    sys.exit(main())
