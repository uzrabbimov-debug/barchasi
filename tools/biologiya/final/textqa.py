# -*- coding: utf-8 -*-
"""Matn QA va manbadan deterministik tuzatish.

Har tuzatish: (field, original, corrected, reason, evidence) — jim tuzatish yo'q.
Tuzatish faqat manba betidagi satrlardan yoki aniq belgilar qoidasidan (homoglif, yumshoq defis).
"""
from __future__ import annotations

import re
from collections import Counter

from tools.biologiya.final import pages as P
from tools.biologiya.overnight import manba as M

# Lotin matnidagi kirill homogliflari (manba PDF matn qatlamida uchraydi)
HOMO = {"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "к": "k", "м": "m", "т": "t",
        "н": "h", "в": "b", "і": "i", "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "Х": "X", "К": "K",
        "М": "M", "Т": "T", "Н": "H", "В": "B"}
CYR = re.compile(r"[а-яёА-ЯЁўқғҳЎҚҒҲ]")
LAT = re.compile(r"[a-zA-Z]")
TERM = re.compile(r"[?.!:;)»\"”]\s*$")
UNIT_Q = re.compile(r"\b(cm|mm|dm|km|m)\s*\?\s*$")        # OCR: sm³ → «cm?»
QNUM = re.compile(r"^\s*\d{1,2}\s*[.)]\s+\S")
LEGIT_LOWER = re.compile(r"^\s*[a-z]{1,2}-[A-ZА-Я]")          # t-RNK, i-RNK …


def _term(s: str) -> bool:
    s = s.replace("­", "").rstrip()
    return bool(TERM.search(s)) and not UNIT_Q.search(s)
BARE_NO = re.compile(r"^\s*\d{1,2}\s*[.)]?\s*$")
NOISE = re.compile(r"^\s*(\?!|!|\?|•|Ø|\d{1,3})\s*$")
QSTART = re.compile(r"^\s*(\d{1,2}\s*[.)]\s+\S|[a-g]\)\s|\d{1,2}\s*-\s*(§|topshiriq)|[A-ZА-ЯЎҚҒҲ‘'«])")
HEAD = re.compile(r"(^\s*\d{1,2}\.\d{1,2}\.?\s|§|\bBOB\b|\bbob\b|laboratoriya|topshiriq|Tasdiqlovchi|javoblar|Lug.at|Savol va topshiriq)", re.I)


def is_latin_text(t: str) -> bool:
    return len(LAT.findall(t)) > 2 * len(CYR.findall(t))


def homoglyph_fix(t: str) -> tuple[str, str]:
    """Lotin so'z ichidagi kirill harfini lotinga (faqat lotin yozuvli matnda)."""
    if not is_latin_text(t) or not CYR.search(t):
        return t, ""
    ch = []

    def rep(m):
        w = m.group(0)
        if LAT.search(w) or len(w) <= 2 or all(c in HOMO for c in w if CYR.match(c)):
            nw = "".join(HOMO.get(c, c) for c in w)
            if nw != w:
                ch.append(f"«{w}»→«{nw}»")
            return nw
        return w
    new = re.sub(r"[\wʻʼ‘’'-]+", rep, t)
    if CYR.search(new):          # hal bo'lmagan kirill harfi qoldi — tegmaymiz
        return t, ""
    return new, ("kirill homoglif(lar) U+04xx lotin so'zida: " + ", ".join(ch[:6])) if ch else ""


OCR_APOS = re.compile(r"(?<=[oOgG])[*^°′`’'“\"＊]\s?(?=[a-zA-Z])")


def ocr_normalize(t: str) -> tuple[str, str]:
    """RapidOCR apostrof artefaktlari: o* o^ o° g′ … → o‘ g‘ (o‘/g‘ harfi — yagona o'qilish)."""
    new = OCR_APOS.sub("‘", t)
    new = re.sub(r"《|<<", "«", new)
    new = re.sub(r"(?<=\w)>(?=\s|$|[,.?])", "»", new) if "«" in new else new
    return (new, "OCR apostrof/qo'shtirnoq artefakti normallashtirildi (o*/o^/o°/g′ → o‘/g‘)") if new != t else (t, "")


