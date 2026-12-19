"""PDF/PPT/Excel hujjatlardan matn ajratib olish va AI yordamida test'larga aylantirish."""
import io
import json
import logging
import re
from typing import Optional

from openai import AsyncOpenAI

from bot.config import settings
from bot.services import ai as ai_service

log = logging.getLogger(__name__)


# ==================== TEXT EXTRACTORS ====================

def extract_pdf(file_bytes: bytes) -> str:
    """PDF dan matn ajratib olish.

    Avval PyMuPDF (fitz) — ko'pchilik PDF'dan pypdf'dan ko'ra ishonchli o'qiydi.
    Bo'sh chiqsa pypdf bilan qayta urinamiz. Ikkalasi ham bo'sh bo'lsa — skaner PDF (OCR kerak).
    """
    # 1-urinish: PyMuPDF
    try:
        import fitz  # PyMuPDF
        texts = []
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for page in doc:
                texts.append(page.get_text() or "")
        result = "\n\n".join(texts).strip()
        if result:
            return result
    except Exception as e:
        log.warning(f"PyMuPDF extract failed, falling back to pypdf: {e}")

    # 2-urinish: pypdf (fallback)
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(file_bytes))
        texts = []
        for i, page in enumerate(reader.pages):
            try:
                texts.append(page.extract_text() or "")
            except Exception as e:
                log.warning(f"PDF page {i} extract failed: {e}")
        return "\n\n".join(texts).strip()
    except Exception as e:
        log.exception(f"PDF extract failed: {e}")
        return ""


def extract_pptx(file_bytes: bytes) -> str:
    """PowerPoint dan matn ajratib olish."""
    try:
        from pptx import Presentation
        prs = Presentation(io.BytesIO(file_bytes))
        texts = []
        for i, slide in enumerate(prs.slides):
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    slide_text.append(shape.text)
                # Notes ham olish
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        for run in para.runs:
                            if run.text and run.text not in slide_text:
                                slide_text.append(run.text)
            if slide_text:
                texts.append(f"=== Slayd {i+1} ===\n" + "\n".join(slide_text))
        return "\n\n".join(texts).strip()
    except Exception as e:
        log.exception(f"PPTX extract failed: {e}")
        return ""


def extract_xlsx(file_bytes: bytes) -> str:
    """Excel dan matn ajratib olish (har varaqdan, har qatordan)."""
    try:
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(file_bytes), data_only=True)
        texts = []
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            sheet_text = [f"=== Varaq: {sheet_name} ==="]
            for row in sheet.iter_rows(values_only=True):
                row_text = " | ".join(str(c) for c in row if c is not None)
                if row_text.strip():
                    sheet_text.append(row_text)
            texts.append("\n".join(sheet_text))
        return "\n\n".join(texts).strip()
    except Exception as e:
        log.exception(f"XLSX extract failed: {e}")
        return ""


def extract_docx(file_bytes: bytes) -> str:
    """Word document dan matn (agar docx kelsa)."""
    try:
        # python-docx kerak; agar bo'lmasa pptx similar
        import zipfile
        import xml.etree.ElementTree as ET

        texts = []
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as z:
            with z.open("word/document.xml") as f:
                tree = ET.parse(f)
                ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                for para in tree.iter(f"{ns}p"):
                    para_text = "".join(t.text or "" for t in para.iter(f"{ns}t"))
                    if para_text.strip():
                        texts.append(para_text)
        return "\n".join(texts)
    except Exception as e:
        log.exception(f"DOCX extract failed: {e}")
        return ""


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """Fayl turini aniqlash va matn olish."""
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return extract_pdf(file_bytes)
    if name.endswith(".pptx") or name.endswith(".ppt"):
        return extract_pptx(file_bytes)
    if name.endswith(".xlsx") or name.endswith(".xls"):
        return extract_xlsx(file_bytes)
    if name.endswith(".docx") or name.endswith(".doc"):
        return extract_docx(file_bytes)
    if name.endswith((".txt", ".csv", ".tsv")):
        return file_bytes.decode("utf-8", errors="replace")
    return ""


