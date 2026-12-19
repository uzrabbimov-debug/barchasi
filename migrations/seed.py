"""Seed data: birinchi marta ishga tushirilganda DB ga test ma'lumotlar yuklash."""
from sqlalchemy import select, func
from bot.database import SessionLocal, Topic, Test, Badge, Subject, SpeakingPhrase


SUBJECTS_DATA = [
    {"id": 1, "code": "math", "name_uz_lat": "Matematika", "name_uz_cyr": "Математика",
     "icon": "🧮", "description": "DTM matematika tayyorlov", "order": 1, "is_active": True},
    {"id": 2, "code": "english", "name_uz_lat": "Ingliz tili", "name_uz_cyr": "Инглиз тили",
     "icon": "🇬🇧", "description": "CEFR A1-C1 Milliy Sertifikat tayyorlov", "order": 2, "is_active": False},
    {"id": 3, "code": "math_sert", "name_uz_lat": "Matematika — darslik kursi", "name_uz_cyr": "Математика МС",
     "icon": "📐", "description": "Milliy Sertifikat matematika — promokod test bazasi", "order": 3, "is_active": True},
]


# Matematika Milliy Sertifikat (3-fan) seksiyalari
MATH_SERT_TOPICS_DATA = [
    {"code": "ms_arithmetic", "subject_id": 3, "name_uz_lat": "Arifmetika",
     "name_uz_cyr": "Арифметика", "icon": "🔢", "order": 1,
     "description": "Sonlar, foiz, nisbat"},
    {"code": "ms_algebra", "subject_id": 3, "name_uz_lat": "Algebra",
     "name_uz_cyr": "Алгебра", "icon": "📐", "order": 2,
     "description": "Tenglamalar va ifodalar"},
    {"code": "ms_equations", "subject_id": 3, "name_uz_lat": "Tenglamalar va sistemalar",
     "name_uz_cyr": "Тенгламалар", "icon": "⚖️", "order": 3,
     "description": "Chiziqli va kvadrat tenglamalar"},
    {"code": "ms_functions", "subject_id": 3, "name_uz_lat": "Funksiyalar",
     "name_uz_cyr": "Функциялар", "icon": "📈", "order": 4,
     "description": "Chiziqli, kvadrat, trigonometrik funksiyalar"},
    {"code": "ms_geometry", "subject_id": 3, "name_uz_lat": "Geometriya",
     "name_uz_cyr": "Геометрия", "icon": "📏", "order": 5,
     "description": "Planimetriya va stereometriya"},
    {"code": "ms_word_problems", "subject_id": 3, "name_uz_lat": "Matnli masalalar",
     "name_uz_cyr": "Матнли масалалар", "icon": "💭", "order": 6,
     "description": "Harakat, ish, aralashma masalalari"},
    {"code": "ms_statistics", "subject_id": 3, "name_uz_lat": "Statistika va ehtimol",
     "name_uz_cyr": "Статистика", "icon": "🎲", "order": 7,
     "description": "O'rtacha, ehtimol, diagrammlar"},
    {"code": "ms_logic", "subject_id": 3, "name_uz_lat": "Mantiqiy masalalar",
     "name_uz_cyr": "Мантиқий", "icon": "🧠", "order": 8,
     "description": "Logika va mantiq"},
]


# Milliy Sertifikat (Ingliz tili) seksiyalari
ENGLISH_TOPICS_DATA = [
    {"code": "eng_reading", "subject_id": 2, "name_uz_lat": "Reading (O'qish)",
     "name_uz_cyr": "Reading", "icon": "📖", "order": 1,
     "description": "Matn o'qib tushunish — CEFR A2-C1"},
    {"code": "eng_listening", "subject_id": 2, "name_uz_lat": "Listening (Tinglash)",
     "name_uz_cyr": "Listening", "icon": "🎧", "order": 2,
     "description": "Ingliz tilini eshitib tushunish"},
    {"code": "eng_grammar", "subject_id": 2, "name_uz_lat": "Use of English (Grammatika)",
     "name_uz_cyr": "Grammar", "icon": "📝", "order": 3,
     "description": "Grammatik tuzilmalar, zamonlar, gap qurish"},
    {"code": "eng_vocabulary", "subject_id": 2, "name_uz_lat": "Vocabulary (So'z boyligi)",
     "name_uz_cyr": "Vocabulary", "icon": "📔", "order": 4,
     "description": "So'z birikmalari, idiomalar, sinonim/antonim"},
    {"code": "eng_writing", "subject_id": 2, "name_uz_lat": "Writing (Yozish)",
     "name_uz_cyr": "Writing", "icon": "✍️", "order": 5,
     "description": "Essay, formal/informal letter, report"},
]


