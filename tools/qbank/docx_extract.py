# -*- coding: utf-8 -*-
"""Word (.docx) test fayllaridan savol, variant va javob kalitini ajratadi.

Fizika manbalarining katta qismi Word'da — PDF/OCR kerak emas. Lekin oddiy
teg tozalash **sonlarni jimgina buzadi**:

    50√3  →  "503"        (ildiz OMML ichida: <m:rad>)
    60°   →  "600"        (gradus yuqori indeks nol sifatida yozilgan)

Shuning uchun `word/document.xml` XML darajasida o'qiladi: OMML formulalari,
yuqori/quyi indekslar va jadval kataklari alohida ishlanadi.

Ishlatish:
    from docx_extract import savollar, kalitlar
    savollar(Path("1.1. Kinematika haqida tushuncha.docx"))
    kalitlar(Path("MEXANIKA TEST 2022 KALITLARI.docx"))
"""
from __future__ import annotations

import html
import re
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
V = "{urn:schemas-microsoft-com:vml}"

# Manbalarda apostrof to'rt xil yoziladi — qidiruv va dedup uchun bittaga keltiriladi.
APOSTROF = {"`": "'", "‘": "'", "’": "'", "ʻ": "'", "ʼ": "'"}

# Word maxsus shriftdagi (Symbol) glifni Private Use Area kodi bilan yozadi.
# Belgi YO'QOLMAYDI, lekin U+F0xx LaTeX'da renderlanmaydi va ko'p shriftda
# bo'sh ko'rinadi — savol jimgina buziladi.
# Mock korpusida atigi bittasi uchraydi: U+F010, 9 marta, 3 savolda.
# Fizikadan tasdiqlandi: 22-savol javobi M1/M2 = 4/π, variantlar
# «4/<F010>», «<F010>/2», «<F010>/4» — demak U+F010 = π.
XUSUSIY_BELGI = {
    # Telegram korpusida uchragan qo'shimchalar (`tg-09` aniqladi):
    # `Ag` -> `Ag+`, `1,810` -> `1,8·10`.
    "": "+", "": "·", "": "-", "": "=",
    "": "°", "": "×", "": "±",
    "": "π",
    # Standart Symbol shrifti xaritasi (kelajakdagi manbalar uchun):
    "": "π", "": "α", "": "β", "": "γ",
    "": "δ", "": "ε", "": "λ", "": "μ",
    "": "ω", "": "ρ", "": "σ", "": "τ",
    "": "Δ", "": "Ω", "": "Φ",
    "": "°", "": "√", "": "±", "": "∙",
    "": "∞", "": "≠", "": "≤", "": "≥",
}

# Variant belgisi. Uch nozik joy:
#  1. Manbada variant harfi ba'zan KIRILL yoziladi (А U+0410, В U+0412,
#     С U+0421, Е U+0415) — ko'z bilan farqlanmaydi, lotin naqsh esa
#     tanimaydi va variantlar bir-biriga yopishib ketadi.
#  2. `(` dan keyin kelgan harf variant EMAS, o'lchov birligi:
#     «tok kuchini (A) o'lchash mumkin» -> `A)` variant deb olinardi.
#  3. Harfdan oldin so'z bo'lmasligi kerak («masA)» kabi tasodif bo'lmasin).
VARIANT = re.compile(r"(?<![\(\w])([ABCDEFАВСЕ])\s*\)")

# Kirill ko'rinishdagi variant harflarini lotinga keltiramiz
KIRILL_HARF = {"А": "A", "В": "B", "С": "C", "Е": "E"}

# Variant matni shu belgilardan keyin davom etmaydi — ular keyingi bo'limning
# boshi. Ilgari ular oxirgi variantga yopishib qolardi.
VARIANT_CHEK = re.compile(
    r"\s*(?:Topshiriqlar\s*\(|Javob\s*:|JAVOBLAR|\[\s*\d+[,.]\d+\s*ball\s*\]"
    # Telegram korpusida yechim savol matniga yopishib keladi:
    #   «D) 12  To'g'ri javob – D. Yechilishi: … Manba: @kanal»
    # Kesilmasa OXIRGI variant butun yechimni yutadi (`FIZIKA @Talim_Live`
    # da 10/10 savolning D varianti shunday buzilgan edi).
    r"|To[’'`]?g[’'`]?ri\s+javob\s*[–—:-]|Yechilishi\s*:|Manba\s*:"
    # `NN-qism` seriyasida savollar orasida USUL SARLAVHASI turadi
    # («8) O'rtacha tezlik orqali yo'lni topish») va har bet pastida
    # KOLONTITUL («1. Kinematika · 10»). Ikkalasi ham oxirgi variantga
    # yopishib qolardi: `D) "48 9) Boshlang'ich tezlikni topish"`.
    r"|(?m)^\s*\d{1,2}\)\s+\S"
    r"|\d\.\s+\w+\s*·\s*\d+"
    # KALIT JADVALI bo'lim oxirida: «1b 2a 3d 4a 5d …». Innova
    # to'plamlarida u bo'limning OXIRGI savolining oxirgi variantiga
    # yopishadi va u bilan birga keyingi bo'lim sarlavhasi ham keladi
    # (`E) "s, kg, N. 1b 2a 3d … 2. To'g'ri chiziqli tekis harakat"`).
    # Har bo'limda bittadan savol shu sababdan yo'qolardi.
    r"|(?:\d{1,3}\s*[a-eA-E]\s+){3,})")

# Ochiq savollarda qog'oz shaklidagi javob chizig'i:
#   «Javob: a) ______________________________________________»
# U savolning MAZMUNIGA kirmaydi — bosma varaqda yozish uchun joy. Matnga
# tushib qolsa 90 mm enga sig'maydi va savol `overfull hbox` sababli
# `needs_human` bo'lib qoladi (har faylda ~7 ta, jami ~100 savol).
JAVOB_CHIZIGI = re.compile(r"\s*Javob\s*:\s*[a-dа-г]?\s*\)?\s*_{3,}\s*")
# Yolg'iz qolgan uzun chiziq (Javob so'zisiz)
UZUN_CHIZIQ = re.compile(r"\s*_{6,}\s*")
# Nuqtadan keyin: PROBEL, yoki probelsiz bo'lsa HARF.
# `\s+` majburiy bo'lganda `20.Elektromagnit …` kabi probelsiz savollar
# tanilmasdi («Aralash/7.docx» da 20, 21, 22-savollar butunlay yo'qolgan).
# Probelsiz holatda harf TALAB QILINADI — aks holda mavzu sarlavhasidagi
# `1.2. To'g'ri chiziqli harakat` dan «1-savol» yasalardi.
# Probelli shox saqlanadi, chunki savol matni sondan boshlanishi mumkin:
# `5. 3 kg massali jism …`.
SAVOL_BOSHI = re.compile(r"^\s*(\d{1,2})\s*\.(?:\s+|(?=[^\W\d_]))")


