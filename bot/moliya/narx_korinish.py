"""Bot kodini ishga tushirib, xaridor va admin ekranidagi narxlarni o‘qiydi. Hech kimga xabar yuborilmaydi, bazaga yozilmaydi.
Ishga tushirish: python -m bot.moliya.narx_korinish  (bot ildizidan)."""
import json
import re


def _son(t):
    return [int(re.sub(r"\D", "", x)) for x in re.findall(r"\d{1,3}(?:[ \u00a0]\d{3})+", t)]


def oqi() -> list[dict]:
    from bot.handlers.sotuv import premium as P, qollanma as Q, tez_sotuv as T
    from bot.keyboards import premium_packages_kb
    out = []

    def q(joy, kalit, narx):
        out.append({"joy": joy, "kalit": kalit, "narx": int(narx)})
    def tugmalar(*a):
        return {r[0].callback_data: r[0].text for r in premium_packages_kb(*a).inline_keyboard if r[0].callback_data}
    tugma = tugmalar()
    sahifa = P.PREMIUM_SAHIFA
    for kod, k in (("prem_1oy", "kurs_oy"), ("prem_2oy", "kurs_2oy"), ("int_tarix", "kurs_intensiv_tarix"), ("int_geo", "kurs_intensiv_geografiya")):
        if f"pkg:{kod}" not in tugma:                             # sotuvdan olingan
            continue
        q("To‘lov summasi", k, P.PACKAGES[kod]["price"])
        q("Tarif tugmasi", k, _son(tugma[f"pkg:{kod}"])[-1])
    for belgi, k in (("Oylik kurs", "kurs_oy"), ("2 oylik kurs", "kurs_2oy"), ("Bot Premium", "bot_premium_oy"), ("har bir kitob", "kitob"), ("Tarix intensiv", "kurs_intensiv_tarix"), ("Geografiya intensiv", "kurs_intensiv_geografiya")):
        for s in sahifa.split("\n"):
            if belgi in s and not (belgi == "Oylik kurs" and "2 oylik" in s):
                q("Tariflar sahifasi", k, _son(re.sub(r"<s>.*?</s>", "", s))[-1])
                break
    from bot.services import narxlar as N
    if hasattr(P._narx, "uchun"):
        class U:
            current_subject_id = None
        for fid, f in N.FAN.items():
            U.current_subject_id = fid
            for kod, k in (("prem_1oy", "kurs_oy"), ("prem_2oy", "kurs_2oy")):
                if N.hammasi().get(f"{k}_{f}"):
                    q(f"To‘lov summasi: {f}", f"{k}_{f}", N.uchun(P.PACKAGES[kod], U))
                    q(f"Tarif tugmasi: {f}", f"{k}_{f}", _son(tugmalar(f)[f"pkg:{kod}"])[-1])
                    q(f"Tariflar sahifasi: {f}", f"{k}_{f}", next(_son(re.sub(r"<s>.*?</s>", "", s))[-1] for s in P._premium_sahifa(f).split("\n") if ("2 oylik kurs" in s if kod == "prem_2oy" else "Oylik kurs" in s)))
            if N.hammasi().get(f"bot_premium_oy_{f}"):
                q(f"Bot Premium oynasi: {f}", f"bot_premium_oy_{f}", N.get("bot_premium_oy", f))
    for k in ("bot_premium_oy", "bot_premium_birinchi_oy", "bot_premium_2fan"):
        q("Bot Premium oynasi", k, N.get(k))
    for f, x in Q.katalog()["fanlar"].items():
        ids = [b["id"] for b in x["kitoblar"]]
        for b in ids:
            q("Qo‘llanmalar do‘koni: " + b, "teacher_book" if b == "fx3" else f"kitob_{f}", Q.jami(f, 1, [b]) if "ids" in Q.jami.__code__.co_varnames else Q.jami(f, 1))
        if len(ids) > 1:
            q("Qo‘llanmalar do‘koni: to‘plam", f"toplam_{f}", Q.jami(f, len(ids)))
            q("Do‘kon tugmasi: to‘plam", f"toplam_{f}", next(_son(r[0].text)[-1] for r in Q.kirish_kb(f).inline_keyboard if "plam" in r[0].text))
    if hasattr(T, "mahsulotlar"):
        for fid, f in N.FAN.items():
            for kod, matn, _, _, narx in T.mahsulotlar(fid):
                k = {"q1": f"kitob_{f}", "oy": f"kurs_oy_{f}", "in": f"kurs_intensiv_{f}", "at": "teacher_book"}.get(kod)
                if k and N.hammasi().get(k):
                    q("Tez sotuv: " + f, k, narx)
                    q("Tez sotuv tugmasi: " + f, k, _son(matn)[-1])
    else:
        for m in T.MAHSULOT:
            k = {"q1": "kitob", "oy": "kurs_oy", "in": "kurs_intensiv_tarix", "at": "teacher_book"}.get(m[0])
            if k:
                q("Tez sotuv", k, m[4])
    return out


if __name__ == "__main__":
    print(json.dumps(oqi(), ensure_ascii=False))
