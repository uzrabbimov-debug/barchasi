# -*- coding: utf-8 -*-
"""Arxivdagi 9–11-sinf tarix testlarini ko'rish/eksport qilish (admin uchun).
    venv/bin/python tools/tarix_arxiv_eksport.py --holat
    venv/bin/python tools/tarix_arxiv_eksport.py --eksport backups/tarix_eski_tozalash/arxiv_eksport.json
Tiklash: migrations/tarix_9_11_arxiv.py --tikla [--id ...]"""
import sqlite3,json,sys
c=sqlite3.connect('file:data/ai_ustoz.db?mode=ro',uri=True); c.row_factory=sqlite3.Row
q="""select t.*,p.section,p.name_uz_lat mavzu,a.oldingi_is_published,a.oldingi_review_status,a.arxivlangan_vaqt
 from tests_arxiv a join tests t on t.id=a.test_id join topics p on p.id=t.topic_id where a.tiklangan_vaqt is null"""
if '--holat' in sys.argv:
    for r in c.execute("select p.section,count(*) n from tests_arxiv a join tests t on t.id=a.test_id join topics p on p.id=t.topic_id where a.tiklangan_vaqt is null group by 1"): print(r['section'],r['n'])
elif '--eksport' in sys.argv:
    f=sys.argv[sys.argv.index('--eksport')+1]; rows=[dict(r) for r in c.execute(q)]
    json.dump(rows,open(f,'w'),ensure_ascii=False); print(len(rows),'ta test ->',f)
