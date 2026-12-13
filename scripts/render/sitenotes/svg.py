"""Line-diagram helpers (viewBox 0 0 888 560)."""
CH = "#1D1E20"; CO = "#D46A4A"; COL = "#E7947B"; NV = "#1B3352"
CR = "#EAE2D5"; CR2 = "#DCD1C0"; GR = "#9A948B"; WH = "#FBF8F3"
F = "font-family:'Space Mono';font-weight:700"

def svg(inner, dark=False):
    return f"<svg viewBox='0 0 888 560' xmlns='http://www.w3.org/2000/svg'>{inner}</svg>"

def t(x, y, s, size=26, fill=CH, anchor="middle", extra=""):
    return f"<text x='{x}' y='{y}' text-anchor='{anchor}' style=\"{F};font-size:{size}px;letter-spacing:2px\" fill='{fill}' {extra}>{s}</text>"

def tick(x, y, c=NV, s=1.0):
    return f"<g transform='translate({x},{y}) scale({s})'><circle r='26' fill='{c}'/><path d='M-11 1 L-3 9 L12 -8' stroke='#fff' stroke-width='5' fill='none' stroke-linecap='round' stroke-linejoin='round'/></g>"

def cross(x, y, c=CO, s=1.0):
    return f"<g transform='translate({x},{y}) scale({s})'><circle r='26' fill='{c}'/><path d='M-9 -9 L9 9 M9 -9 L-9 9' stroke='#fff' stroke-width='5' stroke-linecap='round'/></g>"

def ribs(x0, x1, y, h=14, w=22, gap=10, fill=GR, missing=()):
    out = []; x = x0; k = 0
    while x + w <= x1:
        if k not in missing:
            out.append(f"<path d='M{x} {y} L{x+w/2} {y-h} L{x+w} {y} Z' fill='{fill}'/>")
        x += w + gap; k += 1
    return "".join(out)

def arrow(x1, y1, x2, y2, c=CH, w=3):
    import math
    a = math.atan2(y2 - y1, x2 - x1); L = 16
    p1 = (x2 - L * math.cos(a - .45), y2 - L * math.sin(a - .45)); p2 = (x2 - L * math.cos(a + .45), y2 - L * math.sin(a + .45))
    return (f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{c}' stroke-width='{w}' stroke-linecap='round'/>"
            f"<path d='M{x2} {y2} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z' fill='{c}'/>")
