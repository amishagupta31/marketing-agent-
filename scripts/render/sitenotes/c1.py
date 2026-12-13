from tpl import *
from svg import *
S = "BADI TILE · SITE NOTES"; N = 9

def section(voids=True, tilec=WH, line=CH, base=CR2, lab=GR):
    g = f"<rect x='24' y='410' width='840' height='110' fill='{base}'/>" + t(444, 478, 'BASE / SLAB', 24, lab)
    if voids:
        segs = [(24,150),(250,110),(440,170),(700,164)]; gaps = [(174,76),(360,80),(610,90)]
        g += "".join(f"<rect x='{x}' y='358' width='{w}' height='52' fill='{GR}'/>" for x, w in segs)
        g += "".join(f"<rect x='{x}' y='358' width='{w}' height='52' fill='none' stroke='{CO}' stroke-width='3' stroke-dasharray='8 6'/>" for x, w in gaps)
    else:
        g += f"<rect x='24' y='358' width='840' height='52' fill='{GR}'/>"
    g += f"<rect x='24' y='296' width='840' height='62' fill='{tilec}' stroke='{line}' stroke-width='4'/>" + t(444, 337, 'TILE', 24, lab)
    return g

slides = []
c = section(True, '#2A2B2E', '#F3EEE6', '#3A3B3E', '#8F8A82') + arrow(444, 60, 444, 280, COL, 6) + t(520, 120, 'WAZAN', 26, COL, 'start')
c += f"<path d='M398 296 L420 270 L406 246 L428 222' stroke='{COL}' stroke-width='5' fill='none'/>" + t(444, 556, 'KHAALI JAGAH = KHOKHLI TILE', 26, COL)
slides.append(cover(S, "2x4 tile <em>khokhli</em> kyun bajti hai?", "5 steps, poori pakad ke liye.", svg(c), N, 420))

d = section(True) + arrow(444, 40, 444, 280, CO, 6) + t(520, 110, 'WAZAN', 26, CO, 'start')
d += f"<path d='M398 296 L420 270 L406 246 L428 222' stroke='{CO}' stroke-width='5' fill='none'/>" + t(444, 556, 'NEECHE HAWA (VOID) = TOOTNE KA KHATRA', 24, CO)
slides.append(inner(S, 2, N, "PROBLEM", "Neeche <em>hawa</em> reh gayi", "Badi tile ke neeche khaali jagah reh jaaye, toh wazan padte hi tile khokhli bajti hai ya toot sakti hai.", svg(d)))

d = f"<path d='M10 330 Q160 300 260 360 Q380 430 520 340 Q680 300 878 345 L878 480 L10 480 Z' fill='{CR2}'/>"
d += f"<rect x='30' y='262' width='828' height='34' rx='5' fill='{CH}'/>" + t(444, 236, 'SEEDHA PATRA (STRAIGHT-EDGE)', 26)
d += f"<path d='M190 296 Q260 360 330 380 Q420 400 470 345 L470 296 Z' fill='{CO}' opacity='.6'/>" + t(330, 540, 'YEH GADDHA PEHLE BHARO', 26, CO)
slides.append(inner(S, 3, N, "STEP 1", "Base <em>seedhi</em> karo", "Floor ya deewar par seedha patra rakh ke dekho. Gaddhe pehle bharo. Tedhi base par badi tile poori nahi baithti.", svg(d)))

d = f"<rect x='10' y='300' width='410' height='90' fill='{CR2}'/>" + ribs(18, 416, 300, 40, 34, 10) + t(215, 440, 'A · BASE PAR', 26) + t(215, 474, 'NOTCH TROWEL', 26)
d += f"<rect x='468' y='200' width='410' height='160' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='468' y='336' width='410' height='30' fill='{GR}'/>" + t(673, 285, 'TILE (ULTI)', 24, GR)
d += t(673, 440, 'B · TILE KI PEETH', 26) + t(673, 474, 'PAR PATLI LAYER', 26) + t(444, 550, 'DONO TARAF = BACK-BUTTERING', 28, CO)
slides.append(inner(S, 4, N, "STEP 2", "Dono taraf <em>masala</em>", "Base par notch trowel se adhesive, aur tile ki peeth par bhi patli layer. Khaali jagah nahi bachegi.", svg(d)))

