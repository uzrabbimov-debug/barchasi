# -*- coding: utf-8 -*-
"""Javob QA: manbadan kalit tiklash, matching kalit to'liqligi, ochiq savolga manba parchasi.

SOURCE_KEY hech qachon AI hisobidan yozilmaydi. Ochiq savol ochiq qoladi; manba parchasi
(ta'rif gapi) faqat OPEN_SOURCE_ANSWER_EXCERPT sifatida, bet+satr dalili bilan.
"""
from __future__ import annotations

import re
from functools import lru_cache

from tools.biologiya.final import pages as P
from tools.biologiya.final.textqa import clean
from tools.biologiya.k10 import detect as D

KEY_LINE = re.compile(r"Tasdiqlovchi\s+javoblar?\s*[:;]\s*(.+)$", re.I)
JKEY_LINE = re.compile(r"Juftlab\s+yozish\s+javoblari\s*[:;]\s*(.+)$", re.I)


def section_span(heads: list[dict], page: int) -> tuple[int, int]:
    """Savol beti joylashgan § ning bet oralig'i (boshlanish beti … keyingi § beti)."""
    start, end = 1, 10 ** 6
    for i, h in enumerate(heads):
        if h["page"] <= page:
            start = h["page"]
            end = heads[i + 1]["page"] if i + 1 < len(heads) else 10 ** 6
    return start, end


PARA_LINE = re.compile(r"^\s*\d{1,3}\s*-\s*§")


def recover_textbook_key(kod: str, page: int, line: int | None, qno: str, kind: str) -> tuple[str, str] | None:
    """Savol satridan KEYIN kelgan birinchi «Tasdiqlovchi javoblar» / «Juftlab yozish javoblari» satri.

    Satrga sezgir: savol satri (line) dan boshlab, keyingi haqiqiy § sarlavhasigacha (bet boshidagi
    kolontitul — birinchi 3 satr — sarlavha hisoblanmaydi), ko'pi bilan 4 bet. Topilgan satr
    dalil sifatida qaytadi; savol raqami kalitda bo'lmasa — None.
    """
    if kod not in P.BOOKS or not qno or line is None:
        return None
    pages = P.page_lines(kod)
    rx = JKEY_LINE if kind == "MATCHING" else KEY_LINE
    for b in range(page, page + 5):
        for i, ln in enumerate(pages.get(b, [])):
            if b == page and i <= line:
                continue
            if i >= 3 and PARA_LINE.match(ln):
                return None
            m = rx.search(ln)
            if not m:
                continue
            raw = m.group(1).strip()
            ev = f"{kod} p{b} l{i}: «{clean(ln)[:80]}»"
            if kind == "MATCHING":
                pairs = re.findall(r"([a-k])\s*-\s*(\d{1,2})", raw)
                if not pairs:
                    return None
                return ", ".join(f"{x}-{n}" for x, n in pairs), ev
            k = parse_key(raw)
            if qno not in k:
                return None
            return k[qno], ev + f" → {qno}{k[qno]}"
    return None


def parse_key(raw: str) -> dict[str, str]:
    """«1b, 2a» / «1-d, 2-a» / «1b, d, g; 2b, d, f» → {"1": "b", "2": "b,d,f"}."""
    raw = raw.strip().rstrip(".")
    out = {}
    if ";" in raw:
        for part in raw.split(";"):
            m = re.match(r"\s*(\d{1,2})\s*-?\s*([a-k](?:\s*,\s*[a-k])*)", part)
            if m:
                out[m.group(1)] = ",".join(re.findall(r"[a-k]", m.group(2)))
        if out:
            return out
    for n, ltr in re.findall(r"(\d{1,2})\s*-?\s*([a-k])\b", raw):
        out.setdefault(n, ltr)
    return out


def matching_check(options: dict, right: dict, key: str) -> list[str]:
    """Matching kaliti: har chap harf bir marta, o'ng raqam mavjud; takrorlangan o'ng raqam — manba xatosi nomzodi."""
    issues = []
    pairs = re.findall(r"([a-k])\s*-\s*(\d{1,2})", key or "")
    left = [a for a, _ in pairs]
    if not pairs:
        return ["MATCHING_KEY_UNPARSED"]
    if sorted(set(left)) != sorted(options):
        issues.append(f"MATCHING_KEY_LEFT_MISMATCH kalit={''.join(sorted(set(left)))} variant={''.join(sorted(options))}")
    rights = [n for _, n in pairs]
    if right and any(n not in right for n in rights):
        issues.append("MATCHING_KEY_RIGHT_OUT_OF_RANGE")
    dup = sorted({n for n in rights if rights.count(n) > 1})
    if dup and len(right) >= len(left):
        issues.append(f"MATCHING_KEY_DUPLICATE_RIGHT {','.join(dup)} (o'ng ustunda {len(right)} ta, chapda {len(left)})")
    return issues


