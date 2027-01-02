"""SMC Alpha Trading - Holiday Special reel (Opening Range Breakout), same look as Lesson 1.
python render.py <voice_dir> <out.mp4> [--sheet sheet.jpg]"""
import json, math, subprocess, sys, wave, pathlib
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = str(pathlib.Path.home() / ".fonts/BalooTammudu2.ttf")
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
BG, DARK, RED, GREEN, COIN = map(hexc, ["#f5e4c1", "#2d1711", "#c9301f", "#1e7447", "#efa41e"])
FACE, HAIR, NECK, EYEW, MOUTH, CREAM = map(hexc, ["#a3653f", "#2a140e", "#6e3e25", "#fff8ec", "#581410", "#f5e4c1"])
LINE = hexc("#d9c6a0")
LESSON = "Holiday Special · Strategy"

_fc = {}
def font(size, wt="ExtraBold"):
    k = (size, wt)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        f.set_variation_by_name(wt); _fc[k] = f
    return _fc[k]

_tc = {}
def text_surface(txt, size, color, wt="ExtraBold"):
    k = (txt, size, color, wt)
    if k in _tc: return _tc[k]
    f = font(size, wt)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=f, fill=tuple(int(c * 255) for c in color) + (255,))
    a = np.asarray(im).astype(np.uint16)
    pm = a.copy(); pm[..., :3] = a[..., :3] * a[..., 3:4] // 255
    bgra = np.ascontiguousarray(pm[..., [2, 1, 0, 3]].astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)
    _tc[k] = (s, im.width, im.height, bgra)
    return _tc[k]

def draw_text(cr, txt, size, color, cx, cy, alpha=1.0, scale=1.0, wt="ExtraBold", anchor="c"):
    s, w, h, _ = text_surface(txt, size, color, wt)
    cr.save(); cr.translate(cx, cy); cr.scale(scale, scale)
    x = -w / 2 if anchor == "c" else (0 if anchor == "l" else -w)
    cr.set_source_surface(s, x, -h / 2); cr.paint_with_alpha(alpha); cr.restore()
    return w, h

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def col(cr, c, a=1.0): cr.set_source_rgba(*c, a)
def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def pop(t, d=0.35):
    t = min(max(t / d, 0), 1)
    return 1 + 0.12 * math.sin(t * math.pi) if t < 1 else 1.0

def header(cr):
    w, h = text_surface(LESSON, 36, CREAM)[1:3]
    rrect(cr, 70, 236, w + 44, 76, 38); col(cr, DARK); cr.fill()
    draw_text(cr, LESSON, 36, CREAM, 70 + 22 + w / 2, 274)
    draw_text(cr, "SMC Alpha Trading", 36, DARK, 1010, 276, anchor="r")

def caption(cr, txt, t):
    w, h = text_surface(txt, 54, CREAM)[1:3]
    bw = min(w + 90, 980); x = (W - bw) / 2; a = ease(t / 0.2)
    rrect(cr, x, 1392, bw, 112, 30); col(cr, DARK, a); cr.fill()
    sc = min(1.0, (bw - 70) / w)
    draw_text(cr, txt, 54, CREAM, W / 2, 1450, alpha=a, scale=sc)

def title(cr, lines, t):
    ys = [470, 650] if len(lines) == 2 else [520]
    for i, ((txt, c, size), y) in enumerate(zip(lines, ys)):
        tt = t - 0.08 * i
        w = text_surface(txt, size, c)[1]
        sc = min(1.0, 960 / w) * (pop(tt) if tt > 0 else 0.9)
        draw_text(cr, txt, size, c, W / 2, y, alpha=ease(tt / 0.2), scale=sc)

def disclaimer(cr):
    draw_text(cr, "నేర్చుకోవడానికి మాత్రమే. పెట్టుబడి సలహా కాదు.", 32, DARK, W / 2, 1318, wt="SemiBold")
    draw_text(cr, "We are not SEBI registered analysts.", 32, DARK, W / 2, 1358, wt="SemiBold")

