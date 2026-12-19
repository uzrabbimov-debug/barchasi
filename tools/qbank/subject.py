# -*- coding: utf-8 -*-
"""Fanga oid bilim — YAGONA joy.

Nega alohida modul: pipeline bitta fan (matematika) uchun yozilgan edi.
Fizika qo'shilganda «bu fan qaysi papkaga yozadi / qaysi TikZ kutubxonasini
yuklaydi / DOCX manbasi qayerda» degan bilim `store.py`, `gates.py`,
`dedup.py`, `bank_to_bot.py`, `make_bank_sheet.py` — beshta faylga tarqalib
ketardi. Uchinchi fan (kimyo) qo'shilganda beshta joy o'zgarishi va biri
esdan chiqishi muqarrar edi.

QAT'IY QOIDA — matematika o'zgarmaydi (foydalanuvchi talabi 2026-08-13):
`tikz` va `paketlar` matematika uchun **bo'sh**. Render preambulasi
matematikada bugungi holidan bir bayt ham farq qilmasligi kerak, shuning
uchun `preamble('math')` hech narsa qo'shmaydi.

Qoidalar uch qatlamli: umumiy -> fan. Bu modul aynan «fan» qatlamini
saqlaydi; umumiy qatlam qolgan modullarning o'zida qoladi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]


class NomalumFan(KeyError):
    """`subject_id` xaritada yo'q. Jimgina standart qiymatga tushmaymiz —
    noto'g'ri papkaga yozilgan rasmni keyin topib bo'lmaydi."""


@dataclass(frozen=True)
class Fan:
    subject_id: int
    code: str                     # `subjects.code`
    papka: str                    # rasm papkasi nomi
    nom: str
    tikz: str | None = None       # fanga xos TikZ kutubxonasi (loyihaga nisbiy)
    paketlar: tuple[str, ...] = ()   # fanga xos LaTeX paketlari
    docx_manbalari: tuple[str, ...] = ()
    # Fanga xos preambula qatorlari (paket VARIANTLARI bilan ham).
    # `paketlar` faqat `\usepackage{nom}` shaklini beradi va variant
    # uzatib bo'lmaydi; bu maydon to'liq satrni preambulaga qo'shadi.
    preambula_qoshimcha: str = ""
    # PDF manba papkalari. `pdf_extract.PAPKA` ilgari bitta qattiq yo'l edi;
    # «Fizika telegramdan yigilganlar» qo'shilgach ikkinchi manba kerak
    # bo'ldi. Tartib muhim emas — `fayllar()` hammasini birlashtiradi.
    pdf_manbalari: tuple[str, ...] = ()


# `subjects` jadvalidagi id lar. Matematika ikkita: 1 (Matematika) va
# 3 (Matematika — Milliy Sertifikat); ikkalasi bir xil papkaga yozadi.
FANLAR: dict[int, Fan] = {
    1: Fan(1, "math", "matematika", "Matematika"),
    3: Fan(3, "math_sert", "matematika", "Matematika (Milliy Sertifikat)"),
    4: Fan(
        4, "physics", "fizika", "Fizika (Milliy Sertifikat)",
        tikz="materials/tikz/fizika.tex",
        # `circuitikz` MiKTeX/TeX Live standart tarkibida — tashqi bog'liqlik
        # emas. Elektr zanjiri oilasi (~20 shakl) shu paket ustida quriladi.
        paketlar=("circuitikz",),
        docx_manbalari=(
            "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/"
            "Fizika Mock testlar/Milliy sertifikat doc",
            # «Fizika testlar» korpusi — mavzu/bo'lim bo'yicha nazorat
            # testlari (132 DOCX, 3210 savol). Mock'dan farqli: savol soni
            # har xil (10-40), kalit ko'pincha yo'q, fayl nomi mavzuni aytadi.
            "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/"
            "Fizika testlar/Bo'limlar bo'yicha Nazorat testlar",
            "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/"
            "Fizika testlar/Mavzular bo'yicha testlar",
        ),
        pdf_manbalari=(
            "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/"
            "Fizika Mock testlar",
            # Telegram to'plami (87 PDF). Sifati ARALASH: yechim daftarlari,
            # nazariya kitoblari va matn qatlamisiz skanerlar ham bor —
            # `tools/qbank/pdf_triaj.py` ularni ajratadi.
            "mavzularboyicha/fizika/Fizika telegramdan yigilganlar",
        ),
    ),
    5: Fan(
        5, "history", "tarix", "Tarix (Milliy Sertifikat)",
        # Tarixda formula ham, chizma kutubxonasi ham yo'q. Lekin render
        # yo'li matematikanikidan FARQ QILMAYDI: `latex_body` -> JPEG ->
        # `qc_visual` da manba beti bilan solishtiriladi. LaTeX bu yerda
        # formula uchun emas, matn to'g'ri ko'chirilganini tasdiqlash uchun.
        # Xarita/rasm talab qiladigan savollar `figure_kind='cropped'` —
        # bet kesib olinadi, TikZ chizilmaydi.
        tikz=None,
        paketlar=(),
        # So'z ko'chirishni O'CHIRADI. Preambulaning o'z izohi shunday
        # deydi: «O'zbek tilida bo'g'in ko'chirish qoidalari yo'q …
        # so'z hech qachon kesilmaydi». Amalda esa xelatex INGLIZ
        # qoidalariga tushib qoladi va o'zbekcha so'zlarni bo'ladi
        # («hisoblan-gan», «konstruk-siya» — 3-bet 13-savolda ko'rindi).
        # Matematikada bu ko'p sezilmaydi (matn kam), tarix esa sof
        # nasr — noto'g'ri bo'g'in ko'chirish tez-tez uchraydi.
        #
        # Umumiy preambulaga QO'SHILMAYDI: matematika korpusi muzlatilgan
        # va uning renderi bir bayt ham o'zgarmasligi kerak.
        preambula_qoshimcha=r"\usepackage[none]{hyphenat}",
        # Manba — BUTUN `mavzularboyicha/tarix` papkasi (foydalanuvchi
        # ko'rsatmasi 2026-08-23). Ichida uch xil material bor va
        # ularning har birining o'z roli:
        #   Tarix-namuna.pdf ............ RASMIY namunaviy test (ball
        #                                 qiymatlari bilan) — eng ishonchli
        #   Tarix-spets.pdf ............. spetsifikatsiya (taksonomiya manbai)
        #   Milliy sertifikat testlari/ . 50 PDF + 5 DOCX mashq testlari
        #   maktab darsliklari/ ......... 11 darslik — savol manbai EMAS,
        #                                 faktni tasdiqlash uchun (DARSLIKLAR)
        # Fayllar `rglob` bilan yig'iladi, ya'ni ichki papkalar ham
        # qamraladi.
        docx_manbalari=(
            "mavzularboyicha/tarix/Milliy sertifikat testlari",
        ),
        pdf_manbalari=(
            "mavzularboyicha/tarix",
        ),
    ),
}

