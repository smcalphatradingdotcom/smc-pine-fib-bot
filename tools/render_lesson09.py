"""SMC Alpha Trading - Lesson 9 reel (Lot size & margin), same look as Lesson 1.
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
LESSON = "Lesson 9 · Beginner"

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

def v00(cr, t):
    person(cr, 250, 1010, 0.5, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 560, 840, 400, 150, EYEW, [("1 Option ?", 60, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 1.3
    if tt > 0: cross(cr, 900, 840, 0.9, RED, ease(tt / 0.2))
    tt = t - 2.0
    if tt > 0: card(cr, 560, 1040, 400, 150, GREEN, [("Lot · Margin", 56, CREAM)], ease(tt / 0.2), pop(tt))

def v01(cr, t):
    a = ease(t / 0.3)
    egg_tray(cr, 540, 990, min(12, int(max(0, t - 0.2) * 8)), a)
    tt = t - 1.8
    if tt > 0: card(cr, 330, 1160, 420, 110, GREEN, [("12 గుడ్లు = 1 డజను", 46, CREAM)], ease(tt / 0.2), pop(tt))

def v02(cr, t):
    lot_box(cr, 290, 830, 500, 360, 24, 8, "1 LOT", t, ease(t / 0.3))

def v03(cr, t):
    lot_box(cr, 200, 820, 680, 400, 65, 13, "1 LOT = 65", t, ease(t / 0.3))

def v04(cr, t):
    a = ease(t / 0.3)
    rrect(cr, 110, 860, 330, 280, 26); col(cr, DARK, a); cr.fill()
    draw_text(cr, "NSE", 96, COIN, 275, 975, alpha=a); draw_text(cr, "Lot size", 44, CREAM, 275, 1065, alpha=a)
    tt = t - 0.8
    if tt > 0:
        cr.save(); cr.translate(540, 1000); cr.rotate(t * 1.5)
        cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.arc(0, 0, 55, 0.3, 5.6); col(cr, COIN, ease(tt / 0.2)); cr.stroke()
        cr.restore()
    tt = t - 1.6
    if tt > 0:
        card(cr, 640, 880, 340, 240, GREEN, [("Check", 64, CREAM), ("చేసుకోండి", 50, CREAM)], ease(tt / 0.2), pop(tt))

def v05(cr, t):
    eq_row(cr, [(280, EYEW, [("Premium", 56, DARK)]), ("op", "×"),
                (280, DARK, [("Lot size", 52, COIN)]), ("op", "="),
                (260, GREEN, [("కట్టాల్సింది", 42, CREAM)])], t, step=0.6)

def v06(cr, t):
    eq_row(cr, [(260, EYEW, [("Premium", 40, DARK), ("₹100", 72, DARK)]), ("op", "×"),
                (230, DARK, [("Lot", 40, COIN), ("65", 84, CREAM)]), ("op", "="),
                (300, GREEN, [("మొత్తం", 40, CREAM), ("₹6,500", 66, CREAM)])], t, step=0.8)

def broker(cr, x, y, a=1.0):
    building(cr, x, y, 220, 280, hexc("#3b5a8a"), a)
    rrect(cr, x - 20, y - 70, 260, 70, 16); col(cr, DARK, a); cr.fill()
    draw_text(cr, "Broker", 42, COIN, x + 110, y - 35, alpha=a)

def v07(cr, t):
    person(cr, 200, 1060, 0.4, "smile", GREEN, t)
    broker(cr, 730, 920, ease(t / 0.3))
    tt = t - 1.0
    if tt > 0:
        x = 330 + 240 * ease(tt / 1.2)
        rrect(cr, x, 1010, 140, 80, 14); col(cr, GREEN); cr.fill(); draw_text(cr, "₹", 56, CREAM, x + 70, 1052)
    tt = t - 2.3
    if tt > 0: card(cr, 330, 1200, 420, 110, COIN, [("Margin = Deposit", 48, DARK)], ease(tt / 0.2), pop(tt))

def v08(cr, t):
    eq_row(cr, [(280, DARK, [("NIFTY", 40, COIN), ("26,000", 66, CREAM)]), ("op", "×"),
                (200, EYEW, [("Lot", 40, DARK), ("65", 84, DARK)]), ("op", "="),
                (320, GREEN, [("ఒక lot విలువ", 38, CREAM), ("≈ ₹17 లక్షలు", 50, CREAM)])], t, step=0.8)

def v09(cr, t):
    a = ease(t / 0.3); x0, x1, y = 130, 950, 940
    rrect(cr, x0, y, x1 - x0, 170, 22); col(cr, EYEW, a); cr.fill()
    rrect(cr, x0, y, x1 - x0, 170, 22); cr.set_line_width(6); col(cr, DARK, a); cr.stroke()
    draw_text(cr, "ఒక lot విలువ ≈ ₹17 లక్షలు", 44, DARK, 540, 900, alpha=a)
    tt = t - 1.2
    if tt > 0:
        g = ease(tt / 0.6); rrect(cr, x0 + 8, y + 8, 180 * g, 154, 18); col(cr, GREEN); cr.fill()
        if g > 0.9: draw_text(cr, "Margin", 44, CREAM, x0 + 98, y + 85)
    tt = t - 2.2
    if tt > 0: draw_text(cr, "కొంత భాగం మాత్రమే block", 48, GREEN, 540, 1180, alpha=ease(tt / 0.2))

def v10(cr, t):
    for i, (lab, x) in enumerate([("Exchange", 110), ("Broker", 110)]):
        tt = t - 0.2 - 0.6 * i
        if tt > 0: card(cr, x, 850 + 200 * i, 360, 150, DARK, [(lab, 56, COIN)], ease(tt / 0.2), pop(tt))
    tt = t - 1.4
    if tt > 0:
        a = ease(tt / 0.2)
        cr.move_to(500, 1025); cr.line_to(580, 1025); cr.set_line_width(12); col(cr, DARK, a); cr.stroke()
        cr.move_to(600, 1025); cr.line_to(570, 1000); cr.line_to(570, 1050); cr.close_path(); cr.fill()
        card(cr, 620, 950, 340, 150, GREEN, [("Margin", 64, CREAM)], a, pop(tt))
        arrow(cr, 720, 1200, True, GREEN, a, 0.5); arrow(cr, 860, 1200, False, RED, a, 0.5)

def v11(cr, t):
    s = pop(t) * (1 + 0.04 * math.sin(t * 7))
    cr.save(); cr.translate(230, 1030); cr.scale(s * 0.8, s * 0.8)
    cr.move_to(0, -190); cr.line_to(190, 140); cr.line_to(-190, 140); cr.close_path(); col(cr, COIN); cr.fill_preserve()
    cr.set_line_width(14); cr.set_line_join(cairo.LINE_JOIN_ROUND); col(cr, DARK); cr.stroke()
    cr.restore()
    draw_text(cr, "!", 160, DARK, 230, 1070)
    tt = t - 1.2
    if tt > 0: card(cr, 450, 850, 540, 180, EYEW, [("Nifty −100 pts", 60, RED)], ease(tt / 0.2), pop(tt))
    tt = t - 3.0
    if tt > 0: card(cr, 450, 1060, 540, 180, RED, [("నష్టం ₹6,500", 70, CREAM)], ease(tt / 0.2), pop(tt))

def v12(cr, t):
    person(cr, 330, 1020, 0.7, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 840, 380, 260, COIN, [("Lesson 10", 70, DARK), ("Coming next", 44, DARK)], ease(tt / 0.2), pop(tt))
    disclaimer(cr)

def v13(cr, t):
    a = ease(t / 0.3)
    rrect(cr, 215, 790, 650, 170, 30); col(cr, GREEN, a); cr.fill()
    draw_text(cr, "SMC Alpha Trading", 66, CREAM, 540, 850, alpha=a); draw_text(cr, "page", 44, COIN, 540, 912, alpha=a)
    person(cr, 540, 1085, 0.55, "happy", RED, t, hands=True)
    for i, (x, y) in enumerate([(220, 1020), (860, 1000), (300, 1180), (800, 1160), (180, 1120), (900, 1100)]):
        heart(cr, x, y - 20 * ((t * 0.8 + i * 0.3) % 1), 1.0 + 0.2 * math.sin(t * 5 + i), 0.85)
    disclaimer(cr)

T = lambda txt, c=DARK, size=110: (txt, c, size)
SCENES = [
    ([T("Lot Size", DARK, 130), T("Margin", GREEN, 140)], "ఒక్క option కొనొచ్చా?", v00),
    ([T("గుడ్లు", DARK, 120), T("డజను లెక్కన", GREEN, 120)], "ఒక్కొక్కటి కాదు, డజను డజను గా", v01),
    ([T("Lot Size", GREEN, 140), T("అంటే?", DARK, 120)], "ఒక fixed సంఖ్యలో మాత్రమే trade", v02),
    ([T("Nifty Lot", DARK, 120), T("= 65", GREEN, 150)], "ఒక lot లో 65 units", v03),
    ([T("Lot Size", DARK, 120), T("మారొచ్చు!", RED, 130)], "Trade ముందు ఒకసారి check చేసుకోండి", v04),
    ([T("Option కొనాలంటే", DARK, 110), T("ఎంత?", GREEN, 140)], "Premium × Lot size", v05),
    ([T("₹100 × 65", DARK, 120), T("= ₹6,500", GREEN, 130)], "Premium ₹100 అయితే ₹6,500", v06),
    ([T("Margin", GREEN, 140), T("అంటే?", DARK, 120)], "Futures కొనడం / Option అమ్మడం", v07),
    ([T("ఒక lot విలువ", DARK, 110), T("≈ ₹17 లక్షలు", GREEN, 120)], "26,000 × 65 ≈ ₹17 లక్షలు", v08),
    ([T("మొత్తం కాదు", DARK, 120), T("కొంత భాగమే", GREEN, 120)], "కొంత భాగం margin గా block", v09),
    ([T("Margin", GREEN, 140), T("మారుతుంది", DARK, 120)], "Exchange, broker నిర్ణయిస్తారు", v10),
    ([T("జాగ్రత్త!", RED, 150)], "లాభం, నష్టం మొత్తం lot విలువ మీదే", v11),
    ([T("Candlestick", DARK, 120), T("అంటే ఏంటి?", GREEN, 120)], "తర్వాతి lesson లో చూద్దాం!", v12),
    ([T("Follow అవ్వండి", GREEN, 120)], "page ని Follow అవ్వండి!", v13),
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
    with wave.open("/tmp/l9_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio[:int(total * sr)].tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/l9_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
    p.stdin.close(); p.wait(); print("video", out, round(total, 1), "s")

if __name__ == "__main__":
    main()
