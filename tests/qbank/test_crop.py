"""Zaxira yo'l: skan betdan chizmani kesib olish va manba watermarkini tozalash."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "qbank"))

import crop as C  # noqa: E402


def _page_with_figure_and_watermark(path: Path) -> None:
    """Oq bet: qora chizma + och kulrang watermark izi."""
    img = Image.new("RGB", (800, 1000), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.text((100, 500), "WATERMARK IZI", fill=(220, 220, 220))
    draw.rectangle([200, 200, 500, 400], outline=(0, 0, 0), width=3)
    img.save(path)


def test_crop_extracts_requested_region(tmp_path):
    """VC-016: berilgan to'rtburchak kesib olinadi."""
    page = tmp_path / "page.png"
    _page_with_figure_and_watermark(page)

    out = C.crop_figure(page, (180, 180, 520, 420), tmp_path / "fig.png")

    with Image.open(out) as img:
        assert img.width == 340
        assert img.height == 240


def test_crop_removes_source_watermark(tmp_path):
    """VC-016: och kulrang watermark izi oqartiriladi, qora chizma qoladi."""
    page = tmp_path / "page.png"
    _page_with_figure_and_watermark(page)

    dirty = C.crop_figure(page, (0, 450, 800, 550), tmp_path / "dirty.png", clean=False)
    clean = C.crop_figure(page, (0, 450, 800, 550), tmp_path / "clean.png", clean=True)

    assert _gray_pixels(dirty) > 0, "sinov beti watermarksiz — test ma'nosiz"
    assert _gray_pixels(clean) == 0

    figure = C.crop_figure(page, (180, 180, 520, 420), tmp_path / "fig.png", clean=True)
    assert _dark_pixels(figure) > 0, "qora chizma tozalashda yo'qolmasligi kerak"


def _gray_pixels(path: Path) -> int:
    with Image.open(path) as img:
        return sum(1 for px in img.convert("L").getdata() if 170 < px < 250)


def _dark_pixels(path: Path) -> int:
    with Image.open(path) as img:
        return sum(1 for px in img.convert("L").getdata() if px < 100)
