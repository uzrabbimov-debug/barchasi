"""Ko'p javobli (MCQ_MULTI) va moslashtirish (MATCHING) savollari.

Ikkala tur `tests` jadvalining mavjud ustunlarida saqlanadi — sxema
o'zgarmaydi:

  answer_kind = "multi"     options = [{"id": "a", "text": ...}, ...]
                            open_answer = "b,d,g"          (manba kaliti)
  answer_kind = "matching"  options = [{"id": "a", "text": ..., "side": "L"}, ...,
                                       {"id": "1", "text": ..., "side": "R"}, ...]
                            open_answer = "a-2,b-1,d-3"    (manba kaliti)

`correct_option_id` ikkalasida ham `OCHIQ_TOGRI` ("="): javobni handler
baholaydi va `record_attempt` ga ochiq savoldagidek "=" / "x" uzatadi.
Shunday qilib kvota, Zehan Coin, streak, ikki marta bosishdan himoya va
analitika bitta nuqtada — `record_attempt` da — qoladi.

Baholash qat'iy: ko'p javobli savolda tanlangan to'plam kalit bilan AYNAN
teng bo'lishi (tartib muhim emas), moslashtirishda har bir chap element
to'g'ri juftlangan bo'lishi kerak. Qisman to'g'ri javob — xato.
"""
from __future__ import annotations

import re

KOP = "multi"
MOSLASH = "matching"
YANGI_TURLAR = (KOP, MOSLASH)


def kalit_toplami(kalit: str | None) -> frozenset[str]:
    """«b,d,g» / «b, d, g» → {"b","d","g"}."""
    return frozenset(x for x in re.split(r"[\s,;]+", (kalit or "").strip().lower()) if x)


def kalit_juftlari(kalit: str | None) -> dict[str, str]:
    """«a-2, b-1. d-3» → {"a": "2", "b": "1", "d": "3"}."""
    return {a.lower(): n for a, n in re.findall(r"([A-Za-z])\s*[-–]\s*(\d{1,2})", kalit or "")}


def kop_togrimi(tanlangan, kalit: str | None) -> bool:
    k = kalit_toplami(kalit)
    return bool(k) and frozenset(str(x).lower() for x in tanlangan) == k


def moslash_togrimi(juftlar: dict, kalit: str | None) -> bool:
    k = kalit_juftlari(kalit)
    return bool(k) and {str(a).lower(): str(n) for a, n in juftlar.items()} == k


def chap(options) -> list[dict]:
    return [o for o in (options or []) if o.get("side", "L") == "L"]


def ong(options) -> list[dict]:
    return [o for o in (options or []) if o.get("side") == "R"]


def kalit_matni(test) -> str:
    """Javob ekranidagi «To'g'ri javob» qatori (manba kaliti, matnlari bilan)."""
    if test.answer_kind == KOP:
        mat = {o["id"]: o["text"] for o in (test.options or [])}
        return "; ".join(f"{x}) {mat.get(x, '?')}" for x in sorted(kalit_toplami(test.open_answer)))
    if test.answer_kind == MOSLASH:
        o_ = {o["id"]: o["text"] for o in ong(test.options)}
        return "; ".join(f"{a} – {n}) {o_.get(n, '?')}" for a, n in kalit_juftlari(test.open_answer).items())
    return test.open_answer or "?"


def javob_matni(test, tanlov) -> str:
    """O'quvchi javobining qisqa ko'rinishi."""
    if test.answer_kind == KOP:
        return ", ".join(sorted(str(x) for x in tanlov)) or "—"
    if test.answer_kind == MOSLASH:
        return ", ".join(f"{a}–{n}" for a, n in sorted(tanlov.items())) or "—"
    return str(tanlov)


def tuzilma_toliqmi(test) -> bool:
    """Savol botga chiqishi uchun: variantlar va kalit bir-biriga mos."""
    if test.answer_kind == KOP:
        ids = {o["id"] for o in (test.options or [])}
        k = kalit_toplami(test.open_answer)
        return len(ids) >= 2 and bool(k) and k <= ids
    if test.answer_kind == MOSLASH:
        l_ = {o["id"] for o in chap(test.options)}
        r_ = {o["id"] for o in ong(test.options)}
        k = kalit_juftlari(test.open_answer)
        return bool(l_) and bool(r_) and set(k) == l_ and set(k.values()) <= r_
    return True
