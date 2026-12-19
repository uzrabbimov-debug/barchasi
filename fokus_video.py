#!/root/uzzehn/venv/bin/python
# UZZEHN: fokus guruhlarga har kuni 1 ta video dars (darslik tartibida). Botga tegmaydi.
import json, os, sqlite3, sys, urllib.request, urllib.parse, urllib.error, datetime
DB='/root/uzzehn/data/ai_ustoz.db'
STATE='/root/uzzehn/data/fokus_video_state.json'
LOG='/root/uzzehn/data/fokus_video.log'
GROUPS={'history':('fokus_chat_5','Tarix'),'physics':('fokus_chat_4','Fizika'),'geography':('fokus_chat_9','Geografiya')}
DRY='--dry' in sys.argv
TOK=[l.split('=',1)[1].strip().strip('"') for l in open('/root/uzzehn/.env') if l.startswith('BOT_TOKEN=')][0]
SQL=("select l.id,l.title,l.tg_channel_id,l.tg_message_id from lessons l join topics t on t.id=l.topic_id "
     "join subjects s on s.id=t.subject_id where s.code=? and l.is_published=1 and l.tg_message_id is not null "
     "and l.kind='main' order by t.section_no, t.[order], l.[order], l.id")
def api(m, **p):
    d=urllib.parse.urlencode(p).encode()
    try:
        with urllib.request.urlopen(f'https://api.telegram.org/bot{TOK}/{m}', d, timeout=30) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return json.loads(e.read() or b'{}')
def log(s):
    line=f'{datetime.datetime.now():%Y-%m-%d %H:%M} {s}'
    print(line)
    if not DRY: open(LOG,'a').write(line+'\n')
c=sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
st=json.load(open(STATE)) if os.path.exists(STATE) else {}
for code,(key,name) in GROUPS.items():
    row=c.execute('select value from app_settings where key=?',(key,)).fetchone()
    les=c.execute(SQL,(code,)).fetchall()
    if not row: log(f'{name}: guruh sozlanmagan, o‘tkazildi'); continue
    chat=row[0]
    if not les: log(f'{name}: botda video yo‘q, o‘tkazildi'); continue
    i=st.get(code,0)%len(les); lid,title,ch,mid=les[i]
    cap=f"📚 Bugungi video dars · {name} ({i+1}/{len(les)})\n\n{title}\n\nVideoni ko‘rib bo‘lgach, shu mavzu testlarini @uzzehn_bot da ishlang ✅"
    if DRY:
        g=api('getChat',chat_id=chat); m=api('getChatMember',chat_id=chat,user_id=TOK.split(':')[0])
        log(f"{name}: guruh={g.get('result',{}).get('title') or g.get('description')} | bot={m.get('result',{}).get('status') or m.get('description')} | video {i+1}/{len(les)}: {title}")
        continue
    r=api('copyMessage',chat_id=chat,from_chat_id=ch,message_id=mid,caption=cap)
    if r.get('ok'): st[code]=i+1; log(f'{name}: yuborildi {i+1}/{len(les)} «{title}»')
    else: log(f"{name}: XATO {r.get('description')}")
if not DRY: json.dump(st,open(STATE,'w'))
