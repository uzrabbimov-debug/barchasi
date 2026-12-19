/* QuestionArea — savol matni va rasmi.
 *
 * IKKI MANBA. Mock ikki xil bo'ladi:
 *   • savoli bazada (`question_text`, `options`) — matn chiziladi;
 *   • savoli PDF kartasida — server rasm beradi (`has_image`).
 * Ikkalasi ham bo'lmasa (kod bilan tarqatilgan «javob varaqasi»
 * rejimi) faqat savol raqami va javob maydoni qoladi — bu ham
 * to'g'ri holat, xato emas.
 *
 * RASM `fetch` BILAN OLINADI. `<img src>` sarlavha yubora olmaydi,
 * server esa rasmni faqat urinish egasiga beradi: aks holda e'lon
 * qilinmagan mockning savollari havola orqali tarqalib ketardi.
 */
import { api, qur, rasmUrl } from './api.js';

export class SavolMaydoni {
    constructor(idish) {
        this.idish = idish;
        this.keshi = new Map();          // slot → [url]
    }

    /** Savolni chizadi. `qator` — serverdan kelgan sxema qatori. */
    async chiz(qator, attemptId) {
        this.idish.innerHTML = '';

        const sarlavha = qur('div', 'savol-sarlavha');
        sarlavha.appendChild(qur('span', 'savol-raqam', `${qator.slot}-savol`));
        if (qator.section) {
            sarlavha.appendChild(qur('span', 'savol-bolim', qator.section));
        }
        this.idish.appendChild(sarlavha);

        if (qator.question_text) {
            const matn = qur('div', 'savol-matn');
            matn.textContent = qator.question_text;
            this.idish.appendChild(matn);
        }

        if (qator.has_image) {
            const quti = qur('div', 'savol-rasm');
            quti.appendChild(qur('div', 'rasm-kutish', 'Savol yuklanmoqda…'));
            this.idish.appendChild(quti);
            await this._rasm(quti, qator.slot, attemptId);
        } else if (!qator.question_text) {
            // Savol matni ham, rasmi ham yo'q: varaqa rejimi.
            const izoh = qur('div', 'savol-izoh',
                'Savol matni test varaqasida. Javobingizni quyiga yozing.');
            this.idish.appendChild(izoh);
        }
    }

    async _rasm(quti, slot, attemptId) {
        try {
            let urllar = this.keshi.get(slot);
            if (!urllar) {
                // Katta A4 karta telefonda o'qilmaydi — server uni bo'sh
                // satrlar bo'yicha bo'laklarga kesib beradi; har bo'lak
                // o'z eniga cho'ziladi va matn kattalashadi.
                const b = await api(`/api/mock/rasm/${attemptId}/${slot}/bolaklar`);
                const bolaklar = (b.parts || []);
                urllar = await Promise.all(bolaklar.map((p) => rasmUrl(
                    `/api/mock/rasm/${attemptId}/${slot}` +
                    (p.index >= 0 ? `?bolak=${p.index}` : ''))));
                this.keshi.set(slot, urllar);
            }
            quti.innerHTML = '';
            for (const u of urllar) {
                const rasm = new Image();
                rasm.src = u;
                rasm.alt = `${slot}-savol`;
                rasm.className = 'savol-img';
                rasm.addEventListener('click', () => kattalashtir(u));
                quti.appendChild(rasm);
            }
        } catch (e) {
            quti.innerHTML = '';
            quti.appendChild(qur('div', 'savol-izoh',
                'Savol rasmini yuklab bo\'lmadi. Aloqani tekshiring.'));
        }
    }
}

/** Rasmni to'liq ekranda ochadi (16-band). */
export function kattalashtir(url) {
    const oyna = qur('div', 'zoom');
    const rasm = new Image();
    rasm.src = url;
    rasm.className = 'zoom-img';
    const yopish = qur('button', 'zoom-yopish', '✕');
    yopish.type = 'button';
    oyna.appendChild(rasm);
    oyna.appendChild(yopish);
    const yop = () => oyna.remove();
    oyna.addEventListener('click', yop);
    document.body.appendChild(oyna);
}
