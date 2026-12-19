# -*- coding: utf-8 -*-
"""Kesilgan savol rasmlaridan mock yaratadi.

    venv/bin/python -m tools.mocktest.rasmli_mock \
        --slug mat-mock-3 --nom "Matematika MOCK-3" --fan 1 \
        --vaqt 90 --kod 303 [--kalit "1A 2B 3C …"]

`pdf_kesish` savollarni `data/mock_rasm/<slug>/NN.png` ga kesib qo'ygach,
shu skript o'sha papkadagi rasmlar soniga qarab mock yozuvini yasaydi.
Kalit shu yerda ham, keyinroq `/mockadmin` dan ham kiritilishi mumkin —
kalitsiz mock ham yaratiladi, lekin **e'lon qilinmaydi**: kalitsiz test
hammaga 0 ball beradi.

Ball: har savol teng (1 ball), jami = savollar soni. Rasmiy Milliy
Sertifikat og'irliklari (1,3 / 2,2 / 1,5+1,7) faqat 45 topshiriqli to'liq
formatga tegishli — 30 savollik mockka ularni qo'yish soxta aniqlik
bo'lardi.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot.database import SessionLocal, Subject          # noqa: E402
from bot.services import mock_engine as me              # noqa: E402
from bot.services import mock_store as store            # noqa: E402
from sqlalchemy import select                           # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


async def yasa(slug: str, nom: str, fan: int, vaqt: int, kod: str | None,
               kalit_matni: str | None, qiyinlik: str) -> None:
    papka = store.RASM_ILDIZ / slug
    rasmlar = sorted(papka.glob("*.png"))
    if not rasmlar:
        raise SystemExit(f"✗ Rasm topilmadi: {papka}\n"
                         f"  Avval: python -m tools.mocktest.pdf_kesish … --slug {slug}")

    soni = len(rasmlar)
    print(f"Rasmlar: {soni} ta ({papka})")

    async with SessionLocal() as session:
        mavjud = (await session.execute(
            select(store.MockTest).where(store.MockTest.slug == slug)
        )).scalar_one_or_none()
        if mavjud:
            raise SystemExit(
                f"✗ `{slug}` allaqachon bor (id={mavjud.id}). "
                "Boshqa slug bering yoki eskisini o'chiring.")

        fan_nomi = (await session.execute(
            select(Subject.name_uz_lat).where(Subject.id == fan)
        )).scalar_one_or_none()
        if not fan_nomi:
            raise SystemExit(f"✗ Fan topilmadi: id={fan}")

        kalitlar = me.kalitlarni_ajrat(kalit_matni or "")
        mock = await store.mock_yarat(
            session,
            nom=nom,
            subject_id=fan,
            struktura=store.struktura_yasa(yopiq=soni, ochiq=0),
            kalitlar=kalitlar,
            kod=kod,
            vaqt_daqiqa=vaqt,
            qiyinlik=qiyinlik,
            slug=slug,
        )
        # Savollar botda rasm bo'lib chiqadi
        mock.entry_mode = "both"
        await session.commit()

        toldirilgan = sum(
            1 for it in await store.slotlar(session, mock.id) if it.answer_key)

        print(f"\n✅ Mock yaratildi: id={mock.id}")
        print(f"   Nomi: {mock.name} · fan: {fan_nomi}")
        print(f"   Savollar: {mock.question_count} · vaqt: {mock.time_limit_min} daq")
        print(f"   Kod: {mock.code or '—'} · slug: {mock.slug}")
        print(f"   Kalit to'ldirilgan: {toldirilgan}/{soni}")
        if toldirilgan < soni:
            print("\n⚠️ Kalit to'liq emas — mock E'LON QILINMAGAN holatda.")
            print("   Botda: /mockadmin → mockni tanlang → kalitni kiriting,")
            print("   keyin «🟢 E'lon qilish».")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True)
    p.add_argument("--nom", required=True)
    p.add_argument("--fan", type=int, default=1, help="subjects.id")
    p.add_argument("--vaqt", type=int, default=90, help="daqiqa")
    p.add_argument("--kod")
    p.add_argument("--kalit", help="1A 2B 3C … yoki ABCD…")
    p.add_argument("--qiyinlik", default="o'rta")
    a = p.parse_args()
    asyncio.run(yasa(a.slug, a.nom, a.fan, a.vaqt, a.kod, a.kalit, a.qiyinlik))


if __name__ == "__main__":
    main()
