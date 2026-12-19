"""Reklama va havola manbasini kuzatish (19.12.2026).

Har qanday `t.me/uzzehn_bot?start=...` havolasi oxiriga «-<belgi>» qo'shiladi:
    ?start=premium-igtarix1     → premium oynasi + belgi «igtarix1»
    ?start=bp-kanal_fizika      → Bot Premium + belgi «kanal_fizika»
    ?start=m-banner_umumiy      → oddiy /start + belgi «banner_umumiy»

`ManbaMiddleware` /start ni handlerlardan OLDIN ko'radi: belgini
`start_manbalar` jadvaliga yozadi va matndan olib tashlaydi, shuning uchun
mavjud deep-link handlerlar (premium, qo'llanma, mock, ref_ ...) avvalgidek
ishlaydi. Belgisiz /start ham yoziladi (asosiy havola bo'yicha hisob uchun).

Bu yerdagi har qanday xato /start oqimini BUZMAYDI.
"""
from __future__ import annotations

import html
import logging
import re
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Tuple

log = logging.getLogger(__name__)

DB = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"
BOT = "uzzehn_bot"
BELGI_RE = re.compile(r"^[a-z0-9_]{1,40}$")
ASOSIY_RE = re.compile(r"^[A-Za-z0-9_]{0,40}$")
YANGI_SONIYA = 180


def ajrat(arg: str) -> Tuple[str, Optional[str]]:
    """«premium-igtarix1» → ("premium", "igtarix1"); belgisiz → (arg, None)."""
    arg = (arg or "").strip()
    if "-" in arg:
        asosiy, _, belgi = arg.rpartition("-")
        belgi = belgi.lower()
        if BELGI_RE.match(belgi) and ASOSIY_RE.match(asosiy):
            return ("" if asosiy in ("", "m") else asosiy), belgi
    return arg, None


def havola(asosiy: str, belgi: str) -> Optional[str]:
    asosiy = (asosiy or "m").strip()
    belgi = (belgi or "").strip().lower()
    if not BELGI_RE.match(belgi) or not ASOSIY_RE.match(asosiy) or "-" in asosiy:
        return None
    p = f"{asosiy or 'm'}-{belgi}"
    return f"https://t.me/{BOT}?start={p}" if len(p) <= 64 else None


def _ulan() -> sqlite3.Connection:
    c = sqlite3.connect(str(DB), timeout=4)
    c.execute("""CREATE TABLE IF NOT EXISTS start_manbalar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tg_user_id INTEGER NOT NULL,
        user_id INTEGER,
        belgi TEXT,
        asosiy TEXT,
        yangi INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL)""")
    c.execute("CREATE INDEX IF NOT EXISTS ix_start_manbalar_vaqt ON start_manbalar(created_at)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_start_manbalar_tg ON start_manbalar(tg_user_id)")
    return c


def yoz(tg_user_id: int, user_id: Optional[int], belgi: Optional[str], asosiy: str, yangi: bool) -> None:
    c = _ulan()
    try:
        c.execute("INSERT INTO start_manbalar(tg_user_id,user_id,belgi,asosiy,yangi,created_at) VALUES (?,?,?,?,?,?)",
                  (tg_user_id, user_id, belgi, (asosiy or "")[:64], 1 if yangi else 0,
                   datetime.utcnow().isoformat(sep=" ")))
        c.commit()
    finally:
        c.close()


def yangimi(user) -> bool:
    t = getattr(user, "created_at", None)
    return bool(t and datetime.utcnow() - t < timedelta(seconds=YANGI_SONIYA))


