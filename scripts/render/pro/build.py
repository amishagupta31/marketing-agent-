#!/usr/bin/env python3
"""GoMax Pro renderer: builds HTML pages and screenshots them with headless Chrome."""
import os, subprocess, sys
from PIL import Image

P = os.path.dirname(os.path.abspath(__file__))
SRC = P + '/src'
OUT = P
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800'
         '&family=Noto+Sans+Devanagari:wght@500;600;700&display=block" rel="stylesheet">')

BASE_CSS = """
:root{--navy:#1B3352;--ink:#0F2036;--paper:#F5F3EF;--coral:#E7947B;--grey:#8A93A0;--greyd:#5E6B7B}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)dpx;height:%(h)dpx;overflow:hidden}
body{font-family:'Manrope',sans-serif;-webkit-font-smoothing:antialiased;position:relative;background:var(--paper)}
.abs{position:absolute}
.bg{position:absolute;inset:0}
.logo{position:absolute;height:40px}
.handle{position:absolute;font-weight:600;font-size:24px;letter-spacing:.01em}
.label{font-weight:600;font-size:30px;letter-spacing:.005em;display:flex;align-items:center;gap:20px}
.label i{display:block;width:44px;height:3px;background:var(--coral)}
.title{font-weight:800;letter-spacing:-.035em;line-height:1.02}
.c{color:var(--coral)}
.hi{font-family:'Noto Sans Devanagari',sans-serif;letter-spacing:0}
"""


