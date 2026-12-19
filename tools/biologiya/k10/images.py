# -*- coding: utf-8 -*-
"""Manba PDF'dan rasm ajratish (AI rasm YO'Q, label o'zgartirilmaydi).

1. P0 — rasmli rasmiy savollar: savol hududi sahifadan kesib olinadi
   (stem boshidan keyingi savol boshigacha, o'sha ustunda). Avto-kesim →
   EXTRACTED_REVIEW_REQUIRED.
2. Darsliklardagi ichki rasmlar (xref) — sha256 bilan, kichik bezaklar
   (< 60 px) tashlanadi; betdagi «N-rasm» izohlari yoziladi. Bir betda
   bitta rasm va bitta izoh bo'lsa izoh bog'lanadi (CAPTION_SINGLE_ON_PAGE),
   aks holda CAPTION_CANDIDATES (ko'rik kerak).
Fayllar: generated/biology/images/ (commit qilinmaydi).
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from tools.biologiya.overnight import manba as M

OUT = M.ILDIZ / "generated" / "biology" / "images"
CAPTION = re.compile(r"(?m)^\s*(\d{1,3})\s*[-–]\s*rasm\b\.?\s*(.{0,80})")


def crop_question(pdf: Path, page_no: int, stem: str, next_stem: str | None, qid: str) -> dict:
    import fitz
    OUT.mkdir(parents=True, exist_ok=True)
    d = fitz.open(str(pdf))
    try:
        pg = d[page_no - 1]
        w, h = pg.rect.width, pg.rect.height
        key = re.sub(r"\s+", " ", stem)[:28]
        hits = pg.search_for(key) or pg.search_for(key[:16])
        if not hits:
            return {"status": "IMAGE_MAPPING_PENDING", "note": "stem sahifada topilmadi"}
        r0 = hits[0]
        col0, col1 = (0, w / 2) if r0.x0 < w / 2 - 15 else (w / 2, w)
        y1 = h - 30
        if next_stem:
            nk = re.sub(r"\s+", " ", next_stem)[:28]
            for r in pg.search_for(nk) or pg.search_for(nk[:16]) or []:
                same_col = (r.x0 < w / 2 - 15) == (r0.x0 < w / 2 - 15)
                if same_col and r.y0 > r0.y0:
                    y1 = r.y0 - 4
                    break
        clip = fitz.Rect(col0 + 5, max(0, r0.y0 - 22), col1 - 5, y1)
        pix = pg.get_pixmap(dpi=200, clip=clip)
        data = pix.tobytes("png")
        sha = hashlib.sha256(data).hexdigest()
        fp = OUT / f"{qid}.png"
        fp.write_bytes(data)
        return {"status": "EXTRACTED_REVIEW_REQUIRED", "path": fp.relative_to(M.ILDIZ).as_posix(), "sha256": sha,
                "bbox": [round(clip.x0, 1), round(clip.y0, 1), round(clip.x1, 1), round(clip.y1, 1)],
                "note": "avto-kesim: savol hududi (rasm + matn), inson ko'rigi kerak"}
    finally:
        d.close()


def embedded_images(pdf: Path, source_id: str, min_px: int = 60) -> list[dict]:
    import fitz
    OUT.mkdir(parents=True, exist_ok=True)
    d = fitz.open(str(pdf))
    rows = []
    seen: dict[int, str] = {}
    try:
        for i in range(d.page_count):
            pg = d[i]
            text = pg.get_text()
            caps = [(m.group(1), m.group(2).strip()) for m in CAPTION.finditer(text)]
            imgs = []
            for info in pg.get_images(full=True):
                xref, w, h = info[0], info[2], info[3]
                if w < min_px or h < min_px:
                    continue
                imgs.append((xref, w, h))
            for k, (xref, w, h) in enumerate(imgs, 1):
                if xref in seen:
                    sha = seen[xref]
                    fp = OUT / source_id / f"{sha[:16]}.png"
                else:
                    try:
                        pix = fitz.Pixmap(d, xref)
                        if pix.n - pix.alpha >= 4:
                            pix = fitz.Pixmap(fitz.csRGB, pix)
                        data = pix.tobytes("png")
                    except Exception as e:                         # bitta rasm xatosi davom etadi
                        rows.append({"source_id": source_id, "page": i + 1, "xref": xref, "status": "EXTRACT_ERROR",
                                     "note": repr(e)[:120]})
                        continue
                    sha = hashlib.sha256(data).hexdigest()
                    seen[xref] = sha
                    fp = OUT / source_id / f"{sha[:16]}.png"
                    fp.parent.mkdir(parents=True, exist_ok=True)
                    if not fp.exists():
                        fp.write_bytes(data)
                if len(imgs) == 1 and len(caps) == 1:
                    cap, cst = f"{caps[0][0]}-rasm. {caps[0][1]}".strip(), "CAPTION_SINGLE_ON_PAGE"
                elif caps:
                    cap, cst = " | ".join(f"{a}-rasm" for a, _ in caps), "CAPTION_CANDIDATES"
                else:
                    cap, cst = "", "NO_CAPTION_ON_PAGE"
                rows.append({"source_id": source_id, "page": i + 1, "xref": xref, "width": w, "height": h,
                             "sha256": sha, "path": fp.relative_to(M.ILDIZ).as_posix(),
                             "caption": cap, "caption_numbers": " ".join(a for a, _ in caps),
                             "caption_status": cst, "status": "EXTRACTED_REVIEW_REQUIRED"})
    finally:
        d.close()
    return rows
