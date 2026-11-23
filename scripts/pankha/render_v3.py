"""Pankha Ghooma v3 (real fan photo): a real 3-blade fan spins the whole time; the outfit changes exactly where a blade sweeps."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/home/claude/cr/fan/'
OUT = sys.argv[1] if len(sys.argv) > 1 else D + 'fan_v3_noaudio.mp4'
ONLY = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None

# ---------- photos (fan removed in Flow) ----------
def load(i):
    im = Image.open(f'{D}nofan{i}.jpg').convert('RGB')
    s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS)
    top = (im.height - H) // 2
    im = im.crop((0, top, W, top + H))
    # hide Flow sparkle mark (bottom right) with nearby floor
    a = np.array(im).astype(np.float32)
    x0, y0, w, h = 880, 1730, 110, 110
    patch = a[y0:y0 + h, x0 - 140:x0 - 140 + w].copy()
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.clip(1 - (np.hypot(xx - w / 2, yy - h / 2) - 30) / 25, 0, 1)[..., None]
    a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - m) + patch * m
    return Image.fromarray(a.astype(np.uint8))

looks = [load(i) for i in range(1, 5)]
ov = {k: Image.open(f'{D}ov_{k}.png').convert('RGBA') for k in ['hook', 'q1', 'q2', 'q3', 'q4', 'end']}
NAVY = (27, 51, 82)

# ---------- timing ----------
OMEGA = 120 / 2.6          # deg/s -> one blade over him every 2.6 s
PH0 = 20.0                 # blade angle offset at t=0 (so frame 1 is clear of him)
def theta(t): return OMEGA * t + PH0
FLIPS = [(120 * k - PH0) / OMEGA for k in (1, 2, 3, 4)]   # body flips: look2, look3, look4, end
TOTAL = 13.6
FAN_OUT = (FLIPS[3] - 0.05, FLIPS[3] + 0.55)   # fan fades, end card completes
END_POP = FLIPS[3] + 0.45

# ---------- geometry ----------
CX, CY = 540.0, -60.0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
DA = np.degrees(np.arctan2(xx - CX, yy - CY))            # 0 = straight down, + towards right
S = ((DA + 60) % 120) - 60                                # offset from nearest blade-phase line

def zoom(im, t):
    z = 1.0 + 0.05 * (t / TOTAL)
    w, h = round(W / z), round(H / z)
    x, y = (W - w) // 2, (H - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

def pop(layer, k):
    k = max(0.0, min(1.0, k))
    if k <= 0: return None
    e = 1 - (1 - k) ** 3
    sc = 0.94 + 0.06 * e
    l2 = layer.resize((round(W * sc), round(H * sc)), Image.BILINEAR)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(l2, ((W - l2.width) // 2, (H - l2.height) // 2))
    a = np.array(out); a[..., 3] = (a[..., 3] * e).astype(np.uint8)
    return Image.fromarray(a)

# ---------- fan (real photo from Flow, keyed and rebuilt from one blade) ----------
TPL = Image.open(D + 'fan_tpl.png').convert('RGBA')
TC = TPL.width / 2
SCALE = 4.4
BLADE0 = 90.5
def _fan_at(th):
    ph = math.radians(th - BLADE0); s = SCALE
    A, B, Dd, E = math.cos(ph) / s, -math.sin(ph) / s, math.sin(ph) / s, math.cos(ph) / s
    return TPL.transform((W, H), Image.AFFINE, (A, B, TC - (A * CX + B * CY), Dd, E, TC - (Dd * CX + E * CY)), Image.BICUBIC)

def fan_layer(t, fade=1.0):
    th = theta(t)
    n = 3
    acc = None
    for j in range(n):   # light motion blur
        L = np.asarray(_fan_at(theta(t - 0.5 / FPS * j / (n - 1)))).astype(np.float32)
        acc = L if acc is None else acc + L
    acc /= n
    fan = Image.fromarray(acc.astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(3.0))
    # soft shadow on the floor far below
    al = np.asarray(fan)[..., 3].astype(np.float32)
    sh = Image.fromarray((al * 0.30).astype(np.uint8)).transform((W, H), Image.AFFINE, (1, 0, -50, 0, 1, -80)).filter(ImageFilter.GaussianBlur(28))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.putalpha(sh)
    out.alpha_composite(fan)
    if fade < 1:
        a = np.array(out); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); out = Image.fromarray(a)
    return out

# ---------- frame ----------
def frame(t):
    srcs = [np.array(zoom(l, t)) for l in looks] + [np.full((H, W, 3), NAVY, np.uint8)]
    idx = np.clip(np.floor((theta(t) - S) / 120), 0, 3).astype(np.int8)
    if t >= FAN_OUT[0]:   # finish the end card for any sliver the blades have not reached yet
        k = min(1.0, (t - FAN_OUT[0]) / (FAN_OUT[1] - FAN_OUT[0]))
    else:
        k = 0.0
    out = np.zeros((H, W, 3), np.float32)
    for i in range(5):
        m = (idx == i)
        if m.any(): out[m] = srcs[i][m]
    if k > 0:
        out = out * (1 - k) + np.array(NAVY, np.float32) * k
    fr = Image.fromarray(out.astype(np.uint8)).convert('RGBA')
    fade = 1.0 if t < FAN_OUT[0] else max(0.0, 1 - (t - FAN_OUT[0]) / (FAN_OUT[1] - FAN_OUT[0] - 0.1))
    if fade > 0: fr.alpha_composite(fan_layer(t, fade))
    # text, on top of the fan, switching when the blade passes him
    starts = [0.0] + FLIPS
    seg = max(i for i in range(5) if starts[i] <= t)
    if seg < 4:
        q = pop(ov[f'q{seg+1}'], (t - starts[seg] - 0.02) / 0.25)
        if q: fr.alpha_composite(q)
    if t < 2.2:
        h = pop(ov['hook'], t / 0.2) if t < 1.85 else pop(ov['hook'], (2.15 - t) / 0.3)
        if h: fr.alpha_composite(h)
    if t >= END_POP:
        e = pop(ov['end'], (t - END_POP) / 0.35)
        if e: fr.alpha_composite(e)
    return fr.convert('RGB')

if ONLY:
    for t in ONLY:
        frame(t).save(f'{D}v3_{t}.jpg', quality=88)
    sys.exit()

n = round(TOTAL * FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.tmp.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(n):
    p.stdin.write(frame(f / FPS).tobytes())
p.stdin.close(); p.wait()
import os; os.replace(OUT + '.tmp.mp4', OUT)
print('frames', n, 'flips', [round(x, 2) for x in FLIPS])
