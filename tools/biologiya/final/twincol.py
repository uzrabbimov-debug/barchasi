# -*- coding: utf-8 -*-
"""Darslik test bloklarini PDF koordinatalari bo'yicha qayta o'qish (ikki ustun + h)/j) variantlar).

Muammo: matnli ajratishda yonma-yon turgan ikki test («1. …:» | «2. …:») variantlari aralashib ketgan,
matching'da «h)» / «j)» variantlari tushib qolgan. Bu yerda har bir satrning x0/y0 koordinatasi
ishlatiladi: variant o'z savoli bilan bir ustunda (x0 ± 12) turadi. Natija — manba dalili
(bet, ustun x, satr y) bilan qayta tuzilgan test; hech narsa to'qilmaydi.
"""
from __future__ import annotations

import re
from functools import lru_cache

from tools.biologiya.final import pages as P
from tools.biologiya.final.textqa import clean

TEXT_BOOKS = ["drs07a", "drs08b", "drs09a", "drs09b", "drs10a", "drs11a"]
LETTERS = "abdefghijk"                  # o'zbek alifbosi tartibi (c yo'q)
STEM = re.compile(r"^\s*(\d{1,2})\.\s+(\S.*)$")
OPT = re.compile(r"^\s*([a-k])\)\s*(\S.*)$")
RIGHT = re.compile(r"^\s*(\d{1,2})\)\s*(\S.*)$")
KEY_LINE = re.compile(r"Tasdiqlovchi\s+javoblar?\s*[:;]\s*(.+)$", re.I)
JKEY_LINE = re.compile(r"Juftlab\s+yozish\s+javoblari\s*[:;]\s*(.+)$", re.I)


@lru_cache(maxsize=None)
def _doc(kod):
    import fitz
    return fitz.open(str(P.book_path(kod)))


@lru_cache(maxsize=4096)
def lines_xy(kod: str, page: int) -> tuple:
    import fitz
    d = _doc(kod)
    out = []
    for b in d[page - 1].get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
        for ln in b.get("lines", []):
            t = "".join(s["text"] for s in ln["spans"]).strip()
            if not t:
                continue
            x0, y0, x1, y1 = ln["bbox"]
            m = re.search(r"	\s*(\d{1,2}\.\s+\S.*)$", t)
            if m:
                # bir span ichida tab bilan ajratilgan ikki ustun: «1. …:	 2. …:» — ikkinchi qism x i qidiruv bilan
                hit = d[page - 1].search_for(m.group(1)[:14], clip=fitz.Rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1))
                if hit:
                    out.append((round(y0, 1), round(x0, 1), round(hit[0].x0, 1), t[:m.start()].strip()))
                    out.append((round(y0, 1), round(hit[0].x0, 1), round(x1, 1), m.group(1).strip()))
                    continue
            out.append((round(y0, 1), round(x0, 1), round(x1, 1), t))
    out.sort()
    return tuple(out)


def twin_blocks(kod: str, page: int) -> list[dict]:
    """Bir y da ≥2 ta «N. …» savol boshlanadigan bloklar → ustunlar bo'yicha testlar."""
    L = lines_xy(kod, page)
    stems = [(y, x, t) for (y, x, x1, t) in L if STEM.match(t)]
    rows = {}
    for y, x, t in stems:
        rows.setdefault(round(y), []).append((x, t))
    out = []
    for yk, items in rows.items():
        if len(items) < 2 or len({round(x) for x, _ in items}) < 2:
            continue
        items.sort()
        xs = [x for x, _ in items]
        for ci, (x, t) in enumerate(items):
            xmax = xs[ci + 1] - 5 if ci + 1 < len(xs) else 10 ** 6
            m = STEM.match(t)
            q = {"no": m.group(1), "stem": m.group(2), "options": {}, "x": x, "y": yk, "page": page,
                 "lines": [f"p{page} x{round(x)} y{yk}: «{t[:60]}»"]}
            last = None
            for (y, lx, lx1, lt) in L:
                if y <= yk + 0.5 or not (x - 12 <= lx < xmax):
                    continue
                if y > yk + 200:
                    break
                om = OPT.match(lt)
                if STEM.match(lt) or RIGHT.match(lt) or re.search(r"(juftlab|Lug.at|javoblar|§)", lt, re.I):
                    break
                if om:
                    last = om.group(1)
                    q["options"][last] = om.group(2)
                    q["lines"].append(f"x{round(lx)} y{y}: «{lt[:50]}»")
                elif last is None:
                    q["stem"] += " " + lt
                elif q["options"] and not q["options"][last].rstrip().endswith((";", ".")):
                    q["options"][last] += " " + lt
                else:
                    break
            q["stem"] = clean(q["stem"])
            q["options"] = {k: clean(v).rstrip(";.").strip() for k, v in q["options"].items()}
            if len(q["options"]) >= 2:
                out.append(q)
    return out


