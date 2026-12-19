# -*- coding: utf-8 -*-
"""PDF bet matnini satrlarga qayta yig'ish (ikki ustunli test bloklari uchun).

Darsliklarda yonma-yon ikki test turadi: matn qatlami ularni satrma-satr
aralashtirib beradi («a) erkin …» / «a) urug'langan»). Bu yerda:
  1. bir y dagi yaqin bo'laklar bitta satrga qo'shiladi («1.» + matn);
  2. faqat chap yoki faqat o'ng yarimdagi satrlar ketma-ketligi (run)
     ichida ikkala yarim bo'lsa — avval chap, keyin o'ng chiqariladi;
  3. to'liq kenglikdagi satr run'ni uzadi.
Matn o'zgartirilmaydi, faqat tartib.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Satr:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    size: float = 0.0


def _xom_satrlar(page) -> list[Satr]:
    d = page.get_text("dict")
    out = []
    for b in d.get("blocks", []):
        if b.get("type") != 0:
            continue
        for ln in b.get("lines", []):
            spans = [s for s in ln.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            t = "".join(s["text"] for s in ln["spans"])
            x0, y0, x1, y1 = ln["bbox"]
            out.append(Satr(x0, y0, x1, y1, t.replace("\t", " ").strip(),
                            max(s.get("size", 0) for s in spans)))
    return out


def _qosh(satrlar: list[Satr], gap: float = 45.0) -> list[Satr]:
    """Bir balandlikdagi, orasi kichik bo'laklarni bitta satrga."""
    satrlar = sorted(satrlar, key=lambda s: ((s.y0 + s.y1) / 2, s.x0))
    out: list[Satr] = []
    for s in satrlar:
        if out:
            p = out[-1]
            same_y = abs((p.y0 + p.y1) / 2 - (s.y0 + s.y1) / 2) < max(2.5, 0.35 * (s.y1 - s.y0))
            marker = re.match(r"^\s*([a-gA-E]\)|\d{1,2}\s*[.)])", s.text)
            p_marker_only = re.fullmatch(r"\s*([a-gA-E]\)|\d{1,2}\s*[.)])\s*", p.text)
            if same_y and 0 <= s.x0 - p.x1 < gap and not (marker and not p_marker_only):
                out[-1] = Satr(p.x0, min(p.y0, s.y0), s.x1, max(p.y1, s.y1), p.text + " " + s.text,
                               max(p.size, s.size))
                continue
        out.append(s)
    return out


def bet_satrlari(page) -> list[str]:
    w = page.rect.width
    mid = w / 2
    ss = _qosh(_xom_satrlar(page))
    ss.sort(key=lambda s: (round((s.y0 + s.y1) / 2, 0), s.x0))

    def tur(s: Satr) -> str:
        if s.x1 <= mid + 8:
            return "L"
        if s.x0 >= mid - 8:
            return "R"
        return "F"
    out: list[str] = []
    run: list[Satr] = []

    def flush():
        if not run:
            return
        turlar = {tur(s) for s in run}
        if turlar == {"L", "R"}:
            out.extend(s.text for s in run if tur(s) == "L")
            out.extend(s.text for s in run if tur(s) == "R")
        else:
            out.extend(s.text for s in run)
        run.clear()
    for s in ss:
        if tur(s) == "F":
            flush()
            out.append(s.text)
        else:
            run.append(s)
    flush()
    return out


def ocr_satrlari(rec: dict) -> list[str]:
    """RapidOCR yozuvi → satrlar (xuddi shu ustun mantiqi bilan)."""
    w = rec.get("width") or 1
    ss = []
    for b in rec.get("bloklar", []):
        xs = [p[0] for p in b["quti"]]
        ys = [p[1] for p in b["quti"]]
        ss.append(Satr(min(xs), min(ys), max(xs), max(ys), b.get("ocr_text") or b.get("normal_text", "")))
    ss = _qosh(ss, gap=60.0)

    class _P:
        pass
    mid = w / 2
    ss.sort(key=lambda s: (round((s.y0 + s.y1) / 2 / 3, 0), s.x0))
    out, run = [], []

    def tur(s):
        if s.x1 <= mid + 20:
            return "L"
        if s.x0 >= mid - 20:
            return "R"
        return "F"

    def flush():
        if not run:
            return
        if {tur(s) for s in run} == {"L", "R"}:
            out.extend(s.text for s in run if tur(s) == "L")
            out.extend(s.text for s in run if tur(s) == "R")
        else:
            out.extend(s.text for s in run)
        run.clear()
    for s in ss:
        if tur(s) == "F":
            flush()
            out.append(s.text)
        else:
            run.append(s)
    flush()
    return out
