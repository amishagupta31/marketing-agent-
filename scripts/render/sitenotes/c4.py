from tpl import *
from svg import *
S = "TILE JOINT · SITE NOTES"; N = 9
slides = []

c = f"<rect x='60' y='120' width='370' height='300' fill='#2A2B2E' stroke='#F3EEE6' stroke-width='3'/><rect x='458' y='120' width='370' height='300' fill='#2A2B2E' stroke='#F3EEE6' stroke-width='3'/>"
c += f"<path d='M430 240 L458 240 L458 260 L430 260 Z' fill='{COL}'/><path d='M444 222 L444 278' stroke='{COL}' stroke-width='3'/>" + arrow(380, 470, 430, 470, COL, 4) + arrow(508, 470, 458, 470, COL, 4) + t(444, 530, 'KITNA GAP?', 28, COL)
slides.append(cover(S, "Tile joint: <em>kitni jagah</em> chhodein?", "1 mm ka farak, saalon ka kaam.", svg(c), N, 420))

def row(y, gap, crack=False):
    g = "".join(f"<rect x='{60+i*(150+gap)}' y='{y}' width='150' height='80' fill='{WH}' stroke='{CH}' stroke-width='3'/>" for i in range(5))
    if crack: g += f"<path d='M290 {y} L300 {y+30} L288 {y+50} L298 {y+80}' stroke='{CO}' stroke-width='4' fill='none'/>"
    return g
d = row(100, 0, True) + cross(830, 140) + t(444, 230, 'BUTT JOINT = CRACK YA UTHAAV', 22, CO) + row(330, 14) + tick(830, 370) + t(444, 460, 'JOINT KE SAATH', 22, NV)
slides.append(inner(S, 2, N, "PEHLI BAAT", "Joint-less floor = <em>khatra</em>", "Tile se tile chipka ke lagana galat hai. Tile phailti-sikudti hai; jagah na mile toh crack ya uthaav.", svg(d)))

d = f"<rect x='80' y='120' width='330' height='260' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='478' y='120' width='330' height='260' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='410' y='120' width='68' height='260' fill='{GR}'/>"
d += arrow(380, 440, 410, 440, CO, 4) + arrow(508, 440, 478, 440, CO, 4) + t(444, 500, 'KAM SE KAM 2 MM', 30, CO) + t(444, 540, '(RECTIFIED TILE MEIN BHI)', 22)
slides.append(inner(S, 3, N, "NIYAM 1", "Kam se kam <em>2 mm</em>", "Aam rule: joint kam se kam 2 mm, rectified tile mein bhi. Tile ke size mein jitna farak, joint utna chauda.", svg(d)))

d = f"<rect x='80' y='100' width='300' height='300' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='508' y='100' width='310' height='310' fill='{WH}' stroke='{CH}' stroke-width='4'/>"
d += t(230, 260, '600', 34) + t(663, 265, '601', 34) + t(444, 470, '1 MM FARAK  →  3 MM JOINT', 30, CO) + t(444, 520, 'FARAK × 3 = JOINT', 24, NV)
slides.append(inner(S, 4, N, "NIYAM 2 · SAVE KARO", "<em>3 guna</em> wala rule", "Ek dabbe ki tiles naap lo. Size mein jitna farak, joint us farak ka kam se kam 3 guna.", svg(d)))

def sec(x, ok):
    g = f"<rect x='{x}' y='170' width='160' height='120' fill='{WH}' stroke='{CH}' stroke-width='3'/><rect x='{x+220}' y='170' width='160' height='120' fill='{WH}' stroke='{CH}' stroke-width='3'/><rect x='{x}' y='290' width='380' height='60' fill='{CR2}'/>"
    if ok: g += f"<rect x='{x+160}' y='250' width='60' height='40' fill='{GR}'/>" + f"<line x1='{x+150}' y1='170' x2='{x+150}' y2='250' stroke='{NV}' stroke-width='3'/>"
    else: g += f"<rect x='{x+160}' y='190' width='60' height='100' fill='{GR}'/>"
    return g
