"""100% qamrov — har usul turiga kamida bitta mos savol biriktiradi (AISIZ).

Bog'lanmagan usul turlari uchun butun bankdan (mock+IDC) eng o'xshash savolni topib,
o'sha savolning NUSXASINI shu usul turiga biriktiradi (rasm yo'li ham ko'chiriladi).
Shunday qilib "Misol ber" HAR usul turida ishlaydi.

TF-IDF ishlatadi (OpenAI kerak emas). Kvota tiklansa, match_questions --all aniqroq qiladi.

    venv/Scripts/python.exe -m migrations.fill_coverage
"""
import asyncio
import sys

import numpy as np
from sqlalchemy import func, select, delete

from bot.database import SessionLocal, MethodType, QuestionBank
from migrations.match_offline import toks, build_idf, vec

TOP_K = 2       # har bog'lanmagan usul turiga nechta savol biriktirish


async def run():
    async with SessionLocal() as s:
        # avvalgi to'ldirish nusxalarini o'chiramiz (match_score = -1 bilan belgilanadi)
        await s.execute(delete(QuestionBank).where(QuestionBank.match_score == -1.0))
        await s.commit()

        mts = (await s.execute(select(MethodType).order_by(MethodType.id))).scalars().all()
        qs = (await s.execute(select(QuestionBank))).scalars().all()
        covered = set(r[0] for r in (await s.execute(
            select(QuestionBank.method_type_id).where(QuestionBank.method_type_id.isnot(None))
        )).all())
        uncov = [m for m in mts if m.id not in covered]
        print(f"Usul turlari: {len(mts)} | bog'langan: {len(covered)} | bog'lanmagan: {len(uncov)}")
        if not uncov:
            print("Hammasi bog'langan — to'ldirish shart emas."); return

        # TF-IDF lug'ati
        mt_docs = [toks(f"{m.name} {m.canonical_template or ''} {(m.sample_solved or '')[:200]}") for m in mts]
        q_docs = [toks(q.stem) for q in qs]
        idf = build_idf(mt_docs + q_docs)
        vocab = {w: i for i, w in enumerate(idf)}
        Q = np.vstack([vec(d, idf, vocab) for d in q_docs])          # (nq, V)

        added = 0
        for m in uncov:
            mv = vec(toks(f"{m.name} {m.canonical_template or ''} {(m.sample_solved or '')[:200]}"),
                     idf, vocab)
            sims = Q @ mv
            top = np.argsort(-sims)[:TOP_K]
            for idx in top:
                src = qs[int(idx)]
                sc = float(sims[int(idx)])
                # nusxa yaratamiz — shu usul turiga biriktirilgan
                s.add(QuestionBank(
                    source=src.source, page=src.page, number=src.number,
                    stem=src.stem, full_text=src.full_text,
                    difficulty_ball=src.difficulty_ball, answer=src.answer,
                    method_type_id=m.id, match_score=-1.0,   # -1 = to'ldirish nusxasi
                    priority=src.priority or 1, image_path=src.image_path,
                ))
                added += 1
            if added % 500 == 0:
                await s.commit()
        await s.commit()

        tot = (await s.execute(select(func.count()).select_from(MethodType))).scalar()
        cov = (await s.execute(select(func.count(func.distinct(QuestionBank.method_type_id)))
                               .where(QuestionBank.method_type_id.isnot(None)))).scalar()
        nqb = (await s.execute(select(func.count()).select_from(QuestionBank))).scalar()
        print(f"To'ldirish nusxalari: {added}")
        print(f"QAMROV: {cov}/{tot} usul turi ({cov*100//tot}%)")
        print(f"Bankda jami savol: {nqb}")


if __name__ == "__main__":
    asyncio.run(run())
