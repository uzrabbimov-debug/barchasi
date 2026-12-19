# -*- coding: utf-8 -*-
"""PREMIUM_INNOVA workbooklaridan bot test bazasi uchun savol yozuvlari.

Manba: `fanlar/fizika/PREMIUM_INNOVA/**/misollar.tex` (143 mavzu, 6135
savol). Har savol mustaqil yechilgan va kaliti manba bilan
solishtirilgan — shuning uchun bot bazasi ham faqat shu yerdan quriladi.

DBga YOZMAYDI. Chiqish:
    data/fanlar/fizika/03_test_baza/inova_savollar.jsonl  (har qator bitta savol)
    data/fanlar/fizika/03_test_baza/inova_mavzular.json   (mavzu + preambula makrolari)

Uch qoida bu skriptning mazmuni:

  1. O'QUVCHIGA ICHKI IZOH CHIQMAYDI. `\\manba{}` ning asosiy jumlasidan
     keyingi hamma narsa va kalit/manba haqida gapiruvchi `\\qadam`
     qadamlari `izoh_ichki` ga ajratiladi. Ko'rinadigan matnda izoh
     qolsa, savol nashrga chiqmaydi.
  2. SAVOL TO'QILMAYDI. Manba turi (`original` / `asosida` / `mualliflik`)
     belgilanadi; nashrga faqat `original` chiqadi.
  3. KALIT ZIDDIYATI YO'QOLMAYDI. `source_key_conflicts.json` dagi 66
     yozuvning har biri aniq bitta savolga bog'lanishi shart.
     069+ da `Q<n>` — mavzudagi `\\textbf{n.}`; legacy (002–061) da —
     `\\manba` dagi manba savol raqami.

Nashr qarori (`nashr`, `yashirish_sabablari`) shu yerda bir marta
hisoblanadi — import skripti uni o'zgartirmaydi.

Ishlatish:
    python tools/qbank/inova_ajrat.py            # ajratadi + darvoza
    python tools/qbank/inova_ajrat.py --tekshir  # faqat darvoza, fayl yozmaydi
"""
from __future__ import annotations

import collections
import io
import json
import os
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PREM = ILDIZ / "fanlar" / "fizika" / "PREMIUM_INNOVA"
CHIQISH = ILDIZ / "data" / "fanlar" / "fizika" / "03_test_baza"
JAMI_KUTILGAN_ZIDDIYAT = 66

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# ── qavs bilan ishlash ───────────────────────────────────────────────
def qavs_ichi(s: str, boshi: int) -> tuple[str, int]:
    """`s[boshi] == '{'` bo'lsa, mos yopuvchi qavsgacha ichini qaytaradi.

    Qaytadi: (ichi, yopuvchi qavsdan keyingi indeks). Topilmasa ("", -1).
    """
    if boshi >= len(s) or s[boshi] != "{":
        return "", -1
    chuqur = 0
    i = boshi
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            chuqur += 1
        elif c == "}":
            chuqur -= 1
            if chuqur == 0:
                return s[boshi + 1:i], i + 1
        i += 1
    return "", -1


def buyruq_argumentlari(s: str, nom: str) -> list[tuple[int, int, str]]:
    """`\\nom{...}` ning hamma uchrashuvlari: (boshi, oxiri, ichi)."""
    natija = []
    kalit = "\\" + nom + "{"
    i = 0
    while True:
        b = s.find(kalit, i)
        if b < 0:
            return natija
        ich, oxir = qavs_ichi(s, b + len(kalit) - 1)
        if oxir < 0:
            return natija
        natija.append((b, oxir, ich))
        i = oxir


def ustun_ajrat(matn: str) -> tuple[str, str]:
    """savolyechim tanasini (savol, yechim) ga bo'ladi.

    `PREMIUM_INNOVA/00_INDEX/skriptlar/mashq.py::ustun_ajrat` bilan aynan
    bir xil: faqat qavs va muhit chuqurligi 0 bo'lgan `&`.
    """
    chuqur = 0
    muhit = 0
    i = 0
    n = len(matn)
    while i < n:
        c = matn[i]
        if c == "\\":
            if matn.startswith("\\begin{", i):
                muhit += 1
            elif matn.startswith("\\end{", i):
                muhit -= 1
            i += 2
            continue
        if c == "{":
            chuqur += 1
        elif c == "}":
            chuqur -= 1
        elif c == "&" and chuqur == 0 and muhit == 0:
            return matn[:i], matn[i + 1:]
        i += 1
    return matn, ""


