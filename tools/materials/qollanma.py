# -*- coding: utf-8 -*-
"""Mavzu bo'yicha to'liq qamrovli qo'llanma va yechim yasaydi.

Farqi `varaq.py` dan: u qism mavzudan 8 ta misol tanlardi va misol
turlarining ko'pi tushib qolardi. Bu yerda **har bir misol turi** o'z
sarlavhasi bilan chiqadi va har turdan kamida ikkita misol beriladi —
soddadan murakkabga.

Misol manbalari ikkita:
  1. `data/ai_ustoz.db` → `question_bank_v2` (rasmli TikZ savollar ham),
  2. `materials/qoshimcha/topic-<id>.json` — bazada yetmagan turlar uchun
     kitoblardan olingan yoki shablon asosida yozilgan misollar.

Chiqish:
    oquv_materiallari/matematika/<NN>-mavzu_<slug>/
        qollanma.tex / .pdf     — nazariya + misollar + ish joyi
        yechim.tex   / .pdf     — nazariya + misollar + to'liq yechim
        manbalar.md             — qaysi misol qayerdan olingani

Ishlatish:
    python tools/materials/qollanma.py 170
    python tools/materials/qollanma.py 170 --misol 2 --faqat-tex
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from difflib import SequenceMatcher
from pathlib import Path

# Windows konsolining kodlashi ko'pincha cp1251 -- chiqishdagi bitta
# maxsus belgi UnicodeEncodeError berib, generatorni PDF ni nusxalashdan
# OLDIN to'xtatib qo'yadi. Natijada eski PDF joyida qoladi va hech qanday
# xato ko'rinmaydi. Shuning uchun chiqish xatoga chidamli qilinadi.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QOIDALAR = ILDIZ / "materials" / "qoidalar"
QOSHIMCHA = ILDIZ / "materials" / "qoshimcha"
TIKZ = ILDIZ / "materials" / "tikz" / "asosiy.tex"
CHIQISH = ILDIZ / "oquv_materiallari"

# Fan kodi → chiqish papkasi nomi. Ro'yxatda yo'q fan o'z kodi bilan chiqadi.
FANLAR = {"math": "matematika", "math_sert": "matematika",
          "physics": "fizika", "english": "ingliz-tili"}

# Misol ortidan qoldiriladigan bo'sh joy (mm) — YECHIM UZUNLIGIDAN
# hisoblanadi, qiyinlik ballidan emas. Sabab: o'quvchiga kerak bo'ladigan
# joy masalaning qanchalik "qiyin" deb belgilangani bilan emas, yechimda
# necha qadam yozilishi bilan o'lchanadi.
# ENG KAM 34 -> 45 mm (2026-09-04). 34 mm ~ 7 katak: fizika masalasining
# «Berilgan / Topish / Formula / SI ga o'tkazish / hisob / javob» zanjiri
# unga sig'masdi va o'quvchi chetga yozishga majbur bo'lardi. 45 mm ~ 9
# katak -- shu zanjir uchun eng kam o'lcham.
JOY_ENG_KAM, JOY_ENG_KOP = 45, 74
JOY_QADAM = 10         # har yechim qadamiga shuncha mm
JOY_BELGI = 0.055      # har 1 belgi matn uchun qo'shimcha mm


def joy_mm(qadamlar: list[str] | None) -> int:
    """Yechim qadamlariga qarab bo'sh joy balandligi (mm)."""
    if not qadamlar:
        return JOY_ENG_KAM
    belgilar = sum(len(q) for q in qadamlar)
    mm = JOY_QADAM * len(qadamlar) + JOY_BELGI * belgilar
    return int(max(JOY_ENG_KAM, min(JOY_ENG_KOP, round(mm))))


def qavssiz(nom: str) -> str:
    """Sarlavhadan qavs ichidagi izohni olib tashlaydi.

    Qism mavzu nomlarida qavs ichida texnik izoh bo'ladi -- masalan
    "Tekis o'zgaruvchan harakat grafiklari (x-t, v-t, a-t)". Hujjatga
    faqat asosiy nom chiqadi. USUL nomlariga qo'llanmaydi: u yerda qavs
    ichidagi shart ("v_0=0" / "v_0!=0") turlarni bir-biridan ajratadi.
    """
    return re.sub(r"\s*\([^()]*\)\s*$", "", nom).strip() or nom


def grafik_nomi(s: str) -> str:
    """`v-t` yozuvini `v(t)` ko'rinishiga keltiradi (x, v, a, p, S uchun).

    Yozuv allaqachon qavs ichida bo'lsa (`(S-t)`), tashqi qavs olib
    tashlanadi -- aks holda `(S(t))` ikki qavat qavs bo'lib chiqadi.
    """
    s = re.sub(r"\(\s*([xvaSpV])\s*[-–−]\s*t\s*\)", r"\1(t)", s or "")
    return re.sub(r"\b([xvaSpV])\s*[-–−]\s*t\b", r"\1(t)", s)


def formulasiz(nom: str) -> str:
    """Usul nomining oxiriga yopishgan formulani olib tashlaydi.

    Yangi taksonomiyada nomlar "... tezlikni topish, v = 2v_o - v"
    ko'rinishida keladi. Formula sarlavhada oddiy matn sifatida bosiladi
    va buzuq chiqadi (`v_o`, `at^2/2`) -- u `canonical_template` maydonida
    allaqachon bor, shuning uchun sarlavhadan chiqariladi.
    """
    # Nom oxiriga bir nechta formula ketma-ket yopishishi mumkin:
    # "... topish, a = 2x/t^2, v = a*t" -- shuning uchun takrorlanadi.
    while True:
        bolaklar = nom.rsplit(",", 1)
        if len(bolaklar) != 2:
            return nom
        bosh, qoldiq = bolaklar[0].strip(), bolaklar[1]
        # Kesilgach qavslar ochiq qolmasin: "Maxsus hollar (|f|>0, |f|<=0)"
        if bosh.count("(") != bosh.count(")"):
            return nom
        if not ("=" in qoldiq or _formula_qoldigi(qoldiq)):
            return nom
        nom = bosh


# Formulada uchraydigan, lekin oddiy matnda uchramaydigan belgilar.
_FORMULA_BELGI = set("=^_|") | {chr(92), "Δ", "Σ"}
# Formula ichidagi harfli nomlar -- bular "so'z" deb hisoblanmaydi.
_FORMULA_NOMLAR = {"delta", "sigma", "sin", "cos", "tan", "ctg", "log",
                   "ln", "sqrt", "const", "max", "min", "abs"}


def _sozmi(token: str) -> bool:
    """Token oddiy so'zmi (formula bo'lagi emasmi)?

    Ichida formula belgisi bo'lgan token so'z emas: `|delta_x|` -- formula,
    `topish` -- so'z.
    """
    if any(c in _FORMULA_BELGI for c in token):
        return False
    harflar = "".join(c for c in token if c.isalpha())
    return len(harflar) >= 3 and harflar.lower() not in _FORMULA_NOMLAR


def _formula_qoldigi(qism: str) -> bool:
    """Vergul ortidagi bo'lak formula ko'rinishidami (`S - |delta_x|`)?

    `=` siz formulalar ham uchraydi. Shu sababli qo'shimcha shartlar:
    bo'lak qisqa, formula belgisi bor, ichida oddiy so'z yo'q va qavslari
    yopilgan. Aks holda haqiqiy nomlar kesilib ketadi -- masalan
    "a+1/a berilgan, a^2+1/a^2 ni topish" dagi ikkinchi bo'lak.
    """
    tokenlar = qism.split()
    return (1 <= len(tokenlar) <= 4
            and any(c in _FORMULA_BELGI for c in qism)
            and not any(_sozmi(t) for t in tokenlar))


# ─────────────────────────── baza ───────────────────────────

def ulan() -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def ball(r: dict) -> int:
    """Misolning qiyinlik bosqichi 1..5.

    `difficulty_ball` bo'lsa o'sha, bo'lmasa `difficulty_level` matnidagi
    "(3/5)" raqami, u ham bo'lmasa o'rta daraja.
    """
    try:
        b = int(r.get("difficulty_ball") or 0)
        if b:
            return max(1, min(5, b))
    except (TypeError, ValueError):
        pass
    matn = (r.get("difficulty_level") or "").replace("‘", "'").lower()
    m = re.search(r"([1-5])\s*/\s*5", matn)
    if m:
        return int(m.group(1))
    # Bazada darajaning matnli ko'rinishi ham uchraydi: oson / o'rta / qiyin
    for kalit, b in (("juda qiyin", 5), ("qiyin", 4), ("o'rta", 3),
                     ("orta", 3), ("oson", 2)):
        if kalit in matn:
            return b
    return 3


def usul_bali(m) -> int:
    """Misol turining o'zi qanchalik qiyin — turlarni tartiblash uchun."""
    m2 = re.search(r"([1-5])\s*/\s*5", m["difficulty"] or "")
    return int(m2.group(1)) if m2 else 3


# Faqat shu manbadagi misollar olinadi (`--manba`). Bo'sh bo'lsa -- butun
# bank. Manbada yetarli misol bo'lmagan tur qolganidan to'ldiriladi.
AFZAL_MANBA: str | None = None
# Innova bo'limi mavzu sifatida chiqarilganda -- shu bo'limga
# bog'langan Excel qism-mavzularining `subtopics.id` lari.
INNOVA_QISMLAR: list[int] = []
# Bo'sh misol turini hujjatda KO'RSATMASLIK. Innova kesimida bo'shliq
# odatiy hol: kitobda o'sha usulga oid savol yo'q. Uni har safar
# «Misol topilmadi» deb chop etish varaqni ma'nosiz to'ldiradi.
BOSHNI_YASHIR: bool = False
INNOVA_SARLAVHA: str = ""
# Hujjatdagi variantlar soni: 4 (Milliy Sertifikat, A-D) yoki
# 5 (Innova to'plami, A-E). `--variant` bilan beriladi.
VARIANT_SONI: int = 4
# `--faqat-manba` bilan afzal manbadan TASHQARI hech narsa olinmaydi:
# tur to'lmasa bo'sh qoladi va hujjatda ochiq ko'rsatiladi. Bir kitob
# bo'yicha «sof» qo'llanma yasashda shu kerak -- aralashib ketmasin.
FAQAT_MANBA: bool = False
# Hujjatlarga qo'yiladigan suv belgisi (savol rasmlaridagi bilan bir xil).
SUVBELGI = r"@uzzehn\_bot"

# Hujjatga olinmaydigan savollar: matnida shu so'zlar bo'lsa, savol
# hali o'tilmagan mavzuga tayanadi (`--chetlash`). Bazaga tegilmaydi --
# savol boshqa qism mavzuda o'z o'rnida ishlatiladi.
CHETLASH: tuple[str, ...] = ()

# `--hammasi`: afzal manbadagi barcha yaroqli misollar olinadi.
HAMMASI = False

# `--tipdan-bitta`: matni bir xil, faqat sonlari boshqa bo'lgan
# misollardan bittasi olinadi.
TIPDAN_BITTA = False

# `--ochiq-javob`: manba kitobda javob variantlari yo'q (IDC kabi).
# Bunday hujjatda A-D talabi qo'yilmaydi.
OCHIQ_JAVOB = False

# `--kitob-tartibi`: masalalar kitobdagi tartibda
# (`source_number`) chiqadi; usul sarlavhalari qo'yilmaydi.
KITOB_TARTIBI = False


def _kitob_raqam(r):
    """Kitobdagi tartib raqami (matn bo'lsa ham son sifatida)."""
    try:
        return int(str(r.get("source_number") or 0).strip() or 0)
    except ValueError:
        return 0

# `--betlar`: afzal manba kitobining bet oralig'i (bob).
# Berilsa, hujjatga faqat shu oraliqdagi misollar tushadi.
BETLAR = None

# Turda kamida shuncha misol bo'lsin (hisobot va bank bilan to'ldirish uchun).
ENG_KAM = 2


def manbaga_tegishli(r) -> bool:
    """Savol `--manba` bilan berilgan manbaga tegishlimi.

    Aniq TENGLIK bilan solishtirib bo'lmaydi: bitta kitob bankda o'nlab
    yorliq bilan yotadi -- «Mock Innova to'plam 2023 (2) (t54)»,
    «Mock Innova AzerUz (2) (t6)», «Innova to'plam 2023 - Kinematika».
    Faqat Innova to'plami uchun 100 dan ortiq xil yozuv bor. Shuning
    uchun QISM-SATR bo'yicha, katta-kichik harfga qaramay tekshiriladi.
    """
    kalit = (AFZAL_MANBA or "").lower()
    return (kalit in (r["source_book"] or "").lower()
            or kalit in (r["source_pdf"] or "").lower())


def bank_misollari(db, method_type_id: int) -> list[dict]:
    """Bir misol turining bazadagi barcha yaroqli savollari.

    Rasmli savollar ham olinadi: ularning `latex_body` ichida tayyor
    TikZ kodi bor.
    """
    rows = db.execute(
        """SELECT id, latex_body, answer_key, answer_explanation,
                  difficulty_level, difficulty_ball, figure_kind,
                  source_book, source_page_book, source_page, options_json,
                  source_number, source_pdf
           FROM question_bank_v2
           WHERE method_type_id = ?
             AND status = 'qc_passed'
             AND qc_visual = 'pass' AND qc_answer = 'pass'
           ORDER BY id""", (method_type_id,)).fetchall()
    # TO'QILGAN SAVOL OLINMAYDI. Bankda `source_book`/`source_pdf` si
    # «Muallif - Excel kanonik shabloni asosida» bo'lgan yozuvlar bor:
    # ular haqiqiy manbadan emas, misol turi shablonidan YOZILGAN.
    # 09-qism bosma nusxasida mutaxassis belgilagan xatolarning
    # hammasi shu yozuvlarga tushdi -- variantlari ma'nosiz
    # (`coshah =`, `hh =`), mavzuga begona tushuncha (impuls, kinetik
    # energiya) kirib kelgan. Ular `qc_passed` bo'lgani uchun quyidagi
    # sifat filtrlaridan o'tib ketardi: nuqson mazmunda, shaklda emas.
    rows = [r for r in rows
            if "muallif" not in (r["source_book"] or "").lower()
            and "muallif" not in (r["source_pdf"] or "").lower()]
    # QO'LDA CHIQARIB TASHLANGAN SAVOLLAR. Bosma nusxani ko'rib chiqqan
    # mutaxassis «bu masala bu yerda turmasin» desa, uning id si
    # `materials/qoshimcha/chiqarilgan.json` ga sababi bilan yoziladi.
    # Bazaga TEGILMAYDI: savol o'z mavzusida ishlatilishi mumkin, faqat
    # shu hujjatga tushmaydi. Ro'yxat faylda turgani uchun qayta
    # generatsiyada ham kuchda qoladi (2026-09-04).
    chiqar = chiqarilgan_savollar()
    if chiqar:
        rows = [r for r in rows if r["id"] not in chiqar]
    yaroqli = [dict(r) for r in rows
            if tort_variantli(r["options_json"])
            and (OCHIQ_JAVOB or variantlari_toliq(r["options_json"]))
            and chizmasi_joyida(r["latex_body"])
            and chizmasi_shart_emas(r["latex_body"])
            and variantlarni_sanamaydi(r["latex_body"])
            and matni_butun(r["latex_body"])
            and variantlari_farqli(r["options_json"])]
    if BETLAR:
        bosh, oxir = BETLAR
        yaroqli = [r for r in yaroqli
                   if manbaga_tegishli(r)
                   and r["source_page"] is not None
                   and bosh <= r["source_page"] <= oxir]
    if CHETLASH:
        yaroqli = [r for r in yaroqli
                   if not any(k in (r["latex_body"] or "").lower()
                              for k in CHETLASH)]
    if not AFZAL_MANBA:
        return yaroqli
    # Afzal manba oldinga suriladi; yetmasa qolgani orqadan qo'shiladi,
    # shunda tur misolsiz qolmaydi.
    # Afzal manba oldinga, qolgani orqaga. Tanlash avval faqat afzal
    # qismdan boradi; takrorlanish tufayli yetmay qolsa  orqadagi
    # qismdan to'ldiradi -- shunda tur misolsiz qolmaydi.
    afzal = [r for r in yaroqli if manbaga_tegishli(r)]
    qolgan = [r for r in yaroqli if not manbaga_tegishli(r)]
    if FAQAT_MANBA:
        # Zaxirasiz: tur to'lmasa bo'sh qoladi va hujjatda ochiq
        # ko'rsatiladi. Boshqa kitobdan «to'ldirib qo'yish» -- sof
        # to'plam degan va'dani buzadi.
        return afzal
    for r in qolgan:
        r["_zaxira"] = True
    # Afzal manba oldinda, bank zaxirasi orqada. Qaysi biri ishlatilishini
    # `qur()` hal qiladi: afzal manbadan yetarli chiqsa zaxiraga tegilmaydi.
    return afzal + qolgan


# Savol matni chizmaga ishora qiladigan so'zlar ("Rasmda...", "Ushbu
# grafikdan..."). Bu so'zlar bo'lsa-yu chizma bo'lmasa, savolni yechib
# bo'lmaydi.
_CHIZMAGA_ISHORA = re.compile(
    r"rasm(da|dagi|ga)|chizma(da|dagi)|surat(da|dagi)|"
    r"(ushbu|quyidagi|keltirilgan|berilgan)\s+\S*\s*(grafi|rasm|diagramma)",
    re.I)



def variantlari_farqli(options_json):
    """Variantlar bir-biridan farq qiladimi?

    Ikki variant bir xil bo'lsa (`A) 400`, `B) 400`) savolning yagona
    to'g'ri javobi bo'lmaydi. Bunday savolda odatda savol matnidagi
    sonlar ham tushib qolgan bo'ladi -- import nuqsoni.
    """
    if not options_json:
        return True
    try:
        qiymatlar = [str(v).strip() for v in json.loads(options_json).values()]
    except (ValueError, TypeError):
        return True
    return len(set(qiymatlar)) == len(qiymatlar)


def chizmasi_joyida(tana: str | None) -> bool:
    """Chizmaga ishora qilgan savolning chizmasi bor-yo'qligini tekshiradi.

    Ommaviy importda savol matni ko'chib, rasmi ko'chmay qolgan hollar bor.
    Bunday savol LaTeX da xatosiz teriladi -- shuning uchun kompilyator uni
    tutmaydi -- lekin o'quvchi uchun yechib bo'lmaydigan bo'ladi.
    """
    tana = tana or ""
    if not _CHIZMAGA_ISHORA.search(tana):
        return True
    return ("tikzpicture" in tana or "includegraphics" in tana
            or "\\shakl" in tana)



# Importda apostrof o'rniga bo'shliq tushib qolgan matn ("ko rsatilgan",
# "bo lsa") -- bunday savol o'qib bo'lmaydigan darajada buzilgan bo'ladi
# va odatda uning chizmasi ham ko'chmagan.
_BUZUQ_APOSTROF = re.compile(
    r"\b(ko|bo|o|to|g|ta)\s(rsat|lsa|lgan|zgar|lish|xta)", re.I)


def matni_butun(tana):
    """Savol matni buzilmaganmi (apostroflar joyidami)?"""
    return not _BUZUQ_APOSTROF.search(tana or "")


