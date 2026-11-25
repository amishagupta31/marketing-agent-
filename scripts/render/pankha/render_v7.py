"""Pankha Ghooma v6 (remote-click opening) (dark wood trend fan) (no hook/role text, effects) (real fan photo): a real 3-blade fan spins the whole time; the outfit changes exactly where a blade sweeps."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/home/claude/cr/fan/'
OUT = sys.argv[1] if len(sys.argv) > 1 else D + 'fan_v7_noaudio.mp4'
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
CHIP = {i: Image.open(f'{D}chip{i}.png').convert('RGBA') for i in (1, 2, 3, 4)}
ov = {k: Image.open(f'{D}ov4_{k}.png').convert('RGBA') for k in ['grad', 'q1', 'q2', 'q3', 'q4', 'endbg', 'endl2', 'endbags']}
NAVY = (27, 51, 82)

# ---------- timing ----------
OMEGA = 120 / 2.6          # deg/s -> one blade over him every 2.6 s
PH0 = 20.0                 # blade angle offset at t=0 (so frame 1 is clear of him)
RAMP = 12.0
def theta(t): return OMEGA * t + PH0 + RAMP * math.sin(2 * math.pi * (t - (120 - PH0) / OMEGA) / 2.6)
FLIPS = [(120 * k - PH0) / OMEGA for k in (1, 2, 3, 4)]   # body flips: look2, look3, look4, end
TOTAL = 14.2
FAN_OUT = (FLIPS[3] - 0.05, FLIPS[3] + 0.55)   # fan fades, end card completes
END_POP = FLIPS[3] + 0.35

# ---------- geometry ----------
CX, CY = 540.0, -230.0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
DA = np.degrees(np.arctan2(xx - CX, yy - CY))            # 0 = straight down, + towards right
S = ((DA + 60) % 120) - 60                                # offset from nearest blade-phase line

def zoom(im, t):
    z = 1.0 + 0.05 * (t / TOTAL)
    w, h = round(W / z), round(H / z)
    x, y = (W - w) // 2, (H - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

def pop_old(layer, k):
    k = max(0.0, min(1.0, k))
    if k <= 0: return None
    e = 1 - (1 - k) ** 3
    sc = 0.94 + 0.06 * e
    l2 = layer.resize((round(W * sc), round(H * sc)), Image.BILINEAR)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(l2, ((W - l2.width) // 2, (H - l2.height) // 2))
    a = np.array(out); a[..., 3] = (a[..., 3] * e).astype(np.uint8)
    return Image.fromarray(a)

def pop(layer, k, over=0.07, base=0.82):
    k = max(0.0, min(1.0, k))
    if k <= 0: return None
    e = 1 - (1 - k) ** 3
    sc = base + (1 - base) * e + over * math.sin(math.pi * min(1, k * 1.15)) * (1 - k * 0.3)
    l2 = layer.resize((max(1, round(W * sc)), max(1, round(H * sc))), Image.BILINEAR)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(l2, ((W - l2.width) // 2, (H - l2.height) // 2))
    a = np.array(out); a[..., 3] = (a[..., 3] * min(1, k * 2.2)).astype(np.uint8)
    return Image.fromarray(a)

def offset(layer, dy):
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(layer, (0, int(round(dy))), layer); return out

VIG = None
RNG = np.random.default_rng(7)
def finish(arr):
    global VIG
    if VIG is None:
        yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx2 - W / 2) / (W / 2), (yy2 - H / 2) / (H / 2))
        VIG = (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
    a = arr.astype(np.float32) * VIG
    a += RNG.normal(0, 4.0, (H, W, 1)).astype(np.float32)
    return np.clip(a, 0, 255).astype(np.uint8)

# ---------- fan (real photo from Flow, keyed and rebuilt from one blade) ----------
TPL = Image.open(D + 'woodfan_tpl.png').convert('RGBA')
TC = TPL.width / 2
SCALE = 1.35
BLADE0 = 90.0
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
    out = fan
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
    # punch zoom + flash on each body flip (applies to picture + fan)
    pz = sum(0.055 * math.exp(-((t - F - 0.04) / 0.11) ** 2) for F in FLIPS[:3])
    if pz > 0.002:
        w2, h2 = round(W / (1 + pz)), round(H / (1 + pz))
        fr = fr.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)
    fl = sum(0.16 * math.exp(-((t - F - 0.10) / 0.06) ** 2) for F in FLIPS[:3])
    if fl > 0.01:
        arr = np.array(fr).astype(np.float32); arr[..., :3] = arr[..., :3] * (1 - fl) + 255 * fl; fr = Image.fromarray(arr.astype(np.uint8))
    starts = [T0 - (INTRO - Q1_IN)] + FLIPS
    seg = max(i for i in range(5) if starts[i] <= t)
    if seg < 4:
        fr.alpha_composite(ov['grad'])
        q = pop(ov[f'q{seg+1}'], (t - starts[seg] - 0.03) / 0.32)
        if q: fr.alpha_composite(q)
        c = pop(CHIP[seg + 1], (t - starts[seg] - 0.10) / 0.28)
        if c: fr.alpha_composite(c)
    shake = (0, 0)
    if t >= END_POP:
        e = pop(ov['endbg'], (t - END_POP) / 0.35, over=0.0, base=0.96)
        if e: fr.alpha_composite(e)
        ts = t - END_POP - 0.25          # SAHI ADHESIVE stamp
        if ts > 0:
            k = min(1, ts / 0.22); sc = 1.6 - 0.6 * (1 - (1 - k) ** 3)
            l2 = ov['endl2'].resize((round(W * sc), round(H * sc)), Image.BILINEAR)
            o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            cy = 560  # centre of the stamp text
            o.paste(l2, (round(W / 2 - W * sc / 2), round(cy - cy * sc)), l2)
            a2 = np.array(o); a2[..., 3] = (a2[..., 3] * min(1, k * 1.5)).astype(np.uint8); fr.alpha_composite(Image.fromarray(a2))
        tb = t - END_POP - 0.55          # bags drop with bounce
        if tb > 0:
            if tb < 0.30: dy = -1300 * (1 - tb / 0.30) ** 2
            else:
                u = tb - 0.30; dy = -60 * abs(math.sin(u * 9)) * math.exp(-u * 7)
            fr.alpha_composite(offset(ov['endbags'], dy))
        for tl, amp in ((END_POP + 0.47, 10), (END_POP + 0.85, 16)):
            u = t - tl
            if 0 < u < 0.3:
                dmp = amp * math.exp(-u * 14)
                shake = (dmp * math.sin(u * 90), dmp * math.cos(u * 70))
    out = fr.convert('RGB')
    if shake != (0, 0):
        out = out.transform((W, H), Image.AFFINE, (1, 0, shake[0], 0, 1, shake[1]), Image.BILINEAR)
    return Image.fromarray(finish(np.array(out)))



# ---------- remote-click intro ----------
import glob
REM = sorted(glob.glob(D + 'rem/*.jpg'))
def rem_frame(src_t):
    i = max(0, min(len(REM) - 1, int(round(src_t * 30))))
    a = np.array(Image.open(REM[i]).convert('RGB')).astype(np.float32)
    for x0, y0, w, h, dx in ((885, 1725, 120, 120, -150), (1000, 1860, 80, 60, -110)):
        patch = a[y0:y0 + h, x0 + dx:x0 + dx + w].copy()
        yy3, xx3 = np.mgrid[0:h, 0:w]
        m = np.clip(1 - (np.maximum(abs(xx3 - w / 2) / (w / 2), abs(yy3 - h / 2) / (h / 2)) - 0.7) / 0.3, 0, 1)[..., None]
        a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - m) + patch * m
    return Image.fromarray(a.astype(np.uint8))
Q1_IN = 2.05
A0 = 60.0            # static fan: a gap right over him, blades clear of his body
CLICK = 1.55         # intro time of the thumb press
T_SPIN = 1.2         # motor spin-up
def find_t0():
    best = None
    for k in range(1, 2000):
        t = k / 1000
        w = (theta(t + 1e-3) - theta(t - 1e-3)) / 2e-3
        err = abs((theta(t) - A0) - w * T_SPIN / 2)
        if best is None or err < best[0]: best = (err, t, w)
        if theta(t) > 115: break
    return best[1], best[2]
T0, W0 = find_t0()
INTRO = CLICK + T_SPIN
def intro_angle(u):
    if u <= CLICK: return A0
    x = min(u - CLICK, T_SPIN)
    return A0 + W0 * x * x / (2 * T_SPIN)
def intro_src(u):        # map intro time -> Veo clip time (lift+click real speed, lowering faster)
    if u <= 1.7: return 0.9 + u
    return 4.2 + (u - 1.7) * 1.6
def fan_at_angles(angles):
    acc = None
    for a in angles:
        L = np.asarray(_fan_at(a)).astype(np.float32)
        acc = L if acc is None else acc + L
    return Image.fromarray((acc / len(angles)).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(3.0))
LOOK1 = None
def intro_frame(u):
    global LOOK1
    if LOOK1 is None: LOOK1 = zoom(looks[0], T0)
    pic = rem_frame(intro_src(u))
    k = min(1, max(0, (u - 2.2) / 0.5))       # crossfade into the still under the moving fan
    if k > 0: pic = Image.blend(pic, LOOK1, k)
    fr = pic.convert('RGBA')
    angs = [intro_angle(u - 0.5 / FPS * j / 2) for j in range(3)]
    fr.alpha_composite(fan_at_angles(angs))
    if u >= Q1_IN:
        fr.alpha_composite(ov['grad'])
        q = pop(ov['q1'], (u - Q1_IN - 0.03) / 0.32)
        if q: fr.alpha_composite(q)
        c = pop(CHIP[1], (u - Q1_IN - 0.10) / 0.28)
        if c: fr.alpha_composite(c)
    return Image.fromarray(finish(np.array(fr.convert('RGB'))))

if ONLY:
    for t in ONLY:
        (intro_frame(t) if t < INTRO else frame(T0 + t - INTRO)).save(f'{D}v7_{t}.jpg', quality=88)
    print('T0', round(T0, 3), 'W0', round(W0, 1), 'INTRO', INTRO)
    sys.exit()

n_intro = round(INTRO * FPS); n_main = round((TOTAL - T0) * FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.tmp.mp4']
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(n_intro): p.stdin.write(intro_frame(f / FPS).tobytes())
for f in range(n_main): p.stdin.write(frame(T0 + f / FPS).tobytes())
p.stdin.close(); p.wait()
import os; os.replace(OUT + '.tmp.mp4', OUT)
print('T0', T0, 'INTRO', INTRO, 'frames', n_intro + n_main)
