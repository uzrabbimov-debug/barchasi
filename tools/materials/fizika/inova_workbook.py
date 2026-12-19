"""INOVA savollaridan UZZEHN Fizika workbook PDF yasaydi.

Savol matni, variantlari va grafigi INOVAdan o'zgarishsiz olinadi.
Yechim va javob workbookda ko'rsatilmaydi — har savol ostida katakli
ish maydoni qoladi.

Ishlatish:  python tools/materials/fizika/inova_workbook.py 9
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_belgi as belgi  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
ASL = ILDIZ / "fanlar" / "fizika" / "asl"
CHIQISH = ILDIZ / "fanlar" / "fizika" / "workbook"
USLUB = ILDIZ / "fanlar" / "fizika" / "uslub"
# Nazariya bloklari qo'lda yoziladi va `asl/` tozalanganda
# yo'qolmasligi kerak, shuning uchun alohida papkada.
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"
# Matn qatlamidan tiklab bo'lmagan savolning qo'lda terilgan varianti.
# Faqat asl bet rasmi bilan ko'z bilan solishtirilgan va `tekshiruv`
# ro'yxati to'ldirilgan fayl qabul qilinadi.
QOLDA = ILDIZ / "fanlar" / "fizika" / "qolda"
TEKSHIRUV_TALABI = {"SOURCE VERIFIED", "FORMULA VERIFIED",
                    "OPTION VERIFIED", "VISUAL VERIFIED"}


def qolda_terilgan(mavzu: int, nomer: int) -> dict | None:
    """Mutaxassis qo'lda tergan savolni qaytaradi (bo'lsa)."""
    fayl = QOLDA / f"{mavzu:03d}_{nomer:03d}.json"
    if not fayl.exists():
        return None
    malumot = json.loads(fayl.read_text(encoding="utf-8"))
    yetishmaydi = TEKSHIRUV_TALABI - set(malumot.get("tekshiruv", []))
    if yetishmaydi:
        raise SystemExit(f"{fayl.name}: tekshiruv to'liq emas — {sorted(yetishmaydi)}")
    return malumot

# Savol matnini LaTeXga aylantirish alohida modulda: belgi jadvali
# emas, Unicode nomi bo'yicha ishlaydi va tanilmagan belgini
# ogohlantirish qilib qaytaradi.
BS = belgi.BS
latex_qochir = belgi.oddiy_qochir

# Matn tayyorlanganda chiqqan ogohlantirishlar QA uchun yig'iladi.
OGOHLAR: dict[int, list[str]] = {}


def matnni_tayyorla(xom: str, raqam: int | None = None) -> str:
    """Savol matnini LaTeX ga aylantiradi — mazmunga tegmasdan."""
    matn, ogohlar = belgi.tayyorla(xom)
    if ogohlar and raqam is not None:
        OGOHLAR.setdefault(raqam, []).extend(ogohlar)
    return matn


VARIANT = re.compile(r"(?=(?:^|\s)[A-E]\)\s)")


def savolni_bol(matn: str, raqam: int | None = None) -> tuple[str, list[str]]:
    """Savol matnini shart va variantlarga ajratadi.

    Variantlar INOVAda bir necha qatorga tarqalgan bo'lishi mumkin —
    ular qayta yig'iladi, lekin matni va tartibi o'zgarmaydi.
    """
    bir_qator = " ".join(q.strip() for q in matn.splitlines())
    bir_qator = re.sub(r"\s{2,}", " ", bir_qator).strip()
    # Savol raqamini olib tashlaymiz — u alohida chiqariladi.
    # Kitobda raqam turlicha yozilgan: `13.`, `13.Rasmda`, `60..`,
    # `5)`. Bo'sh joy talab qilingani uchun `13.Rasmda` o'tib ketib,
    # PDFda «13. 13.Rasmda» bo'lib chiqardi (27-band). Raqam faqat
    # savolning o'z raqamiga teng bo'lsagina olib tashlanadi — matn
    # ichidagi son saqlanadi.
    bosh = re.match(r"^\s*(\d{1,3})\s*\*?\s*[.)]*\s*", bir_qator)
    if bosh and (raqam is None or int(bosh.group(1)) == raqam):
        bir_qator = bir_qator[bosh.end():]
    bolaklar = [b.strip() for b in VARIANT.split(bir_qator) if b.strip()]
    if len(bolaklar) < 2:
        return bir_qator, []
    return bolaklar[0], bolaklar[1:]


# Savol o'quvchidan chizma chizishni talab qiladimi (18-band).
CHIZMA_TALABI = re.compile(
    r"chizmasini chiz|grafigini chiz|grafik chiz|chizmani chiz|"
    r"tasvirlang|yasang|chizib ko|sxemasini chiz|chizmasini yasa",
    re.IGNORECASE,
)


def ish_joyi(savol: dict, shart: str, variantlar: list[str]) -> str:
    """Savol turiga qarab katakli maydon balandligini tanlaydi.

    Tur avtomatik baholanadi; Excel Coverage'da mutaxassis uni
    qo'lda o'zgartira oladi.
    """
    raqamli_javob = sum(1 for v in variantlar if re.search(r"\d", v))
    grafik_bor = bool(savol.get("rasmlar"))
    uzun_javob = any(len(v) > 40 for v in variantlar)
    if uzun_javob or raqamli_javob <= 1:
        # Ta'rif/tasniflash savoli — hisob deyarli yo'q.
        return r"\joyA"
    if not grafik_bor:
        return r"\joyB"
    # Grafikdan o'qib, keyin hisoblash kerak bo'lgan savollar.
    kop_bosqich = re.search(r"yo'l.*ko'chish|ikki|A va B|orasidagi masofa",
                            shart, re.IGNORECASE)
    return r"\joyD" if kop_bosqich else r"\joyC"


# Chizma o'lchami (mm). Manbadagi chizmalarning ko'pi 25–40 mm —
# telefonda va printda o'qilmaydi, shuning uchun quyi chegara qo'yiladi.
# Yuqori chegara savol ustuni enidan oshmaydi.
# Chizma ENI (width) millimetrda. Balandlik hech qachon bu yerda
# belgilanmaydi — u asl nisbatdan hisoblanadi, shunda aspect ratio
# hech qachon buzilmaydi.
DIAGRAM_WIDTH_MM = {"SMALL": 46.0, "MEDIUM": 62.0, "LARGE": 88.0}
# Savol ustunining eni — chizma undan kengroq bo'lmaydi.
USTUN_WIDTH_MM = 92.0
# Chizma BALANDLIGI uchun alohida chegara: bitta chizma betning
# yarmini egallab, qolgan savollarni surib yubormasin.
MAX_DIAGRAM_HEIGHT_MM = 82.0
# Chizmani kattalashtirish sifatni pasaytiradi: asl rasm pikseli
# o'zgarmaydi. Print uchun 150 DPI dan pastga tushmaymiz, lekin
# 34 mm dan kichik ham qilmaymiz — undan kichigi telefonda o'qilmaydi.
ENG_KAM_DPI = 150.0
MIN_DIAGRAM_WIDTH_MM = 34.0


def chizma_olchami(rasm: dict) -> str:
    """Chizmani SMALL/MEDIUM/LARGE ga ajratadi — detal soniga qarab.

    Detal ko'rsatkichi sifatida asl rasmning piksel maydoni olinadi:
    ko'p elementli chizma (bir nechta grafik, sxema) kattaroq joy talab
    qiladi, bitta o'qli oddiy grafik esa yo'q.
    """
    en_pt, bal_pt = rasm["en"], rasm["bal"]
    piksel = rasm.get("piksel") or [0, 0]
    maydon = piksel[0] * piksel[1]
    nisbat = en_pt / max(bal_pt, 1)
    if maydon > 260_000 or nisbat > 2.4 or en_pt > 190:
        return "LARGE"
    if maydon > 90_000 or en_pt > 105:
        return "MEDIUM"
    return "SMALL"


QAYTA_CHIZMA = ILDIZ / "fanlar" / "fizika" / "qayta_chizma"
# Qayta chizilgan chizma metadatasi (12-band). Bu maydonlarsiz
# chizma qabul qilinmaydi — manba izi yo'qolmasin.
QAYTA_TALABI = {"source_page", "source_question", "source_region",
                "redraw_reason", "redrawn_elements",
                "verified_against_source"}


def qayta_chizilgan(mavzu: int, savol: int, tartib: int) -> dict | None:
    """Toza qayta chizilgan chizma bormi (9- va 43-bandlar).

    Manba chizmasi to'liq, lekin student PDFda o'qilmaydigan bo'lsa,
    u aynan shu geometriyada qayta chiziladi. Metadata to'liq bo'lishi
    va `verified_against_source` tasdiqlangan bo'lishi shart.
    """
    fayl = QAYTA_CHIZMA / f"{mavzu:03d}_{savol:03d}_{tartib}.json"
    if not fayl.exists():
        return None
    malumot = json.loads(fayl.read_text(encoding="utf-8"))
    yoq = QAYTA_TALABI - set(malumot)
    if yoq:
        raise ValueError(f"{fayl.name}: metadata to'liq emas: {sorted(yoq)}")
    if not malumot.get("verified_against_source"):
        raise ValueError(f"{fayl.name}: manba bilan solishtirilmagan")
    if not (QAYTA_CHIZMA / malumot["fayl"]).exists():
        raise ValueError(f"{fayl.name}: chizma fayli yo'q")
    return malumot


def grafik_kodi(savol: dict, papka: Path, mavzu: int | None = None) -> str:
    """Chizmani asl holida, o'qiladigan o'lchamda joylashtiradi.

    Rasm PDFdan butunligicha olingan (kesilmagan), shuning uchun bu
    yerda faqat ko'rsatish o'lchami tanlanadi — mazmun o'zgarmaydi.
    """
    if not savol.get("rasmlar"):
        return ""
    bolaklar = []
    for tartib, rasm in enumerate(savol["rasmlar"], start=1):
        qayta = (qayta_chizilgan(mavzu, savol["raqam"], tartib)
                 if mavzu is not None else None)
        olcham = rasm.get("diagram_size_final") or chizma_olchami(rasm)
        width_mm = min(DIAGRAM_WIDTH_MM[olcham], USTUN_WIDTH_MM)
        piksel_en = (rasm.get("piksel") or [0])[0]
        if piksel_en:
            width_mm = max(MIN_DIAGRAM_WIDTH_MM,
                           min(width_mm, piksel_en / ENG_KAM_DPI * 25.4))
        # Balandlik asl nisbatdan chiqadi; chegaradan oshsa enni
        # kichraytiramiz — nisbat o'zgarmaydi.
        height_mm = width_mm * rasm["bal"] / max(rasm["en"], 1)
        if height_mm > MAX_DIAGRAM_HEIGHT_MM:
            width_mm *= MAX_DIAGRAM_HEIGHT_MM / height_mm
        if qayta is not None:
            # Qayta chizilgan chizma vektor: istalgan o'lchamda toza
            # chiqadi, shuning uchun DPI chegarasi qo'llanmaydi.
            yol = (QAYTA_CHIZMA / qayta["fayl"]).as_posix()
            en = min(DIAGRAM_WIDTH_MM[olcham], USTUN_WIDTH_MM)
        else:
            yol = f"{papka.as_posix()}/{rasm['fayl']}"
            en = width_mm
        bolaklar.append(rf"\includegraphics[width={en:.1f}mm]{{{yol}}}")
    return (BS + BS + "[1mm]").join(bolaklar)


def matn_rasmli_savol(savol: dict, papka: Path, shart: str,
                      variantlar: list[str]) -> str:
    """Savol matnini rasm sifatida joylashtiradi.

    Savol raqami alohida qalin shriftda chiqadi — QA bloklarni shu
    bo'yicha ajratadi va rasm ichidagi raqam bilan takrorlanmasligi
    uchun crop savol raqamini ham o'z ichiga oladi.
    """
    rasm = savol["matn_rasmi"]
    # Rasm ichida savol raqami ham bor, shuning uchun tashqarida
    # raqam takrorlanmaydi; kenglik ustunga moslanadi.
    width_mm = min(USTUN_WIDTH_MM, rasm["en"] / 72 * 25.4)
    piksel_en = (rasm.get("piksel") or [0])[0]
    if piksel_en:
        width_mm = min(width_mm, piksel_en / ENG_KAM_DPI * 25.4)
    gavda = (rf"\includegraphics[width={width_mm:.1f}mm]"
             rf"{{{papka.as_posix()}/{rasm['fayl']}}}")
    joy = savol.get("work_area_final") or ish_joyi(savol, shart, variantlar)
    if not joy.startswith(BS):
        joy = BS + "joy" + joy.strip().upper()[-1]
    return (rf"\savolRasm{{{savol['raqam']}}}{{{gavda}}}"
            rf"{{{joy}}}{{\ishjoyiYorliq}}")


def nazariya_kodi(nazariya: dict) -> list[str]:
    """Nazariya bloklarini LaTeXga aylantiradi.

    Har blok ixtiyoriy: manbada asos bo'lmasa, u JSONda yo'q va bu
    yerda ham chiqmaydi — bo'sh blok chiqarilmaydi.
    """
    qatorlar = [r"\bolimcha{Nimalarni o'rganamiz?}",
                r"\begin{itemize}[leftmargin=6mm,itemsep=0.6mm,topsep=0mm]"]
    qatorlar += [rf"\item {q}" for q in nazariya["maqsad"]]
    qatorlar.append(r"\end{itemize}\vspace{2mm}")

    for sarlavha, mazmun in nazariya.get("nazariya", []):
        qatorlar.append(rf"\nazariya{{{sarlavha}}}{{{mazmun}}}")

    if nazariya.get("formulalar"):
        # Formulalar bitta `gathered` ustunida markazlanadi, shuning
        # uchun bu yerda `$` qo'yilmaydi — blok o'zi matematik rejimda.
        gavda = r"\\[1mm] ".join(nazariya["formulalar"])
        qatorlar.append(r"\formulalar{" + gavda + "}")

    if nazariya.get("belgilar"):
        satrlar = r" \\ ".join(
            f"{belgi} & {mano} & {birlik}"
            for belgi, mano, birlik in nazariya["belgilar"])
        qatorlar.append(r"\belgilar{" + satrlar + "}")

    if nazariya.get("nima_uchun"):
        qatorlar.append(rf"\nimauchun{{{nazariya['nima_uchun']}}}")

    if nazariya.get("adashmang"):
        ogohlar = "".join(rf"\item {q}" for q in nazariya["adashmang"])
        qatorlar.append(
            r"\adashmang{\begin{itemize}[leftmargin=5mm,itemsep=0.8mm,topsep=0mm]"
            + ogohlar + r"\end{itemize}}")

    if nazariya.get("tartib"):
        qadamlar = "".join(rf"\item {q}" for q in nazariya["tartib"])
        qatorlar.append(
            r"\tartib{\begin{enumerate}[leftmargin=6mm,itemsep=0.8mm,topsep=1mm]"
            + qadamlar + r"\end{enumerate}}")

    for namuna in nazariya.get("namunalar", []):
        qatorlar.append(
            rf"\namuna{{{namuna['shart']}}}{{{namuna['yechish']}}}"
            rf"{{{namuna['javob']}}}")
    return qatorlar


def yasa(raqam: int) -> Path:
    manba = ASL / f"{raqam:03d}" / "asl.json"
    if not manba.exists():
        raise SystemExit(f"avval ko'chiring: python tools/materials/fizika/"
                         f"inova_kochir.py {raqam}")
    mavzu = json.loads(manba.read_text(encoding="utf-8"))
    rasm_papka = ASL / f"{raqam:03d}" / "rasm"

    nazariya_fayl = NAZARIYA / f"{raqam:03d}.json"
    nazariya = (json.loads(nazariya_fayl.read_text(encoding="utf-8"))
                if nazariya_fayl.exists() else None)

    qatorlar = [
        r"\documentclass[10pt]{article}",
        rf"\usepackage{{{USLUB.as_posix()}/uzzehn-fizika}}",
        rf"\mavzunomi{{{latex_qochir(mavzu['mavzu'])}}}",
        r"\begin{document}",
        rf"\mavzu{{{latex_qochir(mavzu['bolim'])}}}"
        rf"{{{latex_qochir(mavzu['mavzu'])}}}",
    ]

    # Nazariya, formula va ogohlantirish bloklari — UZZEHN qo'shimchasi.
    # INOVA to'plamida bular yo'q, shuning uchun savol bloklaridan
    # ajratilgan holda, mutaxassis reviewi uchun alohida turadi.
    if nazariya:
        qatorlar += nazariya_kodi(nazariya)

    # Sarlavhada manba nomi ko'rsatilmaydi: manba faqat MANIFEST va
    # Source_Map da qoladi, o'quvchi PDFida emas.
    qatorlar.append(
        rf"\bolimcha{{{mavzu['savollar_soni']} ta mashq}}"
    )

    for savol in mavzu["savollar"]:
        shart, variantlar = savolni_bol(savol["matn"], savol["raqam"])
        qolda = qolda_terilgan(raqam, savol["raqam"])
        if qolda:
            # Qo'lda terilgan savol: kasrli variantlar bir-birining
            # ustiga chiqmasligi uchun har biri alohida qatorda.
            ajratgich = (r"\par " if qolda.get("variant_qatorda")
                         else r"\quad ")
            gavda = qolda["shart"]
            if qolda.get("variantlar"):
                gavda += (r"\par\vspace{1mm}\small "
                          + ajratgich.join(qolda["variantlar"]))
            joy = savol.get("work_area_final") or ish_joyi(
                savol, shart, qolda.get("variantlar", []))
            qatorlar.append(
                rf"\savol{{{savol['raqam']}}}{{{gavda}}}"
                rf"{{{grafik_kodi(savol, rasm_papka, raqam)}}}{{{joy}}}"
                r"{\ishjoyiYorliq}"
            )
            continue
        if savol.get("savol_rejimi") == "MATN_RASM":
            # Matn qatlamidan tiklab bo'lmaydigan savol asl ko'rinishida
            # beriladi: uni "tuzatish" savolni o'zgartirgan bo'lardi.
            qatorlar.append(matn_rasmli_savol(savol, rasm_papka, shart, variantlar))
            continue
        gavda = matnni_tayyorla(shart, savol['raqam'])
        if variantlar:
            gavda += r"\par\vspace{1mm}\small " + r"\quad ".join(
                matnni_tayyorla(v, savol['raqam']) for v in variantlar
            )
        # Yorliq va ish maydoni turi — ikki alohida parametr.
        # Savol chizma chizishni talab qilsa yorliq o'zgaradi, lekin
        # maydon turi baribir auto classifier orqali (A-D) tanlanadi:
        # E va F faqat mutaxassis override bilan qo'yiladi.
        chizadi = bool(CHIZMA_TALABI.search(shart)) and not savol.get("rasmlar")
        joy = savol.get("work_area_final") or ish_joyi(savol, shart, variantlar)
        if not joy.startswith(BS):
            joy = BS + "joy" + joy.strip().upper()[-1]
        yorliq = r"\chizmaYorliq" if chizadi else r"\ishjoyiYorliq"
        qatorlar.append(
            rf"\savol{{{savol['raqam']}}}{{{gavda}}}"
            rf"{{{grafik_kodi(savol, rasm_papka, raqam)}}}{{{joy}}}{{{yorliq}}}"
        )

    qatorlar.append(r"\end{document}")

    papka = CHIQISH / f"{raqam:03d}"
    papka.mkdir(parents=True, exist_ok=True)
    nom = f"{raqam:03d}_workbook"
    tex = papka / f"{nom}.tex"
    tex.write_text("\n".join(qatorlar), encoding="utf-8")

    for _ in range(2):  # ikkinchi yurish — kolontitul va bet raqami uchun
        natija = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex.name],
            cwd=papka, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    if natija.returncode != 0:
        xato = [q for q in natija.stdout.splitlines() if q.startswith("!")][:6]
        raise SystemExit("xelatex xatosi:\n" + "\n".join(xato))
    return papka / f"{nom}.pdf"


if __name__ == "__main__":
    print(yasa(int(sys.argv[1])))