def izohsiz(matn: str) -> str:
    """LaTeX izohlarini (`%` dan qator oxirigacha) olib tashlaydi.

    `\\%` — foiz belgisi, izoh emas. `%` bilan tugagan qator keyingi
    qatorga qo'shiladi (`\\misolturi{..}%\\n{..}` holati).
    """
    chiqish = []
    for qator in matn.split("\n"):
        m = re.search(r"(?<!\\)%", qator)
        if m:
            chiqish.append(qator[:m.start()])
            chiqish.append("\x00")
        else:
            chiqish.append(qator)
            chiqish.append("\n")
    s = "".join(chiqish)
    return re.sub(r"\x00[ \t]*", "", s)


# ── muhit bloklari (chizma) ──────────────────────────────────────────
def muhit_bloki(s: str, nom: str, i: int = 0) -> tuple[int, int]:
    """`\\begin{nom}` ... mos `\\end{nom}` (ichma-ich hisobga olinadi)."""
    bosh = "\\begin{%s}" % nom
    oxir = "\\end{%s}" % nom
    b = s.find(bosh, i)
    if b < 0:
        return -1, -1
    chuqur = 0
    j = b
    while j < len(s):
        if s.startswith(bosh, j):
            chuqur += 1
            j += len(bosh)
            continue
        if s.startswith(oxir, j):
            chuqur -= 1
            j += len(oxir)
            if chuqur == 0:
                return b, j
            continue
        j += 1
    return -1, -1


RASM_BUYRUQ = re.compile(r"\\includegraphics(\[[^\]]*\])?\{[^{}]*\}")


def chizmalarni_ajrat(s: str) -> tuple[str, list[str]]:
    """Savol matnidan chizma bloklarini kesib oladi.

    `center` ichida tikzpicture/includegraphics bo'lsa — butun center
    bloki bitta chizma. Qolgan yalang'och tikzpicture va
    includegraphics ham chizma.
    """
    chizmalar = []
    i = 0
    while True:
        b, e = muhit_bloki(s, "center", i)
        if b < 0:
            break
        blok = s[b:e]
        if "\\begin{tikzpicture}" in blok or "\\includegraphics" in blok:
            chizmalar.append(blok)
            s = s[:b] + "\n" + s[e:]
            i = b
        else:
            i = e
    while True:
        b, e = muhit_bloki(s, "tikzpicture")
        if b < 0:
            break
        chizmalar.append(s[b:e])
        s = s[:b] + "\n" + s[e:]
    for m in RASM_BUYRUQ.finditer(s):
        chizmalar.append(m.group(0))
    s = RASM_BUYRUQ.sub("\n", s)
    return s, chizmalar


# ── savol raqami, variantlar, javob ─────────────────────────────────
RAQAM = re.compile(
    r"\\textbf\{(\d+)(\*|\$\^\{?\*\}?\$)?\.\}(\$\^\{\*\}\$)?")
VARIANT_BELGI = re.compile(r"(?<![A-Za-z0-9\\])([A-E])\)\s*~")
JAVOB_HARF = re.compile(r"^\s*([A-E])(?:~|\s|$)")
MUALLIF_BELGISI = re.compile(r"\\emph\{\(Mualliflik masala\.?\)\}\s*")

AJRATUVCHI = re.compile(
    r"\\(?:quad|qquad|newline|hfill|smallskip|medskip|bigskip|par|noindent)\b"
    r"|\\\\(?:\[[^\]]*\])?|\\ (?=\s*$)")


def variant_tozala(t: str) -> str:
    t = AJRATUVCHI.sub(" ", t)
    t = re.sub(r"\\openup\s*-?[\d.]+\s*pt", " ", t)
    t = " ".join(t.split())
    while t.endswith("}") and t.count("}") > t.count("{"):
        t = t[:-1].rstrip()
    while t.startswith("{") and t.count("{") > t.count("}"):
        t = t[1:].lstrip()
    t = t.rstrip()
    if t.endswith(".") and not t.endswith("..."):
        t = t[:-1].rstrip()
    return t.strip()