# ---------------------------------------------------------------- character
def person(cr, cx, cy, s=1.0, mood="smile", shirt=GREEN, t=0.0, hands=False):
    cr.save(); cr.translate(cx, cy + 4 * math.sin(t * 2.2)); cr.scale(s, s)
    # shoulders
    cr.save(); cr.translate(0, 340); cr.scale(1, 0.56); cr.arc(0, 0, 276, math.pi, 2 * math.pi); cr.restore()
    col(cr, shirt); cr.fill()
    cr.rectangle(-60, 180, 120, 34); col(cr, NECK); cr.fill()
    for ex in (-218, 218): cr.arc(ex, 28, 38, 0, 2 * math.pi); col(cr, FACE); cr.fill()
    cr.arc(0, 15, 185, 0, 2 * math.pi); col(cr, FACE); cr.fill()
    # hair
    cr.save(); cr.arc(0, 0, 195, math.pi * 1.02, math.pi * 1.98); cr.line_to(190, -20)
    cr.curve_to(120, -95, -120, -95, -192, -30); cr.close_path(); col(cr, HAIR); cr.fill(); cr.restore()
    blink = (t % 3.1) > 2.95
    for ex in (-70, 70):
        if blink:
            cr.set_line_width(10); cr.move_to(ex - 30, 0); cr.line_to(ex + 30, 0); col(cr, HAIR); cr.stroke(); continue
        r = 50 if mood == "wow" else 46
        cr.arc(ex, 0, r, 0, 2 * math.pi); col(cr, EYEW); cr.fill()
        px = ex + (12 if mood == "think" else 0); py = -12 if mood == "think" else (8 if mood == "sad" else 0)
        cr.arc(px, py, 18, 0, 2 * math.pi); col(cr, HAIR); cr.fill()
    if mood in ("sad", "worry"):
        cr.set_line_width(9); col(cr, HAIR)
        for sx in (-1, 1): cr.move_to(sx * 40, -70); cr.line_to(sx * 105, -52 if mood == "sad" else -85); cr.stroke()
    col(cr, MOUTH)
    if mood == "wow":
        cr.save(); cr.translate(0, 95); cr.scale(1, 1.35); cr.arc(0, 0, 36, 0, 2 * math.pi); cr.restore(); cr.fill()
    elif mood in ("smile", "happy"):
        cr.move_to(-62, 80); cr.curve_to(-40, 150 if mood == "happy" else 128, 40, 150 if mood == "happy" else 128, 62, 80)
        cr.close_path(); cr.fill()
        if mood == "happy":
            cr.move_to(-50, 82); cr.line_to(50, 82); cr.line_to(46, 96); cr.line_to(-46, 96); cr.close_path(); col(cr, EYEW); cr.fill()
    elif mood in ("sad", "worry"):
        cr.set_line_width(11); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(-45, 118); cr.curve_to(-20, 92, 20, 92, 45, 118); cr.stroke()
    elif mood == "think":
        cr.set_line_width(11); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(-30, 105); cr.line_to(35, 98); cr.stroke()
    if hands:
        col(cr, FACE); cr.move_to(-30, 330); cr.line_to(0, 210); cr.line_to(30, 330); cr.close_path(); cr.fill()
        cr.set_line_width(5); col(cr, NECK); cr.move_to(0, 215); cr.line_to(0, 328); cr.stroke()
    cr.restore()

def heart(cr, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, 10); cr.curve_to(-30, -12, -12, -34, 0, -16); cr.curve_to(12, -34, 30, -12, 0, 10)
    col(cr, RED, a); cr.fill(); cr.restore()

def building(cr, x, y, w, h, c, a=1.0):
    rrect(cr, x, y, w, h, 6); col(cr, c, a); cr.fill()
    for r in range(3):
        for k in range(2):
            cr.rectangle(x + w * (0.2 + 0.4 * k), y + h * (0.15 + 0.27 * r), w * 0.22, h * 0.14); col(cr, CREAM, a); cr.fill()

def chart(cr, pts, color, frac, x0=150, x1=930, y0=900, y1=1220, face=None, t=0):
    for k in range(4):
        yy = y0 + (y1 - y0) * k / 3; cr.move_to(x0, yy); cr.line_to(x1, yy)
    cr.set_line_width(2); col(cr, LINE); cr.stroke()
    n = len(pts) - 1; upto = frac * n
    cr.set_line_width(12); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    P = [(x0 + (x1 - x0) * i / n, y1 - (y1 - y0) * v) for i, v in enumerate(pts)]
    cr.move_to(*P[0]); last = P[0]
    for i in range(1, n + 1):
        if i <= upto: cr.line_to(*P[i]); last = P[i]
        else:
            f = upto - (i - 1)
            if f > 0: last = (P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f); cr.line_to(*last)
            break
    col(cr, color); cr.stroke()
    if face: person(cr, last[0] + 20, last[1] - 40, 0.22, face, GREEN if face == "happy" else RED, t)

