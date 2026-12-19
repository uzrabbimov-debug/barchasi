# -*- coding: utf-8 -*-
"""Fizika bankida lotincha yozilgan yunon harflarini tiklaydi.

MUAMMO. Savol matnida `μ` o'rniga «mu», `α` o'rniga «alfa», `ρ` o'rniga
«ro» turibdi. Bu ko'chirma nuqsoni: manba PDF dan matn olinganda yunon
harflari yo'qolib, ularning o'zbekcha O'QILISHI yozib qolingan.

Nega jiddiy: o'quvchi `mu` ni ikki o'zgaruvchining KO'PAYTMASI deb
o'qiydi, `ro` ni esa boshqa kattalik deb. `tg(alfa)=mu` yozuvi
formulaga o'xshamaydi.

IKKI SINF:

  1. YALANG'OCH nom -- `mu`, `alfa`, `ro`. Ularning o'rniga UNICODE
     harf yoziladi (`μ`, `α`, `ρ`), LaTeX buyrug'i emas. Sabab:
     `qollanma.py` da `yunon_himoya()` bor -- u math ichidami yoki
     tashqarisidami ekanini o'zi aniqlab, `\\mu` yoki `$\\mu$` qilib
     qo'yadi. O'sha sinovdan o'tgan kodga ishonamiz.

  2. `$` BILAN BO'LINGAN nom -- `rh$o_{2}$`, `ep$s_{0}$`,
     `omeg$a^{2}$`. Indeksni `$...$` ga o'ragan eski vosita yunon
     nomining O'RTASIDAN kesib o'tgan. Bularga to'g'ridan-to'g'ri
     LaTeX yoziladi (`$\\rho_{2}$`) -- ular baribir math.

IKKI TUZOQ (shuning uchun ommaviy almashtirish qilinmaydi):

  a. NURLANISH NOMI so'z bo'lib qolishi kerak: «alfa-zarra»,
     «gamma kvant», «beta-radioaktivlik» -- bu yerda alfa BURCHAK
     emas, zarra turi. `D) alfa` degan variantni `D) α` ga
     aylantirish javobning ma'nosini buzadi.

  b. Ba'zi nomlar o'zbekcha SO'ZGA to'g'ri keladi: «ta'sir ETA
     boshladi» dagi `eta` -- fe'l, η emas. Shuning uchun yalang'och
     `eta` umuman tegilmaydi, faqat `eta$1$` shakli tuzatiladi.

Shu sababli `alfa`, `beta`, `gamma`, `delta` uchun O'ZGARUVCHI ALOMATI
talab qilinadi: yonida `=`, `(`, `)`, `·`, `/`, `_`, `^` turishi yoki
«burchak» so'zi kelishi. Alomatsiz nom -- tegilmaydi.

    venv/Scripts/python.exe migrations/yunon_harfini_tiklash.py --quruq
    venv/Scripts/python.exe migrations/yunon_harfini_tiklash.py --quruq --hammasi
    venv/Scripts/python.exe migrations/yunon_harfini_tiklash.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN = 4  # fizika

APOS = "'‘’ʻ"

# ── 1-sinf: `$` bilan bo'lingan nomlar ───────────────────────────
# Bular allaqachon math muhitida, shuning uchun LaTeX buyrug'i yoziladi.
PARCHA = [
    (re.compile(r"rh\$o_\{([^{}]+)\}\$"), r"$\\rho_{\1}$"),
    (re.compile(r"ep\$s_\{([^{}]+)\}\$"), r"$\\varepsilon_{\1}$"),
    (re.compile(r"omeg\$a\^\{([^{}]+)\}\$"), r"$\\omega^{\1}$"),
    (re.compile(r"lambd\$a_\{([^{}]+)\}\$"), r"$\\lambda_{\1}$"),
    (re.compile(r"sigm\$a_\{([^{}]+)\}\$"), r"$\\sigma_{\1}$"),
    (re.compile(r"alf\$a_\{([^{}]+)\}\$"), r"$\\alpha_{\1}$"),
    (re.compile(r"gamm\$a_\{([^{}]+)\}\$"), r"$\\gamma_{\1}$"),
    (re.compile(r"delt\$a_\{([^{}]+)\}\$"), r"$\\Delta_{\1}$"),
    (re.compile(r"(?<![\\A-Za-z])eta\$(\d+)\$"), r"$\\eta_{\1}$"),
    # `nu$2$` -- ν₂ (chastota). Raqam PASTKI indeks: yonidagi `U$1$`
    # shuni tasdiqlaydi (birinchi va ikkinchi o'lchov).
    (re.compile(r"(?<![\\A-Za-z])nu\$(\d+)\$"), r"$\\nu_{\1}$"),
    (re.compile(r"(?<![\\A-Za-z])rho\\_\$(\w+)\$"), r"$\\rho_{\1}$"),
    (re.compile(r"(?<![\\A-Za-z])rho\\_(\w+)"), r"$\\rho_{\1}$"),
    # `delta\_l` -- bu Δl (uzayish), Δ ning INDEKSI emas. Escape
    # qilingan `\_` varaqda ko'rinadigan pastki chiziq bo'lib chiqadi.
    (re.compile(r"(?<![\\A-Za-z])delta\\_(\w+)"), r"$\\Delta \1$"),
    # «betta» -- imlo xatosi. Bu qatorda u NURLANISH nomi, shuning
    # uchun harfga emas, to'g'ri yozilishiga aylantiriladi.
    (re.compile(r"(?<![\\A-Za-z])betta(?![A-Za-z])"), "beta"),
]

# ── 1b-sinf: yunon nomi + RAQAM = PASTKI INDEKS ──────────────────
# `mu0`, `ro1`, `nu2` -- ko'chirmada indeks tushib qolgan. Butun
# fizika bankida 276 ta uchraydi; 274 tasida bir nomning IKKI xil
# raqamli shakli yonma-yon turadi (`ro1` ... `ro2`), ya'ni raqam
# DARAJA emas, TARTIB. Qolgan ikkitasi qo'lda tekshirildi va u ham
# indeks bo'lib chiqdi: `fi2` -- ikkinchi nisbiy namlik (24583),
# `mu12` -- 1 va 2 jism orasidagi ishqalanish (29389) (2026-09-05).
LOTIN = {
    "lambda": r"\lambda", "epsilon": r"\varepsilon", "omega": r"\omega",
    "sigma": r"\sigma", "gamma": r"\gamma", "delta": r"\Delta",
    "alfa": r"\alpha", "beta": r"\beta", "teta": r"\theta",
    "rho": r"\rho", "phi": r"\varphi", "psi": r"\psi", "tau": r"\tau",
    "nyu": r"\nu", "eta": r"\eta", "mu": r"\mu", "nu": r"\nu",
    "pi": r"\pi", "ro": r"\rho", "fi": r"\varphi",
}
INDEKSLI = re.compile(
    r"(?<![\\0-9A-Za-z%s])(%s)(\d{1,2})(?![0-9A-Za-z])"
    % (APOS, "|".join(sorted(LOTIN, key=len, reverse=True))))

# ── 1c-sinf: `dv1` = Δv₁ ─────────────────────────────────────────
# Grafik masalalarida oraliq bo'yicha o'zgarish (`dv1 = 120 m/s`).
# Kattalik ro'yxati QISQA va tekshirilgan: faqat `dx`, `dv`, `dE`.
# Kengaytirish XAVFLI -- `dm2`, `dm3` bu Δm emas, DETSIMETR kvadrat
# va kub (24855, 24866, 25125, 32402 ...): birlik Δ ga aylansa
# masala shartining ma'nosi buziladi. `dt` ham chetda -- u
# differensial. Shu sabab `/` dan keyingi shakl ham tegilmaydi:
# 32815 dagi `d2y/dt2` haqiqiy d²y/dt² (2026-09-05).
DELTA_INDEKS = re.compile(
    r"(?<![\\/0-9A-Za-z])d([xvE])(\d)(?![0-9A-Za-z])")


def _math_ichida(matn: str, i: int) -> bool:
    """`i` o'rni math muhitida turibdimi (oldida toq sondagi `$`)."""
    return len(re.findall(r"(?<!\\)\$", matn[:i])) % 2 == 1


