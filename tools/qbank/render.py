"""Savol LaTeX manbasini telefon eniga mos, watermarkli JPEG ga aylantiradi.

Hech qanday tashqi servis ishlatilmaydi: xelatex + PyMuPDF + Pillow.

Standart:
  - qog'oz eni 90 mm, chekka 4 mm  -> matn eni 82 mm
  - 1080 px enida JPEG (q92)       -> ~305 DPI
  - hamma savol bir xil preamble   -> bir xil shrift/stil kafolati
  - watermark: pastki o'ng burchakda @uzzehn_bot + markazda och diagonal
"""
from __future__ import annotations

import re
import contextlib
import os
import time
import subprocess
import tempfile
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageDraw, ImageFont

WATERMARK_TEXT = "@uzzehn_bot"
TARGET_WIDTH_PX = 1080
PAPER_WIDTH_MM = 90
MAX_HEIGHT_PX = 1920

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[paperwidth=90mm,paperheight=600mm,margin=4mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{calc,angles,quotes,patterns,arrows.meta}
\usepackage{array}
\setmainfont{Latin Modern Roman}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\linespread{1.15}
% O'zbek tilida bo'g'in ko'chirish qoidalari yo'q, shuning uchun uzun so'zlar
% ("parallelepipedning") tor ustunga sig'may chekkadan chiqib ketardi.
% So'z oralig'ini cho'zishga ruxsat beramiz — so'z hech qachon kesilmaydi.
\emergencystretch=3em
\tolerance=9999
\hbadness=10000
\begin{document}
"""

# Render vaqtinchalik papkada bajariladi, shuning uchun \includegraphics uchun
# loyiha ildizi qidiruv yo'liga qo'shiladi — savol LaTeX'ida nisbiy yo'l ishlaydi.
PREAMBLE = PREAMBLE.replace(
    r"\begin{document}",
    "\\graphicspath{{%s/}}\n\\begin{document}" % PROJECT_ROOT.as_posix(),
)

POSTAMBLE = "\n\\end{document}\n"


YUNON_XARITASI = r"""
% ── Matn rejimidagi yunon/kirill harflari ───────────────────────────
% Latin Modern da bu gliflar yo'q va xelatex ularni JIMGINA tashlab
% ketadi (xato bermaydi). `newunicodechar` har birini matematik
% ekvivalentiga bog'laydi, shunda `5 Ω` rasmda `5 Ω` bo'lib chiqadi.
\usepackage{newunicodechar}
\newunicodechar{α}{\ensuremath{\alpha}}
\newunicodechar{β}{\ensuremath{\beta}}
\newunicodechar{γ}{\ensuremath{\gamma}}
\newunicodechar{δ}{\ensuremath{\delta}}
\newunicodechar{Δ}{\ensuremath{\Delta}}
\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{η}{\ensuremath{\eta}}
\newunicodechar{θ}{\ensuremath{\theta}}
\newunicodechar{λ}{\ensuremath{\lambda}}
\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{ν}{\ensuremath{\nu}}
\newunicodechar{ξ}{\ensuremath{\xi}}
\newunicodechar{π}{\ensuremath{\pi}}
\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{σ}{\ensuremath{\sigma}}
\newunicodechar{τ}{\ensuremath{\tau}}
\newunicodechar{υ}{\ensuremath{\upsilon}}
\newunicodechar{φ}{\ensuremath{\varphi}}
\newunicodechar{χ}{\ensuremath{\chi}}
\newunicodechar{ψ}{\ensuremath{\psi}}
\newunicodechar{ω}{\ensuremath{\omega}}
\newunicodechar{Ω}{\ensuremath{\Omega}}
\newunicodechar{Σ}{\ensuremath{\Sigma}}
\newunicodechar{Φ}{\ensuremath{\Phi}}
\newunicodechar{Π}{\ensuremath{\Pi}}
\newunicodechar{Θ}{\ensuremath{\Theta}}
\newunicodechar{Λ}{\ensuremath{\Lambda}}
% Yunon bo'lmagan, LEKIN xuddi shunday jimgina yo'qoladigan belgilar.
% Ro'yxat TAXMIN emas — har biri render sinovida tekshirilgan
% (`scratchpad/belgi_sinov.py`): `№`, `°`, `·`, `×`, `−`, `√`, `Å`,
% `℃`, `µ` normal chiqadi, quyidagilar esa YO'QOLADI.
% Eng muhimi `∙` (U+2219): u bu manbalarda ko'paytirish belgisi
% sifatida ishlatiladi (`1,6∙10^{-19}`) va 484 marta uchraydi —
% yo'qolganda son butunlay boshqa o'qiladi (`chizma-4` topdi).
\newunicodechar{∙}{\ensuremath{\cdot}}
\newunicodechar{⋅}{\ensuremath{\cdot}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≤}{\ensuremath{\leq}}
\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{ℰ}{\ensuremath{\mathcal{E}}}
\newunicodechar{ℓ}{\ensuremath{\ell}}
% Kirill KO'RINISHDOSH harflar — manbalarda lotin o'rniga tersa
% qo'yilgan. Ular ham yo'qoladi, shuning uchun lotinga bog'lanadi.
\newunicodechar{А}{A}
\newunicodechar{В}{B}
\newunicodechar{С}{C}
\newunicodechar{Е}{E}
\newunicodechar{М}{M}
\newunicodechar{Н}{H}
\newunicodechar{О}{O}
\newunicodechar{Р}{P}
\newunicodechar{Т}{T}
\newunicodechar{Х}{X}
\newunicodechar{К}{K}
\newunicodechar{а}{a}
\newunicodechar{е}{e}
\newunicodechar{о}{o}
\newunicodechar{р}{p}
\newunicodechar{с}{c}
\newunicodechar{х}{x}
"""


def preamble(subject_code: str | None = None) -> str:
    """Fanga mos preambula.

    MATEMATIKA O'ZGARMAYDI (foydalanuvchi talabi 2026-08-13): `'math'` va
    `'math_sert'` uchun natija yuqoridagi `PREAMBLE` konstantasi bilan
    **bayt-baytiga** bir xil. Shuning uchun fizika makroslari umumiy
    konstantaga QO'SHILMAYDI — ular faqat shu funksiya ichida, faqat fizika
    chaqiruvida qo'shiladi.

    Nega `\\input` emas: `_compile_pdf` vaqtinchalik papkada ishlaydi va
    `\\graphicspath` faqat GRAFIKAGA ta'sir qiladi, `\\input` ga emas —
    `\\input{materials/tikz/fizika.tex}` u yerdan topilmaydi. Shuning uchun
    fayl mazmuni o'qib preambulaga qo'shiladi.
    """
    if not subject_code or subject_code.startswith("math"):
        return PREAMBLE

    import subject as S  # kech import: `render` mustaqil ham ishlatiladi

    fanlar = {f.code: f for f in S.FANLAR.values()}
    # Papka nomi ham qabul qilinadi (`'fizika'` ~ `'physics'`): chaqiruvchilar
    # `subject.papka()` va `fan.code` ni oson chalkashtiradi va ilgari bunday
    # xato JIMGINA matematika preambulasiga qaytarardi — fizika savoli
    # `\shakl` siz render qilinib, «Undefined control sequence» berardi
    # yoki chizmasiz bosilardi.
    fanlar.update({f.papka: f for f in S.FANLAR.values()
                   if f.papka not in fanlar})
    fan = fanlar.get(subject_code)
    if fan is None:
        raise ValueError(
            f"Noma'lum subject_code: {subject_code!r}. "
            f"Mavjud: {sorted(fanlar)}")
    if not fan.tikz and not fan.paketlar and not fan.preambula_qoshimcha:
        return PREAMBLE

    bolaklar = ["\n".join(f"\\usepackage{{{p}}}" for p in fan.paketlar)]
    if fan.preambula_qoshimcha:
        bolaklar.append(fan.preambula_qoshimcha)
    # Yunon/kirill harf xaritasi — FAQAT fizika uchun.
    bolaklar.append(YUNON_XARITASI)
    if fan.tikz:
        # Uch qatlam, shu tartibda: umumiy (ranglar, \shakl) -> asosiy
        # (TikZ uslublari) -> fanga xos kutubxona. `fizika.tex` o'z izohida
        # aytadi: «asosiy.tex dan keyin yuklanadi (uslublar va ranglar
        # o'sha yerdan)» — shuning uchun tartib muhim.
        for nom in ("materials/tikz/umumiy.tex",
                    "materials/tikz/asosiy.tex",
                    fan.tikz):
            yol = S.ILDIZ / nom
            if yol.exists():
                bolaklar.append(yol.read_text(encoding="utf-8"))
    blok = "\n".join(x for x in bolaklar if x.strip())
    if not blok:
        return PREAMBLE
    return PREAMBLE.replace("\\begin{document}", blok + "\n\\begin{document}")


class RenderError(RuntimeError):
    """xelatex savolni kompilyatsiya qila olmadi."""


OVERFULL_TOLERANCE_PT = 1.0   # bundan kattasi chindan ko'rinadigan kesilish


def _detect_overflow(log_path: Path) -> bool:
    """xelatex logidan 'Overfull \\hbox' — mazmun chekkadan chiqib kesilganini topadi.

    Kichik (<1pt) toshib chiqishlar ko'zga ko'rinmaydi, ular e'tiborga olinmaydi.
    """
    if not log_path.exists():
        return False
    text = log_path.read_text(encoding="utf-8", errors="replace")
    for match in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)", text):
        if float(match.group(1)) > OVERFULL_TOLERANCE_PT:
            return True
    return False



# Bir vaqtda ishlaydigan `xelatex` soni. Ko'p agent parallel render
# chaqirganda MiKTeX va disk bo'g'iladi: 2026-08-16 da olti agent bir
# vaqtda chaqirib, bitta render 6 daqiqadan oshib ketdi va uchta agent
# «osilib qoldi» deb xato xulosa chiqardi. Navbat buni oldini oladi.
RENDER_PARALLEL = 2
# Bitta render uchun eng ko'p vaqt. Usiz osilgan `xelatex` cheksiz
# kutiladi va hech bir darvoza buni ushlamaydi.
RENDER_TIMEOUT = 300


@contextlib.contextmanager
def _render_navbati():
    """Jarayonlararo semafor: ayni paytda `RENDER_PARALLEL` ta render.

    Fayl qulflari bilan amalga oshiriladi (`O_CREAT | O_EXCL` — POSIX da
    ham, Windows da ham atomik). Egasi halok bo'lsa qulf eskiradi va
    keyingi chaqiruvchi uni oladi.
    """
    papka = Path(tempfile.gettempdir()) / "qbank_render_navbat"
    papka.mkdir(parents=True, exist_ok=True)
    boshlandi = time.monotonic()
    while True:
        for i in range(RENDER_PARALLEL):
            qulf = papka / f"slot{i}.lock"
            try:
                fd = os.open(str(qulf), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                try:
                    yield
                finally:
                    try:
                        qulf.unlink()
                    except OSError:
                        pass
                return
            except FileExistsError:
                try:
                    if time.time() - qulf.stat().st_mtime > RENDER_TIMEOUT * 2:
                        qulf.unlink()      # egasi halok bo'lgan
                except OSError:
                    pass
        if time.monotonic() - boshlandi > RENDER_TIMEOUT * 3:
            # Navbat bo'shamadi — to'sib turishdan ko'ra o'tkazib
            # yuborgan afzal: chaqiruvchi timeout bilan baribir himoyalangan.
            yield
            return
        time.sleep(0.5)



def _xelatex_ishga_tushir(workdir: Path):
    """`xelatex` ni QUVURSIZ ishga tushiradi va timeout bilan o'ldiradi.

    NEGA quvur yo'q: Windows'da `subprocess.run(timeout=...)` vaqti
    tugagach `kill()` chaqiradi, lekin keyin `communicate()` quvurni
    o'qishga kutadi va u YOPILMAYDI — natijada `xelatex` tirik qoladi,
    Python esa cheksiz osiladi. `tg-93` da olti jarayon 25 daqiqa shu
    holatda turdi va timeout umuman ishlamadi.

    Chiqish faylga yoziladi; xato tafsiloti baribir `q.log` dan olinadi.
    """
    # MiKTeX AVTOO'RNATISHI O'CHIRILADI. Preambulaga o'rnatilmagan paket
    # qo'shilsa, MiKTeX uni yuklab olishga urinadi, «administrator mode»
    # ni yoqadi va tarmoqni CHEKSIZ kutadi — render qotadi, xato
    # bermaydi. 2026-08-16 da men preambulaga `newunicodechar` qo'shdim
    # va olti agentning renderi 25 daqiqa muzladi (`tg-93` sababni
    # `kpsewhich.log` dan topdi). `MIKTEX_AUTOINSTALL=f` bilan yo'q
    # paket DARHOL xato beradi — qotish o'rniga ko'rinadigan nosozlik.
    muhit = dict(os.environ, MIKTEX_AUTOINSTALL="f")
    chiqish = workdir / "xelatex.out"
    with open(chiqish, "wb") as f:
        p = subprocess.Popen(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
             "q.tex"],
            cwd=workdir, stdout=f, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, env=muhit)
        try:
            p.wait(timeout=RENDER_TIMEOUT)
        except subprocess.TimeoutExpired:
            # Butun DARAXTNI o'ldiramiz: MiKTeX bola jarayon ochadi va
            # faqat otani o'ldirish yetmaydi.
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)],
                               capture_output=True)
            else:
                p.kill()
            try:
                p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                pass
            raise RenderError(
                f"xelatex {RENDER_TIMEOUT}s ichida tugamadi (o'ldirildi). "
                f"Bir vaqtda juda ko'p render ishlayotgan bo'lishi mumkin.")

    class _Natija:
        pass

    n = _Natija()
    n.returncode = p.returncode
    n.stdout = chiqish.read_text(encoding="utf-8", errors="replace")
    return n


def _compile_pdf(latex_body: str, workdir: Path,
                 subject_code: str | None = None) -> Path:
    tex_path = workdir / "q.tex"
    tex_path.write_text(preamble(subject_code) + latex_body + POSTAMBLE,
                        encoding="utf-8")

    # Bir vaqtda ishlaydigan `xelatex` soni CHEKLANADI. 2026-08-16 da
    # olti agent bir vaqtda render chaqirdi va bitta render 6 daqiqadan
    # oshib ketdi — deadlock emas, resurs bo'g'ilishi edi (C: diskida
    # 2,8 GB bo'sh joy). Agent uchun sekinlashuv va osilib qolish BIR XIL
    # ko'rinadi, shuning uchun ikkalasi ham to'sildi.
    with _render_navbati():
        proc = _xelatex_ishga_tushir(workdir)
    pdf_path = workdir / "q.pdf"
    if not pdf_path.exists():
        log = (workdir / "q.log")
        detail = ""
        if log.exists():
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
            detail = "\n".join(ln for ln in lines if ln.startswith("!"))[:500]
        raise RenderError(detail or proc.stdout[-500:])
    return pdf_path


def _pdf_to_image(pdf_path: Path) -> Image.Image:
    """Birinchi betni matn balandligiga qirqib, TARGET_WIDTH_PX enida rasm qiladi."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    # Chizilgan mazmun chegarasi — qolgan bo'sh joy kesiladi
    content = page.get_bbox() if hasattr(page, "get_bbox") else None
    clip = None
    if content is None:
        rect = page.rect
        y_max = rect.y0
        # Shtrixli bo'yash (`pattern=...`) qog'ozning eng pastki chekkasida ko'rinmas
        # kichik iz qoldiradi (shablon ta'rifi). Uni mazmun deb hisoblasak, rasm
        # butun 600 mm bo'ylab cho'ziladi. Haqiqiy savol bet oxiriga yetmaydi.
        bottom_edge = rect.y1 - 5
        for b in page.get_text("blocks"):          # matn bloklari
            y_max = max(y_max, b[3])
        for d in page.get_drawings():              # chiziqlar, TikZ
            if d["rect"].y1 >= bottom_edge:
                continue
            y_max = max(y_max, d["rect"].y1)
        for info in page.get_image_info():         # joylashtirilgan rasmlar
            y_max = max(y_max, info["bbox"][3])
        margin_pt = 4 * 72 / 25.4
        clip = fitz.Rect(rect.x0, rect.y0, rect.x1, min(rect.y1, y_max + margin_pt))

    zoom = TARGET_WIDTH_PX / (PAPER_WIDTH_MM * 72 / 25.4)
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    return img


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


DIAG_SHADE = 248   # markazdagi katta yozuv rangi (255 = ko'rinmas, 0 = qora)


def _watermark(img: Image.Image) -> Image.Image:
    """Markazda katta xira yozuv — MATN ORQASIDA; pastki o'ng burchakda kichik yozuv.

    "Orqada" effekti `darker` aralashtirish bilan olinadi: har piksel uchun eng
    to'q qiymat tanlanadi, shuning uchun qora matn watermark ustidan g'olib chiqadi,
    watermark esa faqat oq bo'sh joylarda ko'rinadi.
    """
    page = img.convert("RGB")
    w, h = page.size

    # Markazdagi katta yozuv alohida oq fonda tayyorlanadi
    diag_font = _load_font(max(48, w // 7))
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bbox = probe.textbbox((0, 0), WATERMARK_TEXT, font=diag_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    tile = Image.new("RGB", (tw + 40, th + 40), (255, 255, 255))
    ImageDraw.Draw(tile).text((20, 20 - bbox[1]), WATERMARK_TEXT,
                              font=diag_font, fill=(DIAG_SHADE,) * 3)
    tile = tile.rotate(30, expand=True, resample=Image.BICUBIC,
                      fillcolor=(255, 255, 255))

    backdrop = Image.new("RGB", (w, h), (255, 255, 255))
    backdrop.paste(tile, ((w - tile.width) // 2, (h - tile.height) // 2))
    page = ImageChops.darker(backdrop, page)

    # Pastki o'ng burchakda kichik yozuv (bo'sh joyda, matnga xalaqit bermaydi)
    corner_font = _load_font(max(16, w // 45))
    draw = ImageDraw.Draw(page)
    bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=corner_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = max(8, w // 90)
    draw.text((w - tw - pad, h - th - pad * 2), WATERMARK_TEXT,
              font=corner_font, fill=(150, 150, 150))

    return page


def render_question(latex_body: str, out_path: str | Path,
                    subject_code: str | None = None) -> dict:
    """LaTeX tanasini JPEG ga aylantiradi. Natija haqida ma'lumot qaytaradi.

    `subject_code` berilmasa yoki `'math*'` bo'lsa — bugungi xatti-harakat
    o'zgarmaydi. Fizika uchun `'physics'` uzatiladi va preambulaga
    `fizika.tex` + `circuitikz` qo'shiladi.
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        pdf_path = _compile_pdf(latex_body, workdir, subject_code)
        overflow = _detect_overflow(workdir / "q.log")
        img = _pdf_to_image(pdf_path)

    img = _watermark(img)
    img.save(out_path, "JPEG", quality=92, optimize=True)

    return {
        "path": str(out_path),
        "width": img.width,
        "height": img.height,
        "too_tall": img.height > MAX_HEIGHT_PX,
        "overflow": overflow,
        "bytes": out_path.stat().st_size,
    }


if __name__ == "__main__":
    import sys

    body = Path(sys.argv[1]).read_text(encoding="utf-8")
    print(render_question(body, sys.argv[2]))
