# -*- coding: utf-8 -*-
"""Skan darsliklarni RapidOCR bilan o'qiydi — natija faqat OCR_DRAFT.

    python -m tools.biologiya.k10.ocr_run drs06a drs08a

Manba PDF faqat o'qiladi. Natija: generated/biology/ocr/<kod>/pNNN.json
(bet rasmi saqlanmaydi — kerak bo'lsa PDF'dan qayta render qilinadi).
Mavjud pNNN.json o'tkazib yuboriladi (checkpoint / resume).
Tuzatish QILINMAYDI: matn OCR qanday bergan bo'lsa shunday.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

from tools.biologiya.overnight import manba as M

OUT = M.ILDIZ / "generated" / "biology" / "ocr"
DPI = 200


def run(kod: str, reverse: bool = False) -> dict:
    import fitz
    import numpy as np
    from rapidocr_onnxruntime import RapidOCR
    src = M.manba_ildizi()
    pdf = src / (kod if kod.endswith(".pdf") else f"01_pdf/{kod}.pdf")
    kod = Path(kod).stem
    d = fitz.open(str(pdf))
    eng = RapidOCR()
    out = OUT / kod
    out.mkdir(parents=True, exist_ok=True)
    stat = {"kod": kod, "pages": d.page_count, "done": 0, "skipped": 0, "errors": []}
    for i in (range(d.page_count - 1, -1, -1) if reverse else range(d.page_count)):
        p = out / f"p{i + 1:03d}.json"
        if p.exists():
            stat["skipped"] += 1
            continue
        t0 = time.time()
        try:
            pix = d[i].get_pixmap(dpi=DPI)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
            if pix.n == 4:
                img = img[:, :, :3]
            res, _ = eng(img)
            bloklar = []
            for k, (box, txt, conf) in enumerate(res or [], 1):
                bloklar.append({"no": k, "quti": [[float(a), float(b)] for a, b in box],
                                "ocr_text": txt, "ishonch": round(float(conf), 3)})
            rec = {"kitob": kod, "pdf_bet": i + 1, "dpi": DPI, "width": pix.width, "height": pix.height,
                   "ocr_status": "OCR_DRAFT", "engine": "rapidocr_onnxruntime",
                   "seconds": round(time.time() - t0, 1), "bloklar": bloklar}
            tmp = p.with_suffix(".tmp")
            tmp.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
            tmp.replace(p)
            stat["done"] += 1
        except Exception as e:          # bitta bet butun ishni to'xtatmaydi
            stat["errors"].append({"page": i + 1, "error": repr(e), "tb": traceback.format_exc()[-400:]})
        print(f"{kod} p{i + 1}/{d.page_count} {time.time() - t0:.1f}s", flush=True)
    d.close()
    (OUT / f"{kod}_run{'_rev' if reverse else ''}.json").write_text(json.dumps(stat, ensure_ascii=False, indent=1), encoding="utf-8")
    return stat


if __name__ == "__main__":
    rev = "--reverse" in sys.argv
    for k in [a for a in sys.argv[1:] if not a.startswith("--")]:
        print(run(k, reverse=rev))
