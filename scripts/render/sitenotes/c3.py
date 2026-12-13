from tpl import *
from svg import *
S = "BAHAR KI TILE · SITE NOTES"; N = 9
slides = []

def sun(x, y, c):
    return f"<circle cx='{x}' cy='{y}' r='40' fill='{c}'/>" + "".join(f"<line x1='{x}' y1='{y}' x2='{x+70*__import__('math').cos(k*0.785):.0f}' y2='{y+70*__import__('math').sin(k*0.785):.0f}' stroke='{c}' stroke-width='5' stroke-linecap='round' stroke-dasharray='0 48 30'/>" for k in range(8))

c = sun(700, 110, COL) + f"<rect x='40' y='430' width='808' height='70' fill='#3A3B3E'/>"
c += f"<rect x='40' y='390' width='300' height='40' fill='#2A2B2E' stroke='#F3EEE6' stroke-width='3'/><rect x='548' y='390' width='300' height='40' fill='#2A2B2E' stroke='#F3EEE6' stroke-width='3'/>"
c += f"<path d='M340 430 L444 330 L548 430' fill='none' stroke='{COL}' stroke-width='8' stroke-linejoin='round'/>" + t(444, 300, 'TENTING', 26, COL)
slides.append(cover(S, "Garmi mein tile <em>kyun uth</em> jaati?", "Terrace aur balcony ki 4 galtiyan.", svg(c), N, 420))

d = sun(160, 120, CO) + f"<circle cx='730' cy='120' r='40' fill='{NV}'/><circle cx='748' cy='105' r='38' fill='#F5F0E8'/>"
d += "".join(f"<rect x='{70+i*150}' y='300' width='140' height='60' fill='{WH}' stroke='{CH}' stroke-width='3'/>" for i in range(5))
d += arrow(300, 250, 120, 250, CO, 5) + arrow(300, 250, 480, 250, CO, 5) + t(300, 225, 'DIN: PHAILTI', 24, CO)
d += arrow(780, 420, 700, 420, NV, 5) + arrow(560, 420, 640, 420, NV, 5) + t(670, 470, 'RAAT: SIKUDTI', 24, NV)
slides.append(inner(S, 2, N, "SAMJHO", "Dhoop mein tile <em>phailti</em> hai", "Din mein garam hoke tile thoda phailti hai, raat ko sikudti hai. Jagah na mile toh tile uthti hai ya crack hoti hai.", svg(d)))

def row(y, gap):
    return "".join(f"<rect x='{60+i*(150+gap)}' y='{y}' width='150' height='70' fill='{WH}' stroke='{CH}' stroke-width='3'/>" for i in range(5))
d = row(110, 0) + cross(820, 145) + t(444, 230, 'TILE SE TILE CHIPKA KE (BUTT JOINT)', 22, CO)
d += row(340, 14) + tick(820, 375) + t(444, 460, 'HAR TILE KE BEECH JOINT', 22, NV)
slides.append(inner(S, 3, N, "GALTI 1", "Joint <em>bina</em> tile", "Tile se tile chipka ke lagana = phailne ki jagah zero. Har tile ke beech joint zaroor chhodo.", svg(d)))

d = f"<rect x='80' y='30' width='728' height='440' fill='{WH}' stroke='{CH}' stroke-width='4'/>"
d += "".join(f"<line x1='{80+k*45.5}' y1='30' x2='{80+k*45.5}' y2='470' stroke='{CR2}' stroke-width='2'/>" for k in range(1, 16))
d += "".join(f"<line x1='80' y1='{30+k*44}' x2='808' y2='{30+k*44}' stroke='{CR2}' stroke-width='2'/>" for k in range(1, 10))
d += f"<line x1='444' y1='30' x2='444' y2='470' stroke='{CO}' stroke-width='9'/><line x1='80' y1='250' x2='808' y2='250' stroke='{CO}' stroke-width='9'/><rect x='86' y='36' width='716' height='428' fill='none' stroke='{CO}' stroke-width='6' stroke-dasharray='14 8'/>"
d += t(444, 530, 'HAR 2.4–3.6 M PAR + DEEWAR KE KINARE', 24, CO)
slides.append(inner(S, 4, N, "GALTI 2", "Movement joint <em>nahi</em>", "Bahar har 2.4–3.6 m (8–12 foot) par aur deewar ke kinare movement joint. Usme grout nahi, flexible sealant.", svg(d)))