def _indeks_qoy(m: re.Match, hisob: Counter) -> str:
    """Nomni LaTeX belgisiga, raqamni indeksga aylantiradi."""
    # Yunon nomlari SO'Z, `dv1` dagi kattalik esa BITTA harf --
    # ular hech qachon adashmaydi.
    if m.group(1) in LOTIN:
        belgi = LOTIN[m.group(1)]
        hisob["yunon indeksi"] += 1
    else:
        belgi = r"\Delta " + m.group(1)
        hisob["Δ indeksi"] += 1
    ichi = "%s_{%s}" % (belgi, m.group(2))
    # Math muhitida yana `$` qo'ysak muhit YOPILADI va qolgan
    # formula matn rejimiga tushadi. Shuning uchun o'ram shartli.
    return ichi if _math_ichida(m.string, m.start()) else "$%s$" % ichi


# ── 2-sinf: yalang'och nomlar ────────────────────────────────────
# O'zbekchada bu so'zlarning ma'nosi yo'q -- har doim almashtiriladi.
DOIM = {
    "lambda": "λ", "mu": "μ", "nyu": "ν", "pi": "π",
    "ro": "ρ", "rho": "ρ", "sigma": "σ", "tau": "τ",
    "fi": "φ", "phi": "φ", "psi": "ψ", "omega": "ω",
    "epsilon": "ε", "teta": "θ",
}
# Alomat talab qiladiganlar. `delta` -- o'zgarish, shuning uchun BOSH
# harf (Δ): matnda uchraganlarining hammasi «ΔT», «Δx», «Δm».
EHTIYOT = {"alfa": "α", "beta": "β", "gamma": "γ",
           "delta": "Δ"}

