import asyncio, json, sys
from datetime import datetime, timedelta
sys.path.insert(0, '.')
DRY = sys.argv[1] == 'dry'
SRC = sys.argv[2]
async def main():
    from bot.database import SessionLocal
    from bot.models_sotuv import Sale
    from bot.services.sotuv import obuna as O
    from sqlalchemy import select
    rows = json.load(open(SRC))
    yangi = bor = 0; jami = 0
    async with SessionLocal() as s:
        for r in rows:
            ex = (await s.execute(select(Sale.id).where(Sale.note.like(f"[import:{r['key']}]%")))).scalar_one_or_none()
            if ex: bor += 1; continue
            t = datetime.strptime(r['local'], '%Y-%m-%d %H:%M') - timedelta(hours=5)
            sale, m = await O.sotuv_qayd(s, first_name=r['name'], last_name='', phone=r['phone'],
                subject_id=r['subject_id'], product=r['product'], product_name=r['product_name'],
                amount_paid=r['amount'], payment_method=r['method'], note=r['note'],
                sales_admin_id=None, created_at=t)
            sale.payment_status = r['status']
            yangi += 1; jami += r['amount']
        if DRY: await s.rollback()
        else: await s.commit()
    print('dry' if DRY else 'WRITTEN', 'yangi', yangi, 'mavjud', bor, 'summa', jami)
asyncio.run(main())
