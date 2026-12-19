"""Jadval hisobotlari: chatda tekislangan jadval + haqiqiy Excel fayl.

Telegram HTML jadvalni qo'llab-quvvatlamaydi, shuning uchun:
  • chatda  — <pre> ichida moslashgan kenglikdagi ustunlar (Excel ko'rinishi)
  • faylda  — .xlsx (rangli, muzlatilgan sarlavha, filtr) — haqiqiy Excel
"""
import io
from datetime import datetime

from sqlalchemy import select, func

from bot.database import Topic, Subtopic, Lesson, Test


async def _rows(session):
    """Har mavzu bo'yicha: bo'lim, mavzu, qism mavzu soni, video, test."""
    topics = (await session.execute(
        select(Topic).where(Topic.section_no > 0).order_by(Topic.order)
    )).scalars().all()

    vid = {}
    for tid, kind, cnt in (await session.execute(
        select(Lesson.topic_id, Lesson.kind, func.count()).group_by(Lesson.topic_id, Lesson.kind)
    )).all():
        m, mi = vid.get(tid, (0, 0))
        vid[tid] = (m + cnt, mi) if kind != "micro" else (m, mi + cnt)

    tst = dict((await session.execute(
        select(Test.topic_id, func.count()).group_by(Test.topic_id)
    )).all())

    subs = dict((await session.execute(
        select(Subtopic.topic_id, func.count()).group_by(Subtopic.topic_id)
    )).all())

    out = []
    for t in topics:
        m, mi = vid.get(t.id, (0, 0))
        out.append({
            "section_no": t.section_no,
            "section": t.section or "—",
            "topic": t.name_uz_lat,
            "subs": subs.get(t.id, 0),
            "main": m,
            "micro": mi,
            "tests": tst.get(t.id, 0),
            "status": "Bor" if m else ("Qisqa" if mi else "Yo'q"),
        })
    return out


# ─────────────────────── CHATDA JADVAL (<pre>) ───────────────────────

def _cut(s: str, n: int) -> str:
    s = s or ""
    return s if len(s) <= n else s[: n - 1] + "…"


async def table_text(session, section_no: int | None = None) -> str:
    """Excel uslubidagi tekislangan jadval — <pre> ichida."""
    rows = await _rows(session)
    if section_no:
        rows = [r for r in rows if r["section_no"] == section_no]
    if not rows:
        return "Ma'lumot yo'q."

    W_T, W_S = 26, 6
    head = f"{'MAVZU':<{W_T}} {'QISM':>4} {'VID':>4} {'TEST':>5}"
    sep = "─" * len(head)
    lines = [head, sep]

    cur = None
    for r in rows:
        if r["section_no"] != cur:
            cur = r["section_no"]
            lines.append(f"▍{r['section_no']}. {_cut(r['section'], 30)}")
        mark = "🟩" if r["main"] else ("🟨" if r["micro"] else "⬜")
        lines.append(
            f"{_cut(r['topic'], W_T):<{W_T}} {r['subs']:>4} {mark:>3} {r['tests']:>5}"
        )

    tot_v = sum(1 for r in rows if r["main"])
    tot_t = sum(r["tests"] for r in rows)
    tot_s = sum(r["subs"] for r in rows)
    lines += [sep,
              f"{'JAMI: ' + str(len(rows)) + ' mavzu':<{W_T}} {tot_s:>4} {tot_v:>3} {tot_t:>5}"]

    body = "\n".join(lines)
    title = "📊 <b>MAVZULAR JADVALI</b>\n" if not section_no else \
            f"📊 <b>{_cut(rows[0]['section'], 40)}</b>\n"
    return title + f"<pre>{body}</pre>\n🟩 video · 🟨 qisqa · ⬜ yo'q"


# ─────────────────────── EXCEL FAYL (.xlsx) ───────────────────────

async def excel_file(session) -> tuple[bytes, str]:
    """Haqiqiy Excel: rangli holat, muzlatilgan sarlavha, avtofiltr."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    rows = await _rows(session)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Mavzular"

    headers = ["№", "Bo'lim", "Mavzu", "Qism mavzu", "Asosiy video",
               "Qisqa video", "Testlar", "Holat"]
    ws.append(headers)

    hf = Font(bold=True, color="FFFFFF", size=11)
    hfill = PatternFill("solid", fgColor="1F3864")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = hf; cell.fill = hfill; cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center")

    colors = {"Bor": "C6EFCE", "Qisqa": "FFEB9C", "Yo'q": "FFC7CE"}
    fonts = {"Bor": "006100", "Qisqa": "9C6500", "Yo'q": "9C0006"}

    for i, r in enumerate(rows, start=2):
        ws.append([r["section_no"], r["section"], r["topic"], r["subs"],
                   r["main"], r["micro"], r["tests"], r["status"]])
        for c in range(1, len(headers) + 1):
            ws.cell(row=i, column=c).border = border
        st = ws.cell(row=i, column=8)
        st.fill = PatternFill("solid", fgColor=colors[r["status"]])
        st.font = Font(bold=True, color=fonts[r["status"]])
        st.alignment = Alignment(horizontal="center")
        for c in (1, 4, 5, 6, 7):
            ws.cell(row=i, column=c).alignment = Alignment(horizontal="center")

    widths = [5, 34, 46, 12, 13, 13, 9, 10]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows)+1}"

    # Xulosa varag'i
    ws2 = wb.create_sheet("Xulosa")
    tot = len(rows)
    with_v = sum(1 for r in rows if r["main"])
    with_t = sum(1 for r in rows if r["tests"])
    ws2.append(["Ko'rsatkich", "Qiymat"])
    ws2.append(["Jami mavzu", tot])
    ws2.append(["Qism mavzu", sum(r["subs"] for r in rows)])
    ws2.append(["Videosi bor", with_v])
    ws2.append(["Videosi yo'q", tot - with_v])
    ws2.append(["Testi bor", with_t])
    ws2.append(["Jami savol", sum(r["tests"] for r in rows)])
    ws2.append(["Video qoplami, %", round(with_v * 100 / tot, 1) if tot else 0])
    ws2.append(["Test qoplami, %", round(with_t * 100 / tot, 1) if tot else 0])
    for c in (1, 2):
        ws2.cell(row=1, column=c).font = hf
        ws2.cell(row=1, column=c).fill = hfill
    ws2.column_dimensions["A"].width = 22
    ws2.column_dimensions["B"].width = 14

    buf = io.BytesIO()
    wb.save(buf)
    name = f"mavzular_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    return buf.getvalue(), name