def shot(name, html, w, h):
    hp = f"{P}/html/{name}.html"
    os.makedirs(P + '/html', exist_ok=True)
    with open(hp, 'w') as f:
        f.write(html)
    png = f"{P}/html/{name}.png"
    subprocess.run([CHROME, '--headless=new', '--hide-scrollbars', '--disable-gpu',
                    f'--window-size={w},{h}', '--virtual-time-budget=4000',
                    f'--screenshot={png}', 'file://' + hp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(png).convert('RGB')
    assert im.size == (w, h), im.size
    return im


def page(w, h, css, body):
    return (f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}<style>"
            + BASE_CSS % {'w': w, 'h': h} + css + f"</style></head><body>{body}</body></html>")


# ---------------- Covers 1080x1920 ----------------
# Safe area for the 3:4 grid crop: y 240..1680. Margin 96 on all sides of that area.
M = 96
TOP = 240 + 88          # logo top
BOTTOM = 1680 - 88      # baseline area bottom of title block


def cover(name, kind, label, title_html, bg_html, extra_css=''):
    dark = kind in ('photo', 'navy')
    logo = 'logo_white.png' if dark else 'logo_navy.png'
    fg = '#FFFFFF' if dark else 'var(--navy)'
    lab = 'rgba(255,255,255,.78)' if dark else 'var(--greyd)'
    hcol = 'rgba(255,255,255,.72)' if dark else 'var(--grey)'
    css = f"""
    .bg{{position:absolute;inset:0}}
    .logo{{left:{M}px;top:{TOP}px}}
    .handle{{right:{M}px;top:{TOP+8}px;color:{hcol}}}
    .block{{position:absolute;left:{M}px;right:{M}px;bottom:{1920-BOTTOM}px}}
    .label{{color:{lab};margin-bottom:28px}}
    .title{{font-size:96px;color:{fg}}}
    """ + extra_css
    body = f"""{bg_html}
    <img class="logo" src="file://{SRC}/{logo}">
    <div class="handle">@_gomax_industries</div>
    <div class="block"><div class="label"><i></i>{label}</div><div class="title">{title_html}</div></div>"""
    im = shot(name, page(1080, 1920, css, body), 1080, 1920)
    im.save(f"{OUT}/{name}.jpg", quality=92)
    return im


def photo_bg(img, pos='center', size='cover', fade_top=0.45, fade_from=1020, extra=''):
    # gentle top shade for the logo, deeper shade only where the title sits
    return f"""<div class="bg" style="background:url('file://{SRC}/{img}') {pos}/{size} no-repeat #0F2036"></div>
    {extra}
    <div class="bg" style="background:linear-gradient(180deg,rgba(12,24,40,{fade_top}) 0px,rgba(12,24,40,{fade_top*0.8:.2f}) 400px,rgba(12,24,40,0) 700px)"></div>
    <div class="bg" style="background:linear-gradient(180deg,rgba(12,24,40,0) {fade_from}px,rgba(12,24,40,.62) 1300px,rgba(12,24,40,.86) 1520px,rgba(12,24,40,.94) 1920px)"></div>"""


def product_bg(items, navy=False, glow_y=820):
    if navy:
        base = f"background:radial-gradient(ellipse 760px 760px at 50% {glow_y}px,#28466F 0%,#1B3352 62%,#16294A 100%)"
    else:
        base = f"background:radial-gradient(ellipse 820px 820px at 50% {glow_y}px,#FFFFFF 0%,#F5F3EF 60%,#EEEBE5 100%)"
    shadow_col = 'rgba(0,0,0,.45)' if navy else 'rgba(27,51,82,.28)'
    html = f'<div class="bg" style="{base}"></div>'
    for it in items:  # (img, left, top, height, z)
        img, left, top, hgt, z = it
        im = Image.open(f"{SRC}/{img}")
        wdt = round(im.size[0] * hgt / im.size[1])
        # contact shadow: soft ellipse at the base
        html += (f'<div class="abs" style="left:{left - wdt*0.05}px;top:{top + hgt - 34}px;width:{wdt*1.1}px;height:60px;'
                 f'background:radial-gradient(ellipse at center,{shadow_col} 0%,rgba(0,0,0,0) 70%);filter:blur(6px);z-index:{z}"></div>')
        html += (f'<img class="abs" src="file://{SRC}/{img}" style="left:{left}px;top:{top}px;height:{hgt}px;z-index:{z};'
                 f'filter:drop-shadow(0 30px 40px rgba(15,32,54,{.45 if navy else .18}))">')
    return html


def bagw(img, h):
    im = Image.open(f"{SRC}/{img}")
    return round(im.size[0] * h / im.size[1])


def covers():
    out = {}
    # 1. Kaunsa: P10 / P20 / P40 lined up on paper
    h = 480; w10 = bagw('p10.png', h); w20 = bagw('p20.png', h); w40 = bagw('p40.png', h)
    gap = -24
    total = w10 + w20 + w40 + 2 * gap
    x0 = (1080 - total) / 2
    items = [('p10.png', x0, 640, h, 1), ('p40.png', x0 + w10 + w20 + 2 * gap, 640, h, 1),
             ('p20.png', x0 + w10 + gap - 6, 604, h + 36, 2)]
    out['2026-11-20-reel-kaunsa'] = cover('2026-11-20-reel-kaunsa_cover_v2', 'product', 'Kaunsa Adhesive · Episode 1',
          'Ek adhesive<br><span class="c">har kaam</span> ke liye?', product_bg(items))
    # 2. Galti Pakdo: the real bathroom frame
    gbg = photo_bg('galti.jpg', pos='-170px -600px', size='1440px auto', fade_top=0.0, fade_from=980,
                   extra='<div class="bg" style="background:linear-gradient(180deg,#1B3352 0px,#1B3352 230px,rgba(27,51,82,0) 600px)"></div>')
    out['2026-11-24-reel-galtipakdo'] = cover('2026-11-24-reel-galtipakdo_cover_v2', 'photo', 'Galti Pakdo · Episode 1',
          'Bathroom mein<br><span class="c">3</span> galtiyan', gbg)
    # 3. Pankha
    out['2026-11-24-reel-pankha'] = cover('2026-11-24-reel-pankha_cover_v2', 'photo', 'Trend · Pankha',
          'Pankha ghooma,<br>tum <span class="c">kaunse</span> ho?', photo_bg('pankha.jpg', fade_top=0.5, fade_from=920))
    # 4. Epoxy: real Purepoxy bucket on navy
    eh = 760; ew = bagw('purepoxy_w.png', eh)
    out['2026-11-26-reel-epoxy'] = cover('2026-11-26-reel-epoxy_cover_v2', 'navy', 'Explainer · Epoxy grout',
          'Tile saaf hai, joint<br><span class="c">kaale</span> kyun?',
          product_bg([('purepoxy_w.png', (1080 - ew) / 2, 470, eh, 1)], navy=True, glow_y=850))
    # 5. Test match: real P40 bag
    th = 800; tw = bagw('p40.png', th)
    out['2026-11-27-reel-testmatch'] = cover('2026-11-27-reel-testmatch_cover_v2', 'product', 'Kaunsa Adhesive · Episode 2',
          'Test match<br>wali <span class="c">tile</span>', product_bg([('p40.png', (1080 - tw) / 2, 462, th, 1)]))
    # 6. Tiku ji
    out['2026-11-27-reel-tiku1'] = cover('2026-11-27-reel-tiku1_cover_v2', 'photo', 'Tiku ji ka gyaan · Episode 1',
          'Ghar ka <span class="c">talented</span><br>member', photo_bg('tiku.jpg', fade_top=0.6, fade_from=880))
    return out


# ---------------- Samples ----------------
def samples():
    # P20 carousel slide 1, 1080x1350, paper
    h = 740; w = bagw('p20.png', h)
    css = """
    .logo{left:96px;top:96px}
    .handle{right:96px;top:104px;color:var(--grey)}
    .title{position:absolute;left:96px;top:236px;font-size:84px;color:var(--navy)}
    .sub{position:absolute;left:96px;bottom:96px;font-weight:600;font-size:30px;color:var(--greyd)}
    """
    body = product_bg([('p20.png', 1080 - 96 - w + 10, 1350 - 96 - h + 10, h, 1)], glow_y=900) + f"""
    <img class="logo" src="file://{SRC}/logo_navy.png"><div class="handle">@_gomax_industries</div>
    <div class="title">Main chipakta hoon.<br>Par <span class="c">chipku</span> nahi.</div>
    <div class="sub">Pure Tile P20 · C1TE</div>"""
    shot('sample_p20_s1', page(1080, 1350, css, body), 1080, 1350).save(f"{OUT}/sample_p20_s1.jpg", quality=92)

    # Dealer carousel slide 1, 1080x1350, navy
    bh = 470
    ws = [bagw(b, bh) for b in ('p10.png', 'p20.png', 'p40.png')]
    gap = -22; tot = sum(ws) + 2 * gap; x = (1080 - tot) / 2
    items = []
    for b, ww in zip(('p10.png', 'p20.png', 'p40.png'), ws):
        items.append((b, x, 1350 - 120 - bh, bh, 2 if b == 'p20.png' else 1)); x += ww + gap
    css = """
    .logo{left:96px;top:96px}
    .handle{right:96px;top:104px;color:rgba(255,255,255,.6)}
    .lab{position:absolute;left:96px;top:236px;color:rgba(255,255,255,.7)}
    .title{position:absolute;left:96px;top:300px;font-size:80px;color:#fff}
    """
    body = product_bg(items, navy=True, glow_y=1050) + f"""
    <img class="logo" src="file://{SRC}/logo_white.png"><div class="handle">@_gomax_industries</div>
    <div class="label lab"><i></i>Dealer Sunday</div>
    <div class="title">Customer ne poocha:<br>sabse <span class="c">sasta</span> kaunsa?</div>"""
    shot('sample_dealer_s1', page(1080, 1350, css, body), 1080, 1350).save(f"{OUT}/sample_dealer_s1.jpg", quality=92)

    # Story quiz frame, 1080x1920, navy, empty area for the quiz sticker
    css = """
    .logo{left:96px;top:290px}
    .handle{right:96px;top:298px;color:rgba(255,255,255,.6)}
    .lab{position:absolute;left:96px;top:470px;color:rgba(255,255,255,.7)}
    .title{position:absolute;left:96px;right:96px;top:540px;font-size:92px;line-height:1.3;color:#fff;font-weight:700;letter-spacing:0}
    .sticker{position:absolute;left:150px;right:150px;top:930px;height:520px}
    .sub{position:absolute;left:96px;bottom:300px;font-weight:600;font-size:34px;color:rgba(255,255,255,.62)}
    """
    body = f"""<div class="bg abs" style="inset:0;background:radial-gradient(ellipse 900px 900px at 50% 1150px,#24426B 0%,#1B3352 60%,#16294A 100%)"></div>
    <img class="logo" src="file://{SRC}/logo_white.png"><div class="handle">@_gomax_industries</div>
    <div class="label lab"><i></i>Quiz</div>
    <div class="title hi">कौन सा ग्राउट<br><span class="c">काला</span> नहीं पड़ता?</div>
    <div class="sticker"></div>
    <div class="sub hi">थोड़ी देर में सही जवाब</div>"""
    shot('sample_story_quiz', page(1080, 1920, css, body), 1080, 1920).save(f"{OUT}/sample_story_quiz.jpg", quality=92)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('all', 'covers'):
        covers()
    if what in ('all', 'samples'):
        samples()
