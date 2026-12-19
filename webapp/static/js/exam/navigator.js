/* QuestionNavigator va Timer.
 *
 * NAVIGATOR (3-band) to'rt holatni ko'rsatadi: joriy, javob berilgan,
 * javobsiz, belgilangan. Rang bilan emas, BELGI bilan ham farqlanadi —
 * rang ko'rmaydigan o'quvchi ham ajrata olsin (24-band).
 *
 * TAYMER serverdan keladi. Mahalliy soat faqat sekundlarni sanaydi;
 * har javob saqlanganda server qolgan vaqtni qaytaradi va soat unga
 * moslanadi. Telefon soatini o'zgartirib vaqt «yutish» ishlamaydi.
 */
import { qur, tebrat, vaqtMatn } from './api.js';

export class Navigator {
    /**
     * @param idish   navigator quti
     * @param otish   (slot) => void
     */
    constructor(idish, otish) {
        this.idish = idish;
        this.otish = otish;
        this.tugmalar = new Map();
    }

    qur(qatorlar) {
        this.idish.innerHTML = '';
        this.tugmalar.clear();
        for (const q of qatorlar) {
            const t = qur('button', 'nav-tugma', String(q.slot));
            t.type = 'button';
            t.addEventListener('click', () => {
                tebrat();
                this.otish(q.slot);
            });
            this.idish.appendChild(t);
            this.tugmalar.set(q.slot, t);
        }
    }

    /**
     * @param joriy      hozirgi savol raqami
     * @param javoblar   "slot:part" → {value, flagged}
     */
    yangila(joriy, javoblar) {
        const berilgan = new Set();
        const belgilangan = new Set();
        for (const [kalit, j] of Object.entries(javoblar)) {
            const slot = parseInt(kalit.split(':')[0], 10);
            if ((j.value || '').trim()) berilgan.add(slot);
            if (j.flagged) belgilangan.add(slot);
        }
        for (const [slot, t] of this.tugmalar) {
            t.classList.toggle('joriy', slot === joriy);
            t.classList.toggle('berilgan', berilgan.has(slot));
            t.classList.toggle('belgili', belgilangan.has(slot));
            t.title = belgilangan.has(slot) ? 'Belgilangan'
                : (berilgan.has(slot) ? 'Javob berilgan' : 'Javobsiz');
        }
        return { berilgan: berilgan.size, belgilangan: belgilangan.size };
    }
}

export class Taymer {
    /**
     * @param korsatgich  vaqt yoziladigan element
     * @param tugadi      vaqt tugaganda chaqiriladi
     */
    constructor(korsatgich, tugadi) {
        // Bir nechta joyda ko'rinishi mumkin: o'ng paneldagi katta
        // raqam va telefon sarlavhasidagi kichik nusxa.
        this.korsatgichlar = Array.isArray(korsatgich) ? korsatgich : [korsatgich];
        this.korsatgich = this.korsatgichlar[0];
        this.tugadi = tugadi;
        this.qolgan = null;
        this.id = null;
        this.pauza = false;
    }

    /** Serverdan kelgan qiymatga moslanadi. `null` — taymersiz rejim. */
    sozla(qolgan) {
        this.qolgan = qolgan;
        if (qolgan === null || qolgan === undefined) {
            for (const k of this.korsatgichlar) {
                k.textContent = '∞';
                k.classList.remove('kam', 'juda-kam');
            }
            return;
        }
        this._chiz();
    }

    boshla() {
        clearInterval(this.id);
        this.id = setInterval(() => {
            if (this.pauza || this.qolgan === null || this.qolgan === undefined) return;
            this.qolgan = Math.max(0, this.qolgan - 1);
            this._chiz();
            if (this.qolgan === 0) {
                clearInterval(this.id);
                this.tugadi();
            }
        }, 1000);
    }

    toxtat(pauzami) {
        this.pauza = !!pauzami;
        for (const k of this.korsatgichlar) k.classList.toggle('pauzada', this.pauza);
    }

    tozala() {
        clearInterval(this.id);
    }

    _chiz() {
        const matn = vaqtMatn(this.qolgan);
        for (const k of this.korsatgichlar) {
            k.textContent = matn;
            // Yengil signal (18-band): agressiv miltillash yo'q, faqat rang.
            k.classList.toggle('kam', this.qolgan <= 600 && this.qolgan > 60);
            k.classList.toggle('juda-kam', this.qolgan <= 60);
        }
    }
}