SPEAKING_PHRASES = [
    # Beginner (A1-A2)
    ("Hello, how are you today?", "A1", "greeting"),
    ("My name is Sohib, nice to meet you.", "A1", "introduction"),
    ("I am learning English every day.", "A1", "self"),
    ("The weather is beautiful today.", "A1", "weather"),
    ("I have two brothers and one sister.", "A1", "family"),

    # Intermediate (A2-B1)
    ("I usually wake up at seven in the morning.", "A2", "daily"),
    ("Could you please help me with this question?", "A2", "request"),
    ("She has been working here for five years.", "B1", "experience"),
    ("If I had more time, I would travel around the world.", "B1", "conditional"),
    ("The book I read last week was very interesting.", "B1", "story"),

    # Upper-Intermediate (B2)
    ("Despite the challenges, we managed to complete the project on time.", "B2", "achievement"),
    ("Education plays a crucial role in shaping our future.", "B2", "opinion"),
    ("I think technology has dramatically changed our lives.", "B2", "opinion"),
    ("The conference will be held at the Hilton hotel next Friday.", "B2", "announcement"),
    ("It is essential to learn from our mistakes and move forward.", "B2", "wisdom"),

    # Advanced (C1)
    ("The implications of climate change on global ecosystems are profound and far-reaching.", "C1", "academic"),
    ("Notwithstanding the difficulties, perseverance ultimately leads to success.", "C1", "academic"),
]



TOPICS_DATA = [
    {"code": "algebra", "name_uz_lat": "Algebra", "name_uz_cyr": "Алгебра", "icon": "📐", "order": 1,
     "description": "Tenglamalar, ko'phadlar, funksiyalar"},
    {"code": "planimetry", "name_uz_lat": "Planimetriya", "name_uz_cyr": "Планиметрия", "icon": "📏", "order": 2,
     "description": "Tekislikdagi geometriya"},
    {"code": "stereometry", "name_uz_lat": "Stereometriya", "name_uz_cyr": "Стереометрия", "icon": "🧊", "order": 3,
     "description": "Fazoda geometriya"},
    {"code": "trigonometry", "name_uz_lat": "Trigonometriya", "name_uz_cyr": "Тригонометрия", "icon": "📊", "order": 4,
     "description": "Trigonometrik funksiyalar va tenglamalar"},
    {"code": "analysis", "name_uz_lat": "Matematik analiz", "name_uz_cyr": "Математик анализ", "icon": "📈", "order": 5,
     "description": "Limit, hosila, integral"},
    {"code": "combinatorics", "name_uz_lat": "Kombinatorika", "name_uz_cyr": "Комбинаторика", "icon": "🎲", "order": 6,
     "description": "O'rinlashtirishlar, gruppalashlar"},
    {"code": "probability", "name_uz_lat": "Ehtimollar nazariyasi", "name_uz_cyr": "Эҳтимоллар назарияси", "icon": "🎯", "order": 7,
     "description": "Ehtimol va statistika"},
    {"code": "logarithms", "name_uz_lat": "Logarifmlar", "name_uz_cyr": "Логарифмлар", "icon": "🔢", "order": 8,
     "description": "Logarifmik tenglamalar va tengsizliklar"},
]


