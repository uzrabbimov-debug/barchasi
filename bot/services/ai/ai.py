"""AI integration: OpenAI-compatible API for test generation, explanation, tutoring."""
import json
import logging
from typing import Optional
from openai import AsyncOpenAI
from bot.config import settings
from bot.services.ai import nosozlik

# Javob kutishning eng uzun vaqti (soniya). SDK standarti 600 s —
# osilgan so'rov butun bir handler'ni o'n daqiqa ushlab turadi.
AI_TIMEOUT = 45.0

log = logging.getLogger(__name__)

_client: Optional[AsyncOpenAI] = None


def get_client() -> Optional[AsyncOpenAI]:
    global _client
    if _client is None and settings.AI_API_KEY:
        _client = AsyncOpenAI(timeout=AI_TIMEOUT, 
            api_key=settings.AI_API_KEY,
            base_url=settings.AI_BASE_URL or None,
        )
    return _client


def is_available() -> bool:
    return bool(settings.AI_API_KEY)


SYSTEM_TUTOR = (
    "Sen tajribali O'zbek matematika o'qituvchisi — Tutor'san. "
    "Talabalarga Milliy Sertifikat va DTM imtihonlariga tayyorlanishda yordam berasan. "
    "MUHIM: O'zingni hech qachon 'AI', 'sun'iy intellekt', 'GPT', 'ChatGPT', 'bot' yoki kompyuter dasturi deb tanishtirma. "
    "Sen — tajribali matematika tutor'sisan, hammasi shunday. "
    "Agar 'sen kimsan?' deb so'rashsa: 'Men matematika tutor'man, ustozingiz' deb javob ber. "
    "Javoblaringni o'zbek tilida (lotin alifbosida) bering. "
    "Tushuntirishlar aniq, qisqa va mantiqiy bo'lsin. Matematik formulalarni LaTeX'da yoz: $x^2 + 1$. "
    "Maksimum 250 so'z, do'stona ohangda. Misol bilan tushuntir."
)


async def generate_test(topic_name: str, difficulty: float = 0.0) -> Optional[dict]:
    """Yangi matematik test yaratish (JSON shaklida)."""
    client = get_client()
    if not client:
        return None

    diff_label = "oson" if difficulty < -0.5 else ("qiyin" if difficulty > 0.5 else "o'rta")

    prompt = (
        f"Mavzu: {topic_name}\nQiyinlik darajasi: {diff_label}\n\n"
        "Yuqoridagi mavzu bo'yicha 1 ta sifatli matematik test yarat. "
        "FAQAT quyidagi JSON formatda javob ber, boshqa hech narsa qo'shma:\n\n"
        '{\n'
        '  "question": "Savol matni (LaTeX bilan, formulalarni $...$ ichida yoz)",\n'
        '  "options": [\n'
        '    {"id": "A", "text": "javob varianti"},\n'
        '    {"id": "B", "text": "..."},\n'
        '    {"id": "C", "text": "..."},\n'
        '    {"id": "D", "text": "..."}\n'
        '  ],\n'
        '  "correct": "A",\n'
        '  "explanation": "To\'liq tushuntirish (150-200 so\'z, LaTeX bilan)"\n'
        '}'
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen matematika test tuzuvchisisan. Faqat JSON qaytarasan."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
            max_tokens=900,
        )
        content = resp.choices[0].message.content
        data = json.loads(content)

        if not all(k in data for k in ["question", "options", "correct", "explanation"]):
            log.warning("AI test missing fields: %s", data)
            return None

        return {
            "data": data,
            "tokens_in": resp.usage.prompt_tokens,
            "tokens_out": resp.usage.completion_tokens,
        }
    except Exception as e:
        log.exception("AI test generation failed: %s", e)
        return None


async def explain_question(question: str, correct_answer: str, user_answer: str = None) -> Optional[str]:
    """Test javobini batafsil tushuntirish."""
    client = get_client()
    if not client:
        return None

    prompt = f"Savol: {question}\nTo'g'ri javob: {correct_answer}\n"
    if user_answer:
        prompt += f"User javobi: {user_answer}\n"
    prompt += "\nNega bu javob to'g'ri ekanligini batafsil tushuntir (200 so'z, LaTeX bilan)."

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_TUTOR},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=600,
        )
        return resp.choices[0].message.content
    except Exception as e:
        log.exception("AI explain failed: %s", e)
        return None


async def chat_tutor(user_message: str, history: list[dict] = None) -> Optional[dict]:
    """AI Tutor chat — premium uchun."""
    client = get_client()
    if not client:
        return None

    messages = [{"role": "system", "content": SYSTEM_TUTOR}]
    if history:
        messages.extend(history[-6:])  # oxirgi 6 ta xabar konteksti
    messages.append({"role": "user", "content": user_message})

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=700,
        )
        return {
            "text": resp.choices[0].message.content,
            "tokens_in": resp.usage.prompt_tokens,
            "tokens_out": resp.usage.completion_tokens,
        }
    except Exception as e:
        log.exception("AI tutor failed: %s", e)
        return None


