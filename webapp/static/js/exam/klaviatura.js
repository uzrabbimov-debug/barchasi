/* UZZEHN javob klaviaturasi.
 *
 * NEGA TIZIM KLAVIATURASI YETMAYDI. Telefonning o'z klaviaturasida
 * `√`, `π`, `≤`, `Xᴬ`, `m/s²` yo'q: o'quvchi ularni yozolmaydi va
 * javobini «taxminan» yozadi — baholash esa aniq javob kutadi.
 * Ikkinchi sabab — tezlik: imtihonda harflar orasidan `²` qidirish
 * vaqt yeydi.
 *
 * KLAVIATURA FANDAN EMAS, SAVOLDAN CHIQADI. Qaysi tugmalar chiqishini
 * server aytadi (`row.keyboard`): u `subject + answer_type` juftligidan
 * hisoblanadi (`bot/services/mock/javob_turi.py`). Shu sababli fizikaning
 * variantli savolida klaviatura umuman ochilmaydi, tarixning «necha
 * yilda?» savolida esa harf emas, raqam paneli chiqadi.
 *
 * BITTA KOMPONENT. Har sahifada takrorlanmaydi (27-band): tugmalar
 * ro'yxati — ma'lumot, chizuvchi kod bitta.
 */
import { qur, tebrat } from './api.js';

/* Tugma: [belgi, yoziladigan matn, sinf].
 * Matn tushirilsa belgi o'zi yoziladi. `#` — maxsus amal. */
const O = (belgi, matn, sinf) => ({ belgi, matn: matn === undefined ? belgi : matn, sinf });

const RAQAMLAR = [
    O('7'), O('8'), O('9'),
    O('4'), O('5'), O('6'),
    O('1'), O('2'), O('3'),
    O('0'), O(','), O('−', '-'),
];

/* Amallar — matematik belgilar «chiroyli» ko'rinishda ko'rsatiladi,
 * lekin baholash ularni oddiy belgiga qaytaradi (`javob_turi.normal`). */
const AMALLAR = [O('+'), O('−', '-'), O('×', '*'), O('÷', ':'), O('=')];
const QAVSLAR = [O('('), O(')'), O('['), O(']')];

/* Andozalar: kursor «⌷» belgisi turgan joyga qo'yiladi. */
const KASR = O('a/b', '#kasr', 'keng');
const DARAJA = O('x²', '#daraja', 'keng');
const ILDIZ = O('√( )', '#ildiz', 'keng');

