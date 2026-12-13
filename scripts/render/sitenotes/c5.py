from tpl import *
from svg import *
import random
S = "TILE KI SAMAJH · SITE NOTES"; N = 9
slides = []

def block(x, porous, dark=False, w=360, h=220, y=160):
    f = '#3A3B3E' if dark else CR
    g = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{f}' stroke='{'#F3EEE6' if dark else CH}' stroke-width='3'/>"
    random.seed(x)
    if porous:
        for _ in range(60):
            g += f"<circle cx='{x+random.uniform(12,w-12):.0f}' cy='{y+random.uniform(12,h-12):.0f}' r='{random.uniform(4,10):.0f}' fill='{'#1D1E20' if dark else '#fff'}' stroke='{GR}' stroke-width='1.5'/>"
    return g
def drops(x, sink, c):
    g = ""
    for k in range(3):
        cx = x + 80 + k * 100
        if sink: g += f"<path d='M{cx} 130 q-14 22 0 30 q14 -8 0 -30 Z' fill='{c}'/>" + arrow(cx, 168, cx, 240, c, 3)
        else: g += f"<ellipse cx='{cx}' cy='150' rx='26' ry='12' fill='{c}'/>"
    return g
c = block(40, True, True) + drops(40, True, '#7FA6C9') + t(220, 430, 'PAANI PEETI HAI', 24, COL) + block(488, False, True) + drops(488, False, '#7FA6C9') + t(668, 430, 'PAANI UPAR', 24, COL)
slides.append(cover(S, "Har tile <em>ek jaisi</em> nahi hoti", "Tile kitna paani peeti hai, yahi asli farak.", svg(c), N, 420))

d = f"<rect x='60' y='240' width='768' height='40' rx='20' fill='{CR2}'/><rect x='60' y='240' width='120' height='40' rx='20' fill='{NV}'/><rect x='560' y='240' width='268' height='40' rx='20' fill='{CO}'/>"
d += t(60, 220, '0%', 24, CH, 'start') + t(828, 220, '10%+', 24, CH, 'end') + t(120, 340, 'VITRIFIED', 22, NV) + t(694, 340, 'POROUS CERAMIC', 22, CO)
d += t(444, 450, 'PAANI SOAKNA (WAZAN KA %)', 26)
slides.append(inner(S, 2, N, "ASLI FARAK", "Tile kitna <em>paani peeti</em>", "Tile apne wazan ka kitna % paani soakti hai, isi se uska group banta hai. Isi se adhesive bhi badalta hai.", svg(d)))

d = block(144, True, w=600, h=320, y=80) + t(444, 470, 'GROUP BIII: 10% SE ZYADA', 28, CO)
slides.append(inner(S, 3, N, "TYPE 1", "Porous ceramic: <em>10%+</em>", "Group BIII ki ceramic tile 10% se zyada paani soakti hai. Andar chhote-chhote pores hote hain.", svg(d)))

d = block(144, False, w=600, h=320, y=80) + f"<rect x='144' y='370' width='600' height='30' fill='#C9D3DC'/>" + t(444, 390, 'PEETH: CHIKNI, KAANCH JAISI', 18, NV)
d += t(444, 470, 'VITRIFIED: 0.5% YA KAM', 28, NV)
slides.append(inner(S, 4, N, "TYPE 2", "Vitrified: <em>0.5% ya kam</em>", "Vitrified / porcelain tile 0.5% ya usse kam paani soakti hai. Bahut ghani, par peeth chikni.", svg(d)))

def bond(x, porous):
    g = f"<rect x='{x}' y='120' width='380' height='110' fill='{CR}' stroke='{CH}' stroke-width='3'/><rect x='{x}' y='230' width='380' height='90' fill='{GR}'/>"
    if porous:
        g += "".join(f"<path d='M{x+30+k*40} 230 L{x+40+k*40} 200 L{x+50+k*40} 230' fill='{GR}'/>" for k in range(9))
    else:
        g += f"<rect x='{x}' y='222' width='380' height='8' fill='#C9D3DC'/><line x1='{x+20}' y1='240' x2='{x+360}' y2='240' stroke='{CO}' stroke-width='4' stroke-dasharray='10 8'/>"
    return g
d = bond(20, True) + tick(210, 70, s=1.2) + t(210, 380, 'CERAMIC: PORES MEIN PAKAD', 22, NV)
d += bond(488, False) + cross(678, 70, s=1.2) + t(678, 380, 'VITRIFIED: CEMENT FISAL JAATA', 22, CO)
slides.append(inner(S, 5, N, "ISLIYE", "Yahin cement <em>chook jaata</em>", "Cement pores mein ghus ke pakadta hai. Vitrified mein pores hi nahi, toh pakad nahi banti, tile baad mein chhod deti hai.", svg(d)))

d = f"<rect x='100' y='100' width='688' height='110' fill='{CR}' stroke='{CH}' stroke-width='3'/><rect x='100' y='210' width='688' height='8' fill='#C9D3DC'/><rect x='100' y='300' width='688' height='100' fill='{GR}'/>"
d += "".join(f"<path d='M{140+k*60} 300 Q{160+k*60} 260 {140+k*60} 218' stroke='{CO}' stroke-width='5' fill='none'/>" for k in range(11))
d += t(444, 470, 'POLYMER = CHIKNI SURFACE PAR BHI PAKAD', 24, CO) + t(444, 515, 'GHANI + BADI TILE = C2 (ZYADA PAKAD)', 22, NV)
slides.append(inner(S, 6, N, "HAL", "Polymer wala <em>adhesive</em> kyun", "Polymer chikni surface se bhi chipakta hai. Tile jitni ghani aur badi, utna zyada pakad wala (C2) adhesive.", svg(d)))

slides.append(product(S, 7, N, "SAVE KARO", "Kaunsi tile, <em>kaunsa bag</em>", "C2 = zyada pakad. T = slip nahi. E = zyada open time.",
    [("p10.png", 420, "P10 · C1T<br><i>FLOOR</i>"), ("p20.png", 420, "P20 · C1TE<br><i>DEEWAR</i>"), ("p40.png", 420, "P40 · C2TE<br><i>VITRIFIED</i>")]))

d = f"<rect x='120' y='180' width='420' height='300' fill='{CR}' stroke='{CH}' stroke-width='4'/><path d='M120 180 L200 120 L620 120 L540 180 Z' fill='{CR2}' stroke='{CH}' stroke-width='4'/><path d='M540 180 L620 120 L620 420 L540 480 Z' fill='{CR2}' stroke='{CH}' stroke-width='4'/>" + t(330, 340, 'TILE BOX', 26, GR)
d += f"<rect x='560' y='20' width='320' height='120' rx='24' fill='{NV}'/><path d='M600 140 L590 180 L640 140 Z' fill='{NV}'/>" + t(720, 72, 'KIS GROUP KI?', 22, '#fff') + t(720, 106, 'KITNA PAANI?', 22, '#fff')
slides.append(inner(S, 8, N, "DUKAAN PE", "Dukaan pe <em>yeh poochho</em>", "\"Yeh tile kis group ki hai, kitna paani soakti hai?\" Jawab ke hisaab se adhesive chuno, sirf design dekh ke nahi.", svg(d)))

slides.append(cta(S, "Tile kharidne wale <em>dost ko bhejo</em>", ["Ceramic: 10%+ paani", "Vitrified: 0.5% ya kam", "Cement vitrified pe chook jaata", "Polymer adhesive, badi tile C2", "Floor P10 · Deewar P20 · Vitrified P40"],
    "<div>Bhejo, <span>tile kharidne se pehle</span></div><div>↗</div>", N))
