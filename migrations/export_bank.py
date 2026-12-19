"""Savol bankasini serverga ko'chirish uchun eksport (lokalda ishga tushiriladi).

PDF'lar va embeddings serverga kerak bo'lmasin — natijani JSON qilib saqlaymiz.
Savollar method_type.source_id (Excel T/r) orqali bog'lanadi (id emas — server id'lari farq qilishi mumkin).

    venv/Scripts/python.exe -m migrations.export_bank
→ migrations/bank_export.json.gz
"""
import asyncio
import gzip
import json
import os

from sqlalchemy import select

from bot.database import SessionLocal, QuestionBank, MethodType

OUT = os.path.join("migrations", "bank_export.json.gz")


async def run():
    async with SessionLocal() as s:
        # method_type.id -> source_id
        mt_src = dict((m.id, m.source_id) for m in
                      (await s.execute(select(MethodType))).scalars().all())
        qs = (await s.execute(select(QuestionBank))).scalars().all()
        rows = []
        for q in qs:
            rows.append({
                "source": q.source, "page": q.page, "number": q.number,
                "stem": q.stem, "full_text": q.full_text,
                "difficulty_ball": q.difficulty_ball, "answer": q.answer,
                "match_score": q.match_score, "priority": q.priority or 1,
                "image_path": q.image_path,
                "mt_source_id": mt_src.get(q.method_type_id) if q.method_type_id else None,
            })
        with gzip.open(OUT, "wt", encoding="utf-8") as f:
            json.dump({"count": len(rows), "questions": rows}, f, ensure_ascii=False)
        print(f"Eksport: {len(rows)} savol → {OUT} ({os.path.getsize(OUT)//1024} KB)")


if __name__ == "__main__":
    asyncio.run(run())