def parse_key(raw: str) -> dict[str, str]:
    """«1b, 2a» / «1b, d, g; 2b, d, f» → {"1": "b", "2": "b,d,f"}."""
    raw = raw.strip().rstrip(".")
    out = {}
    if ";" in raw:
        for part in raw.split(";"):
            m = re.match(r"\s*(\d{1,2})\s*-?\s*([a-k](?:\s*,\s*[a-k])*)", part)
            if m:
                out[m.group(1)] = ",".join(re.findall(r"[a-k]", m.group(2)))
        if out:
            return out
    for n, ltr in re.findall(r"(\d{1,2})\s*([a-k])\b", raw):
        out.setdefault(n, ltr)
    return out


def key_after(kod: str, page: int, y: float, matching: bool = False) -> tuple[str, str, int, int] | None:
    """Blokdan keyingi birinchi kalit satri (keyingi § sarlavhasigacha, ≤ 3 bet)."""
    heads = P.headings(kod)
    rx = JKEY_LINE if matching else KEY_LINE
    for b in range(page, page + 4):
        try:
            L = lines_xy(kod, b)
        except Exception:
            return None
        for (ly, lx, lx1, lt) in L:
            if b == page and ly <= y:
                continue
            if b > page and ly > 60 and any(h["page"] == b for h in heads) and re.match(r"^\s*\d{1,3}\s*-?\s*§", lt):
                return None
            m = rx.search(lt)
            if m:
                return m.group(1).strip(), lt, b, round(ly)
    return None


def all_twin_tests() -> list[dict]:
    res = []
    for kod in TEXT_BOOKS:
        n = _doc(kod).page_count
        for pg in range(1, n + 1):
            for q in twin_blocks(kod, pg):
                k = key_after(kod, pg, q["y"])
                q["book"] = kod
                if k:
                    keys = parse_key(k[0])
                    q["key"] = keys.get(q["no"], "")
                    q["key_evidence"] = f"{kod} p{k[2]} y{k[3]}: «{clean(k[1])[:70]}»"
                else:
                    q["key"], q["key_evidence"] = "", ""
                res.append(q)
    return res


# ------------------------------------------------------------------ matching: h)/j) variantlar
def extra_left_options(kod: str, page: int, known: dict) -> dict[str, tuple[str, str]]:
    """Matching savolning chap ustunida bankda yo'q davom harflari (h), i), j) …)."""
    L = lines_xy(kod, page) + (lines_xy(kod, page + 1) if page + 1 <= _doc(kod).page_count else ())
    if not known:
        return {}
    last = max(known, key=LETTERS.index)
    want = LETTERS[LETTERS.index(last) + 1:]
    out = {}
    for (y, x, x1, t) in L:
        m = OPT.match(t)
        if m and m.group(1) in want and m.group(1) not in out:
            # oldingi harf bilan bir ustunda bo'lishi va yaqinida kelishi kerak
            out[m.group(1)] = (clean(m.group(2)).rstrip(";.").strip(), f"x{round(x)} y{y}: «{t[:50]}»")
            want = want[1:] if want and want[0] == m.group(1) else want
    # ketma-ketlik uzilmasin: h bo'lmasa j qabul qilinmaydi
    seq = {}
    for ch in LETTERS[LETTERS.index(last) + 1:]:
        if ch in out:
            seq[ch] = out[ch]
        else:
            break
    return seq


# ------------------------------------------------------------------ umumiy test bloklari (bir/ikki ustun, qatordagi variantlar)
INLINE_OPT = re.compile(r"(?:^|;\s*)([a-k])\)\s*([^;]+?)(?=;\s*[a-k]\)|\s*\.?\s*$)")
STOP = re.compile(r"(Lug.at daftar|Javob bering|Jumboq|juftlab|Tasdiqlovchi|topishmoq|§)", re.I)


def _opts_in_line(t: str) -> list[tuple[str, str]]:
    if not OPT.match(t):
        return []
    if len(re.findall(r"(?:^|;\s*)[a-k]\)", t)) >= 2:
        return [(m.group(1), m.group(2).strip()) for m in INLINE_OPT.finditer(t)]
    m = OPT.match(t)
    return [(m.group(1), m.group(2))]