SAMPLE_TESTS = [
    # Algebra
    {
        "topic_code": "algebra",
        "question_text": "Tenglamani yeching: x² - 5x + 6 = 0",
        "options": [
            {"id": "A", "text": "x = 1, 2"},
            {"id": "B", "text": "x = 2, 3"},
            {"id": "C", "text": "x = 3, 4"},
            {"id": "D", "text": "x = -2, -3"},
        ],
        "correct_option_id": "B",
        "explanation": "Vyetta teoremasi: x₁ + x₂ = 5, x₁·x₂ = 6. Bu shartlarni qondiradigan sonlar: 2 va 3.\nTekshiruv: (x-2)(x-3) = x² - 5x + 6 ✓",
        "difficulty": -0.5,
    },
    {
        "topic_code": "algebra",
        "question_text": "Agar 3^x = 27 bo'lsa, x = ?",
        "options": [
            {"id": "A", "text": "2"},
            {"id": "B", "text": "3"},
            {"id": "C", "text": "9"},
            {"id": "D", "text": "27"},
        ],
        "correct_option_id": "B",
        "explanation": "27 = 3³ ekanligini bilamiz. Demak 3^x = 3³ → x = 3",
        "difficulty": -1.0,
    },
    {
        "topic_code": "algebra",
        "question_text": "(a+b)² formulasi qaysi?",
        "options": [
            {"id": "A", "text": "a² + b²"},
            {"id": "B", "text": "a² + 2ab + b²"},
            {"id": "C", "text": "a² - 2ab + b²"},
            {"id": "D", "text": "a² + ab + b²"},
        ],
        "correct_option_id": "B",
        "explanation": "Yig'indining kvadrati formulasi: (a+b)² = a² + 2ab + b²\nBuni (a+b)(a+b) ni ochib chiqarsangiz osongina ko'rsatish mumkin.",
        "difficulty": -1.5,
    },
    {
        "topic_code": "algebra",
        "question_text": "log₂(8) = ?",
        "options": [
            {"id": "A", "text": "2"},
            {"id": "B", "text": "3"},
            {"id": "C", "text": "4"},
            {"id": "D", "text": "8"},
        ],
        "correct_option_id": "B",
        "explanation": "log₂(8) — bu 2 ni nechinchi darajaga ko'targanda 8 chiqishini topish.\n2³ = 8, demak log₂(8) = 3",
        "difficulty": -0.8,
    },
    # Planimetry
    {
        "topic_code": "planimetry",
        "question_text": "To'rtburchakning ichki burchaklari yig'indisi necha gradus?",
        "options": [
            {"id": "A", "text": "180°"},
            {"id": "B", "text": "270°"},
            {"id": "C", "text": "360°"},
            {"id": "D", "text": "540°"},
        ],
        "correct_option_id": "C",
        "explanation": "n-burchak ichki burchaklari yig'indisi: (n-2)·180°\nTo'rtburchak uchun: (4-2)·180° = 360°",
        "difficulty": -1.2,
    },
    {
        "topic_code": "planimetry",
        "question_text": "Tomonlari 3 va 4 bo'lgan to'g'ri burchakli uchburchakning gipotenuzasi qancha?",
        "options": [
            {"id": "A", "text": "5"},
            {"id": "B", "text": "6"},
            {"id": "C", "text": "7"},
            {"id": "D", "text": "12"},
        ],
        "correct_option_id": "A",
        "explanation": "Pifagor teoremasi: c² = a² + b²\nc² = 3² + 4² = 9 + 16 = 25\nc = √25 = 5",
        "difficulty": -1.0,
    },
    {
        "topic_code": "planimetry",
        "question_text": "Radiusi 5 sm bo'lgan doiraning yuzi taxminan?",
        "options": [
            {"id": "A", "text": "15.7 sm²"},
            {"id": "B", "text": "31.4 sm²"},
            {"id": "C", "text": "78.5 sm²"},
            {"id": "D", "text": "100 sm²"},
        ],
        "correct_option_id": "C",
        "explanation": "Doira yuzi: S = π·r²\nS = 3.14 · 25 = 78.5 sm²",
        "difficulty": -0.5,
    },
    # Stereometry
    {
        "topic_code": "stereometry",
        "question_text": "Qirrasi 3 bo'lgan kubning hajmi qancha?",
        "options": [
            {"id": "A", "text": "9"},
            {"id": "B", "text": "12"},
            {"id": "C", "text": "27"},
            {"id": "D", "text": "81"},
        ],
        "correct_option_id": "C",
        "explanation": "Kub hajmi: V = a³ (qirrasining kubi)\nV = 3³ = 27",
        "difficulty": -1.5,
    },
    {
        "topic_code": "stereometry",
        "question_text": "Sharning hajm formulasini ko'rsating",
        "options": [
            {"id": "A", "text": "V = 4πr²"},
            {"id": "B", "text": "V = (4/3)πr³"},
            {"id": "C", "text": "V = πr²h"},
            {"id": "D", "text": "V = (1/3)πr²h"},
        ],
        "correct_option_id": "B",
        "explanation": "Shar hajmi: V = (4/3)·π·r³\nA varianti — shar SIRTI formulasi.\nC — silindr hajmi.\nD — konus hajmi.",
        "difficulty": 0.2,
    },
    # Trigonometry
    {
        "topic_code": "trigonometry",
        "question_text": "sin(30°) qanchaga teng?",
        "options": [
            {"id": "A", "text": "0"},
            {"id": "B", "text": "1/2"},
            {"id": "C", "text": "√2/2"},
            {"id": "D", "text": "√3/2"},
        ],
        "correct_option_id": "B",
        "explanation": "Asosiy qiymatlar:\nsin(0°)=0, sin(30°)=1/2, sin(45°)=√2/2, sin(60°)=√3/2, sin(90°)=1",
        "difficulty": -1.5,
    },
    {
        "topic_code": "trigonometry",
        "question_text": "sin²(x) + cos²(x) = ?",
        "options": [
            {"id": "A", "text": "0"},
            {"id": "B", "text": "1"},
            {"id": "C", "text": "x"},
            {"id": "D", "text": "2x"},
        ],
        "correct_option_id": "B",
        "explanation": "Bu — asosiy trigonometrik aynanlik:\nsin²(x) + cos²(x) = 1\n(har qanday x uchun)",
        "difficulty": -1.0,
    },
    {
        "topic_code": "trigonometry",
        "question_text": "tan(45°) = ?",
        "options": [
            {"id": "A", "text": "0"},
            {"id": "B", "text": "1"},
            {"id": "C", "text": "√2"},
            {"id": "D", "text": "Aniqlanmagan"},
        ],
        "correct_option_id": "B",
        "explanation": "tan(45°) = sin(45°)/cos(45°) = (√2/2)/(√2/2) = 1",
        "difficulty": -1.2,
    },
    # Analysis
    {
        "topic_code": "analysis",
        "question_text": "f(x) = x² funksiyaning hosilasi nima?",
        "options": [
            {"id": "A", "text": "x"},
            {"id": "B", "text": "2x"},
            {"id": "C", "text": "x²"},
            {"id": "D", "text": "x³/3"},
        ],
        "correct_option_id": "B",
        "explanation": "Asosiy hosila qoidasi: (x^n)' = n·x^(n-1)\nDemak (x²)' = 2·x^(2-1) = 2x",
        "difficulty": -0.5,
    },
    {
        "topic_code": "analysis",
        "question_text": "∫ x dx = ?",
        "options": [
            {"id": "A", "text": "x + C"},
            {"id": "B", "text": "x²/2 + C"},
            {"id": "C", "text": "x² + C"},
            {"id": "D", "text": "1 + C"},
        ],
        "correct_option_id": "B",
        "explanation": "Integrallash qoidasi: ∫ x^n dx = x^(n+1)/(n+1) + C\nDemak ∫ x dx = x²/2 + C",
        "difficulty": 0.0,
    },
    # Combinatorics
    {
        "topic_code": "combinatorics",
        "question_text": "5 ta turli kitobni qancha usulda joylash mumkin?",
        "options": [
            {"id": "A", "text": "5"},
            {"id": "B", "text": "25"},
            {"id": "C", "text": "120"},
            {"id": "D", "text": "3125"},
        ],
        "correct_option_id": "C",
        "explanation": "n ta turli element o'rinlashtirishlari soni: n!\n5! = 5·4·3·2·1 = 120",
        "difficulty": -0.5,
    },
    # Probability
    {
        "topic_code": "probability",
        "question_text": "Tangani 2 marta tashlanganida ikkala marta 'gerb' tushish ehtimoli qancha?",
        "options": [
            {"id": "A", "text": "1/4"},
            {"id": "B", "text": "1/2"},
            {"id": "C", "text": "1/3"},
            {"id": "D", "text": "1"},
        ],
        "correct_option_id": "A",
        "explanation": "Mustaqil hodisalar ehtimoli — ko'paytma:\nP(2 ta gerb) = (1/2) · (1/2) = 1/4",
        "difficulty": -0.5,
    },
    # Logarithms
    {
        "topic_code": "logarithms",
        "question_text": "log(a·b) = ?",
        "options": [
            {"id": "A", "text": "log(a) + log(b)"},
            {"id": "B", "text": "log(a) · log(b)"},
            {"id": "C", "text": "log(a) - log(b)"},
            {"id": "D", "text": "log(a)/log(b)"},
        ],
        "correct_option_id": "A",
        "explanation": "Logarifm qoidalari:\nlog(a·b) = log(a) + log(b)\nlog(a/b) = log(a) - log(b)\nlog(a^n) = n·log(a)",
        "difficulty": -0.8,
    },
]


