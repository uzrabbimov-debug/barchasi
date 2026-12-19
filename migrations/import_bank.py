"""Savol bankasini serverga import qilish (serverda ishga tushiriladi).

migrations/bank_export.json.gz dan o'qiydi. Savollarni server'dagi method_type'ga
source_id (Excel T/r) orqali bog'laydi — shu sabab avval seed_method_types ishlashi shart.

    python -m migrations.import_bank
"""
import asyncio
import gzip
import json
import os
import sys

from sqlalchemy import select, delete, func

from bot.database import SessionLocal, QuestionBank, MethodType

SRC = os.path.join("migrations", "bank_export.json.gz")


async def run():
    if not os.path.exists(SRC):
        print(f"XATO: {SRC} topilmadi (zip ichida bo'lishi kerak)."); sys.exit(1)
    with gzip.open(SRC, "rt", encoding="utf-8") as f:
        data = json.load(f)
    rows = data.get("questions", [])

    async with SessionLocal() as s:
        # source_id -> method_type.id (server)
        src_to_id = dict((m.source_id, m.id) for m in
                         (await s.execute(select(MethodType))).scalars().all()
                         if m.source_id is not None)
        if not src_to_id:
            print("XATO: method_types bo'sh. Avval seed_method_types ishga tushiring."); sys.exit(1)

        await s.execute(delete(QuestionBank))
        await s.commit()

        added = linked = 0
        for r in rows:
            mtid = src_to_id.get(r.get("mt_source_id")) if r.get("mt_source_id") else None
            s.add(QuestionBank(
                source=r["source"], page=r["page"], number=r["number"],
                stem=r["stem"], full_text=r["full_text"],
                difficulty_ball=r["difficulty_ball"], answer=r["answer"],
                method_type_id=mtid, match_score=r.get("match_score"),
                priority=r.get("priority", 1), image_path=r.get("image_path"),
            ))
            added += 1
            if mtid:
                linked += 1
            if added % 500 == 0:
                await s.commit()
        await s.commit()

        n = (await s.execute(select(func.count()).select_from(QuestionBank))).scalar()
        print(f"Import: {added} savol ({linked} usul turiga bog'landi). Bazada: {n}")


if __name__ == "__main__":
    asyncio.run(run())
