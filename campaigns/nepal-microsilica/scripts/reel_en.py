import sys
sys.path.insert(0, '/home/claude/v2')
from video import *

MODE = sys.argv[1] if len(sys.argv) > 1 else 'prev'
BR = Ov(brand_layer(), 0, 999, fade=0, rise=0)
TUN = Image.open(S + 'tunnel_logo.png').convert('RGB')


def cap(lines, t0, t1, y=1660, size=60):
    rows = [(l, F('InterDisplay-Bold', size), WHITE if i == 0 else SAND, None) for i, l in enumerate(lines)]
    return Ov(caption_layer(rows, y_base=y), t0, t1, fade=0.15, rise=0)


def big(lines, t0, t1, y0=380, size=92):
    rows = [(l, F('InterDisplay-Black', size), c, None, int(size*1.13)) for l, c in lines]
    return Ov(title_layer(rows, y0=y0), t0, t1, fade=0.22)


O = 0.3  # VO offset
A_ovs = [BR, big([('Building concrete', WHITE), ('above M50?', SAND)], 0.25, 2.2),
         big([('Add GoMax', WHITE), ('Micro Silica.', SAND)], 2.3, 4.3)]
A = lambda: src_frames(S + 'gomax_hook_logo.mp4', 0, 4.3)

B_ovs = [BR, cap(['Silica content above 92%.'], 0.0, 2.3),
         cap(['Pure, densified,', 'factory-direct.'], 2.5, 4.9)]
B = lambda: src_frames(S + 'gomax_scene2.mp4', 0.0, 4.9)

C_ovs = [BR, cap(['For tunnels, hydropower', 'and bridges in Nepal.'], 0.05, 3.0)]
C = lambda: still_frames(TUN, 3.0, 1.0, 1.10, fy=0.6)

D_ovs = [BR, big([('Tap below and get', WHITE), ('the rate on WhatsApp.', SAND)], 0.1, 3.8, y0=380, size=82),
         Ov(cta_layer(1640), 0.0, 3.8, fade=0.3)]
D = lambda: src_frames(S + 'gomax_hook_logo.mp4', 4.5, 3.8, speed=0.9)

if MODE == 'prev':
    preview('eA', A(), A_ovs, [1.0, 3.0])
    preview('eB', B(), B_ovs, [1.0, 3.5])
    preview('eC', C(), C_ovs, [1.5])
    preview('eD', D(), D_ovs, [2.0])
else:
    parts = [render_scene('enA', A(), A_ovs, 4.3), render_scene('enB', B(), B_ovs, 4.9),
             render_scene('enC', C(), C_ovs, 3.0), render_scene('enD', D(), D_ovs, 3.8)]
    concat(parts, T + 'en_video.mp4')
