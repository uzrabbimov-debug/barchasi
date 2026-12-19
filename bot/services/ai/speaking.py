"""Karaoke Speaking — bot matn yuboradi, user ovozli javob beradi.

Pipeline:
1. Bot phrase tanlaydi (DB'dan)
2. User ovozli xabar yuboradi
3. Whisper API transcribe qiladi
4. String similarity score hisoblanadi (Levenshtein)
5. Natija ko'rsatiladi
"""
import asyncio
import logging
import re
import tempfile
import os
from typing import Optional
from openai import AsyncOpenAI

from bot.config import settings

log = logging.getLogger(__name__)

_client: Optional[AsyncOpenAI] = None


def _client_get() -> Optional[AsyncOpenAI]:
    global _client
    if _client is None and settings.AI_API_KEY:
        _client = AsyncOpenAI(
            api_key=settings.AI_API_KEY,
            base_url=settings.AI_BASE_URL or None,
        )
    return _client


def is_available() -> bool:
    return bool(settings.AI_API_KEY)


def normalize(text: str) -> str:
    """Tinish belgilarini olib tashlash, kichik harf qilish."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s']", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def levenshtein_similarity(a: str, b: str) -> float:
    """0.0-1.0 oralig'idagi o'xshashlik."""
    a, b = normalize(a), normalize(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0

    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )

    distance = dp[m][n]
    max_len = max(m, n)
    return 1.0 - (distance / max_len) if max_len > 0 else 1.0


def word_match_score(expected: str, actual: str) -> dict:
    """So'zma-so'z taqqoslash."""
    exp_words = normalize(expected).split()
    act_words = normalize(actual).split()

    if not exp_words:
        return {"matched": 0, "total": 0, "missing": [], "extra": []}

    matched = []
    missing = []
    act_set = set(act_words)

    for w in exp_words:
        if w in act_set:
            matched.append(w)
        else:
            missing.append(w)

    extra = [w for w in act_words if w not in exp_words]

    return {
        "matched": len(matched),
        "total": len(exp_words),
        "missing": missing,
        "extra": extra,
        "match_percent": int(len(matched) * 100 / len(exp_words)),
    }


# Whisper'ga yuboriladigan maksimal audio hajmi (xarajat/DoS cheklovi). ~5 MB ≈ bir necha daqiqa.
MAX_AUDIO_BYTES = 5 * 1024 * 1024


async def transcribe_audio(audio_bytes: bytes, filename: str = "audio.ogg", language: str = "en") -> Optional[dict]:
    """Whisper API orqali ovozni matnga aylantirish."""
    client = _client_get()
    if not client:
        return None

    if not audio_bytes or len(audio_bytes) > MAX_AUDIO_BYTES:
        log.warning("Audio rad etildi: hajm %s bayt (limit %s)", len(audio_bytes or b""), MAX_AUDIO_BYTES)
        return None

    # Vaqtinchalik fayl yaratish (Whisper file ojektini talab qiladi)
    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(filename)[1] or ".ogg", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as f:
            transcription = await client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                language=language if language != "uz" else None,
            )
        text = transcription.text if hasattr(transcription, "text") else str(transcription)

        # Narx: Whisper $0.006/daqiqa (taxminiy)
        # Vaqtni audio davomidan bilolmaymiz, lekin matn uzunligidan taxmin qilamiz
        estimated_seconds = max(2, len(text.split()) * 0.5)
        cost = (estimated_seconds / 60) * 0.006

        return {
            "text": text.strip(),
            "duration_seconds": int(estimated_seconds),
            "cost_usd": cost,
        }
    except Exception as e:
        log.exception(f"Whisper transcription failed: {e}")
        return None
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


def evaluate(expected: str, actual: str) -> dict:
    """Asosiy baholash funksiyasi."""
    if not actual:
        return {
            "score": 0,
            "grade": "❌ Ovoz tushunilmadi",
            "expected": expected,
            "actual": "",
            "match_percent": 0,
            "similarity": 0,
            "feedback": "Ovozli xabaringizni qayta yuboring",
        }

    similarity = levenshtein_similarity(expected, actual)
    word_data = word_match_score(expected, actual)

    # Kombinatsiyalangan ball: 60% so'z mosligi + 40% to'liq o'xshashlik
    score = int(word_data["match_percent"] * 0.6 + similarity * 100 * 0.4)
    score = max(0, min(100, score))

    if score >= 95:
        grade = "🏆 Mukammal!"
        feedback = "Talaffuzingiz va so'zlaringiz mos. Davom eting!"
    elif score >= 80:
        grade = "🥇 A'lo"
        feedback = "Juda yaxshi! Yana mashq qilsangiz, mukammal bo'ladi."
    elif score >= 65:
        grade = "🥈 Yaxshi"
        feedback = "Yaxshi natija. Yetishmagan so'zlarga e'tibor bering."
    elif score >= 45:
        grade = "🥉 O'rtacha"
        feedback = "Asosini topdingiz. Sekinroq va aniqroq aytib ko'ring."
    else:
        grade = "📚 Mashq kerak"
        feedback = "Yana urinib ko'ring. Matnni ohista o'qing."

    if word_data["missing"]:
        feedback += f"\n❌ Aytilmagan: {', '.join(word_data['missing'][:5])}"
    if word_data["extra"] and score < 80:
        feedback += f"\n➕ Ortiqcha: {', '.join(word_data['extra'][:3])}"

    return {
        "score": score,
        "grade": grade,
        "expected": expected,
        "actual": actual,
        "match_percent": word_data["match_percent"],
        "similarity": int(similarity * 100),
        "matched_words": word_data["matched"],
        "total_words": word_data["total"],
        "missing": word_data["missing"],
        "extra": word_data["extra"],
        "feedback": feedback,
    }