BADGES_DATA = [
    {"code": "first_test", "name": "Birinchi qadam", "description": "Birinchi testingizni ishladingiz", "icon": "🚀", "xp_reward": 20},
    {"code": "streak_7", "name": "7 kunlik streak", "description": "7 kun ketma-ket faollik", "icon": "🔥", "xp_reward": 100},
    {"code": "streak_30", "name": "30 kunlik chempion", "description": "30 kun ketma-ket", "icon": "💎", "xp_reward": 500},
    {"code": "tests_100", "name": "100 test", "description": "100 ta test ishladingiz", "icon": "🎯", "xp_reward": 200},
    {"code": "tests_1000", "name": "Test ustasi", "description": "1000 ta test ishladingiz", "icon": "🏆", "xp_reward": 1000},
    {"code": "perfect_10", "name": "10/10 mukammal", "description": "10 ta savol ketma-ket to'g'ri", "icon": "⭐", "xp_reward": 150},
    {"code": "premium_join", "name": "Premium a'zo", "description": "Premium tarifga qo'shildingiz", "icon": "💎", "xp_reward": 50},
    {"code": "topic_master", "name": "Mavzu ustasi", "description": "Bir mavzuda 90%+ aniqlik", "icon": "🎓", "xp_reward": 300},
    {"code": "early_bird", "name": "Ertalabchi", "description": "Soat 6-9 oralig'ida 5 ta test", "icon": "🌅", "xp_reward": 50},
    {"code": "night_owl", "name": "Tungi ish", "description": "Soat 23-2 oralig'ida 5 ta test", "icon": "🦉", "xp_reward": 50},
]