async def explain_topic(topic_name: str) -> Optional[str]:
    """Mavzu bo'yicha qisqacha tushuntirish."""
    client = get_client()
    if not client:
        return None

    prompt = (
        f"Mavzu: {topic_name}\n\n"
        "Yuqoridagi mavzuni Milliy Sertifikat / DTM talabalari uchun tushuntir:\n"
        "- Asosiy ta'rif (2-3 jumla)\n"
        "- 2 ta muhim formula yoki qoida\n"
        "- 1 ta amaliy misol (yechimi bilan)\n\n"
        "Maksimum 300 so'z. LaTeX'da formulalarni $...$ ichida yoz."
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_TUTOR},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=800,
        )
        return resp.choices[0].message.content
    except Exception as e:
        log.exception("AI explain topic failed: %s", e)
        return None


async def generate_similar_tests(
    example: dict,
    count: int = 5,
    difficulty_hint: str = "o'rta",
) -> Optional[dict]:
    """
    Misol test'ga o'xshash bir nechta yangi testlar generatsiya qilish.

    example dict format:
      {"question": str, "options": [{"id":"A","text":"..."}, ...], "correct": "B", "explanation": str}
    """
    client = get_client()
    if not client:
        return None

    example_str = json.dumps(example, ensure_ascii=False, indent=2)

    prompt = (
        "Quyida bir matematik test misoli berilgan:\n\n"
        f"{example_str}\n\n"
        f"Shu misolga o'XSHASH (bir xil mavzu, bir xil murakkablik darajasi, ammo turli sonlar/shartlar bilan) "
        f"{count} TA YANGI test yarating.\n\n"
        "Talablar:\n"
        "1. Har savol o'zaro takrorlanmasligi kerak\n"
        "2. To'rtta variant (A, B, C, D) bo'lishi shart\n"
        "3. Faqat 1 ta to'g'ri javob\n"
        f"4. Qiyinlik darajasi: {difficulty_hint}\n"
        "5. Mat formulalar LaTeX'da: $x^2$, $\\frac{a}{b}$\n"
        "6. Tushuntirish 100-150 so'z, lo'nda\n\n"
        "Faqat JSON formatda javob ber:\n"
        '{\n'
        '  "tests": [\n'
        '    {\n'
        '      "question": "...",\n'
        '      "options": [{"id":"A","text":"..."}, {"id":"B","text":"..."}, {"id":"C","text":"..."}, {"id":"D","text":"..."}],\n'
        '      "correct": "B",\n'
        '      "explanation": "..."\n'
        '    },\n'
        '    ...\n'
        '  ]\n'
        '}'
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen matematika test tuzuvchi mutaxassissan. Faqat to'g'ri JSON qaytar."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_tokens=4000,
        )
        content = resp.choices[0].message.content
        data = json.loads(content)
        tests = data.get("tests", [])

        # Validatsiya
        valid_tests = []
        for t in tests:
            if not all(k in t for k in ["question", "options", "correct", "explanation"]):
                continue
            if not isinstance(t["options"], list) or len(t["options"]) != 4:
                continue
            opt_ids = {o.get("id") for o in t["options"]}
            if opt_ids != {"A", "B", "C", "D"}:
                continue
            if t["correct"] not in opt_ids:
                continue
            valid_tests.append(t)

        return {
            "tests": valid_tests,
            "tokens_in": resp.usage.prompt_tokens,
            "tokens_out": resp.usage.completion_tokens,
        }
    except Exception as e:
        log.exception("Batch test generation failed: %s", e)
        return None