d = f"<rect x='40' y='30' width='808' height='440' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='40' y='30' width='20' height='200' fill='#7FA6C9'/>" + t(150, 140, 'BADA SHEESHA', 20, NV, 'start')
d += f"<path d='M60 40 L520 250 L520 470 L60 470 Z' fill='{COL}' opacity='.28'/>" + t(300, 400, 'DHOOP WALA HISSA', 22, CO)
d += f"<line x1='560' y1='30' x2='560' y2='470' stroke='{CO}' stroke-width='9'/>" + t(700, 260, 'JOINT 3.6 M', 22, CO) + t(700, 292, 'KE ANDAR', 22, CO)
slides.append(inner(S, 5, N, "DHYAAN DO", "Andar dhoop? <em>Wahi rule</em>", "Bade sheeshe se dhoop padne wali andar ki floor par bhi movement joint 3.6 m (12 foot) ke andar rakho.", svg(d)))

def sec(x, voids):
    g = f"<rect x='{x}' y='300' width='380' height='60' fill='{CR2}'/>"
    if voids:
        g += "".join(f"<rect x='{x+a}' y='262' width='{w}' height='38' fill='{GR}'/>" for a, w in [(0,90),(140,80),(280,100)])
        g += "".join(f"<rect x='{x+a}' y='262' width='{w}' height='38' fill='#7FA6C9' opacity='.6'/>" for a, w in [(90,50),(220,60)])
    else:
        g += f"<rect x='{x}' y='262' width='380' height='38' fill='{GR}'/>"
    return g + f"<rect x='{x}' y='216' width='380' height='46' fill='{WH}' stroke='{CH}' stroke-width='3'/>"
d = sec(20, True) + cross(210, 150, s=1.2) + t(210, 420, 'KHAALI JAGAH MEIN PAANI', 22, CO)
d += sec(488, False) + tick(678, 150, s=1.2) + t(678, 420, 'POORA MASALA: 95%', 22, NV) + t(444, 510, 'BASE + TILE DONO PAR MASALA', 24)
slides.append(inner(S, 6, N, "GALTI 3 · SAVE KARO", "Neeche <em>hawa</em>", "Bahar 95% coverage chahiye. Khaali jagah mein paani bharta hai, bond kamzor hota hai.", svg(d)))

d = f"<path d='M60 330 Q444 250 828 330 L828 380 Q444 300 60 380 Z' fill='{GR}'/><path d='M60 280 Q444 200 828 280 L828 330 Q444 250 60 330 Z' fill='{WH}' stroke='{CH}' stroke-width='3'/>"
d += f"<rect x='60' y='400' width='768' height='60' fill='{CR2}'/>" + t(444, 160, 'S1 = FLEXIBLE · S2 = ZYADA FLEXIBLE', 24, CO) + t(444, 520, 'ADHESIVE TILE KE SAATH JHUKTA HAI, TOOTTA NAHI', 22)
slides.append(inner(S, 7, N, "GALTI 4", "Sakht <em>adhesive</em>", "Dhoop wali jagah ko flexible adhesive chahiye: code mein S1 (flexible) ya S2 (zyada flexible).", svg(d)))

slides.append(product(S, 8, N, "SAHI BAG", "Bahar ke liye <em>sahi bag</em>", "C2TES1 = zyada pakad, slip nahi, zyada open time, flexible. Facade, pool, bhaari slab: Pure Flex Ultra (C2TES2).",
    [("p100.png", 500, "PURE FLEX P100<br><i>C2TES1 · BAHAR · FLEXIBLE</i>")]))

slides.append(cta(S, "Aapki tile <em>kabhi uthi?</em>", ["Har tile ke beech joint", "Har 2.4–3.6 m movement joint", "Movement joint mein sealant", "Bahar 95% masala", "Flexible S1 / S2 adhesive"],
    "<div>Comment karo: <span>HAAN</span> ya <span>NAHI</span></div><div>↗</div>", N))