NOMLAR = sorted(set(DOIM) | set(EHTIYOT), key=len, reverse=True)
YALANGOCH = re.compile(
    r"(?<![\\0-9A-Za-z%s])(%s)(?![0-9A-Za-z%s])"
    % (APOS, "|".join(NOMLAR), APOS))

# Nomdan KEYIN shu so'z kelsa -- bu nurlanish turi, harf emas.
NUR = re.compile(r"^\s*[-~–]?\s*(zarra|kvant|nurlan|nurli|nur\b|yemir|"
                 r"yemr|radioakt|parchalan|plyus|minus|manba|detektor)",
                 re.I)
# «alfa, beta, gamma radioaktiv nurlanish» -- SANAB O'TISH. Birinchi
# ikkitasidan keyin vergul turadi, nurlanish so'zi esa faqat oxirida.
# Vergulga qarab to'xtasak, `alfa` va `beta` noto'g'ri harfga aylanadi.
SANOQ = re.compile(r"^\s*(?:,|\s+va\b)\s*(?:bitta\s+|ikkita\s+|\d+\s*ta\s+)?"
                   r"(?:alfa|beta|gamma)", re.I)
# Variant yorlig'i: `B) gamma` -- qavs o'zgaruvchi alomati EMAS.
YORLIQ = re.compile(r"[A-E]\)\s*$")
BURCHAK_KEYIN = re.compile(r"^\s*(?:necha\s+|qanday\s+)?"
                           r"(burchak|gradus|daraja)", re.I)
BURCHAK_OLDIN = re.compile(r"(burchak\w*|burchagi|burchakka)\s*$", re.I)
OLDIN_BELGI = "=(,;·+*/[{^_"
# `(` ham alomat: `delta(T)` -- ochilgan qavs argumentni boshlaydi,
# demak oldidagi nom FUNKSIYA yoki kattalik, nurlanish nomi emas.
# Yuqori registr raqami ham alomat: `gamma²` -- nurlanish nomining
# darajasi bo'lmaydi, bu Lorens koeffitsiyentining kvadrati
# (2026-09-05).
KEYIN_BELGI = "=(),;·+*/]}^_⁰¹²³⁴⁵⁶⁷⁸⁹"


