# -*- coding: utf-8 -*-
"""Media QA: savol matnidagi «N-rasm» havolasi → manba betidagi izoh → o'sha rasm hududi kesimi.

Rasm chizilmaydi, o'zgartirilmaydi: PDF sahifaning izoh ustidagi rasm bloki (yoki izohga eng yaqin
rasm bloki) 2x o'lchamda kesib olinadi. Natija — IMAGE_EXTRACTED_BY_CAPTION (bet, izoh satri,
blok bbox dalili bilan). Fayllar generated/biology/final/images/ (commit qilinmaydi).
"""
from __future__ import annotations

import hashlib
import re
from functools import lru_cache

from tools.biologiya.final import pages as P

OUT = P.CACHE / "images"
REF = re.compile(r"(\d{1,3})\s*[-–]\s*rasm", re.I)
CAP = re.compile(r"^\s*(\d{1,3})\s*[-–]\s*r\s*a\s*s\s*m\b", re.I)


@lru_cache(maxsize=None)
def _doc(kod):
    import fitz
    return fitz.open(str(P.book_path(kod)))


def refs(text: str) -> list[str]:
    return REF.findall(text or "")


def find_caption(kod: str, page: int, n: str, span: int = 6):
    """«n-rasm» izohini savol betidan orqaga qarab qidiradi (rasm odatda § matnida, savoldan oldin)."""
    import fitz
    d = _doc(kod)
    order = [page] + [page - k for k in range(1, span + 1)] + [page + 1]
    for pg in order:
        if not (1 <= pg <= d.page_count):
            continue
        for b in d[pg - 1].get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
            for ln in b.get("lines", []):
                t = "".join(s["text"] for s in ln["spans"]).strip()
                m = CAP.match(t)
                if m and m.group(1) == n:
                    return pg, fitz.Rect(ln["bbox"]), t
    return None


def crop_by_caption(kod: str, page: int, n: str, qid: str, suffix: str = "") -> dict:
    import fitz
    hit = find_caption(kod, page, n)
    if not hit:
        return {"status": "IMAGE_MISSING", "evidence": f"{n}-rasm izohi {kod} p{page - 6}..p{page + 1} da topilmadi"}
    pg, cap, capt = hit
    p = _doc(kod)[pg - 1]
    imgs = []
    for info in p.get_image_info():
        r = fitz.Rect(info["bbox"])
        if r.width < 60 or r.height < 40:
            continue
        imgs.append(r)
    draw = [fitz.Rect(x["rect"]) for x in p.get_drawings() if fitz.Rect(x["rect"]).width > 40]
    cands = imgs or []
    above = [r for r in cands if r.y1 <= cap.y0 + 8 and abs((r.x0 + r.x1) / 2 - (cap.x0 + cap.x1) / 2) < p.rect.width / 2]
    pick = None
    if above:
        pick = min(above, key=lambda r: cap.y0 - r.y1)
    elif len(cands) == 1:
        pick = cands[0]
    elif draw:
        # vektor chizma: izoh ustidagi chiziqlar birlashmasi
        near = [r for r in draw if r.y1 <= cap.y0 + 8 and cap.y0 - r.y1 < 260]
        if near:
            pick = near[0]
            for r in near[1:]:
                pick |= r
    if pick is None:
        return {"status": "IMAGE_MAPPING_PENDING",
                "evidence": f"{kod} p{pg}: izoh «{capt[:40]}» topildi, lekin rasm bloki aniqlanmadi"}
    clip = fitz.Rect(pick.x0 - 4, pick.y0 - 4, pick.x1 + 4, cap.y1 + 4) & p.rect
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{qid}{suffix}.png"
    pix = p.get_pixmap(clip=clip, matrix=fitz.Matrix(2, 2))
    pix.save(str(path))
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"status": "IMAGE_EXTRACTED_BY_CAPTION", "path": str(path.relative_to(P.X.GEN.parents[1])).replace("\\", "/"),
            "sha256": sha, "page": pg,
            "evidence": f"{kod} p{pg}: izoh «{capt[:50]}» bbox={tuple(round(v) for v in cap)}; "
                        f"rasm bbox={tuple(round(v) for v in pick)}"}


def crop_without_answer(pdf: str, page: int, stem: str, qid: str) -> dict:
    """Test to'plami kesimi: savol boshidan «A)» variantigacha — variantlar (qalin to'g'ri javob bilan),
    «To'g'ri javob» va yechim matni kesimga kirmaydi (javob sizib chiqmasin)."""
    import fitz
    d = fitz.open(pdf)
    try:
        p = d[page - 1]
        key = re.sub(r"\s+", " ", stem).strip()[:24]
        hits = p.search_for(key) or p.search_for(key[:14])
        if not hits:
            return {"status": "IMAGE_MAPPING_PENDING", "evidence": "savol matni sahifada topilmadi"}
        r0 = hits[0]
        w = p.rect.width
        c0, c1 = (0, w / 2) if r0.x0 < w / 2 - 15 else (w / 2, w)
        lines = []
        for b in p.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
            for ln in b.get("lines", []):
                t = "".join(s["text"] for s in ln["spans"]).strip()
                x0, y0, x1, y1 = ln["bbox"]
                if t and y0 > r0.y0 and c0 - 5 <= x0 < c1:
                    lines.append((y0, x0, y1, t))
        lines.sort()
        # variantlar matn sifatida beriladi: kesim «A)» satridan OLDIN tugaydi — to'g'ri javob qalin
        # shrift bilan ajratilgan bo'lishi mumkin, u kesimga tushmasin
        aline = next((l for l in lines if re.match(r"^\s*A\s*\)", l[3])), None)
        if not aline:
            return {"status": "IMAGE_MAPPING_PENDING", "evidence": "A) varianti topilmadi"}
        y_end = aline[0] - 12
        dline = aline
        clip = fitz.Rect(c0 + 2, r0.y0 - 24, c1 - 2, y_end + 4) & p.rect
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{qid}_noopt.png"
        p.get_pixmap(clip=clip, matrix=fitz.Matrix(2, 2)).save(str(path))
        return {"status": "IMAGE_EXTRACTED_REVIEW_REQUIRED",
                "path": str(path.relative_to(P.X.GEN.parents[1])).replace("\\", "/"),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "evidence": f"p{page}: savol y={round(r0.y0)} … «A)» satridan oldin y={round(y_end)} (variantlar kesimga kirmaydi); ustun x={round(c0)}–{round(c1)}"}
    finally:
        d.close()