export const PANELLAR = {
    /* Sof raqam — butun son, o'nlik, yil. */
    numeric: [
        { nom: '', tugmalar: RAQAMLAR },
    ],

    /* Matematika: raqam + amal + belgi + funksiya. */
    math: [
        { nom: '', tugmalar: RAQAMLAR },
        { nom: 'Amallar', tugmalar: [...AMALLAR, O('<'), O('>'), O('≤', '<='), O('≥', '>='), ...QAVSLAR, O('.')] },
        { nom: 'Belgilar', tugmalar: [O('x'), O('y'), O('a'), O('b'), O('π'), O('√', '#ildiz'), O('²', '^2'), O('³', '^3'), O('^'), O('/'), O('%')] },
        { nom: 'Funksiyalar', tugmalar: [O('sin', 'sin('), O('cos', 'cos('), O('tg', 'tg('), O('ctg', 'ctg('), O('log', 'log('), O('ln', 'ln('), O('|x|', '|x|')] },
        { nom: 'Andozalar', tugmalar: [KASR, DARAJA, ILDIZ] },
    ],

    /* Fizika: matematika + kattaliklar + SI birliklari.
     * Birlik paneli ALOHIDA: savolda birlik talab qilinmasa
     * (`unit_required=false`) u ko'rsatiladi, lekin majburlanmaydi. */
    physics: [
        { nom: '', tugmalar: RAQAMLAR },
        { nom: 'Amallar', tugmalar: [...AMALLAR, ...QAVSLAR, O('.'), O('^'), O('/'), O('√', '#ildiz')] },
        { nom: 'Kattaliklar', tugmalar: [O('v'), O('v₀', 'v0'), O('a'), O('t'), O('s'), O('x'), O('m'), O('F'), O('g'), O('ρ'), O('p'), O('E'), O('P'), O('I'), O('U'), O('R'), O('q'), O('λ'), O('ν'), O('f')] },
        { nom: 'Birliklar', tugmalar: [O('m'), O('km'), O('s'), O('min'), O('h'), O('m/s'), O('m/s²', 'm/s^2'), O('kg'), O('g'), O('N'), O('J'), O('W'), O('Pa'), O('Hz'), O('C'), O('V'), O('A'), O('Ω')] },
        { nom: 'Andozalar', tugmalar: [KASR, DARAJA] },
    ],

    /* Genetika: genotip yozish. Katta/kichik harf MA'NOLI —
     * «A» dominant, «a» retsessiv allel, shuning uchun ikkisi ham
     * alohida tugma (telefon klaviaturasida Shift bosish adashtiradi). */
    genetics: [
        { nom: 'Allellar', tugmalar: [O('A'), O('a'), O('B'), O('b'), O('X'), O('Y')] },
        { nom: 'Genotip', tugmalar: [O('AA'), O('Aa'), O('aa'), O('XᴬXᵃ', 'XAXa', 'keng'), O('XᴬY', 'XAY', 'keng'), O('XᵃY', 'XaY', 'keng')] },
        { nom: 'Avlodlar', tugmalar: [O('P'), O('G'), O('F₁', 'F1'), O('F₂', 'F2')] },
        { nom: 'Amallar', tugmalar: [O('×', 'x'), O(':'), O('%'), O('/'), O('0'), O('1'), O('2'), O('3'), O('4'), O('5'), O('6'), O('7'), O('8'), O('9')] },
    ],

    /* Tarix: yil/asr. Rim raqamlari asr uchun. */
    history: [
        { nom: '', tugmalar: RAQAMLAR },
        { nom: 'Asr', tugmalar: [O('I'), O('V'), O('X'), O('L'), O('C'), O('-'), O('yil', ' yil', 'keng'), O('asr', ' asr', 'keng')] },
    ],

    /* Ona tili: o'zbek harflari va tinish belgilari.
     * Qolgan harflar tizim klaviaturasidan yoziladi — bu panel faqat
     * telefon klaviaturasida QIYIN topiladigan belgilar uchun. */
    uzbek: [
        { nom: 'Harflar', tugmalar: [O('o‘'), O('g‘'), O('sh'), O('ch'), O('ʼ'), O('O‘'), O('G‘'), O('Sh'), O('Ch')] },
        { nom: 'Tinish', tugmalar: [O(','), O('.'), O(':'), O(';'), O('?'), O('!'), O('—'), O('“'), O('”'), O('‘'), O('’'), O('-')] },
    ],

    /* Sof matn — panel yo'q, tizim klaviaturasi ishlaydi. */
    text: [],
};

/** Klaviatura kerakmi (variantli savolda `none` keladi). */
export function kerakmi(kod) {
    return !!(kod && kod !== 'none' && (PANELLAR[kod] || []).length);
}

/** Maydonga tizim klaviaturasi ham kerakmi. */
export function matnliMi(kod) {
    return kod === 'uzbek' || kod === 'text';
}

/**
 * AnswerKeyboard.
 *
 * `maydon` — javob yoziladigan `<input>`/`<textarea>`.
 * `ozgardi` — har o'zgarishda chaqiriladi (autosave shu yerdan boshlanadi).
 */
export class Klaviatura {
    constructor(idish, { maydon, ozgardi }) {
        this.idish = idish;
        this.maydon = maydon;
        this.ozgardi = ozgardi || (() => {});
        this.kod = 'none';
    }

