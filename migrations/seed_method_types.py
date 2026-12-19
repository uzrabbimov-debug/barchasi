"""Excel 'Misol turlari' varag'idan 2140 usul turini bazaga yuklash.

Tuzilma: Bo'lim → Mavzu → Qism mavzu (Subtopic) → Usul turi (MethodType).
Har usul turi Excel ID (1..230) orqali mavjud Subtopic'ga (source_id) bog'lanadi.

Ishga tushirish:
    venv/Scripts/python.exe -m migrations.seed_method_types
"""
import asyncio
import os
import sys

import openpyxl
from sqlalchemy import select, func, delete

from bot.database import SessionLocal, Subtopic, MethodType, Topic

XLSX = os.path.join("mavzularboyicha", "matematika",
                    "Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx")

# Bu seeder FAQAT matematika (subject_id=1) taksonomiyasini boshqaradi.
# Boshqa fanlar (fizika) o'z seeder'iga ega — ularning qatorlari bu yerda
# "eskirgan" deb hisoblanmasligi va o'chirilmasligi shart.
FAN_ID = 1


# Excel'dagi noto'g'ri/eskirgan atamalarni to'g'rilash.
# "ag'darilgan son" — matematikada bunday atama yo'q; to'g'risi "raqamlar o'rnini almashtirish".
# Har seed'da qo'llanadi, shuning uchun Excel yangilansa ham tuzatma saqlanadi.
TERM_FIXES = {
    "Raqamlar o'rnini almashtirish (ag'darilgan son)":
        "Raqamlar o'rnini almashtirish",
    "Ikki xonali son va ag'darilganining ayirmasi":
        "Ikki xonali sonda raqamlar o'rnini almashtirganda ayirma",
    "Uch xonali son va ag'darilganining ayirmasi":
        "Uch xonali sonda raqamlar o'rnini almashtirganda ayirma",
}

# Umumiy almashtirishlar (yuqoridagi ro'yxatga tushmagan holatlar uchun)
TERM_PATTERNS = [
    ("ag'darilganining", "raqamlari o'rni almashtirilganining"),
    ("ag'darilgan son", "raqamlar o'rni almashtirilgan son"),
    ("ag'darilgan", "raqamlar o'rni almashtirilgan"),
    ("agdarilgan", "raqamlar o'rni almashtirilgan"),
]


def fix_term(s: str) -> str:
    if not s:
        return s
    if s in TERM_FIXES:
        return TERM_FIXES[s]
    out = s
    for bad, good in TERM_PATTERNS:
        if bad in out:
            out = out.replace(bad, good)
    return out


def _norm(v):
    return (str(v).strip() if v is not None else "")


