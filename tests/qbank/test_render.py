"""Render zanjiri testlari: LaTeX -> JPEG + watermark.

Haqiqiy `xelatex` chaqiriladi — aynan shu zanjir sinovdan o'tishi kerak.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "qbank"))

import render as R  # noqa: E402

SIMPLE_BODY = r"""Hisoblang: $2 + 2$

\medskip
\begin{tabular}{@{}p{0.45\linewidth}p{0.45\linewidth}@{}}
A) $3$ & B) $4$
\end{tabular}
"""

BROKEN_BODY = r"""Hisoblang: $1+1$

\begin{tabular}{@{}ll@{}}
A) $2$ & B) $3$
"""  # tabular yopilmagan


def _non_white_pixels(path: Path) -> int:
    with Image.open(path) as img:
        gray = img.convert("L")
        return sum(1 for px in gray.getdata() if px < 250)


def test_render_produces_1080px_jpeg(tmp_path):
    """VC-001 / TEST-001: LaTeX tanasi 1080 px enli JPEG ga aylanadi."""
    out = tmp_path / "q.jpg"
    info = R.render_question(SIMPLE_BODY, out)

    assert out.exists()
    assert 1078 <= info["width"] <= 1082, info["width"]
    assert info["bytes"] > 0
    assert info["too_tall"] is False


def test_broken_latex_raises(tmp_path):
    """VC-002 / TEST-002: buzuq LaTeX jimgina o'tmaydi."""
    with pytest.raises(R.RenderError) as excinfo:
        R.render_question(BROKEN_BODY, tmp_path / "bad.jpg")

    assert str(excinfo.value).strip(), "xato xabari bo'sh bo'lmasligi kerak"
    assert not (tmp_path / "bad.jpg").exists()


def test_watermark_adds_ink(tmp_path, monkeypatch):
    """VC-003 / TEST-003: watermark chindan qo'yiladi."""
    with_wm = tmp_path / "with.jpg"
    R.render_question(SIMPLE_BODY, with_wm)

    monkeypatch.setattr(R, "_watermark", lambda img: img)
    without_wm = tmp_path / "without.jpg"
    R.render_question(SIMPLE_BODY, without_wm)

    assert _non_white_pixels(with_wm) > _non_white_pixels(without_wm)


def test_overflowing_content_is_flagged(tmp_path):
    """Chekkadan chiqib ketgan (kesilgan) mazmun jimgina o'tmasligi kerak."""
    wide = r"\[ \frac{1}{\cos x \cos 3x} + \frac{1}{\cos 3x \cos 5x} + \ldots + " \
           r"\frac{1}{\cos 2023x \cos 2025x} \]"
    info = R.render_question(wide, tmp_path / "wide.jpg")

    assert info["overflow"] is True


def test_long_uzbek_words_do_not_overflow(tmp_path):
    """Uzun o'zbek so'zlari (bo'g'inlarga bo'linmaydi) chekkadan chiqmasligi kerak."""
    body = ("To'g'ri burchakli parallelepipedning asosini tomonlari $12$ va $16$ ga teng. "
            "Parallelepiped diagonali uzunligi $25$ bo'lsa, uning diagonal kesim yuzini toping.")
    info = R.render_question(body, tmp_path / "long.jpg")

    assert info["overflow"] is False


def test_normal_content_not_flagged_as_overflow(tmp_path):
    """Oddiy savol overflow deb belgilanmasligi kerak."""
    info = R.render_question(SIMPLE_BODY, tmp_path / "ok.jpg")

    assert info["overflow"] is False


def test_cropped_figure_compiles(tmp_path):
    """VC-016 zaxira yo'li: kesilgan chizmali savol render bo'ladi."""
    from PIL import Image as PILImage

    fig = tmp_path / "fig.png"
    PILImage.new("RGB", (300, 200), (255, 255, 255)).save(fig)

    body = (
        "Chizmaga ko'ra yuzni toping.\n\n"
        "\\begin{center}\n"
        f"\\includegraphics[width=0.8\\linewidth]{{{fig.as_posix()}}}\n"
        "\\end{center}\n"
    )
    info = R.render_question(body, tmp_path / "withfig.jpg")

    assert info["bytes"] > 0
    # Rasm mazmun chegarasiga kirishi kerak — aks holda kesib tashlanadi
    assert info["height"] > 400, f"rasm kesib tashlangan (balandlik {info['height']})"


def test_pattern_fill_does_not_inflate_height(tmp_path):
    """Shtrixli bo'yash (bo'yalgan soha savollari) rasm balandligini shishirmasligi kerak."""
    body = (
        "Bo'yalgan sohaning yuzini toping.\n\n"
        "\\begin{center}\n\\begin{tikzpicture}[scale=0.7]\n"
        "\\fill[pattern=north east lines, pattern color=black!55] "
        "(0,0) -- (3,0) -- (1.5,2.6) -- cycle;\n"
        "\\draw[very thick] (0,0) -- (3,0) -- (1.5,2.6) -- cycle;\n"
        "\\end{tikzpicture}\n\\end{center}\n"
    )
    info = R.render_question(body, tmp_path / "shaded.jpg")

    assert info["height"] < 900, f"balandlik shishib ketgan ({info['height']}px)"
    assert info["too_tall"] is False


def test_tall_question_flagged(tmp_path):
    """VC-004 / TEST-004: juda baland savol belgilanadi."""
    long_body = "\n\n".join([r"Bu juda uzun savol matni $x^2 + y^2 = z^2$ bo'ladi."] * 60)
    info = R.render_question(long_body, tmp_path / "tall.jpg")

    assert info["height"] > R.MAX_HEIGHT_PX
    assert info["too_tall"] is True