def _matematik_kursivni_tekislash(s: str) -> str:
    """Unicode matematik-kursiv harflarni oddiy ASCII ga keltiradi.

    Word formulani ba'zan U+1D400–U+1D7FF oralig'idagi belgilar bilan yozadi:
    `𝑚`, `𝑐`, `𝐴`, `𝜇`. Ko'z bilan oddiy harfdan farq qilmaydi, lekin
    Python uchun boshqa belgi — natijada `𝑚^{3}` bo'lagi formulaviy deb
    tanilmay `𝑚^{$3$}` bo'lib chiqardi va xelatex «Missing $ inserted»
    berib SAVOLNI UMUMAN YO'QOTARDI.

    Bir joyda tekislash regexlarni kengaytirishdan afzal: `stem_text`
    qidiruvi va `dedup_key` ham to'g'ri ishlaydi. LaTeX'da `$m$` baribir
    kursiv chiqadi, shuning uchun ma'no yo'qolmaydi.
    """
    if not any(0x1D400 <= ord(ch) <= 0x1D7FF for ch in s):
        return s
    natija = []
    for ch in s:
        kod = ord(ch)
        if 0x1D400 <= kod <= 0x1D7FF:
            tekis = unicodedata.normalize("NFKD", ch)
            natija.append(tekis if tekis else ch)
        else:
            natija.append(ch)
    return "".join(natija)


def normalize(s: str) -> str:
    """Apostrof, maxsus shrift glifi va ortiqcha bo'shliqni tartibga soladi."""
    s = _matematik_kursivni_tekislash(s)
    for xato, togri in APOSTROF.items():
        s = s.replace(xato, togri)
    for xususiy, togri in XUSUSIY_BELGI.items():
        if xususiy in s:
            s = s.replace(xususiy, togri)
    return re.sub(r"[ \t ]+", " ", s).strip()


# ─────────────────────────── XML → matn ───────────────────────────

# `m:acc` urg'u belgisi -> LaTeX buyrug'i. OMML da belgi ko'rsatilmasa
# standart qiymat sirkumfleks (\hat) hisoblanadi.
_URGU = {
    "⃗": r"\vec",    # ⃗  vektor
    "→": r"\vec",    # →  ba'zi hujjatlarda strelka shunday yoziladi
    "¯": r"\bar",    # ¯  o'rtacha qiymat
    "̄": r"\bar",    # ̄   birlashtiruvchi makron
    "ˉ": r"\bar",
    "̂": r"\hat",    # ̂   sirkumfleks
    "^": r"\hat",
    "˙": r"\dot",    # ˙  vaqt bo'yicha hosila
    "̇": r"\dot",
    "~": r"\tilde",
    None: r"\hat",
}


def _omml(el: ET.Element) -> str:
    """OMML formulasini o'qiladigan matnga aylantiradi.

    Qo'llab-quvvatlanadi: ildiz (`m:rad`), kasr (`m:f`), yuqori/quyi indeks
    (`m:sSup`, `m:sSub`, `m:sSubSup`), oldingi indeks (`m:sPre` — izotop),
    cheklovchi qavslar (`m:d`) va urg'u (`m:acc` — vektor, o'rtacha).
    Qolgani oddiy matn sifatida yig'iladi.

    Nega `m:sPre`, `m:d`, `m:acc` alohida kerak: ular ishlanmasa umumiy tarmoq
    bo'yicha yig'ish bolalarni ketma-ket yopishtiradi va son jimgina buziladi
    (²²⁵₈₈Ra -> «88225Ra»). Fizikada bu savolni yaroqsiz qiladi.
    """
    teg = el.tag
    if teg == f"{M}rad":
        daraja = el.find(f"{M}deg")
        ichi = _omml(el.find(f"{M}e")) if el.find(f"{M}e") is not None else ""
        d = _omml(daraja) if daraja is not None else ""
        return f"√[{d}]{ichi}" if d.strip() else f"√{ichi}"
    if teg == f"{M}f":
        num = el.find(f"{M}num")
        den = el.find(f"{M}den")
        return "(%s)/(%s)" % (_omml(num) if num is not None else "",
                              _omml(den) if den is not None else "")
    if teg in (f"{M}sSup", f"{M}sSub"):
        asos = el.find(f"{M}e")
        qism = el.find(f"{M}sup") or el.find(f"{M}sub")
        belgi = "^" if teg == f"{M}sSup" else "_"
        return "%s%s{%s}" % (_omml(asos) if asos is not None else "", belgi,
                             _omml(qism) if qism is not None else "")
    if teg == f"{M}sSubSup":
        asos = el.find(f"{M}e")
        sub, sup = el.find(f"{M}sub"), el.find(f"{M}sup")
        return "%s_{%s}^{%s}" % (_omml(asos) if asos is not None else "",
                                 _omml(sub) if sub is not None else "",
                                 _omml(sup) if sup is not None else "")
    if teg == f"{M}sPre":
        # Oldingi indeks — izotop yozuvi: ²²⁵₈₈Ra. Ishlanmasa uchala bo'lak
        # ketma-ket yopishib «88225Ra» bo'lib qoladi va savol buziladi.
        asos = el.find(f"{M}e")
        sub, sup = el.find(f"{M}sub"), el.find(f"{M}sup")
        return "^{%s}_{%s}%s" % (_omml(sup) if sup is not None else "",
                                 _omml(sub) if sub is not None else "",
                                 _omml(asos) if asos is not None else "")
    if teg == f"{M}d":
        # Cheklovchi: qavs turi `m:dPr` da; ko'rsatilmasa odatdagi ( ).
        pr = el.find(f"{M}dPr")
        bosh, oxir, ajratgich = "(", ")", "|"
        if pr is not None:
            b = pr.find(f"{M}begChr")
            o = pr.find(f"{M}endChr")
            s = pr.find(f"{M}sepChr")
            if b is not None:
                bosh = b.get(f"{M}val", "")
            if o is not None:
                oxir = o.get(f"{M}val", "")
            if s is not None:
                ajratgich = s.get(f"{M}val", "|")
        ichi = [_omml(e) for e in el.findall(f"{M}e")]
        return "%s%s%s" % (bosh, ajratgich.join(ichi), oxir)
    if teg == f"{M}acc":
        # Urg'u: vektor strelkasi, o'rtacha chizig'i va sh.k. Asos harf
        # yo'qolmasligi kerak — fizikada v va v⃗ ikki xil kattalik.
        pr = el.find(f"{M}accPr")
        chr_ = None
        if pr is not None:
            c = pr.find(f"{M}chr")
            if c is not None:
                chr_ = c.get(f"{M}val")
        asos = el.find(f"{M}e")
        ichi = _omml(asos) if asos is not None else ""
        return "%s{%s}" % (_URGU.get(chr_, r"\hat"), ichi)
    if teg == f"{M}t":
        return el.text or ""
    return "".join(_omml(bola) for bola in el)