    /** Klaviaturani savol turiga qarab qayta chizadi. */
    korsat(kod, { birliklar = [] } = {}) {
        this.kod = kod;
        this.idish.innerHTML = '';
        const panellar = PANELLAR[kod] || [];
        if (!panellar.length) {
            this.idish.hidden = true;
            return;
        }
        this.idish.hidden = false;

        for (const panel of panellar) {
            // Savolda ruxsat etilgan birliklar aytilgan bo'lsa, umumiy
            // birliklar ro'yxati o'rniga AYNAN o'shalar chiqadi: keraksiz
            // tugma o'quvchini adashtiradi.
            let tugmalar = panel.tugmalar;
            if (panel.nom === 'Birliklar' && birliklar.length) {
                tugmalar = birliklar.map((b) => O(b));
            }
            if (panel.nom) {
                this.idish.appendChild(qur('div', 'klav-nom', panel.nom));
            }
            const qator = qur('div', 'klav-qator');
            for (const t of tugmalar) {
                const tugma = qur('button', 'klav-tugma' + (t.sinf ? ' ' + t.sinf : ''), t.belgi);
                tugma.type = 'button';
                tugma.dataset.matn = t.matn;
                tugma.addEventListener('click', () => this.bos(t.matn));
                qator.appendChild(tugma);
            }
            this.idish.appendChild(qator);
        }

        const boshqaruv = qur('div', 'klav-boshqaruv');
        boshqaruv.appendChild(this._amal('⌫', () => this.ochir()));
        boshqaruv.appendChild(this._amal('Tozalash', () => this.tozala()));
        this.idish.appendChild(boshqaruv);
    }

    _amal(matn, ish) {
        const b = qur('button', 'klav-amal', matn);
        b.type = 'button';
        b.addEventListener('click', ish);
        return b;
    }

    bos(matn) {
        tebrat();
        if (matn === '#kasr') return this._joyla('/', 1);
        if (matn === '#daraja') return this._joyla('^', 1);
        if (matn === '#ildiz') return this._joyla('sqrt()', 1);
        this._joyla(matn, 0);
    }

    /** Kursor turgan joyga yozadi — oxiriga emas: o'quvchi javobning
     *  o'rtasini tuzatayotgan bo'lishi mumkin. */
    _joyla(matn, orqaga) {
        const m = this.maydon;
        const bosh = m.selectionStart == null ? m.value.length : m.selectionStart;
        const oxir = m.selectionEnd == null ? m.value.length : m.selectionEnd;
        m.value = m.value.slice(0, bosh) + matn + m.value.slice(oxir);
        const yangi = bosh + matn.length - orqaga;
        try { m.setSelectionRange(yangi, yangi); } catch (e) { /* readonly */ }
        m.focus();
        this.ozgardi(m.value);
    }

    ochir() {
        tebrat();
        const m = this.maydon;
        const bosh = m.selectionStart == null ? m.value.length : m.selectionStart;
        const oxir = m.selectionEnd == null ? m.value.length : m.selectionEnd;
        if (bosh === oxir && bosh > 0) {
            m.value = m.value.slice(0, bosh - 1) + m.value.slice(oxir);
            try { m.setSelectionRange(bosh - 1, bosh - 1); } catch (e) {}
        } else {
            m.value = m.value.slice(0, bosh) + m.value.slice(oxir);
        }
        this.ozgardi(m.value);
    }

    tozala() {
        tebrat('medium');
        this.maydon.value = '';
        this.ozgardi('');
    }
}

/**
 * Matematik ko'rinish (15-band).
 *
 * `sqrt(3)/2` → `√3 / 2`. Bu FAQAT ko'rsatish uchun: o'quvchi yozgan
 * qiymat o'zgarmaydi va serverga xom holida ketadi.
 */
export function korinish(matn) {
    if (!matn) return '';
    return String(matn)
        .replace(/sqrt\(([^()]*)\)/g, '√$1')
        .replace(/\^2\b/g, '²')
        .replace(/\^3\b/g, '³')
        .replace(/\*/g, '·')
        .replace(/<=/g, '≤')
        .replace(/>=/g, '≥');
}
