"""
Bulk import — 10 ming+ test'larni tezda yuklash uchun.

3 ta usul:
1. CSV/TSV fayl yuklash (Excel'dan eksport)
2. JSON fayl yuklash (strukturali)
3. AI bulk generator (background, son tanlash)
"""
import csv
import io
import json
import asyncio
import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    BufferedInputFile, Document,
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func

from bot.database import User, Topic, Test, Subject
from bot.services import rollar
from bot.services import ai as ai_service
from bot.handlers.admin import admin_only

log = logging.getLogger(__name__)
router = Router()


class BulkFlow(StatesGroup):
    awaiting_csv = State()
    awaiting_json = State()
    awaiting_smart_file = State()
    awaiting_ai_topic = State()
    awaiting_ai_count = State()


# ==================== ADMIN MENYU ====================

def bulk_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📄 PDF/PPT/Word yuklash (avto)", callback_data="bulk:smart")],
        [InlineKeyboardButton(text="📊 Excel yuklash (avto)", callback_data="bulk:smart")],
        [InlineKeyboardButton(text="📥 CSV (qo'lda formatlangan)", callback_data="bulk:csv")],
        [InlineKeyboardButton(text="📥 JSON", callback_data="bulk:json")],
        [InlineKeyboardButton(text="🤖 AI bulk generator", callback_data="bulk:ai")],
        [InlineKeyboardButton(text="📋 CSV shablon yuklab olish", callback_data="bulk:template")],
        [InlineKeyboardButton(text="📚 Mavzular ro'yxati", callback_data="bulk:topics")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")],
    ])


@router.message(Command("bulk"))
@router.callback_query(F.data == "adv:bulk")
async def bulk_menu(event, user: User):
    if not admin_only(user):
        if isinstance(event, CallbackQuery):
            await event.answer("Faqat admin", show_alert=True)
        return

    msg = event.message if isinstance(event, CallbackQuery) else event

    text = (
        "📚 <b>10K+ TEST YUKLASH MENYUSI</b>\n\n"
        "Quyidagi 3 ta yo'l mavjud:\n\n"
        "<b>1️⃣ CSV/Excel yuklash</b>\n"
        "  • Excel'da shablon to'ldiring\n"
        "  • CSV qilib saqlang\n"
        "  • Bot'ga yuboring\n"
        "  • 1-2 daqiqada 1000+ test\n\n"
        "<b>2️⃣ JSON yuklash</b>\n"
        "  • Strukturali fayl uchun\n"
        "  • Web scraping yoki dastur natijasi\n\n"
        "<b>3️⃣ AI bulk generator</b>\n"
        "  • Mavzu + son tanlaysiz\n"
        "  • Bot fonda ishlaydi\n"
        "  • 500 ta test 30 daqiqada\n\n"
        "Tanlang 👇"
    )

    if isinstance(event, CallbackQuery):
        await msg.edit_text(text, reply_markup=bulk_menu_kb())
        await event.answer()
    else:
        await msg.answer(text, reply_markup=bulk_menu_kb())


# ==================== CSV SHABLON ====================

CSV_HEADER = "topic_code,question,option_a,option_b,option_c,option_d,correct,explanation,difficulty"

CSV_TEMPLATE_ROWS = [
    CSV_HEADER,
    'algebra,"x² - 5x + 6 = 0 tenglamani yeching","x=1,2","x=2,3","x=3,4","x=-2,-3",B,"Vyetta teoremasi orqali x1+x2=5, x1·x2=6 dan x=2,3",0.5',
    'algebra,"log₂(8) = ?","2","3","4","8",B,"2³=8, demak log₂(8)=3",-1.0',
    'eng_grammar,"She ___ to the gym every morning.","go","goes","going","went",B,"Present Simple, 3rd person singular — qo''shadi -s/-es",0.0',
    'eng_vocabulary,"Choose the synonym of HAPPY","sad","joyful","angry","tired",B,"Happy va joyful — sinonim, ikkalasi ham xursandlik",0.5',
]


