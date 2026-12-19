/* Mini App imtihon sahifasining kirish nuqtasi.
 *
 * Ekranlar: kod → (ism/telefon) → imtihon → natija.
 * Kod va profil oqimi eski javob varaqasidan o'zgarmadi: havola bilan
 * kelgan o'quvchi botga qaytmasdan ro'yxatdan o'ta olishi kerak.
 */
import { api, el, tg } from './api.js';
import { natijaniKorsat } from './natija.js';
import { ExamShell } from './shell.js';

if (tg) { tg.ready(); tg.expand(); }

let qobiq = null;
let kutayotganKod = null;

function ekran(nom) {
    for (const e of document.querySelectorAll('.ekran')) {
        e.hidden = (e.id !== 'ekran-' + nom);
    }
}

/* ==================== Kod ==================== */

async function ochish() {
    const kod = el('kod-input').value.trim();
    if (!kod) return;
    el('kod-btn').disabled = true;
    el('kod-xato').textContent = '';
    try {
        const malumot = await api('/api/mock/open', {
            method: 'POST',
            body: JSON.stringify({ code: kod }),
        });
        imtihonniOch(malumot);
    } catch (e) {
        // 428 — ism yoki telefon yo'q. Botga qaytarish o'rniga shu yerda
        // so'raymiz: havola bilan kelgan o'quvchi oqimdan chiqib ketmasin.
        if (e.status === 428) { profilniOch(kod); return; }
        el('kod-xato').textContent = e.message;
    } finally {
        el('kod-btn').disabled = false;
    }
}

/* ==================== Ism va telefon ==================== */

async function profilniOch(kod) {
    kutayotganKod = kod;
    ekran('profil');

    const u = tg && tg.initDataUnsafe ? tg.initDataUnsafe.user : null;
    if (u && !el('profil-ism').value) {
        el('profil-ism').value = [u.first_name, u.last_name].filter(Boolean).join(' ');
    }
    try {
        const p = await api('/api/mock/profile');
        if (p.name) el('profil-ism').value = p.name;
        if (p.phone) el('profil-tel').value = p.phone;
    } catch (e) { /* profil o'qilmasa ham qo'lda kiritish ishlaydi */ }

    if (tg && typeof tg.requestContact === 'function') {
        const tugma = el('profil-kontakt');
        tugma.hidden = false;
        tugma.onclick = () => tg.requestContact((ok, natija) => {
            if (!ok) return;
            const tel = natija && natija.responseUnsafe && natija.responseUnsafe.contact
                ? natija.responseUnsafe.contact.phone_number : null;
            if (tel) { el('profil-tel').value = tel; profilniSaqla(); }
        });
    }
}

async function profilniSaqla() {
    const ism = el('profil-ism').value.trim();
    const tel = el('profil-tel').value.trim();
    el('profil-xato').textContent = '';
    if (ism.length < 2) { el('profil-xato').textContent = 'Ismni to‘liqroq yozing.'; return; }
    if (!tel) { el('profil-xato').textContent = 'Telefon raqamingizni yozing.'; return; }

    el('profil-btn').disabled = true;
    try {
        await api('/api/mock/profile', {
            method: 'POST',
            body: JSON.stringify({ name: ism, phone: tel }),
        });
        ekran('kod');
        el('kod-input').value = kutayotganKod || el('kod-input').value;
        await ochish();
    } catch (e) {
        el('profil-xato').textContent = e.message || 'Saqlanmadi.';
    } finally {
        el('profil-btn').disabled = false;
    }
}

/* ==================== Imtihon ==================== */

function imtihonniOch(malumot) {
    ekran('imtihon');
    if (!qobiq) {
        qobiq = new ExamShell({
            tugadi: (natija) => {
                ekran('natija');
                natijaniKorsat(natija, natija.timed_out);
            },
        });
    }
    qobiq.boshla(malumot);
}

/* ==================== Ulash ==================== */

el('kod-btn').onclick = ochish;
el('kod-input').addEventListener('keydown', (e) => { if (e.key === 'Enter') ochish(); });
el('profil-btn').onclick = profilniSaqla;
el('profil-tel').addEventListener('keydown', (e) => { if (e.key === 'Enter') profilniSaqla(); });
el('korik-tasdiq').onclick = () => qobiq && qobiq.yakunla();
el('korik-bekor').onclick = () => { el('korik').hidden = true; };

/* Havoladagi kod — qo'lda yozish shart emas. Ikki manba bor:
 *   /mock?code=275                     — bot ichidagi tugma
 *   t.me/<bot>/<app>?startapp=mock275  — to'g'ridan-to'g'ri Mini App havolasi
 */
function havoladagiKod() {
    const qidiruv = new URLSearchParams(location.search).get('code');
    if (qidiruv) return qidiruv;
    const boshlash = tg && tg.initDataUnsafe ? tg.initDataUnsafe.start_param : '';
    if (boshlash && /^mock/i.test(boshlash)) return boshlash.slice(4);
    return null;
}

const urlKod = havoladagiKod();
if (urlKod) {
    el('kod-input').value = urlKod;
    ochish();
}
