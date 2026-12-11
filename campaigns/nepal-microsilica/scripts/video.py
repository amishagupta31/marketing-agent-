import sys, os, subprocess
sys.path.insert(0, '/home/claude/v2')
from lib import *
import numpy as np, cv2
from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 30
S = '/home/claude/v2/src/'
T = '/home/claude/v2/tmp/'
os.makedirs(T, exist_ok=True)
DV = lambda s, w=700: F('deva%d' % w, s)


def layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def to_np(im):
    a = np.asarray(im).astype(np.uint16)
    return a[..., :3], a[..., 3:4]


def grad_layer(stops, color=(6, 6, 6)):
    m = vgrad(W, H, stops)
    im = Image.new('RGBA', (W, H), color + (0,))
    im.putalpha(m)
    return im


def brand_layer(dark_top=True):
    im = grad_layer([(0, 200), (0.13, 120), (0.22, 0), (0.70, 0), (0.86, 200), (1, 235)]) if dark_top else layer()
    d = ImageDraw.Draw(im)
    brand(d, im, 70, 150, 0.85, right=W - 70)
    return im


def caption_layer(lines, y_base=1640, gap=12):
    """lines: list of (text, font, color, dfont). Drawn centred, bottom line baseline at y_base."""
    im = grad_layer([(0, 0), (0.72, 0), (0.79, 150), (0.93, 170), (1, 170)])
    d = ImageDraw.Draw(im)
    # measure heights
    hs = [int(f.size * 1.32) for t, f, c, df in lines]
    y = y_base - sum(hs[1:]) - gap * (len(lines) - 1)
    for (t, f, c, df), h in zip(lines, hs):
        # soft shadow
        sh = layer(); sd = ImageDraw.Draw(sh)
        text(sd, (W // 2 + 2, y + 3), t, f, (0, 0, 0, 200), dfont=df, anchor='ms')
        im.alpha_composite(sh)
        text(d, (W // 2, y), t, f, c, dfont=df, anchor='ms')
        y += h + gap
    return im


def title_layer(rows, y0=330, x=70, back=True):
    """rows: list of (text, font, color, dfont, advance)"""
    tot = sum(r[4] for r in rows)
    if back:
        a, b = (y0 - 160) / H, (y0 + tot + 120) / H
        im = grad_layer([(0, 0), (max(a, 0.001), 0), (a + 0.05, 165), (b - 0.04, 165), (b, 0), (1, 0)])
    else:
        im = layer()
    d = ImageDraw.Draw(im)
    y = y0
    for t, f, c, df, adv in rows:
        text(d, (x, y), t, f, c, dfont=df)
        y += adv
    return im


def cta_layer(y=1640, label='WhatsApp for rate & TDS', dfont=None):
    im = layer()
    cta(im, W // 2, y, W - 150, 124, label=label, dfont=dfont)
    return im


class Ov:
    def __init__(self, im, t0, t1, fade=0.25, rise=24):
        self.c, self.a = to_np(im)
        self.t0, self.t1, self.fade, self.rise = t0, t1, fade, rise

    def k(self, t):
        if t < self.t0 or t > self.t1:
            return 0.0
        return min(1.0, (t - self.t0) / self.fade, (self.t1 - t) / self.fade) if self.fade > 0 else 1.0


def comp(frame, ovs, t):
    out = frame.astype(np.uint16)
    for o in ovs:
        k = o.k(t)
        if k <= 0:
            continue
        c, a = o.c, o.a
        if o.rise and k < 1:
            dy = int((1 - k) * o.rise)
            c = np.roll(c, dy, 0); a = np.roll(a, dy, 0)
        ak = (a * int(k * 256)) >> 8
        out = (out * (255 - ak) + c * ak) // 255
    return out.astype(np.uint8)


def src_frames(path, start, dur, speed=1.0):
    vf = f'setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.03'
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur * speed), '-i', path, '-vf', vf,
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = int(round(dur * FPS))
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            yield last
            continue
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield last
    p.stdout.close(); p.wait()


def still_frames(img, dur, z0=1.0, z1=1.12, fy=0.5):
    base = cover(img, int(W * 1.2), int(H * 1.2), fy=fy)
    bw, bh = base.size
    arr = np.asarray(base)
    n = int(round(dur * FPS))
    for i in range(n):
        u = i / max(n - 1, 1)
        u = u * u * (3 - 2 * u)
        z = z0 + (z1 - z0) * u
        sc = (W / bw) * 1.2 * z / 1.2 * (bw / W) / 1.0
        # crop window size in base pixels
        cw, ch = W * 1.2 / z / 1.2 * (bw / (W * 1.2)) * 1.2, H * 1.2 / z / 1.2 * (bh / (H * 1.2)) * 1.2
        cw, ch = bw / (1.2 * z) * 1.0, bh / (1.2 * z)
        x0 = (bw - cw) / 2; y0 = (bh - ch) * fy
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
        yield cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR)


def render_scene(name, frames, ovs, dur):
    out = T + name + '.mp4'
    tmp = T + name + '.part.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, fr in enumerate(frames):
        t = i / FPS
        p.stdin.write(comp(fr, ovs, t).tobytes())
    p.stdin.close(); p.wait()
    assert p.returncode == 0
    os.replace(tmp, out)
    print('scene', name)
    return out


def preview(name, frames, ovs, times):
    frames = list(frames)
    for t in times:
        i = min(int(t * FPS), len(frames) - 1)
        Image.fromarray(comp(frames[i], ovs, t)).save(T + f'prev_{name}_{t:.1f}.jpg', quality=85)


def concat(parts, out):
    lst = T + 'list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
