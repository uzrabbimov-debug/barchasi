import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
for i,t in enumerate(d['testlar'],1):
    print(f"{i}. [{t[t['kalit']]}] | {' / '.join(t[h] for h in 'ABCD' if h!=t['kalit'])}\n   {t['izoh']}")