def _run(el: ET.Element) -> str:
    """Bitta `w:r` — yuqori/quyi indeks saqlangan holda."""
    matn = "".join(t.text or "" for t in el.iter(f"{W}t"))
    if not matn:
        return ""
    rpr = el.find(f"{W}rPr")
    if rpr is not None:
        va = rpr.find(f"{W}vertAlign")
        if va is not None:
            qiymat = va.get(f"{W}val")
            if qiymat == "superscript":
                return "^{%s}" % matn
            if qiymat == "subscript":
                return "_{%s}" % matn
    return matn


def _aloqalar(z: zipfile.ZipFile) -> dict[str, str]:
    """`rId` -> `word/media/...` xaritasi.

    Rasmni SAVOLGA biriktirish uchun kerak. Ilgari har rasmli savolga
    hujjatning BUTUN media ro'yxati berilardi — qaysi rasm qaysi savolniki
    noma'lum bo'lib qolardi.
    """
    try:
        xml = z.read("word/_rels/document.xml.rels")
    except KeyError:
        return {}
    xarita: dict[str, str] = {}
    for r in ET.fromstring(xml):
        rid, nishon = r.get("Id"), r.get("Target") or ""
        if not rid or "media/" not in nishon:
            continue
        # Target odatda "media/image1.png" — zip ichidagi to'liq yo'lga keltiramiz
        xarita[rid] = "word/" + nishon.lstrip("./").removeprefix("word/")
    return xarita


def _paragraf(el: ET.Element, aloqalar: dict[str, str] | None = None
              ) -> tuple[str, list[str]]:
    """(matn, shu paragrafdagi rasm fayllari). Runs va OMML hujjat tartibida."""
    aloqalar = aloqalar or {}
    bolaklar: list[tuple[str, ET.Element]] = []
    rasmlar_p: list[str] = []
    for bola in el.iter():
        if bola.tag == f"{W}r":
            # Formula ichidagi run'lar `m:oMath` tarmog'ida — ular bu yerda
            # takrorlanmasligi uchun faqat matn tarmog'idagilari olinadi.
            bolaklar.append((_run(bola), bola))
        elif bola.tag == f"{M}oMath":
            bolaklar.append((_omml(bola), bola))
    # Rasm havolalari: DrawingML (`a:blip`) va eski VML (`v:imagedata`)
    for blip in el.iter(f"{A}blip"):
        rid = blip.get(f"{R}embed") or blip.get(f"{R}link")
        if rid and rid in aloqalar:
            rasmlar_p.append(aloqalar[rid])
    for im in el.iter(f"{V}imagedata"):
        rid = im.get(f"{R}id")
        if rid and rid in aloqalar:
            rasmlar_p.append(aloqalar[rid])

    ichkilar = set()
    for matn, el2 in bolaklar:
        if el2.tag == f"{M}oMath":
            ichkilar.update(id(x) for x in el2.iter(f"{W}r"))
    natija = "".join(m for m, e in bolaklar
                     if not (e.tag == f"{W}r" and id(e) in ichkilar))
    # Tartibni saqlab takrorni olib tashlaymiz
    yagona = list(dict.fromkeys(rasmlar_p))
    return normalize(html.unescape(natija)), yagona


def paragraflar(yol: Path | str) -> list[tuple[str, list[str]]]:
    """Hujjatning barcha paragraflari: (matn, shu paragrafdagi rasm fayllari)."""
    with zipfile.ZipFile(yol) as z:
        xml = z.read("word/document.xml")
        aloqalar = _aloqalar(z)
    ildiz = ET.fromstring(xml)
    return [_paragraf(p, aloqalar) for p in ildiz.iter(f"{W}p")]


def rasmlar(yol: Path | str) -> list[str]:
    """Hujjatga joylangan barcha rasm fayllari (savolga bog'lanmagan holda)."""
    with zipfile.ZipFile(yol) as z:
        return [n for n in z.namelist() if n.startswith("word/media/")]


# ─────────────────────────── savollar ───────────────────────────

def _prefikssiz(s: str) -> str:
    """Boshidagi bo'lim raqamini olib tashlaydi: '1.1. Kinematika' → 'Kinematika'."""
    return re.sub(r"^\s*\d+(?:\.\d+)*\.?\s*", "", s).strip()


def _variantlarni_ajrat(matn: str) -> tuple[str, dict[str, str]]:
    """`A) ... B) ... C) ... D) ...` ni savol matnidan ajratadi.

    Faqat `A)` dan boshlanadigan to'liq ketma-ketlik variant deb olinadi —
    savol matni ichidagi `1)`, `2)` sanoqlariga tegilmaydi.
    """
    joylar = [(KIRILL_HARF.get(m.group(1), m.group(1)), m.start(), m.end())
              for m in VARIANT.finditer(matn)]
    boshi = next((i for i, (h, _, _) in enumerate(joylar) if h == "A"), None)
    if boshi is None:
        return matn.strip(), {}

    # A-F: oddiy testda A-D, moslashtirish savollarida (33-35) A-F.
    # Ro'yxat ketma-ket kutiladi, shuning uchun ortiqcha harflar zarar qilmaydi:
    # E/F bo'lmasa shunchaki topilmaydi.
    kerak, variantlar = ["A", "B", "C", "D", "E", "F"], {}
    tanlangan = []
    for harf, bosh, tugash in joylar[boshi:]:
        if kerak and harf == kerak[0]:
            kerak.pop(0)
            tanlangan.append((harf, bosh, tugash))
    for i, (harf, bosh, tugash) in enumerate(tanlangan):
        chek = tanlangan[i + 1][1] if i + 1 < len(tanlangan) else len(matn)
        qiymat = matn[tugash:chek]
        # Oxirgi variantdan keyin keyingi bo'lim matni kelishi mumkin
        # («Topshiriqlar (33 – 35) …», «Javob: a) ____», ball belgisi).
        kesim = VARIANT_CHEK.search(qiymat)
        if kesim:
            qiymat = qiymat[:kesim.start()]
        variantlar[harf] = qiymat.strip(" .;")
    _yopishgan_variantlarni_ajrat(variantlar)
    return matn[:tanlangan[0][1]].strip(), variantlar


# Variant ichida qolib ketgan boshqa variant markeri — ajratish buzilganini
# bildiradi. Manba sababi odatda harf TAKRORLANISHI yoki TUSHIB QOLISHI:
#     «A) 13 B) 5 D) 14 D) 10»   (C o'rniga D terilgan)
#     «A) 34,3. E) 34,0. С) 33,5. D) 35»  (B yo'q, kirill С bor)
# Ajratuvchi ketma-ket A→B→C→D izlagani uchun uzilishdan keyingi hamma narsa
# oldingi variantga yopishib qoladi. Savol YO'QOLMAYDI, lekin variant matni
# buziladi va `qc_passed` bo'lib toza ko'rinadi — eng xavfli holat.
_QOLGAN_MARKER = re.compile(r"(?<![\(\w])[ABCDEFАВСЕ]\s*\)")


