"""QuestionBank savollarini 2140 usul turiga embeddings orqali moslash.

Har savol → eng yaqin usul turi (kosinus o'xshashlik). match_score bilan saqlanadi.
Ostona (THRESHOLD) dan past bo'lsa — bog'lanmagan (method_type_id = NULL) qoladi.

Ishga tushirish:
    venv/Scripts/python.exe -m migrations.match_questions
"""
import asyncio
import sys

import numpy as np
from sqlalchemy import select

from bot.database import SessionLocal, MethodType, QuestionBank
from bot.services.ai.ai import get_client

EMBED_MODEL = "text-embedding-3-small"
BATCH = 128
THRESHOLD = 0.30   # bundan past moslik — bog'lamaymiz


async def embed_all(client, texts):
    """Matnlar ro'yxati → np.array (n, 1536), partiyalab."""
    vecs = []
    for i in range(0, len(texts), BATCH):
        chunk = [t[:800] if t else " " for t in texts[i:i + BATCH]]
        r = await client.embeddings.create(model=EMBED_MODEL, input=chunk)
        vecs.extend([d.embedding for d in r.data])
        print(f"  embed {min(i + BATCH, len(texts))}/{len(texts)}", end="\r")
    print()
    a = np.array(vecs, dtype=np.float32)
    # normalizatsiya (kosinus = nuqta ko'paytma)
    a /= (np.linalg.norm(a, axis=1, keepdims=True) + 1e-8)
    return a


async def run():
    client = get_client()
    if not client:
        print("AI kaliti yo'q."); sys.exit(1)

    only_new = "--all" not in sys.argv     # sukut bo'yicha: faqat bog'lanmaganlar
    async with SessionLocal() as s:
        mts = (await s.execute(select(MethodType).order_by(MethodType.id))).scalars().all()
        q_sel = select(QuestionBank).order_by(QuestionBank.id)
        if only_new:
            q_sel = q_sel.where(QuestionBank.method_type_id.is_(None))
        qs = (await s.execute(q_sel)).scalars().all()
        print(f"Usul turlari: {len(mts)}, moslanadigan savollar: {len(qs)}"
              f"{' (faqat yangilari)' if only_new else ' (hammasi)'}")
        if not qs:
            print("Yangi savol yo'q — moslash shart emas."); return

        # usul turi matni = nomi + shablon + namuna (qisqartirilgan)
        mt_texts = [
            f"{m.name}. {m.canonical_template or ''}. {(m.sample_solved or '')[:200]}"
            for m in mts
        ]
        q_texts = [q.stem for q in qs]

        print("Usul turlarini embed qilyapman…")
        M = await embed_all(client, mt_texts)     # (nm, d)
        print("Savollarni embed qilyapman…")
        Q = await embed_all(client, q_texts)      # (nq, d)

        print("Moslashtiryapman…")
        matched = 0
        # partiyalab: har savol uchun eng yaqin usul turi
        for i in range(0, len(qs), 512):
            block = Q[i:i + 512]                   # (b, d)
            sims = block @ M.T                      # (b, nm)
            best = sims.argmax(axis=1)
            score = sims.max(axis=1)
            for j, (bi, sc) in enumerate(zip(best, score)):
                q = qs[i + j]
                if sc >= THRESHOLD:
                    q.method_type_id = int(mts[bi].id)
                    q.match_score = float(sc)
                    matched += 1
                else:
                    q.method_type_id = None
                    q.match_score = float(sc)
        await s.commit()

        # statistika
        from sqlalchemy import func
        covered_mt = (await s.execute(
            select(func.count(func.distinct(QuestionBank.method_type_id)))
            .where(QuestionBank.method_type_id.isnot(None)))).scalar()
        print(f"\nBog'landi: {matched}/{len(qs)} savol")
        print(f"Qamrab olingan usul turlari: {covered_mt}/{len(mts)}")


if __name__ == "__main__":
    asyncio.run(run())
