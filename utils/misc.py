import re
from html import escape
from typing import Optional

from aiogram.types import Message


CODE_PATTERN = re.compile(r"^[A-Z0-9]{3,20}$")

# Foydalanuvchilar ko'pincha kodni kirill harflari bilan yozadi (masalan "К8666"),
# bu harflar lotinchaga o'xshaydi, lekin kod topilmaydi. Shuning uchun lotinga
# o'xshash kirill harflarini lotinchaga almashtiramiz.
CYRILLIC_LOOKALIKES = str.maketrans({
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "У": "Y", "Х": "X",
    "І": "I", "Ё": "E",
})


def normalize_code(code: str) -> str:
    return str(code or "").strip().upper().translate(CYRILLIC_LOOKALIKES)


# Kino nomini tozalash: havola va @username larni olib tashlaydi
# (raqobatchi reklamasi / kanal havolasi kino nomiga tushib qolmasin).
_LINK_RE = re.compile(r"(https?://\S+|www\.\S+|t\.me/\S+|telegram\.me/\S+)", re.IGNORECASE)
_USERNAME_RE = re.compile(r"@\w+")


def clean_caption(text: str) -> str:
    if not text:
        return ""
    cleaned_lines = []
    for raw in text.splitlines():
        line = _LINK_RE.sub("", raw)
        line = _USERNAME_RE.sub("", line)
        # havola olingach qolgan ajratgich belgilarni (| - — • · ,) tozalaymiz (":" dan tashqari)
        line = line.strip().strip("|-—•·,").strip()
        if not line:
            continue
        # faqat tinish belgilari qolgan bo'lsa yoki ":" bilan tugagan qisqa yorliq bo'lsa, tashlaymiz
        if re.fullmatch(r"[\W_]+", line):
            continue
        if line.endswith(":") and len(line) <= 25:
            continue
        cleaned_lines.append(line)
    cleaned = "\n".join(cleaned_lines).strip()
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned


def is_valid_code(code: str) -> bool:
    return bool(CODE_PATTERN.fullmatch(normalize_code(code)))


def extract_file(message: Message) -> tuple[Optional[str], Optional[str]]:
    if message.video:
        return message.video.file_id, "video"
    if message.document:
        return message.document.file_id, "document"
    return None, None


MOVIE_DISCLAIMER = (
    "⚠️ Reklamalardagi kazino/qimorga ishonmang — firibgarlik. 🔞 Ba'zi sahnalar 18+."
)

MOVIE_FOOTER = (
    "💡 <b>G‘oyalaringizni raqamli reallikka aylantiramiz!</b>\n"
    "Sifatli Bot va Saytlar yaratish.\n"
    "🤝 Hamkorlik va takliflar uchun: https://t.me/aibotuchun"
)


def format_contest(contest: Optional[dict]) -> str:
    if not contest:
        return "🏆 <b>Konkurs g‘oliblari</b>\n\nHozircha natija e’lon qilinmagan."
    title = escape(contest.get("title") or "Konkurs")
    winners = escape(contest.get("winners") or "")
    date = contest.get("created_at") or ""
    return (
        f"🏆 <b>{title}</b>\n\n"
        f"<b>G‘oliblar:</b>\n{winners}\n\n"
        f"🕒 {date}"
    )


def format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"
