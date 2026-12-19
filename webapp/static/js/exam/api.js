/* Server bilan aloqa va mayda yordamchilar.
 *
 * Butun imtihon ekrani shu modul orqali gaplashadi: sarlavha
 * (`X-Telegram-Init-Data`) va xato matnini o'zbekchalashtirish bir
 * joyda tursin — aks holda har fayl o'z xatosini o'zicha chiqarardi.
 */

export const tg = window.Telegram ? window.Telegram.WebApp : null;

export async function api(yol, sozlama = {}) {
    const javob = await fetch(yol, {
        ...sozlama,
        headers: {
            'Content-Type': 'application/json',
            'X-Telegram-Init-Data': window.TgAuth
                ? TgAuth.initData() : (tg ? tg.initData : ''),
            ...(sozlama.headers || {}),
        },
    });
    if (!javob.ok) {
        const xato = await javob.json().catch(() => ({}));
        const e = new Error(xato.detail || '');
        e.status = javob.status;
        if (!xato.detail || /init data|Missing|Invalid/i.test(xato.detail)) {
            e.message = window.TgAuth ? TgAuth.xatoMatni(e) : 'Xatolik yuz berdi.';
        }
        throw e;
    }
    return javob.json();
}

/** Rasm — `<img src>` bilan emas, `fetch` bilan: u sarlavha yubora olmaydi. */
export async function rasmUrl(yol) {
    const javob = await fetch(yol, {
        headers: {
            'X-Telegram-Init-Data': window.TgAuth
                ? TgAuth.initData() : (tg ? tg.initData : ''),
        },
    });
    if (!javob.ok) throw new Error('rasm');
    return URL.createObjectURL(await javob.blob());
}

export function tebrat(turi = 'light') {
    if (tg && tg.HapticFeedback) tg.HapticFeedback.impactOccurred(turi);
}

/** 3624 → «60:24». Soat bo'lsa «1:00:24». */
export function vaqtMatn(sekund) {
    const s = Math.max(0, sekund | 0);
    const soat = Math.floor(s / 3600);
    const daqiqa = Math.floor((s % 3600) / 60);
    const soniya = s % 60;
    const ikki = (n) => String(n).padStart(2, '0');
    return soat > 0
        ? `${soat}:${ikki(daqiqa)}:${ikki(soniya)}`
        : `${daqiqa}:${ikki(soniya)}`;
}

export const el = (id) => document.getElementById(id);

/** Element yasash: `qur('div', 'sinf', 'matn')`. */
export function qur(teg, sinf, matn) {
    const d = document.createElement(teg);
    if (sinf) d.className = sinf;
    if (matn !== undefined && matn !== null) d.textContent = matn;
    return d;
}