def basket(cr, cx, y, fill_n, label=None, a=1.0, t=0):
    # balls inside (drawn first, peeking out of the top)
    rng = np.random.default_rng(3)
    for i in range(int(fill_n)):
        bx = cx - 210 + (i % 10) * 46 + rng.uniform(-6, 6); by = y + 30 - (i // 10) * 40 + rng.uniform(-5, 5)
        cr.arc(bx, by, 20, 0, 2 * math.pi); col(cr, [COIN, GREEN, RED][i % 3], a); cr.fill()
    cr.move_to(cx - 290, y); cr.line_to(cx + 290, y); cr.line_to(cx + 230, y + 260); cr.line_to(cx - 230, y + 260); cr.close_path()
    col(cr, hexc("#8a5a33"), a); cr.fill()
    cr.set_line_width(6); col(cr, hexc("#6b4224"), a)
    for k in range(1, 4): yy = y + 65 * k; cr.move_to(cx - 290 + 15 * k, yy); cr.line_to(cx + 290 - 15 * k, yy); cr.stroke()
    rrect(cr, cx - 300, y - 22, 600, 34, 17); col(cr, hexc("#6b4224"), a); cr.fill()
    if label:
        rrect(cr, cx - 170, y + 80, 340, 100, 22); col(cr, GREEN, a); cr.fill()
        draw_text(cr, label, 66, CREAM, cx, y + 132, alpha=a)

def card(cr, x, y, w, h, fill, lines, a=1.0, s=1.0):
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(s, s)
    rrect(cr, -w / 2, -h / 2, w, h, 26); col(cr, fill, a); cr.fill()
    rrect(cr, -w / 2, -h / 2, w, h, 26); cr.set_line_width(6); col(cr, DARK, a); cr.stroke()
    ys = np.linspace(-h / 2 + h / (len(lines) + 1), h / 2 - h / (len(lines) + 1), len(lines))
    for (txt, size, c), yy in zip(lines, ys): draw_text(cr, txt, size, c, 0, yy, alpha=a)
    cr.restore()

# ---------------------------------------------------------------- scenes
def scoreboard(cr, x, y, w, h, score, a=1.0, label="TEAM SCORE"):
    rrect(cr, x, y, w, h, 26); col(cr, DARK, a); cr.fill()
    draw_text(cr, label, 40, COIN, x + w / 2, y + 55, alpha=a)
    draw_text(cr, score, 110, CREAM, x + w / 2, y + h / 2 + 35, alpha=a)

def arrow(cr, x, y, up, c, a=1.0, s=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s if up else -s)
    cr.move_to(0, -90); cr.line_to(70, -10); cr.line_to(28, -10); cr.line_to(28, 80); cr.line_to(-28, 80); cr.line_to(-28, -10); cr.line_to(-70, -10)
    cr.close_path(); col(cr, c, a); cr.fill(); cr.restore()


def tick(cr, x, y, s, c, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(-40, 0); cr.line_to(-10, 32); cr.line_to(45, -38); col(cr, c, a); cr.stroke(); cr.restore()

def cross(cr, x, y, s, c, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-35, -35); cr.line_to(35, 35); cr.move_to(35, -35); cr.line_to(-35, 35); col(cr, c, a); cr.stroke(); cr.restore()

def plot_land(cr, cx, cy, a=1.0, price=None, pc=DARK):
    # plot of land with fence and sign board
    cr.move_to(cx - 260, cy + 120); cr.line_to(cx + 260, cy + 120); cr.line_to(cx + 200, cy); cr.line_to(cx - 200, cy); cr.close_path()
    col(cr, hexc("#9cc46a"), a); cr.fill()
    cr.set_line_width(8); col(cr, hexc("#8a5a33"), a)
    for k in range(9):
        x = cx - 200 + 50 * k; cr.move_to(x, cy); cr.line_to(x, cy - 50); cr.stroke()
    cr.move_to(cx - 205, cy - 35); cr.line_to(cx + 205, cy - 35); cr.stroke()
    cr.rectangle(cx - 8, cy - 180, 16, 150); col(cr, hexc("#6b4224"), a); cr.fill()
    rrect(cr, cx - 130, cy - 260, 260, 100, 16); col(cr, EYEW, a); cr.fill()
    rrect(cr, cx - 130, cy - 260, 260, 100, 16); cr.set_line_width(5); col(cr, DARK, a); cr.stroke()
    draw_text(cr, price or "PLOT", 52, pc, cx, cy - 210, alpha=a)


def nifty_board(cr, val, a=1.0, x=290, y=830, w=500, h=260, c=CREAM, label="NIFTY"):
    scoreboard(cr, x, y, w, h, val, a, label)

def eq_row(cr, items, t, y=860, h=260, step=0.9):
    # items: list of (w, fill, lines) or ("op", text); laid out centred
    tot = sum(it[0] if it[0] != "op" else 70 for it in items) + 20 * (len(items) - 1)
    x = (W - tot) / 2
    for i, it in enumerate(items):
        tt = t - 0.15 - step * i
        if it[0] == "op":
            if tt > 0: draw_text(cr, it[1], 90, DARK, x + 35, y + h / 2, alpha=ease(tt / 0.2))
            x += 70 + 20; continue
        w, fill, lines = it
        if tt > 0: card(cr, x, y, w, h, fill, lines, ease(tt / 0.2), pop(tt))
        x += w + 20


def calendar(cr, x, y, w, h, label, a=1.0, s=1.0, mark=None):
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(s, s)
    rrect(cr, -w / 2, -h / 2, w, h, 22); col(cr, EYEW, a); cr.fill()
    rrect(cr, -w / 2, -h / 2, w, h * 0.3, 22); col(cr, RED, a); cr.fill()
    cr.rectangle(-w / 2, -h / 2 + h * 0.18, w, h * 0.12); col(cr, RED, a); cr.fill()
    rrect(cr, -w / 2, -h / 2, w, h, 22); cr.set_line_width(6); col(cr, DARK, a); cr.stroke()
    for rx in (-w * 0.25, w * 0.25):
        rrect(cr, rx - 9, -h / 2 - 22, 18, 44, 9); col(cr, DARK, a); cr.fill()
    sz = int(h * 0.36); tw = text_surface(label, sz, DARK)[1]
    draw_text(cr, label, sz, DARK, 0, h * 0.16, alpha=a, scale=min(1.0, 0.85 * w / tw))
    if mark == "x": cross(cr, w * 0.3, h * 0.25, 0.8, RED, a)
    if mark == "o":
        cr.save(); cr.translate(0, h * 0.16); cr.scale(w * 0.46, h * 0.22); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_line_width(8); col(cr, RED, a); cr.stroke()
    cr.restore()



def egg(cr, x, y, s=1.0, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s * 0.8, s)
    cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore(); col(cr, EYEW, a); cr.fill_preserve()
    cr.set_line_width(3); col(cr, hexc("#c8a878"), a); cr.stroke()

def egg_tray(cr, cx, cy, n, a=1.0):
    rrect(cr, cx - 330, cy - 130, 660, 260, 30); col(cr, hexc("#b9905e"), a); cr.fill()
    for i in range(12):
        x = cx - 275 + (i % 6) * 110; y = cy - 60 + (i // 6) * 120
        cr.arc(x, y + 14, 44, 0, 2 * math.pi); col(cr, hexc("#8a6a40"), a); cr.fill()
        if i < n: egg(cr, x, y, 1.0, a)

def lot_box(cr, x, y, w, h, n, cols, label, t, a=1.0):
    rrect(cr, x, y, w, h, 26); col(cr, EYEW, a); cr.fill()
    rrect(cr, x, y, w, h, 26); cr.set_line_width(7); col(cr, DARK, a); cr.stroke()
    rrect(cr, x, y, w, 80, 26); col(cr, DARK, a); cr.fill(); cr.rectangle(x, y + 50, w, 30); cr.fill()
    draw_text(cr, label, 48, COIN, x + w / 2, y + 42, alpha=a)
    rows = math.ceil(n / cols); gx = (w - 60) / cols; gy = (h - 130) / rows
    shown = int(min(n, max(0, t - 0.3) * 60))
    for i in range(shown):
        cx = x + 30 + gx * (i % cols + 0.5); cy = y + 105 + gy * (i // cols + 0.5)
        cr.arc(cx, cy, min(gx, gy) * 0.36, 0, 2 * math.pi); col(cr, [GREEN, COIN, RED][i % 3], a); cr.fill()


BLUE = hexc("#2b4f8a")
# illustrative 15-min candles (O,H,L,C)
BULL = [(26060,26100,26040,26085),(26085,26095,26055,26065),(26065,26090,26050,26080),(26080,26098,26062,26092),
        (26092,26125,26088,26110),(26110,26140,26100,26135),(26135,26165,26125,26158),(26158,26198,26150,26192),(26192,26200,26175,26185)]
BEAR = [(26080,26100,26040,26055),(26055,26085,26045,26075),(26075,26090,26050,26060),(26060,26078,26042,26048),
        (26048,26052,26015,26030),(26030,26040,26000,26005),(26005,26015,25975,25982),(25982,25990,25950,25958)]
FAKE = [(26060,26100,26040,26085),(26085,26095,26055,26065),(26065,26090,26050,26080),(26080,26098,26062,26092),
        (26092,26122,26088,26108),(26108,26112,26075,26080),(26080,26085,26055,26062),(26062,26070,26040,26048)]
BIG  = [(26010,26180,26000,26150),(26150,26170,26110,26120),(26120,26160,26100,26140),(26140,26175,26120,26130)]
CX0, CX1, CY0, CY1 = 110, 780, 800, 1290

def fmt(p): return f"{p // 1000},{p % 1000:03d}"

def candles(cr, data, n, lo, hi, a=1.0, box=None, boxa=0.0, hl=None, lines=(), slots=9):
    def Y(p): return CY1 - (CY1 - CY0) * (p - lo) / (hi - lo)
    # frame
    rrect(cr, CX0 - 20, CY0 - 30, (CX1 - CX0) + 250, (CY1 - CY0) + 60, 22); col(cr, EYEW, a); cr.fill()
    cr.set_line_width(2); col(cr, LINE, a)
    for k in range(5):
        yy = CY0 + (CY1 - CY0) * k / 4; cr.move_to(CX0, yy); cr.line_to(CX1, yy); cr.stroke()
    if box and boxa > 0:
        b0, b1 = box
        cr.rectangle(CX0, Y(b1), (CX1 - CX0) * boxa, Y(b0) - Y(b1)); col(cr, COIN, 0.22 * a); cr.fill()
        cr.set_line_width(5); col(cr, COIN, a)
        for p in (b0, b1):
            cr.move_to(CX0, Y(p)); cr.line_to(CX0 + (CX1 - CX0) * boxa, Y(p)); cr.stroke()
    step = (CX1 - CX0) / slots; bw = step * 0.56
    full = int(n); part = n - full
    for i, (o, h, l, c) in enumerate(data[:min(len(data), full + (1 if part > 0 else 0))]):
        g = 1.0 if i < full else ease(part)
        x = CX0 + step * (i + 0.5); cc = GREEN if c >= o else RED
        cr.set_line_width(5); col(cr, cc, a * g); cr.move_to(x, Y(h)); cr.line_to(x, Y(l)); cr.stroke()
        top, bot = Y(max(o, c)), Y(min(o, c))
        cr.rectangle(x - bw / 2, top, bw, max(bot - top, 4)); cr.fill()
        if hl == i:
            cr.set_line_width(6); col(cr, DARK, a * g); rrect(cr, x - bw / 2 - 12, Y(h) - 14, bw + 24, Y(l) - Y(h) + 28, 12); cr.stroke()
    for (p, c, lab, frac, dash) in lines:
        if frac <= 0: continue
        cr.set_line_width(6); col(cr, c, a)
        if dash: cr.set_dash([18, 12])
        cr.move_to(CX0, Y(p)); cr.line_to(CX0 + (CX1 - CX0) * ease(frac), Y(p)); cr.stroke(); cr.set_dash([])
    # right-side labels, spread so they don't overlap
    labs = sorted([(Y(p), c, lab, frac) for (p, c, lab, frac, d) in lines if frac > 0.3 and lab], key=lambda z: z[0])
    ys = []
    for (y, c, lab, frac) in labs:
        yy = max(y, ys[-1] + 62) if ys else y
        ys.append(yy)
    for (y, c, lab, frac), yy in zip(labs, ys):
        rrect(cr, CX1 + 14, yy - 28, 212, 56, 14); col(cr, c, a); cr.fill()
        w = text_surface(lab, 34, CREAM)[1]
        draw_text(cr, lab, 34, CREAM, CX1 + 120, yy, alpha=a, scale=min(1.0, 196 / w))
    return Y

def chip(cr, txt, x, y, fill, tt, size=44, fg=CREAM):
    if tt <= 0: return
    w = text_surface(txt, size, fg)[1]
    cr.save(); cr.translate(x, y); s = pop(tt); cr.scale(s, s)
    rrect(cr, -w / 2 - 24, -38, w + 48, 76, 24); col(cr, fill, ease(tt / 0.2)); cr.fill()
    draw_text(cr, txt, size, fg, 0, 0, alpha=ease(tt / 0.2)); cr.restore()

RB = (26040, 26100)

def v00(cr, t):
    person(cr, 250, 1010, 0.5, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 540, 830, 440, 170, DARK, [("9:15 – 9:30", 64, COIN)], ease(tt / 0.2), pop(tt))
    tt = t - 1.5
    if tt > 0:
        arrow(cr, 650, 1160, True, GREEN, ease(tt / 0.2), 0.7); arrow(cr, 870, 1160, False, RED, ease(tt / 0.2), 0.7)
        draw_text(cr, "?", 110, DARK, 760, 1150, alpha=ease(tt / 0.2))

def v01(cr, t):
    candles(cr, BULL, min(1, t / 0.5), 25990, 26210, box=RB, boxa=ease((t - 1.0) / 1.0))
    chip(cr, "మొదటి 15 నిమిషాలు", 445, 880, DARK, t - 0.3, 40, COIN)
    chip(cr, "Opening Range", 445, 1235, COIN, t - 2.6, 48, DARK)

def v02(cr, t):
    candles(cr, BULL, 1, 25990, 26210, box=RB, boxa=1,
            lines=[(26100, GREEN, "High " + fmt(26100), (t - 0.5) / 0.6, False), (26040, RED, "Low " + fmt(26040), (t - 2.2) / 0.6, False)])

def v03(cr, t):
    candles(cr, BULL, 1 + min(3, max(0, t - 0.3) / 0.6), 25990, 26210, box=RB, boxa=1)
    chip(cr, "Wait", 445, 1235, DARK, t - 2.2, 56, COIN)

def v04(cr, t):
    candles(cr, BULL, 4 + min(1, max(0, t - 0.4) / 0.7), 25990, 26210, box=RB, boxa=1, hl=4 if t > 1.2 else None,
            lines=[(26100, GREEN, "High " + fmt(26100), 1, True)])
    chip(cr, "Close > Range High", 445, 1235, GREEN, t - 1.6, 44)

def v05(cr, t):
    candles(cr, BULL, 5, 25990, 26210, box=RB, boxa=1, hl=4,
            lines=[(26110, BLUE, "Entry " + fmt(26110), 1, False), (26070, RED, "SL " + fmt(26070), (t - 0.4) / 0.6, False),
                   (26040, RED, "or " + fmt(26040), (t - 2.4) / 0.6, True)])

def v06(cr, t):
    eq_row(cr, [(300, RED, [("Risk", 52, CREAM), ("1", 110, CREAM)]), ("op", ":"),
                (300, GREEN, [("Reward", 52, CREAM), ("2", 110, CREAM)])], t, y=880, step=0.8)
    chip(cr, "Target = 2 × Risk", 540, 1230, DARK, t - 2.0, 48, COIN)

def v07(cr, t):
    n = 5 + min(4, max(0, t - 3.5) / 0.7)
    candles(cr, BULL, n, 25990, 26210, box=RB, boxa=1,
            lines=[(26190, GREEN, "Target " + fmt(26190), (t - 3.0) / 0.6, False), (26110, BLUE, "Entry " + fmt(26110), (t - 0.2) / 0.5, False),
                   (26070, RED, "SL " + fmt(26070), (t - 1.2) / 0.5, False)])

def v08(cr, t):
    candles(cr, BEAR, 4 + min(4, max(0, t - 0.4) / 0.6), 25930, 26150, box=RB, boxa=1, hl=4 if t > 1.2 else None,
            lines=[(26040, RED, "Low " + fmt(26040), 1, True), (26070, RED, "SL " + fmt(26070), (t - 2.6) / 0.6, False)])
    chip(cr, "Close < Range Low", 445, 850, RED, t - 1.0, 44)

def v09(cr, t):
    candles(cr, BIG, 1 + min(3, max(0, t) / 0.6), 25960, 26240, box=(26000, 26180), boxa=ease((t - 0.5) / 0.8), slots=6,
            lines=[(26180, GREEN, "High " + fmt(26180), (t - 0.8) / 0.5, False), (26000, RED, "Low " + fmt(26000), (t - 0.8) / 0.5, False)])
    chip(cr, "180 points range = పెద్ద SL", 445, 845, RED, t - 1.8, 40)
    chip(cr, "Skip", 600, 1140, DARK, t - 3.6, 64, COIN)

def v10(cr, t):
    candles(cr, FAKE, 4 + min(4, max(0, t - 0.3) / 0.7), 25990, 26210, box=RB, boxa=1, hl=5 if t > 1.2 else None,
            lines=[(26110, BLUE, "Entry " + fmt(26110), 1, False), (26070, RED, "SL " + fmt(26070), 1, False)])
    chip(cr, "Fake breakout", 445, 880, RED, t - 1.4, 46)
    tt = t - 3.2
    if tt > 0: chip(cr, "SL hit = Exit", 445, 1240, DARK, tt, 46, COIN)

def v11(cr, t):
    for i, txt in enumerate(["పెద్ద News రోజు", "Sideways market"]):
        tt = t - 0.3 - 1.2 * i
        if tt > 0:
            card(cr, 150, 840 + 220 * i, 600, 170, EYEW, [(txt, 58, DARK)], ease(tt / 0.2), pop(tt))
            cross(cr, 870, 925 + 220 * i, 0.9, RED, ease(tt / 0.2))

def v12(cr, t):
    for i, txt in enumerate(["1. Range mark", "2. Close కోసం wait", "3. తర్వాతే Entry"]):
        tt = t - 0.3 - 1.0 * i
        if tt > 0: card(cr, 170, 800 + 165 * i, 740, 140, [COIN, DARK, GREEN][i], [(txt, 56, [DARK, COIN, CREAM][i])], ease(tt / 0.2), pop(tt))

def v13(cr, t):
    tt = t - 0.2
    if tt > 0: card(cr, 150, 830, 780, 160, RED, [("Stop-loss తప్పనిసరి!", 66, CREAM)], ease(tt / 0.2), pop(tt))
    person(cr, 300, 1090, 0.38, "smile", GREEN, t)
    tt = t - 1.6
    if tt > 0: card(cr, 480, 1040, 470, 160, COIN, [("Paper trade", 60, DARK), ("practice", 44, DARK)], ease(tt / 0.2), pop(tt))

def v14(cr, t):
    person(cr, 330, 1020, 0.6, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 850, 380, 240, EYEW, [("Learning", 60, DARK), ("only", 60, GREEN)], ease(tt / 0.2), pop(tt))
    disclaimer(cr)

def v15(cr, t):
    a = ease(t / 0.3)
    rrect(cr, 215, 790, 650, 170, 30); col(cr, GREEN, a); cr.fill()
    draw_text(cr, "SMC Alpha Trading", 66, CREAM, 540, 850, alpha=a); draw_text(cr, "page", 44, COIN, 540, 912, alpha=a)
    person(cr, 540, 1085, 0.55, "happy", RED, t, hands=True)
    for i, (x, y) in enumerate([(220, 1020), (860, 1000), (300, 1180), (800, 1160), (180, 1120), (900, 1100)]):
        heart(cr, x, y - 20 * ((t * 0.8 + i * 0.3) % 1), 1.0 + 0.2 * math.sin(t * 5 + i), 0.85)
    disclaimer(cr)

T = lambda txt, c=DARK, size=110: (txt, c, size)
SCENES = [
    ([T("Opening Range", DARK, 120), T("Breakout", GREEN, 140)], "మొదటి 15 నిమిషాల్లో direction?", v00),
    ([T("మొదటి 15 ని.", DARK, 120), T("High · Low", GREEN, 130)], "9:15–9:30 candle high, low mark", v01),
    ([T("Range", DARK, 120), T("26,040 – 26,100", GREEN, 110)], "ఉదాహరణ మాత్రమే", v02),
    ([T("Range లోపల", DARK, 120), T("ఏమీ చేయకండి", RED, 120)], "ఓపికగా wait చేయండి", v03),
    ([T("Bullish", GREEN, 140), T("Breakout", DARK, 130)], "Range high పైన 15-min candle close", v04),
    ([T("Stop-loss", RED, 140), T("ముందే", DARK, 120)], "Range మధ్యలో లేదా range low కింద", v05),
    ([T("Risk : Reward", DARK, 120), T("1 : 2", GREEN, 150)], "Target = risk కి రెట్టింపు", v06),
    ([T("Risk 40", RED, 120), T("Reward 80", GREEN, 120)], "Entry 26,110 · SL 26,070 · Target 26,190", v07),
    ([T("Bearish", RED, 140), T("Breakdown", DARK, 130)], "Range low కింద close · SL పైవైపు", v08),
    ([T("పెద్ద Range", RED, 130), T("= Skip", DARK, 130)], "SL మరీ పెద్దది అవుతుంది", v09),
    ([T("Fake", RED, 140), T("Breakout", DARK, 130)], "మళ్ళీ range లోపలికి వస్తే SL, exit", v10),
    ([T("ఎప్పుడు", DARK, 120), T("Avoid చేయాలి?", RED, 120)], "ఈ రోజుల్లో ఎక్కువగా fail", v11),
    ([T("మనం", DARK, 120), T("నేర్చుకోవాల్సింది", GREEN, 120)], "Mark · Wait · Entry", v12),
    ([T("Stop-loss", RED, 140), T("తప్పనిసరి!", DARK, 120)], "ముందు paper trade లో practice", v13),
    ([T("నేర్చుకోవడానికి", DARK, 110), T("మాత్రమే", GREEN, 120)], "Buy, sell సలహా కాదు", v14),
    ([T("Follow అవ్వండి", GREEN, 120)], "page ని Follow అవ్వండి!", v15),
]

def wav_len(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()

def main():
    vdir = pathlib.Path(sys.argv[1]); out = sys.argv[2]; sheet = "--sheet" in sys.argv
    files = json.loads((vdir / "files.json").read_text())       # one wav per scene, in order
    LEAD, GAP, TAIL = 0.25, 0.22, 0.8
    durs = [wav_len(vdir / f) for f in files]
    starts, t0 = [], LEAD
    for d in durs: starts.append(t0); t0 += d + GAP
    total = t0 + TAIL
    bounds = [0] + [s + d + GAP for s, d in zip(starts, durs)]; bounds[-1] = total
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    def frame(t):
        i = max(k for k in range(len(SCENES)) if bounds[k] <= t) if t < bounds[-1] else len(SCENES) - 1
        i = min(i, len(SCENES) - 1); lt = t - bounds[i]
        col(cr, BG); cr.paint(); header(cr)
        tl, cap, fn = SCENES[i]
        title(cr, tl, lt); fn(cr, lt); caption(cr, cap, lt)
        surf.flush()
        return np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., [2, 1, 0]]
    if sheet:
        import cv2
        tiles = []
        for b0, b1 in zip(bounds[:-1], bounds[1:]):
            for tt in (b0 + 0.12, b0 + min(1.6, (b1 - b0) * 0.9)):
                tiles.append(cv2.resize(np.ascontiguousarray(frame(tt)), (270, 480), interpolation=cv2.INTER_AREA))
        rows = [np.hstack(tiles[k:k + 7] + [np.zeros_like(tiles[0])] * (7 - len(tiles[k:k + 7]))) for k in range(0, len(tiles), 7)]
        cv2.imwrite(out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR)); print("sheet", out, total); return
    # audio track
    sr = 48000; audio = np.zeros(int(total * sr) + sr, np.int16)
    for s, f in zip(starts, files):
        with wave.open(str(vdir / f)) as w:
            assert w.getframerate() == sr and w.getnchannels() == 1
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16); k = int(s * sr); audio[k:k + len(a)] = a
    with wave.open("/tmp/hol_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio[:int(total * sr)].tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/hol_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
    p.stdin.close(); p.wait(); print("video", out, round(total, 1), "s")

if __name__ == "__main__":
    main()