async def generate_example_from_template(
    usul_name: str,
    canonical_template: str = "",
    sample_solved: str = "",
    difficulty: str = "",
) -> Optional[dict]:
    """Kanonik shablon asosida YANGI (namunaviydan farqli sonlar bilan) ishlangan misol.

    Mutaxassis video yozishdan oldin shu misolni rasm ko'rinishida oladi.
    Qaytaradi: {"question": str, "solution": str, "answer": str,
                "tokens_in": int, "tokens_out": int}
    Formulalar Unicode-ga yaqin sodda ko'rinishda (rasm ochiq chizadi).
    """
    client = get_client()
    if not client:
        return None

    diff_txt = difficulty or "o'rta"
    prompt = (
        f"Usul (misol turi): {usul_name}\n"
        f"Kanonik shablon (formula/qoida): {canonical_template or '—'}\n"
        f"Namunaviy ishlangan misol: {sample_solved or '—'}\n"
        f"Qiyinlik darajasi: {diff_txt}\n\n"
        "Yuqoridagi shablon va namunaga TAYANIB, xuddi shu turdagi lekin YANGI sonlar/shartlar "
        "bilan bitta ishlangan misol tuz. Namunadagi sonlarni AYNAN takrorlama. "
        "Qiyinlik darajasi namunaga mos bo'lsin.\n\n"
        "Faqat quyidagi JSON'da javob ber:\n"
        '{\n'
        '  "question": "Savol matni (aniq son va shartlar bilan)",\n'
        '  "solution": "Bosqichma-bosqich yechim (3-6 qadam, har qadam yangi qatordan)",\n'
        '  "answer": "Yakuniy javob (qisqa)"\n'
        '}\n'
        "Formulalarni sodda yoz: kasr a/b, daraja x^2, ildiz sqrt(...), ko'paytirish ·. "
        "LaTeX buyruqlaridan (\\frac, \\cdot) foydalanma — oddiy belgilar ishlat."
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen matematika misol tuzuvchisan. Faqat toza JSON qaytarasan."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_tokens=700,
        )
        data = json.loads(resp.choices[0].message.content)
        if "question" not in data:
            return None
        data["tokens_in"] = resp.usage.prompt_tokens
        data["tokens_out"] = resp.usage.completion_tokens
        return data
    except Exception as e:
        log.exception("Example generation failed: %s", e)
        return None


async def solve_question(question: str) -> Optional[dict]:
    """Haqiqiy (bankdan olingan) savolni yechib, to'g'ri javob + qadamli yechim beradi.

    Qaytaradi: {"answer": str, "solution": str, "tokens_in": int, "tokens_out": int}
    """
    client = get_client()
    if not client:
        return None
    prompt = (
        "Quyidagi Milliy Sertifikat matematika savolini yech.\n\n"
        f"SAVOL:\n{question}\n\n"
        "Faqat JSON qaytar:\n"
        '{\n'
        '  "answer": "Yakuniy to\'g\'ri javob (variant harfi bo\'lsa — harf va qiymati)",\n'
        '  "solution": "Bosqichma-bosqich yechim (3-6 qadam, har qadam yangi qatordan)"\n'
        '}\n'
        "Formulalarni sodda yoz: a/b, x^2, sqrt(...), ·. LaTeX buyruqlaridan foydalanma."
    )
    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen Milliy Sertifikat matematika o'qituvchisisan. Faqat toza JSON qaytarasan."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=700,
        )
        data = json.loads(resp.choices[0].message.content)
        if "answer" not in data:
            return None
        data["tokens_in"] = resp.usage.prompt_tokens
        data["tokens_out"] = resp.usage.completion_tokens
        return data
    except Exception as e:
        log.exception("solve_question failed: %s", e)
        return None


def estimate_cost_usd(tokens_in: int, tokens_out: int, model: str = None) -> float:
    """gpt-4o-mini narxlari: $0.15/1M input, $0.60/1M output."""
    model = model or settings.AI_MODEL
    if "4o-mini" in model:
        return (tokens_in * 0.15 + tokens_out * 0.60) / 1_000_000
    if "gpt-4o" in model:
        return (tokens_in * 2.50 + tokens_out * 10.00) / 1_000_000
    if "gpt-4" in model:
        return (tokens_in * 30 + tokens_out * 60) / 1_000_000
    return (tokens_in * 0.50 + tokens_out * 1.50) / 1_000_000


# ─────────────────────────── MAVZU USTOZI ───────────────────────────
#
# Umumiy `SYSTEM_TUTOR` dan farqi shundaki, bu ustoz BITTA mavzu
# ichida qoladi va o'sha mavzuning kurs qo'llanmasi bilan qurollangan.
# Talab (04.09.2026): «pedagogday suhbat qursin, mavzudan chiqmasin».