def _join(a: str, b: str, vocab: Counter) -> str:
    a = a.rstrip()
    b = b.lstrip()
    if a.endswith("\xad"):
        return a[:-1] + b
    if a.endswith("-") and b[:1].islower():
        left = re.findall(r"[\w‘’']+$", a[:-1])
        right = re.findall(r"^[\w‘’']+", b)
        if left and right and vocab[(left[0] + right[0]).lower()] > 0:
            return a[:-1] + b
    return a + " " + b


WATERMARK = re.compile(r"\s*(https?:?/*)?(www\.)?eduportal\.uz\s*", re.I)


def clean(s: str) -> str:
    s = s.replace("\xad", "")
    s = WATERMARK.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


class Recover:
    def __init__(self):
        self.vocab: dict[str, Counter] = {}

    def _voc(self, kod):
        if kod not in self.vocab:
            c = Counter()
            for lines in P.page_lines(kod).values():
                for s in lines:
                    for w in re.findall(r"[\w‘’']+", s.replace("\xad", "").lower()):
                        c[w] += 1
            self.vocab[kod] = c
        return self.vocab[kod]

    @staticmethod
    def _find(lines: list[str], frag: str) -> int | None:
        k = re.sub(r"[^\w]", "", clean(frag).lower())[:18]
        for i, s in enumerate(lines):
            s2 = re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", s)
            if k and re.sub(r"[^\w]", "", clean(s2).lower()).startswith(k[:min(len(k), 14)]):
                return i
        return None

    def head(self, kod: str, page: int, text: str) -> tuple[str, str] | None:
        """Kichik harf bilan boshlangan bo'lak: savol boshi oldingi satr(lar)da.

        Qaytaradi: (to'liq matn, dalil) | ("", "SOURCE_STARTS_LOWERCASE: …") | None (tiklanmadi).
        """
        if LEGIT_LOWER.match(text):
            return None
        pages = P.page_lines(kod)
        lines = pages.get(page) or []
        i = self._find(lines, text)
        if i is None:
            return None
        pre: list[str] = []
        j = i - 1
        steps = 0
        while j >= 0 and steps < 8:
            steps += 1
            s = lines[j]
            st = s.strip()
            if not st or NOISE.match(st):
                j -= 1
                continue
            if BARE_NO.match(st):
                # «birinchi satr / N. / davomi» joylashuvi: raqam ustidagi bitta satr savol boshi
                k = j - 1
                while k >= 0 and (not lines[k].strip() or NOISE.match(lines[k].strip())):
                    k -= 1
                if k >= 0 and not _term(lines[k]) and not HEAD.search(lines[k]) and not QNUM.match(lines[k]) \
                        and not lines[k].lstrip()[:1].islower():
                    # «birinchi satr / N. / davomi» — raqam masala boshining yonida (NUMBER_DETACHED_LAYOUT)
                    pre.insert(0, lines[k])
                    j = k
                elif not pre:
                    return "", f"SOURCE_STARTS_LOWERCASE: {kod} p{page} l{j}-{i}: «{st}» dan keyin savol shu so'z bilan boshlanadi"
                break
            if HEAD.search(st):
                break
            if QNUM.match(st):
                body = re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", st)
                if _term(st) and st.rstrip().endswith("?"):
                    break                     # oldingi to'liq savol
                if not re.search(r"[,.;:?]", body) and len(body.split()) <= 4:
                    break                     # «3. Hasharotlar sinfi» — kichik sarlavha
                pre.insert(0, s)
                break
            if _term(st) and not st.endswith(("­", "-")):
                # ko'p gapli masala sharti: yig'ilgan qism hali kichik harfdan boshlansa, raqamli satrgacha davom
                cur = (pre[0] if pre else text).lstrip()
                if cur[:1].islower() and not LEGIT_LOWER.match(cur):
                    pre.insert(0, s)
                    j -= 1
                    continue
                break
            pre.insert(0, s)
            j -= 1
        if not pre or pre[0].lstrip()[:1].islower() and not QNUM.match(pre[0]):
            return None
        voc = self._voc(kod)
        out = pre[0]
        for s in pre[1:]:
            out = _join(out, s, voc)
        out = _join(out, text, voc)
        out = clean(re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", out))
        ev = f"{kod} p{page} l{j}-{i}: " + " / ".join(f"«{clean(x)[:50]}»" for x in pre)
        return out, ev

    def split_merged(self, kod: str, page: int, text: str) -> tuple[str, str] | None:
        """«4. iborat? Lichinkasi …» — raqam bo'lak satri boshida: «…?» oldingi savolning oxiri."""
        lines = P.page_lines(kod).get(page) or []
        for s in lines:
            m = re.match(r"^\s*(\d{1,2})\s*[.)]\s*(.+)$", s)
            if m and clean(m.group(2)).startswith(clean(text)[:20]):
                mm = re.match(r"^([a-z‘'][^?]{0,40}\?)\s+([A-ZА-ЯЎҚҒҲ].+)$", clean(text))
                if mm:
                    return mm.group(1), mm.group(2)
        return None

    def tail(self, kod: str, page: int, text: str) -> tuple[str, str] | None:
        """Oxiri kesilgan: bet raqami (kolontitul) + davomi keyingi betda."""
        t = clean(text)
        m = re.search(r"\s(\d{1,3})\s*$", t)
        base = t[:m.start()] if m and int(m.group(1)) in (page, page - 1, page - 2, page - 3, page - 4) else t
        stripped = base != t
        if TERM.search(base):
            return (base, f"{kod} p{page}: oxirdagi «{m.group(1)}» — bet raqami (kolontitul)") if stripped else None
        pages = P.page_lines(kod)
        nxt = pages.get(page + 1) or []
        cont = []
        for s in nxt[:12]:
            if NOISE.match(s) or BARE_NO.match(s) or HEAD.search(s) and not cont:
                continue
            if not cont and not s[:1].islower() and not s[:1].isdigit():
                # davom kichik harf bilan boshlanishi yoki raqamli ro'yxat (1) … bo'lishi kerak
                if not re.match(r"^\s*\d\)", s):
                    break
            cont.append(s)
            if TERM.search(s.replace("\xad", "")):
                break
        if not cont or not TERM.search(cont[-1]):
            return (base, f"{kod} p{page}: oxirdagi «{m.group(1)}» — bet raqami (kolontitul)") if stripped else None
        voc = self._voc(kod)
        out = base
        for s in cont:
            out = _join(out, s, voc)
        ev = (f"{kod} p{page}" + (f": «{m.group(1)}» kolontitul olib tashlandi;" if stripped else ":") +
              f" davomi p{page + 1}: " + " / ".join(f"«{clean(x)[:50]}»" for x in cont))
        return clean(out), ev


SUBPART = re.compile(r"^\s*[a-k]\)\s")


def cross_page_problem(kod: str, page: int, text: str) -> tuple[str, str] | None:
    """Bet boshidagi «b) …» / «d) …» qismlar: masala sharti oldingi bet oxirida («N. …» satridan).

    Qaytaradi: (to'liq masala: shart + barcha qismlar, dalil) yoki None.
    """
    pages = P.page_lines(kod)
    cur, prev = pages.get(page) or [], pages.get(page - 1) or []
    i = Recover._find(cur, text)
    if i is None or i > 8:
        return None
    first = next((k for k in range(0, i + 1) if SUBPART.match(cur[k])), None)
    if first is None:
        return None
    last = i
    while last + 1 < len(cur) and SUBPART.match(cur[last + 1]):
        last += 1
    parts = cur[first:last + 1]
    # oldingi bet oxiridan «N. …» satrigacha
    j = len(prev) - 1
    head: list[str] = []
    while j >= 0 and len(head) < 10:
        s = prev[j]
        if NOISE.match(s) or BARE_NO.match(s):
            j -= 1
            continue
        head.insert(0, s)
        if QNUM.match(s):
            break
        j -= 1
    if not head or not QNUM.match(head[0]) or not head[-1].rstrip().endswith(":"):
        return None
    out = re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", head[0])
    for s in head[1:] + parts:
        out = _join(out, s, Counter())
    ev = (f"{kod} p{page - 1} l{j}-{len(prev) - 1}: «{clean(head[0])[:50]}» … «{clean(head[-1])[-30:]}»; "
          f"p{page} l{first}-{last}: " + " / ".join(f"«{clean(x)[:40]}»" for x in parts))
    return clean(out), ev