def variant_harflari() -> set[str]:
    """Ruxsat etilgan variant harflari (`--variant` ga qarab)."""
    return set("ABCDE"[:VARIANT_SONI])


def tort_variantli(options_json: str | None) -> bool:
    """Variantlar soni hujjat formatiga mos keladimi.

    Milliy Sertifikat formati 4 ta (A-D), Innova to'plami esa 5 ta
    (A-E) variant beradi. Ikkalasi bitta hujjatda ARALASHMASLIGI
    kerak: javob varag'i qat'iy ustunli, aralash savol tushsa
    o'quvchi katakchani xato belgilaydi. Shuning uchun format
    `--variant` bilan bir marta tanlanadi va shu yerda qat'iy
    ushlanadi.
    """
    if not options_json:
        return True                      # variantlar `latex_body` ichida
    try:
        kalitlar = set(json.loads(options_json))
    except (ValueError, TypeError):
        return True
    return kalitlar <= variant_harflari()


_CHIQARILGAN_KESH: dict[int, str] | None = None


def chiqarilgan_savollar() -> dict[int, str]:
    """Hujjatga OLINMAYDIGAN savollar: savol id si -> chiqarish sababi.

    `chetlash_royxati` dan farqi: u savolni MATNIDAGI so'z bo'yicha
    tashlaydi va tasodifan boshqa savolni ham ushlab qolishi mumkin.
    Bu yerda aniq id turadi -- faqat o'sha savol chiqib ketadi.

    Fayl shakli (`materials/qoshimcha/chiqarilgan.json`):

        {"<qism_mavzu_id>": {"<savol_id>": "nega chiqarilgani"}}

    Sabab MAJBURIY: loyiha qoidasi bo'yicha manbadagi kamchilik
    jimgina tuzatilmaydi, nima va nega o'zgartirilgani yozib qo'yiladi.
    """
    global _CHIQARILGAN_KESH
    if _CHIQARILGAN_KESH is not None:
        return _CHIQARILGAN_KESH
    yol = QOSHIMCHA / "chiqarilgan.json"
    natija: dict[int, str] = {}
    if yol.exists():
        xom = json.loads(yol.read_text(encoding="utf-8"))
        for qism, yozuvlar in xom.items():
            if qism.startswith("_"):      # "_izoh" kabi hujjat maydonlari
                continue
            for sid, sabab in yozuvlar.items():
                natija[int(sid)] = sabab
    _CHIQARILGAN_KESH = natija
    return natija


def chetlash_royxati(subtopic_id: int) -> tuple[str, ...]:
    """Qism mavzuga MOS KELMAYDIGAN savollarni chiqarib tashlash kalitlari.

    Ba'zi savollar noto'g'ri turkumlangan: masalan gorizontga burchak
    ostida otilgan jism masalasi «Erkin tushish» qism mavzusiga tushib
    qolgan. Ular mavzu chegarasidan chiqadi, lekin hech qanday texnik
    xato bermaydi -- shuning uchun faqat O'QIGANDA seziladi.

    Kalitlar `materials/qoshimcha/chetlash.json` da qism mavzu id si
    bo'yicha saqlanadi, shunda `--chetlash` ni har safar qo'lda
    yozish shart bo'lmaydi (2026-08-27).
    """
    yol = QOSHIMCHA / "chetlash.json"
    if not yol.exists():
        return ()
    xom = json.loads(yol.read_text(encoding="utf-8"))
    return tuple(k.lower() for k in xom.get(str(subtopic_id), []))


def qoshimcha_misollari(topic_id: int) -> dict[int, list[dict]]:
    """Kitoblardan qo'lda to'ldirilgan misollar, misol turi bo'yicha."""
    yol = QOSHIMCHA / f"topic-{topic_id}.json"
    if not yol.exists():
        return {}
    xom = json.loads(yol.read_text(encoding="utf-8"))
    natija: dict[int, list[dict]] = {}
    for x in xom.get("misollar", []):
        x.setdefault("difficulty_ball", 3)
        x.setdefault("figure_kind", None)
        x.setdefault("answer_explanation", "")
        natija.setdefault(int(x["method_type_id"]), []).append(x)
    return natija



_SON = re.compile(r"\d+([.,]\d+)?")
_BUYRUQ = re.compile(r"\\[A-Za-z]+")


def _tip_izi(r):
    """Misolning TIPI: sonlar `#` ga almashtirilgan skelet.

    Bir usulning "faqat sonlari boshqa" variantlari bitta izga tushadi.
    """
    t = (r.get("latex_body") or "").split(chr(92) + "begin{tabular}")[0]
    t = _BUYRUQ.sub(" ", t)
    t = _SON.sub("#", t)
    return re.sub(r"[^0-9A-Za-z#]+", "", t).lower()[:150]


def _savol_izi(r):
    """Savolni taqqoslash uchun sodda ko'rinishi.

    Chizma izning bir qismi bo'ladi: IDC kabi to'plamlarda bir necha
    masalaning matni bir xil ("x =?") bo'lib, ular faqat chizmasi bilan
    farq qiladi -- chizmasiz ular takror deb hisoblanib qolardi.
    """
    tana = r.get("latex_body") or ""
    bolaklar = re.split(re.escape(chr(92) + "shakl"), tana)
    t = re.split(re.escape(chr(92) + "begin{tabular}"), bolaklar[0])[0]
    t = re.sub(r"[^0-9A-Za-z]+", "", t).lower()[:120]
    if len(bolaklar) > 1:
        chizma = re.sub(r"[^0-9A-Za-z]+", "", "".join(bolaklar[1:]))
        t += "#" + hashlib.md5(chizma.encode("utf-8")).hexdigest()[:8]
    return t


# Ikki savol bir xil deb hisoblanadigan chegara. Ommaviy importda bir
# savolning "tinch holatini" / "tinchlik holatini" kabi bitta harf
# farq qiladigan nusxalari uchraydi -- aynan taqqoslash ularni
# tutmaydi, shuning uchun o'xshashlik darajasi o'lchanadi.
_OXSHASH = 0.88


def _takrormi(iz, ishlatilgan):
    """Shu savol allaqachon chiqqanmi (deyarli bir xil nusxasi ham)?"""
    if iz in ishlatilgan:
        return True
    for eski in ishlatilgan:
        # Uzunligi keskin farq qilsa taqqoslashning hojati yo'q.
        if abs(len(eski) - len(iz)) > 20:
            continue
        if SequenceMatcher(None, eski, iz).ratio() >= _OXSHASH:
            return True
    return False


def chizmali(r: dict) -> bool:
    """Misolning o'z chizmasi bormi?"""
    tana = (r.get("latex_body") or "") if hasattr(r, "get") else ""
    return ("\\shakl" in tana or "tikzpicture" in tana
            or "includegraphics" in tana)


