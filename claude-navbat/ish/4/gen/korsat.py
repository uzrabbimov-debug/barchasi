# Asl bo‘lim savollarini ixcham ko‘rsatish: python3 korsat.py 1 [dan gacha]
import sys, json
sys.path.insert(0, '.')
from k import Bolim, hisob
B = Bolim(int(sys.argv[1])); a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 30)
for n, t in enumerate(B.A['testlar'], 1):
    if not a <= n <= b: continue
    v = t.get('tekshiruv'); hv = hisob(v) if v else None
    print(f"#{n} [{','.join(t.get('mavzular',[]))}] {t['savol']}")
    print('   ', ' | '.join(f"{h}) {t[h]}" for h in 'ABCD'), f"|| kalit {t['kalit']} | tek {v} = {hv:.5g}" if hv is not None else '')
    print('    IZOH:', t['izoh'])
    if t.get('rasm'): print('    RASM:', json.dumps(t['rasm'], ensure_ascii=False)[:300])
