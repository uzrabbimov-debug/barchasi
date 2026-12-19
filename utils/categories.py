"""Kino nomi/izohiga qarab kategoriyani avtomatik aniqlash."""

# Tartib muhim: birinchi mos kelgan kalit so'z bo'yicha kategoriya tanlanadi.
CATEGORIES = [
    {"key": "uzbek", "label": "🇺🇿 O‘zbek kino",
     "keywords": ["o'zbek", "ozbek", "o‘zbek", "uzbek", "узбек", "milliy", "milliy kino"]},
    {"key": "serial", "label": "📺 Serial",
     "keywords": ["serial", "сериал", "qism", "qismlar", "season", "сезон", "epizod"]},
    {"key": "cartoon", "label": "🧒 Multfilm / Anime",
     "keywords": ["multfilm", "multik", "multflim", "anime", "cartoon", "мультфильм", "мульт", "anim"]},
    {"key": "comedy", "label": "😂 Komediya",
     "keywords": ["komediya", "comedy", "kulgili", "kulgi", "кулги", "комеди", "prikol"]},
    {"key": "action", "label": "💥 Jangari",
     "keywords": ["jangari", "action", "боевик", "экшн", "urush", "jang"]},
    {"key": "horror", "label": "😱 Qo‘rqinchli",
     "keywords": ["qo'rqinchli", "qorqinchli", "qo‘rqinchli", "horror", "ужас", "dahshat", "qorquv"]},
    {"key": "thriller", "label": "🕵️ Detektiv / Triller",
     "keywords": ["detektiv", "triller", "thriller", "детектив", "триллер", "jinoyat"]},
    {"key": "fantastic", "label": "🚀 Fantastika",
     "keywords": ["fantastika", "fantasy", "fantastic", "фантастик", "kosmik", "kosmos", "ilmiy"]},
    {"key": "romance", "label": "❤️ Melodrama",
     "keywords": ["melodrama", "romantika", "romantic", "romance", "sevgi", "мелодрам", "love", "ishq"]},
    {"key": "drama", "label": "🎭 Drama",
     "keywords": ["drama", "драма"]},
    {"key": "india", "label": "🇮🇳 Hind kino",
     "keywords": ["hind", "hindcha", "hindiston", "индийск", "bollywood", "bolivud"]},
    {"key": "korea", "label": "🇰🇷 Koreya",
     "keywords": ["korea", "koreya", "korean", "дорама", "dorama", "k-drama"]},
    {"key": "turk", "label": "🇹🇷 Turk kino",
     "keywords": ["turk", "turkcha", "turkiya", "турецк"]},
]

OTHER = {"key": "other", "label": "🎬 Boshqa"}

_LABELS = {c["key"]: c["label"] for c in CATEGORIES}
_LABELS[OTHER["key"]] = OTHER["label"]


def detect_category(text: str) -> str:
    """Matn ichidan kategoriya kalitini (key) qaytaradi. Topilmasa 'other'."""
    lowered = (text or "").lower()
    for category in CATEGORIES:
        for keyword in category["keywords"]:
            if keyword in lowered:
                return category["key"]
    return OTHER["key"]


def category_label(key: str) -> str:
    return _LABELS.get(key, OTHER["label"])
