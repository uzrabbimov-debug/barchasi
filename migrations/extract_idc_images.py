"""IDC (skan) kitoblardan masalalarni RASM ko'rinishida ajratish.

Muhim: matn OCR faqat MOSLASH uchun ishlatiladi (daraja/kasr buzilishi muhim emas),
mutaxassisga esa kitobning ORIGINAL kesilgan rasmi yuboriladi — matematika buzilmaydi.

Kitob tuzilishi: "56-65. Ifodaning oxirgi raqamini toping." degan sarlavha, so'ng
raqamlangan masalalar (56, 57, ...). Sarlavha-ko'rsatma raqam oralig'i bo'yicha bog'lanadi.

    venv/Scripts/python.exe -m migrations.extract_idc_images --test     # 6 sahifa
    venv/Scripts/python.exe -m migrations.extract_idc_images            # hammasi
"""
import glob
import io
import json
import os
import re
import sys

import fitz
import numpy as np
from PIL import Image

FOLDER = "mavzularboyicha"
IMG_DIR = os.path.join("data", "idc_images")
OUT = os.path.join("migrations", "idc_images.jsonl")
DPI = 150          # kesiladigan rasm sifati (mutaxassis ko'radi)
OCR_DPI = 100      # OCR sifati — past bo'lsa ham yetarli, ~2x tez
JPEG_Q = 78

HEADER_RE = re.compile(r"^\s*(\d{1,4})\s*[-–—]\s*(\d{1,4})\s*[.．]\s*(.{6,})")
NUM_RE = re.compile(r"^\d{1,4}$")
# Ko'rsatma sarlavhasi: raqamsiz, buyruq fe'li bilan (toping, hisoblang, yeching...)
INSTR_RE = re.compile(
    r"(top[ib]|hisobl|yech|soddalash|isbotl|ko'rsat|korsat|ayting|aniqla|"
    r"tuz[ib]|solishtir|ajrat|keltir|almashtir|bajar)", re.I)


def idc_files():
    pats = ["IDC - 1.pdf", "IDC 2.pdf", "IDC Geometriya.pdf", "IDC STEREOMETRIYA.pdf"]
    files = [os.path.join(FOLDER, p) for p in pats if os.path.exists(os.path.join(FOLDER, p))]
    files += sorted(glob.glob(os.path.join(FOLDER, "IDC 3-qism*.pdf")))
    return files


