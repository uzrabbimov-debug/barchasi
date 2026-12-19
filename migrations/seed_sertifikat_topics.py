"""Matematika Milliy Sertifikat — RASMIY mavzu taksonomiyasi (spetsifikatsiya asosida).

Manba: matematika milliy sertifikat spetsifikatsiyasi — 7 ta asosiy bo'lim.
Bu skript subject 'math_sert' (id=3) uchun to'g'ri mavzularni yuklaydi.

ESLATMA: Rasmiy IMTIHON SAVOLLARI ochiq emas — ularni ko'chirib bo'lmaydi.
Bu yerda faqat MAVZU tuzilmasi yuklanadi. Savollarni har mavzuga AI bulk-generator
bilan yaratib, ustoz (mutaxassis) tasdiqlaydi.

Ishlatish:  PYTHONPATH=. python migrations/seed_sertifikat_topics.py
"""
import asyncio
from sqlalchemy import select, delete, text
from bot.database import SessionLocal, Subject, Topic, Test, init_db

# (bo'lim_raqami, bo'lim_nomi, icon, [ (code, nomi) ... ])
SECTIONS = [
    (1, "Sonlar va amallar", "🔢", [
        ("msx_sonlar_turlari", "Sonlar turlari (natural, butun, ratsional, haqiqiy)"),
        ("msx_bolinish", "Bo'linish va qoldiqlar"),
        ("msx_daraja_ildiz", "Daraja va ildizlar"),
        ("msx_foiz_nisbat", "Foiz, nisbat va proporsiya"),
        ("msx_modul", "Modul (absolyut qiymat)"),
    ]),
    (2, "Algebraik shakl almashtirishlar", "➗", [
        ("msx_kophadlar", "Ko'phadlar va ular ustida amallar"),
        ("msx_qisqa_kopaytirish", "Qisqa ko'paytirish formulalari"),
        ("msx_kopaytuvchi_ajratish", "Ko'paytuvchilarga ajratish"),
        ("msx_ratsional_ifoda", "Ratsional ifodalar"),
        ("msx_irratsional_ifoda", "Ildizli (irratsional) ifodalar"),
    ]),
    (3, "Tenglama va tengsizliklar", "⚖️", [
        ("msx_chiziqli_tenglama", "Chiziqli tenglama va tengsizliklar"),
        ("msx_kvadrat_tenglama", "Kvadrat tenglama va tengsizliklar"),
        ("msx_ratsional_tenglama", "Ratsional va irratsional tenglamalar"),
        ("msx_korsatkichli_tenglama", "Ko'rsatkichli tenglama va tengsizliklar"),
        ("msx_logarifmik_tenglama", "Logarifmik tenglama va tengsizliklar"),
        ("msx_trig_tenglama", "Trigonometrik tenglamalar"),
        ("msx_sistemalar", "Tenglamalar sistemasi"),
    ]),
    (4, "Funksiyalar", "📈", [
        ("msx_funksiya_tushuncha", "Funksiya tushunchasi va xossalari"),
        ("msx_chiziqli_kvadrat_f", "Chiziqli va kvadrat funksiya"),
        ("msx_daraja_ildiz_f", "Darajali va ildizli funksiya"),
        ("msx_korsatkichli_log_f", "Ko'rsatkichli va logarifmik funksiya"),
        ("msx_trig_funksiya", "Trigonometrik funksiyalar"),
        ("msx_grafiklar", "Funksiya grafiklari va almashtirishlar"),
    ]),
    (5, "Matematik analiz asoslari", "♾️", [
        ("msx_ketma_ketlik", "Ketma-ketliklar va progressiyalar"),
        ("msx_limit", "Limit va uzluksizlik"),
        ("msx_hosila", "Hosila"),
        ("msx_hosila_tatbiq", "Hosilaning tatbiqlari"),
        ("msx_integral", "Integral va uning tatbiqlari"),
    ]),
    (6, "Geometriya", "📐", [
        ("msx_uchburchak", "Planimetriya: uchburchaklar"),
        ("msx_kopburchak", "Planimetriya: to'rtburchak va ko'pburchaklar"),
        ("msx_aylana", "Aylana va doira"),
        ("msx_vektor_koordinata", "Vektorlar va koordinatalar"),
        ("msx_kopyoqlar", "Stereometriya: ko'pyoqlar"),
        ("msx_aylanish_jismlari", "Stereometriya: aylanish jismlari"),
        ("msx_yuza_hajm", "Yuza va hajmlar"),
    ]),
    (7, "To'plam, mantiq, ma'lumotlar tahlili, kombinatorika va ehtimol", "🎲", [
        ("msx_toplamlar", "To'plamlar"),
        ("msx_mantiq", "Mulohazalar va mantiq"),
        ("msx_kombinatorika", "Kombinatorika"),
        ("msx_ehtimol", "Ehtimollar nazariyasi"),
        ("msx_statistika", "Statistika va ma'lumotlar tahlili"),
    ]),
]


async def run():
    await init_db()
    async with SessionLocal() as s:
        subj = (await s.execute(select(Subject).where(Subject.code == "math_sert"))).scalar_one_or_none()
        if not subj:
            print("❌ 'math_sert' fani topilmadi. Avval seed.py ishlating.")
            return
        sid = subj.id

        # Subject 3 dagi TEST yo'q mavzularni tozalaymiz (xavfsiz — restrukturizatsiya)
        existing = (await s.execute(select(Topic).where(Topic.subject_id == sid))).scalars().all()
        removed = 0
        for t in existing:
            cnt = (await s.execute(select(Test).where(Test.topic_id == t.id))).first()
            if cnt is None:
                await s.execute(delete(Topic).where(Topic.id == t.id))
                removed += 1
        await s.commit()

        inserted = 0
        order = 0
        for sec_no, sec_name, icon, topics in SECTIONS:
            for code, name in topics:
                order += 1
                exists = (await s.execute(select(Topic).where(Topic.code == code))).scalar_one_or_none()
                if exists:
                    continue
                s.add(Topic(
                    code=code,
                    name_uz_lat=name,
                    name_uz_cyr=name,
                    description=f"{sec_no}-bo'lim: {sec_name}",
                    icon=icon,
                    order=sec_no * 100 + order,
                    target_goal="sertifikat",
                    subject_id=sid,
                ))
                inserted += 1
        await s.commit()

        total = (await s.execute(select(Topic).where(Topic.subject_id == sid))).scalars().all()
        print(f"✅ Eski (test yo'q) mavzular o'chirildi: {removed}")
        print(f"✅ Yangi rasmiy mavzular qo'shildi: {inserted}")
        print(f"📚 'Matematika — darslik kursi' bo'yicha jami mavzular: {len(total)}")
        print(f"📂 Bo'limlar: {len(SECTIONS)} ta (Sonlar → ... → Ehtimollar)")


if __name__ == "__main__":
    asyncio.run(run())
