import sys, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/v2')
from relogo import replace_print
from PIL import Image
W, H = 720, 1280
src = 'src/gomax_hook.mp4'
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', 'src/gomax_hook_logo.part.mp4'], stdin=subprocess.PIPE)
tmpl = None
i = 0
offs = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
    if tmpl is None:
        tmpl = g[620:760, 220:500].copy()
        dx = dy = 0
    else:
        r = cv2.matchTemplate(g[580:800, 180:540], tmpl, cv2.TM_CCOEFF_NORMED)
        _, _, _, (mx, my) = cv2.minMaxLoc(r)
        dx, dy = mx - 40, my - 40
    offs.append((dx, dy))
    out = replace_print(Image.fromarray(f), (205 + dx, 502 + dy, 516 + dx, 618 + dy), 286, center=(360 + dx, 558 + dy), dil=4)
    enc.stdin.write(np.asarray(out).tobytes())
    i += 1
enc.stdin.close(); enc.wait()
import os; os.replace('src/gomax_hook_logo.part.mp4', 'src/gomax_hook_logo.mp4')
print(i, 'frames; offset range', min(o[0] for o in offs), max(o[0] for o in offs), min(o[1] for o in offs), max(o[1] for o in offs))