# ------------------------------------------------------------------ ochiq savol: ta'rif parchasi
DEF_Q = [
    re.compile(r"^(?:[«\"]?)(?P<t>[^?]{2,50}?)(?:[»\"]?)\s+(?:nima|nimalar)\s*\?\s*$", re.I),
    re.compile(r"^(?P<t>[^?]{2,50}?)\s+deb\s+(?:nimaga|qanday\s+\w+(?:ga|larga))\s+aytiladi\s*\?", re.I),
    re.compile(r"^(?P<t>[^?]{2,50}?)\s+deganda\s+nima(?:ni)?\s+tushun\w*\s*\?", re.I),
    re.compile(r"^Qanday\s+[^?]{2,40}?(?:ga|larga)\s+(?P<t>[^?]{2,40}?)\s+(?:deyiladi|deb\s+aytiladi)\s*\?", re.I),
    re.compile(r"^(?P<t>[^?]{2,40}?)(?:ga|larga)\s+ta.rif\s+bering", re.I),
]
STOPW = {"bu", "va", "bilan", "qanday", "nima", "deb", "ular", "uning"}


def def_term(q: str) -> str | None:
    q = clean(q)
    q = re.sub(r"^(Javob bering\.|Savolga javob bering\.)\s*", "", q)
    for rx in DEF_Q:
        m = rx.match(q)
        if m:
            t = m.group("t").strip(" «»\"'")
            if 1 <= len(t.split()) <= 5 and not re.search(r"\d", t):
                return t
    return None


def _stem(w: str) -> str:
    return re.sub(r"[‘’'ʻʼ`]", "", w.lower())[:6]


@lru_cache(maxsize=4096)
def sentences(kod: str, p_from: int, p_to: int) -> list[tuple[int, str]]:
    pages = P.page_lines(kod)
    out = []
    for b in range(p_from, p_to + 1):
        buf = ""
        for s in pages.get(b, []):
            s = s.rstrip()
            if buf.endswith("\xad"):
                buf = buf[:-1] + s.lstrip()
            else:
                buf = (buf + " " + s.strip()).strip()
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-ZА-ЯЎҚҒҲ«O‘G‘])", clean(buf)):
            out.append((b, sent))
    return out


def definition_excerpt(kod: str, page: int, question: str) -> tuple[str, str] | None:
    t = def_term(question)
    if not t or kod not in P.BOOKS:
        return None
    heads = P.headings(kod)
    s, _ = section_span(heads, page)
    words = [_stem(w) for w in re.findall(r"[\w‘’']+", t) if w.lower() not in STOPW and len(w) >= 3]
    if not words:
        return None
    hits = []
    n = len(words)
    tw = [re.sub(r"[‘’'ʻʼ`]", "", w.lower()) for w in re.findall(r"[\w‘’']+", t)
          if w.lower() not in STOPW and len(w) >= 3]

    def same(tok: str, term: str) -> bool:
        tok = re.sub(r"[‘’'ʻʼ`]", "", tok.lower())
        return tok == term or (tok.startswith(term) and len(tok) - len(term) <= 4) or \
            (term.startswith(tok) and len(term) - len(tok) <= 2 and len(tok) >= 5)

    for b, sent in sentences(kod, s, page):
        sent = re.sub(r"^([A-ZА-Я‘’'`]{3,}\s+){1,6}(?=[A-ZА-Я][a-zа-я‘’'])", "", sent)   # boshdagi SARLAVHA
        if "?" in sent or len(sent) > 400:
            continue
        # «T – bu …» / «T – …»: gap aynan atama bilan boshlanadi, keyin tire
        m = re.match(r"^[«\"]?(?P<h>[^–—]{2,60}?)[»\"]?\s*(?:\([^)]{0,80}\)\s*)?[–—]\s", sent)
        if m and not m.group("h").isupper():
            ht = re.findall(r"[\w‘’']+", m.group("h"))
            if len(ht) == n and all(same(x, y) for x, y in zip(ht, tw)):
                hits.append((b, sent, "dash"))
                continue
        # «… <egalik/jo'nalish qo'shimchali ot> T deb ataladi / deyiladi»
        mm = re.search(r"([\w‘’' «»\"-]{2,120}?)\s+(deb\s+ataladi|deb\s+aytiladi|deyiladi|deb\s+yuritiladi|deb\s+nomlanadi)\b", sent)
        if mm:
            toks = re.findall(r"[\w‘’']+", mm.group(1))
            if len(toks) <= n or not all(same(x, y) for x, y in zip(toks[-n:], tw)):
                continue
            prev = re.sub(r"[‘’'ʻʼ`]", "", toks[-n - 1].lower())
            if prev in {"koʻpincha", "kopincha", "ular", "yoki", "va", "uni", "bu", "shu", "esa", "tashqi", "ichki",
                        "tabiiy", "sunʼiy", "suniy", "birlamchi", "ikkilamchi", "oddiy", "murakkab"} or \
                    prev.endswith(("li", "iy", "ki", "siz")) or not prev.endswith(("i", "ga", "lar", "si")):
                continue
            hits.append((b, sent, "named"))
    if not hits:
        return None
    if len({h[1] for h in hits}) > 1 and not any(h[2] == "dash" for h in hits[:1]):
        pass
    b, sent, how = hits[0]
    sent = re.sub(r"\s+\d{1,3}\s*$", "", sent)          # oxirdagi bet raqami
    return sent, f"{kod} p{b} (§ {s}-bet dan): {'«T – …» ta’rif' if how == 'dash' else '«… deb ataladi/deyiladi» ta’rif'}; atama «{t}»; nomzodlar {len(hits)}"
