# -*- coding: utf-8 -*-
"""Ishga tushish bog'liqliklari — serverda yo'q kutubxona botni o'ldirmasin.

Nima bo'lgan. `bot/services/mock_rasm.py` ga `import numpy` qo'shilgan
edi. Lokal muhitda numpy bor, shuning uchun hamma test o'tdi. Serverda
esa yo'q: `webapp.server` yuklanmadi, yangilanish zaxiradan tiklandi va
o'quvchi hech qanday o'zgarish ko'rmadi.

Shuning uchun bu yerda ikki narsa tekshiriladi:

1. `bot/` va `webapp/` ichidagi har bir tashqi import `requirements.txt`
   da e'lon qilingan bo'lishi shart.
2. Botning va webapp'ning kirish nuqtalari haqiqatan yuklanadi.

`tools/`, `scripts/`, `migrations/` va testlar bu qoidadan xoli: ular
faqat ishlab chiqish mashinasida ishlaydi.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
KUZATILADIGAN = ["bot", "webapp"]

# Paket nomi bilan import nomi har doim mos kelmaydi
NOM_MOSLIGI = {
    "pillow": "PIL",
    "python-pptx": "pptx",
    "python-dotenv": "dotenv",
    "sqlalchemy[asyncio]": "sqlalchemy",
    "uvicorn[standard]": "uvicorn",
    "pydantic-settings": "pydantic_settings",
    "pymupdf": "fitz",
}


def _talab_qilinganlar() -> set[str]:
    nomlar = set()
    for qator in (ILDIZ / "requirements.txt").read_text(encoding="utf-8").splitlines():
        qator = qator.strip()
        if not qator or qator.startswith("#"):
            continue
        nom = qator.split(">=")[0].split("==")[0].split("<")[0].strip()
        nomlar.add(NOM_MOSLIGI.get(nom, nom.replace("-", "_")).lower())
    return nomlar


def _importlar() -> dict[str, set[str]]:
    """{modul: {top-level import nomlari}} — faqat tashqi kutubxonalar."""
    natija: dict[str, set[str]] = {}
    for papka in KUZATILADIGAN:
        for yol in (ILDIZ / papka).rglob("*.py"):
            daraxt = ast.parse(yol.read_text(encoding="utf-8"), filename=str(yol))
            nomlar = set()
            # Faqat MODUL DARAJASIDAGI importlar. Funksiya ichidagi
            # `try: import fitz` — ataylab ixtiyoriy bog'liqlik: u
            # bo'lmasa funksiya boshqa yo'ldan ketadi, bot esa ishga
            # tushaveradi.
            for tugun in daraxt.body:
                if isinstance(tugun, ast.Import):
                    nomlar |= {a.name.split(".")[0] for a in tugun.names}
                elif isinstance(tugun, ast.ImportFrom):
                    if tugun.level == 0 and tugun.module:
                        nomlar.add(tugun.module.split(".")[0])
            begona = {n for n in nomlar
                      if n not in sys.stdlib_module_names
                      and n not in ("bot", "webapp", "migrations")}
            if begona:
                natija[str(yol.relative_to(ILDIZ))] = begona
    return natija


def test_har_bir_import_requirements_da_bor():
    talab = _talab_qilinganlar()
    yetishmaydi = {}
    for fayl, nomlar in _importlar().items():
        yoq = {n for n in nomlar if n.lower() not in talab}
        if yoq:
            yetishmaydi[fayl] = sorted(yoq)
    assert not yetishmaydi, (
        "requirements.txt da e'lon qilinmagan kutubxonalar "
        f"(serverda bot ishga tushmaydi): {yetishmaydi}")


def test_kirish_nuqtalari_yuklanadi():
    """Serverdagi tekshiruv bilan bir xil: ikkala modul import bo'lsin."""
    import importlib

    for modul in ("bot.main", "webapp.server"):
        importlib.import_module(modul)


