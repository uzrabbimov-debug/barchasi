"""IDC (skan) kitoblardan savollarni vision-OCR bilan ajratish.

Har sahifa rasmga aylantiriladi va gpt-4o-mini (vision) undan savollarni JSON qilib chiqaradi.
Natija oraliq faylga yoziladi (uzilsa — kaldirilgan joydan davom etadi).

Sinov (3 sahifa):
    venv/Scripts/python.exe -m migrations.ocr_idc --test
To'liq:
    venv/Scripts/python.exe -m migrations.ocr_idc
"""
import asyncio
import base64
import glob
import json
import os
import sys

import fitz

from bot.services.ai.ai import get_client

FOLDER = "mavzularboyicha"
OUT = os.path.join("migrations", "idc_ocr.jsonl")   # har qator: {"file","page","questions":[...]}
CONCURRENCY = 6
DPI = 150          # skan sifati uchun yetarli, token tejaydi
MODEL = "gpt-4o-mini"

PROMPT = (
    "Bu — o'zbek tilidagi matematika darsligi/masalalar to'plamining skan qilingan sahifasi.\n"
    "Sahifadagi HAR BIR masala/misolni ajratib ol.\n\n"
    "Faqat JSON qaytar:\n"
    '{"questions":[{"number":"1","text":"masala matni to\'liq","answer":"javob (agar sahifada bo\'lsa, aks holda bo\'sh)"}]}\n\n'
    "Qoidalar:\n"
    "- Formulalarni sodda yoz: kasr a/b, daraja x^2, ildiz sqrt(...), ko'paytirish ·\n"
    "- Nazariy matn, ta'rif, sarlavha — masala EMAS, ularni olma\n"
    "- Chizma/grafikka bog'liq masala bo'lsa, matnida '[chizma bilan]' deb belgila\n"
    "- Sahifada masala bo'lmasa: {\"questions\":[]}\n"
)


def idc_files():
    pats = ["IDC - 1.pdf", "IDC 2.pdf", "IDC Geometriya.pdf", "IDC STEREOMETRIYA.pdf"]
    files = [os.path.join(FOLDER, p) for p in pats if os.path.exists(os.path.join(FOLDER, p))]
    files += sorted(glob.glob(os.path.join(FOLDER, "IDC 3-qism*.pdf")))
    return files


def page_png(doc, pno: int) -> bytes:
    pix = doc[pno].get_pixmap(dpi=DPI)
    return pix.tobytes("png")


def done_set():
    seen = set()
    if os.path.exists(OUT):
        with open(OUT, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                    seen.add((d["file"], d["page"]))
                except Exception:
                    pass
    return seen


async def ocr_page(client, sem, fname, pno, png, out_f, lock):
    async with sem:
        b64 = base64.b64encode(png).decode()
        try:
            r = await client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}", "detail": "high"}},
                ]}],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=1800,
            )
            data = json.loads(r.choices[0].message.content)
            qs = data.get("questions", []) or []
        except Exception as e:
            print(f"  ! {os.path.basename(fname)} s.{pno}: {type(e).__name__}")
            return 0
        async with lock:
            out_f.write(json.dumps({"file": os.path.basename(fname), "page": pno,
                                    "questions": qs}, ensure_ascii=False) + "\n")
            out_f.flush()
        return len(qs)


async def run(test=False):
    client = get_client()
    if not client:
        print("AI kaliti yo'q."); sys.exit(1)
    files = idc_files()
    if not files:
        print("IDC fayllari topilmadi."); sys.exit(1)

    seen = done_set()
    sem = asyncio.Semaphore(CONCURRENCY)
    lock = asyncio.Lock()
    total_q = 0

    mode = "a" if os.path.exists(OUT) else "w"
    with open(OUT, mode, encoding="utf-8") as out_f:
        for fp in files:
            doc = fitz.open(fp)
            n = doc.page_count
            pages = range(min(3, n)) if test else range(n)
            todo = [p for p in pages if (os.path.basename(fp), p) not in seen]
            if not todo:
                doc.close(); continue
            print(f"{os.path.basename(fp)}: {len(todo)}/{n} sahifa")
            batch = []
            for p in todo:
                batch.append(ocr_page(client, sem, fp, p, page_png(doc, p), out_f, lock))
                if len(batch) >= 40:
                    total_q += sum(await asyncio.gather(*batch)); batch = []
                    print(f"   ...{total_q} savol", end="\r")
            if batch:
                total_q += sum(await asyncio.gather(*batch))
            doc.close()
            print(f"   jami: {total_q} savol")
            if test:
                break
    print(f"\nTayyor. Savollar: {total_q} → {OUT}")


if __name__ == "__main__":
    asyncio.run(run(test="--test" in sys.argv))
