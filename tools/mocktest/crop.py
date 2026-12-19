# -*- coding: utf-8 -*-
"""Manba skrinshotidan faqat chizmani qirqib oladi (savol matni, A-D variantlari
va vodiy belgisisiz). docs/mocktest/Mocktest-matematika.md §7."""
import os, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from PIL import Image

ROOT = r"d:\soxb\testyangiloyiha"
OUT = os.path.join(ROOT, "mocktestlar", "matematika", "ms-m-01-poydevor", "rasm")
os.makedirs(OUT, exist_ok=True)

IMGS = {
    26: "Milliy_sertifikatda_tushgan_barcha_original_savollar_p6_23.jpg",
    27: "IDC_3-qism__0-101-betgacha__p48_36.jpg",
    38: "IDC_2_p244_25.jpg",
    39: "IDC_3-qism__206-308-betgacha__p55_31.jpg",
    41: "IDC_Geometriya_p378_36.jpg",
    45: "IDC_3-qism__309-383-betgacha__p65_96.jpg",
}
SRC = os.path.join(ROOT, "data", "qbank_v2_images", "matematika")

# Vodiy belgisi juda och kulrang — uni e'tiborga olmaslik uchun qat'iy chegara
THRESH = 150
GAP = 22          # shu qadar ketma-ket bo'sh qator = band chegarasi


def bands(im):
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    dark = []
    for y in range(h):
        cnt = 0
        for x in range(0, w, 2):          # har ikkinchi ustun — tezlik uchun
            if px[x, y] < THRESH:
                cnt += 1
        dark.append(cnt)
    out, start, blank = [], None, 0
    for y, d in enumerate(dark):
        if d > 0:
            if start is None:
                start = y
            blank = 0
        else:
            if start is not None:
                blank += 1
                if blank >= GAP:
                    out.append((start, y - blank))
                    start, blank = None, 0
    if start is not None:
        out.append((start, h - 1))
    return out, dark


PAD = 18
for n, fn in IMGS.items():
    im = Image.open(os.path.join(SRC, fn))
    bs, _ = bands(im)
    # eng baland band = chizma (matn qatorlari ~45px, chizma 340+px)
    a, b = max(bs, key=lambda t: t[1] - t[0])
    g = im.convert("L").crop((0, a, im.size[0], b + 1))
    cp = g.load()
    cw, ch = g.size
    xs = [x for x in range(cw) if any(cp[x, y] < THRESH for y in range(0, ch, 3))]
    x0, x1 = (min(xs), max(xs)) if xs else (0, cw - 1)
    box = (max(0, x0 - PAD), max(0, a - PAD),
           min(im.size[0], x1 + PAD + 1), min(im.size[1], b + PAD + 1))
    out = os.path.join(OUT, f"{n:02d}-chizma.png")
    im.crop(box).save(out)
    print(f"{n:>3}: {im.size} -> {im.crop(box).size}   band y={a}..{b}   {out}")