def stem_tozala(t: str) -> str:
    t = MUALLIF_BELGISI.sub("", t)
    t = re.sub(r"\{\\raggedright(\\openup\s*-?[\d.]+\s*pt)?", " ", t)
    t = re.sub(r"\\(?:smallskip|medskip|bigskip)\b", "\n", t)
    t = re.sub(r"\\openup\s*-?[\d.]+\s*pt", " ", t)
    t = re.sub(r"\\needspace\{[^{}]*\}", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t)
    t = t.strip()
    while t.endswith("}") and t.count("}") > t.count("{"):
        t = t[:-1].rstrip()
    return t.strip()


def _guruh_yopilishi(t: str) -> int:
    """Ochilmagan `}` o'rni (variantlar guruhining yopilishi), yo'q bo'lsa -1."""
    chuqur = 0
    i = 0
    while i < len(t):
        if t[i] == "\\":
            i += 2
            continue
        if t[i] == "{":
            chuqur += 1
        elif t[i] == "}":
            chuqur -= 1
            if chuqur < 0:
                return i
        i += 1
    return -1


def variantlarni_ajrat_toliq(s: str) -> tuple[str, list[dict], str]:
    """(stem, variantlar, keyin). `keyin` — variantlar guruhidan KEYINGI
    matn (121-5: «… parmaning harakat yo'nalishi qanday bo'lsa, …»);
    usiz u oxirgi variantga yopishib qolardi."""
    ml = list(VARIANT_BELGI.finditer(s))
    a_lar = [k for k, m in enumerate(ml) if m.group(1) == "A"]
    if not a_lar:
        return stem_tozala(s), [], ""
    ml = ml[a_lar[-1]:]
    stem = s[:ml[0].start()]
    variantlar = []
    keyin = ""
    for k, m in enumerate(ml):
        oxir = ml[k + 1].start() if k + 1 < len(ml) else len(s)
        bolak = s[m.end():oxir]
        if k + 1 == len(ml):
            y = _guruh_yopilishi(bolak)
            if y >= 0 and stem_tozala(bolak[y + 1:]):
                keyin = stem_tozala(bolak[y + 1:])
                bolak = bolak[:y]
        variantlar.append({"id": m.group(1), "tex": variant_tozala(bolak)})
    return stem_tozala(stem), variantlar, keyin


def variantlarni_ajrat(s: str) -> tuple[str, list[dict]]:
    """Chizmasiz savol matnini (stem, variantlar) ga bo'ladi."""
    stem, variantlar, _ = variantlarni_ajrat_toliq(s)
    return stem, variantlar


def jadval_variantmi(s: str) -> bool:
    b, e = muhit_bloki(s, "tabular")
    while b >= 0:
        if re.search(r"(^|\\\\|\n)\s*[A-E]\)\s*&", s[b:e]):
            return True
        b, e = muhit_bloki(s, "tabular", e)
    return False


# ── yechim va ichki izohlar ─────────────────────────────────────────
ICHKI_SARLAVHA = re.compile(r"^\s*(MANBA|ESLATMA|TUZATISH)", re.I)
ICHKI_SOZ = re.compile(
    r"manba\s*kalit|manbadagi\s*kalit|manbada\b|manbadagidek|terish\s*xato"
    r"|SOURCE\\?_|mutaxassis|o'zgartirilmadi|kalit\s*xato|ziddiyat"
    r"|javob\s*kaliti|mualliflik",
    re.I)


def qadamlar(r: str) -> list[tuple[str, str]]:
    natija = []
    i = 0
    kalit = "\\qadam{"
    while True:
        b = r.find(kalit, i)
        if b < 0:
            return natija
        sar, o1 = qavs_ichi(r, b + len(kalit) - 1)
        if o1 < 0:
            return natija
        j = o1
        while j < len(r) and r[j] in " \t\n":
            j += 1
        tana, o2 = qavs_ichi(r, j)
        if o2 < 0:
            return natija
        natija.append((sar.strip(), tana.strip()))
        i = o2


# ── manba satri ──────────────────────────────────────────────────────
MANBA_ASOS = re.compile(
    r"^\s*Innova,\s*(\d+)-bo'lim(?:\s*\(([AB])\))?(?:,\s*([^,]+?)\s+qismi)?,"
    r"\s*((?:\d+\*?-?(?:\s*\([^)]*\))?(?:,\s*|\s+va\s+|--)?)+)\s*savol(?:lar)?"
    r"(\s+asosida)?(?:\s*\(([^)]*)\))?\.?")
