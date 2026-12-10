#!/usr/bin/env python3
"""GoMax Pro carousel maker (1080x1350): clean cream/navy slides, one idea per slide, coral on one word.
Usage: python3 make.py <name>   (slide sets are defined below)"""
import os, subprocess, sys
from PIL import Image

P = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LOGO = os.path.abspath(P + "/../../../control-room/media/logo.png")
LOGO_W = os.path.abspath(P + "/../factory/logo_white.png")

CSS = """
*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:Manrope,'Noto Sans Devanagari',sans-serif;-webkit-font-smoothing:antialiased;background:#F5F1EA;color:#1B3352;position:relative}
body.dark{background:#1B3352;color:#fff}
em{font-style:normal;color:#E0785C}body.dark em{color:#F2A68C}
.logo{position:absolute;left:96px;top:84px;height:40px}
.num{position:absolute;right:96px;top:88px;font-weight:700;font-size:26px;opacity:.45}
.wrap{position:absolute;left:96px;right:96px;top:250px;bottom:170px;display:flex;flex-direction:column;justify-content:center}
.kick{font-weight:700;font-size:32px;letter-spacing:.02em;opacity:.7;margin-bottom:26px}
.big{font-weight:800;font-size:104px;line-height:1.0;letter-spacing:-.035em}
.mid{font-weight:800;font-size:76px;line-height:1.04;letter-spacing:-.03em}
.sub{font-weight:600;font-size:40px;line-height:1.3;margin-top:34px;opacity:.85}
.tag{display:inline-block;align-self:flex-start;border:3px solid currentColor;border-radius:60px;padding:12px 30px;font-weight:800;font-size:44px;margin-bottom:40px}
.fix{margin-top:44px;background:#fff;border-radius:28px;padding:30px 36px;font-weight:700;font-size:38px;line-height:1.3;box-shadow:0 10px 30px rgba(27,51,82,.08)}
.fix b{color:#E0785C}body.dark .fix{color:#1B3352}
.rows{display:flex;flex-direction:column;gap:40px}
.r{display:flex;gap:30px;align-items:flex-start}.r .n{flex:0 0 230px;font-weight:800;font-size:48px;line-height:1.1}
.r .t{font-weight:600;font-size:40px;line-height:1.3}
.foot{position:absolute;left:96px;right:96px;bottom:80px;font-weight:700;font-size:28px;opacity:.55;display:flex;justify-content:space-between}
"""
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@600;700;800'
         '&family=Noto+Sans+Devanagari:wght@600;700&display=block" rel="stylesheet">')


def page(body, dark=False, n=None, total=None, foot="@_gomax_industries"):
    logo = LOGO_W if dark else LOGO
    num = f'<div class="num">{n}/{total}</div>' if n else ""
    return (f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}<style>{CSS}</style></head>"
            f"<body class='{'dark' if dark else ''}'><img class=logo src='file://{logo}'>{num}"
            f"<div class=wrap>{body}</div><div class=foot><span>{foot}</span><span>Save karo 🔖</span></div></body></html>")


def render(name, slides):
    out = f"{P}/{name}"
    os.makedirs(out, exist_ok=True)
    files = []
    for i, (body, dark) in enumerate(slides, 1):
        hp = f"{out}/s{i}.html"
        open(hp, "w").write(page(body, dark, i, len(slides)))
        png = f"{out}/s{i}.png"
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--window-size=1080,1350",
                        "--virtual-time-budget=5000", f"--screenshot={png}", "file://" + hp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        jpg = f"{out}/s{i}.jpg"
        Image.open(png).convert("RGB").save(jpg, quality=92)
        files.append(jpg)
    return files


