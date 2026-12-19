"""FORMULA QA — formulalar PDFda to'g'ri chiqqanini tekshiradi.

Matn qatlamini o'qish YETARLI EMAS: `150×10⁶` va `150×106` matn
qatlamida bir xil ko'rinadi, chunki PyMuPDF yuqori indeksni oddiy
raqamga tekislab beradi. Shuning uchun bu yerda span geometriyasi
tekshiriladi — daraja haqiqatan kichikroq shriftda va yuqoriroq
turibdimi.

Hech narsa avtomatik "tuzatilmaydi": shubhali token topilsa savol
REVIEW_REQUIRED bo'ladi va mutaxassis manba beti bilan solishtiradi.
"""
from __future__ import annotations

import re
import unicodedata

import fitz

# PDF matn qatlamiga chiqib qolmasligi kerak bo'lgan LaTeX buyruqlari.
# Bittasi ham ko'rinsa — FORMULA_RENDER_FAIL.
LATEX_IZI = [
    "textsuperscript", "extsuperscript", "textsubscript", "extsubscript",
    r"\frac", r"\times", r"\mathrm", r"\sqrt", r"\alpha", r"\omega",
    r"\nu", r"\pi", r"\circ", r"\cdot", r"\varphi", r"\Delta",
    "mathrm{", "frac{", "textperiodcentered",
]

# Manbadagi buzuq ko'rinishlar. Avtomatik almashtirilmaydi — faqat
# belgilanadi, chunki `fi` haqiqiy so'z ichida ham uchraydi.
SHUBHALI = [
    (re.compile(r"\d\s*fi\s*\d"), "fi ligaturasi son orasida"),
    (re.compile(r"\d\s*ges\)"), "buzilgan `ges)` tokeni"),
    (re.compile(r"t\s+extsu[bp]"), "backslash yo'qolgan indeks buyrug'i"),
    (re.compile(r"\d[Oo](?![\w'‘’])"), "son ortidan `O` — gradus bo'lishi mumkin"),
    (re.compile(r"\\%"), "qochirilmagan foiz belgisi"),
]

# Savol formulaga og'irmi — shunda unga qattiqroq QA va 100% vizual
# ko'rik qo'llanadi.
OGIR_IZ = re.compile(
    r"10\s*\^|\^\s*\{|_\s*\{|[πωνατμφρσΔ∆]|[𝜋𝜔𝜈𝛼𝜏𝜇𝜑𝜌𝜎]|√|°|\^\{O\}",
)


def ogirmi(matn: str) -> bool:
    """Savolda formula bormi (FORMULA_HEAVY detektori)."""
    return bool(OGIR_IZ.search(matn))


def _yunon_asosi(belgi: str) -> str | None:
    """Matematik italik yunon harfini oddiy yunon harfiga qaytaradi."""
    try:
        nom = unicodedata.name(belgi)
    except ValueError:
        return None
    if "GREEK" in nom and "MATHEMATICAL" not in nom:
        return belgi
    if "MATHEMATICAL" not in nom:
        return None
    harf = nom.split()[-1]
    katta = "CAPITAL" in nom
    try:
        return unicodedata.lookup(
            f"GREEK {'CAPITAL' if katta else 'SMALL'} LETTER {harf}")
    except KeyError:
        return None


# Daraja bitta spanning ichida asosga yopishib qolgan: `150×106`.
# Bu aynan foydalanuvchi taqiqlagan ko'rinish.
YOPISHGAN_DARAJA = re.compile(r"\d\s*[×x]\s*10\d")


def tekis_darajalar(pdf) -> list[tuple[int, str]]:
    """Ilmiy yozuvda darajasi ko'tarilmagan joylarni topadi.

    Matn qatlami `150×10⁶` va `150×106` ni bir xil ko'rsatadi, shuning
    uchun span geometriyasi tekshiriladi: darajaning shrifti kichikroq
    va tayanch chizig'i yuqoriroq bo'lishi shart.
    """
    natija = []
    for raqam, bet in enumerate(fitz.open(pdf), start=1):
        for blok in bet.get_text("dict")["blocks"]:
            if blok.get("type") != 0:
                continue
            for qator in blok["lines"]:
                spanlar = qator["spans"]
                for i, span in enumerate(spanlar):
                    if YOPISHGAN_DARAJA.search(span["text"]):
                        natija.append((raqam, span["text"].strip()[:24]))
                        continue
                    if not re.search(r"10\s*$", span["text"]):
                        continue
                    keyingi = spanlar[i + 1] if i + 1 < len(spanlar) else None
                    if keyingi is None or not re.match(r"^\s*[-−]?\d",
                                                       keyingi["text"]):
                        continue  # darajasi yo'q — oddiy `10`
                    kotarilgan = (
                        keyingi["size"] < span["size"] * 0.88
                        and keyingi["origin"][1] < span["origin"][1] - 0.5
                    )
                    if not kotarilgan:
                        natija.append(
                            (raqam, (span["text"][-6:] + keyingi["text"][:4]).strip())
                        )
    return natija


def tekshir(asl: dict, bolaklar: dict[int, str], pdf_matni: str,
            pdf) -> dict[str, list[str]]:
    """FORMULA QA. Qaytaradi bosqich -> xatolar."""
    xatolar: list[str] = []
    korish: list[str] = []

    for iz in LATEX_IZI:
        if iz in pdf_matni:
            xatolar.append(f"FORMULA_RENDER_FAIL: PDF matnida `{iz}` ko'rinib turibdi")

    for savol in asl["savollar"]:
        nomer = savol["raqam"]
        xom = savol["matn"]
        bolak = bolaklar.get(nomer)
        if bolak is None:  # MATN_RASM yoki topilmagan — boshqa bosqich tekshiradi
            continue

        for naqsh, izoh in SHUBHALI:
            if naqsh.search(bolak):
                korish.append(f"{nomer}-savol: REVIEW_REQUIRED — {izoh}")

        # GRADUS QA — manbada burchak bo'lsa PDFda ham gradus belgisi
        # turishi shart. `\circ` matn qatlamida `◦` bo'lib chiqadi.
        if re.search(r"\d\s*\^\s*\{\s*[OoО]\s*\}|°", xom):
            if not re.search(r"[°◦∘]", bolak):
                xatolar.append(f"{nomer}-savol: gradus belgisi yo'qolgan")

        # YUNON QA — manbadagi har bir yunon harfi PDFda ham bo'lsin.
        kutilgan = {_yunon_asosi(b) for b in xom}
        kutilgan.discard(None)
        yoqolgan = sorted(h for h in kutilgan if h not in bolak)
        if yoqolgan:
            xatolar.append(
                f"{nomer}-savol: yunon harfi yo'qolgan yoki buzilgan: "
                f"{' '.join(yoqolgan)}")

    # ILMIY YOZUV QA — daraja haqiqatan ko'tarilganmi (matn qatlami
    # buni ko'rsatmaydi, shuning uchun span geometriyasi tekshiriladi).
    for bet, parcha in tekis_darajalar(pdf)[:20]:
        xatolar.append(f"{bet}-bet: daraja ko'tarilmagan: `{parcha}`")

    return {"FORMULA": xatolar, "FORMULA_REVIEW": korish}
