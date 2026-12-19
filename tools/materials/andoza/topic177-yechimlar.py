# -*- coding: utf-8 -*-
"""177-mavzu: bazadan olingan misollarning batafsil yechimlari."""
import json
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")

Y = {
 916: [
  r"Har bir variantni alohida tekshiramiz -- aniq misol keltirib "
  r"tasdiqlash yoki inkor qilish eng ishonchli yo'l.",
  r"A) Juft va toq sonlar ko'paytmasi: $2\cdot3=6$ -- juft chiqdi, "
  r"demak mulohaza noto'g'ri.",
  r"B) Ratsional sonlar $\dfrac{p}{q}$ va $\dfrac{r}{s}$ ning "
  r"ko'paytmasi $\dfrac{pr}{qs}$ -- yana kasr ko'rinishida, ya'ni "
  r"ratsional. Demak bu mulohaza \textbf{to'g'ri}.",
  r"C) Toq sonning juft darajasi: $3^{2}=9$ -- toq, demak noto'g'ri.",
  r"D) To'g'ri kasrda surat maxrajdan kichik, shuning uchun uning "
  r"qiymati $1$ dan kichik bo'ladi -- noto'g'ri.",
  r"Javob: B."],
 18861: [
  r"Ketma-ketlikda $\sqrt1,\sqrt3,\sqrt5,\ldots,\sqrt{999}$ -- ildiz "
  r"ostida faqat toq sonlar turibdi.",
  r"$\sqrt m$ natural son bo'lishi uchun $m$ to'la kvadrat bo'lishi "
  r"kerak, ya'ni $m=k^{2}$.",
  r"$m$ toq bo'lgani uchun $k$ ham toq bo'lishi shart (juft sonning "
  r"kvadrati juft bo'ladi).",
  r"Chegara: $k^{2}\leq999$; $31^{2}=961\leq999$, "
  r"$33^{2}=1089>999$ $\Rightarrow$ $k\leq31$.",
  r"Demak $k=1,3,5,\ldots,31$.",
  r"Bu toq sonlar soni: $\dfrac{31-1}{2}+1=16$.",
  r"Javob: $16$ ta."],
 18847: [
  r"$\sqrt3$ -- irratsional son, $x$ va $y$ esa butun sonlar.",
  r"Tenglamani $\sqrt3\cdot(x-y-2)+(2x-y)=7$ ko'rinishida yozamiz.",
  r"O'ng tomon $7$ -- ratsional. Chap tomonda $\sqrt3$ oldidagi "
  r"ko'paytuvchi noldan farqli bo'lsa, yig'indi irratsional bo'lib "
  r"qoladi.",
  r"Demak $x-y-2=0$ bo'lishi shart.",
  r"Qolgan qism: $2x-y=7$.",
  r"Birinchi tenglikdan $y=x-2$; uni ikkinchisiga qo'yamiz: "
  r"$2x-(x-2)=7$.",
  r"$x+2=7$ $\Rightarrow$ $x=5$, so'ng $y=5-2=3$.",
  r"Javob: $(5;\,3)$."],
 18818: [
  r"Birinchi shart: $a+\sqrt{35}=m$ butun son. Demak "
  r"$a=m-\sqrt{35}$.",
  r"Ikkinchi shartga qo'yamiz: $\dfrac{1}{m-\sqrt{35}}-\sqrt{35}$.",
  r"Kasr maxrajini irratsionallikdan qutqaramiz -- surat va maxrajni "
  r"$m+\sqrt{35}$ ga ko'paytiramiz: "
  r"$\dfrac{m+\sqrt{35}}{m^{2}-35}$.",
  r"Butun ifoda: $\dfrac{m}{m^{2}-35}+\sqrt{35}\left("
  r"\dfrac{1}{m^{2}-35}-1\right)$.",
  r"Bu son butun bo'lishi uchun $\sqrt{35}$ oldidagi qavs nolga teng "
  r"bo'lishi kerak: $\dfrac{1}{m^{2}-35}=1$.",
  r"Demak $m^{2}-35=1$, ya'ni $m^{2}=36$ va $m=\pm6$.",
  r"Qolgan ratsional qism $\dfrac{m}{1}=m$ -- butun, shart bajariladi.",
  r"Javob: $a=6-\sqrt{35}$ yoki $a=-6-\sqrt{35}$."],
 18820: [
  r"$a+\sqrt{15}=m$ butun bo'lsin, u holda $a=m-\sqrt{15}$.",
  r"Ikkinchi ifoda: $\dfrac{1}{m-\sqrt{15}}-\sqrt{15}$.",
  r"Maxrajni irratsionallikdan qutqaramiz: surat va maxrajni "
  r"$m+\sqrt{15}$ ga ko'paytiramiz $\Rightarrow$ "
  r"$\dfrac{m+\sqrt{15}}{m^{2}-15}$.",
  r"Ayirma: $\dfrac{m}{m^{2}-15}+\sqrt{15}\left("
  r"\dfrac{1}{m^{2}-15}-1\right)$.",
  r"Natija butun bo'lishi uchun irratsional qism yo'qolishi kerak: "
  r"$m^{2}-15=1$.",
  r"$m^{2}=16$ $\Rightarrow$ $m=\pm4$.",
  r"Javob: $a=4-\sqrt{15}$ yoki $a=-4-\sqrt{15}$."],
 2496: [
  r"Har bir ifodani soddalashtirib, ratsional yoki irratsional "
  r"ekanini aniqlaymiz.",
  r"1) $0{,}(256)$ -- davriy o'nli kasr; har qanday davriy kasrni "
  r"oddiy kasrga aylantirish mumkin $\Rightarrow$ \textbf{ratsional}.",
  r"2) $\dfrac{\sqrt{14}-\sqrt{10}}{\sqrt7-\sqrt5}$: suratdan "
  r"$\sqrt2$ ni chiqaramiz -- $\sqrt{14}=\sqrt2\cdot\sqrt7$, "
  r"$\sqrt{10}=\sqrt2\cdot\sqrt5$; kasr $\sqrt2$ ga qisqaradi "
  r"$\Rightarrow$ irratsional.",
  r"3) $\dfrac{\sqrt2}{\sqrt7}\cdot\dfrac{\sqrt{14}}{4}="
  r"\dfrac{\sqrt{28}}{4\sqrt7}=\dfrac{2\sqrt7}{4\sqrt7}=\dfrac12$ "
  r"$\Rightarrow$ \textbf{ratsional}.",
  r"4) $\sqrt8-\sqrt2=2\sqrt2-\sqrt2=\sqrt2$ $\Rightarrow$ "
  r"irratsional.",
  r"5) $\dfrac{\sqrt{48}+\sqrt{40}}{\sqrt{12}+\sqrt{10}}$: "
  r"$\sqrt{48}=2\sqrt{12}$, $\sqrt{40}=2\sqrt{10}$; suratdan $2$ "
  r"chiqadi va kasr $2$ ga teng $\Rightarrow$ \textbf{ratsional}.",
  r"Ratsional sonlar: 1), 3), 5) -- jami $3$ ta."],
 2205: [
  r"Berilgan nuqtadan bir xil masofada ikkita nuqta bo'ladi: biri "
  r"o'ngda, biri chapda.",
  r"O'ngdagisi: $3{,}2+5=8{,}2$.",
  r"Chapdagisi: $3{,}2-5=-1{,}8$.",
  r"Tekshirish: $|8{,}2-3{,}2|=5$ va $|-1{,}8-3{,}2|=5$.",
  r"Javob: $8{,}2$ va $-1{,}8$."],
 2285: [
  r"Ikkita nuqta bor -- biri o'ngda, biri chapda.",
  r"O'ngdagisi: $2{,}3+23{,}4=25{,}7$.",
  r"Chapdagisi: $2{,}3-23{,}4=-21{,}1$.",
  r"Yig'indisi: $25{,}7+(-21{,}1)=4{,}6$.",
  r"Tezroq yo'l: nuqtalar markazga nisbatan simmetrik, shuning uchun "
  r"yig'indi doim $2\cdot2{,}3=4{,}6$ ga teng -- masofani "
  r"hisoblashning ham hojati yo'q."],
 1398: [
  r"$\dfrac56$ va $\dfrac67$ ni umumiy maxrajga keltiramiz. "
  r"$\text{EKUK}(6;7)=42$.",
  r"$\dfrac56=\dfrac{35}{42}$, \ $\dfrac67=\dfrac{36}{42}$ -- "
  r"suratlar $35$ va $36$, oralarida butun son yo'q, demak birorta "
  r"ham kasr yo'q.",
  r"Maxrajni $2$ barobar oshiramiz ($84$): $\dfrac{70}{84}$ va "
  r"$\dfrac{72}{84}$ -- oralarida faqat $\dfrac{71}{84}$, ya'ni "
  r"bitta kasr.",
  r"Maxrajni $3$ barobar oshiramiz ($126$): $\dfrac{105}{126}$ va "
  r"$\dfrac{108}{126}$ -- oralarida $106$ va $107$ suratli ikkita "
  r"kasr bor.",
  r"Bizga aynan ikkita kasr kerak edi.",
  r"Javob: kamida $126$."],
 1404: [
  r"$\dfrac78$ va $\dfrac89$ ni umumiy maxrajga keltiramiz: "
  r"$\text{EKUK}(8;9)=72$.",
  r"$\dfrac78=\dfrac{63}{72}$, \ $\dfrac89=\dfrac{64}{72}$ -- "
  r"suratlar ketma-ket, oraliqda kasr yo'q.",
  r"$\times2=144$: $\dfrac{126}{144}$ va $\dfrac{128}{144}$ -- "
  r"bitta kasr ($127$).",
  r"$\times3=216$: $\dfrac{189}{216}$ va $\dfrac{192}{216}$ -- "
  r"ikkita kasr ($190$, $191$).",
  r"$\times4=288$: $\dfrac{252}{288}$ va $\dfrac{256}{288}$ -- "
  r"uchta kasr ($253$, $254$, $255$).",
  r"Javob: kamida $288$."],
 2198: [
  r"Kesma o'rtasining koordinatasi -- uchlar koordinatalarining "
  r"o'rta arifmetigi.",
  r"$x_{C}=\dfrac{x_{A}+x_{B}}{2}$.",
  r"$x_{C}=\dfrac{4{,}8+(-7{,}2)}{2}$.",
  r"Surati: $4{,}8-7{,}2=-2{,}4$.",
  r"$-2{,}4:2=-1{,}2$.",
  r"Javob: $-1{,}2$."],
 2202: [
  r"Masala ikki qadamdan iborat: avval $C$, so'ng $AC$ ning "
  r"o'rtasini topamiz.",
  r"$C$ -- $AB$ ning o'rtasi: $x_{C}=\dfrac{4{,}6+9{,}4}{2}"
  r"=\dfrac{14}{2}=7$.",
  r"Endi $A(4{,}6)$ va $C(7)$ orasidagi o'rtani topamiz.",
  r"$\dfrac{4{,}6+7}{2}=\dfrac{11{,}6}{2}=5{,}8$.",
  r"Javob: $5{,}8$."],
 2226: [
  r"Har bir modulni alohida ochamiz.",
  r"$-12$ manfiy $\Rightarrow$ $|-12|=12$.",
  r"$3$ musbat $\Rightarrow$ $|3|=3$.",
  r"Ayiramiz: $12-3=9$.",
  r"Javob: $9$."],
 2234: [
  r"Modullarni ochamiz: $|24|=24$, \ $|-2|=2$, \ $|-12|=12$.",
  r"Ifoda: $24:2+2-12$.",
  r"Amal tartibi bo'yicha avval bo'lish: $24:2=12$.",
  r"So'ng chapdan o'ngga: $12+2=14$.",
  r"$14-12=2$.",
  r"Javob: $2$."],
 2237: [
  r"Ichma-ich modullar eng ichkaridan boshlab ochiladi.",
  r"Eng ichki: $|1-2|=|-1|=1$.",
  r"Keyingi qatlam: $|1-3|=|-2|=2$.",
  r"Tashqi qatlam: $|2-4|=|-2|=2$.",
  r"Javob: $2$."],
 2239: [
  r"Eng ichki moduldan boshlaymiz.",
  r"$|14-15|=|-1|=1$.",
  r"Keyingi: $|13-1|=|12|=12$.",
  r"Tashqi: $|12-12|=|0|=0$.",
  r"Javob: $0$."],
 12813: [
  r"$|A|=15$ bo'lsa, $A=15$ yoki $A=-15$ -- ikkala holni ham "
  r"ko'ramiz.",
  r"1-hol: $3x+6=15$ $\Rightarrow$ $3x=9$ $\Rightarrow$ $x=3$.",
  r"2-hol: $3x+6=-15$ $\Rightarrow$ $3x=-21$ $\Rightarrow$ $x=-7$.",
  r"Savolda ildizlar ko'paytmasi so'ralgan.",
  r"$3\cdot(-7)=-21$.",
  r"Javob: $-21$."],
 15102: [
  r"$|2x-a|=12$ dan ikki hol chiqadi.",
  r"1-hol: $2x-a=12$ $\Rightarrow$ $x_{1}=\dfrac{a+12}{2}$.",
  r"2-hol: $2x-a=-12$ $\Rightarrow$ $x_{2}=\dfrac{a-12}{2}$.",
  r"Ildizlar yig'indisi: "
  r"$\dfrac{a+12}{2}+\dfrac{a-12}{2}=\dfrac{2a}{2}=a$.",
  r"$+12$ va $-12$ qisqargani uchun yig'indi faqat $a$ ga bog'liq.",
  r"Shartga ko'ra yig'indi $-10$, demak $a=-10$."],
 21036: [
  r"Modullarni ochish uchun ichlaridagi ifodalarning ishorasini "
  r"aniqlaymiz.",
  r"$x<0$ berilgan $\Rightarrow$ $\sqrt{x^{2}}=|x|=-x$.",
  r"$x<0$ va $y>0$ $\Rightarrow$ $2y>0>x$, demak $x-2y<0$ "
  r"$\Rightarrow$ $|x-2y|=2y-x$.",
  r"Tenglamaga qo'yamiz: $2(2y-x)+3\cdot(-x)+5x=16$.",
  r"Qavsni ochamiz: $4y-2x-3x+5x=16$.",
  r"$x$ li hadlar: $-2x-3x+5x=0$ -- ular yo'qoladi.",
  r"$4y=16$ $\Rightarrow$ $y=4$."],
 18175: [
  r"Ildiz oldidagi ko'paytuvchini ildiz ostiga kiritamiz: "
  r"$a\sqrt b=\sqrt{a^{2}b}$.",
  r"$a=2\sqrt3=\sqrt{4\cdot3}=\sqrt{12}$.",
  r"$b=3\sqrt2=\sqrt{9\cdot2}=\sqrt{18}$.",
  r"$c=4=\sqrt{16}$.",
  r"Endi hammasi bir xil ko'rinishda -- ildiz ostini taqqoslaymiz: "
  r"$12<16<18$.",
  r"Demak $a<c<b$."],
 18186: [
  r"Uchala son ham musbat, shuning uchun kvadratlarini taqqoslash "
  r"kifoya.",
  r"$a^{2}=7^{2}=49$.",
  r"$b^{2}=(4\sqrt3)^{2}=16\cdot3=48$.",
  r"$c^{2}=(5\sqrt2)^{2}=25\cdot2=50$.",
  r"Tartiblaymiz: $48<49<50$.",
  r"Demak $b<a<c$."],
 3283: [
  r"Asoslarni tenglashtiramiz -- $4$ ni $2$ ning darajasi sifatida "
  r"yozamiz.",
  r"$b=4^{25}=(2^{2})^{25}=2^{50}$.",
  r"Endi $a=2^{49}$ va $b=2^{50}$ -- asoslar bir xil.",
  r"Asos $1$ dan katta bo'lganda ko'rsatkichi kattasi katta: "
  r"$49<50$ $\Rightarrow$ $a<b$.",
  r"Nisbati: $b:a=2^{50}:2^{49}=2^{50-49}=2$.",
  r"Javob: $a<b$, $b:a=2$."],
 3280: [
  r"Asoslar ($5$ va $23$) har xil, ko'rsatkichlar ($34$ va $17$) ham "
  r"har xil. Ko'rsatkichlarni tenglashtiramiz.",
  r"$34=2\cdot17$, shuning uchun $a$ ni $17$-daraja ko'rinishida "
  r"yozamiz.",
  r"$a=5^{34}=(5^{2})^{17}=25^{17}$.",
  r"Endi $25^{17}$ va $23^{17}$ -- ko'rsatkichlar teng.",
  r"Ko'rsatkichlar teng bo'lsa, asosi kattasi katta: $25>23$.",
  r"Demak $a>b$."],
 243: [
  r"$n^{200}<7^{300}$ tengsizlikda ko'rsatkichlar $200$ va $300$; "
  r"ularning EKUB i $100$.",
  r"$n^{200}=(n^{2})^{100}$.",
  r"$7^{300}=(7^{3})^{100}=343^{100}$.",
  r"Ko'rsatkichlar bir xil bo'lgani uchun asoslarni taqqoslash "
  r"kifoya: $n^{2}<343$.",
  r"$18^{2}=324<343$ -- mos keladi.",
  r"$19^{2}=361>343$ -- mos kelmaydi.",
  r"Eng katta natural yechim: $n=18$."],
 3297: [
  r"Barcha asoslarni $2$ ga keltiramiz: $8=2^{3}$, $16=2^{4}$, "
  r"$32=2^{5}$.",
  r"$a=8^{17}=(2^{3})^{17}=2^{51}$.",
  r"$b=16^{12}=(2^{4})^{12}=2^{48}$.",
  r"$c=32^{10}=(2^{5})^{10}=2^{50}$.",
  r"Asoslar bir xil -- ko'rsatkichlarni tartiblaymiz: $48<50<51$.",
  r"Demak $b<c<a$."],
 5589: [
  r"Har bir noma'lumni yaqin darajalar bilan chegaralaymiz.",
  r"$2^{a}=33$: $2^{5}=32<33$, demak $a>5$.",
  r"$3^{b}=80$: $3^{4}=81>80$, demak $b<4$.",
  r"$5^{c}=626$: $5^{4}=625<626$, demak $c>4$; ammo $626$ $625$ ga "
  r"juda yaqin, shuning uchun $c$ $4$ dan sal katta, ya'ni $c<5$.",
  r"Barchasini bitta qatorga yozamiz: $b<4<c<5<a$.",
  r"Demak $b<c<a$."],
 1535: [
  r"Uchala kasrda ham surat maxrajdan $4$ ga kam -- shuning uchun "
  r"birgacha to'ldirish usuli qulay.",
  r"$1-x=1-\dfrac{23}{27}=\dfrac{4}{27}$.",
  r"$1-y=1-\dfrac{33}{37}=\dfrac{4}{37}$.",
  r"$1-z=1-\dfrac{73}{77}=\dfrac{4}{77}$.",
  r"Suratlar bir xil ($4$), demak maxraji kattasi kichik: "
  r"$\dfrac{4}{77}<\dfrac{4}{37}<\dfrac{4}{27}$.",
  r"To'ldiruvchisi kichik bo'lgan kasr $1$ ga yaqinroq, ya'ni "
  r"kattaroq.",
  r"Demak $x<y<z$."],
 915: [
  r"$x$ butun va $x<1$; kasrlar ma'noga ega bo'lishi uchun "
  r"$x\neq0$, $x\neq\pm1$, ya'ni $x\leq-2$.",
  r"$x\leq-2$ bo'lganda $x<0$, $x-1<0$ va $x+1<0$ -- uchalasi ham "
  r"manfiy.",
  r"Demak A), B), C) variantlarda maxraj manfiy, kasrning o'zi ham "
  r"manfiy.",
  r"D) da maxraj $x^{2}>0$ -- manfiy sonning kvadrati doim musbat.",
  r"$\dfrac{9}{x^{2}}>0$ -- yagona musbat qiymat.",
  r"Musbat son har qanday manfiy sondan katta, shuning uchun eng "
  r"kattasi D)."],
 21828: [
  r"Uchala son ham musbat, shuning uchun kvadratlarini taqqoslaymiz.",
  r"$a^{2}=(2+\sqrt6)^{2}=4+4\sqrt6+6=10+4\sqrt6$.",
  r"$4\sqrt6=\sqrt{16\cdot6}=\sqrt{96}$, demak $a^{2}=10+\sqrt{96}$.",
  r"$b^{2}=(\sqrt3+\sqrt7)^{2}=3+2\sqrt{21}+7=10+\sqrt{84}$ "
  r"($2\sqrt{21}=\sqrt{4\cdot21}=\sqrt{84}$).",
  r"$c=\sqrt2+\sqrt8=\sqrt2+2\sqrt2=3\sqrt2$, demak "
  r"$c^{2}=9\cdot2=18=10+8=10+\sqrt{64}$.",
  r"Endi uchalasida ham $10$ bor -- faqat ildizlarni solishtiramiz: "
  r"$\sqrt{64}<\sqrt{84}<\sqrt{96}$.",
  r"Demak $c^{2}<b^{2}<a^{2}$; sonlar musbat bo'lgani uchun "
  r"$c<b<a$."],
}


def main():
    yol = ILDIZ / "materials/yechimlar/topic-177.json"
    y = json.loads(yol.read_text("utf-8"))
    for k, v in Y.items():
        y["yechimlar"][str(k)] = v
    yol.write_text(json.dumps(y, ensure_ascii=False, indent=1), "utf-8")
    print("yechimlar qo'shildi:", len(Y), "| jami:", len(y["yechimlar"]))


if __name__ == "__main__":
    main()