def variant_shubhali(variantlar: dict[str, str]) -> bool:
    """Variantlar ichida boshqa variant markeri qolganmi."""
    return any(_QOLGAN_MARKER.search(v or "") for v in variantlar.values())


# Probelsiz yopishgan variant: `…garmonik kamayadiC) o'zgarmaydi D) ortadi`.
# `VARIANT` buni topa olmaydi, chunki undagi `(?<![\(\w])` lookbehind harfdan
# keyingi variantni ATAYIN bloklaydi — usiz `(A)` o'lchov birligi va so'z
# ichidagi harflar variant deb olinardi. Lookbehind'ni bo'shatish butun
# korpusga xavf tug'diradi, shuning uchun tuzatish shu yerda, KUTILGAN
# harfni bilib turib qilinadi: noaniqlik yo'q, xavf ham yo'q.
def _yopishgan_variantlarni_ajrat(variantlar: dict[str, str]) -> None:
    """Bir variant ichiga yopishib qolgan keyingi variantlarni ajratadi."""
    for harf in list("ABCDE"):
        if harf not in variantlar:
            continue
        while True:
            keyingi = chr(ord(harf) + 1) if harf < "F" else None
            oxirgi = list(variantlar)[-1]
            if not keyingi or keyingi in variantlar or oxirgi != harf:
                break
            # Kutilgan harf KICHIK yozilgan bo'lishi ham mumkin
            # («B) … c) … D) …», 7.docx #18). Bu yerda noaniqlik yo'q:
            # harf aniq kutilgan, variant aniq oxirgi.
            m = re.search(rf"(?<=\S)\s*[{keyingi}{keyingi.lower()}]\s*\)\s*(?=\S)",
                          variantlar[harf])
            if not m:
                break
            qoldiq = variantlar[harf][m.end():]
            variantlar[harf] = variantlar[harf][:m.start()].strip(" .;")
            variantlar[keyingi] = qoldiq.strip(" .;")
            harf = keyingi


# «Topshiriqlar (33 – 35) va javob variant (A – F) larini moslashtiring»
MOSLASH = re.compile(
    r"Topshiriqlar\s*\(\s*(\d{1,2})\s*[–—-]\s*(\d{1,2})\s*\)", re.IGNORECASE)


def _moslashtirish_tuzat(bloklar: list[dict], xom: list[tuple]) -> None:
    """Moslashtirish savollarini (33-35) tiklaydi.

    Manbada uch savol BITTA A-F variantlar ro'yxatini va BITTA umumiy shartni
    baham ko'radi:

        Topshiriqlar (33 – 35) ... moslashtiring.
        <umumiy shart>
        33. ...   34. ...   35. ...
        A) 60  B) 80  C) 300  D) 16  E) 22  F) 120

    Oddiy ajratishda variantlar faqat OXIRGI savolga (35) tushadi, 33 va 34
    esa variantsiz va shartsiz qoladi — ya'ni 14 faylda 28 savol yaroqsiz
    bo'lardi. Bu funksiya variantlarni uchalasiga tarqatadi va umumiy shartni
    har biriga qo'shadi.
    """
    matnlar = [t for t, _ in xom]
    for i, t in enumerate(matnlar):
        m = MOSLASH.search(t or "")
        if not m:
            continue
        birinchi, oxirgi = int(m.group(1)), int(m.group(2))

        # Umumiy shart: markerdan keyingi, birinchi raqamli savolgacha bo'lgan
        # matn VA rasm. Rasm ko'pincha matnsiz paragrafda turadi va oddiy
        # ajratishda MARKERDAN OLDINGI savolga (32) yopishib qolardi —
        # ikki mustaqil tekshiruv shu xatoni topdi.
        shart_qismlari = []
        umumiy_rasmlar: list[str] = []
        for keyingi, rasm in xom[i + 1:i + 8]:
            if rasm:
                umumiy_rasmlar.extend(rasm)
            if not keyingi or not keyingi.strip():
                continue
            if SAVOL_BOSHI.match(keyingi):
                break
            shart_qismlari.append(keyingi.strip())
        umumiy_shart = " ".join(shart_qismlari)

        guruh = [b for b in bloklar if birinchi <= b["raqam"] <= oxirgi]
        if not guruh:
            continue
        # Variantlar guruhdagi eng to'liq to'plamdan olinadi (odatda oxirgisi)
        manba = max(guruh, key=lambda b: len(b.get("variantlar") or {}))
        umumiy_variantlar = dict(manba.get("variantlar") or {})
        if len(umumiy_variantlar) < 2:
            continue

        for b in guruh:
            b["variantlar"] = dict(umumiy_variantlar)
            if umumiy_shart and umumiy_shart not in b["matn"]:
                b["matn"] = f"{umumiy_shart} {b['matn']}".strip()
            b["moslashtirish"] = True
            if umumiy_rasmlar:
                b["rasm_fayllari"] = list(dict.fromkeys(
                    list(b["rasm_fayllari"]) + umumiy_rasmlar))
                b["rasm_bor"] = True

        # Rasm marker OLDIDAGI savolga xato biriktirilgan bo'lsa — olib tashlaymiz
        if umumiy_rasmlar:
            guruh_raqamlari = {b["raqam"] for b in guruh}
            for b in bloklar:
                if b["raqam"] in guruh_raqamlari:
                    continue
                qolgan = [r for r in b["rasm_fayllari"] if r not in umumiy_rasmlar]
                if len(qolgan) != len(b["rasm_fayllari"]):
                    b["rasm_fayllari"] = qolgan
                    b["rasm_bor"] = bool(qolgan)


