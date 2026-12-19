# -*- coding: utf-8 -*-
"""Handler funksiyalari ishlatgan modul importlangan bo'lsin.

Nega kerak. Bir marta `rollar.faol_fan(user)` qo'shildi, lekin
`import rollar` faqat boshqa funksiya ichida turgan edi — kod
muammosiz import bo'ldi, testlar o'tdi, xato esa faqat o'quvchi
tugmani bosganda chiqdi: «name 'rollar' is not defined».

Shu test o'sha bo'shliqni yopadi: har handler faylida ishlatilgan
xizmat moduli yo modul boshida, yo o'sha funksiya ichida
importlangan bo'lishi shart.
"""
import ast
import pathlib

PAPKA = pathlib.Path(__file__).resolve().parents[1] / "bot" / "handlers"

# Nomi bilan chaqiriladigan xizmat modullari
XIZMATLAR = {"rollar", "ui", "matritsa", "mx", "adaptiv", "nazariya",
             "nazariya_pdf", "npdf", "yechim", "mock_engine", "mock_store",
             "latex_render", "ai_service", "formula"}

# Baza modellari: `select(Subtopic)` deb yozib, importni unutish oson
MODELLAR = {"User", "Test", "Topic", "Subject", "Subtopic", "Lesson",
            "MethodType", "TestAttempt", "UserTopicProgress", "MentorAlert",
            "AiChat", "Payment", "Promocode"}


def _modul_importlari(daraxt: ast.Module) -> set[str]:
    nomlar = set()
    for tugun in daraxt.body:
        if isinstance(tugun, (ast.Import, ast.ImportFrom)):
            for alias in tugun.names:
                nomlar.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(tugun, ast.Assign):
            for maqsad in tugun.targets:
                if isinstance(maqsad, ast.Name):
                    nomlar.add(maqsad.id)
    return nomlar


def _mahalliy_importlar(func: ast.AST) -> set[str]:
    nomlar = set()
    for tugun in ast.walk(func):
        if isinstance(tugun, (ast.Import, ast.ImportFrom)):
            for alias in tugun.names:
                nomlar.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(tugun, ast.Assign):
            for maqsad in tugun.targets:
                if isinstance(maqsad, ast.Name):
                    nomlar.add(maqsad.id)
    return nomlar


def test_har_funksiya_ishlatgan_xizmat_importlangan():
    kamchilik = []
    for fayl in sorted(PAPKA.glob("*.py")):
        daraxt = ast.parse(fayl.read_text(encoding="utf-8"))
        tepa = _modul_importlari(daraxt)

        for func in ast.walk(daraxt):
            if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            mahalliy = _mahalliy_importlar(func) | {
                a.arg for a in func.args.args + func.args.kwonlyargs}

            for tugun in ast.walk(func):
                if (isinstance(tugun, ast.Attribute)
                        and isinstance(tugun.value, ast.Name)
                        and tugun.value.id in XIZMATLAR
                        and tugun.value.id not in tepa
                        and tugun.value.id not in mahalliy):
                    kamchilik.append(
                        f"{fayl.name}:{tugun.lineno} — "
                        f"{tugun.value.id}.{tugun.attr} importlanmagan")

    assert not kamchilik, "\n".join(kamchilik)


def test_baza_modellari_importlangan():
    """`select(Subtopic)` yozilib, import unutilmasin."""
    kamchilik = []
    for fayl in sorted(PAPKA.glob("*.py")):
        daraxt = ast.parse(fayl.read_text(encoding="utf-8"))
        tepa = _modul_importlari(daraxt)

        for func in ast.walk(daraxt):
            if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            mahalliy = _mahalliy_importlar(func) | {
                a.arg for a in func.args.args + func.args.kwonlyargs}

            for tugun in ast.walk(func):
                if (isinstance(tugun, ast.Name)
                        and isinstance(tugun.ctx, ast.Load)
                        and tugun.id in MODELLAR
                        and tugun.id not in tepa
                        and tugun.id not in mahalliy):
                    kamchilik.append(
                        f"{fayl.name}:{tugun.lineno} — {tugun.id} importlanmagan")

    assert not kamchilik, "\n".join(sorted(set(kamchilik)))
