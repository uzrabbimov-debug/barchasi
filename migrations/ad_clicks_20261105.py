"""`ad_clicks` jadvalini yaratish (faqat YANGI jadval, mavjudlariga tegilmaydi).

Odatda shart emas: `init_db()` dagi `create_all` webapp/bot qayta
ishga tushganda jadvalni o'zi yaratadi. Bu skript — oldindan, zaxira
bilan, qo'lda qo'yish uchun.

    cd /root/uzzehn
    cp data/ai_ustoz.db /root/backup/ai_ustoz.db.$(date +%Y%m%d_%H%M%S)
    PYTHONPATH=/root/uzzehn venv/bin/python migrations/ad_clicks_20261105.py          # faqat ko'rsatadi
    PYTHONPATH=/root/uzzehn venv/bin/python migrations/ad_clicks_20261105.py --apply  # yaratadi

Orqaga qaytarish: `DROP TABLE ad_clicks;` (jadvalda faqat bosishlar bor).
"""
import sqlite3
import sys

from sqlalchemy.dialects import sqlite as _sqlite
from sqlalchemy.schema import CreateIndex, CreateTable

from bot.models_reklama import AdClick

BAZA = "data/ai_ustoz.db"


def ddl() -> list:
    t = AdClick.__table__
    d = _sqlite.dialect()
    qator = [str(CreateTable(t, if_not_exists=True).compile(dialect=d)).strip()]
    for ix in sorted(t.indexes, key=lambda i: i.name):
        qator.append(str(CreateIndex(ix, if_not_exists=True).compile(dialect=d)).strip())
    return qator


def main() -> None:
    sql = ddl()
    if "--apply" not in sys.argv:
        print(";\n".join(sql) + ";")
        print("\n(ko'rish rejimi — yaratish uchun --apply)")
        return
    c = sqlite3.connect(BAZA, timeout=60)
    try:
        c.execute("PRAGMA busy_timeout=60000")
        with c:
            for s in sql:
                c.execute(s)
        ustun = [r[1] for r in c.execute("PRAGMA table_info(ad_clicks)")]
        print("ad_clicks:", len(ustun), "ustun")
    finally:
        c.close()


if __name__ == "__main__":
    main()