MANBA_RAQAM = re.compile(r"(\d+)\*?-")
MANBA_TOZA_QAVS = re.compile(
    r"^(yulduzchali|chizma manbadan|yulduzchali;\s*chizma manbadan)$")


def manba_tahlil(ich: str) -> dict:
    s = " ".join(ich.split())
    d = {"manba_matn": s, "manba_bolim": None, "manba_savollar": [],
         "manba_turi": "noma'lum", "izoh_ichki": ""}
    if s.lower().startswith("mualliflik"):
        d["manba_turi"] = "mualliflik"
        d["izoh_ichki"] = s
        return d
    m = MANBA_ASOS.match(s)
    if not m:
        d["izoh_ichki"] = s
        if "mualliflik" in s.lower():
            d["manba_turi"] = "mualliflik"
        return d
    d["manba_bolim"] = int(m.group(1))
    raqamlar = [int(x) for x in MANBA_RAQAM.findall(m.group(4))]
    if not raqamlar:
        raqamlar = [int(x) for x in re.findall(r"^\d+", m.group(4))]
    d["manba_savollar"] = raqamlar
    d["manba_turi"] = "asosida" if m.group(5) else "original"
    qolgan = s[m.end():].strip()
    qavs = (m.group(6) or "").strip()
    izoh = []
    if qavs and not MANBA_TOZA_QAVS.match(qavs):
        izoh.append("(" + qavs + ")")
    if qolgan:
        izoh.append(qolgan)
    d["izoh_ichki"] = " ".join(izoh)
    if "mualliflik" in d["izoh_ichki"].lower():
        d["manba_turi"] = "mualliflik"
    return d


# ── mavzu papkasi va preambula ──────────────────────────────────────
def mavzu_papkalari() -> dict[int, Path]:
    natija = {}
    for yol, papkalar, _ in os.walk(PREM):
        papkalar[:] = [p for p in papkalar
                       if not p.startswith("00_") and p != "uslub"]
        nom = os.path.basename(yol)
        m = re.match(r"^(\d{3})_", nom)
        if m and os.path.exists(os.path.join(yol, "misollar.tex")):
            natija[int(m.group(1))] = Path(yol)
            papkalar[:] = []
    return natija


def asosiy_tex(papka: Path) -> Path:
    p = papka / (papka.name + ".tex")
    if p.exists():
        return p
    nomzod = sorted(f for f in os.listdir(papka)
                    if re.match(r"^\d{3}_.*\.tex$", f) and "mashq" not in f)
    return papka / nomzod[0]


PREAMBULA_BUYRUQ = re.compile(
    r"\\(tikzset|newcommand|renewcommand|providecommand|def|usetikzlibrary"
    r"|pgfdeclarelayer|pgfsetlayers|newlength|setlength|definecolor|colorlet)\b")


def preambula_makrolari(tex: Path, butun_tana: bool = False) -> str:
    """`\\begin{document}` gacha bo'lgan makro va uslub ta'riflari.

    `\\usepackage`, `\\documentclass`, `\\setbolim` kabi sahifa
    buyruqlari olinmaydi — render o'z preambulasini beradi.
    """
    s = izohsiz(io.open(tex, encoding="utf-8").read())
    # `butun_tana`: `\input` qilinadigan fayl (misollar.tex) — preambulasi yo'q.
    hb = 0 if butun_tana else s.find("\\begin{document}")
    # Hujjat ichida, masalalar ORASIDA ta'riflangan chizma makrolari ham
    # kerak (031: `\richagbar`, `\tayanch`). Masala ichidagi matn olinmaydi;
    # tanadan faqat ta'riflar — `\setlength` kabi joy buyruqlari emas.
    tana = re.sub(r"\\begin\{masala\}.*?\\end\{masala\}", " ",
                  s[hb:], flags=re.S) if hb >= 0 else ""
    s = (s[:hb] if hb >= 0 else s) + "\n" + tana
    tana_boshi = hb if hb >= 0 else len(s)
    chiqish = []
    for m in PREAMBULA_BUYRUQ.finditer(s):
        if m.start() > tana_boshi and m.group(1) not in (
                "newcommand", "renewcommand", "providecommand", "def",
                "tikzset", "definecolor", "colorlet"):
            continue
        b = m.start()
        j = m.end()
        if m.group(1) == "def":
            k = s.find("{", j)
            if k < 0:
                continue
            _, oxir = qavs_ichi(s, k)
        else:
            oxir = j
            while True:
                while oxir < len(s) and s[oxir] in " \t\n*":
                    oxir += 1
                if oxir < len(s) and s[oxir] == "{":
                    _, o = qavs_ichi(s, oxir)
                    if o < 0:
                        break
                    oxir = o
                elif oxir < len(s) and s[oxir] == "[":
                    oxir = s.find("]", oxir) + 1
                elif oxir < len(s) and s[oxir] == "\\" and \
                        m.group(1) in ("newlength", "setlength"):
                    k = oxir + 1
                    while k < len(s) and s[k].isalpha():
                        k += 1
                    oxir = k
                else:
                    break
        if oxir > b:
            chiqish.append(s[b:oxir].strip())
    return "\n".join(chiqish)


