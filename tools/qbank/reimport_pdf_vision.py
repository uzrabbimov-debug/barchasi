"""
Manba PDF'ni MATEMATIKANI SAQLAB qayta import qilish (gpt-4o vision orqali).

Nega kerak: eski import `pypdf` bilan qilingan — u daraja/indeks/qavslarni
tekislab yuboradi (x² → x2, x₁ → x1, log₁₂(...) → log12...). Natijada 480+ test
matematik jihatdan buzilgan.

Bu vosita PDF SAHIFALARINI RASM sifatida gpt-4o ga yuboradi — model formulani
KO'RIB, to'g'ri LaTeX ($...$) bilan ajratadi. Keyin bot'ning mavjud render
qatlami ularni chiroyli Unicode/PNG qilib ko'rsatadi.

ISHLATISH:
  # 1) Faqat ajratish (DB'ga tegmaydi) — natijani ko'rib chiqish uchun:
  python tools/qbank/reimport_pdf_vision.py "Milliy.pdf" --out data/reimport.json

  # 2) Faqat ma'lum sahifalar:
  python tools/qbank/reimport_pdf_vision.py "Milliy.pdf" --pages 1-5 --out data/reimport.json

  # 3) Ajratilgan JSON'ni DB'ga yozish (eski doc testlar yashiriladi):
  python tools/qbank/reimport_pdf_vision.py --import-json data/reimport.json --topic 1

Eslatma: avval (1) bilan ajratib, JSON'ni ko'rib chiqing, keyin (3) bilan import.
"""
import argparse
import asyncio
import base64
import io
import json
import sys

import fitz  # PyMuPDF
from PIL import Image

# Loyiha root'idan ishga tushiriladi
sys.path.insert(0, ".")
from bot.services.ai.ai import get_client
from bot.config import settings


VISION_PROMPT = """Sen matematik test hujjatlarini o'qiydigan ekspertsan.

Bu rasm — Milliy Sertifikat / DTM matematika test to'plamining bir sahifasi.
Sahifadagi HAR BIR test savolini ANIQ o'qib, quyidagi JSON formatda qaytar.

JUDA MUHIM — matematik formulalar:
- Darajalarni SAQLA: x kvadrat → $x^2$,  x_1 → $x_1$
- Logarifm asosini SAQLA: log asos 12 dan (...) → $\\log_{12}(...)$
- Kasrlarni SAQLA: $\\frac{a+b}{2}$
- Ildiz: $\\sqrt{x}$,  integral: $\\int x\\,dx$
- Barcha matematikani $...$ ichida LaTeX bilan yoz
- HECH QACHON x2, x1, log12 kabi tekislangan ko'rinishda yozma — to'g'ri LaTeX yoz

Format (faqat JSON, boshqa matn YO'Q):
{
  "tests": [
    {
      "question": "savol matni $latex$ bilan",
      "options": [
        {"id": "A", "text": "variant $latex$"},
        {"id": "B", "text": "..."},
        {"id": "C", "text": "..."},
        {"id": "D", "text": "..."}
      ],
      "correct": "B",
      "explanation": "qisqa yechim (agar sahifada bo'lsa, aks holda bo'sh)"
    }
  ]
}

Agar to'g'ri javob sahifada belgilanmagan bo'lsa, "correct": "" qoldir.
Agar sahifada test bo'lmasa, {"tests": []} qaytar."""


def render_page_to_b64(page, zoom: float = 2.5) -> str:
    """PDF sahifani yuqori sifatli PNG → base64."""
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    # Juda katta bo'lsa kichraytiramiz (vision token tejash)
    if img.width > 1600:
        ratio = 1600 / img.width
        img = img.resize((1600, int(img.height * ratio)))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


async def extract_page(client, b64: str, page_num: int) -> list[dict]:
    """Bitta sahifadan testlarni gpt-4o vision bilan ajratish."""
    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,  # gpt-4o (vision)
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": VISION_PROMPT},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/png;base64,{b64}"}},
                ],
            }],
            temperature=0,
            response_format={"type": "json_object"},
            max_tokens=4000,
        )
        data = json.loads(resp.choices[0].message.content)
        tests = data.get("tests", [])
        print(f"  📄 Sahifa {page_num}: {len(tests)} ta test")
        return tests
    except Exception as e:
        print(f"  ⚠️ Sahifa {page_num} xato: {e}")
        return []


async def run_extract(pdf_path: str, pages: str | None, out_path: str):
    client = get_client()
    if not client:
        print("❌ AI_API_KEY sozlanmagan (.env)")
        return

    doc = fitz.open(pdf_path)
    total = len(doc)
    print(f"📕 PDF: {pdf_path} — {total} sahifa")

    # Sahifa oralig'i
    if pages:
        a, _, b = pages.partition("-")
        start = int(a) - 1
        end = int(b) if b else int(a)
        page_range = range(start, min(end, total))
    else:
        page_range = range(total)

    all_tests = []
    for i in page_range:
        b64 = render_page_to_b64(doc[i])
        tests = await extract_page(client, b64, i + 1)
        for t in tests:
            t["_page"] = i + 1
        all_tests.extend(tests)

    doc.close()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"tests": all_tests}, f, ensure_ascii=False, indent=2)
    print(f"\n✅ Jami {len(all_tests)} ta test ajratildi → {out_path}")
    print("   Endi JSON'ni ko'rib chiqing, keyin --import-json bilan DB'ga yozing.")


async def run_import(json_path: str, topic_id: int, hide_old: bool):
    """Ajratilgan JSON'ni DB'ga yozish."""
    from bot.database import SessionLocal, init_db, Test
    from sqlalchemy import update

    await init_db()
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    tests = data.get("tests", [])

    async with SessionLocal() as s:
        if hide_old:
            await s.execute(
                update(Test).where(Test.source.like("doc_%")).values(is_published=False)
            )
            print("🚫 Eski doc testlar yashirildi (is_published=False)")

        added = 0
        for t in tests:
            q = (t.get("question") or "").strip()
            opts = t.get("options") or []
            if not q or len(opts) < 2:
                continue
            s.add(Test(
                topic_id=topic_id,
                question_text=q,
                options=opts,
                correct_option_id=(t.get("correct") or "A").strip() or "A",
                explanation=(t.get("explanation") or "").strip(),
                source="vision_reimport",
                is_published=True,
            ))
            added += 1
        await s.commit()
        print(f"✅ {added} ta toza test DB'ga qo'shildi (source=vision_reimport)")


def main():
    p = argparse.ArgumentParser(description="PDF → gpt-4o vision → toza matematik testlar")
    p.add_argument("pdf", nargs="?", help="Manba PDF fayl yo'li")
    p.add_argument("--pages", help="Sahifa oralig'i, masalan 1-5")
    p.add_argument("--out", default="data/reimport.json", help="Chiqish JSON")
    p.add_argument("--import-json", help="Tayyor JSON'ni DB'ga import qilish")
    p.add_argument("--topic", type=int, default=1, help="Qaysi topic_id ga import")
    p.add_argument("--hide-old", action="store_true", help="Eski doc testlarni yashirish")
    args = p.parse_args()

    if args.import_json:
        asyncio.run(run_import(args.import_json, args.topic, args.hide_old))
    elif args.pdf:
        asyncio.run(run_extract(args.pdf, args.pages, args.out))
    else:
        p.print_help()


if __name__ == "__main__":
    main()