def test_blocks(kod: str, page: int) -> list[dict]:
    """Sahifadagi barcha «N. …:» testlari: variantlar savol ustunida (x) va keyingi savolgacha (y).

    Ikki ustun: bir y dagi ikki savol → har biri o'z x oralig'ida. Bitta savol variantlari ikki ustunga
    yoyilgan bo'lsa (a,b,d | e,f,g) — hammasi shu savolniki (ustun chegarasi keyingi savol x i).
    """
    L = lines_xy(kod, page)
    stems = [(y, x, t) for (y, x, x1, t) in L if STEM.match(t)]
    out = []
    for si, (y, x, t) in enumerate(stems):
        same_row = sorted(sx for (sy, sx, _) in stems if abs(sy - y) < 2)
        nxt_x = [sx for sx in same_row if sx > x + 20]
        xmax = (nxt_x[0] - 5) if nxt_x else 10 ** 6
        # keyingi savol: shu ustunda pastroqdagi birinchi stem
        below = [sy for (sy, sx, _) in stems if sy > y + 2 and (x - 12 <= sx < xmax or len(same_row) < 2)]
        ymax = min(below) if below else 10 ** 6
        m = STEM.match(t)
        q = {"no": m.group(1), "stem": m.group(2), "options": {}, "x": x, "y": round(y), "page": page,
             "lines": [f"p{page} x{round(x)} y{round(y)}: «{t[:50]}»"]}
        last = {}
        ended = False
        def mine(lx: float) -> bool:
            if len(same_row) < 2:
                return lx >= x - 12
            return lx >= x - 20 and min(same_row, key=lambda sx: abs(sx - lx)) == x

        for (ly, lx, lx1, lt) in L:
            if ly <= y + 0.5 or ly >= ymax or not mine(lx):
                continue
            if STOP.search(lt) or RIGHT.match(lt) or STEM.match(lt):
                if ly > y + 0.5:
                    ended = True
                    break
            got = _opts_in_line(lt)
            col = round(lx / 40)
            if got:
                for k, v in got:
                    q["options"][k] = v
                    last[col] = k
                q["lines"].append(f"x{round(lx)} y{round(ly)}: «{lt[:40]}»")
            elif not q["options"] and not last:
                q["stem"] += " " + lt
            elif col in last and lt[:1].islower():
                q["options"][last[col]] += " " + lt
            elif q["options"]:
                break
        q["stem"] = clean(q["stem"])
        q["options"] = {k: clean(v).rstrip(";.").strip() for k, v in q["options"].items()}
        letters = sorted(q["options"], key=LETTERS.index)
        q["options"] = {k: q["options"][k] for k in letters}
        if len(letters) >= 2 and letters == list(LETTERS[:len(letters)]):
            out.append(q)
    return out


def all_tests(books=("drs07a",)) -> list[dict]:
    res = []
    for kod in books:
        for pg in range(1, _doc(kod).page_count + 1):
            for q in test_blocks(kod, pg):
                k = key_after(kod, pg, q["y"])
                q["book"] = kod
                if k:
                    keys = parse_key(k[0])
                    q["key"] = keys.get(q["no"], "")
                    q["key_evidence"] = f"{kod} p{k[2]} y{k[3]}: «{clean(k[1])[:70]}»"
                else:
                    q["key"], q["key_evidence"] = "", ""
                res.append(q)
    return res


# ------------------------------------------------------------------ topishmoq matni
RIDDLE_NO = re.compile(r"^\s*(\d{1,3})\.\s+(\S.*)$")


def riddles_after(kod: str, page: int, text: str) -> tuple[list[str], str] | None:
    """«…topishmoq…» savolidan keyingi raqamli topishmoq satrlari (ustun bo'yicha, kalit satrigacha)."""
    L = lines_xy(kod, page)
    k = re.sub(r"\W", "", text.lower())[:20]
    y0 = None
    for (y, x, x1, t) in L:
        if re.sub(r"\W", "", t.lower()).startswith(k[:15]):
            y0 = y
            break
    if y0 is None:
        return None
    cols: dict[int, list] = {}
    for (y, x, x1, t) in L:
        if y <= y0 + 0.5:
            continue
        if KEY_LINE.search(t) or JKEY_LINE.search(t) or re.search(r"(§|Lug.at)", t) or y > y0 + 150:
            break
        c = round(x / 30)
        m = RIDDLE_NO.match(t)
        if m:
            cols.setdefault(c, []).append([m.group(1), clean(m.group(2)), f"y{round(y)} x{round(x)}"])
        elif c in cols and cols[c]:
            cols[c][-1][1] += " / " + clean(t)
    items = sorted((int(n), n, body, ev) for c in cols.values() for n, body, ev in c)
    if not items:
        return None
    return [f"{n}. {body}" for _, n, body, _ in items], f"{kod} p{page}: " + "; ".join(f"{n}. {ev}" for _, n, _, ev in items)
