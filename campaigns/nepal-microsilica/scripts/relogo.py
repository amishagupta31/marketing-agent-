import numpy as np, cv2
from PIL import Image

NAVY = Image.open('/home/claude/v2/logo/navy.png').convert('RGBA')


def replace_print(img, box, logo_w, center=None, dil=None):
    a = np.asarray(img.convert('RGB')).astype(np.uint8).copy()
    x0, y0, x1, y1 = box
    roi = a[y0:y1, x0:x1].astype(np.int16)
    r, g, b = roi[..., 0], roi[..., 1], roi[..., 2]
    lum = (r * 3 + g * 6 + b) // 10
    m = ((b > r + 8) | (lum < 95)).astype(np.uint8) * 255
    k = dil or max(3, (x1 - x0) // 90)
    m = cv2.dilate(m, np.ones((k, k), np.uint8), iterations=2)
    full = np.zeros(a.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
    # low-res inpaint for fill
    s = 4 if (x1 - x0) > 300 else 1
    small = cv2.resize(a, (a.shape[1] // s, a.shape[0] // s), interpolation=cv2.INTER_AREA)
    ms = cv2.resize(full, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8))
    filled = cv2.inpaint(small, ms, 6, cv2.INPAINT_TELEA)
    filled = cv2.resize(filled, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 3.5, a.shape[:2])[..., None]
    filled = np.clip(filled.astype(np.float32) + noise, 0, 255)
    soft = cv2.GaussianBlur(full, (0, 0), 1.5).astype(np.float32)[..., None] / 255
    out = a * (1 - soft) + filled * soft
    out = out.astype(np.uint8)
    # logo, multiply blend
    lw = logo_w
    lg = NAVY.resize((lw, int(NAVY.size[1] * lw / NAVY.size[0])), Image.LANCZOS)
    la = np.asarray(lg).astype(np.float32)
    al = cv2.GaussianBlur(la[..., 3], (0, 0), 0.6) / 255 * 0.93
    ink = la[..., :3]
    cx, cy = center or ((x0 + x1) // 2, (y0 + y1) // 2)
    lx, ly = cx - lw // 2, cy - lg.size[1] // 2
    reg = out[ly:ly + lg.size[1], lx:lx + lw].astype(np.float32)
    mult = reg * ink / 255
    reg = reg * (1 - al[..., None]) + mult * al[..., None]
    out[ly:ly + lg.size[1], lx:lx + lw] = np.clip(reg, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


if __name__ == '__main__':
    S = '/home/claude/v2/src/'
    b = Image.open(S + 'Industrial_sack_with_powder_burst_c447da9f_2K.png').convert('RGB')
    b2 = replace_print(b, (440, 1060, 1075, 1290), 600, center=(757, 1172))
    b2.save(S + 'bag_logo.png')
    t = Image.open(S + 'gomax_test_tunnel.png').convert('RGB')
    t2 = replace_print(t, (290, 832, 475, 900), 168, center=(382, 866), dil=3)
    t2.save(S + 'tunnel_logo.png')
    b2.crop((380, 980, 1140, 1340)).save('/tmp/bl1.jpg')
    t2.crop((260, 780, 520, 920)).resize((520, 280)).save('/tmp/bl2.jpg')
