"""Savollarni usul turlariga OFFLINE moslash (OpenAI kerak emas).

TF-IDF + kosinus o'xshashlik, faqat numpy bilan. Embeddings'chalik aniq emas,
lekin kvota bo'lmaganda ishlaydi. Kvota tiklansa — migrations.match_questions
(embeddings) aniqroq natija beradi.

    venv/Scripts/python.exe -m migrations.match_offline          # faqat bog'lanmaganlar
    venv/Scripts/python.exe -m migrations.match_offline --all    # hammasini qayta
"""
import asyncio
import math
import re
import sys
from collections import Counter

import numpy as np
from sqlalchemy import func, select

from bot.database import SessionLocal, MethodType, QuestionBank

THRESHOLD = 0.06     # TF-IDF kosinusi past bo'ladi — ostona ham past
STOP = {
    "va", "bilan", "uchun", "ning", "ni", "ga", "da", "dan", "bu", "shu", "har",
    "agar", "bolsa", "boladi", "toping", "hisoblang", "nechta", "qanday", "yoki",
    "ta", "the", "of", "hisobla",
}


def toks(s: str):
    s = (s or "").lower()
    s = s.replace("’", "'").replace("‘", "'").replace("ʻ", "'")
    s = re.sub(r"[^a-z0-9'а-яё\s]", " ", s)
    out = []
    for w in s.split():
        w = w.strip("'")
        if len(w) < 3 or w in STOP or w.isdigit():
            continue
        out.append(w[:14])          # o'zbekcha qo'shimchalarni qisman kesamiz
    return out


def build_idf(docs):
    df = Counter()
    for d in docs:
        for w in set(d):
            df[w] += 1
    n = len(docs)
    return {w: math.log((n + 1) / (c + 1)) + 1.0 for w, c in df.items()}


def vec(tokens, idf, vocab):
    v = np.zeros(len(vocab), dtype=np.float32)
    tf = Counter(tokens)
    for w, c in tf.items():
        j = vocab.get(w)
        if j is not None:
            v[j] = (1 + math.log(c)) * idf.get(w, 1.0)
    n = np.linalg.norm(v)
    return v / n if n else v


async def run():
    only_new = "--all" not in sys.argv
    async with SessionLocal() as s:
        mts = (await s.execute(select(MethodType).order_by(MethodType.id))).scalars().all()
        q_sel = select(QuestionBank).order_by(QuestionBank.id)
        if only_new:
            q_sel = q_sel.where(QuestionBank.method_type_id.is_(None))
        qs = (await s.execute(q_sel)).scalars().all()
        print(f"Usul turlari: {len(mts)} | moslanadigan savollar: {len(qs)}"
              f"{' (yangilari)' if only_new else ' (hammasi)'}")
        if not qs:
            print("Yangi savol yo'q."); return

        mt_docs = [toks(f"{m.name} {m.canonical_template or ''} {(m.sample_solved or '')[:200]}")
                   for m in mts]
        q_docs = [toks(q.stem) for q in qs]

        idf = build_idf(mt_docs + q_docs)
        vocab = {w: i for i, w in enumerate(idf)}
        print(f"Lug'at: {len(vocab)} so'z")

        M = np.vstack([vec(d, idf, vocab) for d in mt_docs])       # (nm, V)
        matched = 0
        for i in range(0, len(qs), 256):
            Q = np.vstack([vec(d, idf, vocab) for d in q_docs[i:i + 256]])
            sims = Q @ M.T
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
            print(f"  {min(i+256, len(qs))}/{len(qs)}", end="\r")
        await s.commit()

        cov = (await s.execute(select(func.count(func.distinct(QuestionBank.method_type_id)))
                               .where(QuestionBank.method_type_id.isnot(None)))).scalar()
        print(f"\nBog'landi: {matched}/{len(qs)}")
        print(f"Qamrab olingan usul turlari: {cov}/{len(mts)} ({cov*100//len(mts)}%)")


if __name__ == "__main__":
    asyncio.run(run())
