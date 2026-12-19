"""Workbook PDF ni INOVA manbasiga solishtirib tekshiradi.

Tekshiriladi:
  SOURCE QA   — har savol PDFda bormi, raqamlari to'liqmi
  QUESTION QA — variantlar soni asl bilan bir xilmi, sonlar o'zgarmaganmi
  WORKBOOK QA — yechim yoki javob so'zlari qolib ketmaganmi
  VISUAL QA   — matn sahifa chetidan chiqib ketmaganmi

Ishlatish:  python tools/materials/fizika/inova_qa.py 9
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_chizma_qa as chizma_qa  # noqa: E402
import inova_oqish as oqish  # noqa: E402
import inova_formula as formula  # noqa: E402
import inova_nazariya_qa as nazariya_qa  # noqa: E402
import inova_workbook as workbook  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"

# Workbookda ko'rinmasligi kerak bo'lgan so'zlar (14-band).
TAQIQ = ["BERILGAN", "TOPISH", "SI GA", "YECHAMIZ", "TEKSHIRUV",
         "Yechilishi", "YECHIM:", "Javob:"]
# Manba metadatasi o'quvchiga ko'rinmasin (8-band). Bu ro'yxat
# SOURCE_HIDING regressiya testining asosi — kengaytirilsa test ham
# o'sadi, qisqartirilmasin.
MANBA_IZI = ["INOVA", "Innova", "Sardor Berdiyev", "to'plam", ".pdf",
             "source", "manba:", "javob kaliti"]

SON = re.compile(r"\d+(?:[.,]\d+)?")

# Savol chizmaga ishora qilyaptimi (11-band: chizmali savol chizmasiz
# workbookga tushmasin).
# Chizmasi topilmagan, mutaxassis ko'rigini kutayotgan savollar.
# Bu savollar tegishli mavzuning PUBLISHED bo'lishini bloklaydi.
DIAGRAM_MISSING = {29: [113], 31: [41], 78: [34, 35, 37, 38],
                   104: [39], 105: [31, 32], 121: [7]}

# Faqat konkret ishora hisobga olinadi. «grafigi» kabi umumiy so'z
# ta'rif savollarida ham uchraydi ("...grafigida chegaralangan soha"),
# «rasmga» esa fotoapparat masalalarida ("rasmga olinganda") — ikkalasi
# ham yolg'on signal beradi.
CHIZMAGA_ISHORA = re.compile(
    r"rasmda|rasmdagi|chizmada|chizmadagi|chizmaga|"
    r"grafikda|grafikdan|grafikdagi|sxemada|sxemadagi|"
    r"keltirilgan grafik|quyidagi grafik|berilgan grafik|jadvalda",
    re.IGNORECASE,
)


def pdf_matni(pdf: Path) -> tuple[str, list[str]]:
    hujjat = fitz.open(pdf)
    betlar = [b.get_text() for b in hujjat]
    return "\n".join(betlar), betlar


def chetdan_chiqqan(pdf: Path) -> list[str]:
    """Matn sahifa chetiga yopishib qolganini topadi."""
    hujjat = fitz.open(pdf)
    xatolar = []
    for raqam, bet in enumerate(hujjat, start=1):
        chegara = bet.rect
        for blok in bet.get_text("blocks"):
            if blok[2] > chegara.x1 - 4 or blok[0] < 4:
                parcha = blok[4].strip().replace("\n", " ")[:45]
                xatolar.append(f"{raqam}-bet: chetga chiqqan — {parcha}")
    return xatolar


def pdf_savollari(pdf: Path) -> dict[int, str]:
    """PDF matnini savol bo'yicha bo'laklarga ajratadi.

    Savol raqami qalin shriftda yoziladi — chegarani shu bo'yicha
    olamiz. Oddiy matn qidiruvi yaramaydi: «D) 1, 2, 4» ichidagi son
    ham savol raqamiga o'xshab ketadi.
    """
    hujjat = fitz.open(pdf)
    bolaklar: dict[int, list[str]] = {}
    joriy: int | None = None
    for bet in hujjat:
        for blok in bet.get_text("dict")["blocks"]:
            if blok.get("type") != 0:
                continue
            for qator in blok["lines"]:
                # Bir qator ichidagi spanlar bo'shliqsiz qo'shiladi:
                # `0,53` uch spanga bo'linadi va oraga bo'shliq qo'ysak
                # son `0 , 53` bo'lib, QA uni yo'qolgan deb hisoblaydi.
                bolak = []
                # Qatordagi asosiy shrift o'lchami — daraja/indeks shundan
                # kichik bo'ladi. Ular `^{...}` / `_{...}` bo'lib tiklanadi,
                # aks holda `10^{6}` matn qatlamida `106` bo'lib ketadi va
                # QA sonlarni solishtira olmaydi.
                asosiy = max((s["size"] for s in qator["spans"]), default=0)
                tayanch = max((s["origin"][1] for s in qator["spans"]), default=0)
                for span in qator["spans"]:
                    matn = span["text"]
                    if (span["size"] < asosiy * 0.88 and matn.strip()
                            and span["origin"][1] < tayanch - 0.5):
                        matn = "^{" + matn.strip() + "}"
                    elif (span["size"] < asosiy * 0.88 and matn.strip()
                          and span["origin"][1] > tayanch + 0.5):
                        matn = "_{" + matn.strip() + "}"
                    qalin = "Bold" in span["font"] or "bold" in span["font"]
                    mos = re.match(r"^\s*(\d{1,3})\.\s*$", matn)
                    if qalin and mos:
                        if joriy is not None and bolak:
                            bolaklar[joriy].append("".join(bolak))
                            bolak = []
                        joriy = int(mos.group(1))
                        bolaklar.setdefault(joriy, [])
                        continue
                    bolak.append(matn)
                if joriy is not None and bolak:
                    bolaklar[joriy].append("".join(bolak))
    return {n: " ".join(" ".join(q).split()) for n, q in bolaklar.items()}


def pdf_rasm_olchamlari(pdf: Path) -> set[tuple[int, int]]:
    """PDFga joylashtirilgan rasmlarning piksel o'lchamlari.

    LaTeX rasm faylining nomini PDFda saqlamaydi, shuning uchun
    moslik piksel o'lchami bo'yicha tekshiriladi.
    """
    hujjat = fitz.open(pdf)
    return {(t[2], t[3]) for bet in hujjat for t in bet.get_images(full=True)}


def _olcham_mos(piksel, mavjud: set[tuple[int, int]]) -> bool:
    """Rasm PDFga tushganini piksel o'lchami bo'yicha tekshiradi.

    Rasterlash yaxlitlashi bir-ikki pikselga farq qilishi mumkin,
    shuning uchun aniq tenglik talab qilinmaydi.
    """
    if not piksel:
        return False
    en, bal = piksel
    return any(abs(a - en) <= 2 and abs(b - bal) <= 2 for a, b in mavjud)


def tekshir(raqam: int) -> dict:
    asl = json.loads(
        (FIZIKA / "asl" / f"{raqam:03d}" / "asl.json").read_text(encoding="utf-8")
    )
    pdf = FIZIKA / "workbook" / f"{raqam:03d}" / f"{raqam:03d}_workbook.pdf"
    matn, betlar = pdf_matni(pdf)

    hisobot: dict[str, list[str]] = {
        "SOURCE": [], "QUESTION": [], "DIAGRAM": [], "WORKBOOK": [],
        "FORMULA": [], "FORMULA_REVIEW": [], "SOURCE_HIDING": [],
        "THEORY": [], "VISUAL": [], "BRAND": [],
    }

    # THEORY QA — nazariya bloki alohida modulda tekshiriladi.
    if (FIZIKA / "nazariya" / f"{raqam:03d}.json").exists():
        for bosqich, xatolar in nazariya_qa.tekshir(raqam).items():
            hisobot["THEORY"] += [f"{bosqich}: {x}" for x in xatolar]

    bolaklar = pdf_savollari(pdf)

    # NUMBERING QA (27- va 30-bandlar): raqam ketma-ketligi, takror
    # raqam va PDFda ikki marta bosilgan raqam («13. 13.Rasmda»).
    raqamlar = [s["raqam"] for s in asl["savollar"]]
    if raqamlar != list(range(1, len(raqamlar) + 1)):
        takror = sorted({r for r in raqamlar if raqamlar.count(r) > 1})
        yoq = [r for r in range(1, max(raqamlar, default=0) + 1)
               if r not in raqamlar]
        if takror:
            hisobot["QUESTION"].append(f"takroriy savol raqami: {takror}")
        if yoq:
            hisobot["QUESTION"].append(f"savol raqami tushib qolgan: {yoq}")
    for nomer, bolak in bolaklar.items():
        # Savol raqami bir marta — qalin sarlavha sifatida. Matn ham
        # `13.` bilan boshlansa, PDFda «13. 13.Rasmda» chiqadi.
        if re.match(rf"^\s*{nomer}\s*[.)]", bolak or ""):
            hisobot["QUESTION"].append(
                f"{nomer}-savol raqami PDFda ikki marta chiqqan")

    for savol in asl["savollar"]:
        nomer = savol["raqam"]

        # Qo'lda terilgan savol: matni asl bet rasmidan ko'z bilan
        # ko'chirilgan, shuning uchun xom matn bilan avtomatik
        # solishtirilmaydi — variantlar soni tekshiriladi.
        qolda = workbook.qolda_terilgan(raqam, nomer)
        if qolda:
            asl_variantlar = set(re.findall(r"(?:^|\s)([A-E])\)", savol["matn"]))
            terilgan = set(re.findall(r"([A-E])\)",
                                      " ".join(qolda.get("variantlar", []))))
            if asl_variantlar - terilgan:
                hisobot["QUESTION"].append(
                    f"{nomer}-savol qo'lda terilgan, lekin "
                    f"{sorted(asl_variantlar - terilgan)} varianti yo'q")
            if bolaklar.get(nomer) is None:
                hisobot["SOURCE"].append(f"{nomer}-savol PDFda topilmadi")
            continue

        # Matni rasm sifatida beriladigan savolda PDF matn qatlami
        # bo'lmaydi — matn tekshiruvlari o'rniga rasm tekshiriladi.
        if savol.get("savol_rejimi") == "MATN_RASM":
            rasm = savol.get("matn_rasmi") or {}
            fayl = FIZIKA / "asl" / f"{raqam:03d}" / "rasm" / rasm.get("fayl", "")
            if not rasm or not fayl.exists():
                hisobot["SOURCE"].append(
                    f"{nomer}-savol MATN_RASM rejimida, lekin rasm fayli yo'q"
                )
            elif not _olcham_mos(rasm.get("piksel"), pdf_rasm_olchamlari(pdf)):
                hisobot["SOURCE"].append(
                    f"{nomer}-savol rasmi PDFga tushmagan: {rasm.get('fayl')}"
                )
            if rasm.get("chegarada_matn"):
                hisobot["QUESTION"].append(
                    f"{nomer}-savol matn rasmi kesilgan "
                    f"({rasm['chegarada_matn']} ta yarim qolgan qator)"
                )
            continue

        bolak = bolaklar.get(nomer)
        if bolak is None:
            hisobot["SOURCE"].append(f"{nomer}-savol PDFda topilmadi")
            continue

        # QUESTION QA — variantlar to'liq saqlanganmi
        asl_variantlar = set(re.findall(r"(?:^|\s)([A-E])\)", savol["matn"]))
        pdf_variantlar = set(re.findall(r"(?:^|\s)([A-E])\)", bolak))
        yoqolgan = asl_variantlar - pdf_variantlar
        if yoqolgan:
            hisobot["QUESTION"].append(
                f"{nomer}-savol: {sorted(yoqolgan)} varianti yo'qolgan"
            )

        # QUESTION QA — sonlar o'zgarmaganmi. Savol raqamining o'zi
        # hisobga olinmaydi: u ikkala tomonda ham alohida turadi.
        asl_matn = re.sub(r"^\s*\d{1,3}\s*\*?\s*[.)]?\s+", "", savol["matn"])
        pdf_matn_bolak = re.sub(r"^\s*\d{1,3}\s*\.\s*", "", bolak)
        asl_sonlar = SON.findall(asl_matn)
        pdf_sonlar = SON.findall(pdf_matn_bolak)
        # Savol raqami PDFda alohida, qalin shriftda chiqadi va
        # bo'lakka kirmaydi — uni sonlar solishtiruvidan chiqaramiz.
        # (Kitobda raqam ba'zan matn o'rtasida turadi va asl matnda
        # qolib ketadi.)
        yetishmaydi = [
            s for s in asl_sonlar
            if s != str(nomer) and asl_sonlar.count(s) > pdf_sonlar.count(s)
        ]
        if yetishmaydi:
            hisobot["QUESTION"].append(
                f"{nomer}-savol: {sorted(set(yetishmaydi))[:4]} soni PDFda yo'q"
            )

    # DIAGRAM QA — 11-, 12- va 21-bandlar
    rasm_papka = FIZIKA / "asl" / f"{raqam:03d}" / "rasm"
    pdf_rasmlari = sum(len(b.get_images()) for b in fitz.open(pdf))
    asl_rasmlari = 0
    # Qayta chizilgan chizma PDFga vektor bo'lib tushadi — raster
    # sanog'iga kirmaydi (12- va 43-bandlar).
    qayta_soni = 0
    for savol in asl["savollar"]:
        nomer = savol["raqam"]
        rasmlar = savol.get("rasmlar", [])
        asl_rasmlari += len(rasmlar)
        ishora = bool(CHIZMAGA_ISHORA.search(savol["matn"]))

        # MISSING: savol chizmaga ishora qiladi, lekin chizma
        # biriktirilmagan. Ma'lum holatlar alohida belgilanadi —
        # ular mavzuni PUBLISHED bo'lishdan bloklaydi.
        if ishora and not rasmlar:
            kutilgan = nomer in DIAGRAM_MISSING.get(raqam, [])
            belgi = "DIAGRAM_MISSING / EXPERT_REVIEW_REQUIRED" if kutilgan else "YANGI"
            hisobot["DIAGRAM"].append(
                f"{nomer}-savol: matn chizmaga ishora qiladi, chizma yo'q [{belgi}]"
            )

        for tartib, rasm in enumerate(rasmlar, start=1):
            try:
                qayta = workbook.qayta_chizilgan(raqam, nomer, tartib)
            except ValueError as xato:
                hisobot["DIAGRAM"].append(f"{nomer}-savol: {xato}")
                qayta = None
            if qayta is not None:
                qayta_soni += 1
            fayl = rasm_papka / rasm["fayl"]
            # FILE QA
            if not fayl.exists():
                hisobot["DIAGRAM"].append(f"{nomer}-savol: {rasm['fayl']} fayli yo'q")
                continue
            piksel = rasm.get("piksel") or [0, 0]

            # ASPECT_RATIO QA — nisbat manbadagidan farq qilmasin.
            if piksel[0] and piksel[1]:
                asl_nisbat = piksel[0] / piksel[1]
                joy_nisbat = rasm["en"] / max(rasm["bal"], 1)
                if abs(asl_nisbat - joy_nisbat) / max(asl_nisbat, 0.01) > 0.06:
                    hisobot["DIAGRAM"].append(
                        f"{nomer}-savol: {rasm['fayl']} nisbati buzilgan "
                        f"(asl {asl_nisbat:.2f}, joylashuv {joy_nisbat:.2f})"
                    )

            # CROP / LABEL QA — kesish chizig'ida yarim qolgan matn
            # bo'lsa, chizma labeli (nuqta harfi, birlik, son) kesilgan.
            if rasm.get("chegarada_matn"):
                hisobot["DIAGRAM"].append(
                    f"{nomer}-savol: {rasm['fayl']} kesish chizig'ida "
                    f"{rasm['chegarada_matn']} ta matn yarim qolgan"
                )

            # SOURCE_FIDELITY / READABILITY QA — 300 DPI da kesish
            # manbaning o'z sifatini oshirmaydi.
            sifat = rasm.get("source_quality")
            if sifat == "LOW":
                hisobot["DIAGRAM"].append(
                    f"{nomer}-savol: {rasm['fayl']} manba sifati past "
                    f"({rasm.get('source_dpi')} DPI) — ekspert qarori kerak: "
                    f"KEEP_ORIGINAL yoki RECONSTRUCT_VECTOR"
                )

    # READABILITY QA (9-, 32- va 43-bandlar): DPI o'zi yetarli emas —
    # chizma yakuniy o'lchamda o'qiladimi. O'qilmaydigan chizma faqat
    # toza qayta chizish bilan yopiladi.
    for baho in oqish.baho(raqam):
        if baho["qaror"] != "SOURCE_UNREADABLE":
            continue
        tartib = int(baho["fayl"].rsplit("_", 1)[-1].split(".")[0])
        if workbook.qayta_chizilgan(raqam, baho["savol"], tartib) is None:
            hisobot["DIAGRAM"].append(
                f"{baho['savol']}-savol: {baho['fayl']} READABILITY_FAIL "
                f"({baho['joylashgan_mm']} mm, {baho['joylashgan_dpi']} DPI, "
                f"chet {baho['chet_yoyilishi']}) — REDRAW_REQUIRED")

    # DIAGRAM COMPLETENESS QA — fayl bor bo'lishi yetarli emas: chizma
    # manba beti geometriyasi bilan solishtiriladi (4- va 10-bandlar).
    for holat in chizma_qa.matritsa(raqam):
        for xato in holat["xatolar"]:
            hisobot["DIAGRAM"].append(f"{holat['raqam']}-savol: {xato}")

    # LAYOUT QA — barcha chizmalar PDFga tushganmi
    if pdf_rasmlari < asl_rasmlari - qayta_soni:
        hisobot["DIAGRAM"].append(
            f"PDFda {pdf_rasmlari} chizma, manbada "
            f"{asl_rasmlari - qayta_soni} raster — "
            f"{asl_rasmlari - qayta_soni - pdf_rasmlari} tasi tushib qolgan"
        )

    # WORKBOOK QA — tayyor yechim qolmaganmi. Tekshiruv faqat MASHQ
    # qismiga tegishli: nazariyadagi NAMUNA blokida «Javob:» bo'lishi
    # mumkin, mashq savolining ostida esa mumkin emas.
    mashq_matni = matn.split("ta mashq", 1)[-1]
    for soz in TAQIQ:
        if soz in mashq_matni:
            hisobot["WORKBOOK"].append(f"taqiqlangan so'z chiqib qolgan: {soz}")
    # SOURCE_HIDING QA — manba nomi, bet raqami va yechim izlari
    # o'quvchi PDFida qolmasin. «yechim» so'zi UZZEHN nazariyasida
    # qonuniy uchraydi ("yechimni tekshiring"), shuning uchun u faqat
    # sarlavha ko'rinishida (ikki nuqta bilan) taqiqlanadi.
    for iz in MANBA_IZI:
        if iz.lower() in matn.lower():
            hisobot["SOURCE_HIDING"].append(f"manba izi ko'rinib turibdi: {iz}")

    # Javob kaliti PDFga chiqib qolmaganmi. Kitobda bo'lim oxirida
    # "1b 2c 3b ..." bloki turadi va u savol matniga qo'shilib ketishi
    # mumkin — bu o'quvchiga javobni ochib qo'yadi.
    kalit = re.findall(r"(?:^|\s)(\d{1,3}\s?[a-e])(?=\s|$)", matn)
    if len(kalit) >= 5:
        hisobot["WORKBOOK"].append(
            f"javob kaliti PDFga chiqib qolgan: {' '.join(kalit[:8])} ..."
        )

    # VISUAL QA — buzilgan LaTeX buyrug'i matnga chiqib qolmaganmi.
    # (`\textsuperscript` da backslash yo'qolsa "extsuperscript" bo'lib
    # o'quvchiga ko'rinadi — QA bu xatoni bir marta o'tkazib yuborgan.)
    for iz in ("extsuperscript", "extsubscript", "extperiodcentered",
               "extbf", "egin{", "nd{", "quad", "vspace", "joyA", "joyB",
               "joyC", "joyD", "joyE", "joyF"):
        if iz in matn:
            hisobot["VISUAL"].append(f"buzilgan LaTeX buyrug'i matnda: {iz}")
    hisobot["VISUAL"] += chetdan_chiqqan(pdf)

    # FORMULA QA — alohida modulda: matn qatlami emas, span
    # geometriyasi tekshiriladi (daraja haqiqatan ko'tarilganmi).
    for bosqich, xatolar in formula.tekshir(asl, bolaklar, matn, pdf).items():
        hisobot[bosqich] += xatolar

    # BRAND QA — har betda kolontitul bormi
    for i, bet in enumerate(betlar, start=1):
        if "UZZEHN" not in bet:
            hisobot["BRAND"].append(f"{i}-betda header yo'q")
        if "uzzehn.uz" not in bet:
            hisobot["BRAND"].append(f"{i}-betda footer yo'q")

    return hisobot


def publish_holati(raqam: int, natija: dict) -> str:
    """Mavzu PUBLISHED bo'la oladimi.

    Chizmasi topilmagan savol bo'lsa, mavzu mutaxassis ko'rigisiz
    chiqmaydi — boshqa QA bosqichlari PASS bo'lsa ham.
    """
    if DIAGRAM_MISSING.get(raqam):
        return "PUBLISH_BLOCK — DIAGRAM_MISSING / EXPERT_REVIEW_REQUIRED"
    # FORMULA_REVIEW — avtomatik xato emas, mutaxassis ko'rigi talabi.
    if natija.get("FORMULA_REVIEW"):
        return "PUBLISH_BLOCK — FORMULA REVIEW_REQUIRED"
    if any(x for b, x in natija.items() if b != "FORMULA_REVIEW"):
        return "PUBLISH_BLOCK — QA FAIL"
    nazariya_fayl = FIZIKA / "nazariya" / f"{raqam:03d}.json"
    if not nazariya_fayl.exists():
        return "NAZARIYA_KUTILMOQDA — nazariya bloki yozilmagan"
    # Nazariya holati avtomatik `APPROVED` bo'lmaydi: uni mutaxassis
    # qo'yadi. Agent eng ko'pi bilan THEORY_AUTO_QA_PASS ga chiqara oladi.
    naz = json.loads(nazariya_fayl.read_text(encoding="utf-8"))
    ochiq = [t["id"] for t in naz.get("review", []) if t.get("status") == "OCHIQ"]
    if naz.get("holat") not in ("THEORY_APPROVED", "WORKBOOK_READY"):
        qoshimcha = f", {len(ochiq)} ta ochiq topilma" if ochiq else ""
        return (f"THEORY_AUTO_QA_PASS — human review kutilmoqda "
                f"({naz.get('holat')}{qoshimcha})")
    return "WORKBOOK_READY — mutaxassis tasdiqladi"


def hisobot_matni(raqam: int, natija: dict) -> str:
    """QA hisoboti — har bosqich bo'yicha xato soni. Maqsad: hammasi 0."""
    qatorlar = [f"QA HISOBOTI — {raqam}-mavzu", ""]
    for bosqich, xatolar in natija.items():
        holat = "PASS" if not xatolar else f"FAIL ({len(xatolar)})"
        qatorlar.append(f"  {bosqich:16} {holat}")
    qatorlar += ["", f"  {'JAMI':16} {sum(len(x) for x in natija.values())}",
                 f"  {'HOLAT':16} {publish_holati(raqam, natija)}"]
    return "\n".join(qatorlar)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    natija = tekshir(int(sys.argv[1]))
    jami = 0
    for bosqich, xatolar in natija.items():
        holat = "PASS" if not xatolar else f"FAIL ({len(xatolar)})"
        print(f"{bosqich:9} {holat}")
        for xato in xatolar[:8]:
            print(f"    - {xato}")
        if len(xatolar) > 8:
            print(f"    ... yana {len(xatolar) - 8} ta")
        jami += len(xatolar)
    print(f"\nJami xato: {jami}")
    print(f"Holat: {publish_holati(int(sys.argv[1]), natija)}")
