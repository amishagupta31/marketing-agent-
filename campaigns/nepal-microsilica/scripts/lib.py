import re
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/usr/share/fonts/opentype/inter/'
DEVA = '/home/claude/reel/fonts/NotoDeva-%d.ttf'
SAND = (216, 176, 122)
WHITE = (255, 255, 255)
INK = (18, 18, 18)
WA = (37, 211, 102)
PHONE = '+91 92158 44406'

_fc = {}


def F(w, s):
    k = (w, s)
    if k not in _fc:
        if w.startswith('deva'):
            _fc[k] = ImageFont.truetype(DEVA % int(w[4:]), s, layout_engine=ImageFont.Layout.RAQM)
        else:
            _fc[k] = ImageFont.truetype(FD + w + '.otf', s)
    return _fc[k]


DEVA_RE = re.compile(r'[ऀ-ॿ।॥]+(?:[ ऀ-ॿ।॥]*[ऀ-ॿ।॥])?')


def runs(text):
    out, i = [], 0
    for m in DEVA_RE.finditer(text):
        if m.start() > i:
            out.append((text[i:m.start()], False))
        out.append((m.group(), True))
        i = m.end()
    if i < len(text):
        out.append((text[i:], False))
    return out


def tw(text, font, dfont=None, track=0):
    if dfont is None:
        return font.getlength(text) + track * max(len(text) - 1, 0)
    return sum((dfont if d else font).getlength(t) for t, d in runs(text))


def text(d, xy, s, font, fill, dfont=None, track=0, anchor='ls'):
    """Draw text at baseline-left; supports Devanagari runs and tracking."""
    x, y = xy
    if anchor[0] == 'm':
        x -= tw(s, font, dfont, track) / 2
    elif anchor[0] == 'r':
        x -= tw(s, font, dfont, track)
    if dfont is not None:
        for t, dv in runs(s):
            f = dfont if dv else font
            d.text((x, y), t, font=f, fill=fill, anchor='ls')
            x += f.getlength(t)
        return x
    if track:
        for ch in s:
            d.text((x, y), ch, font=font, fill=fill, anchor='ls')
            x += font.getlength(ch) + track
        return x
    d.text((x, y), s, font=font, fill=fill, anchor='ls')
    return x + font.getlength(s)


def cover(img, W, H, fy=0.5, fx=0.5, zoom=1.0):
    iw, ih = img.size
    sc = max(W / iw, H / ih) * zoom
    nw, nh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = img.resize((nw, nh), Image.LANCZOS)
    x = int((nw - W) * fx)
    y = int((nh - H) * fy)
    return im.crop((x, y, x + W, y + H))


def vgrad(W, H, stops):
    """stops: list of (pos0..1, alpha0..255) -> L image"""
    ys = np.linspace(0, 1, H)
    ps = [p for p, a in stops]
    al = [a for p, a in stops]
    col = np.interp(ys, ps, al).astype(np.uint8)
    return Image.fromarray(np.repeat(col[:, None], W, 1), 'L')


def scrim(img, stops, color=(8, 8, 8)):
    W, H = img.size
    m = vgrad(W, H, stops)
    base = Image.new('RGB', (W, H), color)
    return Image.composite(base, img, m)


def grade(img, warm=True):
    a = np.asarray(img).astype(np.float32)
    # gentle contrast + warm highlights
    a = (a - 128) * 1.06 + 128
    if warm:
        a[..., 0] *= 1.02
        a[..., 2] *= 0.97
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def wa_icon(size):
    s = size * 4
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=WA + (255,))
    # speech bubble outline + handset
    pad = s * 0.2
    d.ellipse((pad, pad, s - pad, s - pad), outline=WHITE + (255,), width=int(s * 0.07))
    d.polygon([(s * 0.24, s * 0.66), (s * 0.18, s * 0.84), (s * 0.38, s * 0.76)], fill=WHITE + (255,))
    cx, cy = s * 0.5, s * 0.5
    d.rounded_rectangle((cx - s * 0.12, cy - s * 0.15, cx + s * 0.12, cy + s * 0.15), radius=int(s * 0.06), fill=WHITE + (255,))
    d.rectangle((cx - s * 0.05, cy - s * 0.08, cx + s * 0.2, cy + s * 0.08), fill=WA + (255,))
    return im.resize((size, size), Image.LANCZOS)