async def run_seed():
    async with SessionLocal() as session:
        # Subjects (Matematika + Ingliz tili)
        for s in SUBJECTS_DATA:
            exists = (await session.execute(
                select(Subject).where(Subject.code == s["code"])
            )).scalar_one_or_none()
            if not exists:
                session.add(Subject(**s))
        await session.commit()

        # Speaking phrases (karaoke) — Ingliz tili
        existing_phrases = (await session.execute(select(func.count()).select_from(SpeakingPhrase))).scalar()
        if existing_phrases == 0:
            for text, level, category in SPEAKING_PHRASES:
                session.add(SpeakingPhrase(
                    subject_id=1,
                    text=text,
                    language="en",
                    level=level,
                    category=category,
                ))
            await session.commit()
            print(f"[seed] {len(SPEAKING_PHRASES)} ta karaoke phrase qo'shildi")

        # Topics
        existing = (await session.execute(select(func.count()).select_from(Topic))).scalar()
        if existing == 0:
            for t in TOPICS_DATA:
                session.add(Topic(**t))
            await session.commit()
            print(f"[seed] {len(TOPICS_DATA)} ta mavzu qo'shildi")

        # Ingliz tili topiclari
        for t_data in ENGLISH_TOPICS_DATA:
            exists = (await session.execute(
                select(Topic).where(Topic.code == t_data["code"])
            )).scalar_one_or_none()
            if not exists:
                session.add(Topic(**t_data))
        await session.commit()

        # Matematika Milliy Sertifikat topiclari
        for t_data in MATH_SERT_TOPICS_DATA:
            exists = (await session.execute(
                select(Topic).where(Topic.code == t_data["code"])
            )).scalar_one_or_none()
            if not exists:
                session.add(Topic(**t_data))
        await session.commit()

        # Topic mapping
        topics = {t.code: t.id for t in (await session.execute(select(Topic))).scalars().all()}

        # Tests
        existing_tests = (await session.execute(select(func.count()).select_from(Test))).scalar()
        if existing_tests == 0:
            for t_data in SAMPLE_TESTS:
                topic_id = topics.get(t_data["topic_code"])
                if topic_id:
                    test = Test(
                        topic_id=topic_id,
                        question_text=t_data["question_text"],
                        options=t_data["options"],
                        correct_option_id=t_data["correct_option_id"],
                        explanation=t_data["explanation"],
                        difficulty=t_data.get("difficulty", 0.0),
                        source="seed",
                        is_published=True,
                    )
                    session.add(test)
            await session.commit()
            print(f"[seed] {len(SAMPLE_TESTS)} ta test qo'shildi")

        # Badges
        existing_badges = (await session.execute(select(func.count()).select_from(Badge))).scalar()
        if existing_badges == 0:
            for b in BADGES_DATA:
                session.add(Badge(**b))
            await session.commit()
            print(f"[seed] {len(BADGES_DATA)} ta badge qo'shildi")
