import json
d=json.load(open('/opt/claude-navbat/ish/onatili_ms/ochiq/savollar.json'))
for it in d:
    if it['n'] in (1,7,13,18,23,28,33,36,41) and it['manba'] in ('r2','r5','r8'):
        print('##',it['manba'],it['n'],len(it['matn']),'|',it['matn'][:260].replace('\n',' / '))