async def seed():
    if not os.path.exists(XLSX):
        print(f"XATO: fayl topilmadi: {XLSX}")
        sys.exit(1)

    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["Misol turlari"]
    rows = list(ws.iter_rows(values_only=True))[1:]  # sarlavhani o'tkazamiz

    async with SessionLocal() as s:
        # Bu seeder ko'radigan mavzular — faqat o'z fani (matematika).
        # Boshqa fanning qatorlari na yangilanadi, na o'chiriladi.
        oz_fani = set((await s.execute(
            select(Topic.id).where(Topic.subject_id == FAN_ID))).scalars().all())

        # source_id(Excel ID) -> Subtopic
        subs = (await s.execute(select(Subtopic))).scalars().all()
        by_source = {x.source_id: x for x in subs
                     if x.source_id is not None and x.topic_id in oz_fani}
        if not by_source:
            print("XATO: subtopic'lar seed qilinmagan. Avval kurs seed'ini ishga tushiring.")
            sys.exit(1)

        # MUHIM: o'chirib qayta yaratmaymiz — aks holda usul turi id'lari o'zgarib,
        # allaqachon yuklangan VIDEOLAR (lessons.method_type_id) bog'lanishi uziladi.
        # source_id (Excel T/r) bo'yicha mavjudini YANGILAYMIZ, yo'g'ini qo'shamiz.
        existing = dict((m.source_id, m) for m in
                        (await s.execute(select(MethodType))).scalars().all()
                        if m.source_id is not None and m.topic_id in oz_fani)
        print(f"Bazadagi mavjud usul turlari: {len(existing)} (id'lar saqlanadi)")

        added = 0
        updated = 0
        skipped = 0
        seen_src = set()
        order_by_sub = {}
        for r in rows:
            tr      = r[0]                 # T/r
            xid     = r[1]                 # ID -> subtopic.source_id
            usul    = fix_term(_norm(r[5]))   # Usul nomi (atama tuzatilgan holda)
            shablon = _norm(r[6])          # Kanonik shablon
            namuna  = _norm(r[7])          # Namunaviy ishlangan misol
            qiyin   = _norm(r[8])          # Qiyinlik
            chast   = _norm(r[9])          # Chastota
            if not usul:
                skipped += 1
                continue
            sub = by_source.get(xid)
            if sub is None:
                skipped += 1
                continue
            order_by_sub[sub.id] = order_by_sub.get(sub.id, 0) + 1
            src = int(tr) if tr else None
            if src is not None:
                seen_src.add(src)
            cur = existing.get(src) if src is not None else None
            if cur is not None:
                # mavjud — id saqlanadi, faqat maydonlar yangilanadi (video bog'lanishi buzilmaydi)
                cur.subtopic_id = sub.id
                cur.topic_id = sub.topic_id
                if not getattr(cur, "name_locked", False):   # mutaxassis tahrirlagan bo'lsa — tegmaymiz
                    cur.name = usul[:300]
                cur.canonical_template = shablon or None
                cur.sample_solved = namuna or None
                cur.difficulty = qiyin[:24] or None
                cur.frequency = chast[:48] or None
                cur.order = order_by_sub[sub.id]
                updated += 1
            else:
                s.add(MethodType(
                    subtopic_id=sub.id,
                    topic_id=sub.topic_id,
                    section_no=0,  # pastda topic.section_no bilan to'ldiriladi
                    name=usul[:300],
                    canonical_template=shablon or None,
                    sample_solved=namuna or None,
                    difficulty=qiyin[:24] or None,
                    frequency=chast[:48] or None,
                    order=order_by_sub[sub.id],
                    source_id=src,
                ))
                added += 1
            if (added + updated) % 500 == 0:
                await s.commit()
        await s.commit()

        # Excel'dan olib tashlangan usul turlari bo'lsa — faqat videosi YO'Qlarini o'chiramiz
        from bot.database import Lesson
        stale = [m for src, m in existing.items() if src not in seen_src]
        removed = kept = 0
        for m in stale:
            has_video = (await s.execute(
                select(func.count()).select_from(Lesson).where(Lesson.method_type_id == m.id)
            )).scalar() or 0
            if has_video:
                kept += 1              # videosi bor — tegmaymiz
            else:
                await s.execute(delete(MethodType).where(MethodType.id == m.id))
                removed += 1
        await s.commit()
        if stale:
            print(f"Eskirgan: {removed} o'chirildi, {kept} saqlandi (videosi bor)")

        # section_no ni topic'dan to'ldirish (tez matritsa uchun) — faqat o'z fani
        topics = {t.id: t.section_no for t in (await s.execute(
            select(Topic).where(Topic.subject_id == FAN_ID))).scalars().all()}
        mts = [m for m in (await s.execute(select(MethodType))).scalars().all()
               if m.topic_id in oz_fani]
        for m in mts:
            m.section_no = topics.get(m.topic_id, 0)
        await s.commit()

        total = (await s.execute(
            select(func.count()).select_from(MethodType)
            .where(MethodType.topic_id.in_(oz_fani)))).scalar()
        print(f"Qo'shildi: {added}, yangilandi: {updated}, o'tkazildi: {skipped}")
        print(f"Bazadagi jami usul turlari: {total}")

        # Videolar bog'lanishi buzilmaganini tekshiramiz
        from bot.database import Lesson
        vids = (await s.execute(
            select(func.count()).select_from(Lesson).where(Lesson.method_type_id.isnot(None))
        )).scalar() or 0
        broken = (await s.execute(
            select(func.count()).select_from(Lesson)
            .outerjoin(MethodType, Lesson.method_type_id == MethodType.id)
            .where(Lesson.method_type_id.isnot(None), MethodType.id.is_(None))
        )).scalar() or 0
        print(f"Videolar: {vids} ta bog'langan, uzilgan: {broken}")


if __name__ == "__main__":
    asyncio.run(seed())