# ── asosiy ajratish ─────────────────────────────────────────────────
MASALA = re.compile(r"\\begin\{masala\}(\[[^\]]*\])?")


def mavzu_savollari(mavzu: dict, papka: Path) -> list[dict]:
    matn = izohsiz(io.open(papka / "misollar.tex", encoding="utf-8").read())
    turlar = [(b, ich) for b, _, ich in buyruq_argumentlari(matn, "misolturi")]
    yozuvlar = []
    for m in MASALA.finditer(matn):
        oxir = matn.find("\\end{masala}", m.end())
        tana = matn[m.end():oxir]
        tur = None
        for b, ich in turlar:
            if b < m.start():
                tur = " ".join(ich.split())
        sb = tana.find("\\begin{savolyechim}")
        se = tana.find("\\end{savolyechim}")
        oldin = tana[:sb]
        ichi = tana[sb + len("\\begin{savolyechim}"):se]
        keyin = tana[se:]
        chap, ong = ustun_ajrat(ichi)
        savol = oldin + "\n" + chap

        yoz = {"canonical_id": mavzu["canonical_id"],
               "raqam_mavzu": mavzu["innova_raqam"],
               "misolturi": tur, "yulduz": False, "sabablar": []}

        rm = RAQAM.search(savol)
        if not rm:
            yoz["n"] = None
            yoz["sabablar"].append("raqam_topilmadi")
        else:
            yoz["n"] = int(rm.group(1))
            yoz["yulduz"] = bool(rm.group(2) or rm.group(3))
            savol = savol[:rm.start()] + savol[rm.end():]

        savol, chizmalar = chizmalarni_ajrat(savol)
        yoz["chizmalar"] = chizmalar
        yoz["rasm_fayllar"] = [
            str((papka / re.search(r"\{([^{}]*)\}\s*$", r).group(1))
                .relative_to(PREM)).replace("\\", "/")
            for c in chizmalar for r in RASM_BUYRUQ.findall(c) and
            [x.group(0) for x in RASM_BUYRUQ.finditer(c)]]
        yoz["jadval_variant"] = jadval_variantmi(savol)
        yoz["jadval_bor"] = "\\begin{tabular}" in savol

        if yoz["jadval_variant"]:
            stem, variantlar, keyin_tex = stem_tozala(savol), [], ""
        else:
            stem, variantlar, keyin_tex = variantlarni_ajrat_toliq(savol)
        yoz["stem_tex"] = stem
        yoz["keyin_tex"] = keyin_tex
        yoz["variantlar"] = variantlar
        harflar = [v["id"] for v in variantlar]
        yoz["variant_rasmda"] = yoz["jadval_variant"] or len(variantlar) < 2
        if len(set(harflar)) != len(harflar):
            yoz["sabablar"].append("variant_harfi_takror")

        jav = None
        jb = ong.find("\\javobbelgi{")
        if jb >= 0:
            jav, _ = qavs_ichi(ong, jb + len("\\javobbelgi{") - 1)
        yoz["javob_tex"] = (jav or "").strip()
        hm = JAVOB_HARF.match(yoz["javob_tex"])
        yoz["javob"] = hm.group(1) if hm else None
        if not hm or re.search(r"savol\s+[A-E]|uchun\s+[A-E]", yoz["javob_tex"]):
            yoz["sabablar"].append("kop_qismli_yoki_harfsiz_javob")
        elif not yoz["variant_rasmda"] and yoz["javob"] not in harflar:
            yoz["sabablar"].append("javob_variantlarda_yoq")

        yechim, ichki_qadam = [], []
        for sar, bod in qadamlar(ong):
            if ICHKI_SARLAVHA.match(sar) or ICHKI_SOZ.search(bod):
                ichki_qadam.append("%s %s" % (sar, bod))
            else:
                yechim.append([sar, bod])
        yoz["yechim"] = yechim
        if not qadamlar(ong):
            # \qadam siz yechim: javob belgisidan oldingi matn
            erkin = ong[:jb] if jb >= 0 else ong
            erkin = " ".join(erkin.split())
            if erkin and not ICHKI_SOZ.search(erkin):
                yoz["yechim"] = [["", erkin]]

        mb = keyin.find("\\manba{")
        mnb = manba_tahlil(qavs_ichi(keyin, mb + len("\\manba{") - 1)[0]
                           if mb >= 0 else "")
        yoz.update({k: mnb[k] for k in
                    ("manba_matn", "manba_bolim", "manba_savollar",
                     "manba_turi")})
        yoz["izoh_ichki"] = " | ".join(
            x for x in [mnb["izoh_ichki"]] + ichki_qadam if x)
        yoz["source_unclear"] = "SOURCE\\_UNCLEAR" in yoz["izoh_ichki"] \
            or "SOURCE_UNCLEAR" in yoz["izoh_ichki"]

        korinadi = " ".join([yoz["stem_tex"], keyin_tex]
                            + [v["tex"] for v in variantlar]
                            + [a + " " + b for a, b in yoz["yechim"]])
        if ICHKI_SOZ.search(korinadi):
            yoz["sabablar"].append("korinadigan_matnda_izoh")
        yozuvlar.append(yoz)
    return yozuvlar