def tanla(nomzodlar: list[dict], nechta: int) -> list[dict]:
    """Eng soddadan eng qiyingacha `nechta` misol tanlaydi.

    Ikki chekka majburiy: turdagi eng oson va **eng qiyin** misol albatta
    kiradi. Oradagi joylar bo'sh qolsa, oraliq bosqichlardan to'ldiriladi.

    Chizmasi bor misol ham majburiy: qo'llanmaning butun boshli qism
    mavzusi bironta chizmasiz chiqib qolishi mumkin edi -- nomzodlar
    ichida chizmali misol bo'lsa-da, tanlov uni ball bo'yicha chetlab
    o'tardi. O'quvchi uchun chizma matndan kam ahamiyatli emas
    (2026-08-26).
    """
    if not nomzodlar:
        return []
    tartib = sorted(nomzodlar, key=ball)
    if len(tartib) <= nechta:
        return tartib

    olingan = [tartib[0], tartib[-1]]            # eng oson va eng qiyin
    orta = tartib[1:-1]
    while len(olingan) < nechta and orta:
        # qolgan joylarga o'rtadan teng oraliqda tanlaymiz
        olingan.append(orta.pop(len(orta) // 2))
    olingan = olingan[:nechta]

    # Chizmali misol tanlovga tushmagan bo'lsa, uni QO'SHIMCHA o'rin
    # bilan kiritamiz. Birortasini siqib chiqarmaymiz: "eng oson va eng
    # qiyin majburiy" qoidasi ham, chizma ham saqlanadi. Bu faqat
    # chizmali nomzodi bor usullarga tegishli -- hujjat sezilarli
    # o'smaydi.
    if not any(chizmali(m) for m in olingan):
        borlar = {id(m) for m in olingan}
        for m in orta:
            if chizmali(m) and id(m) not in borlar:
                olingan.append(m)
                break

    olingan.sort(key=ball)
    return olingan



# ── Sifat darvozalari ───────────────────────────────────────────
#  Ommaviy importda uchraydigan, LaTeX xatosi bermaydigan, lekin
#  savolni YECHIB BO'LMAYDIGAN qiladigan nuqsonlar.

# Chizmani ko'rishni TALAB qiladigan iboralar. Grafigi so'z bilan
# tavsiflangan savollar bunga tushmaydi -- ular chizmasiz ham yechiladi.
_CHIZMA_SHART = re.compile(
    r"grafi(gi|gidan|kdan|kka|gida)\s+foydalan"
    r"|qaysi\s+grafik|grafiklardan\s+qaysi"
    r"|grafikda\s+ko'rsatilgan|rasmda\s+ko'rsatilgan", re.I)


def variantlari_toliq(options_json):
    """A-D variantlari bormi?

    Bazada variantsiz (ochiq javobli) va ikki qismli ("a) ... b) ...")
    savollar bor. Ular test formatiga tushmaydi: qo'llanmada variant
    qatori bo'sh chiqadi, javob varag'i esa chalkashadi.
    """
    if not options_json:
        return False
    try:
        kalitlar = json.loads(options_json)
    except (ValueError, TypeError):
        return False
    return set(kalitlar) == variant_harflari()


# Chizmasi ko'chmagan grafik savollarining bir qismida import chizmani
# SO'Z bilan tasvirlab, to'rtala variantni savol matnining ichiga sanab
# chiqqan. Natijada savol variantlarni ikki marta takrorlaydi va o'quvchi
# uchun o'qib bo'lmaydigan bo'ladi (2026-08-27).
_VARIANT_SANOQ = re.compile(r"[Vv]ariantlardagi|[Vv]ariantlarda\s+berilgan")
_VARIANT_HARF = re.compile(r"(?<![A-Za-z])([A-E])\)")
# Variantlar jadvali — savol tanasidagi odatiy shakl, nuqson emas.
_VARIANT_JADVAL = re.compile(r"\\begin\{tabular\}.*?\\end\{tabular\}", re.S)


def variantlarni_sanamaydi(tana: str | None) -> bool:
    """Savol matni javob variantlarini o'z ichida sanab bermaydimi?

    Chizma kodi tekshirilmaydi: TikZ da `\\coordinate (A)`, `(B)` kabi
    yozuvlar bor va ular javob varianti emas.

    Variantlar ALOHIDA `tabular` blokida bo'lsa — bu nuqson emas, balki
    bankdagi odatiy shakl: hujjat variantlarni o'zi chizmaydi, shuning
    uchun ular savol tanasida qolishi kerak. Aks holda "Quyidagilardan
    qaysi biri to'g'ri?" turidagi savol yechib bo'lmaydigan bo'lib
    qoladi. Chetlanadigani — variantlar savol GAPINING ichiga aralashib
    ketgan holat.
    """
    bosh = (tana or "").split("\\shakl")[0].split("\\par")[0]
    if _VARIANT_SANOQ.search(bosh):
        return False
    # Variant jadvalidan tashqaridagi harflar hisobga olinadi.
    tashqari = _VARIANT_JADVAL.sub("", bosh)
    return len(set(_VARIANT_HARF.findall(tashqari))) < 2


def chizmasi_shart_emas(tana):
    """Savol chizmani KO'RISHNI talab qilmaydimi?

    "grafikdan foydalanib ... toping" yoki "qaysi grafik mos keladi"
    turidagi savol chizmasiz yechilmaydi -- ularda kerakli sonlar
    matnda umuman berilmaydi.
    """
    tana = tana or ""
    if not _CHIZMA_SHART.search(tana):
        return True
    return ("tikzpicture" in tana or "includegraphics" in tana
            or "\\shakl" in tana)


# ── Matn tuzatuvchilari ─────────────────────────────────────────
#  Importda daraja va indekslar yo'qolgan: `t2`, `m/s2`, `x0`.

# Daraja: harf oldidan koeffitsiyent (`4t2`) yoki birlik ajratkichi
# (`m/s2`) turadi. Indeks: harf yolg'iz turadi (`a1`, `v0`).
_DARAJA_MATH = re.compile(r"(?<![A-Za-z])([A-Za-z])\$([0-4])\$")
# Ajratkichdan keyin faqat KICHIK harf birlik bo'ladi (`m/s2`,
# `kg/m3`). Katta harf esa kattalik: `S2/S1` -- yuzalar NISBATI.
# Uni daraja deb olsak `S^{2}/S^{1}` chiqadi: LaTeX xato bermaydi,
# ma'no esa butunlay boshqa bo'lib qoladi (2026-08-22).
_DARAJA_KUCH = re.compile(r"(?:([0-9])([A-Za-z])|(/)([a-z]))([0-4])(?![0-9])")
_DARAJA_INDEKS = re.compile(
    r"(?<![A-Za-z0-9])(?<!/[a-z])([A-Za-z])([0-4])(?![0-9])")

# Bir xil harfning NISBATI yoki taqqoslanishi (`h3/h5`, `S1:S2`,
# `t1/t2`) -- raqam doim INDEKS: bir kattalikning ikki holati
# solishtiriladi, daraja emas. Umumiy qoida buni ilg'amaydi, chunki
# `_indeks_harflari()` faqat {1,2} juftini indeks deb biladi va
# `h3/h5` da `h3` daraja bo'lib ketadi, `h5` esa 0-4 oralig'idan
# tashqarida qolib umuman formatlanmaydi (2026-08-26).
_NISBAT_INDEKS = re.compile(
    r"(?<![A-Za-z0-9])([A-Za-z])([0-9])(\s*[/:]\s*)\1([0-9])(?![0-9])")


# TeX da rac ning argumenti bitta belgidan iborat bo'lsa qavs shart
# emas: rac a2 = rac{a}{2}. Lekin \daraja_tikla() bunday yozuvdagi
# raqamni DARAJA deb olib rac a^{2} qilib yuboradi -- bu LaTeX xatosi
# bo'lib, hujjat kesilgan holda yasaladi. Shuning uchun avval qavslar
# tiklanadi. Bazada 246 ta savolda uchraydi.
_FRAC_QAVSSIZ = re.compile(
    r"(\\[dt]?frac)\s*(\{[^{}]*\}|[A-Za-z0-9])\s*(\{[^{}]*\}|[A-Za-z0-9])")


def frac_qavsla(s):
    """rac a2 -> rac{a}{2} (ma'no o'zgarmaydi, xato yo'qoladi)."""
    if not s or "frac" not in s:
        return s
    qavsla = lambda t: t if t.startswith("{") else "{%s}" % t
    return _FRAC_QAVSSIZ.sub(
        lambda m: m.group(1) + qavsla(m.group(2)) + qavsla(m.group(3)), s)


# Indeksda turgan MOLEKULA: `p_N2`, `M_H2`, `p_{CO2}` -- azot, vodorod
# va karbonat angidrid gazining bosimi/molyar massasi. Umumiy qoida
# raqamni DARAJA deb oladi va ikki xil zarar keltiradi:
#   `p_N2`   -> `p_N^{2}`  -- ma'no buziladi (bosimning kvadrati);
#   `p_{H2}` -> `p_{H^{2}` -- QAVS YETISHMAYDI, LaTeX to'xtaydi.
# To'g'ri yozuv ichma-ich indeks: `p_{N_{2}}`. Xavfsiz bo'lishi uchun
# faqat ma'lum molekulalar ro'yxati olinadi -- `v_x2` kabi oddiy
# belgilashga tegilmaydi (2026-09-05).
_MOLEKULA = {"H2", "O2", "N2", "O3", "Cl2", "F2", "Br2", "I2", "CO2",
             "SO2", "SO3", "NO2", "N2O", "CH4", "C2H2", "C2H4", "C2H6",
             "C6H6", "H2O", "H2S", "NH3", "H2SO4", "HNO3", "CaCO3"}
_KIMYO_QAVSSIZ = re.compile(r"(?<![A-Za-z0-9])([A-Za-z])_([A-Z][A-Za-z]?)(\d)"
                            r"(?![0-9])")
_KIMYO_QAVSLI = re.compile(r"(?<![A-Za-z0-9])([A-Za-z])_\{([A-Z][A-Za-z]?)(\d)"
                           r"\}")


def _kimyo_indeks(m):
    if m.group(2) + m.group(3) not in _MOLEKULA:
        return m.group(0)
    return "%s_{%s_{%s}}" % (m.group(1), m.group(2), m.group(3))


def daraja_tikla(s):
    """`4t2` -> `4t^{2}`, `a1` -> `a_{1}`, `m/s2` -> `m/s^{2}`.

    Raqam DARAJA bo'ladi faqat harf oldidan koeffitsiyent (`4t2`) yoki
    birlik ajratkichi (`m/s2`) turganda. Qolgan hollarda u INDEKS:
    `a1 > a2 > a3` -- nuqtalar raqami, `v0`, `x0` -- boshlang'ich qiymat.
    Avvalgi "0,1 indeks, 2-4 daraja" qoidasi `a2` ni `a^2` qilib
    yuborardi va savol ma'nosini buzardi.
    """
    if not s:
        return s
    s = frac_qavsla(s)
    # Molekula indeksi HAMMASIDAN oldin: keyin raqam `{}` ichida
    # qoladi va boshqa qoidalar unga tegmaydi.
    s = _KIMYO_QAVSLI.sub(_kimyo_indeks, s)
    s = _KIMYO_QAVSSIZ.sub(_kimyo_indeks, s)
    # Nisbat qolgan qoidalardan OLDIN hal qilinadi: keyin harfdan
    # keyin `_` turadi va boshqa qoidalar bu joyga tegmaydi.
    s = _NISBAT_INDEKS.sub(
        lambda m: "%s_{%s}%s%s_{%s}" % (m.group(1), m.group(2),
                                        m.group(3), m.group(1), m.group(4)), s)
    # `x$0$` ko'rinishi ham uchraydi -- raqam allaqachon math ichida.
    s = _DARAJA_MATH.sub(lambda m: "$%s_{%s}$" % (m.group(1), m.group(2)), s)
    # Koeffitsiyent yoki birlik ajratkichi bo'lsa -- daraja.
    def kuch(m):
        return "%s%s%s{%s}" % (m.group(1) or m.group(3),
                               m.group(2) or m.group(4),
                               _daraja_belgisi(m, "^"), m.group(5))

    s = _DARAJA_KUCH.sub(kuch, s)
    indeksli = _indeks_harflari(s)

    def yolgiz(m):
        harf, raqam = m.group(1), m.group(2)
        belgi = "_" if (harf in indeksli or raqam in "01") else "^"
        return "%s%s{%s}" % (harf, _daraja_belgisi(m, belgi), raqam)

    return _DARAJA_INDEKS.sub(yolgiz, s)


def _daraja_belgisi(m, belgi):
    """Raqamdan keyin `^`/`_` tursa u INDEKS bo'lishi shart.

    `1/n1^{2}` -- Ridberg formulasidagi n$_{1}^{2}$. Ajratkich qoidasi
    (`m/s2`) buni `n^{1}^{2}` qilib yuborardi: bitta harfda ikkita
    daraja LaTeX uchun «Double superscript» xatosi, ya'ni butun satr
    terilmaydi. Harfda daraja allaqachon bor ekan, oldingi raqam
    faqat indeks bo'la oladi (2026-09-05).
    """
    return "_" if m.string[m.end():m.end() + 1] in ("^", "_") else belgi


def _indeks_harflari(s):
    """Qaysi harflar INDEKS bilan ishlatilgan (`a1, a2, a3` kabi)?

    Shu harf 1 dan boshlanuvchi ketma-ket raqamlar bilan uchrasa, bu
    nuqta yoki jism raqami -- daraja emas.
    """
    uchrash = {}
    for m in _DARAJA_INDEKS.finditer(s):
        uchrash.setdefault(m.group(1), set()).add(int(m.group(2)))
    return {harf for harf, raqamlar in uchrash.items()
            if 1 in raqamlar and 2 in raqamlar}


def formulami(s):
    """Matn formula ko'rinishidami (daraja tiklash xavfsizmi)?"""
    s = s or ""
    return ("=" in s or "/" in s) and len(s) < 60


# Yechim izohlarida xom ASCII matematika: `=>`, `2*t`, `m/s^2`, `dv`.
_ASCII_ALMASH = (
    ("=>", " $\\Rightarrow$ "),
    ("<=>", " $\\Leftrightarrow$ "),
    ("m/s^2", "m/s$^{2}$"),
    ("m/s^{2}", "m/s$^{2}$"),
)
# Keyingi operand LOOKAHEAD bilan olinadi: aks holda `2*g*H` da birinchi
# moslik `g` ni yutib yuboradi va ikkinchi `*` o'zgarishsiz qoladi.
_KOPAYTIR = re.compile(r"([\w)\}])\s*\*\s*(?=[\w(\\])")
_DELTA = re.compile(r"(?<![A-Za-z])d(v|x|t|s)(?![A-Za-z])")

# Import qilingan izohlarda ildiz uch xil yoziladi: `\sqrt{...}` (to'g'ri),
# `sqrt(...)` va `ildiz(...)` (xom matn). Oxirgi ikkisi PDF ga shundayligicha
# chiqadi -- o'quvchi "sqrt(1600)" ni o'qiydi. Qavslar ichma-ich bo'lishi
# mumkin (`sqrt(2*(h/2)/g)`), shuning uchun regex emas, qavs sanog'i.
# `sqrt` va `√` hech qachon o'zbekcha so'z emas -- ular doim ildiz.
# `ildiz` esa SO'Z ham («begona ildiz (ODZ ga kirmaydi)», «$t=3$ ildiz
# ($27-15-12=0$)»), shuning uchun undan keyin darhol `(` kelishi shart:
# formulada `ildiz(2h/g)` bo'shliqsiz, matnda esa «ildiz (...)» bo'shliq
# bilan yoziladi (2026-08-28).
_ILDIZ_BOSH = re.compile(r"(?<!\\)\bsqrt\s*\(|(?<!\\)\bildiz\(|√\s*\(")

# Qavssiz shakl: `sqrt3`, `sqrt 9`. Faqat `sqrt` uchun -- `ildiz`
# o'zbekcha so'z ham bo'lgani uchun («ildizlar ko'paytmasi») unga
# qavssiz qoida qo'llanmaydi.
_ILDIZ_QAVSSIZ = re.compile(r"(?<!\\)\bsqrt\s*(\d+|[a-zA-Z])\b|√\s*(\d+|[a-zA-Z])\b")

# Qavs ichi formula emas, MATN ekanini bildiruvchi iz: bo'shliq bilan
# ajratilgan uch va undan ortiq harfli so'z. `2gh`, `v0`, `h1/h2` bunga
# tushmaydi; `ODZ ga kirmaydi` tushadi.
_ILDIZ_MATNMI = re.compile(r"[A-Za-z']{3,}\s+[A-Za-z']|[A-Za-z']\s+[A-Za-z']{3,}")


def ildiz_tikla(s: str) -> str:
    """`sqrt(2gh)`, `ildiz(2h/g)` -> `$\\sqrt{2gh}$`."""
    if not s:
        return s
    natija, oxir = [], 0
    while True:
        m = _ILDIZ_BOSH.search(s, oxir)
        if not m:
            natija.append(s[oxir:])
            return _ILDIZ_QAVSSIZ.sub(
                lambda x: "$\\sqrt{%s}$" % (x.group(1) or x.group(2)),
                "".join(natija))
        i, chuqur = m.end(), 1
        while i < len(s) and chuqur:
            if s[i] == "(":
                chuqur += 1
            elif s[i] == ")":
                chuqur -= 1
            i += 1
        if chuqur:                      # yopilmagan qavs -- tegilmaydi
            natija.append(s[oxir:m.end()])
            oxir = m.end()
            continue
        natija.append(s[oxir:m.start()])
        # Ildiz osti butunlay math ichiga tushadi, shuning uchun u yerdagi
        # ajratgichlar olib tashlanadi -- `$\sqrt{2$\cdot$10}$` LaTeX da
        # matematikani yopib qo'yadi va "Missing $" xatosini beradi.
        # Ichma-ich ildiz: `sqrt(2 - sqrt(2))`. Ichkisini REKURSIV
        # o'giramiz, aks holda u xom `sqrt(2)` bo'lib qavs ichida qoladi
        # va keyingi yurish uni matematika ICHIDA `$\sqrt{2}$` qilib
        # o'rab, ajratkichni buzadi (2026-08-27).
        ichki = ildiz_tikla(s[m.end():i - 1].strip())
        # `\cdot` dan keyin bo'shliq shart: `\cdotg` aniqlanmagan buyruq.
        ichki = (ichki.replace("$\\cdot$", "\\cdot ").replace("$", ""))
        # «begona ildiz (ODZ ga kirmaydi)» -- `ildiz` bu yerda O'ZBEKCHA
        # so'z, qavs ichi esa izoh. Uni formulaga aylantirsak matn ildiz
        # ostiga tushib qoladi. Formulada bo'shliq bilan ajratilgan
        # uch va undan ortiq harfli so'z bo'lmaydi (2026-08-27).
        # Ichida matematik belgi bo'lsa (`$`, `^`, `_`, buyruq), bu
        # aniq FORMULA -- «matnmi?» tekshiruvi qo'llanmaydi. Aks holda
        # `sqrt($a^{2}$ + $b^{2}$ - 2ab·cos α)` dagi «cos» so'z deb
        # hisoblanib, ildiz yasalmay qolardi (2026-08-28).
        formulali = any(x in ichki for x in ("$", "^", "_", "\\"))
        if not formulali and _ILDIZ_MATNMI.search(
                re.sub(r"\\[a-zA-Z]+", " ", ichki)):
            # Prefiks yuqorida allaqachon qo'shilgan -- bu yerda faqat
            # mosliknnig o'zi tegilmasdan o'tkaziladi.
            natija.append(s[m.start():m.end()])
            oxir = m.end()
            continue
        natija.append("$\\sqrt{%s}$" % ichki)
        oxir = i


# Importda yechim izohiga tekshiruvchining ichki qaydlari qo'shilib
# kelgan: "Manba kaliti ham A.", "Javob: 40 m/s -> A.". Bular
# o'quvchiga mo'ljallanmagan -- qo'llanmada javob alohida chiqadi.
_META_JUMLA = re.compile(
    r"\s*(?:[^.]*Manba\s+kaliti[^.]*\."
    r"|Javob\s*:[^.]*->\s*[A-D][^.]*\."
    # Tekshiruvchining ish qaydi: "Betni render qilib to'rtala rasm
    # ko'rildi." Bu yechim qadami emas -- o'quvchiga hech narsa bermaydi
    # va hujjatning ichki ish jarayonini oshkor qiladi (2026-08-26).
    r"|[^.]*\b(?:betni\s+render|render\s+qil\w*|chizma\s+ko'?rildi"
    r"|rasm\w*\s+ko'?rildi|kalit\s+bilan\s+mos)[^.]*\."
    # Import jarayoni haqidagi qaydlar. Bosh harfli belgi (MANBA
    # MUAMMOSI:, DIQQAT:, QO'SHIMCHA:) VA jarayon so'zi -- ikkalasi
    # birga bo'lishi shart: yolg'iz «ajratuvchi» geometriyada ham
    # uchraydi («kvadratlarni ajratuvchi chiziq») (2026-08-27).
    r"|(?:MANBA\s+MUAMMOSI|QO'SHIMCHA|DIQQAT|ESLATMA)\s*:[^.]*"
    r"\b(?:ajratuvchi|kolontitul|render\w*|manba|PDF|tiklandi)\b[^.]*\.)",
    re.I)

# Importda savol matni oxiriga manbadagi masala/bet raqami yopishib
# kelgan: "...qaysi biri yerga oldin tushadi? . $13$". Savol belgisidan
# keyin turgan yolg'iz son har doim chiqindi.
_SAVOL_CHIQINDI = re.compile(r"([?!])\s*\.?\s*\$?\d{1,3}\$?\s*$")


def savol_chiqindi(s: str) -> str:
    """Savol matni oxiridagi yolg'iz raqamni olib tashlaydi."""
    return _SAVOL_CHIQINDI.sub(r"\1", s or "")


# Matn shriftida (Latin Modern Roman) glifi yo'q belgilar. Ular XATO
# BERMAYDI -- shunchaki tushib qoladi, ya'ni `v₀ = 30 m/s` PDF da
# `v = 30 m/s` bo'lib chiqadi va savol ma'nosi buziladi. Bu nuqson
# faqat tayyor PDF ni O'QIGANDA sezilardi (2026-08-26).
#
# `_MATN_BELGILAR` shu maqsadda allaqachon bor edi, lekin faqat
# sarlavhalarga qo'llanardi; misol matni va yechim izohi undan
# chetda qolgan.
_TILDA_NISBAT = re.compile(r"(?<=[\w\}\$])\s*~\s*(?=[\w\\\$])")

# `v₀ₓ` kabi ketma-ket ikki Unicode indeks alohida-alohida `$_{0}$$_{x}$`
# ga aylanadi; keyingi bosqich `$$` ni qisqartirib `_{0}_{x}` qilib
# qo'yadi -- LaTeX da bu "Double subscript" xatosi.
_INDEKS_JUFT = re.compile(r"\$_\{([^{}]+)\}\$\$_\{([^{}]+)\}\$")

# `w₁²` -> `$w_{1}$²`: daraja math bo'lagidan TASHQARIDA qolib, keyingi
# bosqich uni `$w_{1}$^{2}` qilib buzadi. Daraja oldingi bo'lakning
# ICHIGA kiritiladi: `$w_{1}^{2}$`. Jadvalga `²` qo'shish yaramaydi --
# u darajani mustaqil `$^{2}$` qilib, muammoni ko'chiradi (2026-08-27).
_DARAJA_MATHGA = re.compile(r"\$([^$]+)\$([²³])")
_YUQORI = {"²": "2", "³": "3"}


def glif_tuzat(s: str) -> str:
    """Shriftda yo'q belgilarni LaTeX buyrug'iga almashtiradi."""
    if not s:
        return s
    # `~` LaTeX da uzilmas bo'shliq -- proporsionallik ma'nosida
    # ishlatilgani uchun alohida qaraladi.
    s = _TILDA_NISBAT.sub(r" $\\sim$ ", s)
    s = s.replace("⇒", r"$\Rightarrow$").replace("✓", r"$\checkmark$")
    s = s.replace("≥", r"$\geq$").replace("≤", r"$\leq$")
    # TARTIB: avval indeks/daraja belgilari, KEYIN ildiz.
    # Teskarisi bo'lsa `√(v₁² + v₂²)` avval `$\sqrt{v₁² + v₂²}$` bo'lib,
    # so'ng `₁` -> `$_{1}$` ildiz ICHIGA tushadi va matematikani yopib
    # qo'yadi ("Missing $ inserted"). Bu tartibda esa ildiz osti
    # allaqachon `$_{1}$` bo'ladi va `ildiz_tikla()` ortiqcha
    # ajratgichlarni o'zi tozalaydi (2026-08-27).
    for belgi, buyruq in _MATN_BELGILAR:
        if belgi == "√":
            continue      # `√` ildiz osti bilan birga olinadi, quyida
        s = s.replace(belgi, buyruq)
    # Yonma-yon ikki indeks: `v₀ₓ` -> `$_{0}$$_{x}$` -> birlashtiriladi,
    # aks holda `v$_{0}_{x}$` chiqib "Double subscript" xatosi beradi.
    s = _INDEKS_JUFT.sub(r"$_{\1\2}$", s)
    s = _DARAJA_MATHGA.sub(
        lambda m: "$%s^{%s}$" % (m.group(1), _YUQORI[m.group(2)]), s)
    return ildiz_tikla(s)


def izoh_tozala(s):
    """Xom ASCII matematikani o'qiladigan ko'rinishga keltiradi."""
    if not s:
        return s
    for eski, yangi in _ASCII_ALMASH:
        s = s.replace(eski, yangi)
    s = _META_JUMLA.sub("", s)
    # TARTIB MUHIM. Ko'paytirish ildizdan OLDIN almashtiriladi: aks holda
    # `sqrt(4*alfa^2)` avval `$\sqrt{4*alfa^2}$` bo'lib, keyin `*` uning
    # ICHIGA `$\cdot$` bo'lib tushadi va matematikani yopib qo'yadi
    # ("Missing $ inserted"). `glif_tuzat()` ichida `ildiz_tikla()` bor,
    # u ildiz ostidagi ortiqcha ajratgichlarni o'zi tozalaydi.
    s = _KOPAYTIR.sub(r"\1$\\cdot$", s)
    s = glif_tuzat(s)
    s = _DELTA.sub(r"$\\Delta \1$", s)
    return s.strip()

# ─────────────────────────── matn ───────────────────────────

def tire(s: str) -> str:
    """Barcha uzun tirelar oddiy chiziqqa keltiriladi: `-`."""
    s = (s or "").replace("---", "-").replace("—", "-").replace("–", "-")
    # LaTeX manbaidagi `--` (en dash) ham bitta chiziq bo'lsin
    return re.sub(r"(?<!-)--(?!-)", "-", s)


# ── O'zbekcha bo'g'inga ko'chirish ──────────────────────────────
#  LaTeX ning inglizcha ko'chirishi o'zbek so'zlarini noto'g'ri bo'ladi
#  ("natu-ral", "qo'shi-luvchi"). Shuning uchun avtomatik ko'chirish
#  o'chiriladi (preambulada) va bo'g'in chegaralari shu yerda hisoblanib,
#  so'zlarga `\-` (ixtiyoriy ko'chirish belgisi) qo'yiladi.
#
#  Qoidalar:
#   - har bo'g'inda bitta unli bo'ladi;
#   - ikki unli orasida bitta undosh bo'lsa, u keyingi bo'g'inga o'tadi
#     (ba-la, ki-tob);
#   - ikkita undosh bo'lsa, ular ajraladi (kel-di, ming-lar);
#   - uchtadan ko'p bo'lsa, oxirgisi keyingi bo'g'inga o'tadi;
#   - `sh`, `ch`, `ng`, `o'`, `g'` bo'linmaydi;
#   - qatorda bitta harf yolg'iz qolmaydi (chetdan kamida ikki harf).

APOS = "'‘’ʻʼ'"
UNLI = set("aeiouAEIOU")


def _birliklar(soz: str) -> list[str]:
    """So'zni harf birliklariga ajratadi: sh, ch, ng, o', g' — yaxlit."""
    b, i, n = [], 0, len(soz)
    while i < n:
        ikki = soz[i:i + 2].lower()
        if i + 1 < n and (ikki in ("sh", "ch", "ng")
                          or (soz[i].lower() in "og" and soz[i + 1] in APOS)):
            b.append(soz[i:i + 2])
            i += 2
        else:
            b.append(soz[i])
            i += 1
    return b


def _unlimi(u: str) -> bool:
    return u[0] in UNLI and u.lower() not in ("sh", "ch", "ng")


# Ustunga sig'maydigan displey formula chetga chiqib ketadi (u satrga
# bo'linmaydi). Shu uzunlikdan oshgan `$$...$$` satrli `$...$` ga
# o'tkaziladi -- satrli formula munosabat belgisida bo'linadi.
_DISPLEY_CHEK = 70
# `[^$]` muhim: yonma-yon turgan ikkita SATRLI formula (`$\cdot$$t^{2}$`)
# ham `$$` juftini hosil qiladi. `(.+?)` bilan qidirilsa u displey
# formula deb olinib, ikkala chekkadan bittadan `$` olib tashlanadi va
# matematika yopilmay qoladi ("Missing $ inserted"). Haqiqiy displey
# formulaning ichida esa `$` bo'lmaydi (2026-08-26).
_DISPLEY = re.compile(r"\$\$([^$]+?)\$\$", re.S)


def displey_qisqart(matn: str) -> str:
    """Uzun `$$...$$` -> `$...$` (bo'linadigan bo'lsin)."""
    if not matn or "$$" not in matn:
        return matn
    return _DISPLEY.sub(
        lambda m: ("$%s$" % m.group(1).strip()
                   if len(m.group(1)) > _DISPLEY_CHEK
                   else m.group(0)), matn)


def bogin(soz: str) -> str:
    """So'zga bo'g'in chegaralarida `\\-` qo'yadi."""
    b = _birliklar(soz)
    unli_orni = [i for i, u in enumerate(b) if _unlimi(u)]
    if len(unli_orni) < 2:
        return soz                      # bir bo'g'inli — ko'chirilmaydi

    kesim = []                          # birlik indekslari: shu yerdan oldin uziladi
    for k in range(len(unli_orni) - 1):
        v1, v2 = unli_orni[k], unli_orni[k + 1]
        c = v2 - v1 - 1                 # oradagi undoshlar soni
        if c == 0:
            kesim.append(v2)            # o-ila
        elif c == 1:
            kesim.append(v2 - 1)        # ba-la
        else:
            kesim.append(v2 - 1)        # kel-di, ming-lar: oxirgisi keyingiga
    # chetda bitta harf qolmasin
    kesim = [k for k in kesim if k >= 2 and len(b) - k >= 2]

    natija, oldingi = [], 0
    for k in kesim:
        natija.append("".join(b[oldingi:k]))
        oldingi = k
    natija.append("".join(b[oldingi:]))
    return "\\-".join(natija)


# Argumenti bo'g'inlanmaydigan buyruqlar (nomlar, yo'llar, o'lchamlar).
QORIQ = ("begin|end|label|ref|input|include|includegraphics|usepackage|"
         "documentclass|color|textcolor|definecolor|colorbox|fcolorbox|"
         "setmainfont|newfontfamily|csname|hspace|vspace|rule|makebox|"
         "parbox|resizebox|newcommand|renewcommand|newenvironment|"
         "qoidalar|qoidaBlok|shakl|usul|misol|joy|qadam|katakband|"
         "uzilishOrn|oqyolak|tolablok|xonaKatak|yoyilma|sonlarNuri|"
         "gaussJuft|taqsimot|amalTartibi|sonTuzish|galvir|venn|oxirgi|"
         "karrali|boluvchiJadval|boluvchiJuft|boluvchi|ajratish|"
         "ekubekuk|evklid")

# `(?![a-zA-Z])` muhim: usiz `\boluvchiJadval` nomi `\boluvchi` deb
# kesilib, qolgan "Jadval" oddiy matn sifatida bo'g'inlanib ketardi.
_HIMOYA = re.compile(
    r"(\$[^$]*\$"                       # ichki matematika
    r"|\\\[.*?\\\]"                     # ko'rgazmali formula
    r"|\\(?:%s)(?![a-zA-Z])\s*(?:\[[^\]]*\])?(?:\{[^{}]*\})*"  # qo'riqlanadigan
    r"|\\[a-zA-Z@]+"                    # boshqa buyruq nomlari
    r"|\\.)" % QORIQ, re.S)

_SOZ = re.compile(r"[A-Za-z‘’ʻʼ']{5,}")


# Matematik yozuv `$...$` siz kelgan hollar: `v^2 = v0^2 + 2as`,
# `S_{x} = x - x_{0}`. LaTeX da `_` va `^` matn rejimida XATO beradi va
# butun hujjat kompilyatsiyasi to'xtaydi. Import qilingan yechimlarning
# yarmiga yaqinida shunday -- ularni chiqarib tashlab bo'lmaydi, tuzatiladi.
# Asos harf yoki raqam bo'lmasligi ham mumkin: `(g*t)^{2}` da
# daraja qavsdan keyin keladi. Shunda faqat `$^{2}$` o'raladi.
# Daraja ishorali ham bo'ladi: `10^-6`, `10^{-3}`. Ishorasiz namuna
# bunday yozuvda `^` ni matn rejimida qoldirib, LaTeX ni to'xtatardi.
# Ko'rsatkich bir belgidan uzun bo'lishi mumkin (`10^-11`): bitta
# belgi olinsa `$10^{-1}$1` chiqib, ma'no buziladi -- LaTeX esa xato
# bermaydi. Qavsli ko'rsatkich (`^(1/3)`) ham uchraydi: u ushlanmasa
# `^` matn rejimida qolib, butun hujjat to'xtaydi.
# DIQQAT: `\w` pastki chiziqni ham qamrab oladi. Shu sababli
# `v_y_o'rt` da asos sifatida `v_y` olinib, `$v_y_{o}$` chiqardi --
# LaTeX "Double subscript" berib hujjatni yarim qoldiradi. Shuning
# uchun asos va ko'rsatkichda faqat harf-raqam ruxsat etiladi.
# `(?<!\\)` ham zarur: manba matnida `rho\_temir` kabi ALLAQACHON
# ekranlangan pastki chiziq uchraydi (matn rejimida to'g'ri yozuv).
# Usiz `$_{temir}$` o'raladi va oldidagi teskari chiziq ochuvchi `$`
# ni ekranlab qo'yadi -- matematika yopilmay qoladi, LaTeX
# "Missing $ inserted" berib hujjatni kesadi (2026-08-22).
# Oxirgi guruh IXTIYORIY ikkinchi ko'rsatkich: `w_{1}^2` da asos va
# daraja BIR martada o'ralishi kerak. Aks holda `$w_{1}$` va `$^{2}$`
# alohida chiqadi, keyin `_QOSH_INDEKS` ular orasidagi `$$` ni
# qisqartirib ajratkichni buzadi: `$w_{1}$^{2}` (2026-08-28).
# Argument ichida BIR DARAJA ichma-ich qavs bo'lishi mumkin: o'nlik
# kasr `{,}` bilan yoziladi, shuning uchun `2^{-0{,}5}` ning argumenti
# `{-0{,}5}`. Oldingi naqsh `[^{}]*` bilan uni umuman tutmagan va
# ko'rsatkich MATN rejimida qolib «Missing $ inserted» bergan.
_QAVS = r"\{(?:[^{}]|\{[^{}]*\})*\}"
_BARE_MATH = re.compile(
    r"([A-Za-z0-9]*)(?<!\\)([_^])(%s|\([^()]*\)|-?[A-Za-z0-9]+)"
    r"((?:[_^](?:%s|-?[A-Za-z0-9]+))?)" % (_QAVS, _QAVS))
# `\$\$...\$\$` BIRINCHI turadi: muqobillar tartibi hal qiladi. Usiz
# `\$[^$]*\$` bo'sh `\$\$` ni topib, formulani matn deb qoldirardi va
# `math_himoya()` har hadni alohida `\$...\$` ga o'rab yuborardi
# (`material-1` topdi, 2026-08-19).
_MATH_BLOK = re.compile(r"\$\$[\s\S]*?\$\$|\$[^$]*\$|\\\[[^]]*\\\]")


# LaTeX ning maxsus belgilari import qilingan matnda himoyalanmagan holda
# uchraydi. `%` -- izoh belgisi: undan keyingi hamma narsa, shu jumladan
# yopuvchi qavslar ham, yo'qoladi va butun hujjat kesiladi. Bunday savol
# atigi ikkita bo'lsa ham, bittasi butun faylni buzadi.
# Manba matnida ko'rinmas boshqaruv belgisi uchraydi: misol
# yozilayotganda ikki teskari chiziq o'rniga bitta yozilsa
# (`\\vec` -> `\vec`), Python uni VERTIKAL TABGA (0x0B)
# aylantiradi. LaTeX shunda "Text line contains an invalid
# character" berib, hujjatni to'liq chiqarmaydi. Belgi ekranda
# ko'rinmagani uchun manbadan qidirib topib bo'lmaydi.
_BOSHQARUV = re.compile(
    "[" + chr(0) + "-" + chr(8) + chr(11) + chr(12)
    + chr(14) + "-" + chr(31) + chr(127) + "]")


# ── Import qilingan matndagi yozuv nuqsonlari ──────────────────
# Bularning hech biri LaTeX xatosi bermaydi: hujjat chiroyli chiqadi,
# lekin yozuv noto'g'ri bo'ladi. Shuning uchun matn darajasida
# tuzatiladi (2026-08-22, foydalanuvchi topgan).

# `1.5` -> `1,5`: o'zbek matnida kasr vergul bilan yoziladi.
# `(?![0-9]*(pt|mm|ex|...|\\))` -- LaTeX o'lchamiga
# tegmaslik uchun: `p{0.45\linewidth}`, `[1.6ex]`.
_NUQTALI_KASR = re.compile(
    r"(?<=[0-9])[.](?=[0-9])(?![0-9]*\s*(?:\\|pt|mm|cm|in|ex|em|bp|sp|pc|dd|cc)\b)")

# `$1,5$` math rejimida "1, 5" bo'lib bosiladi -- vergul
# tinish belgisi sifatida bo'shliq qo'shadi. To'g'ri yozuv
# `1{,}5`. Matn rejimida ham xavfsiz.
_KASR_VERGUL = re.compile(
    r"(?<=[0-9]),(?=[0-9])(?![0-9]*\s*(?:\\|pt|mm|cm|in|ex|em|bp|sp|pc|dd|cc)\b)")

# `harakatlanmoqda.U` -> `harakatlanmoqda. U`. Faqat kichik harf +
# nuqta + KATTA harf holati olinadi -- qisqartmalar (`m.a.b.`) va
# sonlar tegmaydi.
_NUQTA_BOSHLIQ = re.compile(r"([a-z''\u2019\u02bb])[.]([A-Z])")

# `V=9-1,5t` -> `v = 9-1,5t`. Faqat o'ng tomonida `t` bor bo'lsa --
# aks holda `V` hajm bo'lishi mumkin.
_KATTA_V = re.compile(
    r"(?<![A-Za-z\\])V(?=\s*=\s*[-+0-9\s,.$\\{}]*[*]?\s*t\b)")

# `vo'r` -> `v_{o'rt}`: o'rtacha tezlik.
_ORT_TEZLIK = re.compile(r"\bvo['\u2019\u02bb]r\b")

# `\u03b8 = 2t + 4` -> `v = 2t + 4`: OCR `v` ni teta deb o'qigan.
# Faqat tenglik oldida turgan yolg'iz teta almashtiriladi.
_TETA_TEZLIK = re.compile(r"\u03b8(?=\s*=)")


def imlo_tuzat(s: str) -> str:
    """Import matnidagi yozuv nuqsonlarini tuzatadi."""
    if not s:
        return s
    for eski, yangi in _QOSHTIRNOQ:
        s = s.replace(eski, yangi)
    s = _EGRI_APOSTROF.sub("'", s)
    s = _TETA_TEZLIK.sub("v", s)
    s = _KATTA_V.sub("v", s)
    s = _ORT_TEZLIK.sub("v$_{o'rt}$", s)
    s = _NUQTALI_KASR.sub(",", s)
    s = _KASR_VERGUL.sub("{,}", s)
    return _NUQTA_BOSHLIQ.sub(r"\1. \2", s)


# Manbada uch xil apostrof aralashib keladi: `o'`, `o‘`, `o’`. Bitta
# hujjatda ikkalasi ham chiqsa ("yo'lning" va "yo’lning") ko'zga
# tashlanadi. Loyiha standarti -- to'g'ri apostrof (2026-08-26).
# Manbada apostrof o'rnida OLTI xil belgi uchraydi. Backtick (`) ayniqsa
# xavfli: LaTeX uni ochuvchi qo'shtirnoq deb teradi, natijada `bo`lgan`
# noto'g'ri tomonga qaragan tirnoq bilan chiqadi (2026-08-27).
_EGRI_APOSTROF = re.compile(r"[‘’ʻʼ′‟`´]")

# Haqiqiy qo'shtirnoqlar: o'zbek matnida « » ishlatiladi.
_QOSHTIRNOQ = ((("“", "«"), ("”", "»"), ("„", "«")))

# Formula ichidagi ayirish belgisi. Matn rejimidagi `-` qisqa defis
# bo'lib teriladi (`45 - 5`), minus esa `$-$` bo'lishi kerak.
#
# Qoida ataylab TOR: faqat tenglik belgisi bor qatorda va faqat
# son/qavs orasida. Harflarga ruxsat berilsa "Yo'l - bu skalyar
# kattalik" dagi tire ham minusga aylanib ketadi, bu esa nuqsonni
# tuzatish emas, yangisini yasash bo'lardi. O'zgaruvchi qatnashgan
# ayirish bu bosqichga kelganda allaqachon `$...$` ichida bo'ladi.
_MATN_MINUS = re.compile(r"(?<=[\d\)\}]) - (?=[\d\(])")


def minus_tikla(s: str) -> str:
    """Formula qatoridagi defisni haqiqiy minusga aylantiradi."""
    if not s or "=" not in s or " - " not in s:
        return s
    natija, oxir = [], 0
    # `$...$` ichida minus allaqachon to'g'ri -- u yerga tegilmaydi.
    for m in _HIMOYA.finditer(s):
        natija.append(_MATN_MINUS.sub(" $-$ ", s[oxir:m.start()]))
        natija.append(m.group(0))
        oxir = m.end()
    natija.append(_MATN_MINUS.sub(" $-$ ", s[oxir:]))
    return "".join(natija)


def boshqaruv_tozala(s: str) -> str:
    """Ko'rinmas boshqaruv belgilarini olib tashlaydi."""
    return _BOSHQARUV.sub("", s) if s else s


def belgi_himoya(s: str) -> str:
    """Himoyalanmagan `%` va `#` belgilarini ekranlaydi."""
    if not s:
        return s
    natija, oldingi = [], ""
    for belgi in s:
        if belgi in "%#" and oldingi != chr(92):
            natija.append(chr(92) + belgi)
        else:
            natija.append(belgi)
        oldingi = belgi
    return "".join(natija)


# `v_y_o'rt` kabi IKKI pastki chiziqli yozuv import qilingan
# yechimlarda uchraydi. Ikkinchi `_` ni indeks deb olsak LaTeX
# "Double subscript" beradi, matn rejimida qoldirsak "Missing $".
# Amalda ikkinchi qism qisqartma (o'rtacha) -- uni oddiy matn qilib
# qoldirish ma'noni saqlaydi: `v_y o'rt`.
_KOP_INDEKS = re.compile(r"([A-Za-z])_([A-Za-z0-9]+)_(?=[A-Za-z])")

# `F2_ideal` avval `daraja_tikla()` da `F_{2}_ideal` ga aylanadi --
# birinchi indeks QAVS ichida, shuning uchun yuqoridagi naqsh uni
# tutmaydi va `_ideal` ikkinchi indeks bo'lib "Double subscript"
# beradi (hujjat kesiladi). Ikkinchi qism -- qisqartma, uni oddiy
# matn qilib qoldiramiz: `F_{2} ideal` (2026-08-22).
# `v_y0` manbada uchraydi: `daraja_tikla()` uni `v_y_{0}` ga
# aylantiradi -- ikki indeks ketma-ket, LaTeX "Double subscript"
# beradi. Aslida bu BITTA indeks: boshlang'ich y tezligi.
_INDEKS_QOSH = re.compile(
    r"([A-Za-z])_([A-Za-z])_\{([A-Za-z0-9]+)\}")


_KOP_INDEKS_QAVS = re.compile(
    r"([A-Za-z])_\{([A-Za-z0-9]+)\}_(?=[A-Za-z])")


# `$\upsilon$$_{p}$` ko'rinishi: yunon harfi math
# blokiga o'ralgach, undan keyingi indeks ALOHIDA blokka tushib
# qoladi. Asossiz indeks LaTeX ni to'xtatadi. Ikkalasini bitta
# blokka birlashtiramiz: `$\upsilon_{p}$`.
# `m$$^{-3}$$` -- manbadagi IKKILANGAN ajratgich. Uni oddiy
# juftlikka keltirmasak, quyidagi chok qoidasi ochuvchi `$$` ni
# olib tashlab, `m^{-3}` ni matn rejimida qoldiradi.
_QOSH_INDEKS = re.compile(
    r"\$\$([_^]\{[^{}]*\})\$\$")


DOLLAR = chr(36)

# `$$` + ko'rsatkich + yopuvchi `$` (ikkinchi `$` ixtiyoriy).
# Uchinchi guruh ataylab ajratilgan: ochiq guruh holatida u joyida
# qoladi, aks holda yutiladi.
_KOSATKICH_QOSH = re.compile(r"\$\$([_^])({[^{}]*})\$(\$?)")
# Ketma-ket ikki indeks: `_{0}_{y}` -> `_{0y}`.
_IKKI_INDEKS = re.compile(r"_\{([^{}]+)\}_\{([^{}]+)\}")
# QAYD (2026-08-27): `$w_{1}$^{2}` ni tuzatish uchun bu yerda
# `\$([^$]+)\$\^\{?(\w+)\}?` qoidasi sinab ko'rilgan edi -- u 12 qismli
# namunada xatoni 16 dan 280 ga oshirdi. Sababi: `[^$]+` math BO'LMAGAN
# joyni ham qamrab, `^` ni tasodifan uchragan `$...$` ga yopishtiradi.
# Bu nuqson `daraja_tikla()` bosqichida, ya'ni math o'ralishidan OLDIN
# hal qilinishi kerak -- keyin emas.


# `m_$\alpha$` -- indeks o'rnida allaqachon math
# blokiga o'ralgan yunon harfi turadi. Umumiy qoida indeks
# sifatida faqat harf-raqamni oladi, shuning uchun `_` matn
# rejimida qolib LaTeX ni to'xtatadi. Ikkalasini bitta blokka
# birlashtiramiz: `$m_{\alpha}$`.
#
# Asos BO'SH BO'LMASLIGI shart (`+`, `*` emas). Bo'sh asosga ruxsat
# berilsa, `kub\_$\sqrt{2}$` (qochirilgan pastki chiziq -- oddiy
# belgi, indeks emas) `kub\$_{\sqrt{2}}$` ga aylanadi: `\$` endi
# qochirilgan dollar, `_` esa matn rejimida qoladi va xelatex
# «Missing $ inserted» beradi. `+` bilan naqsh `\` ga yopisha
# olmaydi, chunki u harf-raqam emas.
_INDEKS_MATH = re.compile(r"([A-Za-z0-9]+)([_^])\$([^$]+)\$")


def _qosh_ajratgichni_yig(s: str) -> str:
    """`$$` dan keyingi ko'rsatkichni TO'G'RI guruhga biriktiradi.

    Ikki holat bir xil ko'rinadi, lekin teskari ishlov talab qiladi.
    Farqi -- `$$` dan oldin ochiq math guruhi bormi:

        4$x$$^{2}$$y$  ->  4$x^{2}$$y$   birinchi `$` `$x` ni YOPADI,
                                         ko'rsatkich o'sha guruhga kiradi
        m$$^{-3}$$     ->  m$^{-3}$      ochiq guruh yo'q, ikkilangan
                                         ajratgich sodda juftlikka keladi

    Ilgari ikkalasiga bitta qoida qo'llanardi va ikkinchisi
    `m^{-3}$$` bo'lib chiqardi: ko'rsatkich MATN rejimida qolib,
    LaTeX «Missing $ inserted» bilan hujjatni kesardi. Fizika
    birliklarida (`m^{-3}`, `s^{-1}`, `kg*m^{-3}`) bu doim uchraydi --
    ya'ni nuqson bitta savolda emas, butun fizika qo'llanmasida edi.

    Ochiqlik AJRATGICHLAR SONI bilan aniqlanadi: undan oldin toq
    sonda `$` bo'lsa, guruh ochiq.
    """
    natija: list[str] = []
    oxir = 0
    for m in _KOSATKICH_QOSH.finditer(s):
        natija.append(s[oxir:m.start()])
        ochiq = ("".join(natija).count(DOLLAR) % 2) == 1
        belgi, arg, qoshimcha = m.group(1), m.group(2), m.group(3) or ""
        if ochiq:
            natija.append(belgi + arg + DOLLAR + qoshimcha)
        else:
            natija.append(DOLLAR + belgi + arg + DOLLAR)
        oxir = m.end()
    natija.append(s[oxir:])
    return "".join(natija)



def math_himoya(s: str) -> str:
    """Matn rejimidagi `x^2` / `S_{x}` yozuvlarini `$...$` ichiga oladi.

    Allaqachon `$...$` ichida bo'lgan qismlarga tegilmaydi.
    """
    if not s or ("_" not in s and "^" not in s):
        return s

    s = _KOP_INDEKS.sub(r"\1_\2 ", s)
    s = _INDEKS_QOSH.sub(r"\1_{\2\3}", s)
    s = _KOP_INDEKS_QAVS.sub(r"\1_{\2} ", s)
    s = _INDEKS_MATH.sub(r"$\1\2{\3}$", s)

    def tuzat(matn: str) -> str:
        def bir_math(m):
            arg = m.group(3)
            # `strip("{}")` EMAS: u ichma-ich indeksda (`{N_{2}}`)
            # ikkala yopuvchi qavsni ham yeb yuboradi va natija
            # `{N_{2}` bo'lib qoladi -- LaTeX «File ended while
            # scanning» bilan to'xtaydi. Faqat bitta juft olinadi.
            arg = arg[1:-1] if arg[0] == "{" else arg
            # 4-guruh -- ikkinchi ko'rsatkich (`^2` yoki `_{x}`), bo'lsa
            # u ham SHU math bo'lagi ichida qoladi.
            ikkinchi = m.group(4) or ""
            if ikkinchi and ikkinchi[1] != "{":
                ikkinchi = "%s{%s}" % (ikkinchi[0], ikkinchi[1:])
            return "$%s%s{%s}%s$" % (m.group(1), m.group(2), arg, ikkinchi)

        return _BARE_MATH.sub(bir_math, matn)

    natija, oxir = [], 0
    for m in _MATH_BLOK.finditer(s):
        natija.append(tuzat(s[oxir:m.start()]))
        natija.append(m.group(0))
        oxir = m.end()
    natija.append(tuzat(s[oxir:]))
    # TARTIB MUHIM. `4$x$^{2}$y$` da ko'rsatkich ikki math guruhi
    # ORASIDA qoladi; o'ralgach `4$x$$^{2}$$y$` bo'ladi.
    #   `_QOSH_INDEKS` uni `$^{2}$` ga yig'adi -- natija KIRISH BILAN
    #   BIR XIL: `^{2}` yana matn rejimida, LaTeX to'xtaydi.
    #   `_YOPIQ_INDEKS` esa uni OLDINGI guruhga qo'shadi:
    #   `4$x^{2}$$y$` -- to'g'ri.
    # Shuning uchun avval yopiq shakl qo'llanadi.
    birlashgan = _qosh_ajratgichni_yig("".join(natija))
    # `$_{0}_{y}$` -- LaTeX da "Double subscript" xatosi. Yonma-yon
    # ikki indeks bitta guruhga birlashtiriladi: `$_{0y}$`.
    return _IKKI_INDEKS.sub(r"_{\1\2}", birlashgan)



# Matn rejimidagi yunon harflari XeLaTeX ning asosiy shriftida yo'q --
# ular XATO BERMASDAN tushib qoladi. Natijada "tezlik (v = v(t))"
# o'rniga "tezlik ( = (t))" bosiladi. Fizika bazasida 136 marta uchraydi.
_YUNON = {
    "\u03b1": "alpha", "\u03b2": "beta", "\u03b3": "gamma",
    "\u03b4": "delta", "\u03b5": "varepsilon", "\u03b6": "zeta",
    "\u03b7": "eta", "\u03b8": "theta", "\u03bb": "lambda",
    "\u03bc": "mu", "\u03bd": "nu", "\u03be": "xi", "\u03c0": "pi",
    "\u03c1": "rho", "\u03c3": "sigma", "\u03c4": "tau",
    "\u03c5": "upsilon", "\u03c6": "varphi", "\u03c7": "chi",
    "\u03c8": "psi", "\u03c9": "omega", "\u03d1": "vartheta",
    "\u03d5": "phi", "\u03f1": "varrho",
    "\u0393": "Gamma", "\u0394": "Delta", "\u0398": "Theta",
    "\u039b": "Lambda", "\u039e": "Xi", "\u03a0": "Pi",
    "\u03a3": "Sigma", "\u03a6": "Phi", "\u03a8": "Psi",
    "\u03a9": "Omega",
}


def yunon_himoya(s):
    """Math rejimidan tashqaridagi yunon harflarini `$...$` ga oladi."""
    if not s:
        return s
    if not any(c in _YUNON for c in s):
        return s

    def tuzat(matn, ichida):
        # Math ichida `$` kerak emas -- buyruqning o'zi qo'yiladi.
        oral = "" if ichida else "$"
        # Math ICHIDA buyruqdan keyin darhol harf kelsa (`θx`), LaTeX
        # ikkalasini bitta nom deb o'qiydi: `\varthetax` -- aniqlanmagan
        # buyruq va hujjat kesilib qoladi. `{}` nomni tugatadi.
        # Tashqarida yopuvchi `$` shu vazifani bajaradi (2026-08-27).
        tugat = "{}" if ichida else ""
        return "".join(
            (oral + chr(92) + _YUNON[c] + tugat + oral) if c in _YUNON else c
            for c in matn)

    natija, oxir = [], 0
    for m in _MATH_BLOK.finditer(s):
        natija.append(tuzat(s[oxir:m.start()], False))
        natija.append(tuzat(m.group(0), True))
        oxir = m.end()
    natija.append(tuzat(s[oxir:], False))
    return _INDEKS_DOLLAR.sub(
        lambda m: "%s{%s}" % (m.group(1), m.group(2).replace("$", "")),
        "".join(natija))


# Bazada indeks yunon harfi bilan yoziladi: `n_alfa`, `E_gamma`.
# Yunon almashtirgichi `_{...}` ni math emas deb bilib ichiga `$` qo'yib
# yuboradi (`n_{$\alpha$}`) -- natijada indeks matn rejimida qoladi va
# LaTeX «Missing $ inserted» beradi. Qavs ichidagi `$` olib tashlansa
# (`n_{\alpha}`) keyingi `_BARE_MATH` butun ifodani math ga o'raydi
# (2026-09-05).
_INDEKS_DOLLAR = re.compile(r"(?<!\\)([_^])\{([^{}]*\$[^{}]*)\}")


# Import qilingan matnda son bilan birlik yopishib qoladi ("16m") yoki
# formuladan keyin darhol so'z boshlanadi ("$3$qanday"). Ikkalasi ham
# bosmada qo'shilib ketadi va o'qishni qiyinlashtiradi.
_SON_BIRLIK = re.compile(r"(\d)(m|s|km|sm|mm|kg|N|J|Vt|Pa|A|K)\b")
_MATH_SOZ = re.compile(r"(\$)([A-Za-z’']{3,})")


def birlik_oraliq(matn):
    """Son bilan birlik va formula bilan so'z orasiga bo'shliq qo'yadi."""
    if not matn:
        return matn
    matn = _SON_BIRLIK.sub(lambda m: m.group(1) + chr(92) + "," + m.group(2),
                           matn)
    return _MATH_SOZ.sub(lambda m: m.group(1) + " " + m.group(2), matn)



# Usul sarlavhalarida indeks va amallar oddiy matn bo'lib qoladi:
# "Tezlik tenglamasi v = v0 + a*t dan ..." -> `v0`, `a*t`. Bu
# `matn_himoya()` DAN KEYIN tuzatiladi, chunki u `_` va `^` ni ekranlaydi.
_SARLAVHA_INDEKS = re.compile(r"\b([vxatSk])([0-3])\b")
_SARLAVHA_KOPAYT = re.compile(r"([A-Za-z0-9])\*([A-Za-z0-9])")
_SARLAVHA_DARAJA = re.compile(r"([A-Za-z])\^\{\}([2-4])")


def sarlavha_matematika(nom):
    """Sarlavhadagi `v0` -> `$v_0$`, `a*t` -> `a$\cdot$t`, `t^2` -> `t$^2$`."""
    if not nom:
        return nom
    d = chr(92)
    nom = _SARLAVHA_DARAJA.sub(
        lambda m: "%s$^{%s}$" % (m.group(1), m.group(2)), nom)
    nom = _SARLAVHA_INDEKS.sub(
        lambda m: "$%s_{%s}$" % (m.group(1), m.group(2)), nom)
    return _SARLAVHA_KOPAYT.sub(
        lambda m: "%s$%scdot$%s" % (m.group(1), d, m.group(2)), nom)



# Import qilingan formulalarda lotin harfi o'rniga KIRILL harfi tushib
# qoladi (`а1=а2=а3` -- kirill "а"). Ko'rinishi bir xil, lekin matematik
# shriftda bunday belgi yo'q va u xatosiz tushib qoladi: variant
# "1 = 2 = 3" bo'lib bosiladi.
_KIRILL_LOTIN = {
    "\u0430": "a", "\u0432": "B", "\u0435": "e", "\u043a": "k",
    "\u043c": "m", "\u043d": "H", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0442": "t", "\u0443": "y", "\u0445": "x",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X",
}


def kirill_tuzat(matn):
    """Formula ichidagi kirill harflarini lotin ko'rinishiga keltiradi.

    Faqat `$...$` ICHIDA almashtiriladi -- o'zbek matni lotin yozuvda,
    unda kirill uchramaydi, lekin ehtiyot uchun matnga tegilmaydi.
    """
    if not matn or not any(c in _KIRILL_LOTIN for c in matn):
        return matn

    def ichini(m):
        return "".join(_KIRILL_LOTIN.get(c, c) for c in m.group(0))

    return _MATH_BLOK.sub(ichini, matn)



# Import qilingan matnda daraja belgisi ustki NOL bilan yoziladi:
# `120^0` -- bosmada `120⁰` bo'lib chiqadi, `120°` emas.
# Manbada ikki xil yoziladi:
#   `$45^{0}$`  -- butunlay math ichida
#   `45$^0$`    -- son tashqarida, ko'rsatkich o'z bo'lagida
# Ikkinchisi ko'proq uchraydi va `(\d+)\^` qoidasiga tushmaydi, chunki
# son bilan `^` orasida `$` turadi (2026-08-28).
# Qavs JUFTLIGI bilan olinadi (`\{?0\}?` emas): manbada `60^{0 }` deb
# yozilgan joyda ixtiyoriy `\}?` bo'shliqqa duch kelib bo'sh qolardi
# va yopuvchi qavs matnda ortib ketardi -- `$60^{\circ} }$`, ya'ni
# LaTeX «Missing } inserted» (2026-09-05).
_GRADUS_NOL = re.compile(
    r"(\d+)\s*(\$?)\s*\^\s*(?:\{\s*0\s*\}|0)(?![0-9])(\$?)")


# Burchak konteksti. Usiz `Hisoblang: $12^{0}$` (12 ning NOL darajasi)
# `12°` ga aylanib, algebra savolining ma'nosi yo'qolardi (2026-08-28).
# Diqqat: trigonometrik nom oxirida `\b` YO'Q -- manbada `sin90` deb
# bo'shliqsiz yoziladi, `sin` dan keyin darhol raqam keladi.
_BURCHAK_IZI = re.compile(
    r"burchak|qiyalik|gorizontga|\bsin|\bcos|\btg|\bctg|\\circ|°", re.I)


def gradus_tuzat(matn):
    """`120^0` -> `120^{\circ}` (burchak belgisi)."""
    if not matn or "^" not in matn:
        return matn
    if not _BURCHAK_IZI.search(matn):
        return matn
    def bitta(m):
        # `10^0`, `100^0` -- haqiqiy daraja, burchak emas.
        if m.group(1).rstrip("0") in ("1", ""):
            return m.group(0)
        gradus = "^{" + chr(92) + "circ}"
        # Ajratkichlar qanday bo'lsa, shundayligicha qaytariladi:
        # `45$^0$` -> `45$^{\circ}$`, `$45^{0}$` -> `$45^{\circ}$`.
        return m.group(1) + m.group(2) + gradus + m.group(3)

    return _GRADUS_NOL.sub(bitta, matn)



# `$34 N$` -- math rejimida oddiy bo'shliq yo'qoladi va `34N` bo'lib
# bosiladi. `\,` (ingichka bo'shliq) esa saqlanadi.
_MATH_BIRLIK = re.compile(r"(\d)\s+([A-Za-z]{1,4})(?![A-Za-z])")


def math_birlik(matn):
    """Faqat `$...$` ichida son bilan birlik orasini ajratadi."""
    if not matn or "$" not in matn:
        return matn

    def ichini(m):
        return _MATH_BIRLIK.sub(
            lambda x: x.group(1) + chr(92) + "," + x.group(2), m.group(0))

    return _MATH_BLOK.sub(ichini, matn)


def boginla(s: str) -> str:
    """Matndagi so'zlarga bo'g'in belgilarini qo'yadi; LaTeX qismlariga tegmaydi."""
    bolaklar = _HIMOYA.split(s)
    for i in range(0, len(bolaklar), 2):        # juft indekslar — oddiy matn
        bolaklar[i] = _SOZ.sub(lambda m: bogin(m.group(0)), bolaklar[i])
    return "".join(bolaklar)


# `\begin{tikzpicture}...\end{tikzpicture}` ichida `--` chizma yo'lining
# sintaksisi (`(0,0) -- (6,3)`), tire emas. `tire()` uni bitta `-` ga
# aylantirsa TikZ butun blokni o'qiy olmay qoladi -- shuning uchun chizma
# bloklari matn tozalashdan chetlab o'tiladi.
_TIKZ = re.compile(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", re.S)


# `\shakl{...}` mazmunni `\resizebox` ga, ya'ni GORIZONTAL QUTIGA
# soladi. `center` esa ro'yxat (trivlist) muhiti -- u qutida
# boshlana olmaydi va LaTeX «Something's wrong--perhaps a missing
# \item» beradi. Xato chizmada emas, `\end{tabular}` da ko'rinadi
# (quti keyinroq teriladi), shuning uchun uni topish qiyin edi.
# `\shakl` allaqachon o'zi markazlaydi -- ichkaridagisi ortiqcha.
_SHAKL_CENTER = re.compile(
    r"(\\shakl\{)\s*\\begin\{center\}(.*?)\\end\{center\}\s*(?=\})", re.S)


def shakl_markazsiz(s: str) -> str:
    """`\\shakl{\\begin{center}...\\end{center}}` -> `\\shakl{...}`."""
    if not s or "\\shakl{" not in s:
        return s
    return _SHAKL_CENTER.sub(lambda m: m.group(1) + m.group(2), s)


def _chizma_oraliqlari(s: str):
    """Chizma bloklarining (boshlanish, tugash) o'rinlari.

    Ikki ko'rinish: `\\begin{tikzpicture}...\\end{tikzpicture}` va
    `\\shakl{...}` makro chaqiruvi (qavslari sanab topiladi).
    """
    oraliq = [(m.start(), m.end()) for m in _TIKZ.finditer(s)]
    i = 0
    while True:
        i = s.find("\\shakl{", i)
        if i < 0:
            break
        j, chuqur = i + len("\\shakl{") - 1, 0
        while j < len(s):
            if s[j] == "{":
                chuqur += 1
            elif s[j] == "}":
                chuqur -= 1
                if chuqur == 0:
                    break
            j += 1
        oraliq.append((i, min(j + 1, len(s))))
        i = j + 1
    oraliq.sort()
    # Ichma-ich tushganlarini birlashtiramiz
    natija = []
    for a, b in oraliq:
        if natija and a <= natija[-1][1]:
            natija[-1] = (natija[-1][0], max(natija[-1][1], b))
        else:
            natija.append((a, b))
    return natija


def chizmasiz(s: str, amal) -> str:
    """`amal` ni faqat chizma bloklaridan tashqaridagi matnga qo'llaydi."""
    natija, oxir = [], 0
    for a, b in _chizma_oraliqlari(s or ""):
        natija.append(amal(s[oxir:a]))
        natija.append(s[a:b])
        oxir = b
    natija.append(amal(s[oxir:]))
    return "".join(natija)


def tana_tozala(s: str) -> str:
    """Savol tanasini varaqqa moslaydi (varaq.py dagi bilan bir xil mantiq)."""
    # Chiqindi raqam faqat SAVOL matnining oxirida bo'ladi; variantlar
    # jadvaliga tegilmasin.
    s = shakl_markazsiz(s or "")
    bosh, ajratkich, qolgan = s.partition("\\par")
    s = savol_chiqindi(bosh.rstrip()) + ajratkich + qolgan
    # `ildiz_tikla` savol tanasiga ham kerak: xom `ildiz(2*g*h1)` yozuvi
    # yechim izohida emas, VARIANTLAR ichida ham uchraydi (2026-08-27).
    s = chizmasiz(boshqaruv_tozala(s), lambda x: math_birlik(tire(math_himoya(
        yunon_himoya(kirill_tuzat(gradus_tuzat(birlik_oraliq(
            daraja_tikla(ildiz_tikla(glif_tuzat(imlo_tuzat(x)))))))))))).strip()
    s = re.sub(r"\s*\\medskip\s*\\begin\{tabular\}",
               "\n\\\\par\\\\medskip\n\\\\noindent\\\\begin{tabular}", s)
    return chizmasiz(keng_formula(s), boginla)


def keng_formula(s: str) -> str:
    """Ustunga sig'may qolgan `multline*`/`gather*` bloklarini siqadi."""
    def bitta(m):
        ich = m.group(1).strip()
        ich = re.sub(r"(\\[a-zA-Z]+)\{\}\s*\\\\\s*\{\}\1", r"\1", ich)
        ich = re.sub(r"\{\}\s*\\\\\s*\{\}", " ", ich)
        ich = re.sub(r"\\\\", " ", ich)
        ich = " ".join(ich.split())
        # `multline*` ichi matematik rejim, lekin `$...$` bilan
        # o'ralmagan --- shuning uchun `math_himoya` u yerdagi `2^4` ni
        # `$2^{4}$` qilib qo'yishi mumkin. Blok `$\displaystyle ...$`
        # ichiga tushganda bu ichma-ich `$` bo'lib LaTeX ni buzadi.
        ich = ich.replace("$", "")
        return ("\\par\\medskip\n\\noindent\\begin{center}\n"
                "\\resizebox{\\ifdim\\width>\\linewidth \\linewidth"
                "\\else\\width\\fi}{!}{$\\displaystyle %s$}\n"
                "\\end{center}\\par" % ich)

    return re.sub(r"\\begin\{(?:multline|gather|align)\*?\}(.*?)"
                  r"\\end\{(?:multline|gather|align)\*?\}", bitta, s, flags=re.S)


def matn_himoya(s: str) -> str:
    """Oddiy matnni LaTeX uchun xavfsiz qiladi."""
    s = (s or "").replace("\\", "").replace("&", r"\&").replace("%", r"\%")
    s = s.replace("#", r"\#").replace("_", r"\_").replace("^", r"\^{}")
    s = s.replace("·", r"$\cdot$").replace("×", r"$\times$")
    s = s.replace("≥", r"$\geq$").replace("≤", r"$\leq$")
    s = s.replace("−", "-").replace("⇒", r"$\Rightarrow$")
    s = s.replace("²", r"$^2$").replace("³", r"$^3$")
    # `~` LaTeX da uzilmas bo'shliq: usul nomidagi `t ~ v₀` (proporsional)
    # PDF da `t  v₀` bo'lib chiqadi. Bu almashtirish backslash olib
    # tashlangandan KEYIN turishi shart.
    s = _TILDA_NISBAT.sub(r" $\\sim$ ", s)
    # Bu belgilar matn shriftida yo'q va XATO BERMASDAN tushib qoladi.
    # Sarlavhada `v₀ ≠ 0` yozuvi `v 0` bo'lib chiqqan edi.
    for belgi, buyruq in _MATN_BELGILAR:
        s = s.replace(belgi, buyruq)
    return yunon_himoya(s)


# (belgi, LaTeX ko'rinishi) -- matn rejimida chiqmaydigan belgilar.
_MATN_BELGILAR = (
    ("≠", r"$\neq$"), ("≈", r"$\approx$"), ("±", r"$\pm$"),
    ("∞", r"$\infty$"), ("√", r"$\sqrt{\ }$"), ("∑", r"$\Sigma$"),
    ("→", r"$\to$"), ("↔", r"$\leftrightarrow$"), ("÷", r"$:$"),
    ("°", r"$^{\circ}$"),
    ("₀", r"$_{0}$"), ("₁", r"$_{1}$"), ("₂", r"$_{2}$"),
    ("₃", r"$_{3}$"), ("₄", r"$_{4}$"), ("ₙ", r"$_{n}$"),
    ("ₓ", r"$_{x}$"),
    ("⁰", r"$^{0}$"), ("¹", r"$^{1}$"), ("⁴", r"$^{4}$"),
)


def slug(s: str) -> str:
    """Papka/fayl nomi uchun qisqa yorliq — so'z o'rtasidan kesilmaydi."""
    s = s.lower().replace("'", "").replace("‘", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if len(s) <= 38:
        return s
    qirq = s[:38]
    if "-" in qirq:
        qirq = qirq[:qirq.rindex("-")]
    return qirq.strip("-")


# ─────────────────────────── LaTeX ───────────────────────────

BOSH = r"""% ═══════════════════════════════════════════════════════════════
%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%  Qayta yasash:  python tools/materials/qollanma.py @@TOPIC@@
%  Qoidalar:      @@QOIDALAR@@
% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
% Matn faqat chap ustunda oqadi; o'ng tomondagi bo'sh chiziq — o'quvchi
% nazariyani tushuntirib, misolni yechib ko'rsatadigan ish joyi.
\usepackage[a4paper,left=5mm,right=@@ONG@@,top=13mm,bottom=18mm,
            footskip=11.5mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
% Elektr sxemalari (`\begin{circuitikz}`) shu paketni talab qiladi.
% U yuklanmagani uchun elektr bo'limlarida hujjat KESILGAN holda
% yasalardi: «Environment circuitikz undefined» va undan keyingi
% o'nlab «Undefined control sequence» (`\ctikzset`, `to[R=...]`).
\usepackage{circuitikz}
\usepackage{fancyhdr}
\usepackage{eso-pic}
\usepackage{refcount}          % \getpagerefnumber — katak oralig'i uchun
\usepackage{changepage}
\usepackage{multicol}          % nazariya ikki ustunda oqadi
\usepackage[framemethod=default]{mdframed}   % nazariya bloki sahifada bo'linadi

\setmainfont{Latin Modern Roman}       % misollar — savol bankasi shrifti
\newfontfamily\naz{Latin Modern Sans}  % nazariya — boshqacha shrift

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}
\definecolor{ogoh}{HTML}{C2410C}

% Chizma papkasi `\input` qidiruv yo'liga qo'shiladi. Shu bilan bir
% infografikani bir necha bo'lim ULASHA oladi: `infografika_3.tex`
% ichida `\input{infografika_2.tex}` yozish yetarli (2 va 3-bo'lim
% bitta qism mavzuni qamraydi, nazariyasi ayni bir xil). Aks holda
% fayl nusxalanardi va tuzatish ikki joyda takrorlanardi.
\makeatletter\def\input@path{{@@TIKZPAPKA@@}}\makeatother

\input{@@TIKZ@@}
@@TIKZFAN@@

\setlength{\parindent}{0pt}
\linespread{1.08}

% Inglizcha avtomatik bo'g'inlash o'zbek so'zlarini noto'g'ri uzadi.
% Uni o'chiramiz; kerakli joyga generator o'zi `\-` qo'yadi.
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em

% O'zbek va rus darsliklaridagi trigonometrik belgilar. LaTeX da
% standart emas (u yerda \tan, \cot), lekin import qilingan
% yechimlarda uchraydi va aniqlanmagan buyruq xatosini beradi.
\providecommand{\tg}{\operatorname{tg}}
\providecommand{\ctg}{\operatorname{ctg}}
\providecommand{\arctg}{\operatorname{arctg}}
\providecommand{\arcctg}{\operatorname{arcctg}}
\providecommand{\sh}{\operatorname{sh}}
\providecommand{\ch}{\operatorname{ch}}
\providecommand{\th}{\operatorname{th}}

% Chekkalar teng (5 mm), ustunlar ham teng: 97 mm + 6 mm oraliq + 97 mm.
\newlength{\ustun}\setlength{\ustun}{97mm}
\newlength{\ustunong}\setlength{\ustunong}{97mm}
\newlength{\tolaken}\setlength{\tolaken}{200mm}

% Misol tugaganini bildiruvchi uzilish: o'ng ustunda bo'sh katak qatori.
%  \uzilish      — bitta qator: bir misol tugadi.
%  \uzilishKatta — ikki qator: butun misol turi tugadi.
\newcommand{\uzilishOrn}[1]{\par\nointerlineskip\noindent
  \makebox[0pt][l]{\hspace{\dimexpr\ustun+6mm}%
    \textcolor{white}{\rule{\ustunong}{#1}}}\par\vspace{1mm}}
\newcommand{\uzilish}{\uzilishOrn{5mm}}
\newcommand{\uzilishKatta}{\uzilishOrn{10mm}}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
% Kolontitul ikkala ustun o'rtasida turadi (matn ustuni emas, sahifa markazi).
\fancyfoot[L]{\makebox[\tolaken]{%
  \color{kul}\footnotesize\naz @@MAVZU@@ \textperiodcentered{} \thepage}}

% ── Katakli ish maydoni ────────────────────────────────────────
%  Katak sahifa foni emas: u har misol yoniga, aynan kerakli balandlikda
%  chiziladi. Shuning uchun bo'sh qolgan joyda katak ko'rinmaydi.
\definecolor{katakch}{HTML}{AFC3E8}

\newcommand{\katakband}[2]{% #1 — kenglik, #2 — balandlik
  \begin{tikzpicture}[baseline=0pt]
    \draw[katakch, line width=0.2pt, opacity=0.55, step=5mm]
      (0,0) grid (#1,-#2);
    \draw[katakch, line width=0.45pt, opacity=0.8, step=25mm]
      (0,0) grid (#1,-#2);
  \end{tikzpicture}}

\newsavebox{\chapquti}
\newsavebox{\ongquti}
\newlength{\chapbal}
\newlength{\ongbal}

% Qo'llanma: katak butun enda chiziladi, savol matni uning ustida oq fonda.
% Shunday qilib savol tagidagi bo'sh joy ham katakli bo'ladi.
\newcommand{\misolQator}[2]{% #1 — savol, #2 — qo'shimcha ish joyi
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti+#2}%
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\chapbal}}%
    \usebox{\chapquti}\end{minipage}%
  \par\vspace{3mm}}

% Yechim fayli: chapda savol (oq fonda), o'ngda katak ustida batafsil yechim.
\newcommand{\juftQator}[2]{% #1 — savol, #2 — yechim
  \sbox{\chapquti}{\begin{minipage}[t]{\ustun}\vspace{0pt}\oqfon{#1}\end{minipage}}%
  \sbox{\ongquti}{\begin{minipage}[t]{\dimexpr\ustunong-3mm}\vspace{0pt}#2\end{minipage}}%
  \setlength{\chapbal}{\dimexpr\ht\chapquti+\dp\chapquti}%
  \setlength{\ongbal}{\dimexpr\ht\ongquti+\dp\ongquti+3mm}%
  \ifdim\ongbal<\chapbal \setlength{\ongbal}{\chapbal}\fi
  \par\vspace{1.5mm}\noindent
  \begin{minipage}[t]{\tolaken}\vspace{0pt}%
    \makebox[0pt][l]{\katakband{\tolaken}{\ongbal}}%
    \usebox{\chapquti}\hspace{6mm}\hspace{1.5mm}\usebox{\ongquti}%
  \end{minipage}\par\vspace{3mm}}

% Sarlavhalar ikkala ustun ustidan o'tadi va katakli fonni yopadi.
% #1 — fon rangi, #2 — mazmun. Bloklar orasida katak ko'rinib qolmasligi
% uchun oldingi va keyingi qator oralig'i so'ndiriladi.
% Sarlavha katakchalarga yopishmasligi uchun ust-ostiga oq yo'lak qo'yiladi.
\newcommand{\oqyolak}[1]{\par\nointerlineskip\noindent
  \makebox[\linewidth][l]{\textcolor{white}{\rule{\tolaken}{#1}}}\par
  \nointerlineskip}
\newcommand{\tolablok}[2]{%
  \oqyolak{2.5mm}%
  \noindent\makebox[\linewidth][l]{%
    \setlength{\fboxsep}{1.6mm}%
    \colorbox{#1}{\parbox{\dimexpr\tolaken-3.2mm}{#2}}}\par\nointerlineskip
  \oqyolak{2.5mm}}

\newcommand{\mavzu}[2]{%
  \tolablok{white}{%
    \centering{\color{kul}\footnotesize\naz #1\par}\vspace{2mm}
    {\color{brand}\bfseries\LARGE #2\par}\vspace{1.5mm}
    {\color{brand}\hrule height 1pt}\vspace{5mm}}}

\newcommand{\qism}[2]{%
  \tolablok{white}{%
    {\color{brand}\bfseries\large #1)~#2\par}\vspace{1.5mm}
    {\color{nazbr}\hrule height .8pt}\vspace{3.5mm}}}

% Misol turi sarlavhasi — o'quvchi qaysi usulni o'rganayotganini biladi.
\newcommand{\usul}[2]{%
  \par\vspace{2.5mm}%
  \tolablok{usulbg}{\naz\small\color{brand}\textbf{#1)~#2}}%
  \vspace{2mm}}

\newcommand{\misol}[1]{\textbf{#1.}\quad}
% Qiyinlik belgisi: 4/5 — bitta yulduz, 5/5 — ikkita.
\newcommand{\yulduz}[1]{{\color{tzurg}\small#1}\;}

% Matn katak ustida turmasin — orqasiga oq fon qo'yiladi.
\newcommand{\oqfon}[1]{{\setlength{\fboxsep}{1.2mm}%
  \colorbox{white}{\parbox{\dimexpr\linewidth-2.4mm}{#1}}}}
\newcommand{\joy}[1]{\par\vspace{#1}}

% Yechim qadamlarga bo'linadi — har qadam alohida qatorda.
\newcommand{\qadam}[1]{\par\vspace{0.7mm}#1}
\newcommand{\yechim}[2]{\par%
  {\small\raggedright\sloppy\emergencystretch=6em
   {\color{brand}\naz\footnotesize\textbf{Yechilishi}}#1\par
   \vspace{1mm}\textbf{Javob:}~#2\par}}

% Misol sahifa o'rtasida bo'linib qolmasin — minipage uzilmaydi.
\newenvironment{misolblok}
  {\par\vspace{1mm}\noindent\begin{minipage}{\linewidth}}
  {\end{minipage}\par\vspace{2mm}}

% Nazariya chap ustunda turadi; uning yonidagi o'ng ustun — katakli maydon.
% Nazariya bir betga sig'masa mdframed uni bo'lib yuboradi — katak esa
% nazariya egallagan HAR BIR betda bo'lishi kerak. Shuning uchun fon doimiy
% qo'shiladi, lekin faqat [qoidaBosh..qoidaOxir] bet oralig'ida chiziladi.
% Oraliq `\label` orqali aniqlanadi, shu bois ikkinchi yurishda to'g'ri chiqadi
% (`yig()` xelatex'ni ikki marta ishlatadi).
% Nazariya endi butun enni egallaydi, shuning uchun o'ng yarmida
% chiziladigan katak YO'Q. Buyruq saqlanadi (oraliq mantig'i unga
% murojaat qiladi), lekin hech narsa chizmaydi.
\newcommand{\katakOngChiz}{}

% Bir qism mavzu nazariyasi egallagan bet oralig'i.
\newcommand{\katakOraliq}[2]{%
  \ifnum\getpagerefnumber{#1}=0\else
    \ifnum\value{page}<\getpagerefnumber{#1}\else
      \ifnum\value{page}>\getpagerefnumber{#2}\else
        \katakOngChiz
      \fi
    \fi
  \fi}

\AddToShipoutPictureBG{\AtPageLowerLeft{@@KATAKORALIQ@@}}

% ─── Suv belgisi ───────────────────────────────────────────────
% Savol rasmlaridagi (tools/qbank/render.py) bilan bir xil uslub:
% markazda och kulrang qiya yozuv, pastki o'ng burchakda kichik
% yozuv. Fonda chiziladi, shuning uchun matn ustidan o'qiladi.
\definecolor{suvoch}{gray}{0.90}
\definecolor{suvkul}{gray}{0.62}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){%
    \rotatebox{30}{\color{suvoch}%
      \fontsize{60}{60}\selectfont @@SUVBELGI@@}}}}
\AddToShipoutPictureFG{%
  \AtPageLowerLeft{\raisebox{5mm}{%
    \makebox[\paperwidth][r]{%
      \color{suvkul}\scriptsize @@SUVBELGI@@\hspace{6mm}}}}}

\newcommand{\katakOng}[1]{\label{qoidaBosh#1}}
\newcommand{\katakOngTugat}[1]{\label{qoidaOxir#1}}

% Nazariyadan keyin chap ustunda ham katakli maydon qoldiriladi.
\newcommand{\nazariyaJoy}[1]{%
  \par\noindent\katakband{\ustun}{#1}\par\vspace{3mm}}

% Bazada ham, kitoblarda ham topilmagan tur — ko'rinib tursin.
\newcommand{\toldirilmagan}{%
  \par\vspace{1mm}\noindent
  \fcolorbox{ogoh}{white}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{%
    \naz\footnotesize\color{ogoh}\textbf{Misol topilmadi} -
    \texttt{gap\_misol\_turlari.xlsx} bo'yicha to'ldirilishi kerak.}}%
  \par\vspace{3mm}}

% Nazariya qutisi: bir betga sig'masa, betni to'ldirib keyingisida davom etadi.
\newmdenv[
  backgroundcolor=nazbg, linecolor=nazbr, linewidth=0.8pt,
  innertopmargin=2.4mm, innerbottommargin=2.4mm,
  innerleftmargin=2.6mm, innerrightmargin=2.6mm,
  skipabove=0mm, skipbelow=4mm,
  splittopskip=3mm, splitbottomskip=2mm,
]{nazquti}

% Nazariya BUTUN enda (200 mm), ikki ustunga bo'linib oqadi.
%
% Avval 89 mm lik chap ustunda turardi, o'ng yarmida esa bo'sh katak
% chizilardi. Nazariya betida katakning keragi yo'q -- o'quvchi u
% yerda hisob ishlamaydi, o'qiydi -- natijada beti yarim bo'sh, matni
% mayda va zich chiqardi (2026-09-05).
%
% `multicols` SINAB KO'RILDI va ISHLAMADI: mdframed qutisi ustunlar
% orasida bo'linmaydi -- butun blok ikkinchi ustunga tushib, chap
% ustun bo'sh qoldi, matn esa pastki chetdan oshib ketdi. Shuning
% uchun bitta keng ustun.
\newcommand{\nazariya}[2]{%
  \begin{nazquti}\naz\small\sloppy\emergencystretch=2em
    {\color{brand}\bfseries #1}\par\vspace{2mm}
    #2
  \end{nazquti}}

\newenvironment{qoida}
  {\begin{itemize}[leftmargin=3.8mm,itemsep=1.8mm,topsep=0pt,
                   label=\textcolor{brand}{\textbullet}]}
  {\end{itemize}}

% Nazariya ichidagi shakl — matn bilan yonma-yon yoki alohida qator.
% Chizma ustundan keng bo'lsa avtomatik kichraytiriladi. Ommaviy
% importdagi ba'zi chizmalar (yonma-yon 4 ta grafik) ustundan 83pt
% kengroq bo'lib, o'ng chetidan kesilib qolar edi.
\newcommand{\shakl}[1]{\par\vspace{1.5mm}\begin{center}%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}%
\end{center}\vspace{0.5mm}}

\newcommand{\qoidalar}[3]{%
  \expandafter\gdef\csname qoidaS@#1\endcsname{#2}%
  \expandafter\gdef\csname qoida@#1\endcsname{#3}}
\newcommand{\qoidaBlok}[1]{%
  \nazariya{\csname qoidaS@#1\endcsname}{\csname qoida@#1\endcsname}}

\input{@@QOIDALAR@@}
@@INFOGRAFIKA@@

\begin{document}
@@INFOCHIZ@@
\mavzu{@@BOLIM@@}{@@MAVZU@@}
"""


def _math_ochiq(matn: str) -> bool:
    """Matnda ochiq qolgan matematika ajratgichi bormi.

    `$` soni toq bo'lsa yoki `\\[` / `\\(` yopilmagan bo'lsa — ochiq.
    Qochirilgan `\\$` (pul belgisi) hisobga olinmaydi.
    """
    t = matn.replace(r"\$", "")
    if t.count("$") % 2:
        return True
    if t.count(r"\[") != t.count(r"\]"):
        return True
    if t.count(r"\(") != t.count(r"\)"):
        return True
    return False


def _muvozanatli_bolaklar(bolaklar: list[str]) -> list[str]:
    """Matematikani ochiq qoldirgan bo'lakni keyingisiga qo'shadi.

    Bo'luvchi regex nuqtadan keyin uzadi va `\[ ... =1. \]` ni ikkiga
    bo'lib yuborardi — `\]` alohida qadamga tushib, LaTeX xatosi
    berardi (2026-08-19).
    """
    natija: list[str] = []
    bufer = ""
    for b in bolaklar:
        bufer = (bufer + " " + b).strip() if bufer else b
        if _math_ochiq(bufer):
            continue              # matematika hali yopilmagan — davom et
        natija.append(bufer)
        bufer = ""
    if bufer:                     # oxirigacha yopilmasa ham yo'qotmaymiz
        natija.append(bufer)
    return natija


def qadamlarga(izoh: str) -> str:
    """Yechim matnini qadamlarga ajratadi — har fikr alohida qatorda.

    Nuqta formula ichida ham uchraydi ($3.5$ kabi), shuning uchun faqat
    bo'sh joy va katta harf (yoki formula boshi) oldidan keladigan nuqta
    qadam chegarasi deb olinadi.
    """
    # Import qilingan izohlarda formulalar `$...$` siz keladi -- matn
    # rejimidagi `_`/`^` LaTeX ni to'xtatadi, shuning uchun avval
    # matematik yozuv himoyalanadi.
    # `gradus_tuzat` yechimga ham kerak: savol matnida `45°` to'g'ri
    # chiqib, yechimda `sin90⁰` (ustki NOL) bo'lib qolardi (2026-08-28).
    izoh = " ".join(minus_tikla(math_himoya(yunon_himoya(kirill_tuzat(
        gradus_tuzat(daraja_tikla(
            belgi_himoya(izoh_tozala(tire(imlo_tuzat(izoh)))))))))).split())
    # Bazadagi izohlar oxirida ko'pincha "Javob: ..." bo'ladi — u alohida
    # qatorda bosilgani uchun bu yerdan olib tashlanadi.
    izoh = re.sub(r"\s*Javob\s*:?\s*[^.]*\.?\s*$", "", izoh).strip()
    # Matn O'RTASIDA turgan yalang'och "Javob: A." ham olib tashlanadi:
    # javob varianti qo'llanmada alohida qatorda bosiladi, shuning uchun
    # yechim ichida ikkinchi marta takrorlanib qolardi. Faqat HARFLI
    # ko'rinish o'chiriladi -- "Javob: 40 m/s." mazmunli xulosa
    # bo'lgani uchun saqlanadi (2026-08-27).
    izoh = re.sub(r"\s*Javob\s*:\s*\.?\s*[A-D]\s*\.", "", izoh).strip()
    if not izoh:
        return "\\qadam{-}"
    bolaklar = re.split(r"(?<=[.:])\s+(?=[A-ZO'ÀÁÇĞİŞÜЁА-Я\\$])", izoh)
    bolaklar = [b.strip() for b in bolaklar if b.strip()]
    bolaklar = _muvozanatli_bolaklar(bolaklar)
    return "".join("\qadam{%s}" % displey_qisqart(chizmasiz(b, boginla))
                   for b in bolaklar)


def batafsil(topic_id: int) -> dict[str, list[str]]:
    """Qo'lda yozilgan batafsil yechimlar: {savol_id: [qadam, qadam, ...]}.

    Bazadagi izoh qisqa bo'lgani uchun tushuntirish shu fayldan olinadi.
    """
    yol = ILDIZ / "materials" / "yechimlar" / f"topic-{topic_id}.json"
    if not yol.exists():
        return {}
    return json.loads(yol.read_text(encoding="utf-8")).get("yechimlar", {})


def qadamlar_matni(qadamlar: list[str]) -> str:
    """Yozilgan yechim qadamlarini `\\qadam{}` larga aylantiradi.

    Oxirgi qadam faqat javobni takrorlasa ("Javob: 18 m.") u tushiriladi
    — javob varaqning o'zida alohida qatorda bosiladi va ikki marta
    chiqib qolardi. "Javob oqim tezligiga bog'liq emas" kabi mazmunli
    gaplar (ikki nuqtasiz) saqlanadi.
    """
    qadamlar = list(qadamlar)
    if qadamlar and re.match(r"^\s*Javob\s*:", str(qadamlar[-1])):
        qadamlar = qadamlar[:-1] or qadamlar
    return "".join(
        "\\qadam{%s}" % displey_qisqart(chizmasiz(
            q, lambda x: boginla(minus_tikla(tire(math_himoya(yunon_himoya(
                glif_tuzat(imlo_tuzat(x)))))))))
        for q in qadamlar)


def yechim_matni(r: dict, uzun: dict[str, list[str]]) -> str:
    """Batafsil yechim bo'lsa o'sha, bo'lmasa bazadagi qisqa izoh.

    Uch manba, ustuvorlik tartibida: qo'shimcha misolning o'z qadamlari →
    `materials/yechimlar/topic-N.json` dagi qadamlar → bazadagi izoh.
    """
    if r.get("qadamlar"):
        return qadamlar_matni(r["qadamlar"])
    kalit = str(r.get("id", ""))
    if kalit in uzun:
        return qadamlar_matni(uzun[kalit])
    return qadamlarga((r.get("answer_explanation") or "").strip())


def qadamlar_royxati(r: dict, uzun: dict) -> list[str]:
    """Misolning yechim qadamlari (bo'sh joy hisoblash uchun).

    Bazadagi izoh BITTA satr emas: Innova ko'chirmasida har qadam
    alohida qatorda turadi ("Berilgan: ... / Topish: ... / Formula: ...
    / Javob: ..."). Uni yaxlit bitta qadam deb sanash bo'sh joyni kam
    baholaydi -- 35 misoldan 29 tasi eng kichik 34 mm olib qolar edi va
    o'quvchiga yechish uchun joy yetmasdi (2026-09-04). Shuning uchun
    izoh `yechim_matni` bilan BIR XIL qoida bo'yicha qadamlarga
    ajratiladi: avval qator bo'yicha, qator bitta bo'lsa gap bo'yicha.
    """
    if r.get("qadamlar"):
        return list(r["qadamlar"])
    kalit = str(r.get("id", ""))
    if kalit in uzun:
        return list(uzun[kalit])
    izoh = (r.get("answer_explanation") or "").strip()
    if not izoh:
        return []
    qatorlar = [x.strip() for x in izoh.splitlines() if x.strip()]
    if len(qatorlar) > 1:
        return qatorlar
    gaplar = [x.strip() for x in
              re.split(r"(?<=[.:])\s+(?=[A-ZO'ÀÁÇĞİŞÜЁА-Я\\$])", izoh)
              if x.strip()]
    return gaplar or [izoh]


def misol_ortidan(r: dict, bosqich: int, yechimli: bool,
                  uzun: dict | None = None) -> str:
    if not yechimli:
        return "\\joy{%dmm}" % joy_mm(qadamlar_royxati(r, uzun or {}))
    return "\\yechim{%s}{%s}" % (yechim_matni(r, uzun or {}),
                                 r.get("answer_key") or "-")


def fan_papkasi(db, topic_id: int) -> str:
    """Mavzu qaysi fanga tegishli bo'lsa — o'sha fanning chiqish papkasi nomi."""
    r = db.execute("SELECT s.code FROM topics t JOIN subjects s ON s.id=t.subject_id "
                   "WHERE t.id=?", (topic_id,)).fetchone()
    kod = r["code"] if r else "math"
    return FANLAR.get(kod, kod)


def tartib_raqami(db, topic_id: int) -> int:
    """Mavzuning **o'z fani ichidagi** tartib raqami (papka prefiksi uchun).

    Faqat usul turlari bor mavzular sanaladi — bo'sh mavzular tartibni surmaydi.
    """
    t = db.execute('SELECT subject_id, "order" FROM topics WHERE id=?',
                   (topic_id,)).fetchone()
    return db.execute(
        'SELECT COUNT(*) FROM topics WHERE "order" < ? AND subject_id = ? '
        "AND id IN (SELECT DISTINCT topic_id FROM method_types)",
        (t["order"], t["subject_id"])).fetchone()[0] + 1


def _infografika(topic_id: int) -> Path | None:
    """Innova mavzusi uchun nazariya infografikasi fayli (bo'lsa).

    `materials/tikz/infografika_<bo'lim>.tex` -- ichida
    `
azariyainfografika` makrosi bo'lishi kerak.
    """
    if not INNOVA_SARLAVHA:
        return None
    raqam = INNOVA_SARLAVHA.split("|", 1)[0]
    y = TIKZ.parent / f"infografika_{int(raqam)}.tex"
    return y if y.exists() else None


def chiqish_papkasi(db, topic_id: int, qism=None) -> tuple[Path, str]:
    """Natija papkasi va fayl nomi asosi.

    Qism berilsa qo'llanma qism mavzu darajasida chiqadi:
        oquv_materiallari/<fan>/<NN>-mavzu_<slug>/<NN>-qism_<slug>/
    Berilmasa — avvalgidek mavzu darajasida.
    """
    t = db.execute("SELECT name_uz_lat FROM topics WHERE id=?", (topic_id,)).fetchone()
    tartib = tartib_raqami(db, topic_id)
    if INNOVA_SARLAVHA:
        # Innova bo'limi MAVZU: o'z raqami va o'z papkasi bilan chiqadi,
        # Excel mavzusi ichiga qism bo'lib kirmaydi.
        raqam, nom = INNOVA_SARLAVHA.split("|", 1)
        papka = (CHIQISH / fan_papkasi(db, topic_id) / "innova" /
                 f"{int(raqam):02d}-mavzu_{slug(nom)}")
        return papka, f"{int(raqam):02d}-mavzu|{slug(nom)}"
    papka = (CHIQISH / fan_papkasi(db, topic_id) /
             f"{tartib:02d}-mavzu_{slug(t['name_uz_lat'])}")
    if qism is None:
        return papka, f"{tartib:02d}-mavzu|{slug(t['name_uz_lat'])}"
    qisqa = slug(qism["name"])
    return (papka / f"{qism['order']:02d}-qism_{qisqa}",
            f"{qism['order']:02d}-qism|{qisqa}")


def qoidalar_manbai(topic_id: int, qism_order: int | None = None) -> Path | None:
    """Qo'lda yozilgan nazariya fayli: avval qism mavzu, keyin butun mavzu."""
    nomzodlar = []
    if qism_order is not None:
        nomzodlar.append(QOIDALAR / f"topic-{topic_id}-qism-{qism_order}.tex")
    nomzodlar.append(QOIDALAR / f"topic-{topic_id}.tex")
    for y in nomzodlar:
        if y.exists():
            return y
    return None


def qur(topic_id: int, nechta: int, yechimli: bool, papka: Path,
        asos: str, qism_id: int | None = None) -> tuple[Path, list]:
    db = ulan()
    t = db.execute("SELECT id, name_uz_lat, section_no, section, \"order\" "
                   "FROM topics WHERE id=?", (topic_id,)).fetchone()
    if not t:
        sys.exit(f"topic {topic_id} topilmadi")

    qism = None
    if qism_id is not None:
        qism = db.execute('SELECT id, "order", name FROM subtopics WHERE id=?',
                          (qism_id,)).fetchone()
        if not qism:
            sys.exit(f"qism mavzu {qism_id} topilmadi")

    papka.mkdir(parents=True, exist_ok=True)
    qfayl = papka / "qoidalar.tex"
    if INNOVA_QISMLAR and not qfayl.exists():
        # Innova bo'limi bir NECHTA Excel qism-mavzusini qamraydi, har
        # birining nazariyasi alohida faylda yozilgan. Ularni
        # birlashtiramiz -- aks holda `topic-268.tex` topilmay, bo'sh
        # andoza yasaladi va hujjatda «TO'LDIRILSIN» chiqadi.
        tartiblar = [r[0] for r in db.execute(
            'SELECT "order" FROM subtopics WHERE id IN (%s) ORDER BY "order"'
            % ",".join("?" * len(INNOVA_QISMLAR)),
            tuple(INNOVA_QISMLAR))]
        bolaklar, yoq = [], []
        for o in tartiblar:
            y = QOIDALAR / f"topic-{topic_id}-qism-{o}.tex"
            if y.exists():
                bolaklar.append(y.read_text(encoding="utf-8"))
            else:
                yoq.append(o)
        if bolaklar:
            qfayl.write_text("\n".join(bolaklar), encoding="utf-8")
            print(f"  nazariya {len(bolaklar)} qism-mavzudan yig'ildi"
                  + (f", topilmadi: {yoq}" if yoq else ""))
    if not qfayl.exists():
        eski = qoidalar_manbai(topic_id, qism["order"] if qism else None)
        if eski:
            shutil.copyfile(eski, qfayl)
        else:
            qfayl.write_text(
                bosh_qoidalar(db, topic_id, qism["order"] if qism else None),
                encoding="utf-8")
            print(f"  OGOH: qoidalar.tex bo'sh andoza bilan yaratildi — to'ldiring")

    # Nazariya matni ham bo'g'inlanadi: qo'lda yozilgan `qoidalar.tex` ga
    # tegilmaydi, yonida avtomatik `qoidalar-tayyor.tex` yasaladi.
    tayyor = papka / "qoidalar-tayyor.tex"
    tayyor.write_text(
        "% AVTOMATIK: qoidalar.tex dan bo'g'in belgilari bilan yasalgan.\n"
        + chizmasiz(qfayl.read_text(encoding="utf-8"),
                    lambda x: boginla(tire(x))), encoding="utf-8")

    if INNOVA_QISMLAR:
        # Innova bo'limi MAVZU sifatida chiqadi. Bir Innova bo'limi
        # Excel'ning bir NECHTA qism-mavzusini qamraydi (29-bo'lim --
        # ishqalanish, qiya tekislik, bloklar, aylanma dinamika), shuning
        # uchun usullar hammasidan yig'iladi va hujjatda kitobdagi
        # tartibda bitta mavzu bo'lib turadi.
        belgi = ",".join("?" * len(INNOVA_QISMLAR))
        qismlar = db.execute(
            f'SELECT id, "order", name FROM subtopics WHERE id IN ({belgi}) '
            'ORDER BY "order"', tuple(INNOVA_QISMLAR)).fetchall()
        yoq = set(INNOVA_QISMLAR) - {q["id"] for q in qismlar}
        if yoq:
            sys.exit(f"qism mavzu topilmadi: {sorted(yoq)}")
    elif qism is not None:
        qismlar = [qism]
    else:
        qismlar = db.execute('SELECT id, "order", name FROM subtopics '
                             'WHERE topic_id=? ORDER BY "order"', (topic_id,)).fetchall()

    bosh = BOSH
    for kalit, qiymat in {
        "@@TOPIC@@": str(topic_id),
        # Har qism mavzu nazariyasi uchun bitta bet oralig'i
        "@@KATAKORALIQ@@": "".join(
            "\\katakOraliq{qoidaBosh%d}{qoidaOxir%d}" % (q["order"], q["order"])
            for q in qismlar),
        "@@QOIDALAR@@": tayyor.as_posix(),
        "@@TIKZ@@": TIKZ.as_posix(),
        "@@TIKZPAPKA@@": TIKZ.parent.as_posix() + "/",
        # Innova mavzusining nazariya INFOGRAFIKASI. Fayl bo'lsa
        # preambulaga qo'shiladi va hujjat boshida chiziladi; bo'lmasa
        # ikkala o'rin ham bo'sh qoladi -- hujjat baribir teriladi.
        "@@INFOGRAFIKA@@": (
            "\\input{%s}" % _infografika(topic_id).as_posix()
            if _infografika(topic_id) else ""),
        # Infografika `\mavzu` sarlavhasidan OLDIN turadi va o'z beti
        # bilan tugaydi. Sarlavhadan keyin qo'yilsa uning birinchi beti
        # (254 mm) sarlavha ostiga sig'may keyingi varaqqa o'tib ketardi
        # va hujjat BO'SH bet bilan boshlanardi. Infografikaning o'z
        # sarlavhasi bor, shuning uchun `\mavzu` unga kerak emas.
        "@@INFOCHIZ@@": ("\\nazariyainfografika\n\\newpage"
                         if _infografika(topic_id) else ""),
        # Fanga xos shakllar (fizika grafiklari kabi) — fayl bo'lsa qo'shiladi
        "@@TIKZFAN@@": (
            "\\input{%s}" % (TIKZ.parent / f"{fan_papkasi(db, topic_id)}.tex").as_posix()
            if (TIKZ.parent / f"{fan_papkasi(db, topic_id)}.tex").exists() else ""),
        "@@BOLIM@@": matn_himoya(t["section"] or f"{t['section_no']}-bo'lim"),
        # Innova rejimida hujjat SARLAVHASI Innova bo'limining nomi
        # bo'ladi -- u mavzu o'rnida turadi. Excel mavzusi ("2.
        # Dinamika") sarlavhada qolsa o'quvchi hujjatni noto'g'ri
        # mavzuga tegishli deb o'ylaydi.
        "@@MAVZU@@": matn_himoya(
            INNOVA_SARLAVHA.split("|", 1)[0] + ". "
            + INNOVA_SARLAVHA.split("|", 1)[1]
            if INNOVA_SARLAVHA else t["name_uz_lat"]),
        "@@TUR@@": "Yechim" if yechimli else "Qo'llanma",
        # Katak endi kontentning bir qismi — matn maydoni ikkala ustunni oladi.
        "@@ONG@@": "5mm",
        "@@SUVBELGI@@": SUVBELGI,
    }.items():
        bosh = bosh.replace(kalit, qiymat)

    tana = [bosh]
    qosh = qoshimcha_misollari(topic_id)
    uzun = batafsil(topic_id)
    hisobot = []
    raqam = 0

    ishlatilgan = set()
    tiplar = set()
    for i, q in enumerate(qismlar):
        if i:
            tana.append("\n\\newpage\n")
        tana.append("\\qism{%d}{%s}\n\n"
                    % (q["order"], matn_himoya(grafik_nomi(qavssiz(q["name"])))))
        # Nazariya yonidagi o'ng ustunga katak — u bir necha betga cho'zilsa
        # ham hammasida bo'lishi uchun boshi va oxiri belgilanadi.
        # Nazariyadan keyin alohida band qo'yilmaydi: u sahifa oxiriga
        # to'g'ri kelsa keyingi betga yolg'iz o'tib qolardi.
        # Infografika bo'lsa MATNLI nazariya bloki chiqmaydi: nazariya
        # bir marta, rasm ko'rinishida beriladi. Ikkalasi birga qolsa
        # bir xil formulalar ikki marta takrorlanadi.
        if not _infografika(topic_id):
            tana.append(
                "\\katakOng{%d}\n\\qoidaBlok{%d}\n\\katakOngTugat{%d}\n\n"
                % (q["order"], q["order"], q["order"]))

        usullar = db.execute('SELECT id, "order", name, difficulty FROM method_types '
                             'WHERE subtopic_id=? ORDER BY "order"', (q["id"],)).fetchall()

        if KITOB_TARTIBI:
            # Kitob ko'chirmasi: misollar kitobdagi tartibda ketadi,
            # lekin MISOL TURI almashganda sarlavha qo'yiladi --- shunda
            # o'quvchi har bir misol qaysi turga tegishli ekanini ko'radi.
            barcha = []
            for u in usullar:
                for r in bank_misollari(db, u["id"]):
                    r = dict(r)
                    r["_usul_nomi"] = u["name"]
                    r["_usul_id"] = u["id"]
                    barcha.append(r)
            # Bir nechta bob bitta qism mavzuni baham ko'rsa (10 va
            # 11-bob), avval bir bob to'liq, keyin ikkinchisi ketsin --
            # aks holda ikkala bobning 1-masalalari aralashib qoladi.
            barcha.sort(key=lambda r: (str(r.get("source_pdf") or ""),
                                       _kitob_raqam(r), r["id"]))
            n_usul, oxirgi_usul = 0, None
            for r in barcha:
                raqam += 1
                bosh_s = ""
                if r["_usul_id"] != oxirgi_usul:
                    oxirgi_usul = r["_usul_id"]
                    n_usul += 1
                    bosh_s = "\\usul{%d}{%s}\n" % (
                        n_usul,
                        sarlavha_matematika(
                            matn_himoya(grafik_nomi(
                                formulasiz(r["_usul_nomi"])))))
                yulduz = {4: "\\yulduz{$\\star$}",
                          5: "\\yulduz{$\\star\\star$}"}.get(ball(r), "")
                savol = "\\misol{%d} %s%s" % (
                    raqam, yulduz, tana_tozala(r["latex_body"]))
                if yechimli:
                    tana.append("\\begin{misolblok}\n%s\\juftQator{%s}{%s}\n"
                                "\\end{misolblok}\n\n"
                                % (bosh_s, savol,
                                   misol_ortidan(r, ball(r), True, uzun)))
                else:
                    tana.append("\\begin{misolblok}\n%s\\misolQator{%s}{%s}\n"
                                "\\end{misolblok}\n\n"
                                % (bosh_s, savol, "%dmm" %
                                   joy_mm(qadamlar_royxati(r, uzun))))
                hisobot.append({
                    "qism": q["order"], "qism_nomi": q["name"],
                    "usul_id": r["_usul_id"], "usul": r["_usul_nomi"],
                    "olingan": [r], "kerak": 0,
                })
            continue
        # soddadan murakkabga: avval turning qiyinligi, keyin tabiiy tartibi
        usullar = sorted(usullar, key=lambda m: (usul_bali(m), m["order"]))

        # Sarlavha raqami — chiqish tartibi bo'yicha (bazadagi "order" emas):
        # turlar qiyinlik bo'yicha qayta tartiblangani uchun.
        n_usul = 0
        for u in usullar:
            nomzod = bank_misollari(db, u["id"])
            if not BETLAR:
                # Bob ko'chirmasiga muallif misollari qo'shilmaydi.
                nomzod = nomzod + qosh.get(u["id"], [])
            # Boshqa usulda allaqachon chiqqan savol takrorlanmasin.
            yangi = [x for x in nomzod
                     if not _takrormi(_savol_izi(x), ishlatilgan)]
            if TIPDAN_BITTA:
                # Matni bir xil, sonlari boshqa misollardan bittasi.
                korilgan, tanlangan, chetlangan = set(tiplar), [], []
                for x in yangi:
                    iz = _tip_izi(x)
                    if iz in korilgan:
                        chetlangan.append(x)
                        continue
                    korilgan.add(iz)
                    tanlangan.append(x)
                # Dedup turni ENG_KAM dan pastga tushirmasin: usulda
                # bor-yo'g'i ikkita misol bo'lib, ikkalasi bir tipda
                # bo'lsa, ikkinchisi qaytariladi.
                yetishmovchi = ENG_KAM - len(tanlangan)
                if yetishmovchi > 0:
                    tanlangan += chetlangan[:yetishmovchi]
                yangi = tanlangan
            # Afzal manbadan yetarli chiqsa -- faqat o'sha ishlatiladi;
            # yetmasa zaxira (boshqa manba) misollari qo'shiladi.
            asosiy = [x for x in yangi if not x.get("_zaxira")]
            chek = ENG_KAM if HAMMASI else nechta
            tanlov = asosiy if len(asosiy) >= chek else yangi
            olingan = tanla(tanlov or nomzod, nechta)
            if (BETLAR or BOSHNI_YASHIR) and not olingan:
                # Bobda bu tur uchramaydi -- sarlavha ham, raqam ham
                # berilmaydi, aks holda raqamlashda uzilish paydo bo'ladi
                # («1)» dan keyin darrov «3)» chiqadi).
                hisobot.append({
                    "qism": q["order"], "qism_nomi": q["name"],
                    "usul_id": u["id"], "usul": u["name"],
                    "olingan": [], "kerak": 0,
                })
                continue
            for x in olingan:
                ishlatilgan.add(_savol_izi(x))
                tiplar.add(_tip_izi(x))
            n_usul += 1
            sarlavha = "\\usul{%d}{%s}\n" % (
                n_usul,
                sarlavha_matematika(
                    matn_himoya(grafik_nomi(formulasiz(u["name"])))))

            for n_misol, r in enumerate(olingan):
                raqam += 1
                # Sarlavha birinchi misol bilan bitta blokda — sahifa oxirida
                # yolg'iz qolib ketmasin.
                bosh_s = sarlavha if n_misol == 0 else ""
                # Turning oxirgi misolidan keyin uzilish kengroq — tur
                # tugagani ko'rinib tursin.
                uz = ("\\uzilishKatta" if n_misol == len(olingan) - 1
                      else "\\uzilish")
                # Qiyin (4/5) — bitta yulduz, o'ta qiyin (5/5) — ikkita.
                yulduz = {4: "\\yulduz{$\\star$}",
                          5: "\\yulduz{$\\star\\star$}"}.get(ball(r), "")
                savol = "\\misol{%d} %s%s" % (raqam, yulduz,
                                              tana_tozala(r["latex_body"]))
                if yechimli:
                    # Chapda savol, o'ngda (katakli maydonda) batafsil yechim.
                    tana.append("\\begin{misolblok}\n%s\\juftQator{%s}{%s}\n"
                                "\\end{misolblok}\n\n"
                                % (bosh_s, savol,
                                   misol_ortidan(r, ball(r), True, uzun)))
                else:
                    tana.append("\\begin{misolblok}\n%s\\misolQator{%s}{%s}\n"
                                "\\end{misolblok}\n\n"
                                % (bosh_s, savol,
                                   "%dmm" % joy_mm(qadamlar_royxati(r, uzun))))
            if not olingan:
                # BO'SH TURNING SARLAVHASI HAM CHIQMAYDI. Ilgari
                # sarlavha qo'yilib, ostiga «Misol topilmadi» yozilardi:
                # o'quvchi uchun bu ma'nosiz -- u kitobda yo'q narsani
                # kutib qoladi. Bo'shliqlar `manbalar.md` va
                # `INNOVA-QAMROV.md` da qayd etiladi, hujjatda emas.
                if BOSHNI_YASHIR:
                    continue
                tana.append(sarlavha)
            # `--hammasi` da `nechta` juda katta bo'ladi -- bo'sh o'rin
            # plasholderi shu songa qarab yozilsa hujjat portlab ketadi.
            # `--betlar` -- bob ko'chirmasi: bobda nechta misol
            # bo'lsa shuncha chiqadi, bo'sh o'rin qo'yilmaydi.
            kerak_soni = 0 if (BETLAR or BOSHNI_YASHIR) else (
                ENG_KAM if HAMMASI else nechta)
            for _ in range(max(0, kerak_soni - len(olingan))):
                tana.append("\\toldirilmagan\n")

            hisobot.append({
                "qism": q["order"], "qism_nomi": q["name"],
                "usul_id": u["id"], "usul": u["name"],
                "olingan": olingan, "kerak": kerak_soni,
            })

    tana.append("\\end{document}\n")
    # NN-mavzu_nomi.tex  /  NN-mavzu_yechim_nomi.tex
    nom, qism_nom = asos.split("|", 1)
    tex = papka / ("%s_yechim_%s.tex" % (nom, qism_nom) if yechimli
                   else "%s_%s.tex" % (nom, qism_nom))
    tex.write_text("".join(tana), encoding="utf-8")
    return tex, hisobot


def bosh_qoidalar(db, topic_id: int, qism_order: int | None = None) -> str:
    """Qoidalar fayli bo'lmasa — to'ldirish uchun andoza.

    `qism_order` berilsa andozaga faqat o'sha qism mavzu sarlavhasi tushadi.
    """
    satrlar = [
        "% ⚠️ ANDOZA — nazariyani maktab darsligidan (asos) va Usmonov",
        "%    qo'llanmasidan (to'ldiruvchi) ko'chiring. Ta'rif va teoremalar",
        "%    aslicha qoladi, tushuntiruvchi gaplar qisqartiriladi.",
        "%    Har qoida shakl bilan izohlansin — \\shakl{...} va",
        "%    materials/tikz/asosiy.tex dagi makroslardan foydalaning.",
        "",
    ]
    shart, arg = "", [topic_id]
    if qism_order is not None:
        shart, arg = 'AND "order"=?', [topic_id, qism_order]
    for q in db.execute('SELECT "order", name FROM subtopics WHERE topic_id=? '
                        f'{shart} ORDER BY "order"', arg):
        satrlar += ['\\qoidalar{%d}{%s}{%%' % (q["order"], matn_himoya(q["name"])[:70]),
                    "\\begin{qoida}", "\\item TO'LDIRILSIN", "\\end{qoida}}", ""]
    return "\n".join(satrlar)


def manbalar_yoz(papka: Path, hisobot: list, topic_nomi: str) -> None:
    """Har misol qayerdan olingani — audit izi."""
    # Sarlavhalar hujjatdagi bilan bir xil ko'rinishda bo'lsin: qavs ichidagi
    # texnik izohsiz, `v-t` emas `v(t)` yozuvida, formula qoldig'isiz.
    def sarlavha(s: str) -> str:
        return grafik_nomi(qavssiz(s or ""))

    q = ["# Manbalar — %s\n" % sarlavha(topic_nomi),
         "Har misol turi va unga tanlangan misollarning kelib chiqishi.\n"]
    joriy = None
    for h in hisobot:
        if h["qism"] != joriy:
            joriy = h["qism"]
            q.append("\n## %d) %s\n" % (h["qism"], sarlavha(h["qism_nomi"])))
        holat = "OK" if len(h["olingan"]) >= h["kerak"] else "KAM"
        q.append("\n**%s** — %s (%d/%d)\n"
                 % (grafik_nomi(formulasiz(h["usul"])), holat,
                    len(h["olingan"]), h["kerak"]))
        for r in h["olingan"]:
            manba = r.get("source_book") or r.get("manba") or "?"
            bet = r.get("source_page_book") or r.get("bet") or r.get("source_page") or "-"
            qid = r.get("id", "qo'shimcha")
            q.append("- `%s` · %s, %s-bet · qiyinlik %d\n" % (qid, manba, bet, ball(r)))
    (papka / "manbalar.md").write_text("".join(q), encoding="utf-8")


def yig(tex: Path) -> Path | None:
    if not shutil.which("xelatex"):
        print("  xelatex topilmadi — faqat .tex yasaldi")
        return None
    with tempfile.TemporaryDirectory() as vaqt:
        ish = Path(vaqt) / tex.name
        ish.write_text(tex.read_text(encoding="utf-8"), encoding="utf-8")
        for _ in range(2):
            p = subprocess.run(["xelatex", "-interaction=nonstopmode", ish.name],
                               cwd=vaqt, capture_output=True, text=True, errors="replace")
        pdf = ish.with_suffix(".pdf")
        if not pdf.exists():
            xato = [l for l in (p.stdout or "").splitlines() if l.startswith("!")]
            print("  XATO:", xato[:5] or "PDF yasalmadi")
            return None
        log = ish.with_suffix(".log")
        if log.exists():
            matn = log.read_text(encoding="utf-8", errors="replace")
            # `nonstopmode` da xato bo'lsa ham PDF yasaladi -- lekin kesilgan
            # holda. Shuning uchun log dagi xatolar ALOHIDA xabar qilinadi:
            # aks holda "36/36 qoplandi" deb yozilaveradi, hujjat esa 8 betdan
            # iborat bo'lib qoladi.
            xatolar = [l for l in matn.splitlines() if l.startswith("! ")]
            if xatolar:
                print(f"  XATO: LaTeX {len(xatolar)} ta XATO berdi -- hujjat "
                      f"to'liq emas:")
                for l in xatolar[:3]:
                    print("     ", l)
            n = matn.count("Overfull \\hbox")
            if n:
                print(f"  OGOH: {n} ta qator chetdan chiqib ketgan (Overfull hbox)")
        # Nishon fayl ko'ruvchida ochiq bo'lsa yozib bo'lmaydi — bo'sh nom
        # topilguncha "-yangi", "-yangi2" ... deb suriladi.
        nomlar = [tex.with_suffix(".pdf")] + [
            tex.with_name(f"{tex.stem}-yangi{'' if i == 1 else i}.pdf")
            for i in range(1, 6)]
        for nishon in nomlar:
            try:
                shutil.copyfile(pdf, nishon)
            except PermissionError:
                continue
            if nishon.name != tex.stem + ".pdf":
                print(f"  OGOH: {tex.stem}.pdf band — natija {nishon.name} ga saqlandi")
            return nishon
        print("  OGOH: PDF band: ko'ruvchini yopib qayta ishga tushiring")
        return None


def nuqson_darvozasi(hisobot: list) -> list[str]:
    """Hujjatga TUSHGAN savollarni nuqson sinflari bo'yicha tekshiradi.

    Darvoza generatsiyaning O'ZIDA turadi: bankda nuqson qolgan bo'lsa,
    u varaqqa chiqmasdan oldin to'xtatiladi. Ilgari nazorat alohida
    ishlatilardi va uni ishlatishni unutish mumkin edi -- 29-bo'lim
    nuqsonlarining bir qismi shu sababli bosmaga chiqib ketgan.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        from qollanma_nazorat import nuqsonlar
    except Exception as x:                      # nazorat buzuq bo'lsa
        print(f"  DIQQAT: nazorat yuklanmadi ({x})")
        return []
    kerak = ("latex_body", "options_json", "answer_key", "figure_kind",
             "source_book", "source_pdf", "subject_id")
    topilgan, korilgan = [], set()
    for h in hisobot:
        for r in h["olingan"]:
            qid = r.get("id")
            if qid in korilgan:
                continue
            korilgan.add(qid)
            satr = {k: r.get(k) for k in kerak}
            for n in nuqsonlar(satr):
                topilgan.append("%s · %s" % (qid, n))
    return topilgan


def main() -> None:
    p = argparse.ArgumentParser(description="Mavzu bo'yicha qo'llanma va yechim")
    p.add_argument("topic_id", type=int)
    p.add_argument("--qism", type=int, default=None,
                   help="qism mavzu (subtopic) id — qo'llanma shu qism uchun chiqadi")
    p.add_argument("--misol", type=int, default=2, help="har misol turidan nechta")
    p.add_argument("--manba", default=None,
                   help="afzal ko'riladigan manba kitob (source_book)")
    p.add_argument("--kitob-tartibi", action="store_true",
                   dest="kitob_tartibi",
                   help="masalalar kitobdagi tartibda chiqadi")
    p.add_argument("--ochiq-javob", action="store_true",
                   dest="ochiq_javob",
                   help="manbada javob variantlari yo'q")
    p.add_argument("--betlar", default=None,
                   help="manba kitobining bet oralig'i, masalan 3-11")
    p.add_argument("--tipdan-bitta", action="store_true",
                   dest="tipdan_bitta",
                   help="matni bir xil, sonlari boshqa misollardan bittasi")
    p.add_argument("--hammasi", action="store_true",
                   help="afzal manbadagi barcha yaroqli misollarni oladi")
    p.add_argument("--chetlash", default=None,
                   help="vergul bilan ajratilgan so'zlar: matnida shu so'z "
                        "bo'lgan savol hujjatga olinmaydi")
    p.add_argument("--innova", type=int, default=None,
                   help="Innova to'plami bo'lim raqami -- shu bo'lim "
                        "MAVZU sifatida chiqadi (qism-mavzular unga "
                        "birlashtiriladi)")
    p.add_argument("--variant", type=int, choices=(4, 5), default=4,
                   help="variantlar soni: 4 (A-D, Milliy Sertifikat) "
                        "yoki 5 (A-E, Innova to'plami)")
    p.add_argument("--faqat-manba", action="store_true",
                   help="`--manba` dan tashqari hech narsa olinmasin "
                        "(tur to'lmasa bo'sh qoladi)")
    p.add_argument("--faqat-tex", action="store_true")
    p.add_argument("--nuqsonga-ruxsat", action="store_true",
                   dest="nuqsonga_ruxsat",
                   help="nuqson darvozasini ochib yuboradi -- hujjat "
                        "nuqson bilan ham teriladi (faqat sinov uchun)")
    a = p.parse_args()
    globals()["VARIANT_SONI"] = a.variant
    if a.innova is not None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from innova_mundarija import MOSLIK, mundarija
        kod = MOSLIK.get(a.innova)
        if kod is None:
            p.error(f"Innova {a.innova}-bo'limi Excel qism-mavzusiga "
                    "bog'lanmagan (innova_mundarija.py dagi MOSLIK)")
        kodlar = [kod] if isinstance(kod, str) else list(kod)
        nomlar = {r[0]: r[1] for r in mundarija() if r[0]}
        db0 = ulan()
        # Excel kodi (`0206`) -> ai_ustoz `subtopics.id`. Bog'lanish
        # TARTIB bo'yicha: mavzu = kodning birinchi ikki raqami, qism =
        # keyingi ikkitasi.
        # DIQQAT: `topics."order"` fanlar bo'ylab TAKRORLANADI --
        # 2-tartib matematikada ham, fizikada ham bor. Fan bo'yicha
        # cheklanmasa hujjatga matematika usullari («Eratosfen
        # g'alviri») tushib qoladi va LaTeX hech qanday xato bermaydi.
        fan = db0.execute("SELECT subject_id FROM topics WHERE id = ?",
                          (a.topic_id,)).fetchone()[0]
        idlar = []
        for k in kodlar:
            r = db0.execute(
                'SELECT s.id FROM subtopics s JOIN topics t ON t.id = s.topic_id '
                'WHERE t."order" = ? AND s."order" = ? AND t.subject_id = ?',
                (int(k[:2]), int(k[2:]), fan)).fetchall()
            if not r:
                p.error(f"Excel kodi {k} uchun qism-mavzu topilmadi")
            if len({x[0] for x in r}) > 1:
                p.error(f"Excel kodi {k} bir nechta qism-mavzuga mos keldi: "
                        f"{[x[0] for x in r]}")
            idlar.append(r[0][0])
        globals()["INNOVA_QISMLAR"] = idlar
        globals()["BOSHNI_YASHIR"] = True
        globals()["INNOVA_SARLAVHA"] = f"{a.innova}|{nomlar[a.innova]}"
    if a.manba:
        globals()["AFZAL_MANBA"] = a.manba
    if a.faqat_manba:
        if not a.manba:
            p.error("--faqat-manba uchun --manba ham kerak")
        globals()["FAQAT_MANBA"] = True
    if a.kitob_tartibi:
        globals()["KITOB_TARTIBI"] = True
    if a.ochiq_javob:
        globals()["OCHIQ_JAVOB"] = True
    if a.betlar:
        bosh, _, oxir = a.betlar.partition("-")
        globals()["BETLAR"] = (int(bosh), int(oxir or bosh))
    if a.tipdan_bitta:
        globals()["TIPDAN_BITTA"] = True
    if a.hammasi:
        globals()["HAMMASI"] = True
        a.misol = 10 ** 6
    if a.chetlash:
        globals()["CHETLASH"] = tuple(
            k.strip().lower() for k in a.chetlash.split(",") if k.strip())

    db = ulan()
    t = db.execute("SELECT name_uz_lat FROM topics WHERE id=?",
                   (a.topic_id,)).fetchone()
    if not t:
        sys.exit(f"topic {a.topic_id} topilmadi")
    qism = None
    if a.qism is not None:
        qism = db.execute('SELECT id, "order", name FROM subtopics '
                          "WHERE id=? AND topic_id=?", (a.qism, a.topic_id)).fetchone()
        if not qism:
            sys.exit(f"qism mavzu {a.qism} bu mavzuga tegishli emas")
        globals()["CHETLASH"] = CHETLASH + chetlash_royxati(a.qism)
    papka, asos = chiqish_papkasi(db, a.topic_id, qism)
    papka.mkdir(parents=True, exist_ok=True)
    sarlavha = qism["name"] if qism else t["name_uz_lat"]

    for yechimli in (False, True):
        tex, hisobot = qur(a.topic_id, a.misol, yechimli, papka, asos, a.qism)
        print(f"\n{tex.relative_to(ILDIZ)}")
        if not yechimli:
            manbalar_yoz(papka, hisobot, sarlavha)
            kam = [h for h in hisobot if len(h["olingan"]) < h["kerak"]]
            jami = len(hisobot)
            print(f"  {jami - len(kam)}/{jami} misol turi to'liq qoplandi")
            for h in kam:
                print(f"  KAM  [{len(h['olingan'])}/{h['kerak']}] "
                      f"{h['qism']}) {h['usul'][:58]}")
            nuqson = nuqson_darvozasi(hisobot)
            if nuqson:
                print(f"\n  NUQSON DARVOZASI — {len(nuqson)} ta:")
                for x in nuqson[:20]:
                    print(f"    {x}")
                if len(nuqson) > 20:
                    print(f"    ... yana {len(nuqson) - 20} ta")
                if not a.nuqsonga_ruxsat:
                    sys.exit("\n  To'xtatildi: avval bankdagi nuqson "
                             "tuzatilsin (yoki --nuqsonga-ruxsat).")
        if not a.faqat_tex:
            pdf = yig(tex)
            if pdf:
                print(f"  {pdf.relative_to(ILDIZ)} tayyor")


if __name__ == "__main__":
    main()