def alomat_bor(matn: str, i: int, j: int, nom: str = "") -> bool:
    """Nom O'ZGARUVCHI sifatida turibdimi (nurlanish nomi emasmi)."""
    oldin, keyin = matn[max(0, i - 26):i], matn[j:j + 60]
    # Sanoqdan o'tib, oxiridagi so'zga qaraladi.
    qoldiq = keyin
    while True:
        m = SANOQ.match(qoldiq)
        if not m:
            break
        qoldiq = qoldiq[m.end():]
    if NUR.match(qoldiq):
        return False
    keyin = keyin[:26]
    if YORLIQ.search(oldin):
        return False
    if BURCHAK_KEYIN.match(keyin) or BURCHAK_OLDIN.search(oldin):
        return True
    # `delta T`, `delta φ` -- «T ning o'zgarishi». Delta doim biror
    # kattalikning oldida turadi, shuning uchun undan keyingi yolg'iz
    # BOSH harf yoki yunon harfi o'zgaruvchi alomati bo'ladi. Boshqa
    # nomlar uchun bunday idioma yo'q.
    if nom == "delta" and re.match(r"\s+[A-ZΑ-Ωα-ωΔ](?![a-z])", keyin):
        return True
    o, k = oldin.rstrip(), keyin.lstrip()
    if o and o[-1] in OLDIN_BELGI:
        return True
    if k and k[0] in KEYIN_BELGI:
        return True
    # Bo'shliq bilan ajratilgan tirechka: `2·teta - alfa`,
    # `alfa - to'la qaytishning burchagi`. Yopishgan tirechka
    # (`alfa-zarra`) bunga kirmaydi -- u qo'shma so'z.
    return bool(re.search(r"[-−]\s$", oldin) or re.match(r"\s[-−]\s", keyin))


def tuzat(matn: str, hisob: Counter, kunlik: list) -> str:
    """Bitta maydonni tuzatadi. `hisob` va `kunlik` to'ldiriladi."""
    if not matn:
        return matn
    for nq, alm in PARCHA:
        yangi, n = nq.subn(alm, matn)
        if n:
            hisob["$-bo'lingan"] += n
            matn = yangi
    # TARTIB MUHIM. Indeksli shakl YALANGOCH dan OLDIN yuriydi:
    # keyin yursa `mu0` allaqachon `μ0` bo'lib qolgan bo'lardi va
    # raqam indeksga ko'tarilmasdi. (YALANGOCH ning o'zi raqam
    # ko'rsa to'xtaydi, shuning uchun teskari to'qnashuv yo'q.)
    matn = INDEKSLI.sub(lambda m: _indeks_qoy(m, hisob), matn)
    matn = DELTA_INDEKS.sub(lambda m: _indeks_qoy(m, hisob), matn)

    def bitta(m: re.Match) -> str:
        nom = m.group(1)
        if nom in EHTIYOT:
            if not alomat_bor(m.string, m.start(), m.end(), nom):
                hisob["tegilmadi (nurlanish/alomatsiz)"] += 1
                kunlik.append(("-", nom, m.string[max(0, m.start() - 44):
                                                 m.end() + 30]))
                return nom
            hisob[nom] += 1
            kunlik.append(("+", nom, m.string[max(0, m.start() - 44):
                                              m.end() + 30]))
            return EHTIYOT[nom]
        hisob[nom] += 1
        return DOIM[nom]

    matn = YALANGOCH.sub(bitta, matn)
    # `delta_l` -> `Δl`. Bu «l ning o'zgarishi», Δ ning indeksi emas.
    # `{` bo'lsa tegilmaydi: `alfa_{0}` kabi HAQIQIY indeks bor.
    matn = re.sub(r"Δ\\?_(?!\{)", "Δ", matn)
    # `delta T` -> `ΔT`. Fizikada Δ har doim o'z kattaligiga yopishadi;
    # «Δ T» ikki alohida belgidek ko'rinadi.
    return re.sub(r"Δ\s+(?=[A-Za-zα-ωΑ-Ω])", "Δ", matn)


