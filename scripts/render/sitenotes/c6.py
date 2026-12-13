from tpl import *
from svg import *
S = "MASALA GHOLNA · SITE NOTES"; N = 9
slides = []

def bucket(x, y, s=1.0, fill=GR, line=CH):
    return (f"<g transform='translate({x},{y}) scale({s})'><path d='M-110 0 L-90 220 L90 220 L110 0 Z' fill='{CR}' stroke='{line}' stroke-width='5'/>"
            f"<path d='M-102 60 L-92 210 L92 210 L102 60 Z' fill='{fill}'/><path d='M-110 0 Q0 -60 110 0' fill='none' stroke='{line}' stroke-width='4'/></g>")
def mug(x, y, c):
    return f"<g transform='translate({x},{y}) rotate(35)'><rect x='-40' y='-50' width='80' height='100' rx='10' fill='#F3EEE6' stroke='{c}' stroke-width='4'/><path d='M40 -20 q30 0 30 25 q0 25 -30 25' fill='none' stroke='{c}' stroke-width='4'/></g>"
c = bucket(444, 230, 1.2, '#55524D', '#F3EEE6') + mug(620, 150, '#F3EEE6') + "".join(f"<path d='M{560+k*8} 200 q-6 30 -10 60' stroke='#7FA6C9' stroke-width='4' fill='none'/>" for k in range(3))
c += cross(300, 180, COL, 1.4) + t(444, 540, 'BAAD MEIN PAANI = PAKAD KAMZOR', 24, COL)
slides.append(cover(S, "Baad mein paani daala? <em>Masala kamzor!</em>", "Adhesive gholne ke 5 niyam.", svg(c), N, 530))

d = bucket(220, 120, 1.0) + t(220, 420, 'SAHI BAG', 24, NV) + t(444, 240, '+', 60, CH) + bucket(668, 120, 1.0, CO) + t(668, 420, 'GALAT TARIKA', 24, CO) + t(444, 510, '= KAMZOR PAKAD', 30, CO)
slides.append(inner(S, 2, N, "SAMJHO", "Bag sahi, <em>tarika galat</em>", "Achha adhesive bhi galat gholne se kamzor ho jaata hai. Yeh 5 niyam har tile mistri ke liye.", svg(d)))

d = bucket(220, 140, 1.0, '#7FA6C9') + t(220, 440, '1 · PEHLE PAANI', 24, NV) + arrow(360, 260, 520, 260, CH, 5)
d += bucket(668, 140, 1.0, GR) + t(668, 440, '2 · PHIR POWDER', 24, NV) + t(444, 520, 'PAANI UTNA HI JITNA BAG PAR LIKHA', 22, CO)
slides.append(inner(S, 3, N, "NIYAM 1", "Pehle paani, <em>phir powder</em>", "Saaf balti mein pehle saaf paani, phir dheere powder. Paani utna hi jitna bag par likha hai, andaaze se nahi.", svg(d)))

def mixer(x, ok):
    return (f"<rect x='{x-24}' y='40' width='48' height='120' rx='10' fill='{CH}'/><line x1='{x}' y1='160' x2='{x}' y2='330' stroke='{CH}' stroke-width='8'/>"
            f"<path d='M{x-50} 330 q50 -40 100 0 q-50 40 -100 0' fill='none' stroke='{CH}' stroke-width='6'/>") + (tick(x+120, 80) if ok else cross(x+120, 80))
d = mixer(220, True) + t(220, 420, 'DHEEMI SPEED + PADDLE', 22, NV) + mixer(640, False) + t(640, 420, 'TEZ DRILL = HAWA BHARTI', 22, CO)
slides.append(inner(S, 4, N, "NIYAM 2", "Dheemi speed se <em>ghumao</em>", "Kam speed wala mixer aur paddle use karo. Tez drill masale mein hawa bhar deti hai.", svg(d)))

d = bucket(150, 150, .8) + t(150, 420, 'MILAO', 24) + f"<circle cx='444' cy='250' r='100' fill='{WH}' stroke='{CH}' stroke-width='6'/><line x1='444' y1='250' x2='444' y2='180' stroke='{CH}' stroke-width='6'/><line x1='444' y1='250' x2='490' y2='270' stroke='{CO}' stroke-width='6'/>" + t(444, 420, 'RUKO', 24, CO)
d += bucket(738, 150, .8) + t(738, 420, 'PHIR MILAO', 24) + t(444, 510, 'KITNA RUKNA: BAG PAR LIKHA TIME', 22, NV)
slides.append(inner(S, 5, N, "NIYAM 3", "Thoda ruko, <em>phir milao</em>", "Gholne ke baad masala kuch minute chhod do, phir ek baar aur milao. Polymer poora ghul jaata hai.", svg(d)))

d = bucket(260, 130, 1.0) + mug(420, 90, CO) + cross(260, 70, s=1.3) + t(260, 430, 'UPAR SE PAANI: NAHI', 24, CO)
d += arrow(450, 260, 560, 260, CH, 5) + bucket(690, 130, 1.0, NV) + t(690, 430, 'NAYA MASALA BANAO', 24, NV)
slides.append(inner(S, 6, N, "NIYAM 4", "Baad mein paani: <em>kabhi nahi</em>", "Masala gaadha lage toh bhi upar se paani mat daalo. Pakad kaafi kam ho jaati hai.", svg(d)))

def finger(x, sticky):
    g = f"<rect x='{x-160}' y='300' width='320' height='70' fill='{GR}'/>"
    if not sticky: g += f"<rect x='{x-160}' y='292' width='320' height='12' fill='#C7C0B5'/>"
    g += f"<path d='M{x-30} 60 L{x-30} 250 Q{x-30} 290 {x} 290 Q{x+30} 290 {x+30} 250 L{x+30} 60' fill='#E8C4A6' stroke='{CH}' stroke-width='4'/>"
    if sticky: g += f"<ellipse cx='{x}' cy='284' rx='26' ry='10' fill='{GR}'/>"
    return g
d = finger(220, True) + tick(340, 90) + t(220, 430, 'UNGLI PE LAGA = TILE LAGAO', 22, NV)
d += finger(668, False) + cross(788, 90) + t(668, 430, 'PARAT BANI = KHURACHO', 22, CO)
slides.append(inner(S, 7, N, "NIYAM 5", "<em>Ungli</em> wala test", "Phailaaye masale ko ungli se chhuo. Ungli pe lage = tile lagao. Na lage, upar parat bani = khurach ke naya masala.", svg(d)))

slides.append(product(S, 8, N, "SAVE KARO", "Utna phailao <em>jitna dhak sako</em>", "Standard: normal adhesive kam se kam 20 min khula, 'E' wala 30 min. P20 aur P40 mein 'E' hai.",
    [("p20.png", 430, "P20 · C1TE<br><i>E = 30 MIN+</i>"), ("p40.png", 430, "P40 · C2TE<br><i>E = 30 MIN+</i>")]))

slides.append(cta(S, "Agle masale se <em>pehle kholna</em>", ["Pehle paani, phir powder", "Dheemi speed + paddle", "Ruko, phir milao", "Baad mein paani kabhi nahi", "Ungli test se open time"],
    "<div>Save karo, <span>site pe kaam aayega</span></div><div>↗</div>", N))
