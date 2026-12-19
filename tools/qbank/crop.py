"""Zaxira yo'l: skan betdan chizmani kesib olish va manba watermarkini tozalash.

Asosiy yo'l — chizmani TikZ da qayta chizish (`figure_kind='tikz'`). Bu modul faqat
qayta chizish vizual QC dan o'tmaganda ishlatiladi (`figure_kind='cropped'`).

Tozalash mantiqi: skan betlardagi watermark odatda och kulrang bo'ladi, chizma esa
qora. `CLEAN_THRESHOLD` dan och piksellar oqartiriladi — chizma tegilmaydi.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

CLEAN_THRESHOLD = 165   # bundan och piksellar oq qilinadi (0=qora, 255=oq)


def crop_figure(page_path: str | Path, box: tuple[int, int, int, int],
                out_path: str | Path, clean: bool = True) -> Path:
    """Bet rasmidan `box` (left, top, right, bottom) sohasini kesib oladi.

    `clean=True` bo'lsa manba watermarki oqartiriladi.
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(page_path) as page:
        figure = page.convert("RGB").crop(box)

    if clean:
        figure = _whiten_light_pixels(figure)

    figure.save(out_path)
    return out_path


def _whiten_light_pixels(img: Image.Image) -> Image.Image:
    """Och (watermark) piksellarni oq qiladi, to'q (chizma) piksellarni saqlaydi."""
    data = np.array(img)
    luminance = np.array(img.convert("L"))
    data[luminance > CLEAN_THRESHOLD] = 255
    return Image.fromarray(data)


def latex_include(image_path: str | Path, width_ratio: float = 0.8) -> str:
    """Kesimni savol LaTeX tanasiga qo'yish uchun blok qaytaradi."""
    posix = Path(image_path).as_posix()
    return (
        "\\begin{center}\n"
        f"\\includegraphics[width={width_ratio}\\linewidth]{{{posix}}}\n"
        "\\end{center}\n"
    )
