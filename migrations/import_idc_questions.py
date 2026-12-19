"""IDC rasm-masalalarini (idc_images.jsonl) QuestionBank'ga yuklash — priority=2.

Rasm yo'li saqlanadi: mutaxassisga kitobning ORIGINAL kesimi yuboriladi
(daraja/kasr buzilmaydi), OCR matni esa faqat usul turiga moslash uchun ishlatiladi.

Mock/original savollar (priority=1) tegilmaydi.

    venv/Scripts/python.exe -m migrations.import_idc_questions
"""
import asyncio
import json
import os
import re
import sys

from sqlalchemy import delete, func, select

from bot.database import SessionLocal, QuestionBank

SRC = os.path.join("migrations", "idc_images.jsonl")
IMG_DIR = os.path.join("data", "idc_images")
MIN_LEN = 8
MAX_LEN = 1200


def norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9а-я]", "", (s or "").lower())[:70]


async def run():
    if not os.path.exists(SRC):
        print(f"XATO: {SRC} yo'q. Avval: python -m migrations.extract_idc_images")
        sys.exit(1)

    async with SessionLocal() as s:
        await s.execute(delete(QuestionBank).where(QuestionBank.priority == 2))
        await s.commit()

        seen = set()
        for (stem,) in (await s.execute(select(QuestionBank.stem))).all():
            seen.add(norm_key(stem))

        added = skipped = no_img = 0
        with open(SRC, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                txt = (d.get("text") or "").strip()
                img = d.get("image")
                if not (MIN_LEN <= len(txt) <= MAX_LEN):
                    skipped += 1; continue
                if not img or not os.path.exists(os.path.join(IMG_DIR, img)):
                    no_img += 1; continue
                k = norm_key(txt)
                if len(k) < 6 or k in seen:
                    skipped += 1; continue
                seen.add(k)
                num = d.get("number")
                try:
                    num = int(re.sub(r"\D", "", str(num))[:5]) if num else None
                except Exception:
                    num = None
                s.add(QuestionBank(
                    source=(d.get("file") or "IDC")[:120], page=d.get("page"), number=num,
                    stem=txt[:1500], full_text=txt[:3000],
                    priority=2, image_path=img[:256],
                ))
                added += 1
                if added % 500 == 0:
                    await s.commit()
        await s.commit()

        tot = (await s.execute(select(func.count()).select_from(QuestionBank))).scalar()
        p1 = (await s.execute(select(func.count()).select_from(QuestionBank).where(QuestionBank.priority == 1))).scalar()
        p2 = (await s.execute(select(func.count()).select_from(QuestionBank).where(QuestionBank.priority == 2))).scalar()
        print(f"IDC qo'shildi: {added}  (o'tkazildi: {skipped}, rasmsiz: {no_img})")
        print(f"Bankda jami: {tot}  |  mock: {p1}  |  IDC(rasm): {p2}")


if __name__ == "__main__":
    asyncio.run(run())