# ==================== CHUNKING ====================

def split_into_chunks(text: str, max_chars: int = 6000) -> list[str]:
    """Matnni AI ga jo'natish uchun bo'laklarga ajratish."""
    if not text:
        return []

    if len(text) <= max_chars:
        return [text]

    # Avval qatorlarga ajratamiz, keyin qator-qator yig'amiz
    lines = text.split("\n")
    chunks = []
    current = []
    current_len = 0

    for line in lines:
        line_len = len(line) + 1
        if current_len + line_len > max_chars and current:
            chunks.append("\n".join(current))
            current = [line]
            current_len = line_len
        else:
            current.append(line)
            current_len += line_len

    if current:
        chunks.append("\n".join(current))
    return chunks


# ==================== AI EXTRACTION ====================

ALLOWED_TOPICS = {
    # Matematika
    "algebra", "planimetry", "stereometry", "trigonometry", "analysis",
    "combinatorics", "probability", "logarithms",
    # Ingliz tili (Milliy Sertifikat)
    "eng_reading", "eng_listening", "eng_grammar", "eng_vocabulary", "eng_writing",
}


EXTRACTION_PROMPT = """Sen matematika va ingliz tili test mutaxassisisan.

Quyidagi matndan barcha TEST savollarni topib, JSON formatga aylantiring.

⚠️ MUHIM QOIDALAR:
1. Faqat haqiqiy test savollarni oling (4 yoki 5 variantli)
2. Har savolda aniq 4 ta variant bo'lishi kerak (A, B, C, D)
3. To'g'ri javob hujjatda aniq belgilangan bo'lsa (✓, *, bold, "to'g'ri", javob kaliti) —
   uni "correct" ga yoz va "answer_source": "marked" qo'y.
4. Agar to'g'ri javob belgilanmagan bo'lsa — savolni TASHLAMA. O'zing yech va to'g'ri
   javobni aniqla, "correct" ga yoz va "answer_source": "solved" qo'y.
   • Matematika: masalani qadam-baqadam yech, javobni variantlardan tanla.
   • Ingliz tili: grammatika/lug'at qoidasi bo'yicha to'g'risini tanla.
   • Aniq ishonchsiz bo'lsang (masalan, kontekst yetishmasa) — o'shanda o'tkazib yubor.
5. Tushuntirish bo'lmasa, qisqacha o'zing yoz (1-2 jumla). "solved" bo'lsa — yechim qadamlarini yoz.

🧹 MATNNI TOZALASH (juda muhim):
• PDF artefaktlarini olib tashlang: ortiqcha bo'sh qatorlar, qator buzilishlari
• Matematik italic Unicode harflarni oddiy harflar bilan almashtir: 𝐴𝐵𝐶𝐷 → ABCD
• Vektor strelka takrorlanmalarini bittaga keltir: AB⃗⃗⃗⃗⃗⃗ → vec(AB) yoki AB→
• Yopiq formulalarni LaTeX'da yoz: $x^2 + 1$, $\\frac{a}{b}$, $\\sqrt{x}$, $\\sin\\alpha$
• Indeks va daraja: x_1, x^2 yoki $x_1$, $x^2$ — har qaysisi to'g'ri
• Murakkab struktura uchun LaTeX'dan foydalan: $\\vec{AB} \\cdot \\vec{CD}$
• "1A) javob" ko'rinishidagi formatlardan tozalang
• Bog'lanmagan bo'g'inlarni tiklang: "tenglik-\\nni" → "tenglikni"
• Savol matn 50-300 belgi orasida bo'lsin (juda uzun bo'lsa qisqartir)
• Variantlar har biri 1-100 belgi

🎯 MAVZU TANLASH (topic_code):
Matematika:
- algebra: tenglamalar, ko'phadlar, funksiyalar
- planimetry: tekislikdagi geometriya (uchburchak, doira, to'rtburchak)
- stereometry: fazoda geometriya (kub, prizma, shar, konus)
- trigonometry: sin, cos, tan, trigonometrik tenglamalar
- analysis: limit, hosila, integral
- combinatorics: o'rinlashtirish, gruppalash
- probability: ehtimol, statistika
- logarithms: logarifmlar

Ingliz tili (Milliy Sertifikat):
- eng_reading: matn o'qib tushunish
- eng_listening: tinglash mashqlari
- eng_grammar: grammatika (zamonlar, gap qurish, articles, prepositions)
- eng_vocabulary: so'z birikmalari, sinonim/antonim, idiomalar
- eng_writing: yozish (essay, letter, report)

QIYINLIK:
- -2.0: juda oson
- -1.0: oson
- 0.0: o'rta
- 1.0: qiyin
- 2.0: juda qiyin

JAVOB FORMATI (faqat JSON):
{
  "tests": [
    {
      "topic_code": "algebra",
      "question": "Savol matni",
      "options": [
        {"id":"A","text":"variant A"},
        {"id":"B","text":"variant B"},
        {"id":"C","text":"variant C"},
        {"id":"D","text":"variant D"}
      ],
      "correct": "B",
      "answer_source": "marked",
      "explanation": "Qisqa tushuntirish",
      "difficulty": 0.0
    }
  ]
}

"answer_source": "marked" (hujjatda belgilangan) yoki "solved" (AI o'zi yechgan).

Agar savol topilmasa: {"tests": []}

Matn:
"""


