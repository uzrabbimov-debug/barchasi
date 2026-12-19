/* AnswerRenderer — javob berish qismi.
 *
 * Uch ko'rinish bor va ular ARALASHMAYDI (5-band):
 *   • SingleChoice   — bitta variant, dumaloq belgi;
 *   • MultipleChoice — bir nechta variant, kvadrat belgi;
 *   • Ochiq javob    — maydon + fanga mos klaviatura.
 *
 * QAT'IY QOIDA (25-band): bu yerda «to'g'ri»/«noto'g'ri» YO'Q.
 * Mock tugamaguncha kalit ko'rsatilmaydi, shuning uchun renderer
 * javobning to'g'riligini umuman bilmaydi — unga faqat tanlangan
 * qiymat beriladi.
 *
 * Javob tanlanganda AVTOMATIK KEYINGI SAVOLGA O'TILMAYDI (4-band):
 * o'quvchi fikrini o'zgartirishi mumkin va ekran uning tagidan
 * sirg'alib ketmasligi kerak.
 */
import { qur, tebrat } from './api.js';
import { Klaviatura, kerakmi, korinish, matnliMi } from './klaviatura.js';

export class JavobMaydoni {
    /**
     * @param idish        javob chiziladigan element
     * @param klavIdish    klaviatura chiziladigan element
     * @param saqla        (slot, part, qiymat) => void  — autosave
     */
    constructor(idish, klavIdish, saqla) {
        this.idish = idish;
        this.klavIdish = klavIdish;
        this.saqla = saqla;
        this.maydon = null;
        this.klaviatura = null;
        this.debounce = null;
    }

    chiz(qator, javoblar) {
        this.idish.innerHTML = '';
        this.klavIdish.hidden = true;
        clearTimeout(this.debounce);
        // Har savolda qaytadan: eski savolning maydoni qolib ketsa,
        // klaviatura BOSHQA savolning javobiga yozardi.
        this.maydon = null;
        this.klaviatura = null;

        const kop = qator.answer_type === 'multiple_choice';
        // `option_items` — matn bilan; eski serverdan faqat harflar
        // (`options`) kelishi ham mumkin.
        const variantlar = (qator.option_items && qator.option_items.length)
            ? qator.option_items
            : (qator.options || []).map((h) => ({ id: h, text: '' }));
        if (variantlar.length) {
            this._variantlar(qator, javoblar, kop, variantlar);
            return;
        }
        this._ochiq(qator, javoblar);
    }

    /* ---------------- Variantli savol ---------------- */

    _variantlar(qator, javoblar, kop, variantlar) {
        const joriy = (javoblar[`${qator.slot}:`] || {}).value || '';
        const tanlangan = new Set(joriy.toUpperCase().split('').filter((h) => /[A-Z]/.test(h)));

        const royxat = qur('div', 'variantlar');
        for (const v of variantlar) {
            // Butun karta bosiladi (24-band): kichkina radio tugmani
            // telefonda aniq bosish qiyin.
            const karta = qur('button', 'variant' + (tanlangan.has(v.id) ? ' tanlangan' : ''));
            karta.type = 'button';
            karta.dataset.id = v.id;

            const belgi = qur('span', 'variant-belgi' + (kop ? ' kvadrat' : ''), v.id);
            karta.appendChild(belgi);
            if (v.text) {
                karta.appendChild(qur('span', 'variant-matn', v.text));
            }

            karta.addEventListener('click', () => {
                tebrat();
                if (kop) {
                    if (tanlangan.has(v.id)) tanlangan.delete(v.id);
                    else tanlangan.add(v.id);
                } else {
                    // Bosilgan variant allaqachon tanlangan bo'lsa — bekor
                    // qilinadi: o'quvchi javobini olib tashlay olsin
                    // («javobsiz» «noto'g'ri» emas).
                    const edi = tanlangan.has(v.id);
                    tanlangan.clear();
                    if (!edi) tanlangan.add(v.id);
                }
                for (const k of royxat.children) {
                    k.classList.toggle('tanlangan', tanlangan.has(k.dataset.id));
                }
                this.saqla(qator.slot, '', [...tanlangan].sort().join(''));
            });
            royxat.appendChild(karta);
        }
        this.idish.appendChild(royxat);
    }

