# -*- coding: utf-8 -*-
r"""Matematika chizmalarini `latex_body` dagi TikZ MANBASIDAN renderlaydi.

Nega kerak (R2): `question_bank_v2.image_path` — manba PDF ining
SKRINSHOTI. Unda savol matni ham, A-D variantlari ham ko'rinib turadi.
Ochiq topshiriqda (36-45) bu to'g'ri javobni talabaga OCHIQ ko'rsatadi:
MS-M-02 ning 39, 41, 42, 43, 45-topshiriqlarida javob aynan shu rasm
ichida turgan edi.

Manbadan render qilinganda rasmda faqat CHIZMA qoladi.

Chizma `build_tex_*.py` dagi `FIG_PATCH` tuzatishlari bilan olinadi —
shunda `-variant.md` dagi rasm PDF dagi chizma bilan AYNAN bir xil
bo'ladi (aks holda ikkalasi vaqt o'tib ajralib qoladi).

Ishlatish:
    python render_fig_matematika.py tools/mocktest/build_tex_m02.py
"""
import os, io, sys, importlib.util

ROOT = r"d:\soxb\testyangiloyiha"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "qbank"))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from render import render_question          # noqa: E402

TEXMOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, "tools", "mocktest", "build_tex_m02.py")

# `.tex` quruvchisini import qilamiz: unda `tikz_of()` ham, `FIG_PATCH`
# ham bor. U import paytida `.tex` faylni ham yozadi — bu zararsiz.
_oz = sys.stdout
_sp = importlib.util.spec_from_file_location("texmod", TEXMOD)
_tm = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_tm)
_tm_out = sys.stdout
sys.stdout = _oz

SLUG = os.path.basename(_tm.OUT)
OUT = os.path.join(_tm.OUT, "rasm")
os.makedirs(OUT, exist_ok=True)

ok = bad = 0
for n in sorted(_tm.FIG_SLOTS):
    try:
        code = _tm.tikz_of(n)
    except SystemExit as e:
        print(f"{n:>3}: tikz olinmadi — {e}")
        bad += 1
        continue
    dst = os.path.join(OUT, f"{n:02d}-chizma.jpg")
    try:
        r = render_question(code, dst, subject_code="math")
        print(f"{n:>3}: {r['width']}x{r['height']}"
              + ("  OVERFLOW!" if r.get("overflow") else ""))
        ok += 1
    except Exception as e:
        print(f"{n:>3}: RENDER XATOSI: {str(e)[:120]}")
        bad += 1

print(f"\n{SLUG}: renderlandi: {ok}   xato: {bad}")
