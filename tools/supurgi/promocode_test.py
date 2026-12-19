"""Shablon rejimi: har urinishda HAR XIL test tanlashini tasdiqlash (30 ta pool, 2 urinish)."""
import asyncio


async def main():
    from bot.database import init_db, SessionLocal, Promocode, PromocodeTest
    from sqlalchemy import select, func, delete
    await init_db()

    async with SessionLocal() as s:
        # Avvalgi test ma'lumotini tozalash
        old = (await s.execute(select(Promocode).where(Promocode.code == "SMOKE_POOL"))).scalar_one_or_none()
        if old:
            await s.execute(delete(PromocodeTest).where(PromocodeTest.promocode_id == old.id))
            await s.execute(delete(Promocode).where(Promocode.id == old.id))
            await s.commit()

        # Shablon rejimli promokod (linked_* yo'q) + 30 ta tasdiqlangan test (pool)
        p = Promocode(code="SMOKE_POOL", title="Smoke Pool", linked_test_count=20,
                      is_active=True, pass_threshold_percent=80)
        s.add(p); await s.commit(); await s.refresh(p)
        for i in range(30):
            s.add(PromocodeTest(
                promocode_id=p.id, question_text=f"Q{i}",
                options=[{"id": "A", "text": "a"}, {"id": "B", "text": "b"},
                         {"id": "C", "text": "c"}, {"id": "D", "text": "d"}],
                correct_option_id="A", explanation="e", is_approved=True, order=i,
            ))
        await s.commit()

        session_size = p.linked_test_count or 20

        async def pick():
            return list((await s.execute(
                select(PromocodeTest.id)
                .where(PromocodeTest.promocode_id == p.id, PromocodeTest.is_approved == True)
                .order_by(func.random()).limit(session_size)
            )).scalars().all())

        a = await pick()
        b = await pick()
        overlap = len(set(a) & set(b))
        print(f"Pool: 30 ta | sessiya hajmi: {session_size}")
        print(f"1-urinish: {len(a)} ta test")
        print(f"2-urinish: {len(b)} ta test")
        print(f"Hajm to'g'ri (==20): {len(a) == 20 and len(b) == 20}")
        print(f"Ikki urinish AYNAN bir xilmi: {a == b}  (False bo'lishi kerak)")
        print(f"Umumiy (overlap): {overlap}/20 ta — qolgani har xil")
        print(f">>> NATIJA: har urinishda HAR XIL test -> {'HA, ISHLAYDI' if a != b else 'YOQ'}")

        # Tozalash
        await s.execute(delete(PromocodeTest).where(PromocodeTest.promocode_id == p.id))
        await s.execute(delete(Promocode).where(Promocode.id == p.id))
        await s.commit()
        print("Cleanup: test promokod o'chirildi")


if __name__ == "__main__":
    asyncio.run(main())