def test_main_dagi_routerlar_import_qilingan():
    """`dp.include_router(X.router)` dagi har bir `X` import qilinganmi.

    Nega alohida test. `include_router` chaqiruvi `main()` FUNKSIYASI
    ichida turadi — modulni import qilish uni ishga tushirmaydi, shuning
    uchun yetishmagan import faqat bot ishga tushganda «NameError» bilan
    chiqadi. Aynan shunday bo'lgan: `rol_panel` ulangan, lekin import
    qilinmagan edi va bot ko'tarilmadi.
    """
    manba = (ILDIZ / "bot" / "main.py").read_text(encoding="utf-8")
    daraxt = ast.parse(manba)

    # main.py da ko'rinadigan nomlar: importlar + modul darajasidagi ta'riflar
    korinadi: set[str] = set()
    for tugun in ast.walk(daraxt):
        if isinstance(tugun, ast.Import):
            korinadi |= {(a.asname or a.name.split(".")[0]) for a in tugun.names}
        elif isinstance(tugun, ast.ImportFrom):
            korinadi |= {(a.asname or a.name) for a in tugun.names}
        elif isinstance(tugun, (ast.FunctionDef, ast.AsyncFunctionDef,
                                ast.ClassDef)):
            korinadi.add(tugun.name)
        elif isinstance(tugun, ast.Assign):
            korinadi |= {t.id for t in tugun.targets if isinstance(t, ast.Name)}

    yetishmaydi = set()
    for tugun in ast.walk(daraxt):
        if not (isinstance(tugun, ast.Call)
                and getattr(tugun.func, "attr", "") == "include_router"):
            continue
        for arg in tugun.args:
            # `dp.include_router(nom.router)` ko'rinishi
            qiymat = getattr(arg, "value", None)
            if isinstance(qiymat, ast.Name) and qiymat.id not in korinadi:
                yetishmaydi.add(qiymat.id)

    assert not yetishmaydi, (
        f"main.py da ulangan, lekin import qilinmagan: {sorted(yetishmaydi)}")


# ---------------------------------------------------------------------------
# Funksiya ichidagi importlar
# ---------------------------------------------------------------------------
# Ular ham serverda bo'lishi kerak — modul yuklanadi, lekin FUNKSIYA
# ishlamaydi va o'quvchi «topilmadi» degan quruq javob oladi. Aynan
# shunday bo'ldi: `import fitz` (PyMuPDF) requirements'da yo'q edi,
# nazariya PDF betlari chizilmadi.
#
# Ataylab ixtiyoriy bo'lganlari shu ro'yxatda — ular bo'lmasa kod
# boshqa yo'ldan ketadi.
IXTIYORIY = {"numpy", "matplotlib", "pandas", "docx", "pptx", "psutil"}


def _funksiya_importlari() -> dict[str, set[str]]:
    natija: dict[str, set[str]] = {}
    for papka in KUZATILADIGAN:
        for yol in (ILDIZ / papka).rglob("*.py"):
            daraxt = ast.parse(yol.read_text(encoding="utf-8"), filename=str(yol))
            nomlar = set()
            for tugun in ast.walk(daraxt):
                if tugun in daraxt.body:
                    continue
                if isinstance(tugun, ast.Import):
                    nomlar |= {a.name.split(".")[0] for a in tugun.names}
                elif isinstance(tugun, ast.ImportFrom):
                    if tugun.level == 0 and tugun.module:
                        nomlar.add(tugun.module.split(".")[0])
            begona = {n for n in nomlar
                      if n not in sys.stdlib_module_names
                      and n not in ("bot", "webapp", "migrations")
                      and n not in IXTIYORIY}
            if begona:
                natija[str(yol.relative_to(ILDIZ))] = begona
    return natija


def test_funksiya_ichidagi_importlar_ham_elon_qilingan():
    talab = _talab_qilinganlar()
    kamchilik = []
    for fayl, nomlar in _funksiya_importlari().items():
        for nom in sorted(nomlar):
            if nom.lower().replace("-", "_") not in talab:
                kamchilik.append(f"{fayl}: {nom}")
    assert not kamchilik, (
        "requirements.txt da yo'q (funksiya ichida import qilingan):\n"
        + "\n".join(sorted(set(kamchilik))))
