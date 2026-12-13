from tpl import *
from svg import *
S = "BATHROOM · SITE NOTES"; N = 9
PE = "/home/claude/cr/assets2/purepoxy_t.png"
slides = []

# cover: exploded layers
def layers(dark):
    lc = '#F3EEE6' if dark else CH; ac = COL if dark else CO
    labs = [("TILE", 70, '#3A3B3E' if dark else WH), ("ADHESIVE", 160, '#55524D' if dark else GR), ("PAANI TEST", 250, '#2E4A6B'), ("WATERPROOF · 2 COAT", 340, ac), ("SLAB + SLOPE", 430, '#4A4844' if dark else CR2)]
    g = ""
    for name, y, f in labs:
        g += f"<path d='M140 {y} L640 {y} L760 {y+50} L260 {y+50} Z' fill='{f}' stroke='{lc}' stroke-width='2.5' opacity='.95'/>"
        g += t(780, y+34, name, 22, lc, 'start')
    return g
slides.append(cover(S, "Tile se pehle <em>yeh 6 kaam</em>", "Bathroom ki seelan rokne ka sahi order.", svg(f"<g transform='translate(-110,0)'>{layers(True)}</g>"), N, 420))

d = (f"<path d='M120 120 L120 470 L780 470' fill='none' stroke='{CH}' stroke-width='5'/><path d='M120 470 L300 360 L780 360' fill='none' stroke='{GR}' stroke-width='3'/>"
     f"<line x1='120' y1='120' x2='300' y2='40' stroke='{GR}' stroke-width='3'/><line x1='300' y1='40' x2='300' y2='360' stroke='{GR}' stroke-width='3'/>"
     f"<rect x='560' y='120' width='26' height='240' fill='{GR}'/><ellipse cx='480' cy='430' rx='54' ry='18' fill='none' stroke='{CH}' stroke-width='4'/>")
for (x, y, l) in [(210, 420, 'KONA'), (573, 330, 'PIPE'), (480, 430, 'DRAIN')]:
    d += f"<circle cx='{x}' cy='{y}' r='22' fill='{CO}' opacity='.9'/><circle cx='{x}' cy='{y}' r='40' fill='none' stroke='{CO}' stroke-width='3'/>"
d += t(210, 525, 'FLOOR-DEEWAR KONA', 22, CO) + t(640, 250, 'PIPE', 24, CO, 'start') + t(560, 525, 'DRAIN', 22, CO)
slides.append(inner(S, 2, N, "SAMJHO", "Leak <em>kahan se</em> hota hai?", "Aksar floor-deewar ke kone, pipe ke aas-paas aur drain ke paas se. Tile ke upar se dikhta nahi.", svg(d)))

d = f"<path d='M40 300 L760 380 L760 440 L40 440 Z' fill='{CR2}'/><rect x='760' y='380' width='90' height='60' fill='{CH}'/>" + t(805, 480, 'DRAIN', 22)
d += arrow(120, 270, 700, 340, NV, 5) + t(400, 250, 'PAANI DRAIN KI TARAF', 26, NV)
d += t(300, 520, 'SAFAI: DHOOL, TEL, DHEELA PLASTER HATAO', 22, CO)
slides.append(inner(S, 3, N, "KAAM 1", "Safai aur <em>slope</em>", "Dhool, tel, dheela plaster hatao. Floor ka slope drain (jaali) ki taraf rakho, taaki paani kahin ruke nahi.", svg(d)))

d = (f"<path d='M60 60 L60 440 L420 440' fill='none' stroke='{CH}' stroke-width='6'/><path d='M60 360 Q60 440 140 440' fill='none' stroke='{CO}' stroke-width='16' opacity='.85'/>" + t(240, 510, 'KONA GOL + TAPE/MESH', 24, CO)
     + f"<rect x='520' y='120' width='60' height='320' fill='{GR}'/><rect x='490' y='360' width='120' height='34' rx='8' fill='{CO}'/><line x1='460' y1='440' x2='860' y2='440' stroke='{CH}' stroke-width='6'/>" + t(660, 510, 'PIPE KE CHAARON TARAF SEAL', 24, CO))
slides.append(inner(S, 4, N, "KAAM 2", "Kone aur <em>pipe</em> pehle", "Floor-deewar ke kone gol karo ya tape/mesh lagao. Pipe aur drain ke chaaron taraf seal karo.", svg(d)))