def savollar(yol: Path | str) -> list[dict]:
    """Test faylidagi savollar ro'yxati.

    Har element: `raqam`, `matn`, `variantlar` ({A..D}), `rasm_bor`,
    `rasm_fayllari`.
    """
    yol = Path(yol)
    media = rasmlar(yol)
    xom = paragraflar(yol)
    # Hujjat sarlavhasi takroriy nusxa boshida yana uchraydi. Takror `1.` dan
    # aniqlanadi, sarlavha esa undan oldin keladi — himoyasiz qolsa oldingi
    # savolning oxirgi variantiga yopishib ketadi.
    # Takrorda raqam prefiksi ("1.1. ") tushib qolishi mumkin — usiz solishtiriladi.
    sarlavha = _prefikssiz(next((m for m, _ in xom if m), ""))

    bloklar: list[dict] = []
    kutilgan = 1
    joriy: dict | None = None

    for matn, rasm in xom:
        if matn and sarlavha and _prefikssiz(matn) == sarlavha:
            continue
        # «JAVOBLAR (sana) 1 A 2 B …» bloki hujjat oxirida keladi va oxirgi
        # savolga yopishib qolardi. Kalitni `kalitlar_inline()` alohida o'qiydi.
        if matn and KALIT_MARKER.search(matn):
            break
        # Rasm ko'pincha matnsiz paragrafda turadi — bo'shini o'tkazishdan
        # oldin joriy savolga biriktiriladi.
        if not matn:
            if joriy is not None and rasm:
                joriy["rasm_bor"] = True
                joriy["rasmlar"].extend(rasm)
            continue
        m = SAVOL_BOSHI.match(matn)
        # Yangi savol faqat kutilgan raqam kelganda boshlanadi — matn ichidagi
        # sonlar (masalan "100. ") tasodifan savol deb olinmaydi.
        # Manba fayllarda test ikki marta bosilgan bo'lishi mumkin: raqam
        # `1` ga qaytsa, bu yangi nusxaning boshlanishi.
        # `kutilgan + 1` ham qabul qilinadi: oldingi savol boshqa paragrafning
        # ICHIGA yopishib ketgan bo'lsa (u keyin `_yopishgan_savollarni_ajrat`
        # da ajratiladi), hisoblagich bir qadam orqada qoladi va yangi
        # paragraf boshidagi to'g'ri raqam tanilmay qolardi:
        #   par 12: «… D) 1/59. Yukning …»   -> 8 va 9 birga, kutilgan=9
        #   par 13: «10. Yukning …»          -> 10 ≠ 9, tanilmasdi
        # Mock korpusida raqamlash uzluksiz, shuning uchun bu shart u yerda
        # umuman ishga tushmaydi.
        # Paragraf BOSHIDAGI raqam ishonchli signal (matn ichidagi sondan
        # farqli), shuning uchun oldinga kichik sakrash ham qabul qilinadi:
        # oldingi savollar boshqa paragrafning ichiga yopishib ketgan bo'lsa
        # hisoblagich orqada qoladi. `1.2 Dinamika` da tirqishlar
        # 3 -> 5 -> 10 -> 11 ko'rinishida.
        # Mock korpusida raqamlash uzluksiz — u yerda bu shart ishga tushmaydi.
        raqam_m = int(m.group(1)) if m else 0
        yangi = m and (raqam_m == 1 or kutilgan <= raqam_m <= kutilgan + 6)
        if yangi:
            if joriy:
                bloklar.append(joriy)
            raqam = int(m.group(1))
            joriy = {"raqam": raqam, "xom": matn[m.end():],
                     "rasm_bor": bool(rasm), "rasmlar": list(rasm)}
            kutilgan = raqam + 1
        elif joriy is not None:
            joriy["xom"] += " " + matn
            joriy["rasm_bor"] = joriy["rasm_bor"] or bool(rasm)
            joriy["rasmlar"].extend(rasm)
    if joriy:
        bloklar.append(joriy)

    # Takroriy nusxa — birinchisi qoladi
    korilgan: set[int] = set()
    yagona = []
    for b in bloklar:
        if b["raqam"] in korilgan:
            continue
        korilgan.add(b["raqam"])
        yagona.append(b)

    natija = []
    for b in yagona:
        xom_matn = normalize(b["xom"])
        # Qog'oz shaklidagi javob chizig'ini olib tashlaymiz — u savolning
        # mazmuniga kirmaydi, lekin 90 mm enga sig'may `overfull hbox`
        # beradi va savolni `needs_human` ga tushirib yuboradi.
        xom_matn = JAVOB_CHIZIGI.sub(" ", xom_matn)
        xom_matn = UZUN_CHIZIQ.sub(" ", xom_matn)
        xom_matn = re.sub(r"\s{2,}", " ", xom_matn).strip()
        savol, variantlar = _variantlarni_ajrat(xom_matn)
        savol, manba_javob = _javobni_ajrat(savol, variantlar)
        # Tartibni saqlab takrorni olib tashlaymiz: bitta rasm bir paragrafda
        # bir necha marta havola qilingan bo'lishi mumkin.
        oz_rasmlari = list(dict.fromkeys(b["rasmlar"]))
        natija.append({
            "raqam": b["raqam"], "matn": savol, "variantlar": variantlar,
            "moslashtirish": False,
            "rasm_bor": b["rasm_bor"],
            # Faqat SHU savolning rasmlari. Havola topilmasa (eski VML yoki
            # buzuq rels) butun ro'yxatga qaytmaymiz — bo'sh qoldiramiz,
            # shunda muammo darvozada ko'rinadi, jimgina o'tib ketmaydi.
            "rasm_fayllari": oz_rasmlari,
            "manba_javob": manba_javob,
        })
    natija = _yopishgan_savollarni_ajrat(natija)
    _moslashtirish_tuzat(natija, xom)
    if not natija:
        # RAQAMSIZ hujjat: `Grafikli Masala.docx` da savollar umuman
        # raqamlanmagan, shuning uchun `SAVOL_BOSHI` hech narsa topmaydi va
        # fayl butunlay yo'qoladi (25 ga yaqin savol). Tuzilishi muntazam:
        # savol matni -> (rasm) -> `A) … B) … C) … D) …` paragrafi.
        # Faqat 0 savol chiqqanda ishga tushadi — raqamli fayllarga
        # umuman ta'sir qilmaydi.
        natija = _raqamsiz_savollar(xom)
    return natija


def _raqamsiz_savollar(xom: list[tuple]) -> list[dict]:
    """Raqamlanmagan hujjatdan savollarni ajratadi.

    Variantlar paragrafi savolning oxirini bildiradi; undan oldingi
    matnli paragraflar savol matni, oradagi rasmlar shu savolniki.
    Raqam hujjatda yo'q — tartib bo'yicha 1 dan beriladi.
    """
    natija: list[dict] = []
    matnlar: list[str] = []
    rasmlar: list[str] = []
    for matn, rasm in xom:
        if rasm:
            rasmlar.extend(rasm)
        matn = normalize(matn or "")
        if not matn:
            continue
        savol, variantlar = _variantlarni_ajrat(matn)
        if len(variantlar) < 4:
            matnlar.append(matn)
            continue
        # Variantlar paragrafi topildi — undan oldingi matn savolning o'zi.
        # `savol` bo'sh emas bo'lsa (variantlar savol bilan bir paragrafda)
        # u ham qo'shiladi.
        bosh = " ".join([*matnlar, savol]).strip()
        matnlar, oz_rasmlari = [], list(dict.fromkeys(rasmlar))
        rasmlar = []
        if not bosh:
            continue
        natija.append({
            "raqam": len(natija) + 1,
            "matn": bosh,
            "variantlar": variantlar,
            "moslashtirish": False,
            "rasm_bor": bool(oz_rasmlari),
            "rasm_fayllari": oz_rasmlari,
            "manba_javob": None,
        })
    return natija


