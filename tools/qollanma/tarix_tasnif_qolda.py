# 109 farqli savolni qism mavzuga qo'lda biriktirish. Kalit — /tmp/list109.py
# chiqargan tartib raqami; qiymat — darslik daraxtidagi qism mavzu id si.
# Bo'sh (None) qoldirilganlar: savol matnida MA'LUMOT umuman yo'q
# («Quyida berilgan atamalar va ularning izohi to'g'ri moslashtirilgan
# javobni toping» — jadval PDF da rasm bo'lib qolgan), ularni biror
# mavzuga qo'yish tasodifiy bo'lardi.
TAYIN = {
 1:1369, 2:1340, 3:1076, 4:1073, 5:None, 6:1414, 7:1117, 8:1390, 9:1329,
 10:None, 11:None, 12:954, 13:1241, 14:1301, 15:None, 16:992, 17:1234,
 18:817, 19:1410, 20:852, 21:1301, 22:945, 23:1258, 24:None, 25:None,
 26:907, 27:None, 28:None, 29:1266, 30:1311, 31:1258, 32:1316, 33:1019,
 34:1160, 35:1432, 36:None, 37:None, 38:848, 39:1251, 40:1330, 41:1340,
 42:1341, 43:1339, 44:1341, 45:1366, 46:None, 47:1341, 48:1305, 49:1301,
 50:None, 51:1251, 52:871, 53:1293, 54:1258, 55:1127, 56:1282, 57:1203,
 58:880, 59:1339, 60:1339, 61:1339, 62:1404, 63:1282, 64:1225, 65:1225,
 66:828, 67:829, 68:1301, 69:1323, 70:1440, 71:1440, 72:1440, 73:1148,
 74:1440, 75:1392, 76:1119, 77:945, 78:1410, 79:943, 80:943, 81:None,
 82:1305, 83:1383, 84:1279, 85:831, 86:936, 87:1120, 88:1290, 89:1293,
 90:1275, 91:1445, 92:1080, 93:1453, 94:1311, 95:1241, 96:1318, 97:1399,
 98:936, 99:1279, 100:1098, 101:1360, 102:1384, 103:1277, 104:1279,
 105:None, 106:None, 107:1076, 108:1454, 109:1329,
}

import json, glob, sys, re, sqlite3
sys.path.insert(0, 'tools/qbank')
import tarix_partiya_yoz as PY
sav = PY.yukla(sorted(glob.glob('data/qbank_partiya/p*.json')))
tas = json.loads(open('data/qbank_partiya/tasnif.json', encoding='utf-8').read())
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'\s+', ' ', (s or '').lower()))[:90]
kor = {}
for x in sav:
    if not x.get('answer_key') or len(x.get('variantlar') or {}) < 2: continue
    if f"{x['source_pdf']}|{x['source_number']}" in tas: continue
    kor.setdefault(norm(x.get('matn')), []).append(x)

db = sqlite3.connect('data/ai_ustoz.db')
bor = {r[0] for r in db.execute("select id from subtopics")}
qosh = 0; yoq = []
for i, (k, v) in enumerate(sorted(kor.items()), 1):
    sid = TAYIN.get(i)
    if not sid: continue
    if sid not in bor: yoq.append((i, sid)); continue
    for x in v:
        tas[f"{x['source_pdf']}|{x['source_number']}"] = sid
        qosh += 1
open('data/qbank_partiya/tasnif.json', 'w', encoding='utf-8').write(
    json.dumps(tas, ensure_ascii=False, indent=1))
print('tasnifga qo\'shildi:', qosh, '| jami tasnif:', len(tas))
print('bo\'sh qoldirilgan (ma\'lumotsiz stem):', sum(1 for v in TAYIN.values() if not v))
if yoq: print('BAZADA YO\'Q id:', yoq)