SOROV = ("SELECT q.id, q.latex_body, q.stem_text, q.options_json, "
         "q.answer_explanation "
         "FROM question_bank_v2 q JOIN method_types m ON m.id=q.method_type_id "
         "JOIN topics t ON t.id=m.topic_id "
         "WHERE t.subject_id=? AND q.status='qc_passed'")


def main() -> int:
    quruq = "--quruq" in sys.argv
    hammasi = "--hammasi" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    hisob: Counter = Counter()
    kunlik: list = []
    yozuv: list[tuple[int, str, str]] = []
    nomutanosib = []

    for r in db.execute(SOROV, (FAN,)):
        # `answer_explanation` -- yechim qadamlari. U ham QOLLANMAGA
        # tushadi, shuning uchun bir xil qoida bilan tuzatiladi:
        # aks holda yechimda «lambda», «nu», «pi» matn bo'lib
        # chiqadi (2026-09-05).
        for ustun in ("latex_body", "stem_text", "options_json",
                      "answer_explanation"):
            eski = r[ustun]
            if not eski:
                continue
            # `$` juft emasmi -- bunday qatorga tegilmaydi.
            if ustun == "latex_body" and eski.replace("\\$", "").count("$") % 2:
                nomutanosib.append(r["id"])
                continue
            yangi = tuzat(eski, hisob, kunlik)
            if yangi != eski:
                yozuv.append((r["id"], ustun, yangi))

    # ── Usul nomlari ─────────────────────────────────────────────
    # Nomlar `matn_himoya()` dan o'tadi, u BACKSLASHNI olib tashlaydi
    # -- shuning uchun bu yerda ham Unicode harf, `\\alpha` emas.
    # Nomlarning ko'pida yunon harfi formula qismida turadi va
    # `formulasiz()` uni sarlavhadan kesib tashlaydi; baribir
    # tuzatiladi -- nom taksonomiyaning o'zi, u Excel va
    # `misol_turi_korish.py` da ko'rinadi.
    usullar = []
    for r in db.execute("SELECT m.id, m.name FROM method_types m "
                        "JOIN topics t ON t.id=m.topic_id "
                        "WHERE t.subject_id=?", (FAN,)):
        yangi = tuzat(r["name"] or "", hisob, kunlik)
        if yangi != (r["name"] or ""):
            usullar.append((r["id"], yangi))

    print("### O'zgarishlar ###")
    for nom, c in hisob.most_common():
        print("  %-30s %5d" % (nom, c))
    print("\n%d maydon, %d savol, %d usul nomi"
          % (len(yozuv), len({i for i, _, _ in yozuv}), len(usullar)))
    if nomutanosib:
        print("`$` juft emas, tegilmadi: %d savol -- %s"
              % (len(nomutanosib), nomutanosib[:8]))

    korish = kunlik if hammasi else kunlik[:40]
    if korish:
        print("\n### alfa/beta/gamma/delta qarorlari (+ = tuzatildi) ###")
        for belgi, nom, ctx in korish:
            print("  %s %-6s %s" % (belgi, nom, ctx.replace("\n", " ")))
        if not hammasi and len(kunlik) > 40:
            print("  ... yana %d ta (--hammasi)" % (len(kunlik) - 40))

    if quruq:
        print("\nquruq -- bazaga yozilmadi")
        return 0
    if not yozuv and not usullar:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("\nzaxira:", zaxira.name)
    for sid, ustun, matn in yozuv:
        db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % ustun,
                   (matn, sid))
    for mid, nom in usullar:
        db.execute("UPDATE method_types SET name=? WHERE id=?", (nom, mid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