# Ochiq savol oxiridagi «Javob: 100». Muallif javobni savol matniga qo'shib
# yozgan — u matnda qolsa BANKGA JAVOBI KO'RINIB TURGAN SAVOL tushadi,
# ya'ni savol o'quvchi uchun ma'nosiz bo'lib qoladi.
# Faqat MATN OXIRIDA va faqat variantsiz (ochiq) savolda kesiladi: MCQ da
# «Javob:» so'zi shart bo'lagi bo'lishi mumkin.
OXIRGI_JAVOB = re.compile(r"\bJavob\s*:\s*(.+?)\s*$", re.IGNORECASE)


def _javobni_ajrat(savol: str, variantlar: dict) -> tuple[str, str | None]:
    """Matn oxiridagi «Javob: X» ni kesib, javobni alohida qaytaradi."""
    if variantlar:
        return savol, None
    m = OXIRGI_JAVOB.search(savol)
    if not m:
        return savol, None
    return savol[:m.start()].strip(" .;"), m.group(1).strip()


def _yopishgan_naqsh(kutilgan: int) -> re.Pattern:
    """Aynan `kutilgan` raqamli savol boshini qidiradigan naqsh.

    NEGA ixtiyoriy `\\d{1,2}` EMAS: u ochko'z bo'lib oldingi variantning
    sonidan raqam o'g'irlaydi va ketma-ketlik buziladi —
        «D) 0,857. Ikkita yuk…»  ->  «57» olinardi, kerak «7»
        «D) 2,45. K nuqtadan…»   ->  «45» olinardi, kerak «5»
    Kutilgan raqamni bilib turib aynan shuni qidirish bu muammoni
    butunlay yo'q qiladi va `5F4.` kabi holatlarni ham to'g'ri ajratadi.
    """
    # `(?<![,/])` — raqam O'NLIK KASR yoki KASR MAXRAJINING davomi
    # bo'lmasligi shart. NUQTA ataylab ro'yxatda YO'Q: bu korpusda o'nlik
    # ajratgich vergul (`0,8`), nuqta esa aksincha savol raqamining o'z
    # tinishi — `D) 2.16. AB buyumning …` («D) 2.» + «16-savol») va
    # `… o'ng tomonda.19. Rasmda …`. Nuqta taqiqlanganda 4.3 va 4.4
    # fayllaridan oltita savol yo'qolardi.
    # Savol matni endi ham skanerlanadi va u yerda `sinα=0,8.` kabi yozuv
    # uchraydi: usiz mock korpusidagi 7-savoldan soxta «8-savol» yasalib,
    # faylda 45 o'rniga 46 birlik chiqardi.
    # RAQAMNI taqiqlab bo'lmaydi (`(?<![\d.,])`): yopishgan savolda oxirgi
    # variant aynan butun son bilan tugaydi — `D)20014.` (D=200, savol 14),
    # `D)1828.` (D=18, savol 28). U variant «Aralash» papkasida 38 savolni
    # yutib yuborgan, 9.docx dan 30 tadan 4 tasi qolgan.
    # `/` ham chetlatiladi: `h/L=2/7.` da «7.» savol boshi EMAS, kasrning
    # maxraji. Usiz 3.docx dagi 6-savol ikkiga bo'linib, ikkita «7-savol»
    # paydo bo'lardi.
    return re.compile(rf"(?<=\S)\s*(?<![,/]){kutilgan}\s*\.\s*(?=\S)")


def _yopishgan_savollarni_ajrat(savollar_royxati: list[dict]) -> list[dict]:
    """Bir paragrafga siqilgan savollarni ajratadi.

    «Fizika testlar» korpusida muallif savollarni yangi qatordan boshlamagan,
    shuning uchun `SAVOL_BOSHI` (u qator boshiga bog'langan) ularni topmaydi
    va matn OXIRGI VARIANT ichiga yutilib ketadi. Matn yo'qolmaydi, lekin
    savol sifatida ko'rinmaydi: bitta faylda 25 savoldan 3 tasi chiqardi.
    """
    natija: list[dict] = []
    navbat = list(savollar_royxati)
    while navbat:
        q = navbat.pop(0)
        # Keyingi savol savol MATNI ichida ham, ISTALGAN variant ichida ham
        # bo'lishi mumkin. FAQAT oxirgi variantni tekshirish yetarli emas:
        # `Aralash/8.docx` da 7-savol 6-savolning B variantiga yopishgan, C va
        # D esa allaqachon 7-savolniki bo'lib 6-savolga o'tib ketgan. U holda
        # 7-savol yo'qolar, 6-savol esa JIMGINA buzuq saqlanardi.
        # Shuning uchun bo'laklarni tartib bilan ko'rib chiqamiz va topilgan
        # joydan KEYINGI variantlarni ham qoldiqqa qaytaramiz.
        variantlar = q["variantlar"]
        naqsh = _yopishgan_naqsh(q["raqam"] + 1)
        harflar = list(variantlar)
        bolaklar = [(None, q["matn"])] + [(h, variantlar[h]) for h in harflar]
        topildi = None
        for i, (harf, bolak) in enumerate(bolaklar):
            m = naqsh.search(bolak)
            if m:
                topildi = (i, harf, bolak, m)
                break
        if topildi is None:
            natija.append(q)
            continue
        i, harf, bolak, m = topildi
        if harf is None:
            q["matn"] = bolak[:m.start()].strip(" .;")
        else:
            variantlar[harf] = bolak[:m.start()].strip(" .;")
        # Topilgan bo'lakdan keyingi variantlar keyingi savolniki — ularni
        # xom ko'rinishga qaytarib qoldiqqa qo'shamiz va qayta ajratamiz.
        keyingilar = [f"{h}) {variantlar[h]}" for h, _ in bolaklar[i + 1:]]
        for h, _ in bolaklar[i + 1:]:
            variantlar.pop(h, None)
        qoldiq = " ".join([bolak[m.end():]] + keyingilar)
        # Kesilgan variant ichida yana probelsiz variantlar qolgan bo'lishi
        # mumkin (`…kamaydiC) o'zgarmaydi D) ortadi`) — ular `_variantlarni_ajrat`
        # dan o'tmagani uchun shu yerda alohida ajratiladi.
        _yopishgan_variantlarni_ajrat(variantlar)
        savol, yangi_variantlar = _variantlarni_ajrat(qoldiq)
        savol, yangi_javob = _javobni_ajrat(savol, yangi_variantlar)
        natija.append(q)
        # RASMLAR: bir paragrafdagi rasmlar hujjatda matn ichida joylashgan,
        # lekin `_paragraf` ularni matn ofsetisiz yig'adi — shuning uchun
        # ajratilgandan keyin qaysi rasm qaysi savolniki ekanini MATNDAN
        # bilib bo'lmaydi. Taxmin qilib taqsimlash umuman taqsimlamaslikdan
        # yomonroq: savol jimgina begona chizma bilan saqlanardi.
        # Shuning uchun ota-savolning rasmlari NOMZOD sifatida uzatiladi —
        # hech narsa yo'qolmaydi, ammo hech narsa avtomatik biriktirilmaydi.
        # Yechuvchi (odam yoki agent) shu ro'yxatdan to'g'risini tanlaydi.
        nomzodlar = list(q.get("rasm_fayllari") or []) + list(
            q.get("nomzod_rasmlar") or [])
        navbat.insert(0, {
            "raqam": q["raqam"] + 1,
            "matn": normalize(savol),
            "variantlar": yangi_variantlar,
            "moslashtirish": False,
            "rasm_bor": False,
            "rasm_fayllari": [],
            "nomzod_rasmlar": list(dict.fromkeys(nomzodlar)),
            "manba_javob": yangi_javob,
        })
    return natija


