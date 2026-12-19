from pathlib import Path
import re
s=['# Bob nazorat testlari uchun javoblar','', '14 ta asl fayldagi 285 ta raqamlangan savol tekshirildi. Bir fayl ichida takrorlangan nusxa bir marta hisoblandi. Dinamikada 25 ta, boshqa har bir bobda 20 tadan savol bor. Hisoblarda odatda g = 10 m/s² olindi. Rangli belgi bilan hisob farq qilsa, hisobga mos javob keltirildi. «?» belgisi mos variant yo‘qligini bildiradi.','']
files={p.name[:3]:p.name for p in Path('bob_testlar').glob('*.docx')}
for line in Path('ish/bobdata').read_text().splitlines():
 n,t=line.split(' ',1)
 if '.' in n:
  a=t.split();assert len(a)==(25 if n=='1.2' else 20)
  s+=['','## '+files.pop(n),'',chr(96)+' '.join(f'{i}-{v}' for i,v in enumerate(a,1))+chr(96),'','**Tekshiruv izohlari**','']
 else:s.append('- **№'+n+'** — '+t)
assert not files
out=Path('natija/KALIT_bob_testlar.md')
if not out.exists():out.write_text('\n'.join(s)+'\n')
