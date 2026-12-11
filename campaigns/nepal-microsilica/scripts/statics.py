import sys
sys.path.insert(0, '/home/claude/v2')
from lib import *
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

S = '/home/claude/v2/src/'
O = '/home/claude/v2/out/'
import os
os.makedirs(O, exist_ok=True)

BAG = Image.open(S + 'bag_logo.png').convert('RGB')
TUN = Image.open(S + 'tunnel_logo.png').convert('RGB')
POUR = Image.open(S + 'pour_logo.png').convert('RGB')
DV = lambda s: F('deva700', s)


def featherfit(img, W, H, scale, ox=0.5, oy=0.0, feather=90):
    """Background: blurred dark cover; foreground: img scaled to W*scale wide, centred at ox, top at oy*H."""
    bg = cover(img, W, H).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)
    bg = Image.blend(bg, Image.new('RGB', (W, H), (14, 14, 14)), 0.35)
    fw = int(W * scale)
    fh = int(img.size[1] * fw / img.size[0])
    fg = img.resize((fw, fh), Image.LANCZOS)
    m = np.zeros((fh, fw), np.uint8)
    m[feather:-feather, feather:-feather] = 255
    m = cv2.GaussianBlur(m, (0, 0), feather / 2.2)
    m[:feather * 0 + 1, :] = m[:1, :]
    x = int(W * ox - fw / 2)
    y = int(oy * H)
    bg.paste(fg, (x, y), Image.fromarray(m))
    return bg


def finish(im, path):
    im.convert('RGB').save(path, quality=95)
    print('saved', path)