# ─────────────────── hujjat ichidagi javob kaliti ───────────────────

# Mock fayllar oxirida: «JAVOBLAR (07.04.2024) 1 A 2 B … 35 E a) b) 36 12 4√3 …»
# DIQQAT: `re.IGNORECASE` va erkin `search` ATAYIN ISHLATILMAYDI.
# Fizika savollarining matnida «keltirilgan javoblardan qaysi biri…» iborasi
# juda tez uchraydi. Erkin qidiruv uni kalit bloki deb olib `savollar()` ni
# o'sha yerda to'xtatardi — «Aralash» papkasida 19.docx dan 0 savol,
# 18/23.docx dan 1 tadan savol chiqqan. Yomonrog'i, `kalitlar_inline()`
# variant harflarini yig'ib SOXTA kalit qaytarardi va import mavjud
# bo'lmagan javob bilan solishtirardi.
# Shart: paragraf BOSHIDA va BOSH HARFLARDA. Mock korpusidagi haqiqiy blok
# («JAVOBLAR (07.04.2024) 1 A 2 B …») shu shaklda yozilgan.
# Bir paragrafda raqam-harf juftligini TALAB QILIB BO'LMAYDI — mock'da
# sarlavha alohida paragrafda turadi, u shart 825 savolni buzardi.
KALIT_MARKER = re.compile(r"^[^\w]*JAVOBLAR\b")
# MCQ juftligi. Manbada tartib buzilgan bo'lishi mumkin (03.12.2023 faylida
# «33 C 34 F 35 A» dan keyin «1 B 2 D …» keladi) — regex tartibga bog'liq emas.
KALIT_MCQ = re.compile(r"\b(\d{1,2})\s+([A-F])\b")
# MCQ va ochiq javoblar orasidagi ustun sarlavhasi
KALIT_AB = re.compile(r"\ba\)\s*b\)")
# Ochiq savol raqami: 36-45
KALIT_OCHIQ_BOSHI = re.compile(r"\b(3[6-9]|4[0-5])\b")
# Son bilan boshlanadigan bo'lak (ishora va o'nlik vergul hisobga olinadi)
_SONLI = re.compile(r"^[+\-–—]?\d")


def kalit_bloki(yol: Path | str) -> str | None:
    """Hujjat oxiridagi xom «JAVOBLAR …» matni. Topilmasa `None`."""
    paras = [t for t, _ in paragraflar(yol)]
    joylar = [i for i, t in enumerate(paras) if KALIT_MARKER.search(t)]
    if not joylar:
        return None
    i = joylar[-1]
    return normalize(" ".join(t for t in paras[i:] if t.strip()))


def _ochiq_ajrat(bolak: str) -> tuple[str, str]:
    """«10 m/s 120 m» -> ('10 m/s', '120 m').

    Ikki javob bo'shliq bilan ajratilgan, LEKIN javobning o'zida ham bo'shliq
    bo'ladi (birlik, «marta ortgan»). Shuning uchun oddiy `split()` yaramaydi.

    Qoida: ikkinchi javob odatda yangi SON dan boshlanadi. Ikkita sonli
    bo'lak topilsa, ikkinchisidan kesamiz. Topilmasa (ikkalasi ham formula:
    «m/2 mc^{2}/2») teng ikkiga bo'lamiz. Bu **evristika** — shuning uchun
    javob mustaqil yechim bilan solishtiriladi (QC qatlami), kalitga
    ko'r-ko'rona ishonilmaydi.
    """
    tokenlar = bolak.split()
    if not tokenlar:
        return "", ""
    if len(tokenlar) == 1:
        return tokenlar[0], ""
    sonli = [i for i, t in enumerate(tokenlar) if _SONLI.match(t)]
    if len(sonli) >= 2:
        kesish = sonli[1]
    elif len(sonli) == 1 and sonli[0] > 0:
        # Bitta sonli bo'lak bor va u boshida emas — demak ikkinchi javob
        # aynan shu yerdan boshlanadi: «o'zgarmaydi | 1,25 marta kamayadi».
        kesish = sonli[0]
    else:
        kesish = (len(tokenlar) + 1) // 2
    kesish = max(1, min(kesish, len(tokenlar) - 1))
    return " ".join(tokenlar[:kesish]), " ".join(tokenlar[kesish:])


# ─────────────────── rang bilan belgilangan kalit ───────────────────

# Ba'zi manbalarda javob kaliti alohida blok ham, alohida fayl ham emas —
# TO'G'RI VARIANT HARFI QIZIL RANGDA terilgan. Bu «Bo'limlar bo'yicha
# Nazorat testlar» ning 27 faylida va «Aralash» ning yarmida shunday.
# Ularsiz o'sha savollar solishtiruvsiz saqlanardi: agent javobi yagona
# manba bo'lib, xatosi ushlanmasdan bankka kirardi.
QIZIL = re.compile(r"^(FF0000|EE0000|C00000|DD0000|E00000|FF3300)$", re.I)
# Qizil bo'lakdagi variant harfi. Run'lar bo'linib ketgani uchun bir
# paragrafdagi qo'shni qizil run'lar birlashtirilib qidiriladi.
_RANGLI_HARF = re.compile(r"\b([ABCDEFАВСЕ])\s*\)")
_YAKKA_HARF = re.compile(r"^\s*([ABCDEFАВСЕ])\s*\)?\s*$")


def _qizil_matn(p: ET.Element) -> str:
    """Paragrafdagi qizil belgilangan matn (tartib saqlanadi)."""
    bolaklar = []
    for r in p.iter(f"{W}r"):
        rpr = r.find(f"{W}rPr")
        if rpr is None:
            continue
        rang = rpr.find(f"{W}color")
        if rang is None or not QIZIL.match(rang.get(f"{W}val") or ""):
            continue
        bolaklar.append("".join(t.text or "" for t in r.iter(f"{W}t")))
    return normalize(html.unescape("".join(bolaklar)))