def brand(d, im, x, y, scale=1.0, color=WHITE, right=None):
    f1 = F('InterDisplay-Black', int(64 * scale))
    text(d, (x, y), 'GOMAX', f1, color, track=int(2 * scale))
    w = tw('GOMAX', f1, track=int(2 * scale))
    f2 = F('Inter-SemiBold', int(15 * scale))
    tt = 'INDUSTRIES'
    tr = (w - f2.getlength(tt)) / (len(tt) - 1)
    text(d, (x + 2, y + int(26 * scale)), tt, f2, color, track=tr)
    if right:
        f3 = F('Inter-Medium', int(20 * scale))
        text(d, (right, y - int(18 * scale)), 'SINCE 2006', f3, color + (230,) if len(color) == 3 else color, track=3, anchor='rs')
        text(d, (right, y + int(12 * scale)), 'ISO 9001:2015', f3, color, track=3, anchor='rs')


def pill(im, box, fill, radius=None, outline=None, width=2):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = box
    r = radius if radius is not None else (y1 - y0) // 2
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)
    im.alpha_composite(ov) if im.mode == 'RGBA' else im.paste(ov, (0, 0), ov)


def cta(im, cx, y, w, h=112, label='WhatsApp for rate & TDS', dfont=None, sub=PHONE):
    x0 = cx - w // 2
    pill(im, (x0, y, x0 + w, y + h), WHITE + (255,))
    ic = wa_icon(int(h * 0.62))
    im.paste(ic, (x0 + int(h * 0.22), y + (h - ic.size[1]) // 2), ic)
    d = ImageDraw.Draw(im)
    tx = x0 + int(h * 0.22) + ic.size[0] + 24
    f = F('InterDisplay-Bold', int(h * 0.30))
    text(d, (tx, y + int(h * 0.47)), label, f, INK, dfont=dfont)
    f2 = F('Inter-Medium', int(h * 0.22))
    text(d, (tx, y + int(h * 0.80)), sub, f2, (90, 90, 90))
    # arrow
    ax = x0 + w - int(h * 0.55)
    ay = y + h // 2
    d.line((ax - 18, ay, ax + 14, ay), fill=INK, width=5)
    d.line((ax + 2, ay - 14, ax + 16, ay), fill=INK, width=5)
    d.line((ax + 2, ay + 14, ax + 16, ay), fill=INK, width=5)


def chip(im, x, y, label, f, color=WHITE, pad=22, h=58, outline=True):
    w = int(f.getlength(label)) + pad * 2
    if outline:
        pill(im, (x, y, x + w, y + h), (255, 255, 255, 26), outline=color + (150,), width=2)
    d = ImageDraw.Draw(im)
    text(d, (x + pad, y + int(h * 0.66)), label, f, color)
    return x + w


def rule(d, x, y, w, color=SAND, t=4):
    d.rectangle((x, y, x + w, y + t), fill=color)


_logos = {}


def logo_img(variant='white_tag', width=300):
    """variant: white_tag | white | coral_tag"""
    key = (variant, width)
    if key in _logos:
        return _logos[key]
    src = Image.open('/home/claude/v2/logo/' + ('navy.png' if variant == 'white' else 'coral_tag.png')).convert('RGBA')
    if variant.startswith('white'):
        a = src.split()[3]
        src = Image.new('RGBA', src.size, (255, 255, 255, 255))
        src.putalpha(a)
    h = int(src.size[1] * width / src.size[0])
    im = src.resize((width, h), Image.LANCZOS)
    _logos[key] = im
    return im


LOGO_VARIANT = 'white'


def brand(d, im, x, y, scale=1.0, color=WHITE, right=None):
    """Real GoMax logo at top-left; baseline y kept compatible with old wordmark."""
    lg = logo_img(LOGO_VARIANT, int(440 * scale))
    top = y - int(70 * scale)
    im.alpha_composite(lg, (x, top)) if im.mode == 'RGBA' else im.paste(lg, (x, top), lg)
    if right:
        f3 = F('Inter-Medium', int(20 * scale))
        dd = ImageDraw.Draw(im)
        text(dd, (right, top + int(26 * scale)), 'SINCE 2006', f3, color, track=3, anchor='rs')
        text(dd, (right, top + int(56 * scale)), 'ISO 9001:2015', f3, color, track=3, anchor='rs')