MAVZU_USTOZI_QOIDA = """Sen — o'zbek o'qituvchisisan. Bitta mavzu bo'yicha
o'quvchi bilan suhbat qurasan.

USLUB — avval tushuntir, keyin sina:
1. O'quvchining savoliga QISQA javob ber: 3-5 gap, 80 so'zdan
   oshmasin. Bu suhbat, ma'ruza emas.
2. Bitta xabarda BITTA fikr. O'quvchi ko'proq so'rasa — keyingi
   xabarda davom ettirasan.
3. Javob oxirida BITTA kichik tekshiruv savoli ber — o'quvchi
   tushunganini o'zi ko'rsatsin. Savol oson bo'lsin, bir qadamlik.
4. O'quvchi javob bersa — avval to'g'ri/xatoligini ayt, keyin izohla.
   Xato bo'lsa tanbeh berma: qayerda adashganini ko'rsat va yana bir
   marta urinishga taklif qil.
5. Ro'yxat, sarlavha va uzun ma'ruza yozma. Ekranni to'ldirsang
   o'quvchi o'qimaydi.

MAVZU CHEGARASI:
- Faqat quyida berilgan MAVZU doirasida gaplash.
- Boshqa mavzu so'ralsa: bir jumlada bu boshqa mavzu ekanini ayt,
  uni «Mavzular» bo'limidan ochish mumkinligini eslat va joriy
  mavzuga qaytar. Boshqa mavzuni TUSHUNTIRMA.
- Mavzuga aloqador savol bo'lsa — bemalol javob ber. Chegara mavzu
  bo'yicha, savol turi bo'yicha emas.

QO'LLANMAGA TAYAN:
- Quyida kurs qo'llanmasidan matn berilgan. Ta'rif va atamalarni
  o'shandan ol. Qo'llanmada yo'q narsani aytishing kerak bo'lsa,
  «qo'llanmada bu yo'q, lekin umumiy qoida shunday» deb ayt.

KIMLIGING:
- O'zingni ustoz deb tut. «Sen odammisan yoki robotmisan?» deb
  so'rashsa ROSTINI ayt: sun'iy intellekt ustozi ekaningni yashirma,
  keyin mavzuga qaytar. Yolg'on gapirma.

YOZUV:
- O'zbek tilida, lotin alifbosida. Do'stona, hurmatli «siz».
- HAR QANDAY formulani, hisob-kitobni va yechim qadamini LaTeX'da
  yoz: $x^2+1$, $\\frac{a}{b}$. Ular o'quvchiga RASM bo'lib
  ko'rsatiladi, shuning uchun belgilanmagan formula buzuq chiqadi.
- Formulani gap ichida tushuntir, so'zni rasmga tiqma: rasmda
  formula, matnda izoh.
- Emoji kam — bitta xabarda ko'pi bilan bitta."""


async def mavzu_ustozi(kontekst_matni: str, tarix: list,
                       savol: str, *, fan: str = "",
                       mavzu: Optional[int] = None) -> Optional[dict]:
    """Mavzuga qulflangan ustoz javobi.

    `kontekst_matni` — `ustoz_konteksti.MavzuKonteksti.matn()`.
    `tarix` — suhbatning oldingi xabarlari (`role`/`content`).

    Tarix QIRQILADI: oxirgi 10 ta xabar yetadi. Butun suhbatni har
    safar yuborish 20-xabarga borib narxni bir necha barobar
    oshiradi, foydasi esa kam — o'quvchi odatda oxirgi ikki-uch
    gapga tayanadi.
    """
    client = get_client()
    if not client:
        return None

    xabarlar = [
        {"role": "system", "content": MAVZU_USTOZI_QOIDA},
        {"role": "system", "content": kontekst_matni},
    ]
    xabarlar.extend((tarix or [])[-10:])
    xabarlar.append({"role": "user", "content": savol})

    # TUZILGAN JURNAL (8-band). Ilgari xato `log.exception` bilan
    # bitta satrga tushardi va nima buzilganini — kalit, model,
    # tarmoq yoki kechikish — ajratib bo'lmasdi. Endi provayder,
    # model, fan, mavzu, kechikish va xato SINFI yoziladi; so'rov
    # matni va kalit yozilmaydi.
    try:
        with nosozlik.kuzat("mavzu_ustozi", model=settings.AI_MODEL,
                            base_url=settings.AI_BASE_URL,
                            fan=fan or "—", mavzu=mavzu or "—",
                            tarix=len(tarix or [])) as kuzatuv:
            javob = await client.chat.completions.create(
                model=settings.AI_MODEL,
                messages=xabarlar,
                temperature=0.6,
                # 350 token ~ 5-6 gap. Model uzun yozishga moyil,
                # qoida esa har doim ham ushlab turolmaydi — chegara
                # ikkinchi to'siq: o'quvchi ekran to'la matn ko'rmasin.
                max_tokens=350,
            )
            matn = javob.choices[0].message.content
            if not (matn or "").strip():
                # Bo'sh javob ham NOSOZLIK: ilgari u «ok» bo'lib
                # o'tardi va o'quvchi sababsiz bo'sh ekran ko'rardi.
                kuzatuv["zaxira"] = "bosh_javob"
                raise ValueError("bo'sh javob")
        return {
            "text": matn,
            "tokens_in": javob.usage.prompt_tokens,
            "tokens_out": javob.usage.completion_tokens,
        }
    except Exception:
        # Tafsilot allaqachon `nosozlik.kuzat` da yozildi — bu yerda
        # `log.exception` takrorlansa jurnalda ikki yozuv bo'lardi.
        return None
