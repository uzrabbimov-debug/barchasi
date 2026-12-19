# -*- coding: utf-8 -*-
"""Darslik betlari satrlari (matn qatlami yoki OCR) va § / bob sarlavhalari xaritasi.

Kesh: generated/biology/final/pages_<kitob>.json (manba sha + versiya bo'yicha).
Manba faqat o'qiladi.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from tools.biologiya.k10 import extract as X
from tools.biologiya.k10.layout import bet_satrlari, ocr_satrlari
from tools.biologiya.overnight import manba as M

VERSION = "final-pages/1"
CACHE = X.GEN / "final"
BOOKS = ["drs06a", "drs07a", "drs08a", "drs08b", "drs09a", "drs09b", "drs10a", "drs11a", "drs1011"]
SCAN = {"drs06a", "drs08a"}


def book_path(kod: str) -> Path:
    if kod == "drs1011":
        return M.manba_ildizi() / "99_archive" / "drs1011.pdf"
    return M.manba_ildizi() / "01_pdf" / f"{kod}.pdf"


def rel_path(kod: str) -> str:
    return book_path(kod).relative_to(M.manba_ildizi().parents[1]).as_posix()


def page_lines(kod: str) -> dict[int, list[str]]:
    """{pdf_bet (1-indeks): [satr, ...]} — keshlangan."""
    CACHE.mkdir(parents=True, exist_ok=True)
    p = book_path(kod)
    sig = f"{M.sha256(p)}|{VERSION}"
    if kod in SCAN:
        sig += f"|ocr{len(list((X.OCR_NEW / kod).glob('p*.json')))}"
    ck = CACHE / f"pages_{kod}.json"
    if ck.exists():
        c = json.loads(ck.read_text(encoding="utf-8"))
        if c.get("sig") == sig:
            return {int(k): v for k, v in c["pages"].items()}
    out: dict[int, list[str]] = {}
    if kod in SCAN:
        for b, x in X._ocr_pages(kod).items():
            rec = x["rec"]
            out[int(b)] = ocr_satrlari(rec) if "width" in rec else X._old_ocr_satrlar(rec)
    else:
        import fitz
        d = fitz.open(str(p))
        try:
            for i in range(d.page_count):
                out[i + 1] = bet_satrlari(d[i])
        finally:
            d.close()
    ck.write_text(json.dumps({"sig": sig, "pages": out}, ensure_ascii=False), encoding="utf-8")
    return out


# «12-§. Sarlavha», «12 - §. Sarlavha», «§ 12. Sarlavha», OCR: «12-S.», «12-8.»
PARA_RX = [re.compile(r"^\s*(\d{1,3})\s*-?\s*§\s*\.?\s*(.*)$"),
           re.compile(r"^\s*§\s*(\d{1,3})\s*\.?\s*(.*)$")]
# skan (RapidOCR): «§» → S / s / g / 8
OCR_PARA_RX = re.compile(r"^\s*(\d{1,3})\s*-\s*[Ssg8§]\s*[.,]\s*(.+)$")
BOB_RX = re.compile(r"^\s*([IVXLC]{1,6}|\d{1,2})\s*[-–.]?\s*BOB\b\.?\s*(.*)$", re.I)


# OCR sarlavhani tanimagan joylar — dalil satri bilan (bet, satr, raqam, sarlavha, dalil)
HEADING_OVERRIDES = {
    "drs06a": [(135, 17, 57, "PIYOZDOSHLAR OILASI",
                "p135 l18: «(Piyozdoshlar oilasi loladoshlar oilasidan ajratilgan)»; p136 savollari «Piyozdoshlar oilasiga…»")],
}


def headings(kod: str) -> list[dict]:
    """Bet tartibida § sarlavhalari (monoton o'suvchi raqam; matn ichidagi iqtiboslar tashlanadi).

    Mundarija betlari (bir betda >= 4 sarlavha) tashlanadi.
    """
    pages = page_lines(kod)
    rxs = PARA_RX + ([OCR_PARA_RX] if kod in SCAN else [])
    toc = {b for b in pages if sum(1 for s in pages[b] if any(rx.match(s) for rx in rxs)) >= 4}
    raw = []
    for b, i, no, t, ev in HEADING_OVERRIDES.get(kod, []):
        raw.append({"page": b, "line": i, "no": no, "title": t, "evidence": ev})
    for b in sorted(pages):
        if b in toc:
            continue
        for i, s in enumerate(pages[b]):
            for rx in rxs:
                m = rx.match(s)
                if m:
                    title = m.group(2).strip()
                    # sarlavha keyingi satrda davom etishi mumkin (KATTA HARF)
                    if i + 1 < len(pages[b]):
                        nx = pages[b][i + 1].strip()
                        if nx and nx.upper() == nx and re.search(r"[A-ZА-Я]", nx) and len(nx) < 60 \
                                and not PARA_RX[0].match(nx):
                            title = (title + " " + nx).strip()
                    raw.append({"page": b, "line": i, "no": int(m.group(1)), "title": title,
                                "evidence": f"p{b} l{i}: «{s.strip()[:80]}»"})
                    break
    raw.sort(key=lambda r: (r["page"], r["line"]))
    # eng uzun monoton o'suvchi ketma-ketlik (LIS) — iqtibos/mundarija shovqinini tashlaydi
    n = len(raw)
    best = [1] * n
    prev = [-1] * n
    for i in range(n):
        for j in range(i):
            if raw[j]["no"] < raw[i]["no"] and best[j] + 1 > best[i]:
                best[i], prev[i] = best[j] + 1, j
    if not n:
        return []
    k = max(range(n), key=lambda i: best[i])
    seq = []
    while k != -1:
        seq.append(raw[k])
        k = prev[k]
    return list(reversed(seq))


def chapters(kod: str) -> list[dict]:
    pages = page_lines(kod)
    out = []
    for b in sorted(pages):
        for i, s in enumerate(pages[b]):
            m = BOB_RX.match(s)
            if m:
                t = m.group(2).strip()
                if not t and i + 1 < len(pages[b]):
                    t = pages[b][i + 1].strip()
                out.append({"page": b, "line": i, "bob": m.group(1), "title": t})
    return out


def section_at(heads: list[dict], page: int, line: int | None = None) -> dict | None:
    """Berilgan bet/satr oldidagi oxirgi § sarlavhasi."""
    cur = None
    for h in heads:
        if (h["page"], h["line"]) <= (page, line if line is not None else 10 ** 6):
            cur = h
        else:
            break
    return cur
