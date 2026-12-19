/* ExamShell — imtihon ekranining o'zagi.
 *
 * Bitta qobiq beshala fanga xizmat qiladi. Fan bo'yicha faqat
 * SAVOL CHIZUVCHI va JAVOB KIRITGICH o'zgaradi (30-band), qolgani —
 * sarlavha, taymer, navigator, oldinga/orqaga, yakunlash — bir xil.
 * Shu sababli fizika ekranida tuzatilgan xato tarixda ham tuzaladi.
 *
 * HOLAT SERVERDA. Sahifa yopilib qayta ochilsa, `/api/mock/open`
 * o'sha urinishni qaytaradi: javoblar, belgilar va qolgan vaqt
 * joyida. Bu yerdagi `javoblar` — atigi ekran uchun nusxa.
 */
import { api, el, qur, tebrat } from './api.js';
import { JavobMaydoni } from './javob.js';
import { Navigator, Taymer } from './navigator.js';
import { SavolMaydoni } from './savol.js';

export class ExamShell {
    constructor({ tugadi }) {
        this.tugadi = tugadi;              // natija ekraniga o'tish
        this.holat = null;
        this.javoblar = {};                // "slot:part" → {value, flagged}
        this.joriy = 1;
        this.savolBoshlandi = 0;           // shu savolda o'tirgan vaqt

        this.savol = new SavolMaydoni(el('savol-maydon'));
        this.javob = new JavobMaydoni(
            el('javob-maydon'), el('klaviatura'),
            (slot, part, qiymat) => this.saqla(slot, part, qiymat));
        this.navigator = new Navigator(el('nav-tugmalar'), (slot) => this.otish(slot));
        this.taymer = new Taymer([el('taymer'), el('taymer-mini')],
                                 () => this._vaqtTugadi());

        this._tugmalar();
    }

    _tugmalar() {
        el('orqaga-btn').addEventListener('click', () => this.otish(this.joriy - 1));
        el('keyingi-btn').addEventListener('click', () => this.otish(this.joriy + 1));
        el('bayroq-btn').addEventListener('click', () => this.bayroq());
        el('pauza-btn').addEventListener('click', () => this.pauza());
        el('yakun-btn').addEventListener('click', () => this.yakunSorash());
        el('nav-ochish').addEventListener('click', () => {
            // Telefonda navigator alohida oynada (2-band): o'ng panelni
            // ekranga siqib qo'yish savol maydonini yeb qo'yardi.
            el('nav-panel').classList.toggle('ochiq');
        });
        el('nav-yopish').addEventListener('click',
            () => el('nav-panel').classList.remove('ochiq'));
    }

    /* ---------------- Boshlash ---------------- */

    boshla(holat) {
        this.holat = holat;
        this.javoblar = {};
        for (const j of holat.answers || []) {
            this.javoblar[`${j.slot}:${j.part || ''}`] = {
                value: j.value, flagged: j.flagged,
            };
        }
        this.qatorlar = holat.rows || [];

        el('mock-nomi').textContent = holat.mock.name || 'Mock test';
        el('fan-nomi').textContent =
            `${holat.mock.subject_icon || ''} ${holat.mock.subject || ''}`.trim();
        el('sinov-belgi').hidden = !holat.preview;
        el('pauza-btn').hidden = !holat.mock.pause_allowed;

        this.navigator.qur(this.qatorlar);
        this.taymer.sozla(holat.remaining_seconds);
        this.taymer.boshla();
        this.taymer.toxtat(holat.paused);
        this.pauzada = !!holat.paused;
        this._pauzaKorinishi();

        this.otish(1);
    }

    /* ---------------- Savoldan savolga ---------------- */

    async otish(slot) {
        const jami = this.qatorlar.length;
        if (slot < 1 || slot > jami) return;
        this.joriy = slot;
        this.savolBoshlandi = Date.now();

        const qator = this.qatorlar[slot - 1];
        el('nav-panel').classList.remove('ochiq');
        el('orqaga-btn').disabled = slot === 1;
        el('keyingi-btn').disabled = slot === jami;
        el('hisob').textContent = `${slot} / ${jami}`;
        this._bayroqKorinishi();

        this.javob.chiz(qator, this.javoblar);
        this._navYangila();
        await this.savol.chiz(qator, this.holat.attempt_id);
        // Yangi savol yuqoridan boshlansin: oldingi savolda pastga
        // aylantirilgan bo'lsa, o'quvchi savol matnini ko'rmay qolardi.
        el('savol-qism').scrollTop = 0;
    }