    /* ---------------- Ochiq javob ---------------- */

    _ochiq(qator, javoblar) {
        const uzun = qator.answer_type === 'long_text';
        // Ochiq savolda bir necha band bo'lishi mumkin (a/b).
        for (const band of (qator.parts || [{ part: '', ball: 0 }])) {
            const kalit = `${qator.slot}:${band.part || ''}`;
            const quti = qur('div', 'javob-quti');
            if (band.part) {
                quti.appendChild(qur('span', 'javob-band', band.part + ')'));
            }

            const maydon = document.createElement(uzun ? 'textarea' : 'input');
            maydon.className = 'javob-maydon';
            maydon.value = (javoblar[kalit] || {}).value || '';
            maydon.placeholder = 'Javobingiz';
            maydon.autocomplete = 'off';
            maydon.dataset.band = band.part || '';
            if (!uzun) maydon.type = 'text';

            // Sonli javobda telefonning raqamli klaviaturasi ochiladi;
            // maxsus panel esa ustiga qo'shiladi.
            if (['integer', 'decimal', 'year'].includes(qator.answer_type)) {
                maydon.inputMode = 'numeric';
            } else if (kerakmi(qator.keyboard) && !matnliMi(qator.keyboard)) {
                // Formulali klaviaturada tizim klaviaturasi ochilmasin:
                // u ekranning yarmini yopadi va ikki klaviatura bir vaqtda
                // chiqib qoladi.
                maydon.readOnly = true;
                maydon.classList.add('faqat-panel');
            }

            const korsatgich = qur('div', 'javob-korinish', korinish(maydon.value));

            const ozgardi = (qiymat) => {
                korsatgich.textContent = korinish(qiymat);
                clearTimeout(this.debounce);
                // Yozayotganda har harfni serverga yubormaymiz (21-band):
                // 400 ms jimlikdan keyin bitta so'rov ketadi.
                this.debounce = setTimeout(
                    () => this.saqla(qator.slot, band.part || '', qiymat), 400);
            };
            maydon.addEventListener('input', () => ozgardi(maydon.value));
            // Maydondan chiqishda kutmasdan saqlaymiz: keyingi savolga
            // o'tish debounce'ni kutib turmasin.
            maydon.addEventListener('blur', () => {
                clearTimeout(this.debounce);
                this.saqla(qator.slot, band.part || '', maydon.value);
            });

            quti.appendChild(maydon);
            quti.appendChild(korsatgich);
            this.idish.appendChild(quti);

            // Klaviatura BIRINCHI bandga bog'lanadi: ikki band bo'lsa
            // o'quvchi maydonni bosib almashtiradi.
            if (!this.maydon || !band.part) {
                this.maydon = maydon;
            }
            maydon.addEventListener('focus', () => {
                this.maydon = maydon;
                if (this.klaviatura) this.klaviatura.maydon = maydon;
            });
        }

        if (kerakmi(qator.keyboard)) {
            this.klaviatura = new Klaviatura(this.klavIdish, {
                maydon: this.maydon,
                ozgardi: (qiymat) => {
                    const quti = this.maydon.parentElement;
                    const k = quti && quti.querySelector('.javob-korinish');
                    if (k) k.textContent = korinish(qiymat);
                    clearTimeout(this.debounce);
                    this.debounce = setTimeout(() => this.saqla(
                        qator.slot,
                        this.maydon.dataset.band || '',
                        qiymat), 400);
                },
            });
            this.klaviatura.korsat(qator.keyboard,
                                   { birliklar: qator.allowed_units || [] });
        } else {
            this.klavIdish.hidden = true;
        }

        if (qator.unit_required) {
            this.idish.appendChild(qur('div', 'javob-eslatma',
                'Bu savolda o‘lchov birligi ham yozilishi kerak.'));
        }
    }
}
