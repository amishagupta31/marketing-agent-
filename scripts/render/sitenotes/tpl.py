"""GoMax 'Site Notes' educational carousel template (1080x1350, rendered 2x).
Look: premium editorial. Cover + CTA on dark concrete (like the approved Nepal ads),
inner slides on warm paper, charcoal type, coral accent, line diagrams. Navy only in logo/bags."""
import os
A = "/home/claude/gomax_marketing_agent/assets"
D = "/home/claude/educar"
CH = "#1D1E20"   # charcoal
CO = "#D46A4A"   # coral (text-safe)
COL = "#E7947B"  # coral light (on dark)
NV = "#1B3352"
PA = "#F5F0E8"

CSS = f"""
@import url('file:///home/claude/fontlib/fonts.css');
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:'Familjen Grotesk';color:{CH};position:relative;-webkit-font-smoothing:antialiased}}
body.paper{{background:url(file://{D}/bg_paper.jpg) center/cover}}
body.dark{{background:url(file://{D}/bg_concrete.jpg) center/cover;color:#F3EEE6}}
.top{{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between;align-items:center}}
.top img{{height:44px}}
.lab{{font-family:'Space Mono';font-weight:700;font-size:20px;letter-spacing:4px;text-transform:uppercase;color:{CO}}}
.dark .lab{{color:{COL}}}
.meta{{font-family:'Space Mono';font-size:18px;letter-spacing:3px;text-align:right;line-height:1.5;opacity:.75}}
.pg{{font-family:'Space Mono';font-weight:700;font-size:22px;letter-spacing:2px;opacity:.55}}
.rule{{position:absolute;left:80px;right:80px;top:132px;height:2px;background:currentColor;opacity:.12}}
h1{{font-family:'Bricolage Grotesque';font-weight:800;letter-spacing:-.035em;line-height:.98}}
h1 em{{font-style:normal;color:{CO}}} .dark h1 em{{color:{COL}}}
.cover h1{{position:absolute;left:80px;right:80px;top:190px;font-size:104px}}
.cover .sub{{position:absolute;left:80px;right:80px;top:0;font-family:'Instrument Serif';font-style:italic;font-size:44px;opacity:.85}}
.hd{{position:absolute;left:80px;right:90px;top:176px}}
.inner .kick{{font-family:'Space Mono';font-weight:700;font-size:22px;letter-spacing:4px;color:{CO}}}
.inner h1{{font-size:76px;margin-top:14px}}
.inner .body{{margin-top:26px;font-size:38px;line-height:1.34;color:#3A3B3E}}
.dia{{position:absolute;left:60px;right:60px;bottom:150px;height:640px;display:flex;align-items:center;justify-content:center}}
.dia svg{{width:960px;height:100%;overflow:visible}}
.foot{{position:absolute;left:80px;right:80px;bottom:62px;display:flex;justify-content:space-between;align-items:center;font-family:'Space Mono';font-size:20px;letter-spacing:2px;opacity:.6}}
.save{{position:absolute;left:80px;top:610px;font-family:'Space Mono';font-weight:700;font-size:18px;letter-spacing:3px;color:{NV};border:2px solid {NV};padding:8px 14px;border-radius:40px}}
.cta h1{{position:absolute;left:80px;right:80px;top:200px;font-size:92px}}
.recap{{position:absolute;left:80px;right:80px;top:520px}}
.recap div{{display:flex;gap:28px;align-items:baseline;padding:17px 0;border-bottom:1px solid rgba(243,238,230,.18);font-size:36px}}
.recap b{{font-family:'Space Mono';color:{COL};font-size:24px;width:50px}}
.ctabtn{{position:absolute;left:80px;right:80px;bottom:150px;background:#F3EEE6;color:{CH};border-radius:24px;padding:30px 36px;font-family:'Bricolage Grotesque';font-weight:700;font-size:40px;display:flex;justify-content:space-between;align-items:center}}
.ctabtn span{{color:{CO}}}
.endl{{position:absolute;left:80px;right:80px;bottom:72px;display:flex;justify-content:space-between;font-family:'Space Mono';font-size:18px;letter-spacing:3px;opacity:.6}}
.bags{{position:absolute;left:60px;right:60px;bottom:140px;height:600px;display:flex;justify-content:center;align-items:flex-end;gap:40px}}
.bags figure{{display:flex;flex-direction:column;align-items:center;gap:16px}}
.bags img{{filter:drop-shadow(0 26px 24px rgba(0,0,0,.22))}}
.bags figcaption{{font-family:'Space Mono';font-weight:700;font-size:22px;letter-spacing:2px;text-align:center;line-height:1.4}}
.bags figcaption i{{font-style:normal;color:{CO}}}
"""

def logo(dark):
    return f"{D}/logo_white.png" if dark else f"{A}/logo_navy.png"

def html(body, cls):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body class='{cls}'>{body}</body></html>"

def cover(series, h1, sub, svg, n, sub_top=640):
    b = f"""<div class=top><img src='file://{logo(True)}'><div class=meta>SINCE 2006<br>ISO 9001:2015</div></div>
<div class=lab style='position:absolute;left:80px;top:150px'>{series}</div>
<h1>{h1}</h1><div class=sub style='top:{sub_top}px'>{sub}</div>
<div class=dia style='bottom:120px;height:520px'>{svg}</div>
<div class=foot><span>@_gomax_industries</span><span>SWIPE →</span></div>"""
    return html(b, "dark cover")

def inner(series, i, n, kick, h1, body, svg, body_top=350, save=False, dia_h=640):
    s = "<div class=save>SAVE KARO · SITE PE KAAM AAYEGA</div>" if save else ""
    b = f"""<div class=top><img src='file://{logo(False)}'><div class=pg>{i:02d} / {n:02d}</div></div><div class=rule></div>
{s}<div class=hd><div class=kick>{kick}</div><h1>{h1}</h1><div class=body>{body}</div></div>
<div class=dia style='height:{dia_h}px'>{svg}</div>
<div class=foot><span>@_gomax_industries</span><span>{series}</span></div>"""
    return html(b, "paper inner")

def product(series, i, n, kick, h1, body, bags, body_top=350):
    figs = "".join(f"<figure><img src='file://{f if f.startswith("/") else A+"/"+f}' style='height:{h}px'><figcaption>{c}</figcaption></figure>" for f, h, c in bags)
    b = f"""<div class=top><img src='file://{logo(False)}'><div class=pg>{i:02d} / {n:02d}</div></div><div class=rule></div>
<div class=hd><div class=kick>{kick}</div><h1>{h1}</h1><div class=body>{body}</div></div>
<div class=bags>{figs}</div>
<div class=foot><span>@_gomax_industries</span><span>{series}</span></div>"""
    return html(b, "paper inner")

def cta(series, h1, recap, btn, n):
    rows = "".join(f"<div><b>{k+1:02d}</b><span>{r}</span></div>" for k, r in enumerate(recap))
    b = f"""<div class=top><img src='file://{logo(True)}'><div class=pg>{n:02d} / {n:02d}</div></div>
<div class=lab style='position:absolute;left:80px;top:150px'>{series}</div>
<h1>{h1}</h1><div class=recap>{rows}</div>
<div class=ctabtn>{btn}</div>
<div class=endl><span>GOMAX — THE ADHESIVE MAKERS</span><span>@_gomax_industries</span></div>"""
    return html(b, "dark cta")