def lines(x, y, straight):
    if straight:
        return "".join(f"<line x1='{x}' y1='{y+i*36}' x2='{x+340}' y2='{y+i*36}' stroke='{GR}' stroke-width='16' stroke-linecap='round'/>" for i in range(9))
    return "".join(f"<circle cx='{x+60+(i%3)*110}' cy='{y+40+(i//3)*110}' r='46' fill='none' stroke='{GR}' stroke-width='14'/>" for i in range(9))
d = lines(30, 110, False) + cross(200, 50, s=1.3) + t(200, 470, 'GOL GHUMAAYA', 26, CO)
d += lines(520, 110, True) + tick(690, 50, s=1.3) + t(690, 470, 'SEEDHI, EK DISHA', 26, NV)
d += arrow(540, 520, 840, 520, CH, 5) + t(690, 556, 'TILE ACROSS KHISKAO', 22)
slides.append(inner(S, 5, N, "STEP 3", "Lines <em>ek hi disha</em>", "Trowel ki lines seedhi, ek direction mein, tile ki chhoti side ke parallel. Gol ghumao mat.", svg(d)))

def back(x, filled, lab):
    g = f"<rect x='{x}' y='60' width='400' height='380' rx='8' fill='{WH}' stroke='{CH}' stroke-width='4'/>"
    k = 0
    for r in range(6):
        for c in range(6):
            ok = k not in filled; k += 1
            if ok: g += f"<rect x='{x+16+c*62}' y='{76+r*58}' width='56' height='52' fill='{GR}'/>"
            else: g += f"<rect x='{x+16+c*62}' y='{76+r*58}' width='56' height='52' fill='#fff' stroke='{CO}' stroke-width='3' stroke-dasharray='6 5'/>"
    return g + t(x+200, 494, lab, 26, NV)
d = back(10, {3,10,17,22,28,33,35}, 'ANDAR: 80%+') + back(478, {14,29}, 'BATHROOM / BAHAR: 95%+')
d += t(444, 548, 'KHAALI DABBE = MASALA KAM', 24, CO)
slides.append(inner(S, 6, N, "STEP 4", "Ek tile <em>utha ke</em> dekho", "Shuru mein ek tile utha ke peeth dekho. Masala kam se kam itna lage:", svg(d), save=False))

def pattern(x0, frac):
    g = ""; w = 170; h = 56
    for r in range(4):
        sh = -(r * frac % 1) * w
        for c in range(4):
            x = x0 + sh + c * (w + 6)
            g += f"<rect x='{x:.0f}' y='{80+r*(h+6)}' width='{w}' height='{h}' fill='{WH}' stroke='{CH}' stroke-width='3'/>"
    return f"<clipPath id='c{x0}'><rect x='{x0}' y='70' width='400' height='270'/></clipPath><g clip-path='url(#c{x0})'>{g}</g>"
d = pattern(10, .5) + cross(210, 400, s=1.2) + t(210, 470, '50% SHIFT', 26, CO) + t(210, 504, 'KINARE OONCHE', 22, CO)
d += pattern(478, 1/3) + tick(678, 400, s=1.2) + t(678, 470, 'MAX 33% SHIFT', 26, NV) + t(678, 504, 'SAPAAT FLOOR', 22, NV)
slides.append(inner(S, 7, N, "STEP 5", "Aadha nahi, <em>ek-tihai</em>", "Lambi tile brick pattern mein? 50% nahi, max 33% shift. Kinare oonche-neeche (lippage) kam honge.", svg(d)))

slides.append(product(S, 8, N, "SAHI BAG", "Badi tile, <em>sahi bag</em>", "C2TE = zyada pakad, slip nahi, zyada open time. Large format aur flexible kaam: C2TES1.",
    [("p40.png", 480, "PURE SET P40<br><i>C2TE · VITRIFIED</i>"), ("is100.png", 480, "PURE SET IS100<br><i>C2TES1 · LARGE FORMAT</i>")]))

slides.append(cta(S, "Agli badi tile site ke liye <em>save karo</em>", ["Base seedhi", "Dono taraf masala", "Seedhi lines, ek disha", "Ek tile utha ke check: 80% / 95%", "Lambi tile: max 33% shift"],
    "<div>Save karo, <span>site pe kaam aayega</span></div><div>↗</div>", N))
