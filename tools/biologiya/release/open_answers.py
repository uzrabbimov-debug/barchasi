# -*- coding: utf-8 -*-
"""Ochiq savollarga manba javobini qidirish (PASS 3).

Hech narsa yozilmaydi: faqat manba matnidan parcha (bet, § dalili bilan) topiladi.

Statuslar:
  SOURCE_ANSWER_RECOVERED        — qat'iy ta'rif gapi («T – …» / «… T deb ataladi»), yagona nomzod.
  SOURCE_TEXT_ANSWER_CANDIDATE   — savolning mazmunli so'zlari o'sha § matnidagi gapda to'liq uchraydi;
                                   javob ekanini ekspert tasdiqlaydi (avtomatik kalit EMAS).
  SOURCE_ANSWER_MISSING          — manbada (o'sha §) mos gap topilmadi yoki savol ijodiy/amaliy topshiriq.

Ochiq savol ochiq qoladi; MCQ ga aylantirilmaydi.
"""
from __future__ import annotations

import re
from functools import lru_cache

from tools.biologiya.final import answers as A
from tools.biologiya.final import pages as P
from tools.biologiya.final.textqa import clean

INTERROG = {
    "nima", "nimalar", "nimadan", "nimaga", "nimani", "nimasi", "nimada", "nimalardan", "qanday", "qanaqa", "qaysi",
    "qaysilar", "nechta", "necha", "qayerda", "qayerga", "qachon", "kim", "kimlar", "nega", "uchun", "sababdan",
    "sababi", "ayting", "keltiring", "tushuntiring", "bering", "bilasiz", "izohlang", "aniqlang", "yozing",
    "tavsiflang", "taqqoslang", "misollar", "misol", "deyiladi", "ataladi", "iborat", "bo'ladi", "boladi",
    "hisoblanadi", "mumkin", "kerak", "haqida", "ularning", "uning", "bilan", "va", "yoki", "ham", "esa", "bu",
    "shu", "u", "ular", "qilinadi", "qiladi", "deb", "bor", "yo'q", "yoq", "farq", "farqi", "asosiy", "xos",
}
# ijodiy / amaliy topshiriq — javobi darslik matnida bo'lmaydi
PRACTICAL = re.compile(r"(rasmini chizing|chizing|jadval tuzing|kuzating|tajriba o.tkazing|gerbariy|daftaringizga|"
                       r"ota-onangiz|yashash joyingiz|maktab tajriba|o.qituvchingiz|sxema tarzida ifodalang|"
                       r"referat|loyiha|to.plang|o.rganing|surishtir)", re.I)


# javob bo'la olmaydigan gaplar: sarlavha (§), rasm izohi, raqamlangan topshiriq/variant ro'yxati
NOT_ANSWER = re.compile(r"(§|\d{1,3}\s*-\s*rasm|\brasm\.|^\s*\d{1,2}\.\s|\s[a-g]\)\s|Lug.at|Tasdiqlovchi|Juftlab|"
                        r"Jumboq|Javob bering|topishmoq)", re.I)
TASK_END = re.compile(r"(izohlang|bering|aniqlang|taqqoslang|ayting|keltiring|tushuntiring|yozing|isbotlang|"
                      r"chizing|toping|ko.rsating|tavsiflang|asoslang|solishtiring|o.rganing)\s*[.!]?\s*\d*\.?\s*$", re.I)


def _key(t: str) -> str:
    return re.sub(r"[^\w]", "", re.sub(r"[‘’'ʻʼ`]", "", (t or "").lower()))


def _norm(w: str) -> str:
    return re.sub(r"[‘’'ʻʼ`]", "", w.lower())


_STOP = {re.sub(r"[‘’'ʻʼ`]", "", x) for x in INTERROG}


@lru_cache(maxsize=200000)
def stems(text: str) -> frozenset:
    out = set()
    for w in re.findall(r"[\w‘’'ʻʼ`-]+", text):
        n = _norm(w)
        if len(n) < 4 or n in _STOP or n.isdigit():
            continue
        out.add(n[:5])
    return frozenset(out)


@lru_cache(maxsize=None)
def section_pages(kod: str, page: int) -> tuple[int, int, str]:
    """Savol betini qamragan § — sarlavha beti … keyingi sarlavha beti (dalil bilan)."""
    heads = P.headings(kod)
    start, end, ev = None, None, ""
    for i, h in enumerate(heads):
        if h["page"] <= page:
            start = h["page"]
            end = heads[i + 1]["page"] if i + 1 < len(heads) else page
            ev = f"{h['no']}-§ «{h['title'][:50]}» p{h['page']}"
    if start is None:
        return max(1, page - 3), page, "§ topilmadi — savol beti va oldingi 3 bet"
    return start, max(end, page), ev


def recover(u: dict) -> dict:
    kod, text = u["book"], u["question"]
    out = {"question_id": u["question_id"], "status": "SOURCE_ANSWER_MISSING", "answer_excerpt": "",
           "evidence": "", "score": "", "section": ""}
    if kod not in P.BOOKS or not str(u["page"]).isdigit():
        out["evidence"] = "matnli darslik emas (test to'plami / boshqa manba) — ochiq javob manbada yo'q"
        return out
    page = int(u["page"])
    if PRACTICAL.search(text):
        out["evidence"] = "amaliy/ijodiy topshiriq — javob darslik matnida bo'lmaydi"
        return out
    # 1) qat'iy ta'rif
    d = A.definition_excerpt(kod, page, text)
    if d:
        sent, ev = d
        single = re.search(r"nomzodlar 1\b", ev) is not None
        out.update(status="SOURCE_ANSWER_RECOVERED" if single else "SOURCE_TEXT_ANSWER_CANDIDATE",
                   answer_excerpt=clean(sent), evidence=ev, score="DEFINITION")
        return out
    # 2) o'sha § matnidagi gap: savolning barcha mazmunli o'zaklari bitta gapda
    s, e, sev = section_pages(kod, page)
    out["section"] = sev
    q = stems(text)
    if len(q) < 2:
        out["evidence"] = f"{sev}: savolda mazmunli so'z yetarli emas"
        return out
    best, bs = None, 0.0
    qk = _key(text)
    for b, sent in A.sentences(kod, s, e):
        if "?" in sent or len(sent) < 25 or len(sent) > 420 or NOT_ANSWER.search(sent):
            continue
        sk = _key(sent)
        if qk[:40] in sk or sk[:40] in qk:
            continue                                  # savolning o'zi / boshqa topshiriq
        if TASK_END.search(sent.strip()):
            continue
        st = stems(sent)
        sc = len(q & st) / len(q)
        if sc > bs:
            best, bs = (b, sent), sc
    if best and bs >= 0.999:
        out.update(status="SOURCE_TEXT_ANSWER_CANDIDATE", answer_excerpt=clean(best[1])[:400],
                   evidence=f"{kod} p{best[0]} ({sev}): savolning barcha {len(q)} mazmunli o'zagi shu gapda",
                   score=f"{bs:.2f}")
    else:
        out["evidence"] = f"{sev}: to'liq mos gap yo'q (eng yaxshi {bs:.2f})"
        out["score"] = f"{bs:.2f}"
    return out
