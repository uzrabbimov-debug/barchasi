# -*- coding: utf-8 -*-
"""9–11-sinf tarix testlarini ARXIVLASH (jismonan o'chirmasdan) — 01.12.2026, egasi talabi.

    venv/bin/python migrations/tarix_9_11_arxiv.py --baza data/ai_ustoz.db --quruq
    venv/bin/python migrations/tarix_9_11_arxiv.py --baza data/ai_ustoz.db --yoz
    venv/bin/python migrations/tarix_9_11_arxiv.py --baza data/ai_ustoz.db --tikla [--id 1,2,3]

Nima qiladi: `tests_arxiv` jadvaliga har testning oldingi holati (is_published, review_status) yoziladi,
`tests` da esa is_published=0, review_status='arxiv_eski_darslik' qo'yiladi. Matn, variantlar, kalit, izoh,
rasm — o'z joyida qoladi. Trigger arxivdagi testni review_status o'zgartirilmasdan qayta nashr qilishni to'xtatadi.
Takroriy ishga tushirish xavfsiz: allaqachon arxivlangan test qayta yozilmaydi. --tikla oldingi holatni qaytaradi.
"""
import argparse, json, sqlite3, sys
from datetime import datetime
ARXIV = 'arxiv_eski_darslik'
TANLOV = """select t.id from tests t join topics p on p.id=t.topic_id
 where p.subject_id=5 and (p.section like '6-sinf.%' or p.section like '7-sinf.%' or p.section like '8-sinf.%' or p.section like '1. %' or p.section like '2. %' or p.section like '3. %')"""
def metrika(c):
    q=lambda s: c.execute(s).fetchone()[0]
    return {
      'foydalanuvchilar': q('select count(*) from users'),
      'obunalar': q('select count(*) from user_subject_subscriptions'),
      'sotuvlar_soni': q('select count(*) from sales'),
      'sotuvlar_summa': q('select coalesce(sum(amount),0) from sales') if 'amount' in [r[1] for r in c.execute('pragma table_info(sales)')] else None,
      'boshqa_fan_testlari': q('select count(*) from tests t join topics p on p.id=t.topic_id where p.subject_id!=5'),
      'boshqa_fan_nashrda': q('select count(*) from tests t join topics p on p.id=t.topic_id where p.subject_id!=5 and t.is_published=1'),
      'tarix_6_8_va_MS_testlari': q("select count(*) from tests t join topics p on p.id=t.topic_id where p.subject_id=5 and t.id not in ("+TANLOV+")"),
      'tarix_9_11_jami': q('select count(*) from ('+TANLOV+')'),
      'tarix_9_11_nashrda': q('select count(*) from tests where is_published=1 and id in ('+TANLOV+')'),
      'tarix_9_11_arxivda': q(f"select count(*) from tests where review_status='{ARXIV}' and id in ("+TANLOV+")"),
      'jami_testlar': q('select count(*) from tests'),
      'test_attempts': q('select count(*) from test_attempts'),
      'user_topic_progress': q('select count(*) from user_topic_progress'),
      'mock_tests': q('select count(*) from mock_tests'),
    }
def main():
    a=argparse.ArgumentParser(); a.add_argument('--baza',required=True); g=a.add_mutually_exclusive_group(required=True)
    g.add_argument('--quruq',action='store_true'); g.add_argument('--yoz',action='store_true'); g.add_argument('--tikla',action='store_true')
    a.add_argument('--id',default=''); a.add_argument('--hisobot',default='')
    o=a.parse_args(); c=sqlite3.connect(o.baza, timeout=60); c.isolation_level=None
    oldin=metrika(c)
    c.execute('begin immediate')
    try:
        c.execute("""create table if not exists tests_arxiv(test_id integer primary key, oldingi_is_published integer,
            oldingi_review_status text, sabab text, partiya text, arxivlangan_vaqt text, tiklangan_vaqt text)""")
        if o.tikla:
            ids=[int(x) for x in o.id.split(',') if x.strip()] or [r[0] for r in c.execute('select test_id from tests_arxiv where tiklangan_vaqt is null')]
            n=0
            for tid in ids:
                r=c.execute('select oldingi_is_published,oldingi_review_status from tests_arxiv where test_id=? and tiklangan_vaqt is null',(tid,)).fetchone()
                if not r: continue
                c.execute('update tests set review_status=?, is_published=? where id=?',(r[1],r[0],tid))
                c.execute('update tests_arxiv set tiklangan_vaqt=? where test_id=?',(datetime.now().isoformat(timespec='seconds'),tid)); n+=1
            print('tiklandi',n)
        else:
            ids=[r[0] for r in c.execute(TANLOV+f" and coalesce(t.review_status,'')!='{ARXIV}'")]
            print('arxivlanadigan (yangi)',len(ids))
            vaqt=datetime.now().isoformat(timespec='seconds')
            c.executemany("""insert or replace into tests_arxiv(test_id,oldingi_is_published,oldingi_review_status,sabab,partiya,arxivlangan_vaqt,tiklangan_vaqt)
                select id,is_published,review_status,'6–8-sinf va MS tarix: eski darslik testlari, yangi darslik testlari kutilmoqda','tarix_6_8_ms_20261201',?,null from tests where id=?""",[(vaqt,i) for i in ids])
            c.executemany(f"update tests set is_published=0, review_status='{ARXIV}' where id=?",[(i,) for i in ids])
            c.execute(f"""create trigger if not exists tests_arxiv_qulf before update of is_published on tests
                when old.review_status='{ARXIV}' and new.review_status='{ARXIV}' and new.is_published=1
                begin select raise(abort,'arxivdagi test qayta nashr qilinmaydi — avval tiklash skriptini ishlating'); end""")
        keyin=metrika(c)
        if o.quruq:
            c.execute('rollback'); print('QURUQ: rollback qilindi')
        else:
            c.execute('commit')
    except Exception:
        c.execute('rollback'); raise
    rep={'rejim':'quruq' if o.quruq else ('tikla' if o.tikla else 'yoz'),'oldin':oldin,'keyin':keyin,
         'farq':{k:(keyin[k]-oldin[k]) if isinstance(oldin[k],(int,float)) and keyin[k] is not None else None for k in oldin}}
    print(json.dumps(rep,ensure_ascii=False,indent=1))
    if o.hisobot: json.dump(rep,open(o.hisobot,'w'),ensure_ascii=False,indent=1)
if __name__=='__main__': main()