def ziddiyatlarni_bogla(yozuvlar: list[dict]) -> list[str]:
    reyestr = json.load(io.open(PREM / "00_INDEX" / "source_key_conflicts.json",
                                encoding="utf-8"))["konfliktlar"]
    xato = []
    for y in yozuvlar:
        y["kalit_ziddiyati"] = None
    for k in reyestr:
        m = re.match(r"^INNOVA_(\d{3})_Q(\d+)$", k["question_id"])
        if not m:
            xato.append("reyestr_id_buzuq: " + k["question_id"])
            continue
        mid, q = int(m.group(1)), int(m.group(2))
        if k.get("legacy_override"):
            mos = [y for y in yozuvlar if y["raqam_mavzu"] == mid
                   and q in y["manba_savollar"]]
        else:
            mos = [y for y in yozuvlar if y["raqam_mavzu"] == mid
                   and y["n"] == q]
        if len(mos) != 1:
            xato.append("%s: %d ta savolga mos keldi" % (k["question_id"], len(mos)))
            continue
        mos[0]["kalit_ziddiyati"] = k["question_id"]
    return xato


def nashr_qarori(y: dict) -> None:
    sabab = []
    if y["kalit_ziddiyati"]:
        sabab.append("kalit_ziddiyati")
    if y["source_unclear"]:
        sabab.append("source_unclear")
    if y["manba_turi"] != "original":
        sabab.append("manba_" + y["manba_turi"])
    sabab += y["sabablar"]
    y["yashirish_sabablari"] = sabab
    y["nashr"] = not sabab