d = sec(20, False) + cross(210, 100, s=1.2) + t(210, 410, 'ADHESIVE JOINT MEIN BHARA', 22, CO)
d += sec(488, True) + tick(678, 100, s=1.2) + t(678, 410, '2/3 GEHRA SAAF', 22, NV) + t(444, 500, 'GEHRAI ALAG = GROUT KA RANG DHABBEDAR', 22)
slides.append(inner(S, 5, N, "NIYAM 3", "Joint saaf, <em>2/3 gehra</em>", "Grout se pehle joint se adhesive nikaalo, tile ki motai ka 2/3 gehra.", svg(d)))

d = f"<circle cx='444' cy='240' r='170' fill='{WH}' stroke='{CH}' stroke-width='8'/><line x1='444' y1='240' x2='444' y2='120' stroke='{CH}' stroke-width='8' stroke-linecap='round'/><line x1='444' y1='240' x2='530' y2='290' stroke='{CO}' stroke-width='8' stroke-linecap='round'/>"
d += t(444, 480, 'KAM SE KAM 24 GHANTE', 32, CO) + t(444, 525, 'YA BAG PAR LIKHA TIME', 24)
slides.append(inner(S, 6, N, "NIYAM 4", "Grout mein <em>jaldi nahi</em>", "Normal adhesive par grout kam se kam 24 ghante baad, ya bag par likhe time ke baad. Jaldi kiya toh tile khisak sakti hai.", svg(d)))

d = f"<path d='M200 40 L200 400 L760 400' fill='none' stroke='{CH}' stroke-width='6'/><rect x='206' y='40' width='60' height='354' fill='{WH}' stroke='{CH}' stroke-width='3'/><rect x='206' y='330' width='554' height='64' fill='{WH}' stroke='{CH}' stroke-width='3'/>"
d += f"<path d='M266 330 Q290 330 290 310 L266 310 Z' fill='{CO}'/><circle cx='270' cy='326' r='40' fill='none' stroke='{CO}' stroke-width='3'/>" + t(330, 290, 'KONA: FLEXIBLE SEALANT', 22, CO, 'start')
d += "".join(f"<rect x='{360+k*130}' y='330' width='8' height='64' fill='{GR}'/>" for k in range(3)) + t(520, 460, 'BEECH KE JOINT: GROUT', 22, GR)
slides.append(inner(S, 7, N, "NIYAM 5", "Har joint <em>grout ka nahi</em>", "Deewar-floor jod, kone aur movement joint mein sakht grout nahi, flexible sealant bharo. Wahan grout tootta hai.", svg(d)))

d = f"<rect x='40' y='60' width='808' height='120' rx='14' fill='{WH}' stroke='{CH}' stroke-width='3'/>" + t(90, 135, 'CG2', 40, NV, 'start') + t(230, 135, 'BEHTAR CEMENT GROUT', 26, CH, 'start')
d += f"<rect x='40' y='200' width='808' height='120' rx='14' fill='{WH}' stroke='{CH}' stroke-width='3'/>" + t(90, 275, 'W', 40, CO, 'start') + t(230, 275, 'KAM PAANI SOAKTA', 26, CH, 'start')
d += f"<rect x='40' y='340' width='808' height='120' rx='14' fill='{WH}' stroke='{CH}' stroke-width='3'/>" + t(90, 415, 'A', 40, CO, 'start') + t(230, 415, 'GHISAAI JHELTA', 26, CH, 'start')
d += t(444, 530, 'PURECRETE 400 · 3 MM TAK KE JOINT · 20+ RANG', 22, NV)
slides.append(inner(S, 8, N, "SAHI GROUT", "3 mm tak: <em>Purecrete 400</em>", "Polymer cement grout, CG2 WA = kam paani soakta, ghisaai jhelta. Saath mein Grout Admix milao.", svg(d)))

slides.append(cta(S, "Aap kitna joint <em>chhodte ho?</em>", ["Butt joint kabhi nahi", "Kam se kam 2 mm", "Size ke farak ka 3 guna", "Joint 2/3 gehra saaf", "Grout 24 ghante baad", "Kone mein sealant"],
    "<div>Comment: <span>1 mm / 2 mm / 3 mm+</span></div><div>↗</div>", N))
