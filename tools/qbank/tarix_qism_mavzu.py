# -*- coding: utf-8 -*-
"""Dars ICHIDAGI qism mavzularni ajratadi.

NAMUNA — `mavzularboyicha/tarix/6-sinf. Mavzu va qism mavzular.doc`
(foydalanuvchi, 2026-08-28). Uch daraja:

    BO'LIM       «I BO'LIM. Eng qadimgi tuzumdan sivilizatsiya sari»
    Katta mavzu  «1. Qadimgi tarix ildizlari»          <- mundarijadagi dars
    Qism mavzu   «QADIMGI TARIXNI O'RGANISH»           <- DARS ICHIDAGI sarlavha
                 «QADIMGI TARIX BO'YICHA MANBALAR»
                 «ENG QADIMGI TUZUMNI DAVRLASHTIRISH»

Ilgari Excel'da «Qism mavzu» ustuniga DARS yozilardi — bu namunaga mos
emas. Dars ichidagi bosh harfli sarlavhalar aynan uchinchi daraja.

TANLASH QOIDASI. Qism mavzu sarlavhasi darslikda BOSH HARF bilan va
qalin shriftda yoziladi. Uni oddiy matndan ajratish uchun uch shart:

  * harflarning hammasi bosh harf (raqam, tinish belgisi hisobga
    olinmaydi — «"HAMMA NARSA VAQTDAN QO'RQADI…"» ham qism mavzu);
  * shrift QALIN (`tarix_darslik_sarlavha.QALIN` bilan bir xil qoida);
  * uzunlik 8-70 belgi — qisqasi qisqartma, uzuni xatboshi.

RUBRIKA CHETLANADI. «SAVOL VA TOPSHIRIQLAR», «ESLAB QOLING!» kabi
o'quv qutilari ham bosh harfli, lekin ular qism mavzu emas —
`tarix_darslik.RUBRIKALAR` va `tarix_darslik_sarlavha.EMAS` ro'yxati
bilan olib tashlanadi.

    python tools/qbank/tarix_qism_mavzu.py "6-sinf" 1
    python tools/qbank/tarix_qism_mavzu.py --barchasi
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402
import tarix_darslik_sarlavha as TS  # noqa: E402
import tarix_dars_matni as TDM  # noqa: E402
import tarix_dars_beti as DB  # noqa: E402

CHIQISH = ILDIZ / "data" / "tarix_qism_mavzular.json"

UZUN_ENG_KAM, UZUN_ENG_KOP = 8, 70

# Nomzod dars nomining ICHIDA turganda uni sarlavha deb hisoblash
# uchun kerakli qamrov. Pastroq qiymat haqiqiy qism mavzuni yeb
# qo'yadi (`_dars_nomimi` izohiga qarang).
ICHKI_ULUSH = 0.80

# Qism mavzu BO'LMAYDIGAN sarlavhalar — o'quv qutilari va kolontitul.
#
# Ro'yxat foydalanuvchi namunasidagi shovqindan to'ldirildi
# (`Tarix_Mavzu_va_qism_mavzular.xlsx`, 2026-09-04). U yerda «Qism
# mavzu» ustuniga tushib qolgan yozuvlar: MUSHOHADA!, FAOLIYAT,
# ESGA OLING, YODDA TUTING. Ular darslikda dars sarlavhasi bilan BIR
# XIL shriftda teriladi, shuning uchun shrift bo'yicha ajralmaydi —
# faqat nom bo'yicha chetlanadi.
EMAS = re.compile(
    r"^(SAVOL|TOPSHIRIQ|ESLAB|BILASIZMI|BILAG|ATAMALAR|MA[’'`‘]LUMOT"
    r"|O[’'`‘]?YLAB|TARIXIY MUSHOHADA|MUSHOHADA|IJODIY|MULOHAZA|BUGUN"
    r"|DARSDAN|RESPUBLIKA|MUNDARIJA|MUALLIF|TAQRIZ|SIZ BILIB"
    r"|YO[’'`‘]NALTIRUVCHI|MENING TARIXIY|DIQQAT|E[’'`‘]TIBOR"
    r"|FAOLIYAT|ESGA\s+OLING|YODDA\s+TUTING|BILIB\s+OLING|QIZIQARLI|TAYANCH"
    r"|XULOSA|GLOSSARIY|LUG[’'`‘]AT|FOYDALANILGAN|ADABIYOT"
    r"|MUSTAQIL\s+ISH|UYGA\s+VAZIFA|TEST\s+SAVOL"
    # Nashriyot suv belgisi ikki span'ga bo'linadi: «RESPUBLIKA
    # TA'LIM» va «MARKAZI». `TD.AXLAT` butun iborani talab qiladi va
    # ikkinchi bo'lakni ushlamaydi. «MARKAZIY OSIYO» kabi haqiqiy
    # sarlavha zarar ko'rmasligi uchun qator OXIRIGACHA talab
    # qilinadi.
    r"|MARKAZI\s*$)", re.IGNORECASE)


def _bosh_harflimi(matn: str) -> bool:
    harflar = [c for c in matn if c.isalpha()]
    return bool(harflar) and all(c.isupper() for c in harflar)


# Bo'lim va bob sarlavhasi qism mavzu EMAS — ular yuqori daraja.
# «I BOB. MUSTAQILLIKNING E'LON QILINISHI» namunada qism mavzu
# ustuniga tushib qolgan edi (11-sinf O'zbekiston varag'i).
BOLIM = re.compile(r"^\s*[IVX]+\s*[-–.]?\s*(BO[’'`‘]?LIM|BOB)\b",
                   re.IGNORECASE)


def _boshdagi_bosh_harflar(qator: str) -> str:
    """Qator boshidagi BOSH HARFLI so'zlar ketma-ketligini ajratadi.

    Darslikda qism mavzu sarlavhasi ko'pincha xatboshi bilan BIR blokda
    turadi: «QADIMGI TARIXNI O'RGANISH Insoniyatning qadimgi tarixini
    turli olimlar o'rganadilar…». Butun qatorni bosh harfli deb talab
    qilish bunday sarlavhalarni butunlay o'tkazib yuborardi
    (2026-08-28: namunadagi 3 tadan 1 tasi topildi).
    """
    sozlar = qator.split()
    olindi = []
    for w in sozlar:
        harflar = [c for c in w if c.isalpha()]
        if harflar and not all(c.isupper() for c in harflar):
            break
        olindi.append(w)
    natija = " ".join(olindi).strip(" .,:;-–—")
    return natija if len([c for c in natija if c.isalpha()]) >= 6 else ""


def hukmron_olcham(hujjat: fitz.Document) -> float:
    """Kitobdagi qism mavzu sarlavhalarining ODATIY shrift o'lchami.

    Har darslikda sarlavha bitta o'lchamda teriladi (6-sinfda 16.8),
    yon eslatma qutilari esa kichikroq (12.6). Qat'iy son yozib
    qo'yish 11 kitobda ishlamaydi — har biri o'z o'lchamiga ega.
    Shuning uchun kitobning o'zidan hisoblanadi: qalin va bosh harfli
    span'lar orasida ENG KO'P uchraydigan o'lcham.

    IKKI XATO TOPILDI VA TUZATILDI (2026-09-04 o'lchandi).

    X-1  FAQAT BIRINCHI 60 BETGA qaralardi. Muqova va sarvaraq
         kitobning boshida to'planadi va ular dars sarlavhasidan
         yirik. Chora: old varaqlar tashlanadi, namuna butun kitob
         bo'ylab teng oraliqda olinadi.

    X-2  SUV BELGISI VA RUBRIKA hisobga kirardi. Ular ham qalin,
         ham bosh harfli — shrift ularni sarlavhadan ajratmaydi.
         Va ular HAR BETDA takrorlanadi, sarlavha esa dars boshida
         bir marta, ya'ni «eng ko'p uchraydigan» aynan axlat bo'lib
         chiqardi:

             8-sinf O'zbekiston   RESPUBLIKA TA'LIM / MARKAZI
                                  51.7 pt x124  <- hukmron
                                  haqiqiy sarlavha 30.0-35.7 pt
             10-sinf O'zbekiston  IJODIY FAOLIYAT / BILASIZMI?
                                  16.0 pt x126  <- hukmron
                                  haqiqiy sarlavha 24.0 pt x44

         Ikkala kitob ham 0 va 4 qism mavzu bergan edi. Chora:
         `AXLAT`, `RUBRIKALAR` va `EMAS` span darajasida hisobdan
         chiqariladi.
    """
    import collections                                # noqa: PLC0415
    hisob = collections.Counter()
    old_varaq = min(8, hujjat.page_count // 10)
    qolgan = max(hujjat.page_count - old_varaq, 1)
    qadam = max(1, qolgan // 60)
    for bet in range(old_varaq, hujjat.page_count, qadam):
        for b in hujjat[bet].get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for l in b.get("lines", []):
                for sp in l.get("spans", []):
                    matn = sp["text"].strip()
                    harflar = [c for c in matn if c.isalpha()]
                    if not (len(harflar) >= 6 and all(c.isupper() for c in harflar)
                            and TS.QALIN.search(sp["font"])):
                        continue
                    if (TD.AXLAT.search(matn) or EMAS.match(matn)
                            or TD.RUBRIKALAR.match(matn)):
                        continue
                    hisob[round(sp["size"], 1)] += 1
    return hisob.most_common(1)[0][0] if hisob else 0.0


def qism_mavzular(hujjat: fitz.Document, boshi: int, oxiri: int,
                  olcham: float = 0.0, dars_nomi: str = "") -> list[str]:
    """Berilgan bet oralig'idagi qism mavzu sarlavhalari, tartibda.

    SPAN darajasida qidiriladi, blok darajasida emas. Sabab o'lchandi
    (2026-08-28): «METALL DAVRINING ASOSIY XUSUSIYATLARI» xatboshining
    O'RTASIDA turadi va blokning birinchi qatoriga tushmaydi; «MUZLIK
    DAVRI» esa tor blokda va kenglik filtridan o'tmasdi. Ikkalasi ham
    o'z SPAN'ida `Akrobat-ExtraBold 16.8` shriftida yozilgan — ya'ni
    span sarlavhani ishonchli ajratadi, blok esa yo'q.

    KETMA-KET QATORLAR BIRLASHTIRILADI. Sarlavha bir qatorga
    sig'masa keyingi qatorga o'tadi va har qator ALOHIDA qism mavzu
    bo'lib qolardi (2026-09-04): «SHAYBONIYLAR DAVRIDA DAVLAT» va
    «BOSHQARUVI» ikkita yozuv berardi. Endi blok ichidagi ketma-ket
    mos qatorlar bitta sarlavhaga qo'shiladi va oraga mos kelmagan
    qator tushganda yozuv yopiladi.

    DARS SARLAVHASINING O'ZI qism mavzu emas — u yuqori daraja.
    `dars_nomi` berilsa, unga mos kelgan nomzod tashlanadi.
    """
    natija: list[str] = []
    dars_kaliti = _kalit(dars_nomi)
    for bet in range(boshi, min(oxiri, hujjat.page_count) + 1):
        if bet < 1:
            continue
        for b in hujjat[bet - 1].get_text("dict", sort=True)["blocks"]:
            if b["type"] != 0:
                continue
            yigilgan: list[str] = []
            for l in b.get("lines", []):
                bolak: list[str] = []
                for sp in l.get("spans", []):
                    matn = sp["text"].strip()
                    harflar = [c for c in matn if c.isalpha()]
                    qalin = bool(TS.QALIN.search(sp["font"]))
                    # QAT'IY TENGLIK ISHLAMAYDI. Sahifalovchi sarlavha
                    # shriftini uzunligiga qarab moslaydi: 8-sinf
                    # O'zbekistonda bitta kitob ichida 30.0, 33.0,
                    # 34.5 va 35.7 pt uchraydi (qisqa nom — yirik
                    # shrift). `abs(...) <= 0.6` ulardan faqat bittasini
                    # o'tkazardi. Sarlavha hech qachon dars matnidan
                    # KICHIK bo'lmaydi, shuning uchun pastdan chegara
                    # qo'yiladi; yuqoridagi axlatni EMAS/AXLAT/BOLIM
                    # ro'yxatlari va uzunlik chegarasi ushlaydi.
                    mos = (not olcham or sp["size"] >= olcham - 0.6)
                    if (qalin and mos and harflar
                            and all(c.isupper() for c in harflar)):
                        bolak.append(matn)
                if bolak:
                    yigilgan.append(" ".join(bolak))
                elif yigilgan:
                    _qosh(natija, " ".join(yigilgan), dars_kaliti)
                    yigilgan = []
            if yigilgan:
                _qosh(natija, " ".join(yigilgan), dars_kaliti)
    return natija


def _kalit(nom: str) -> str:
    """Solishtirish uchun sodda shakl — faqat harf va raqam, kichik."""
    return re.sub(r"[^0-9a-z]+", "", DB.normalla(nom))


def _dars_nomimi(matn: str, dars_kaliti: str) -> bool:
    """Nomzod darsning O'Z sarlavhasimi?

    Sahifalovchi «4-§.» prefiksini qo'shadi va bo'g'in ko'chirishda
    defis qoldiradi, shuning uchun aynan tenglik yetarli emas —
    nomzod darsning butun nomini O'Z ICHIGA olishi tekshiriladi.

    TESKARI YO'NALISHDA EHTIYOT BO'LINADI. «Nomzod dars nomining
    ichida bo'lsa — sarlavha» qoidasi HAQIQIY qism mavzuni yeb
    qo'yardi: 7-sinf Jahon tarixida «German qabilalari va Rim
    imperiyasi» darsining birinchi qism mavzusi aynan «GERMAN
    QABILALARI» va u dars nomining boshlanishi bilan bir xil
    (foydalanuvchi namunasi, 2026-09-04). Shuning uchun bu
    yo'nalishda nomzod dars nomining deyarli hammasini
    (`ICHKI_ULUSH`) qoplashi talab qilinadi.
    """
    if not dars_kaliti:
        return False
    k = _kalit(matn)
    if len(k) < 8:
        return False
    if dars_kaliti in k:
        return True
    return k in dars_kaliti and len(k) >= len(dars_kaliti) * ICHKI_ULUSH


def _takrorni_kes(matn: str) -> str:
    """Ikki ustunli terishdan kelib chiqqan takrorni olib tashlaydi.

    Sarlavha ikki ustunga yoyilganda `get_text` uni chapdan o'ngga
    o'qiydi va har bo'lak IKKI MARTA tushadi. Ikki shakl uchraydi:

        «O'ZBEKISTON SSR O'ZBEKISTON SSR»          — butun nom takror
        «XIII-XV XIII-XV ASRLARDA ASRLARDA»        — har so'z takror

    Ikkalasi ham qat'iy shaklga ega, shuning uchun taxminga o'rin
    yo'q: yarmi ikkinchi yarmiga TENG bo'lsa yoki har juft so'z
    o'zaro TENG bo'lsa — ortiqchasi kesiladi.
    """
    sozlar = matn.split()
    n = len(sozlar)
    if n >= 2 and n % 2 == 0:
        if sozlar[:n // 2] == sozlar[n // 2:]:
            return " ".join(sozlar[:n // 2])
        if all(sozlar[i] == sozlar[i + 1] for i in range(0, n, 2)):
            return " ".join(sozlar[::2])
    return matn


def _qosh(natija: list[str], xom: str, dars_kaliti: str = "") -> None:
    """Nomzodni filtrlardan o'tkazib ro'yxatga qo'shadi."""
    matn = _takrorni_kes(TD._tozala(xom))
    if not (UZUN_ENG_KAM <= len(matn) <= UZUN_ENG_KOP):
        return
    if len([c for c in matn if c.isalpha()]) < 6:
        return
    if not _bosh_harflimi(matn) or BOLIM.match(matn):
        return
    if EMAS.match(matn) or TD.RUBRIKALAR.match(matn):
        return
    if TD.AXLAT.search(matn):
        return
    if _dars_nomimi(matn, dars_kaliti):
        return
    if matn not in natija:
        natija.append(matn)


def bolim_nomlari(kitob: str) -> set[str]:
    """Kitobning BO'LIM sarlavhalari — ular qism mavzu emas.

    Bo'lim ajratkichi o'z betida turadi va u ko'pincha keyingi
    darsning bet oralig'iga tushadi, shuning uchun qism mavzu bo'lib
    sizib kirardi: «AMIR TEMUR VA TEMURIYLAR DAVRI» 8-sinfda
    7-darsga yopishgan edi (2026-09-04).
    """
    yol = TDM.MUNDARIJA
    if not yol.exists():
        return set()
    for r in json.loads(yol.read_text(encoding="utf-8")):
        if r["kitob"] == kitob:
            return {_kalit(x["nom"]) for x in r.get("darslar", [])
                    if x.get("tur") == "bolim" and x.get("nom")}
    return set()


def kitob_qism_mavzulari(kalit: str) -> dict:
    kitob, darslar = TDM.kitob_darslari(kalit)
    yol = TD.pdf_yoli(kitob)
    d = fitz.open(yol)
    olcham = hukmron_olcham(d)
    bolimlar = bolim_nomlari(kitob)
    natija = []
    for x in darslar:
        qm = [q for q in qism_mavzular(d, x["kitob_beti"], x["oxirgi_bet"],
                                       olcham, x["nom"])
              if _kalit(q) not in bolimlar]
        natija.append({"dars": x.get("dars", ""), "mavzu": x["nom"],
                       "bet": x["kitob_beti"], "qism_mavzular": qm})
    d.close()
    return {"kitob": kitob, "sarlavha_olchami": olcham,
            "darslar": natija}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob", nargs="?")
    p.add_argument("dars", nargs="?", type=int)
    p.add_argument("--barchasi", action="store_true")
    a = p.parse_args(argv)

    if a.barchasi:
        hammasi = []
        for yol in TD.manbalar():
            nom = Path(yol).name
            try:
                r = kitob_qism_mavzulari(nom)
            except SystemExit as e:
                print("O'TKAZILDI %-40s %s" % (nom[:38], e), flush=True)
                continue
            hammasi.append(r)
            jami = sum(len(x["qism_mavzular"]) for x in r["darslar"])
            print("%-44s %3d dars, %4d qism mavzu"
                  % (nom[:42], len(r["darslar"]), jami), flush=True)
        CHIQISH.write_text(json.dumps(hammasi, ensure_ascii=False, indent=1),
                           encoding="utf-8")
        print("->", CHIQISH)
        return 0

    r = kitob_qism_mavzulari(a.kitob)
    print("KITOB:", r["kitob"])
    for i, x in enumerate(r["darslar"], start=1):
        if a.dars and i != a.dars:
            continue
        print("\n%s. %s  (b%d)" % (x["dars"] or i, x["mavzu"], x["bet"]))
        for q in x["qism_mavzular"]:
            print("      %s" % q)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