def trim(img: Image.Image, pad: int = 8) -> Image.Image:
    """Atrofdagi bo'sh joyni kesadi (skan kulrang fonini ham hisobga oladi)."""
    arr = np.array(img.convert("L"))
    dark = arr < 160                      # faqat aniq qora matn (skan shovqini emas)
    # har qator/ustunda kamida 5 ta qora piksel bo'lsa — matn bor deb hisoblaymiz
    row_has = dark.sum(axis=1) >= 5
    col_has = dark.sum(axis=0) >= 5
    if not row_has.any() or not col_has.any():
        return img
    ys = np.where(row_has)[0]
    xs = np.where(col_has)[0]
    y0, y1 = max(0, ys.min() - pad), min(img.height, ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(img.width, xs.max() + pad + 1)
    return img.crop((x0, y0, x1, y1))


def page_items(ocr, img):
    """OCR → (col, y0, y1, x0, x1, text) ro'yxati."""
    res, _ = ocr(np.array(img))
    W = img.width
    items = []
    for box, txt, score in (res or []):
        xs = [p[0] for p in box]; ys = [p[1] for p in box]
        # col keyin dinamik aniqlanadi; hozircha markaz x saqlaymiz
        items.append([0, min(ys), max(ys), min(xs), max(xs), txt.strip()])
    return items


def detect_columns(img: Image.Image, margin: int = 14):
    """Sahifadagi ustunlarni DINAMIK aniqlaydi (1, 2 yoki undan ko'p).

    Vertikal bo'sh "gutter"lar bo'yicha bo'ladi. Bir ustunli sahifada butun kenglik
    qaytadi (keng tenglama kesilmaydi); ikki ustunlida — ikkita diapazon.
    """
    W, H = img.size
    arr = np.array(img.convert("L"))
    ink = (arr < 160).sum(axis=0)              # har ustunda qora piksel soni
    thr = H * 0.012                            # bo'sh ustun chegarasi
    gw = max(10, int(W * 0.035))               # gutter eng kam kengligi

    # (a) VERTIKAL CHIZIQ ajratgichlari — balandligi H ning >45% i bo'lgan tor ustunlar
    line_x = [xi for xi in range(margin, W - margin) if ink[xi] > H * 0.45]
    dividers = []
    if line_x:
        grp = [line_x[0]]
        for xi in line_x[1:]:
            if xi - grp[-1] <= 4:
                grp.append(xi)
            else:
                dividers.append(int(sum(grp) / len(grp))); grp = [xi]
        dividers.append(int(sum(grp) / len(grp)))
    # chetdagi ramka chiziqlarini tashlab, ichkilarini olamiz
    dividers = [x for x in dividers if W * 0.2 < x < W * 0.8]

    # (b) BO'SH gutterlar
    gutters = []
    run_start = None
    for xi in range(margin, W - margin):
        if ink[xi] < thr:
            if run_start is None:
                run_start = xi
        else:
            if run_start is not None and xi - run_start >= gw:
                gutters.append((run_start, xi))
            run_start = None
    if run_start is not None and (W - margin) - run_start >= gw:
        gutters.append((run_start, W - margin))

    bounds = [margin]
    for g0, g1 in gutters:
        bounds += [g0, g1]
    # chiziq ajratgichlarni ham chegara sifatida qo'shamiz (chiziqning ikki yonidan)
    for dx in dividers:
        bounds += [dx - 3, dx + 3]
    bounds.append(W - margin)
    bounds.sort()
    cols = []
    for i in range(0, len(bounds) - 1, 2):
        a, b = bounds[i], bounds[i + 1]
        if b - a >= W * 0.15:                  # juda tor bo'laklar — shovqin
            cols.append((int(a), int(b)))
    return cols or [(margin, W - margin)]


def is_answer_page(items, H) -> bool:
    """JAVOBLAR (kalit) sahifasimi? Bunday sahifalar masala emas — o'tkaziladi."""
    top = " ".join(t[5] for t in items if t[1] < H * 0.22).upper()
    if "JAVOB" in top:
        return True
    # ko'p qisqa "raqam." yozuvlari (4 ustunli kalit) — junk
    shortnum = sum(1 for t in items if NUM_RE.match(t[5]))
    return shortnum > 40 and shortnum > len(items) * 0.35


def ink_bands(img: Image.Image, x0: int, x1: int, gap: int = 16, min_h: int = 26):
    """Ustun ichida oq bo'shliqlar bo'yicha "siyoh bandlari"ni ajratadi.

    Har band — bitta masala (yoki sarlavha). Raqam OCRга tayanmaydi, shuning uchun
    OCR raqamni o'qiy olmasa ham masalalar to'g'ri bo'linadi.
    """
    arr = np.array(img.convert("L").crop((x0, 0, x1, img.height)))
    rows = (arr < 235).sum(axis=1)          # har qatordagi siyoh piksellari
    ink = rows > 2
    bands, start = [], None
    blank = 0
    for y, has in enumerate(ink):
        if has:
            if start is None:
                start = y
            blank = 0
        else:
            if start is not None:
                blank += 1
                if blank >= gap:
                    end = y - blank
                    if end - start >= min_h:
                        bands.append((start, end))
                    start, blank = None, 0
    if start is not None and img.height - start >= min_h:
        bands.append((start, img.height))
    return bands


def process_page(ocr, doc, pno, fname, out_f, img_dir):
    # OCR — past sifatda (tez), KESISH — yuqori sifatda (rasm chiroyli qolishi uchun)
    lo = doc[pno].get_pixmap(dpi=OCR_DPI)
    img = Image.open(io.BytesIO(lo.tobytes("png"))).convert("RGB")   # aniqlash uchun
    W, H = img.size
    items = page_items(ocr, img)
    if not items:
        return 0
    scale = DPI / OCR_DPI
    hi = doc[pno].get_pixmap(dpi=DPI)
    img_hi = Image.open(io.BytesIO(hi.tobytes("png"))).convert("RGB")  # kesish uchun

    # 0) JAVOBLAR (kalit) sahifasini butunlay o'tkazamiz
    if is_answer_page(items, H):
        return 0

    # Har blokni DINAMIK aniqlangan ustunga biriktiramiz
    columns = detect_columns(img)
    def col_of(t):
        cx = (t[3] + t[4]) / 2
        for ci, (a, b) in enumerate(columns):
            if a - 4 <= cx <= b + 4:
                return ci
        return 0
    for t in items:
        t[0] = col_of(t)

    # 1) sarlavha-ko'rsatmalar: "56-65. Ifodaning oxirgi raqamini toping."
    headers = []   # (start, end, instruction)
    for col, y0, y1, x0, x1, txt in items:
        m = HEADER_RE.match(txt)
        if m:
            try:
                a, b = int(m.group(1)), int(m.group(2))
                if 0 < a < b and b - a < 200:
                    headers.append((a, b, m.group(3).strip()))
            except ValueError:
                pass

    # Oddiy ko'rsatma sarlavhalari (raqamsiz, buyruq fe'li bilan) — (col, y, matn)
    instr_lines = []
    for t in items:
        txt = t[5]
        if NUM_RE.match(txt) or HEADER_RE.match(txt):
            continue
        if 6 <= len(txt) <= 90 and INSTR_RE.search(txt) and not re.search(r"=|·|\^", txt):
            instr_lines.append((t[0], t[1], re.sub(r"^\s*[\d.\-–]+\s*", "", txt).strip()))

    def nearest_instr(col, y):
        # shu ustunda, y dan YUQORIDAGI eng yaqin ko'rsatma
        best = None
        for c, iy, itx in instr_lines:
            if c == col and iy <= y and (best is None or iy > best[0]):
                if y - iy < 400:            # juda uzoq bo'lmasin
                    best = (iy, itx)
        return best[1] if best else ""

    saved = 0
    for col, (cx0, cx1) in enumerate(columns):
        # Ustundagi RAQAM MARKERLARI (har masala boshi) — y bo'yicha tartiblangan
        marks = sorted(
            [(t[1], t[2], t[5]) for t in items if t[0] == col and NUM_RE.match(t[5])]
        )
        if not marks:
            continue

        for i, (my0, my1, num) in enumerate(marks):
            # Masala: shu markerdan KEYINGI markergacha bo'lgan OCR bloklari
            nxt_mark = marks[i + 1][0] if i + 1 < len(marks) else H
            # shu masalaga tegishli matn bloklari (marker bilan keyingi marker orasida)
            own = [t for t in items if t[0] == col and my0 - 4 <= t[1] < nxt_mark - 2]
            own.sort(key=lambda t: t[1])
            # Matn ichidagi KATTA vertikal bo'shliqda to'xtaymiz (marker o'tkazib yuborilgan bo'lsa ham).
            # Odatiy qatorlar orasi ~25px; masala orasidagi tanaffus kattaroq (~34px+).
            GAP = 34
            cut = None
            prev_bot = None
            for t in own:
                if prev_bot is not None and t[1] - prev_bot > GAP:
                    cut = prev_bot
                    break
                prev_bot = t[2]
            kept = [t for t in own if cut is None or t[1] <= cut]
            body_items = [t for t in kept if not NUM_RE.match(t[5])]
            if not body_items:
                continue
            top = max(0, int(min(t[1] for t in kept)) - 8)
            bot = min(H, int(max(t[2] for t in body_items)) + 10)
            if bot - top < 20:
                continue

            body = re.sub(r"\s+", " ", " ".join(t[5] for t in body_items)).strip()

            # Filtrlar: sarlavha/mundarija/futer/matn sahifasini tashlaymiz
            low = body.lower()
            if HEADER_RE.match(body) or len(body) < 6:
                continue
            if any(k in low for k in ("intelligence", "idcuz", "t.me", "qr code",
                                      "skanerlang", "idcuzbot", "development center",
                                      "suratga olib", "undarij")):
                continue
            if not re.search(r"[\d+\-=·:/√^()]", body):
                continue
            if body.count(".") > 12:
                continue
            # yetarli matematik mazmun: kamida 2 raqam YOKI amal belgisi
            if len(re.findall(r"[0-9]", body)) < 2 and not re.search(r"[+\-·=/√^]", body):
                continue

            try:
                n = int(num)
            except ValueError:
                n = None
            instr = ""
            if n is not None:
                for a, b, ins in headers:
                    if a <= n <= b:
                        instr = ins; break
            if not instr:                       # raqamli sarlavha yo'q — oddiy ko'rsatma
                instr = nearest_instr(col, my0)
            text = (instr + " | " + body).strip(" |") if instr else body
            if len(text) < 6:
                continue

            hx0, hx1 = int(cx0 * scale), int(cx1 * scale)
            hy0, hy1 = int(top * scale), int(min(H, bot) * scale)
            crop = trim(img_hi.crop((hx0, hy0, min(img_hi.width, hx1), min(img_hi.height, hy1))))
            if crop.width < 40 or crop.height < 22:
                continue

            rel = f"{os.path.splitext(fname)[0][:24].replace(' ', '_')}_p{pno}_{num}.jpg"
            crop.save(os.path.join(img_dir, rel), "JPEG", quality=JPEG_Q, optimize=True)
            out_f.write(json.dumps({
                "file": fname, "page": pno, "number": num,
                "instruction": instr, "ocr_text": body, "text": text, "image": rel,
            }, ensure_ascii=False) + "\n")
            saved += 1
    return saved


def main():
    test = "--test" in sys.argv
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    os.makedirs(IMG_DIR, exist_ok=True)
    files = idc_files()
    if not files:
        print("IDC fayllari topilmadi."); sys.exit(1)

    total = 0
    mode = "w" if test else ("a" if os.path.exists(OUT) else "w")
    done = set()
    if mode == "a":
        with open(OUT, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line); done.add((d["file"], d["page"]))
                except Exception:
                    pass

    with open(OUT, mode, encoding="utf-8") as out_f:
        for fp in files:
            fname = os.path.basename(fp)
            doc = fitz.open(fp)
            pages = range(min(6, doc.page_count)) if test else range(doc.page_count)
            todo = [p for p in pages if (fname, p) not in done]
            if not todo:
                doc.close(); continue
            print(f"{fname}: {len(todo)} sahifa")
            for k, p in enumerate(todo):
                try:
                    total += process_page(ocr, doc, p, fname, out_f, IMG_DIR)
                except Exception as e:
                    print(f"  ! s.{p}: {type(e).__name__}")
                if k % 10 == 0:
                    out_f.flush()
                    print(f"   s.{p} · jami {total} masala", end="\r")
            doc.close()
            print(f"   tugadi · jami {total} masala")
            if test:
                break
    print(f"\nTayyor: {total} masala → {OUT}\nRasmlar: {IMG_DIR}")


if __name__ == "__main__":
    main()
