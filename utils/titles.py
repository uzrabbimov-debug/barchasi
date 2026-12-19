"""Kino nomlarini toza ko'rinishga keltirish va qidiruv (19.12.2026).

Bazadagi nomlar ko'pincha kanal postidan ko'chirilgan: emoji, "Tili:", "Sifati:"
qatorlari bilan. Ro'yxat va tugmalarda faqat asl nom (+ qism/fasl) ko'rinsin.
"""
import re
import unicodedata
from difflib import SequenceMatcher

_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2190-\u21FF\uFE0F\u200D\u20E3]"
)
_LABEL_RE = re.compile(r"^(serial\s+nomi|kino\s+nomi|film\s+nomi|nomi)\s*[:\-–]\s*", re.IGNORECASE)
_SKIP_HINTS = (
    "premyera", "tili", "tilida", "sifat", "davlat", "janri", "yili", "dublaj", "format",
    "audio", "vidio", "video:", "telegram", "youtube", "instagram", "bosh rol", "mamlakat",
)
_EP_RE = re.compile(r"(\d+)\s*-?\s*(qism|fasl|mavsum|sezon)", re.IGNORECASE)

APOSTROPHES = str.maketrans({c: "'" for c in "ʻʼ‘’`´ʹ′"})

_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh",
    "ъ": "", "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ў": "o", "қ": "q", "ғ": "g",
    "ҳ": "h",
}


def _clean_line(line: str) -> str:
    s = _EMOJI_RE.sub("", line)
    s = s.replace("➺", "").replace("➪", "")
    s = s.strip().strip("✨-–—•·|:#").strip()
    s = _LABEL_RE.sub("", s).strip()
    s = re.sub(r"\s{2,}", " ", s)
    return s.rstrip(".").strip()


def _episode_suffix(raw: str, base: str) -> str:
    found = []
    for num, kind in _EP_RE.findall(raw):
        kind = kind.lower()
        if kind == "sezon":
            kind = "mavsum"
        item = f"{num}-{kind}"
        if item not in found:
            found.append(item)
    if not found:
        return ""
    low = base.lower()
    if "qism" in low or "fasl" in low or "mavsum" in low:
        return ""
    return " · " + ", ".join(found)


def display_title(movie: dict, max_len: int | None = None) -> str:
    """Kinoning ko'rsatiladigan toza nomi. Nomsiz bo'lsa — kod bilan."""
    raw = (movie.get("title") or "").strip()
    code = movie.get("code") or ""
    if not raw:
        return f"Kino {code}".strip()
    lines = [ln for ln in raw.splitlines() if ln.strip()]
    best = ""
    for ln in lines:
        if "🎬" in ln or "🎥" in ln or re.search(r"\bnomi\s*:", ln, re.IGNORECASE):
            best = _clean_line(ln)
            if best:
                break
    if not best:
        for ln in lines:
            cand = _clean_line(ln)
            low = cand.lower()
            if len(cand) >= 2 and not any(h in low for h in _SKIP_HINTS) and not _EP_RE.fullmatch(cand):
                best = cand
                break
    if not best:
        best = _clean_line(lines[0]) or f"Kino {code}"
    best += _episode_suffix(raw, best)
    if max_len and len(best) > max_len:
        best = best[: max_len - 1].rstrip() + "…"
    return best


def norm(text: str) -> str:
    """Qidiruv kaliti: kichik harf, kirill → lotin, tutuq belgilarsiz, emojisiz."""
    s = unicodedata.normalize("NFKC", text or "").lower().translate(APOSTROPHES)
    s = "".join(_CYR.get(ch, ch) for ch in s)
    s = _EMOJI_RE.sub(" ", s)
    s = s.replace("'", "")
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def search_movies(movies: list[dict], query: str, limit: int = 20) -> list[dict]:
    """Nom va kod bo'yicha qidiruv; harf xatolariga ham chidamli."""
    q = norm(query)
    if not q:
        return []
    tokens = q.split()
    scored = []
    for m in movies:
        key = norm((m.get("title") or "") + " " + display_title(m)) + " " + (m.get("code") or "").lower()
        words = key.split()
        if all(t in key for t in tokens):
            score = 2.0
        else:
            hits = 0.0
            for t in tokens:
                best = max((SequenceMatcher(None, t, w).ratio() for w in words), default=0)
                if best >= 0.75:
                    hits += best
            if hits < len(tokens) * 0.75:
                continue
            score = hits / len(tokens)
        scored.append((score, int(m.get("views") or 0), m))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [m for _, _, m in scored[:limit]]
