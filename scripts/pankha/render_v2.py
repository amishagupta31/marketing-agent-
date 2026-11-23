"""Pankha Ghooma v2: a real 3-blade fan spins the whole time; the outfit changes exactly where a blade sweeps."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/home/claude/cr/fan/'
OUT = sys.argv[1] if len(sys.argv) > 1 else D + 'fan_v2_noaudio.mp4'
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
CX, CY = 540.0, 90.0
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

# ---------- fan ----------
SS = 2  # draw fan at half res then upscale (it is blurred anyway)
def blade_poly(ang, r0, r1, w0, w1):
    a = math.radians(ang)
    dx, dy = math.sin(a), math.cos(a)
    nx, ny = dy, -dx
    pts = []
    for r, w in ((r0, w0), (r1, w1)):
        pass
    p = [(CX + dx * r0 + nx * w0 / 2, CY + dy * r0 + ny * w0 / 2),
         (CX + dx * r1 + nx * w1 / 2, CY + dy * r1 + ny * w1 / 2),
         (CX + dx * (r1 + 60) + nx * w1 * 0.25, CY + dy * (r1 + 60) + ny * w1 * 0.25),
         (CX + dx * (r1 + 60) - nx * w1 * 0.25, CY + dy * (r1 + 60) - ny * w1 * 0.25),
         (CX + dx * r1 - nx * w1 / 2, CY + dy * r1 - ny * w1 / 2),
         (CX + dx * r0 - nx * w0 / 2, CY + dy * r0 - ny * w0 / 2)]
    return [(x / SS, y / SS) for x, y in p]

def draw_fan_once(d, th, alpha, shadow=False):
    for k in range(3):
        ang = th + 120 * k
        if shadow:
            d.polygon(blade_poly(ang, 260, 2050, 300, 420), fill=(0, 0, 0, 90))
            continue
        d.polygon(blade_poly(ang, 150, 330, 80, 96), fill=(170, 167, 161, alpha))      # bracket
        for f, col in ((1.0, (196, 192, 184)), (0.9, (218, 215, 208)), (0.72, (231, 228, 222)), (0.4, (241, 239, 234))):
            d.polygon(blade_poly(ang, 280, 2050, 300 * f, 420 * f), fill=col + (alpha,))

def fan_layer(t, fade=1.0):
    th = theta(t)
    # soft shadow on the floor far below
    Sh = Image.new('RGBA', (W // SS, H // SS), (0, 0, 0, 0))
    ds = ImageDraw.Draw(Sh)
    draw_fan_once(ds, th, 255, shadow=True)
    Sh = Sh.transform(Sh.size, Image.AFFINE, (1, 0, -45 / SS, 0, 1, -70 / SS)).filter(ImageFilter.GaussianBlur(30 / SS))
    L = Image.new('RGBA', (W // SS, H // SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    draw_fan_once(d, th, 255)
    def circ(r, col):
        d.ellipse([(CX - r) / SS, (CY - r) / SS, (CX + r) / SS, (CY + r) / SS], fill=col)
    circ(225, (200, 196, 188, 255)); circ(212, (236, 234, 229, 255)); circ(160, (224, 221, 214, 255)); circ(150, (240, 238, 234, 255)); circ(78, (247, 246, 242, 255))
    for k in range(3):
        a = math.radians(th + 60 + 120 * k)
        sx, sy = CX + math.sin(a) * 118, CY + math.cos(a) * 118
        d.ellipse([(sx - 10) / SS, (sy - 10) / SS, (sx + 10) / SS, (sy + 10) / SS], fill=(150, 148, 142, 255))
    L = L.filter(ImageFilter.GaussianBlur(5.5 / SS * 2))
    Sh.alpha_composite(L)
    L = Sh.resize((W, H), Image.BILINEAR)
    if fade < 1:
        a = np.array(L); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); L = Image.fromarray(a)
    return L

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
        frame(t).save(f'{D}v2_{t}.jpg', quality=88)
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