def darvoza(yozuvlar: list[dict], bp: dict, zid_xato: list[str]) -> list[str]:
    xato = list(zid_xato)
    kutilgan = sum(m.get("masalalar", 0) for m in bp["mavzular"])
    if len(yozuvlar) != kutilgan:
        xato.append("jami %d != build_progress %d" % (len(yozuvlar), kutilgan))
    boy = collections.defaultdict(list)
    for y in yozuvlar:
        boy[y["raqam_mavzu"]].append(y)
    for m in bp["mavzular"]:
        r = m["innova_raqam"]
        ys = boy.get(r, [])
        if len(ys) != m.get("masalalar"):
            xato.append("mavzu %03d: %d != %s" % (r, len(ys), m.get("masalalar")))
        if [y["n"] for y in ys] != list(range(1, len(ys) + 1)):
            xato.append("mavzu %03d: raqamlash uzluksiz emas" % r)
        if not any(y["nashr"] for y in ys):
            xato.append("mavzu %03d: nashr qilinadigan savol yo'q" % r)
    for y in yozuvlar:
        if not y["nashr"]:
            continue
        if not y["variant_rasmda"]:
            ids = [v["id"] for v in y["variantlar"]]
            if y["javob"] not in ids or len(ids) < 4:
                xato.append("%s Q%s: variant/javob buzuq" % (y["canonical_id"], y["n"]))
            if any(not v["tex"] for v in y["variantlar"]):
                xato.append("%s Q%s: bo'sh variant" % (y["canonical_id"], y["n"]))
        if not y["stem_tex"] and not y["chizmalar"]:
            xato.append("%s Q%s: savol matni bo'sh" % (y["canonical_id"], y["n"]))
    zid = sum(1 for y in yozuvlar if y["kalit_ziddiyati"])
    if zid != JAMI_KUTILGAN_ZIDDIYAT:
        xato.append("kalit ziddiyati bog'langan: %d != %d"
                    % (zid, JAMI_KUTILGAN_ZIDDIYAT))
    return xato


def barchasi() -> tuple[list[dict], list[dict], dict]:
    bp = json.load(io.open(PREM / "build_progress.json", encoding="utf-8"))
    papkalar = mavzu_papkalari()
    mavzular_json, yozuvlar = [], []
    for m in sorted(bp["mavzular"], key=lambda x: x["innova_raqam"]):
        papka = papkalar[m["innova_raqam"]]
        yozuvlar += mavzu_savollari(m, papka)
        mavzular_json.append({
            "canonical_id": m["canonical_id"],
            "raqam": m["innova_raqam"],
            "mavzu": m["mavzu"],
            "papka": str(papka.relative_to(PREM)).replace("\\", "/"),
            "preambula": "\n".join(x for x in (
                preambula_makrolari(asosiy_tex(papka)),
                preambula_makrolari(papka / "misollar.tex", butun_tana=True)) if x),
        })
    return yozuvlar, mavzular_json, bp


def main() -> int:
    faqat_tekshir = "--tekshir" in sys.argv
    yozuvlar, mavzular_json, bp = barchasi()
    zid_xato = ziddiyatlarni_bogla(yozuvlar)
    for y in yozuvlar:
        nashr_qarori(y)
    xatolar = darvoza(yozuvlar, bp, zid_xato)

    s = collections.Counter
    print("savollar       :", len(yozuvlar))
    print("nashr          :", sum(1 for y in yozuvlar if y["nashr"]))
    print("yashirin       :", sum(1 for y in yozuvlar if not y["nashr"]))
    print("  sabablar     :", dict(s(x for y in yozuvlar
                                     for x in y["yashirish_sabablari"])))
    print("manba turi     :", dict(s(y["manba_turi"] for y in yozuvlar)))
    print("chizmali       :", sum(1 for y in yozuvlar if y["chizmalar"]))
    print("variant rasmda :", sum(1 for y in yozuvlar if y["variant_rasmda"]))
    print("jadvalli       :", sum(1 for y in yozuvlar if y["jadval_bor"]))
    print("variant soni   :", dict(s(len(y["variantlar"]) for y in yozuvlar)))
    print("yulduzli       :", sum(1 for y in yozuvlar if y["yulduz"]))
    print("yechimsiz      :", sum(1 for y in yozuvlar if not y["yechim"]))

    if not faqat_tekshir:
        CHIQISH.mkdir(parents=True, exist_ok=True)
        with io.open(CHIQISH / "inova_savollar.jsonl", "w", encoding="utf-8") as f:
            for y in yozuvlar:
                f.write(json.dumps(y, ensure_ascii=False) + "\n")
        io.open(CHIQISH / "inova_mavzular.json", "w", encoding="utf-8").write(
            json.dumps(mavzular_json, ensure_ascii=False, indent=1))
        print("yozildi        :", CHIQISH)

    if xatolar:
        print("\nDARVOZA: FAIL (%d)" % len(xatolar))
        for x in xatolar[:60]:
            print("  -", x)
        return 1
    print("\nDARVOZA: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
