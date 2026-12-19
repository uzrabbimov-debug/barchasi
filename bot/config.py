from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    BOT_TOKEN: str = ""
    ADMIN_IDS: str = ""

    ADMIN_USERNAME: str = "uzzehnadmin1"

    # ── YouTube (yopiq kanal) ──
    #
    # Video mutaxassisdan BOTGA keladi va shu yerdan YouTube'ga
    # ko'chiriladi. Uchala qiymat ham bo'lmasa quvur o'chiq turadi:
    # videolar hozirgidek faqat Telegram'da qoladi va hech narsa
    # buzilmaydi.
    #
    # `unlisted` ataylab: YouTube'ning `private` rejimi faqat siz
    # ruxsat bergan Google hisoblariga ochiladi (ko'pi 50 ta), ya'ni
    # o'quvchilar ko'ra olmasdi.
    YOUTUBE_CLIENT_ID: str = ""
    YOUTUBE_CLIENT_SECRET: str = ""
    YOUTUBE_REFRESH_TOKEN: str = ""
    # Bir yuklash 1600 birlik, kunlik kvota 10 000 -> ~6 ta.
    # Ortiqchasi navbatda qoladi va ertasiga o'zi ketadi.
    YOUTUBE_KUNLIK: int = 6
    ADMIN_NAME: str = "UZZEHN admin"
    ADMIN_PHONE: str = "+998508079277"

    AI_API_KEY: str = ""
    AI_BASE_URL: str = "https://api.openai.com/v1"
    AI_MODEL: str = "gpt-4o-mini"

    WEBAPP_URL: str = ""
    WEB_HOST: str = "0.0.0.0"
    WEB_PORT: int = 8000

    DATABASE_URL: str = "sqlite+aiosqlite:///./data/ai_ustoz.db"
    PRIVATE_CHANNEL_ID: str = ""
    BOT_MODE: str = "polling"

    # Mini App auth: faqat dev'da, init-data'siz birinchi admin sifatida kirish.
    # Production'da DOIM False bo'lsin (LOG_LEVEL'dan ALOHIDA — tasodifan yoqilmasligi uchun).
    DEV_AUTH_BYPASS: bool = False

    # To'lov rekviziti (kodga hardcode qilinmasin — .env'dan)
    PAYMENT_CARD: str = ""
    PAYMENT_CARD_HOLDER: str = ""

    # Brend
    BRAND_NAME: str = "Uzzehn"          # ko'rinadigan nom
    BRAND_TAGLINE: str = "O'rganishning xotirjam yo'li"
    BRAND_BOT_USERNAME: str = "uzzehn_bot"
    BRAND_SITE: str = "uzzehn.uz"
    BRAND_NAME: str = "UZZEHN"

    # Adaptiv o'quv sikli (journey)
    TOPIC_PASS_THRESHOLD: int = 80        # ≥ shu % → mavzu o'zlashtirildi, keyingisi ochiladi
    # Bitta mavzu sessiyasidagi savollar soni. 30 — talab bo'yicha: mavzuni
    # qism-mavzular bo'ylab o'lchash uchun kamida shuncha savol kerak
    # (5 ta savol bilan qaysi qism bilinmagani ko'rinmaydi).
    JOURNEY_QUESTIONS: int = 30

    # Admin analytics v2 (14.09.2026). Ikkalasi ham sukut bo'yicha O'CHIQ:
    # deploy qilinsa ham hech narsa yozilmaydi va bo'lim ko'rinmaydi.
    # Flag o'chiq bo'lsa bo'lim faqat ALLOWLIST dagi Telegram ID larga ochiladi.
    ADMIN_ANALYTICS_V2_ENABLED: bool = False
    ADMIN_ANALYTICS_V2_ALLOWLIST: str = ""
    USER_EVENTS_ENABLED: bool = False
    # Fan kesimidagi analytics (15.09.2026): «📚 Fanlar bo'yicha tahlil» va
    # o'quvchi kartasining fan tablari. Sukut — O'CHIQ; canary uchun ALLOWLIST.
    SUBJECT_ISOLATED_ANALYTICS_ENABLED: bool = False
    SUBJECT_ISOLATED_ANALYTICS_ALLOWLIST: str = ""
    # Rol × fan hisobotlarini avtomatik yuborish (15.09.2026). Sukut — O'CHIQ;
    # qo'lda «📤 Bugungi hisobotni yuborish» flagsiz ham ishlaydi (fan tahlili ichida).
    SUBJECT_REPORTS_ENABLED: bool = False
    SUBJECT_REPORT_TIME: str = "21:30"    # Toshkent, HH:MM
    # Fanlarni aralashtiradigan eski akademik hisobotlar (ota-ona/haftalik, «Kim ishlayapti»,
    # voronka). Sukut — OCHIQ (foundation deployda eski oqim o'zgarmaydi); fan kesimidagi analytics
    # canary'dan keyin bitta cutover'da SUBJECT_ISOLATED_ANALYTICS_ENABLED=true bilan birga false qilinadi.
    LEGACY_MIXED_ANALYTICS_ENABLED: bool = True
    # tests.difficulty shkalasi tasdiqlanmagan: daraja bonusi, «Qiyin savollar ustasi»,
    # daraja bo'yicha reyting va «📶 Qiyinlik» ekrani O'CHIQ.
    DIFFICULTY_SCORING_ENABLED: bool = False
    # Premium o'quvchi bugun ishlamasa: 13:00 dan har soatda 3 eslatma, keyin jamoaga xabar.
    PREMIUM_ESLATMA_ENABLED: bool = True
    # Necha marta ketma-ket <80% bo'lsa mutaxassis chaqiriladi.
    # KANONIK QIYMAT 3 (22.09.2026, 13-band). Ilgari 2 edi — mavzuni
    # ikkinchi urinishda uddalamagan o'quvchi ham eskalatsiyaga
    # tushardi va mutaxassis ro'yxati haqiqatan qiynalganlarni
    # ko'rsatmasdi.
    MENTOR_FAIL_THRESHOLD: int = 3
    # Mutaxassis videolari saqlanadigan kanal (bot o'sha kanalда a'zo/admin bo'lishi kerak).
    # Bo'sh bo'lsa — admin videoni to'g'ridan-to'g'ri botga yuboradi (file_id ishlatiladi).
    LESSON_VIDEO_CHANNEL_ID: str = ""

    @property
    def private_channel_id_int(self) -> int:
        try:
            return int(self.PRIVATE_CHANNEL_ID) if self.PRIVATE_CHANNEL_ID else 0
        except ValueError:
            return 0

    @property
    def channel_chat_id(self):
        """Return either int (numeric) or str (@username) — Telegram accepts both."""
        if not self.PRIVATE_CHANNEL_ID:
            return None
        val = self.PRIVATE_CHANNEL_ID.strip()
        try:
            return int(val)
        except ValueError:
            if not val.startswith("@") and not val.startswith("-100"):
                val = "@" + val
            return val

    @property
    def admin_url(self) -> str:
        return f"https://t.me/{self.ADMIN_USERNAME}"
    LOG_LEVEL: str = "INFO"

    # Meta Conversions API (Instagram reklamasi natijasi). Ikkalasi bo‘sh
    # bo‘lsa hech narsa yuborilmaydi. Token faqat .env da turadi.
    META_DATASET_ID: str = ""
    META_CAPI_TOKEN: str = ""
    META_TEST_EVENT_CODE: str = ""
    META_GRAPH_VERSION: str = "v25.0"
    # Purchase valyutasi: UZS (odatiy) yoki USD. USD bo‘lsa kurs .env da
    # (META_UZS_PER_USD); kodda qat’iy kurs yo‘q.
    META_CURRENCY: str = "UZS"
    META_UZS_PER_USD: str = ""

    @property
    def cors_origins(self) -> List[str]:
        """Mini App origin'i — CORS allowlist. WEBAPP_URL bo'sh bo'lsa hech qaysi tashqi origin'ga ruxsat yo'q."""
        if not self.WEBAPP_URL:
            return []
        return [self.WEBAPP_URL.rstrip("/")]

    @property
    def admin_ids_list(self) -> List[int]:
        if not self.ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]


settings = Settings()