# Ingliz tili hali bu pipeline'ga ulanmagan — u `subjects` da bor, lekin
# savol banki yo'q.

# Darslik manbalari — savol MANBASI emas, bo'shliqni to'ldirishda faktni
# tasdiqlash uchun (`source_book`, `source_page_book` ustunlari).
DARSLIKLAR: dict[int, tuple[str, ...]] = {
    5: ("mavzularboyicha/tarix/maktab darsliklari",),
}

RASM_ILDIZ = ILDIZ / "data" / "qbank_v2_images"


def fan(subject_id: int | None) -> Fan:
    """`subject_id` -> `Fan`. Noma'lum bo'lsa aniq xato."""
    if subject_id is None or subject_id not in FANLAR:
        raise NomalumFan(
            f"subject_id={subject_id!r} uchun fan ta'riflanmagan. "
            f"Ma'lumlar: {sorted(FANLAR)}. Yangi fan qo'shilsa "
            f"tools/qbank/subject.py ga yozilishi kerak.")
    return FANLAR[subject_id]


def papka(subject_id: int | None) -> str:
    """Fanning rasm papkasi nomi: 'matematika' | 'fizika'."""
    return fan(subject_id).papka


def image_dir(subject_id: int | None) -> Path:
    """Fanning rasm papkasi: `data/qbank_v2_images/<fan>/`."""
    return RASM_ILDIZ / papka(subject_id)


def tikz_fayli(subject_id: int | None) -> Path | None:
    """Fanga xos TikZ kutubxonasi. Matematikada `None` — u `asosiy.tex` bilan
    ishlaydi va unga tegilmaydi."""
    f = fan(subject_id)
    return (ILDIZ / f.tikz) if f.tikz else None


def paketlar(subject_id: int | None) -> tuple[str, ...]:
    """Fanga xos LaTeX paketlari. Matematikada bo'sh."""
    return fan(subject_id).paketlar


def docx_manbalari(subject_id: int | None) -> list[Path]:
    """Fanning DOCX manba papkalari.

    `store.SOURCES` ga QO'SHILMAYDI: u `cmd_ledger_init` da har `*.pdf` ni
    ledgerga yozadi, fizika papkasida esa 18 ta PDF bor (1-22 seriya) —
    ular avtomatik ledgerga tushib `--final` darvozasini abadiy buzardi.
    """
    return [ILDIZ / m for m in fan(subject_id).docx_manbalari]


def pdf_manbalari(subject_id: int | None) -> list[Path]:
    """Fanning PDF manba papkalari."""
    return [ILDIZ / m for m in fan(subject_id).pdf_manbalari]


def papkalar() -> set[str]:
    """Barcha fan papkalari — migratsiya va darvozalar uchun."""
    return {f.papka for f in FANLAR.values()}


def id_papka_boyicha(papka_nomi: str) -> list[int]:
    """Papka nomidan `subject_id` lar (matematikada ikkita)."""
    return sorted(i for i, f in FANLAR.items() if f.papka == papka_nomi)
