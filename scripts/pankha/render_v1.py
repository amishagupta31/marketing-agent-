import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/home/claude/cr/fan/'
looks = []
for i in range(1, 5):
    im = Image.open(f'{D}look{i}.jpg').convert('RGB')
    s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS)
    top = (im.height - H) // 2
    looks.append(im.crop((0, top, W, top + H)))
ov = {k: Image.open(f'{D}ov_{k}.png').convert('RGBA') for k in ['hook', 'q1', 'q2', 'q3', 'q4', 'end']}
endbg = ov['end'].convert('RGB')

# timeline (seconds)
HOLD = 2.6        # each look
WIPE = 0.42       # blade pass
starts = []       # start time of each segment: 4 looks + end card
t = 0.0
for i in range(5):
    starts.append(t)
    t += HOLD if i < 4 else 3.2
TOTAL = t
# blade pass centred on each cut
cuts = starts[1:]

def blade_layer(phase):
    """phase 0..1: big out-of-focus fan blade sweeping across the frame, pivot above top centre."""
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    px, py = W * 0.5, -260
    ang = math.radians(-66 + 132 * phase)       # sweep left -> right
    length, w0, w1 = 2700, 260, 900
    dx, dy = math.sin(ang), math.cos(ang)
    nx, ny = dy, -dx
    p0 = (px + nx * w0 / 2, py + ny * w0 / 2)
    p1 = (px - nx * w0 / 2, py - ny * w0 / 2)
    ex, ey = px + dx * length, py + dy * length
    p2 = (ex - nx * w1 / 2, ey - ny * w1 / 2)
    p3 = (ex + nx * w1 / 2, ey + ny * w1 / 2)
    d.polygon([p0, p1, p2, p3], fill=(238, 236, 230, 255))
    return L.filter(ImageFilter.GaussianBlur(26))

def kb(im, u):
    """slow push-in, u 0..1"""
    z = 1.0 + 0.045 * u
    w, h = round(W / z), round(H / z)
    x, y = (W - w) // 2, (H - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

def pop(layer, k):
    """fade + scale-in for text overlays, k 0..1"""
    k = max(0.0, min(1.0, k))
    if k <= 0: return None
    e = 1 - (1 - k) ** 3
    sc = 0.94 + 0.06 * e
    l2 = layer.resize((round(W * sc), round(H * sc)), Image.BILINEAR)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(l2, ((W - l2.width) // 2, (H - l2.height) // 2))
    a = np.array(out); a[..., 3] = (a[..., 3] * e).astype(np.uint8)
    return Image.fromarray(a)

def seg_frame(i, tt):
    """frame of segment i at local time tt"""
    if i < 4:
        base = kb(looks[i], tt / HOLD).convert('RGBA')
        q = pop(ov[f'q{i+1}'], (tt - 0.18) / 0.32)
        if q: base.alpha_composite(q)
        if i == 0:
            h = pop(ov['hook'], tt / 0.2) if tt < 2.25 else pop(ov['hook'], (2.55 - tt) / 0.3)
            if h: base.alpha_composite(h)
        return base
    e = pop(ov['end'], tt / 0.35)
    base = Image.new('RGBA', (W, H), (27, 51, 82, 255))
    if e: base.alpha_composite(e)
    return base

n = round(TOTAL * FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', D + 'fan_noaudio.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H, 0:W]
ANG = np.degrees(np.arctan2(xx - W * 0.5, yy + 260.0))
for f in range(n):
    t = f / FPS
    fr = None
    for c in cuts:
        if abs(t - c) < WIPE / 2:
            ph = (t - (c - WIPE / 2)) / WIPE
            k = cuts.index(c) + 1
            old_ = np.array(seg_frame(k - 1, min(t - starts[k - 1], HOLD)).convert('RGB'))
            new_ = np.array(seg_frame(k, max(0.0, t - starts[k])).convert('RGB'))
            m = (ANG < (-66 + 132 * ph))[..., None]
            fr = Image.fromarray(np.where(m, new_, old_)).convert('RGBA')
            fr.alpha_composite(blade_layer(ph))
            break
    if fr is None:
        i = max(k for k in range(5) if starts[k] <= t)
        fr = seg_frame(i, t - starts[i])
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait()
print('frames', n, 'total', TOTAL, 'cuts', cuts)