    /* ---------------- Javobni saqlash ---------------- */

    async saqla(slot, part, qiymat) {
        const kalit = `${slot}:${part || ''}`;
        const oldingi = this.javoblar[kalit] || {};
        if ((oldingi.value || '') === (qiymat || '')) return;
        this.javoblar[kalit] = { ...oldingi, value: qiymat };
        this._navYangila();

        const sekund = Math.min(1800,
            Math.round((Date.now() - this.savolBoshlandi) / 1000));
        try {
            const javob = await api('/api/mock/answer', {
                method: 'POST',
                body: JSON.stringify({
                    attempt_id: this.holat.attempt_id,
                    slot, part: part || '', value: qiymat || null, seconds: sekund,
                }),
            });
            if (javob.remaining_seconds !== null && javob.remaining_seconds !== undefined) {
                this.taymer.sozla(javob.remaining_seconds);
            }
            el('holat-yozuv').textContent = 'Saqlandi';
            el('holat-yozuv').className = 'holat-yozuv';
        } catch (e) {
            if (e.status === 410) return this._vaqtTugadi();
            // Javob EKRANDA qoladi va keyingi harakatda qayta yuboriladi:
            // aloqa uzilgani javobni yo'qotishga sabab bo'lmasin.
            el('holat-yozuv').textContent = 'Saqlanmadi — aloqa yo‘q';
            el('holat-yozuv').className = 'holat-yozuv xato';
        }
    }

    async bayroq() {
        const kalit = `${this.joriy}:`;
        const joriy = this.javoblar[kalit] || {};
        const yangi = !joriy.flagged;
        this.javoblar[kalit] = { ...joriy, flagged: yangi };
        this._bayroqKorinishi();
        this._navYangila();
        tebrat();
        try {
            await api('/api/mock/answer', {
                method: 'POST',
                body: JSON.stringify({
                    attempt_id: this.holat.attempt_id,
                    slot: this.joriy, part: '',
                    value: joriy.value || null, flagged: yangi,
                }),
            });
        } catch (e) { /* belgi ekranda qoladi */ }
    }

    /* ---------------- Pauza ---------------- */

    async pauza() {
        const yangi = !this.pauzada;
        try {
            const javob = await api('/api/mock/pause', {
                method: 'POST',
                body: JSON.stringify({
                    attempt_id: this.holat.attempt_id, paused: yangi,
                }),
            });
            this.pauzada = javob.paused;
            this.taymer.sozla(javob.remaining_seconds);
            this.taymer.toxtat(this.pauzada);
            this._pauzaKorinishi();
        } catch (e) {
            alert(e.message || 'To‘xtatib bo‘lmadi');
        }
    }

    _pauzaKorinishi() {
        el('pauza-btn').textContent = this.pauzada ? '▶️ Davom etish' : '⏸ To‘xtatish';
        el('pauza-parda').hidden = !this.pauzada;
    }

    _bayroqKorinishi() {
        const belgili = (this.javoblar[`${this.joriy}:`] || {}).flagged;
        el('bayroq-btn').classList.toggle('faol', !!belgili);
        el('bayroq-btn').textContent = belgili ? '🚩 Belgilangan' : '🚩 Belgilash';
    }

    _navYangila() {
        const son = this.navigator.yangila(this.joriy, this.javoblar);
        el('nav-hisob').textContent =
            `${son.berilgan} / ${this.qatorlar.length}`;
        return son;
    }

    /* ---------------- Yakunlash ---------------- */

    yakunSorash() {
        const son = this._navYangila();
        const jami = this.qatorlar.length;
        el('korik-matn').innerHTML =
            `<div class="korik-qator"><span>Javob berilgan</span><b>${son.berilgan}</b></div>` +
            `<div class="korik-qator"><span>Javobsiz</span><b>${jami - son.berilgan}</b></div>` +
            `<div class="korik-qator"><span>Belgilangan</span><b>${son.belgilangan}</b></div>` +
            `<div class="korik-qator"><span>Qolgan vaqt</span><b>${el('taymer').textContent}</b></div>`;
        el('korik').hidden = false;
    }

    async yakunla() {
        el('korik').hidden = true;
        try {
            const natija = await api('/api/mock/finish', {
                method: 'POST',
                body: JSON.stringify({ attempt_id: this.holat.attempt_id }),
            });
            this.taymer.tozala();
            this.tugadi(natija);
        } catch (e) {
            alert(e.message || 'Yakunlab bo‘lmadi');
        }
    }

    async _vaqtTugadi() {
        this.taymer.tozala();
        await this.yakunla();
    }
}
