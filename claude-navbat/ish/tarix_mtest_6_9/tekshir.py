# -*- coding: utf-8 -*-
"""Mavzu JSON fayllarini tekshirish: tuzilma, sonlar, takrorlar, darslikda yo'q nomlar (imlo).
python3 tekshir.py <kitob_id>   ->  natija/tekshiruv_<kitob_id>.txt ; xato bo'lsa exit 1
"""
import json, glob, os, re, sys, unicodedata
KITOB = {
 'oz8': 'manba/ozbekiston-tarixi-8-sinf-uz.pdf.txt',
 'oz7': 'manba/ozbekiston-tarixi-7-sinf-uz.pdf.txt',
 'qd6': 'manba/qadimgi-dunyo-tarixi-6-sinf-uz.pdf.txt',
 'jt9': 'manba/jahon-tarixi-9-sinf-uz.pdf.txt',
 'jt8': 'manba/jahon-tarixi-8-sinf-uz.pdf.txt',
 'jt7': 'manba/jahon-tarixi-7-sinf-uz.pdf.txt',
 'oz9': 'manba/ozbekiston-tarixi-9-sinf-uz.pdf.txt',
 '_sinov': '../tarix_audit_1206/manba/ozbekiston-tarixi-10-sinf-uz.txt',
}
AP = str.maketrans({"'": '‘', '`': '‘', 'ʻ': '‘', 'ʼ': '’', '‘': '‘', '’': '’'})


def norm(s):
    s = unicodedata.normalize('NFC', s).translate(AP)
    s = s.replace('o‘', 'o‘').replace('g‘', 'g‘')
    return re.sub(r'\s+', ' ', s)


def main(k):
    book = norm(open(KITOB[k], encoding='utf-8').read())
    bookl = book.lower()
    bookflat = re.sub(r'[-\s]+', '', bookl)  # bo'g'in ko'chirishga chidamli
    errs, warn, total = [], [], 0
    seen = set()
    fs = sorted(glob.glob(f'data/{k}/*.json'))
    for f in fs:
        try:
            T = json.load(open(f, encoding='utf-8'))
        except Exception as ex:
            errs.append(f'{f}: JSON o‘qilmadi: {ex}'); continue
        for key in ('sar', 'qisqa', 'bet', 'testlar', 'yozma'):
            if key not in T: errs.append(f'{f}: «{key}» yo‘q')
        tl, yz = T.get('testlar', []), T.get('yozma', [])
        if not 45 <= len(tl) <= 75: errs.append(f'{f}: testlar soni {len(tl)} (45–75 bo‘lishi kerak)')
        if len(yz) != 12: errs.append(f'{f}: yozma {len(yz)} ta (12 bo‘lishi kerak)')
        cx = sum(1 for t in tl if isinstance(t, dict))
        if cx < 6: errs.append(f'{f}: murakkab (m/g/k) testlar {cx} ta (kamida 6)')
        texts = []
        for i, t in enumerate(tl, 1):
            total += 1
            if isinstance(t, list):
                if len(t) != 5: errs.append(f'{f} #{i}: 5 element bo‘lishi kerak'); continue
                if len({norm(x).lower() for x in t[1:]}) != 4: errs.append(f'{f} #{i}: variantlar takrorlangan')
                q = norm(t[0] + "|" + t[1]).lower()
                if q in seen: errs.append(f'{f} #{i}: savol takror: {t[0][:60]}')
                seen.add(q); texts.append(t[1])
            elif isinstance(t, dict):
                tp = t.get('t')
                if tp not in ('m', 'g', 'k'): errs.append(f'{f} #{i}: noma’lum tur'); continue
                if len(t.get('wrong', [])) != 3 or t.get('ok') in t.get('wrong', []) or len(set(t.get('wrong', []))) != 3:
                    errs.append(f'{f} #{i}: ok/wrong noto‘g‘ri')
                if tp == 'm':
                    if len(t.get('items', [])) != 3 or len(t.get('desc', [])) != 6: errs.append(f'{f} #{i}: m — 3 items, 6 desc')
                    for p in t['ok'].split(','):
                        a, b = p.strip().split('-')
                        if not (1 <= int(a) <= 3 and b.strip() in 'abcdef'): errs.append(f'{f} #{i}: ok formati')
                    texts += t.get('items', [])
                if tp == 'g':
                    if len(t.get('groups', [])) != 3 or len(t.get('desc', [])) != 6: errs.append(f'{f} #{i}: g — 3 groups, 6 desc')
                    if not re.fullmatch(r'I-[a-f],[a-f]; II-[a-f],[a-f]; III-[a-f],[a-f]', t['ok']): errs.append(f'{f} #{i}: g ok formati')
                if tp == 'k':
                    if len(t.get('items', [])) != 4: errs.append(f'{f} #{i}: k — 4 items')
                    if sorted(t['ok'].replace(' ', '').split(',')) != ['1', '2', '3', '4']: errs.append(f'{f} #{i}: k ok formati')
        for j, y in enumerate(yz, 1):
            if not (isinstance(y, list) and len(y) == 5): errs.append(f'{f} yozma #{j}: 5 element')
            else: texts += [y[3], y[4]]
        # imlo/moslik: to'g'ri javoblardagi bosh harfli so'zlar darslikda bormi
        for s in texts:
            for w in re.findall(r'\b[A-ZÀ-Ý][\w‘’-]{3,}', norm(str(s))):
                wl = w.lower().strip('-')
                if wl in bookl or re.sub(r'[-\s]+', '', wl) in bookflat: continue
                stem = wl[:max(5, len(wl) - 4)]  # qo'shimchalarga chidamli
                if stem in bookl: continue
                warn.append(f'{os.path.basename(f)}: «{w}» darslikda topilmadi — imloni tekshir')
    out = [f'Kitob {k}: {len(fs)} mavzu, {total} test', f'XATOLAR: {len(errs)}'] + errs + \
          [f'OGOHLANTIRISH (imlo/moslik): {len(set(warn))}'] + sorted(set(warn))
    os.makedirs('natija', exist_ok=True)
    open(f'natija/tekshiruv_{k}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out[:60]))
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main(sys.argv[1])
