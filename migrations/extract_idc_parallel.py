"""IDC rasm-kesish — PARALLEL (6 jarayon). Bir necha barobar tez.

Har jarayon o'z OCR nusxasi bilan alohida sahifalar to'plamini qayta ishlaydi va
o'z natija faylini yozadi; oxirida hammasi birlashtiriladi.

    venv/Scripts/python.exe -m migrations.extract_idc_parallel
    venv/Scripts/python.exe -m migrations.extract_idc_parallel --workers 4
"""
import glob
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fitz

from migrations.extract_idc_images import (
    FOLDER, IMG_DIR, OUT, process_page, idc_files,
)

PART_DIR = os.path.join("migrations", "_idc_parts")


def _worker(args):
    """Bitta jarayon: berilgan sahifalarni qayta ishlaydi."""
    fp, pages, wid = args
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    fname = os.path.basename(fp)
    part = os.path.join(PART_DIR, f"w{wid}.jsonl")
    doc = fitz.open(fp)
    saved = 0
    with open(part, "a", encoding="utf-8") as out_f:
        for p in pages:
            try:
                saved += process_page(ocr, doc, p, fname, out_f, IMG_DIR)
            except Exception:
                pass
            out_f.flush()
    doc.close()
    return fname, len(pages), saved


def main():
    workers = 6
    if "--workers" in sys.argv:
        try:
            workers = int(sys.argv[sys.argv.index("--workers") + 1])
        except Exception:
            pass

    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(PART_DIR, exist_ok=True)
    for f in glob.glob(os.path.join(PART_DIR, "*.jsonl")):
        os.remove(f)

    files = idc_files()
    if not files:
        print("IDC fayllari topilmadi."); sys.exit(1)

    # Har fayl sahifalarini jarayonlar orasida bo'lamiz
    jobs = []
    total_pages = 0
    for fp in files:
        d = fitz.open(fp); n = d.page_count; d.close()
        total_pages += n
        for w in range(workers):
            pages = list(range(w, n, workers))
            if pages:
                jobs.append((fp, pages, w))
    print(f"Fayllar: {len(files)} | sahifalar: {total_pages} | jarayonlar: {workers}")

    t0 = time.time()
    done_pages = total_q = 0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_worker, j) for j in jobs]
        for fut in as_completed(futs):
            try:
                fname, npages, saved = fut.result()
            except Exception as e:
                print(f"  ! jarayon xatosi: {type(e).__name__}"); continue
            done_pages += npages; total_q += saved
            el = time.time() - t0
            pps = done_pages / el if el else 0
            eta = (total_pages - done_pages) / pps / 60 if pps else 0
            print(f"  {done_pages}/{total_pages} sahifa · {total_q} masala · "
                  f"{pps*60:.0f} sah/daq · qoldi ~{eta:.0f} daq")

    # Bo'laklarni birlashtiramiz
    seen = set(); merged = 0
    with open(OUT, "w", encoding="utf-8") as out_f:
        for part in sorted(glob.glob(os.path.join(PART_DIR, "*.jsonl"))):
            with open(part, encoding="utf-8") as f:
                for line in f:
                    try:
                        d = json.loads(line)
                    except Exception:
                        continue
                    k = (d.get("file"), d.get("page"), d.get("image"))
                    if k in seen:
                        continue
                    seen.add(k)
                    out_f.write(line); merged += 1
    print(f"\nTayyor: {merged} masala → {OUT}")
    print(f"Rasmlar: {IMG_DIR} ({len(os.listdir(IMG_DIR))} fayl)")
    print(f"Vaqt: {(time.time()-t0)/60:.1f} daqiqa")


if __name__ == "__main__":
    main()
