import sys
sys.path.insert(0, '/home/claude/v2')
from video import *

MODE = sys.argv[1] if len(sys.argv) > 1 else 'prev'
BR = Ov(brand_layer(), 0, 999, fade=0, rise=0)
EN = lambda s: F('InterDisplay-SemiBold', s)


def sub(ne, en, t0, t1, y=1660):
    return Ov(caption_layer([(ne, F('InterDisplay-Bold', 52), WHITE, DV(52)),
                             (en, EN(38), SAND, None)], y_base=y), t0, t1, fade=0.18, rise=0)


# --- scene A: hook 3s
hook = 'M50 भन्दा माथिको कंक्रीट?'
A_ovs = [BR,
         Ov(title_layer([(hook, F('InterDisplay-Black', 84), WHITE, DV(84), 96),
                         ('Concrete above M50?', EN(46), SAND, None, 0)], y0=360), 0.25, 3.0, fade=0.3)]
A = lambda: src_frames(S + 'gomax_hook_logo.mp4', 0, 3.0)

# --- scene B: engineers talk (8s)
B_ovs = [BR,
         Ov(title_layer([('TUNNEL SITE · NEPAL', F('Inter-SemiBold', 28), SAND, None, 0)], y0=250), 0.1, 2.5, fade=0.3, rise=0),
         sub('सर, सुरुङको लाइनिङका लागि', 'Sir, the tunnel lining needs', 0.6, 4.3),
         sub('M50 भन्दा बलियो कंक्रीट चाहिन्छ। के गर्ने?', 'concrete stronger than M50. What do we do?', 4.4, 7.9)]
B = lambda: src_frames(S + 'gomax_scene1.mp4', 0, 8.0)

# --- scene C: pour (8s)
C_ovs = [BR,
         sub('यसमा GoMax माइक्रो सिलिका हाल्नुहोस्।', 'Add GoMax Micro Silica to it.', 0.2, 4.0),
         sub('हाई स्ट्रेन्थ कंक्रीट पक्का पाउनुहुन्छ।', 'You’ll get high-strength concrete, guaranteed.', 4.1, 7.9)]
C = lambda: src_frames(S + 'gomax_scene2.mp4', 0, 8.0)

# --- scene D: end card (8.2s) over slowed hook tail, VO ne_end
def DT(ls, en, t0, t1):
    rows = [(l, F('InterDisplay-Black', 70), WHITE, DV(70), 88) for l in ls] + [(en, EN(42), SAND, None, 0)]
    return Ov(title_layer(rows, y0=360), t0, t1, fade=0.22)


D_ovs = [BR,
         DT(['सिलिका 92% भन्दा बढी।'], 'Silica above 92%.', 0.0, 2.66),
         DT(['एकदम शुद्ध, बलियो', 'कंक्रीटको ग्यारेन्टी।'], 'Totally pure. Strong concrete, guaranteed.', 2.68, 5.26),
         DT(['दर जान्न अहिले नै', 'WhatsApp गर्नुहोस्।'], 'WhatsApp now to get the rate.', 5.28, 8.3),
         Ov(cta_layer(1640, label='दरका लागि WhatsApp गर्नुहोस्', dfont=DV(36)), 5.2, 8.3, fade=0.3)]
D = lambda: src_frames(S + 'gomax_hook_logo.mp4', 3.0, 8.2, speed=0.6)

# fix: second-line titles sit under the first line's English; move English below both lines
if MODE == 'prev':
    preview('A', A(), A_ovs, [1.5])
    preview('B', B(), B_ovs, [1.0, 6.0])
    preview('C', C(), C_ovs, [2.0, 6.0])
    preview('D', D(), D_ovs, [1.5, 4.5, 7.5])
else:
    parts = [render_scene('neA', A(), A_ovs, 3), render_scene('neB', B(), B_ovs, 8),
             render_scene('neC', C(), C_ovs, 8), render_scene('neD', D(), D_ovs, 8.2)]
    concat(parts, T + 'ne_video.mp4')
