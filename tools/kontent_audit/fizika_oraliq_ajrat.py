# -*- coding: utf-8 -*-
"""FIZIKA ORALIQ TESTLARINI DOCX DAN AJRATISH (aktivatsiya fazasi, A-band).

Nega kerak. Oldingi auditda oraliq testlarning savol soni «variant
belgisi / 4» bilan TAXMIN qilingan edi. Taxmin bilan aktivatsiya
qilinmaydi: har savol alohida yozuv bo'lib chiqishi, kaliti bor-yo'qligi
va formulasi/rasmi to'liq ko'chganmi — bitta-bitta ma'lum bo'lishi
kerak. Shuning uchun bu modul DOCX ni paragraf darajasida o'qiydi.

NIMA O'QILADI
  · `w:t`  — oddiy matn;
  · `m:t`  — OMML formulasi ichidagi matn (formula YO'QOTILMAYDI, lekin
    tekis matnga tushadi, shuning uchun `formula_bor` bayrog'i qo'yiladi:
    asl ko'rinishini ekspert tekshiradi);
  · `a:blip r:embed` — rasm (savolga rasm kerakligining DALILI).

SAVOLGA BO'LISH. Hujjat butun OQIM sifatida ko'riladi va faqat
KUTILGAN keyingi raqam qidiriladi (1, 2, 3 …). Ikki sabab:

  1. bir paragrafda ikkita savol yozilgan holat ko'p uchraydi
     («… C) D) 13. Poezd yo'lning …») — paragraf bo'yicha bo'lish
     bunday hujjatning yarmini yo'qotadi;
  2. faqat kutilgan raqam qabul qilinsa, matn ichidagi sonlar
     («300 burchak», «2 marta») yangi savol bo'lib ketmaydi.

JAVOB KALITI. Bu hujjatlarda kalit YO'Q. Kalit TAXMIN QILINMAYDI:
`kalit_holati = MISSING_KEY`. «… KALITLARI.docx» hujjatlari boshqa
to'plamga (30 talik mavzu testlari) tegishli va bo'lim nazorat
testiga bog'lanmaydi.

HECH NARSA TO'QILMAYDI: savol, variant, javob yoki formula
yaratilmaydi; o'qib bo'lmagan joy `UNKNOWN` bo'lib qoladi.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PARAGRAF = re.compile(r"<w:p(?:\s[^>]*)?>.*?</w:p>", re.S)
MATN = re.compile(r"<(?:w|m):t(?:\s[^>]*)?>(.*?)</(?:w|m):t>", re.S)
RASM = re.compile(r"r:embed=\"([^\"]+)\"")
FORMULA = re.compile(r"<m:oMath[\s>]")
BOSHLIQ = re.compile(r"[ \t\u00a0]+")
# Variant belgisi: «A)» yoki «A.» — oldida harf/raqam bo'lmasin.
# «(m)?A) 35» holati ham ushlanadi, «A (1; 3)» esa ushlanmaydi (chunki
# harfdan keyin darhol qavs yopilishi shart).
# Manbada kirill homoglifi ham uchraydi («А) 35 В) 30») — u LOTINGA
# faqat VARIANT BELGISI o'rnida tenglashtiriladi, savol matni
# o'zgartirilmaydi.
# Oldida SON turishi taqiqlanmaydi: manbada «cos370=0,8A) 1» kabi
# yopishgan holat bor. Oldida HARF turishi esa taqiqlanadi (so'z
# ichidagi harf variant belgisi bo'lmaydi).
VARIANT = re.compile(r"(?<![A-Za-zЀ-ӿ])"
                     r"([A-DEА-ЕВСД])\s*[).]\s*")
KIRILL = {"А": "A", "В": "B", "С": "C", "Е": "E",
          "Д": "D"}
XOM_BELGI = re.compile(r"&(?:amp|lt|gt|quot|apos);")
YECHIM = {"&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&apos;": "'"}
# Kalit qatori: «1-A 2-B 3-C …» ko'rinishidagi QISQA qator.
KALIT_QATORI = re.compile(r"\b\d{1,2}\s*[-–.:]\s*[A-DE]\b")
KALIT_SOZI = re.compile(r"kalit|javoblar", re.I)


def belgi_yech(s: str) -> str:
    return XOM_BELGI.sub(lambda m: YECHIM[m.group(0)], s)


def tozala(s: str) -> str:
    return BOSHLIQ.sub(" ", unicodedata.normalize("NFKC", s or "")).strip()


def izi(stem: str, variantlar: list[str]) -> str:
    """Mazmun izi — stem + TARTIBLANGAN variantlar (stem-only EMAS)."""
    xom = "\u241f".join([tozala(stem).casefold()]
                        + sorted(tozala(v).casefold() for v in variantlar))
    return hashlib.sha256(xom.encode("utf-8")).hexdigest()


RELS = re.compile(r"Id=\"([^\"]+)\"[^>]*Target=\"([^\"]+)\"")


def oqim(yol: Path) -> tuple[str, list[tuple[int, str]], int, list[str]]:
    """(butun matn, [(ofset, 'rasm'|'rasm_yoq'|'formula')], media, kalitlar)

    Rasm `r:embed` orqali `_rels` ga, u yerdan `word/media/...` fayliga
    bog'lanadi. Bog'lanish uzilgan bo'lsa `rasm_yoq` belgisi qo'yiladi —
    ya'ni «rasm kerak, lekin fayli yo'q» holati ko'rinadi.
    """
    try:
        z = zipfile.ZipFile(yol)
    except Exception:                                       # noqa: BLE001
        return "", [], 0, []
    with z:
        try:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        except KeyError:
            return "", [], 0, []
        media = len([n for n in z.namelist() if n.startswith("word/media/")])
        nomlar = set(z.namelist())
        try:
            rels_xml = z.read("word/_rels/document.xml.rels").decode(
                "utf-8", "ignore")
        except KeyError:
            rels_xml = ""
    rels = {}
    for rid, target in RELS.findall(rels_xml):
        t = target.replace("../", "")
        rels[rid] = t if t.startswith("word/") else "word/" + t

    parcha, belgilar, kalitlar = [], [], []
    uzunlik = 0
    for p in PARAGRAF.findall(xml):
        matn = tozala(belgi_yech("".join(MATN.findall(p))))
        for rid in RASM.findall(p):
            belgilar.append((uzunlik,
                             "rasm" if rels.get(rid) in nomlar else "rasm_yoq"))
        if FORMULA.search(p):
            belgilar.append((uzunlik, "formula"))
        # Kalit qatori: qisqa paragrafda ko'p «N-H» juftligi.
        if len(matn) < 260 and len(KALIT_QATORI.findall(matn)) >= 5:
            kalitlar.append(matn)
        parcha.append(matn)
        uzunlik += len(matn) + 1
    return "\n".join(parcha), belgilar, media, kalitlar


VARIANT_D = re.compile(r"(?<![A-Za-z0-9])[DEДЕ]\s*[).]")


def chegara_haqiqiymi(matn: str, boshi: int) -> bool:
    """Raqam HAQIQATAN yangi savol boshimi.

    Uch soxta hodisa to'siladi:
      «A (1; 3); B (3; -2)»          → «-2)» ni 2-savol deb o'qish;
      «karbonat angidrid (CO2) ning» → «2)» ni 2-savol deb o'qish;
      «2 marta katta»                → raqamdan keyin nuqta yo'q.

    Shart: raqam YOKI qator boshida turishi, YOKI oldingi savolning
    variantlari tugagani (yaqinda `D)`/`E)` uchragani) kerak.
    """
    if boshi == 0 or matn[boshi - 1] == "\n":
        return True
    oldi = matn[max(0, boshi - 200):boshi]
    d = None
    for d in VARIANT_D.finditer(oldi):
        pass
    if d is None:
        return False
    if not matn[boshi - 1].isdigit():
        return True
    # Raqam oldingi belgi bilan YOPISHGAN («D) 156.»): faqat `D)` dan
    # keyin SON turgan bo'lsa qabul qilinadi. Aks holda «(CO2) ning»
    # kabi matn ichidagi indeks yangi savol bo'lib ketardi.
    orasi = oldi[d.end():]
    return bool(re.fullmatch(r"[\s\d.,;/·×^+\-]*", orasi))


def savollarga_bol(matn: str) -> list[dict]:
    """[{raqam, blok, boshi, oxiri, shubhali}] — savol chegaralari.

    Ikki qo'shimcha hodisa hisobga olinadi:

    1. «D) 156. Avtomabil …» — variant qiymati bilan keyingi savol
       raqami YOPISHIB ketgan. Bunday chegara QABUL QILINADI (aks
       holda hujjatning yarmi yo'qoladi), lekin `shubhali = 1` bo'lib
       belgilanadi: oldingi savolning oxirgi varianti «15» mi yoki
       «156» mi — buni INSON hal qiladi, taxmin qilinmaydi.
    2. Bitta hujjatda raqamlash IKKI MARTA 1 dan boshlanishi mumkin
       (ikki variant bir faylda). Ketma-ketlik tugagach, qolgan
       matndan yangi BLOK qidiriladi.
    """
    def nomzodlar(n: int, kursor: int) -> list[re.Match]:
        # Raqamdan oldin son turishi TAQIQLANMAYDI: manbada «D) 156.»
        # kabi yopishgan holat bor. Uni qabul qilish sharti
        # `chegara_haqiqiymi` da tekshiriladi.
        naqsh = re.compile(rf"({n})\s*[.)]\s*(?=\S)")
        return [m for m in naqsh.finditer(matn) if m.start() >= kursor]

    def qator_boshimi(m: re.Match) -> bool:
        return m.start() == 0 or matn[m.start() - 1] == "\n"

    chegara: list[dict] = []
    kursor, kutilgan, blok, yangi_blok = 0, 1, 1, True
    while True:
        cand = nomzodlar(kutilgan, kursor)
        qatorda = [m for m in cand if qator_boshimi(m)]
        ichida = [m for m in cand
                  if not qator_boshimi(m) and chegara_haqiqiymi(matn, m.start())]
        # Qator boshidagi nomzod USTUN turadi: «(CO2) ning» kabi matn
        # ichidagi son shu sababli 2-savol bo'lib ketmaydi. Blokning
        # BIRINCHI savoli esa faqat qator boshidan boshlanadi — aks
        # holda «(1; 3)» yangi blok ochib, hujjat ikki marta o'qilardi.
        m = (qatorda[0] if qatorda else
             (ichida[0] if ichida and not yangi_blok else None))
        if m is None:
            if kutilgan == 1:
                break
            kutilgan, blok, yangi_blok = 1, blok + 1, True
            continue
        raqamdan_keyin = m.start() > 0 and matn[m.start() - 1].isdigit()
        chegara.append({"raqam": kutilgan, "blok": blok, "boshi": m.end(),
                        "oxiri": len(matn), "shubhali": int(raqamdan_keyin)})
        if len(chegara) > 1:
            chegara[-2]["oxiri"] = m.start()
            if raqamdan_keyin:
                chegara[-2]["shubhali"] = 1
        kursor, kutilgan, yangi_blok = m.end(), kutilgan + 1, False
    return chegara


def variant_ajrat(matn: str) -> tuple[str, list[str], list[str]]:
    """(stem, variantlar, harflar) — A→B→C→D ketma-ketligi bo'yicha."""
    kerak = "ABCDE"
    tanlangan, keyingi = [], 0
    for m in VARIANT.finditer(matn):
        harf = KIRILL.get(m.group(1), m.group(1))
        if keyingi < len(kerak) and harf == kerak[keyingi]:
            tanlangan.append((m, harf))
            keyingi += 1
    tanlangan = [(m, h) for m, h in tanlangan]
    if len(tanlangan) < 2:
        return tozala(matn), [], []
    stem = matn[:tanlangan[0][0].start()]
    variantlar, harflar = [], []
    for i, (m, harf) in enumerate(tanlangan):
        oxiri = (tanlangan[i + 1][0].start() if i + 1 < len(tanlangan)
                 else len(matn))
        variantlar.append(tozala(matn[m.end():oxiri]))
        harflar.append(harf)
    return tozala(stem), variantlar, harflar


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--chiqish", default="data/rebuild/fizika_oraliq_savollar.jsonl")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    tomir = ildiz / ("mavzularboyicha/fizika/Ruziyev Akram Fizika milliy "
                     "sertifikat/Fizika testlar/Bo'limlar bo'yicha Nazorat testlar")

    hammasi, sanoq = [], Counter()
    for yol in sorted(tomir.glob("*.docx")):
        if yol.name.startswith("~$"):
            continue
        matn, belgilar, media, kalitlar = oqim(yol)
        chegara = savollarga_bol(matn)
        kalit_bormi = bool(kalitlar) and any(KALIT_SOZI.search(matn[:400])
                                             for _ in (0,))
        for ch in chegara:
            raqam, boshi, oxiri = ch["raqam"], ch["boshi"], ch["oxiri"]
            bolak = matn[boshi:oxiri]
            stem, variantlar, harflar = variant_ajrat(bolak)
            rasm = sum(1 for o, k in belgilar if boshi <= o < oxiri and k == "rasm")
            rasm_yoq = sum(1 for o, k in belgilar
                           if boshi <= o < oxiri and k == "rasm_yoq")
            formula = any(boshi <= o < oxiri and k == "formula"
                          for o, k in belgilar)
            bosh_variant = sum(1 for v in variantlar if not v)
            hammasi.append({
                "fayl": str(yol.relative_to(ildiz)),
                "test": yol.stem,
                "blok": ch["blok"],
                "chegara_shubhali": ch["shubhali"],
                "raqam": raqam,
                "stem": stem,
                "variantlar": variantlar,
                "harflar": harflar,
                "variant_soni": len(variantlar),
                "bosh_variant": bosh_variant,
                "rasm_soni": rasm,
                "rasm_yoq": rasm_yoq,
                "formula_bor": formula,
                "kalit": "",
                "kalit_holati": "KEY_IN_DOC" if kalit_bormi else "MISSING_KEY",
                "izi": izi(stem, variantlar),
                "media_jami": media,
            })
        sanoq[yol.stem] = len(chegara)

    chiqish = Path(a.chiqish)
    chiqish.parent.mkdir(parents=True, exist_ok=True)
    with open(chiqish, "w", encoding="utf-8", newline="\n") as f:
        for r in hammasi:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    noyob = {r["izi"] for r in hammasi}
    print(f"hujjat            : {len(sanoq)}")
    print(f"ajratilgan savol  : {len(hammasi)}")
    print(f"noyob savol       : {len(noyob)}")
    print(f"dublikat          : {len(hammasi) - len(noyob)}")
    print(f"variantsiz savol  : {sum(1 for r in hammasi if r['variant_soni'] < 2)}")
    print(f"bo'sh variantli   : {sum(1 for r in hammasi if r['bosh_variant'])}")
    print(f"rasmli savol      : {sum(1 for r in hammasi if r['rasm_soni'])}")
    print(f"formulali savol   : {sum(1 for r in hammasi if r['formula_bor'])}")
    print(f"kaliti bor savol  : "
          f"{sum(1 for r in hammasi if r['kalit_holati'] == 'KEY_IN_DOC')}")
    print(f"-> {chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