def _variantdan_harf(qizil: str, variantlar: dict) -> str | None:
    """Qizil matn qaysi variantning MATNI ekanini aniqlaydi.

    Manbada ba'zan harf emas, javob matnining o'zi bo'yalgan. Faqat
    BITTA variantga mos kelsa qaytariladi — ikki variantga mos kelsa
    (masalan `2` ham A, ham C da bo'lsa) kalit noaniq, tashlanadi.
    """
    q = qizil.strip(" .;)")
    if len(q) < 1:
        return None
    mos = [h for h, v in variantlar.items() if v.strip(" .;") == q]
    return mos[0] if len(mos) == 1 else None


def kalitlar_rangdan(yol: Path | str) -> dict[int, str]:
    """Qizil rangli variant harflaridan kalit yig'adi.

    Ishonchsiz bo'lsa BO'SH lug'at qaytaradi — chala kalit soxta «javob
    nizosi» yasab, agentning to'g'ri javobini xato deb belgilardi.
    Ishonch shartlari: bitta savolga bitta harf, va topilgan kalitlar
    savollar sonining kamida yarmini qoplaydi.
    """
    with zipfile.ZipFile(yol) as z:
        ildiz = ET.fromstring(z.read("word/document.xml"))
    savol_variantlari = {q["raqam"]: q["variantlar"] for q in savollar(yol)}

    kalit: dict[int, str] = {}
    nizoli: set[int] = set()
    joriy = 0
    for p in ildiz.iter(f"{W}p"):
        matn = normalize(html.unescape(
            "".join(t.text or "" for t in p.iter(f"{W}t"))))
        m = SAVOL_BOSHI.match(matn)
        if m:
            joriy = int(m.group(1))
        if not joriy:
            continue
        qizil = _qizil_matn(p)
        if not qizil:
            continue
        harflar = {KIRILL_HARF.get(h, h) for h in _RANGLI_HARF.findall(qizil)}
        if not harflar:
            yh = _YAKKA_HARF.match(qizil)
            if yh:
                harflar = {KIRILL_HARF.get(yh.group(1), yh.group(1))}
        if not harflar:
            # Harf emas, javob MATNI bo'yalgan bo'lishi mumkin.
            h = _variantdan_harf(qizil, savol_variantlari.get(joriy, {}))
            if h:
                harflar = {h}
        if len(harflar) != 1:
            if harflar:
                nizoli.add(joriy)     # bir savolda bir necha harf qizil
            continue
        harf = harflar.pop()
        if kalit.get(joriy, harf) != harf:
            nizoli.add(joriy)
        kalit[joriy] = harf

    for n in nizoli:
        kalit.pop(n, None)
    if not kalit:
        return {}
    # Qamrov past bo'lsa bu kalit emas, tasodifiy qizil matn (ba'zi
    # fayllarda atigi 1-4 ta qizil harf bor — ular sarlavha yoki izoh).
    savol_soni = max(kalit)
    if len(kalit) < savol_soni / 2:
        return {}
    return kalit


def kalitlar_inline(yol: Path | str) -> dict:
    """Hujjat ichidagi javob kaliti.

    Qaytadi: `{1: 'A', …, 35: 'E', '36a': '12', '36b': '4√3', …}`.
    MCQ kalitlari butun son, ochiq javoblar `'<raqam><a|b>'` satr kaliti bilan.
    Kalit bloki topilmasa bo'sh lug'at (ba'zi manbalarda kalit alohida faylda).
    """
    blok = kalit_bloki(yol)
    if not blok:
        return {}

    ab = KALIT_AB.search(blok)
    mcq_qismi = blok[:ab.start()] if ab else blok
    ochiq_qismi = blok[ab.end():] if ab else ""

    natija: dict = {}
    for raqam, harf in KALIT_MCQ.findall(mcq_qismi):
        n = int(raqam)
        if 1 <= n <= 35:
            natija[n] = harf

    # Ochiq qism: raqam boshlanish joylari bo'yicha bo'laklarga ajratamiz
    joylar = [(m.start(), int(m.group(1))) for m in KALIT_OCHIQ_BOSHI.finditer(ochiq_qismi)]
    # Bir xil raqam ikki marta uchrasa (javob ichida «40» soni bo'lsa) —
    # faqat birinchi, ya'ni o'sib boruvchi ketma-ketlikni olamiz.
    tozalangan: list[tuple[int, int]] = []
    kutilgan = 36
    for joy, n in joylar:
        if n == kutilgan:
            tozalangan.append((joy, n))
            kutilgan += 1
    for idx, (joy, n) in enumerate(tozalangan):
        oxir = tozalangan[idx + 1][0] if idx + 1 < len(tozalangan) else len(ochiq_qismi)
        bolak = ochiq_qismi[joy:oxir].strip()
        bolak = bolak[len(str(n)):].strip()      # raqamning o'zini olib tashlaymiz
        a, b = _ochiq_ajrat(bolak)
        natija[f"{n}a"] = a
        if b:
            natija[f"{n}b"] = b
    return natija


# ─────────────────────────── kalitlar ───────────────────────────

def kalitlar(yol: Path | str) -> dict[str, dict[int, str]]:
    """Javob kaliti fayllaridagi onlik jadvallar.

    Jadvalning birinchi qatori — `0..9` ustun sarlavhalari, keyingi qatorlar
    boshida o'nlik turadi. Savol raqami = o'nlik*10 + ustun. Birinchi katak
    (0-savol) bo'sh — o'tkazib yuboriladi.

    Qism mavzu nomi jadvalning **oldidagi** paragrafda yoziladi.
    """
    with zipfile.ZipFile(yol) as z:
        ildiz = ET.fromstring(z.read("word/document.xml"))
    tana = ildiz.find(f"{W}body")
    if tana is None:
        return {}

    natija: dict[str, dict[int, str]] = {}
    oxirgi_sarlavha = ""
    for bola in tana:
        if bola.tag == f"{W}p":
            matn = _paragraf(bola)[0]
            if matn:
                oxirgi_sarlavha = matn
            continue
        if bola.tag != f"{W}tbl":
            continue

        javoblar: dict[int, str] = {}
        for tr in bola.iter(f"{W}tr"):
            kataklar = [" ".join(_paragraf(p)[0] for p in tc.iter(f"{W}p")).strip()
                        for tc in tr.iter(f"{W}tc")]
            if not kataklar or not kataklar[0].isdigit():
                continue          # ustun sarlavhalari qatori
            onlik = int(kataklar[0])
            for ustun, qiymat in enumerate(kataklar[1:]):
                harf = normalize(qiymat).upper()
                if harf in ("A", "B", "C", "D"):
                    javoblar[onlik * 10 + ustun] = harf
        if javoblar and oxirgi_sarlavha:
            natija[oxirgi_sarlavha] = javoblar
    return natija
