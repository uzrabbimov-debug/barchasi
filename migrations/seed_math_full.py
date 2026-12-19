"""Matematika — TO'LIQ o'quv dasturi: 108 mavzu, 14 blok.

Manba: rasmiy qo'llanmalar mundarijasi (3 Algebra + 1 Geometriya).
Tartib: oddiydan murakkabga — har blok oldingisiga tayanadi.
Adaptiv sikl shu `order` bo'yicha ochiladi (80% → keyingi mavzu).

Ishlatish:  PYTHONPATH=. python migrations/seed_math_full.py
"""
import asyncio
from sqlalchemy import select
from bot.database import SessionLocal, Subject, Topic, init_db

SUBJECT_CODE = "math"   # Matematika (DTM)

# (blok_no, blok_nomi, icon, [mavzu nomlari...])
BLOCKS = [
    (1, "Sonlar va arifmetika", "🔢", [
        "Natural sonlar va ular ustida amallar",
        "Bo'linish belgilari, tub va murakkab sonlar",
        "Sonlarni tub ko'paytuvchilarga ajratish, EKUB va EKUK",
        "Bo'linuvchanlik. Natural bo'luvchilar soni va yig'indisi",
        "Qoldiqli bo'lish. Oxirgi raqam",
        "Oddiy kasrlar va ular ustida amallar",
        "O'nli kasrlar, davriy kasrlar. Haqiqiy sonlar",
        "Ratsional sonlar va ular ustida amallar",
        "Nisbat, proporsiya, qism va foiz",
        "Geometrik shakllar (kirish)",
    ]),
    (2, "Algebraik ifodalar", "✖️", [
        "Daraja va uning xossalari (1-qism)",
        "Daraja va uning xossalari (2-qism)",
        "O'lchov birliklar. Birhadlar va algebraik ifodalar",
        "Ko'phadlar va ular ustida amallar",
        "Qisqa ko'paytirish formulalari (1-qism)",
        "Qisqa ko'paytirish formulalari (2-qism)",
        "Ko'paytuvchilarga ajratish (1-qism)",
        "Ko'paytuvchilarga ajratish (2-qism)",
        "Algebraik kasrlar (1-qism)",
        "Algebraik kasrlar (2-qism)",
    ]),
    (3, "Chiziqli tenglama va funksiya", "📊", [
        "Chiziqli tenglamalar",
        "Chiziqli tenglamalar sistemasi",
        "Matnli masalalar (tenglama orqali)",
        "Chiziqli tengsizlik va sistemasi",
        "Chiziqli funksiya, grafigi va xossalari",
    ]),
    (4, "Ildiz va kvadrat tenglama", "√", [
        "Arifmetik kvadrat ildiz va xossalari",
        "Ildizli ifodalar",
        "Kvadrat tenglama va ildizlari",
        "Viyet teoremasi",
    ]),
    (5, "Ratsional va modulli tenglamalar", "⚖️", [
        "Ratsional tenglamalar",
        "Ikkinchi va yuqori darajali tenglamalar sistemasi",
        "Ko'phadlar (chuqurroq)",
        "Ratsional tengsizliklar (1-qism)",
        "Ratsional tengsizliklar (2-qism)",
        "Kvadrat funksiya",
        "Parametrli tenglama va tengsizliklar",
        "Modulli ifodalar va tenglamalar",
        "Modulli tengsizliklar",
    ]),
    (6, "Daraja, irratsional, progressiya", "🔀", [
        "Ratsional ko'rsatkichli daraja va xossalari",
        "Irratsional tenglamalar",
        "Irratsional tengsizliklar",
        "Arifmetik progressiya",
        "Arifmetik progressiya yig'indisi",
        "Geometrik progressiya",
        "Matnli masalalar (progressiya / aralash)",
    ]),
    (7, "Funksiyalar", "📈", [
        "Funksiya (1-qism)",
        "Funksiya (2-qism)",
        "Funksiya (3-qism)",
    ]),
    (8, "Ko'rsatkichli va logarifmik", "🔺", [
        "Ko'rsatkichli tenglama",
        "Ko'rsatkichli tengsizliklar",
        "Logarifmlar: hisoblash masalalari",
        "Logarifmik shakl almashtirish",
        "Logarifmik funksiya va xossalari",
        "Logarifmik tenglamalar",
        "Logarifmik tengsizliklar",
    ]),
    (9, "Trigonometriya", "📐", [
        "Trigonometriya. Asosiy tushunchalar",
        "Trigonometrik funksiya qiymatlari",
        "Asosiy trigonometrik ayniyatlar",
        "Keltirish formulalari. Sinus/kosinus teoremasi",
        "Qo'shish formulalari",
        "Ikkilangan burchak formulalari",
        "Yig'indi va ko'paytma formulalari",
        "Yarim burchak formulalari",
        "Teskari trigonometrik funksiyalar",
        "Trigonometrik funksiyalar va xossalari",
        "Trigonometrik tenglamalar (1-qism)",
        "Trigonometrik tenglamalar (2-qism)",
        "Trigonometrik tengsizliklar",
    ]),
    (10, "Matematik analiz", "📉", [
        "Hosila. Sodda funksiyalar hosilasi",
        "Murakkab funksiya hosilasi",
        "Funksiyani tekshirish",
        "Hosilaning geometrik va mexanik ma'nosi",
        "Boshlang'ich funksiya va integral (1-qism)",
        "Boshlang'ich funksiya va integral (2-qism)",
        "Aniq integral va egri chiziqli trapetsiya yuzi",
    ]),
    (11, "Kombinatorika va ehtimollar", "🎲", [
        "Kombinatorika",
        "Kombinatorika va Nyuton binomi",
        "To'plamlar va ehtimollar nazariyasi",
    ]),
    (12, "Geometriya: uchburchak", "📏", [
        "Burchaklar va masofalar",
        "Parallel to'g'ri chiziqlarda burchaklar",
        "Uchburchakda burchaklar",
        "Uchburchak tengsizligi",
        "To'g'ri burchakli uchburchak",
        "Sinuslar va kosinuslar teoremasi",
        "Uchburchak yuzi (1-qism)",
        "Uchburchak bissektrisasi va xossalari",
        "Uchburchak medianasi va xossalari",
        "Uchburchaklar o'xshashligi",
        "Uchburchak yuzi (2-qism)",
    ]),
    (13, "Geometriya: to'rtburchak va aylana", "⬜", [
        "To'rtburchaklar",
        "Romb va xossalari",
        "Parallelogramm va xossalari",
        "Trapetsiya",
        "Trapetsiya yuzi",
        "Ko'pburchaklar",
        "Aylana va doira",
        "Aylanada burchaklar",
        "Vatar, urinma va kesuvchi xossalari",
        "Uchburchakka ichki chizilgan aylana",
        "Uchburchakka tashqi chizilgan aylana",
        "To'rtburchak va aylana",
        "Trapetsiya va aylana",
        "Ko'pburchak va aylana",
    ]),
    (14, "Koordinata va vektorlar", "🧭", [
        "Koordinatalar sistemasi",
        "Vektorlar (1-qism)",
        "Vektorlar (2-qism)",
        "To'g'ri chiziq va aylana tenglamasi",
        "Cheva, Menelay, Karno va Styuart teoremalari",
    ]),
]