SETS = {
    "kaunsi-deewar": [
        ('<div class=kick>Game · 10 second</div><div class=big>Aap kaunsi <em>deewar</em> ho?</div><div class=sub>Apne naam ka pehla akshar dekho, aur swipe karo 👉</div>', True),
        ('<div class=tag>A – F</div><div class=mid>Seelan wali <em>deewar</em></div><div class=sub>Andar se nami aa rahi hai. Rang utarta hai, daag aate hain.</div><div class=fix><b>Fix:</b> tile se pehle waterproofing. Nami band, phir tile.</div>', False),
        ('<div class=tag>G – L</div><div class=mid>Crack wali <em>deewar</em></div><div class=sub>Plaster jaldi sukh gaya, curing hui hi nahi.</div><div class=fix><b>Fix:</b> plaster ko poora paani do (curing), phir hi tile lagao.</div>', False),
        ('<div class=tag>M – R</div><div class=mid>Khokhli tile wali <em>deewar</em></div><div class=sub>Tile ke peeche hawa. Thapki do toh "dhab dhab".</div><div class=fix><b>Fix:</b> adhesive tile ki poori back pe, notch trowel se. Koi khaali jagah nahi.</div>', False),
        ('<div class=tag>S – Z</div><div class=mid>GoMax wali <em>mazboot</em> deewar</div><div class=sub>Sahi bag, sahi tarika. Thapki do toh awaaz bhari aur pakki.</div><div class=fix><b>Bag par code padho:</b> tile ke hisaab se sahi GoMax adhesive.</div>', False),
        ('<div class=big>Aap kaunsi <em>deewar</em> nikle?</div><div class=sub>Comment karo 👇<br>Aur us dost ko tag karo jo "khokhli" nikla 😄</div>', True),
    ],
    "mistri-rashifal-w1": [
        ('<div class=kick>Weekly · 14 – 20 Dec</div><div class=big>Mistri <em>Rashifal</em></div><div class=sub>Site pe aapka hafta kaisa rahega? Apni rashi dhoondo 👉</div>', True),
        ('<div class=rows><div class=r><div class=n>Mesh</div><div class=t>Aaj cement time pe aayega. Chai bhi.</div></div><div class=r><div class=n>Vrishabh</div><div class=t>Thekedaar payment dega… <em>shayad</em>.</div></div><div class=r><div class=n>Mithun</div><div class=t>Do site ek saath. Dono pe "bas aa raha hoon".</div></div></div>', False),
        ('<div class=rows><div class=r><div class=n>Kark</div><div class=t>Ghar wale shaadi se pehle kaam chahte hain. <em>Saans lo.</em></div></div><div class=r><div class=n>Singh</div><div class=t>Aaj aapka level ekdum seedha aayega.</div></div><div class=r><div class=n>Kanya</div><div class=t>Tile ka dabba khula, ek piece kam. Shaant raho.</div></div></div>', False),
        ('<div class=rows><div class=r><div class=n>Tula</div><div class=t>Malik aur malkin ki pasand alag. Dono ko sample dikhao.</div></div><div class=r><div class=n>Vrishchik</div><div class=t>Purana mistri aapka kaam dekh ke <em>jalega</em>.</div></div><div class=r><div class=n>Dhanu</div><div class=t>Aaj seedhi deewar milegi, kone nahi.</div></div></div>', False),
        ('<div class=rows><div class=r><div class=n>Makar</div><div class=t>Chhutti maangoge, kaam milega.</div></div><div class=r><div class=n>Kumbh</div><div class=t>Naya auzaar, nayi izzat.</div></div><div class=r><div class=n>Meen</div><div class=t>Paani ki pipe wahi nikli jahan tile lagni thi. <em>Ruko.</em></div></div></div>', False),
        ('<div class=mid>Sab rashiyon ke liye <em>ek baat</em></div><div class=sub>Bag par likha code padh ke hi tile lagao.</div><div class=fix>Comment karo: aapki rashi ka hafta sach nikla? 👇<br>Rashi wale mistri dost ko tag karo.</div>', True),
    ],
}

if __name__ == "__main__":
    name = sys.argv[1]
    print("\n".join(render(name, SETS[name])))