d = ""
for i in range(8): d += f"<line x1='{60+i*44}' y1='80' x2='{60+i*44}' y2='380' stroke='{CO}' stroke-width='18' opacity='.55' stroke-linecap='round'/>"
d += t(214, 440, 'COAT 1', 26, CO)
for i in range(7): d += f"<line x1='500' y1='{80+i*48}' x2='840' y2='{80+i*48}' stroke='{NV}' stroke-width='18' opacity='.55' stroke-linecap='round'/>"
d += t(670, 440, 'COAT 2: CROSS', 26, NV) + t(444, 530, 'DEEWAR PAR KAM SE KAM 1 FOOT (300 MM) UPAR', 22)
slides.append(inner(S, 5, N, "KAAM 3", "Kam se kam <em>do coat</em>", "Pehla coat sookhne do, doosra cross direction mein. Poora floor, aur deewar par kam se kam 1 foot upar.", svg(d)))

d = f"<rect x='160' y='20' width='560' height='460' fill='{WH}' stroke='{CH}' stroke-width='4'/><rect x='160' y='90' width='300' height='390' fill='{CO}' opacity='.28'/><rect x='460' y='420' width='260' height='60' fill='{CO}' opacity='.28'/>"
d += f"<circle cx='310' cy='70' r='18' fill='{GR}'/>" + "".join(f"<line x1='{300+k*8}' y1='90' x2='{280+k*14}' y2='170' stroke='{GR}' stroke-width='3'/>" for k in range(4))
d += arrow(770, 470, 770, 90, CH, 4) + t(790, 290, '1800 MM', 26, CO, 'start') + t(790, 322, '(~6 FOOT)', 22, CO, 'start') + t(590, 410, '300 MM', 22, CH)
d += t(310, 300, 'SHOWER', 26, CO) + t(310, 332, 'ZONE', 26, CO) + t(444, 540, 'BAAKI DEEWAR: 1 FOOT', 22, GR)
slides.append(inner(S, 6, N, "KAAM 4", "Shower deewar: <em>6 foot</em>", "Jahan shower ka paani girta hai, wahan deewar par waterproofing 1800 mm (lagbhag 6 foot) tak le jao.", svg(d)))

d = f"<rect x='60' y='120' width='560' height='200' fill='none' stroke='{CH}' stroke-width='5'/><rect x='63' y='250' width='554' height='67' fill='#7FA6C9' opacity='.45'/><line x1='63' y1='250' x2='617' y2='250' stroke='{NV}' stroke-width='3'/>"
d += t(340, 236, '~2 INCH PAANI', 24, NV) + f"<rect x='290' y='318' width='100' height='14' fill='{CH}'/>" + t(340, 360, 'DRAIN BAND', 20)
d += f"<line x1='40' y1='430' x2='640' y2='430' stroke='{GR}' stroke-width='4'/>" + t(340, 470, 'NEECHE KI CHHAT: SOOKHI?', 24, CO)
d += f"<circle cx='760' cy='220' r='100' fill='none' stroke='{CH}' stroke-width='6'/><line x1='760' y1='220' x2='760' y2='150' stroke='{CH}' stroke-width='6'/><line x1='760' y1='220' x2='812' y2='248' stroke='{CO}' stroke-width='6'/>" + t(760, 370, '24 GHANTE', 30, CO)
slides.append(inner(S, 7, N, "KAAM 5 · SAVE KARO", "Paani bhar ke <em>test</em>", "Coating sookhne ke baad drain band, lagbhag 2 inch paani, kam se kam 24 ghante. Neeche ki chhat check karo.", svg(d)))

slides.append(product(S, 8, N, "KAAM 6", "Test pass, <em>phir tile</em>", "Coating ko tod-phod se bachao. Deewar tile: Pure Tile P20 (C1TE). Gile area ke joint: epoxy grout.",
    [("p20.png", 470, "PURE TILE P20<br><i>C1TE · DEEWAR</i>"), (PE, 330, "PUREPOXY HG 1200<br><i>EPOXY GROUT</i>")]))

slides.append(cta(S, "Ghar bana rahe <em>dost ko bhejo</em>", ["Safai + drain ki taraf slope", "Kone aur pipe pehle seal", "Kam se kam 2 coat", "Shower deewar 6 foot tak", "24 ghante paani test", "Test pass, phir tile"],
    "<div>Bhejo, <span>tile lagne se pehle</span></div><div>↗</div>", N))