async def run():
    await init_db()
    async with SessionLocal() as s:
        subject = (await s.execute(
            select(Subject).where(Subject.code == SUBJECT_CODE)
        )).scalar_one_or_none()
        if not subject:
            print(f"❌ '{SUBJECT_CODE}' fani topilmadi. Avval seed.py ni ishga tushiring.")
            return

        added = updated = 0
        order = 0
        for block_no, block_name, icon, topics in BLOCKS:
            for i, name in enumerate(topics, start=1):
                order += 1
                code = f"m{block_no:02d}_{i:02d}"
                existing = (await s.execute(
                    select(Topic).where(Topic.code == code)
                )).scalar_one_or_none()
                if existing:
                    existing.name_uz_lat = name
                    existing.name_uz_cyr = name
                    existing.icon = icon
                    existing.order = order
                    existing.section_no = block_no
                    existing.section = block_name
                    existing.subject_id = subject.id
                    updated += 1
                else:
                    s.add(Topic(
                        code=code,
                        name_uz_lat=name,
                        name_uz_cyr=name,
                        icon=icon,
                        order=order,
                        section_no=block_no,
                        section=block_name,
                        subject_id=subject.id,
                        target_goal="both",
                    ))
                    added += 1
        await s.commit()

        total = sum(len(t) for _, _, _, t in BLOCKS)
        print(f"✅ Matematika dasturi: {total} mavzu · {len(BLOCKS)} blok")
        print(f"   Qo'shildi: {added} · Yangilandi: {updated}")


if __name__ == "__main__":
    asyncio.run(run())