def _validate_extracted_tests(tests: list) -> list:
    """AI qaytarган test ro'yxatini tekshirish va tozalash (matn ham, rasm ham uchun)."""
    valid = []
    for t in tests:
        if not isinstance(t, dict):
            continue
        if not all(k in t for k in ("topic_code", "question", "options", "correct")):
            continue
        if t["topic_code"] not in ALLOWED_TOPICS:
            continue
        opts = t.get("options", [])
        if not isinstance(opts, list) or len(opts) != 4:
            continue
        opt_ids = {o.get("id") for o in opts}
        if opt_ids != {"A", "B", "C", "D"}:
            continue
        if t["correct"] not in opt_ids:
            continue
        if t.get("answer_source") not in ("marked", "solved"):
            t["answer_source"] = "solved"
        if not t.get("explanation"):
            t["explanation"] = "Tushuntirish keyinroq qo'shiladi."
        try:
            t["difficulty"] = float(t.get("difficulty", 0))
        except (ValueError, TypeError):
            t["difficulty"] = 0.0
        valid.append(t)
    return valid


async def ai_extract_tests_from_text(text: str) -> Optional[dict]:
    """AI orqali matndan test'larni ajratib olish."""
    client = ai_service.get_client()
    if not client:
        return None

    # AI ga kirish'da matnni dastlabki tozalash (token kamayadi + AI'ga osonroq)
    try:
        from bot.services.kontent.latex_render import clean_math_text
        text = clean_math_text(text)
    except Exception:
        pass

    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen test ekstraktor. Faqat to'g'ri JSON qaytar."},
                {"role": "user", "content": EXTRACTION_PROMPT + text},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,  # past — aniq qaytarsin
            max_tokens=4000,
        )
        content = resp.choices[0].message.content
        data = json.loads(content)
        tests = data.get("tests", [])
        valid = _validate_extracted_tests(tests)

        return {
            "tests": valid,
            "tokens_in": resp.usage.prompt_tokens,
            "tokens_out": resp.usage.completion_tokens,
            "raw_count": len(tests),
        }
    except Exception as e:
        log.exception(f"AI extract failed: {e}")
        return None


# ==================== SKANER PDF — VISION (rasm) ====================