_SQL = """
WITH b AS (
  SELECT tg_user_id, user_id,
         CASE WHEN COALESCE(belgi,'') <> '' THEN belgi
              WHEN COALESCE(asosiy,'') <> '' THEN '#' || asosiy
              ELSE '·belgisiz' END AS manba,
         MIN(created_at) AS t, MAX(yangi) AS yangi
  FROM start_manbalar WHERE created_at >= ? GROUP BY tg_user_id
)
SELECT b.manba,
       COUNT(*)                                                     AS kel,
       SUM(b.yangi)                                                 AS yangi,
       SUM(CASE WHEN b.yangi = 1 AND u.fan_tanlandi > 0 THEN 1 ELSE 0 END) AS fan,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM test_attempts ta WHERE ta.user_id = b.user_id
                             AND ta.attempted_at >= b.t) THEN 1 ELSE 0 END) AS test,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM payments p WHERE p.user_id = b.user_id
                             AND p.created_at >= b.t) THEN 1 ELSE 0 END) AS bosdi,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM payments p WHERE p.user_id = b.user_id AND p.status = 'verified'
                             AND p.created_at >= b.t) THEN 1 ELSE 0 END) AS tolov,
       COALESCE(SUM((SELECT SUM(p.amount_uzs) FROM payments p WHERE p.user_id = b.user_id
                      AND p.status = 'verified' AND p.created_at >= b.t)), 0) AS summa
FROM b LEFT JOIN users u ON u.id = b.user_id
GROUP BY b.manba ORDER BY summa DESC, yangi DESC, kel DESC
"""


def _pul(s: int) -> str:
    if not s:
        return "–"
    return f"{s / 1_000_000:.1f}m" if s >= 1_000_000 else f"{round(s / 1000)}k"


def hisobot(kun: int = 7, faqat_belgili: bool = False) -> str:
    kun = max(1, min(int(kun or 7), 90))
    dan = (datetime.utcnow() - timedelta(days=kun)).isoformat(sep=" ")
    c = _ulan()
    try:
        qatorlar = c.execute(_SQL, (dan,)).fetchall()
        boshi = c.execute("SELECT MIN(created_at) FROM start_manbalar").fetchone()[0]
    finally:
        c.close()
    belgili = [q for q in qatorlar if not q[0].startswith(("#", "·"))]
    havolali = [q for q in qatorlar if q[0].startswith("#")]
    bosh = [q for q in qatorlar if q[0].startswith("·")]
    jami = [sum(q[i] or 0 for q in qatorlar) for i in range(1, 8)]

    def jadval(rows, limit=12):
        out = [f"{'Manba':<14}{'Kel':>4}{'Yan':>4}{'Tst':>4}{'Tol':>4}{'Summa':>7}"]
        for m, kel, yan, fan, test, bosdi, tol, summa in rows[:limit]:
            nom = m if len(m) <= 14 else m[:13] + "…"
            out.append(f"{nom:<14}{kel:>4}{yan or 0:>4}{test or 0:>4}{tol or 0:>4}{_pul(summa):>7}")
        if len(rows) > limit:
            out.append(f"… yana {len(rows) - limit} ta")
        return "<pre>" + html.escape("\n".join(out)) + "</pre>"

    m = [f"📊 <b>Manbalar hisoboti · oxirgi {kun} kun</b>\n"]
    m.append(f"Kelgan: <b>{jami[0]}</b> · yangi: <b>{jami[1]}</b> · fan tanlagan: <b>{jami[2]}</b> · "
             f"test ishlagan: <b>{jami[3]}</b>\nTo‘lovga bosgan: <b>{jami[4]}</b> · to‘lagan: <b>{jami[5]}</b> · "
             f"summa: <b>{jami[6]:,} so‘m</b>".replace(",", " "))
    m.append("\n🏷 <b>Belgili havolalar</b> (banner, post, reklama)")
    m.append(jadval(belgili) if belgili else "<i>Hali belgili havoladan kelgan yo‘q.</i>")
    if not faqat_belgili and havolali:
        m.append("🔗 <b>Belgisiz maxsus havolalar</b>")
        m.append(jadval(havolali, 8))
    if not faqat_belgili and bosh:
        q = bosh[0]
        m.append(f"▫️ Oddiy /start (belgisiz): {q[1]} kishi, shundan yangi {q[2] or 0}, to‘lagan {q[6] or 0}.")
    m.append("\n<i>Kel — /start bosganlar · Yan — yangi foydalanuvchi · Tst — test ishlagan · "
             "Tol — to‘lovi tasdiqlangan. Har odam davr ichidagi birinchi manbasiga yoziladi.</i>")
    if boshi and boshi > dan:
        m.append(f"<i>Kuzatuv {boshi[:10]} dan boshlangan.</i>")
    try:
        from bot.services.sotuv import manba_moliya
        m.append(manba_moliya.matn_bloki(kun))
    except Exception:
        log.exception("manba: reklama bloki")
    return "\n".join(m)
