import sqlite3
d=sqlite3.connect('file:/root/uzzehn/data/ai_ustoz.db?mode=ro',uri=True)
base="""FROM payments p JOIN users u ON u.id=p.user_id WHERE p.status='pending_payment' AND p.receipt_file_id IS NULL AND p.package_code!='prem_55d'
 AND COALESCE(u.premium_until,'')<datetime('now') AND NOT EXISTS (SELECT 1 FROM payments v WHERE v.user_id=p.user_id AND v.id>p.id)"""
print('48h ichida:',d.execute("SELECT count(*),sum(p.amount_uzs) "+base+" AND p.created_at>=datetime('now','-48 hours')").fetchone())
print('19.11 dan 48h gacha:',d.execute("SELECT count(*),sum(p.amount_uzs) "+base+" AND p.created_at>='2026-11-19' AND p.created_at<datetime('now','-48 hours')").fetchone())