def render_pdf_pages_to_images(file_bytes: bytes, max_pages: int = 20, dpi: int = 150) -> list[bytes]:
    """PDF sahifalarini PNG rasmlarga aylantirish (skaner/rasm PDF uchun).

    PyMuPDF (fitz) ishlatadi. Har sahifa — bitta PNG. Vision AI shu rasmlarni o'qiydi.
    """
    images = []
    try:
        import fitz  # PyMuPDF
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for i, page in enumerate(doc):
                if i >= max_pages:
                    break
                try:
                    pix = page.get_pixmap(dpi=dpi)
                    images.append(pix.tobytes("png"))
                except Exception as e:
                    log.warning(f"PDF page {i} render failed: {e}")
    except Exception as e:
        log.exception(f"render_pdf_pages_to_images failed: {e}")
    return images


async def ai_extract_tests_from_image(png_bytes: bytes) -> Optional[dict]:
    """Vision AI orqali RASM (skaner sahifa)dan test'larni ajratib olish.

    Matn ajratib bo'lmaydigan (skaner/rasm) PDF sahifalari uchun — gpt-4o-mini
    vision rasmni o'qiydi, formulalarni ham tushunadi.
    """
    client = ai_service.get_client()
    if not client:
        return None
    import base64
    b64 = base64.b64encode(png_bytes).decode("ascii")
    try:
        resp = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": "Sen test ekstraktor. Faqat to'g'ri JSON qaytar."},
                {"role": "user", "content": [
                    {"type": "text", "text": EXTRACTION_PROMPT + "\n(Matn rasmда — diqqat bilan o'qing.)"},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                ]},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=4000,
        )
        content = resp.choices[0].message.content
        data = json.loads(content)
        tests = data.get("tests", [])
        valid = _validate_extracted_tests(tests)
        return {
            "tests": valid,
            "tokens_in": resp.usage.prompt_tokens,
            "tokens_out": resp.usage.completion_tokens,
            "raw_count": len(tests),
        }
    except Exception as e:
        log.exception(f"AI vision extract failed: {e}")
        return None


async def extract_and_parse(file_bytes: bytes, filename: str) -> dict:
    """To'liq pipeline: fayl → matn → chunks → AI → tests.

    Returns:
        {
            "ok": bool,
            "text_length": int,
            "chunks": int,
            "tests": list[dict],
            "total_cost_usd": float,
            "errors": list[str],
        }
    """
    text = extract_text_from_file(file_bytes, filename)
    if not text:
        return {"ok": False, "tests": [], "errors": ["Faylni o'qib bo'lmadi yoki matn yo'q"]}

    chunks = split_into_chunks(text, max_chars=6000)
    all_tests = []
    total_in = 0
    total_out = 0
    errors = []

    # Xarajat himoyasi: bitta yuklamada ko'pi bilan MAX_CHUNKS ta AI chaqiruvi.
    # Katta PDF (yuzlab sahifa) yuzlab pulli so'rovga aylanib ketmasligi uchun.
    MAX_CHUNKS = 40
    if len(chunks) > MAX_CHUNKS:
        errors.append(
            f"Fayl juda katta: {len(chunks)} bo'lakdan faqat {MAX_CHUNKS} tasi qayta ishlandi. "
            "Faylni bo'lib yuklang."
        )
        chunks = chunks[:MAX_CHUNKS]

    for i, chunk in enumerate(chunks):
        result = await ai_extract_tests_from_text(chunk)
        if not result:
            errors.append(f"Chunk {i+1} — AI javob bermadi")
            continue
        all_tests.extend(result["tests"])
        total_in += result["tokens_in"]
        total_out += result["tokens_out"]

    cost = ai_service.estimate_cost_usd(total_in, total_out)

    return {
        "ok": True,
        "text_length": len(text),
        "chunks": len(chunks),
        "tests": all_tests,
        "total_cost_usd": cost,
        "errors": errors,
    }
