# Tayyor .tex da nuqson sinflarini sanaydi. Ko'zga ko'rinmaydigan
# (render xatosi bermaydigan) nuqsonlar uchun darvoza.
import re
import sys
from pathlib import Path

F = Path(sys.argv[1])
t = F.read_text(encoding="utf-8")

# LaTeX izohlari (`%` dan qator oxirigacha) tekshirilmaydi: ular
# generatorning o'z manbasi, o'quvchiga ko'rinmaydi. Ekranlangan `\%`
# esa haqiqiy matn - u saqlanadi.
t = re.sub(r"(?<!\\)%.*", "", t)

# Chizma bloklari ham tekshirilmaydi: TikZ da `*` ko'paytirish va
# `sqrt(...)` -- bu tilning O'Z sintaksisi, nuqson emas
# (`{\rII*cos(90+\th)}`, `(\x,{45-45*(\x/90)})`).
t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)

# Shriftda glifi yo'q, jimgina tushib qoladigan belgilar.
YOQ_GLIF = "₀₁₂₃₄ₙₓ⁰¹⁴⇒≈≤≥✓≠∞∑÷↔"

qoidalar = [
    ("shriftda yo'q belgi (jim tushadi)",
     re.compile("[" + YOQ_GLIF + "]")),
    ("oddiy matnda sqrt( / ildiz(", re.compile(r"(?<!\\)\b(?:sqrt|ildiz)\s*\(")),
    ("yulduzcha ko'paytirish", re.compile(r"[A-Za-z0-9)]\s*\*\s*[A-Za-z0-9(]")),
    ("ichki QC izohi", re.compile(r"Man\\?-?ba\s+ka", re.I)),
    ("tekshiruvchining ish qaydi",
     re.compile(r"ren\\?-?der\s+qil|chiz\\?-?ma\s+ko'?\\?-?ril", re.I)),
    ("savol oxirida yolg'iz raqam",
     re.compile(r"[?!]\s*\.\s*\$?\d{1,3}\$?(?=\s|$)")),
    ("savol matni variantlarni sanab beradi",
     re.compile(r"Va\\?-?ri\\?-?ant\\?-?lar\\?-?da\\?-?gi", re.I)),
    ("yechim ichida yalang'och «Javob: X»",
     re.compile(r"Ja\\?-?vob\s*:\s*\\?-?\s*[A-D]\s*\.")),
    # DIQQAT: mavzuga moslik bu yerda TEKSHIRILMAYDI. "Gorizontga burchak
    # ostida" erkin tushish qismida nuqson, ishqalanish qismida esa
    # mutlaqo o'rinli. Shuning uchun u qism mavzuga bog'liq va
    # `materials/qoshimcha/chetlash.json` orqali generatorda hal qilinadi.
    ("egri apostrof / backtick", re.compile(r"[‘’ʻʼ′‟´]|(?<!\\)`")),
    ("egri qo'shtirnoq (« » bo'lsin)", re.compile(r"[“”„]")),
    # Birlik math rejimida QIYSHIQ teriladi, o'zgaruvchi esa qiyshiq
    # bo'lishi KERAK. Farqi: birlik sondan keyin turadi ("$5$ $m$"),
    # o'zgaruvchi esa yolg'iz ("$m$ massali"). Faqat birinchisi nuqson.
    ("birlik math ichida qiyshiq (5 $m$)",
     re.compile(r"\$\d[\d.,{}]*\$\s*\$\s*(?:m|s|kg|N|J|Vt|A|K)\s*\$")),
    ("proporsionallik tildasi", re.compile(r"(?<=[\w\}])\s~\s(?=[\w\\])")),
    ("indeks daraja bo'lib ketgan (h^3/h5)",
     re.compile(r"\$[a-zA-Z]\^\{\d\}\$/[a-zA-Z]\d")),
    # Ildiz ostida `$` -- matematikani yopib qo'yadi va hujjat kesiladi.
    ("ildiz ichida $ ajratkichi", re.compile(r"\\sqrt\{[^}]*\$")),
    # Yunon buyrug'idan keyin darhol harf: `\varthetax` -- aniqlanmagan buyruq.
    ("yunon buyrug'iga harf yopishgan",
     re.compile(r"\\(?:alpha|beta|gamma|delta|theta|vartheta|lambda|mu|nu|rho|"
                r"sigma|tau|phi|omega|pi)[a-zA-Z]")),
]

xato = 0
for nom, rx in qoidalar:
    n = len(rx.findall(t))
    holat = "OK  " if n == 0 else "XATO"
    if n:
        xato += 1
    print(f"{holat} {n:>4}  {nom}")

# Muvozanatlanmagan `$`
nomuvozanat = [i + 1 for i, q in enumerate(t.split("\n")) if q.count("$") % 2]
holat = "OK  " if not nomuvozanat else "XATO"
if nomuvozanat:
    xato += 1
print(f"{holat} {len(nomuvozanat):>4}  muvozanatlanmagan $ (qatorlar: {nomuvozanat[:5]})")

print(f"\nchizmalar: {t.count(chr(92) + 'shakl{')}   misollar: {t.count(chr(92) + 'misol{')}")
sys.exit(1 if xato else 0)