@router.callback_query(F.data == "bulk:template")
async def download_template(callback: CallbackQuery, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    content = "\n".join(CSV_TEMPLATE_ROWS).encode("utf-8")
    file = BufferedInputFile(content, filename="ustoz_test_shablon.csv")

    explanation = (
        "📋 <b>CSV SHABLON</b>\n\n"
        "<b>Maydonlar:</b>\n"
        "• <code>topic_code</code> — mavzu kodi (algebra, eng_grammar, ...)\n"
        "• <code>question</code> — savol matni\n"
        "• <code>option_a/b/c/d</code> — 4 ta variant\n"
        "• <code>correct</code> — to'g'ri javob: A, B, C yoki D\n"
        "• <code>explanation</code> — tushuntirish\n"
        "• <code>difficulty</code> — qiyinlik: -3.0 (oson) dan +3.0 (qiyin) gacha\n\n"
        "<b>Excel'da:</b>\n"
        "1. Faylni ochib to'ldiring\n"
        "2. Save As → CSV UTF-8 formatida saqlang\n"
        "3. Bot'ga yuboring\n\n"
        "<b>Mavzu kodlari:</b>\n"
        "Matematika: <code>algebra, planimetry, stereometry, trigonometry, analysis, combinatorics, probability, logarithms</code>\n"
        "Ingliz: <code>eng_reading, eng_listening, eng_grammar, eng_vocabulary, eng_writing</code>"
    )

    await callback.message.answer_document(file, caption=explanation)
    await callback.answer("✅ Shablon yuborildi")


# ==================== CSV YUKLASH ====================

@router.callback_query(F.data == "bulk:csv")
async def csv_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await state.set_state(BulkFlow.awaiting_csv)
    await callback.message.answer(
        "📥 <b>CSV yuklash</b>\n\n"
        "Iltimos CSV faylni bot'ga yuboring (drag-drop yoki attach orqali).\n\n"
        "💡 Format shablonini olish: /bulk → 'CSV shablon yuklab olish'\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(BulkFlow.awaiting_csv, F.document)
async def csv_received(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        await state.clear()
        return

    doc: Document = message.document
    if not doc.file_name or not doc.file_name.lower().endswith((".csv", ".tsv", ".txt")):
        await message.answer("⚠️ CSV/TSV fayl yuboring.")
        return

    if doc.file_size and doc.file_size > 20 * 1024 * 1024:
        await message.answer("⚠️ Fayl 20 MB dan katta. Bo'lib yuboring.")
        return

    placeholder = await message.answer("⏳ Fayl yuklanmoqda...")

    try:
        file_info = await message.bot.get_file(doc.file_id)
        bio = await message.bot.download_file(file_info.file_path)
        raw = bio.read().decode("utf-8", errors="replace")
    except Exception as e:
        await placeholder.edit_text(f"❌ Fayl o'qib bo'lmadi: {e}")
        await state.clear()
        return

    delimiter = "\t" if doc.file_name.lower().endswith(".tsv") or "\t" in raw[:200] else ","

    reader = csv.DictReader(io.StringIO(raw), delimiter=delimiter)
    expected_fields = {"topic_code", "question", "option_a", "option_b", "option_c", "option_d", "correct", "explanation"}

    fieldnames = set(f.strip().lower() for f in (reader.fieldnames or []))
    missing = expected_fields - fieldnames
    if missing:
        await placeholder.edit_text(
            f"❌ Quyidagi maydonlar yetishmayapti:\n<code>{', '.join(missing)}</code>\n\n"
            "Shablon olish: <code>/bulk</code> → CSV shablon"
        )
        await state.clear()
        return

    # Topic cache
    topics_map = {t.code: t.id for t in (await session.execute(select(Topic))).scalars().all()}

    inserted = 0
    skipped = 0
    errors = []

    await placeholder.edit_text("⏳ Test'lar qo'shilmoqda... (1000 ta = 10-20 sekund)")

    for i, row in enumerate(reader, 2):
        try:
            topic_code = (row.get("topic_code") or "").strip()
            if topic_code not in topics_map:
                errors.append(f"qator {i}: noma'lum mavzu '{topic_code}'")
                skipped += 1
                continue

            question = (row.get("question") or "").strip()
            options = [
                {"id": "A", "text": (row.get("option_a") or "").strip()},
                {"id": "B", "text": (row.get("option_b") or "").strip()},
                {"id": "C", "text": (row.get("option_c") or "").strip()},
                {"id": "D", "text": (row.get("option_d") or "").strip()},
            ]
            correct = (row.get("correct") or "").strip().upper()
            explanation = (row.get("explanation") or "").strip()

            if not question or not all(o["text"] for o in options) or correct not in ("A", "B", "C", "D"):
                skipped += 1
                errors.append(f"qator {i}: to'liq emas")
                continue

            try:
                difficulty = float(row.get("difficulty", "0").strip() or "0")
            except (ValueError, AttributeError):
                difficulty = 0.0

            # Storage-quality cleanup
            from bot.services.latex_render import clean_math_text
            question = clean_math_text(question)
            explanation = clean_math_text(explanation)
            options = [{"id": o["id"], "text": clean_math_text(o["text"])} for o in options]

            test = Test(
                topic_id=topics_map[topic_code],
                question_text=question,
                options=options,
                correct_option_id=correct,
                explanation=explanation or "Tushuntirish yo'q",
                difficulty=difficulty,
                source="csv_bulk",
                is_published=True,
            )
            session.add(test)
            inserted += 1

            if inserted % 100 == 0:
                await session.commit()
        except Exception as e:
            skipped += 1
            errors.append(f"qator {i}: {e}")
            log.exception(f"Row {i} error: {e}")

    await session.commit()
    await state.clear()

    result_text = (
        f"✅ <b>Yuklash tugadi</b>\n\n"
        f"📥 Qo'shildi: <b>{inserted}</b>\n"
        f"⚠️ O'tkazib yuborildi: <b>{skipped}</b>\n\n"
    )
    if errors:
        result_text += "<b>Xatolar (birinchi 10):</b>\n"
        for e in errors[:10]:
            result_text += f"  • {e}\n"

    await placeholder.edit_text(result_text)


# ==================== JSON YUKLASH ====================

@router.callback_query(F.data == "bulk:json")
async def json_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await state.set_state(BulkFlow.awaiting_json)
    json_format = (
        "{\n"
        '  "tests": [\n'
        '    {\n'
        '      "topic_code": "algebra",\n'
        '      "question": "...",\n'
        '      "options": [{"id":"A","text":"..."}, ...],\n'
        '      "correct": "B",\n'
        '      "explanation": "...",\n'
        '      "difficulty": 0.0\n'
        '    }\n'
        '  ]\n'
        "}"
    )
    await callback.message.answer(
        "📥 <b>JSON yuklash</b>\n\n"
        "Quyidagi formatdagi JSON fayl yuboring:\n\n"
        f"<code>{json_format}</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(BulkFlow.awaiting_json, F.document)
async def json_received(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        await state.clear()
        return

    doc: Document = message.document
    if not doc.file_name or not doc.file_name.lower().endswith(".json"):
        await message.answer("⚠️ JSON fayl yuboring.")
        return

    placeholder = await message.answer("⏳ JSON o'qilmoqda...")

    try:
        file_info = await message.bot.get_file(doc.file_id)
        bio = await message.bot.download_file(file_info.file_path)
        data = json.loads(bio.read().decode("utf-8"))
    except Exception as e:
        await placeholder.edit_text(f"❌ JSON xato: {e}")
        await state.clear()
        return

    tests = data.get("tests", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    if not tests:
        await placeholder.edit_text("❌ JSON ichida 'tests' massivi yo'q.")
        await state.clear()
        return

    topics_map = {t.code: t.id for t in (await session.execute(select(Topic))).scalars().all()}

    inserted = 0
    skipped = 0

    for t_data in tests:
        try:
            topic_code = t_data.get("topic_code", "")
            if topic_code not in topics_map:
                skipped += 1
                continue

            options = t_data.get("options", [])
            if not isinstance(options, list) or len(options) != 4:
                skipped += 1
                continue

            from bot.services.latex_render import clean_math_text
            q_text = clean_math_text(t_data["question"])
            expl = clean_math_text(t_data.get("explanation", "Tushuntirish yo'q"))
            options = [{"id": o["id"], "text": clean_math_text(o["text"])} for o in options]

            test = Test(
                topic_id=topics_map[topic_code],
                question_text=q_text,
                options=options,
                correct_option_id=t_data["correct"],
                explanation=expl,
                difficulty=float(t_data.get("difficulty", 0.0)),
                source="json_bulk",
                is_published=True,
            )
            session.add(test)
            inserted += 1
            if inserted % 100 == 0:
                await session.commit()
        except Exception as e:
            skipped += 1
            log.warning(f"JSON test skip: {e}")

    await session.commit()
    await state.clear()
    await placeholder.edit_text(
        f"✅ JSON yuklandi\n\n"
        f"📥 Qo'shildi: <b>{inserted}</b>\n"
        f"⚠️ O'tkazib yuborildi: <b>{skipped}</b>"
    )


# ==================== AI BULK GENERATOR ====================

@router.callback_query(F.data == "bulk:ai")
async def ai_bulk_menu(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    if not ai_service.is_available():
        await callback.answer("⚠️ Generator mavjud emas", show_alert=True)
        return

    # Faqat joriy fan mavzulari: aks holda matematikani tanlab turib
    # fizika va tarix mavzulari ham chiqadi.
    fan = rollar.faol_fan(user)
    sorov = select(Topic).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    rows = []
    for t in topics[:20]:
        rows.append([InlineKeyboardButton(
            text=f"{t.icon} {t.name_uz_lat}",
            callback_data=f"bulk_ai_topic:{t.id}",
        )])
    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:bulk")])

    await callback.message.edit_text(
        "🤖 <b>AI BULK GENERATOR</b>\n\n"
        "Qaysi mavzu uchun ko'p test tayyorlaymiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("bulk_ai_topic:"))
async def ai_bulk_count(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    topic_id = int(callback.data.split(":")[1])
    topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        await callback.answer("Topilmadi", show_alert=True)
        return

    await state.update_data(topic_id=topic_id, topic_name=topic.name_uz_lat)

    rows = []
    for count in [25, 50, 100, 250, 500, 1000]:
        cost = (count * 0.005)  # taxminiy
        rows.append([InlineKeyboardButton(
            text=f"{count} ta (~${cost:.2f})",
            callback_data=f"bulk_ai_go:{count}",
        )])
    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="bulk:ai")])

    await callback.message.edit_text(
        f"🤖 <b>AI Bulk Generator</b>\n\n"
        f"📚 Mavzu: <b>{topic.icon} {topic.name_uz_lat}</b>\n\n"
        f"Necha ta test yaratamiz?\n\n"
        f"💡 Har 25 ta ~10-20 sekund vaqt oladi.\n"
        f"💰 Narx taxminiy (gpt-4o)",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("bulk_ai_go:"))
async def ai_bulk_go(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    count = int(callback.data.split(":")[1])
    data = await state.get_data()
    topic_id = data.get("topic_id")
    topic_name = data.get("topic_name", "Mavzu")

    if not topic_id:
        await callback.answer("Mavzu tanlanmagan", show_alert=True)
        return

    await callback.message.edit_text(
        f"🚀 <b>Bulk generation boshlandi!</b>\n\n"
        f"📚 Mavzu: {topic_name}\n"
        f"🎯 Maqsad: {count} ta test\n\n"
        f"⏳ Fonda ishlaymoqda... Tugaganda xabar beraman."
    )
    await callback.answer("Boshlandi!")
    await state.clear()

    # Background task
    asyncio.create_task(_bulk_generate_task(
        bot=callback.bot,
        admin_tg_id=user.tg_user_id,
        topic_id=topic_id,
        topic_name=topic_name,
        target_count=count,
    ))


async def _bulk_generate_task(bot, admin_tg_id: int, topic_id: int, topic_name: str, target_count: int):
    """Background AI generator. Har 5 ta test alohida batch'da."""
    from bot.database import SessionLocal

    inserted = 0
    failed = 0
    total_cost = 0.0
    batch_size = 5
    start_time = datetime.utcnow()

    progress_msg = None
    try:
        progress_msg = await bot.send_message(
            admin_tg_id,
            f"⏳ <b>Bulk generation davom etmoqda...</b>\n\n"
            f"📚 {topic_name}\n"
            f"🎯 0 / {target_count}",
        )
    except Exception:
        pass

    async with SessionLocal() as session:
        # Muvaffaqiyatsizlik byudjeti: model kvota tugagani yoki doim
        # dublikat qaytargani uchun sikl abadiy aylanib qolmasin —
        # ilgari `failed += 1; continue` yo'lida `inserted` hech qachon
        # oshmasdi va vazifa cheksiz ishlar edi.
        xato_chegarasi = max(50, target_count)
        while inserted < target_count and failed < xato_chegarasi:
            remaining = target_count - inserted
            this_batch = min(batch_size, remaining)

            try:
                # Eng oddiy: bittadan generatsiya qilamiz
                for _ in range(this_batch):
                    if inserted >= target_count:
                        break

                    # Tasodifiy qiyinlik
                    import random
                    difficulty = random.uniform(-1.5, 1.5)

                    result = await ai_service.generate_test(topic_name, difficulty=difficulty)
                    if not result:
                        failed += 1
                        continue

                    data = result["data"]

                    # Dublikat tekshiruv (juda oddiy: question matni)
                    existing = (await session.execute(
                        select(Test).where(
                            Test.question_text == data["question"],
                            Test.topic_id == topic_id,
                        ).limit(1)
                    )).scalar_one_or_none()
                    if existing:
                        failed += 1
                        continue

                    from bot.services.latex_render import clean_math_text
                    q_text = clean_math_text(data["question"])
                    expl = clean_math_text(data["explanation"])
                    opts = [{"id": o["id"], "text": clean_math_text(o["text"])} for o in data["options"]]

                    test = Test(
                        topic_id=topic_id,
                        question_text=q_text,
                        options=opts,
                        correct_option_id=data["correct"],
                        explanation=expl,
                        difficulty=difficulty,
                        source="ai_bulk",
                        is_ai_generated=True,
                        is_published=True,
                    )
                    session.add(test)
                    inserted += 1
                    total_cost += ai_service.estimate_cost_usd(result["tokens_in"], result["tokens_out"])

                await session.commit()

                # Progress update har 10 ta test
                if inserted % 10 == 0 and progress_msg:
                    try:
                        await progress_msg.edit_text(
                            f"⏳ <b>Bulk generation davom etmoqda...</b>\n\n"
                            f"📚 {topic_name}\n"
                            f"🎯 {inserted} / {target_count}\n"
                            f"💰 ${total_cost:.3f}\n"
                            f"❌ Xato: {failed}"
                        )
                    except Exception:
                        pass

            except Exception as e:
                log.exception(f"Bulk batch error: {e}")
                failed += this_batch
                await asyncio.sleep(2)

    # Yakuniy xabar
    duration = (datetime.utcnow() - start_time).total_seconds()
    try:
        await bot.send_message(
            admin_tg_id,
            f"✅ <b>BULK GENERATION TUGADI</b>\n\n"
            f"📚 {topic_name}\n"
            f"✅ Qo'shildi: <b>{inserted}</b>\n"
            f"❌ Xato/dublikat: {failed}\n"
            f"⏱ Vaqt: {int(duration//60)}m {int(duration%60)}s\n"
            f"💰 Narx: ${total_cost:.3f}\n\n"
            f"Test'lar avtomatik publish qilindi va user'lar uchun mavjud."
        )
    except Exception as e:
        log.warning(f"Final notify failed: {e}")


# ==================== Bekor qilish ====================

@router.message(Command("cancel"))
async def cancel_flow(message: Message, state: FSMContext):
    """`/cancel` — barcha oqimlar uchun YAGONA egasi.

    `manual_test.py` va `promocode_admin.py` da ham shu nomli handler
    bor, lekin bu router ulardan OLDIN ulanadi (`main.py`), ya'ni
    amalda doim shu ishlaydi. Uchalasi ham bir xil ish qiladi
    (holatni tozalash), shuning uchun bu zarar qilmaydi — lekin
    holat BO'LMAGANDA ilgari bu yerdan jimgina chiqilardi: odam
    `/cancel` yozardi va bot umuman javob bermasdi.
    """
    if await state.get_state():
        await state.clear()
        await message.answer("❌ Bekor qilindi.")
    else:
        await message.answer("Bekor qiladigan amal yo'q.")


# ==================== SMART UPLOAD (PDF/PPT/Excel/Word) ====================

SUPPORTED_EXTENSIONS = (".pdf", ".pptx", ".ppt", ".xlsx", ".xls", ".docx", ".doc", ".txt")


@router.callback_query(F.data == "bulk:smart")
async def smart_upload_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    from bot.services import ai as ai_service
    if not ai_service.is_available():
        await callback.answer("⚠️ AI sozlanmagan", show_alert=True)
        return

    await state.set_state(BulkFlow.awaiting_smart_file)
    await callback.message.answer(
        "📄 <b>AVTOMATIK YUKLASH (Bot o'zi tushunadi)</b>\n\n"
        "Quyidagi formatlardagi faylni yuboring:\n\n"
        "📄 <b>PDF</b> — kitob, qo'llanma, test bazasi\n"
        "🎬 <b>PPT/PPTX</b> — taqdimot slaydlari\n"
        "📊 <b>Excel (XLSX)</b> — jadval\n"
        "📝 <b>Word (DOCX)</b> — matn hujjat\n"
        "📃 <b>TXT</b> — oddiy matn\n\n"
        "🤖 <b>Bot avtomatik:</b>\n"
        "  1️⃣ Matnni ajratib oladi\n"
        "  2️⃣ Har testni topadi (savol + variantlar + javob)\n"
        "  3️⃣ Mavzulashtirib bazaga yuklaydi\n\n"
        "⚠️ Diqqat:\n"
        "  • Maks 20 MB\n"
        "  • Skanerlangan PDF emas, matnli bo'lsin\n"
        "  • Aniq to'g'ri javob belgilangan bo'lsin (✓, *, bold yoki yozilgan)\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(BulkFlow.awaiting_smart_file, F.document)
async def smart_upload_received(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        await state.clear()
        return

    doc: Document = message.document
    name = (doc.file_name or "").lower()
    if not any(name.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        await message.answer(
            f"⚠️ Qo'llab-quvvatlanmaydigan fayl turi.\n\n"
            f"Qabul qilinadi: PDF, PPT, PPTX, Excel, Word, TXT"
        )
        return

    if doc.file_size and doc.file_size > 20 * 1024 * 1024:
        await message.answer("⚠️ Fayl 20 MB dan katta. Bo'lib yuboring.")
        return

    placeholder = await message.answer(
        f"⏳ <b>Fayl tahlil qilinmoqda...</b>\n\n"
        f"📄 {doc.file_name}\n"
        f"📦 {doc.file_size // 1024} KB\n\n"
        f"1/4 — Fayl yuklab olinmoqda..."
    )

    try:
        file_info = await message.bot.get_file(doc.file_id)
        bio = await message.bot.download_file(file_info.file_path)
        file_bytes = bio.read()
    except Exception as e:
        reason = str(e).strip() or (
            "fayl juda katta bo'lishi mumkin. Telegram botlari faqat ~20 MB gacha "
            "fayl yuklay oladi. Faylni bo'laklarga bo'lib yuboring."
        )
        await placeholder.edit_text(f"❌ Faylni yuklab bo'lmadi: {reason}")
        await state.clear()
        return

    try:
        await placeholder.edit_text(
            f"⏳ <b>Fayl tahlil qilinmoqda...</b>\n\n"
            f"📄 {doc.file_name}\n\n"
            f"2/4 — Matn ajratilmoqda..."
        )
    except Exception:
        pass

    # Background processing
    asyncio.create_task(_smart_upload_task(
        bot=message.bot,
        admin_tg_id=user.tg_user_id,
        progress_msg=placeholder,
        file_bytes=file_bytes,
        filename=doc.file_name,
    ))
    await state.clear()


async def _smart_upload_task(bot, admin_tg_id: int, progress_msg, file_bytes: bytes, filename: str):
    """Background: PDF/PPT/Excel → text → AI → tests → DB."""
    from bot.services import document_extractor
    from bot.database import SessionLocal

    try:
        # 1. Extract text
        from bot.services.document_extractor import (
            extract_text_from_file, split_into_chunks, ai_extract_tests_from_text,
            render_pdf_pages_to_images, ai_extract_tests_from_image,
        )
        text = extract_text_from_file(file_bytes, filename)

        all_tests = []
        total_in = 0
        total_out = 0
        text_len = len(text or "")
        units_count = 0  # bo'lak yoki sahifa soni (hisobotда)

        if text and len(text) >= 50:
            # ===== MATNLI yo'l =====
            chunks = split_into_chunks(text, max_chars=6000)
            units_count = len(chunks)
            try:
                await progress_msg.edit_text(
                    f"⏳ <b>Tahlil davom etmoqda...</b>\n\n"
                    f"📄 {filename}\n"
                    f"📝 Matn: {text_len:,} belgi\n"
                    f"📦 Bo'laklar: {len(chunks)} ta\n\n"
                    f"3/4 — AI test'larni topmoqda... (har bo'lak 5-10 sek)"
                )
            except Exception:
                pass

            for i, chunk in enumerate(chunks):
                try:
                    result = await ai_extract_tests_from_text(chunk)
                    if result and result["tests"]:
                        all_tests.extend(result["tests"])
                        total_in += result["tokens_in"]
                        total_out += result["tokens_out"]
                except Exception as e:
                    log.exception(f"Chunk {i} extract error: {e}")
                if (i + 1) % 3 == 0 or (i + 1) == len(chunks):
                    try:
                        await progress_msg.edit_text(
                            f"⏳ <b>Tahlil davom etmoqda...</b>\n\n"
                            f"📄 {filename}\n"
                            f"📦 Bo'laklar: {i+1}/{len(chunks)}\n"
                            f"🧪 Topilgan testlar: {len(all_tests)}\n\n"
                            f"3/4 — AI tahlil qilmoqda..."
                        )
                    except Exception:
                        pass

        elif filename.lower().endswith(".pdf"):
            # ===== SKANER / RASM PDF — VISION yo'li =====
            try:
                await progress_msg.edit_text(
                    f"⏳ <b>Skaner PDF aniqlandi</b>\n\n"
                    f"📄 {filename}\n"
                    f"🖼 Sahifalar rasm orqali o'qilmoqda (vision AI)...\n"
                    f"⏳ Biroz uzoqroq vaqt oladi."
                )
            except Exception:
                pass

            images = render_pdf_pages_to_images(file_bytes, max_pages=20)
            units_count = len(images)
            if not images:
                await progress_msg.edit_text(
                    f"❌ <b>PDF sahifalarini o'qib bo'lmadi.</b>\n\n"
                    f"📄 {filename}\n"
                    f"Fayl buzilган yoki bo'sh bo'lishi mumkin."
                )
                return

            for i, img in enumerate(images):
                try:
                    result = await ai_extract_tests_from_image(img)
                    if result and result["tests"]:
                        all_tests.extend(result["tests"])
                        total_in += result["tokens_in"]
                        total_out += result["tokens_out"]
                except Exception as e:
                    log.exception(f"Page {i} vision extract error: {e}")
                if (i + 1) % 2 == 0 or (i + 1) == len(images):
                    try:
                        await progress_msg.edit_text(
                            f"⏳ <b>Skaner PDF o'qilmoqda...</b>\n\n"
                            f"📄 {filename}\n"
                            f"🖼 Sahifalar: {i+1}/{len(images)}\n"
                            f"🧪 Topilgan testlar: {len(all_tests)}\n\n"
                            f"Vision AI rasmni o'qiyapti..."
                        )
                    except Exception:
                        pass
        else:
            await progress_msg.edit_text(
                f"❌ <b>Fayldan matn ajratilmadi.</b>\n\n"
                f"📄 {filename}\n"
                f"Skaner PDF bo'lsa — uни PDF formatда yuboring (rasm orqali o'qiyman).\n"
                f"Boshqa format bo'lsa — matnli versiya yuboring."
            )
            return

        if not all_tests:
            from bot.services import ai as ai_service
            cost = ai_service.estimate_cost_usd(total_in, total_out)
            await progress_msg.edit_text(
                f"⚠️ <b>Test topilmadi.</b>\n\n"
                f"📄 {filename}\n"
                f"📝 Matn: {text_len:,} belgi · 📦 {units_count} bo'lak/sahifa\n"
                f"💰 AI xarajati: ${cost:.4f}\n\n"
                f"Sabab: faylда aniq 4-variantli test topilmadi."
            )
            return

        # 3. Save to DB
        try:
            await progress_msg.edit_text(
                f"⏳ <b>Bazaga yozilmoqda...</b>\n\n"
                f"🧪 {len(all_tests)} ta test topildi\n"
                f"4/4 — Saqlanmoqda..."
            )
        except Exception:
            pass

        async with SessionLocal() as session:
            topics_map = {t.code: t.id for t in (await session.execute(select(Topic))).scalars().all()}

            inserted = 0
            duplicates = 0
            invalid_topic = 0
            marked_count = 0   # javobi hujjatda belgilangan
            solved_count = 0   # javobni AI o'zi yechgan (tekshirish tavsiya)

            by_topic_count = {}

            for t_data in all_tests:
                topic_code = t_data.get("topic_code")
                if topic_code not in topics_map:
                    invalid_topic += 1
                    continue

                # Dublikat tekshirish
                existing = (await session.execute(
                    select(Test).where(
                        Test.question_text == t_data["question"],
                        Test.topic_id == topics_map[topic_code],
                    ).limit(1)
                )).scalar_one_or_none()
                if existing:
                    duplicates += 1
                    continue

                # Storage cleanup (PDF artefaktlari)
                from bot.services.latex_render import clean_math_text
                q_text = clean_math_text(t_data["question"])
                expl = clean_math_text(t_data.get("explanation", "Tushuntirish keyinroq qo'shiladi."))
                opts = [{"id": o["id"], "text": clean_math_text(o["text"])} for o in t_data["options"]]

                # Javobni AI yechgan bo'lsa — is_ai_generated=True (admin /tests'da tekshiradi)
                is_solved = t_data.get("answer_source") == "solved"
                if is_solved:
                    solved_count += 1
                else:
                    marked_count += 1

                test = Test(
                    topic_id=topics_map[topic_code],
                    question_text=q_text,
                    options=opts,
                    correct_option_id=t_data["correct"],
                    explanation=expl,
                    difficulty=t_data.get("difficulty", 0.0),
                    source=f"doc_{filename[:30]}",
                    is_published=True,
                    is_ai_generated=is_solved,
                )
                session.add(test)
                inserted += 1
                by_topic_count[topic_code] = by_topic_count.get(topic_code, 0) + 1

                if inserted % 50 == 0:
                    await session.commit()

            await session.commit()

        # 4. Final report
        from bot.services import ai as ai_service
        cost = ai_service.estimate_cost_usd(total_in, total_out)

        by_topic_text = ""
        for code, count in sorted(by_topic_count.items(), key=lambda x: -x[1]):
            by_topic_text += f"  • <code>{code}</code>: <b>{count}</b>\n"

        await progress_msg.edit_text(
            f"✅ <b>FAYL YUKLANDI VA BAZAGA QO'SHILDI!</b>\n\n"
            f"📄 {filename}\n"
            f"📝 Matn: {text_len:,} belgi\n"
            f"📦 Bo'lak/sahifa: {units_count}\n\n"
            f"🧪 <b>Topilgan testlar:</b> {len(all_tests)}\n"
            f"✅ <b>Bazaga qo'shildi:</b> {inserted}\n"
            f"  ├ 📌 Javobi belgilangan: {marked_count}\n"
            f"  └ 🤖 AI yechgan: {solved_count}\n"
            f"⚠️ Dublikat: {duplicates}\n"
            f"❌ Noaniq mavzu: {invalid_topic}\n\n"
            f"📊 <b>Mavzular bo'yicha:</b>\n{by_topic_text}\n"
            + (f"⚠️ <b>{solved_count} ta javobni AI o'zi yechgan</b> — <code>/tests</code> orqali "
               f"ko'rib chiqing (xato bo'lsa o'chiring).\n\n" if solved_count else "")
            + f"💰 AI xarajati: <b>${cost:.4f}</b>\n"
            f"📁 Source: <code>doc_{filename[:30]}</code>"
        )

    except Exception as e:
        log.exception(f"Smart upload failed: {e}")
        try:
            await progress_msg.edit_text(f"❌ Xato: {e}")
        except Exception:
            pass


@router.message(BulkFlow.awaiting_smart_file, F.text)
async def smart_upload_no_doc(message: Message):
    if message.text == "/cancel":
        return  # cancel_flow handles
    await message.answer(
        "⚠️ Fayl yuborilishi kerak (PDF/PPT/Excel/Word).\n\n"
        "Bekor qilish: /cancel"
    )


# ==================== Mavzu qo'shish (oddiy) ====================

@router.callback_query(F.data == "bulk:topics")
async def list_topics(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    subjects = (await session.execute(select(Subject).order_by(Subject.order))).scalars().all()

    text = "📚 <b>FANLAR VA MAVZULAR</b>\n\n"
    for s in subjects:
        topics = (await session.execute(
            select(Topic).where(Topic.subject_id == s.id).order_by(Topic.order)
        )).scalars().all()
        text += f"\n<b>{s.icon} {s.name_uz_lat}</b> ({s.code})\n"
        for t in topics:
            test_count = (await session.execute(
                select(func.count()).select_from(Test).where(
                    Test.topic_id == t.id, Test.is_published == True
                )
            )).scalar() or 0
            text += f"  {t.icon} <code>{t.code}</code> — {t.name_uz_lat} ({test_count} test)\n"

    text += "\n💡 Yangi mavzu qo'shish — keyingi versiyada (hozir DB orqali)."

    await callback.message.edit_text(text, reply_markup=bulk_menu_kb())
    await callback.answer()