# ---------- 1/2. Feed hero (bag) ----------
def feed_hero(lang='en'):
    W, H = 1080, 1350
    base = featherfit(BAG, W, H, 0.74, oy=0.0, feather=70)
    base = grade(base)
    base = scrim(base, [(0, 235), (0.20, 170), (0.30, 0), (0.80, 0), (0.92, 200), (1, 240)])
    im = base.convert('RGBA')
    d = ImageDraw.Draw(im)
    brand(d, im, 70, 108, 0.9, right=W - 70)
    if lang == 'en':
        f = F('InterDisplay-Black', 92)
        text(d, (70, 250), 'Concrete above M50?', f, WHITE)
        f2 = F('InterDisplay-SemiBold', 46)
        x = text(d, (72, 318), 'Add ', f2, (235, 235, 235))
        text(d, (x, 318), 'GoMax Micro Silica.', f2, SAND)
        label = 'WhatsApp for rate & TDS'
        dfo = None
    else:
        f = F('InterDisplay-Black', 92)
        text(d, (70, 252), 'M50 भन्दा माथि?', f, WHITE, dfont=DV(92))
        f2 = F('InterDisplay-SemiBold', 46)
        text(d, (72, 322), 'GoMax माइक्रो सिलिका हाल्नुहोस्।', f2, SAND, dfont=DV(46))
        label = 'दरका लागि WhatsApp गर्नुहोस्'
        dfo = DV(34)
    # spec column right of bag? -> bottom chips row above CTA
    fc = F('Inter-SemiBold', 26)
    x = 70
    for c in ['SiO₂ 92%+', 'Densified', '25 kg bags', 'Since 2006']:
        x = chip(im, x, 1092, c, fc, h=54, pad=20) + 12
    cta(im, W // 2, 1180, W - 140, 116, label=label, dfont=dfo)
    finish(im, O + f'GoMax_Feed_Hero_{lang.upper()}.jpg')


# ---------- 3. Feed importer (tunnel) ----------
def feed_importer():
    W, H = 1080, 1350
    base = cover(TUN, W, H, fy=0.86)
    base = grade(base)
    base = scrim(base, [(0, 240), (0.26, 190), (0.42, 0), (0.80, 0), (0.88, 210), (1, 245)])
    im = base.convert('RGBA')
    d = ImageDraw.Draw(im)
    brand(d, im, 70, 108, 0.9, right=W - 70)
    f0 = F('Inter-SemiBold', 24)
    text(d, (72, 200), 'FOR IMPORTERS & DEALERS IN NEPAL', f0, SAND, track=4)
    f = F('InterDisplay-Black', 80)
    text(d, (70, 290), 'Micro silica for Nepal’s', f, WHITE)
    text(d, (70, 376), 'tunnels & hydropower.', f, WHITE)
    f2 = F('Inter-Medium', 32)
    text(d, (72, 438), 'Factory-direct from India · Delivered to Birgunj', f2, (225, 225, 225))
    cta(im, W // 2, 1190, W - 140, 116, label='Get the price list on WhatsApp')
    finish(im, O + 'GoMax_Feed_Importer_EN.jpg')


# ---------- 4/6. Story hero ----------
def story_hero(lang='en'):
    W, H = 1080, 1920
    base = cover(BAG, W, H)
    base = grade(base)
    base = scrim(base, [(0, 235), (0.17, 160), (0.27, 0), (0.80, 0), (0.88, 215), (1, 245)])
    im = base.convert('RGBA')
    d = ImageDraw.Draw(im)
    brand(d, im, 80, 190, 1.0, right=W - 80)
    if lang == 'en':
        f = F('InterDisplay-Black', 94)
        text(d, (80, 350), 'Concrete above M50?', f, WHITE)
        f2 = F('InterDisplay-SemiBold', 52)
        x = text(d, (82, 428), 'Add ', f2, (235, 235, 235))
        text(d, (x, 428), 'GoMax Micro Silica.', f2, SAND)
        label, dfo = 'WhatsApp for rate & TDS', None
        foot = 'Tunnels · Hydropower · Bridges · High-rise'
    else:
        f = F('InterDisplay-Black', 104)
        text(d, (80, 352), 'M50 भन्दा माथि?', f, WHITE, dfont=DV(104))
        f2 = F('InterDisplay-SemiBold', 52)
        text(d, (82, 432), 'GoMax माइक्रो सिलिका हाल्नुहोस्।', f2, SAND, dfont=DV(52))
        label, dfo = 'दरका लागि WhatsApp गर्नुहोस्', DV(36)
        foot = 'सुरुङ · जलविद्युत · पुल · अग्लो भवन'
    fc = F('Inter-SemiBold', 28)
    x = 80
    for c in ['SiO₂ 92%+', 'Densified', 'Factory-direct']:
        x = chip(im, x, 1590, c, fc, h=60) + 14
    cta(im, W // 2, 1690, W - 160, 124, label=label, dfont=dfo)
    f3 = F('Inter-Medium', 28)
    text(d, (W // 2, 1868), foot, f3, (200, 200, 200), dfont=DV(28) if lang != 'en' else None, anchor='ms')
    finish(im, O + f'GoMax_Story_Hero_{lang.upper()}.jpg')


# ---------- 5. Story tunnel ----------
def story_tunnel():
    W, H = 1080, 1920
    base = cover(TUN, W, H)
    base = grade(base)
    base = scrim(base, [(0, 200), (0.30, 60), (0.40, 0), (0.86, 0), (0.92, 210), (1, 245)])
    im = base.convert('RGBA')
    d = ImageDraw.Draw(im)
    brand(d, im, 80, 190, 1.0, right=W - 80)
    f0 = F('Inter-SemiBold', 28)
    text(d, (82, 300), 'BUILT FOR NEPAL’S BIG PROJECTS', f0, SAND, track=5)
    f = F('InterDisplay-Black', 98)
    text(d, (80, 410), 'Tunnels. Dams.', f, WHITE)
    text(d, (80, 515), 'Strength that lasts.', f, WHITE)
    f2 = F('Inter-Medium', 36)
    text(d, (82, 590), 'GoMax Micro Silica · SiO₂ above 92%', f2, (235, 235, 235))
    cta(im, W // 2, 1720, W - 160, 124, label='WhatsApp for rate & TDS')
    finish(im, O + 'GoMax_Story_Tunnel_EN.jpg')


# ---------- 7. Carousel ----------
def carousel():
    W = H = 1080
    # slide 1: bag hook
    b = featherfit(BAG, W, H, 0.64, oy=0.0, feather=60)
    b = scrim(grade(b), [(0, 230), (0.24, 120), (0.34, 0), (0.86, 0), (1, 200)])
    im = b.convert('RGBA'); d = ImageDraw.Draw(im)
    brand(d, im, 64, 96, 0.8, right=W - 64)
    text(d, (64, 230), 'Is your concrete above M50?', F('InterDisplay-Black', 70), WHITE)
    text(d, (W - 64, H - 54), 'Swipe →', F('Inter-SemiBold', 30), WHITE, anchor='rs')
    finish(im, O + 'GoMax_Carousel_1.jpg')

    # slide 2: where it goes (pour frame)
    b = cover(POUR, W, H, fy=0.62)
    b = scrim(grade(b), [(0, 245), (0.30, 200), (0.42, 0), (1, 0)])
    im = b.convert('RGBA'); d = ImageDraw.Draw(im)
    text(d, (64, 92), 'HIGH STRENGTH = MICRO SILICA', F('Inter-SemiBold', 26), SAND, track=4)
    text(d, (64, 172), 'Where it goes', F('InterDisplay-Black', 72), WHITE)
    fc = F('Inter-SemiBold', 30)
    x = 64
    for c in ['Tunnels', 'Hydropower', 'Bridges & flyovers', 'High-rise']:
        x = chip(im, x, 222, c, fc, h=62) + 12
    text(d, (64, 352), 'Shotcrete, dams, piers and any mix above M50.', F('Inter-Medium', 30), (225, 225, 225))
    finish(im, O + 'GoMax_Carousel_2.jpg')

    # slide 3: why GoMax (dark concrete texture from bag wall)
    wall = BAG.crop((0, 0, 1512, 1512)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    wall = Image.blend(wall, Image.new('RGB', (W, H), (12, 12, 12)), 0.62)
    im = wall.convert('RGBA'); d = ImageDraw.Draw(im)
    brand(d, im, 64, 96, 0.8, right=W - 64)
    text(d, (64, 250), 'Why GoMax', F('InterDisplay-Black', 76), WHITE)
    rule(d, 66, 285, 90)
    rows = [('92%+', 'Silica (SiO₂) content'), ('Densified', 'Easy handling, low dust, fast mixing'),
            ('Pure', 'Consistent batches, COA with every lot'), ('Since 2006', 'ISO 9001:2015 manufacturer')]
    y = 420
    for big, small in rows:
        text(d, (64, y), big, F('InterDisplay-Bold', 58), SAND)
        text(d, (430, y - 6), small, F('Inter-Medium', 32), (235, 235, 235))
        d.line((64, y + 40, W - 64, y + 40), fill=(255, 255, 255, 40), width=1)
        y += 150
    finish(im, O + 'GoMax_Carousel_3.jpg')

    # slide 4: CTA (tunnel pallet)
    b = cover(TUN, W, H, fy=0.80)
    b = scrim(grade(b), [(0, 235), (0.30, 150), (0.42, 0), (0.74, 0), (0.84, 220), (1, 245)])
    im = b.convert('RGBA'); d = ImageDraw.Draw(im)
    brand(d, im, 64, 96, 0.8, right=W - 64)
    text(d, (64, 230), 'Rate, TDS & COA', F('InterDisplay-Black', 76), WHITE)
    text(d, (64, 300), 'in one WhatsApp message.', F('InterDisplay-SemiBold', 46), SAND)
    cta(im, W // 2, 930, W - 128, 112, label='Message us on WhatsApp')
    finish(im, O + 'GoMax_Carousel_4.jpg')


if __name__ == '__main__':
    feed_hero('en'); feed_hero('ne'); feed_importer(); story_hero('en'); story_hero('ne'); story_tunnel(); carousel()
