"""SMC Alpha Trading - Lesson 7 reel (Premium, strike price, expiry), same look as Lesson 1.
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
LESSON = "పాఠం 7 · Beginner"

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

def v00(cr, t):
    person(cr, 250, 1010, 0.5, "think", GREEN, t)
    for i, (lab, fill, tc) in enumerate([("Premium", COIN, DARK), ("Strike", EYEW, DARK), ("Expiry", RED, CREAM)]):
        tt = t - 0.3 - 0.5 * i
        if tt > 0: card(cr, 520, 830 + 140 * i, 440, 120, fill, [(lab, 60, tc)], ease(tt / 0.2), pop(tt))

def v01(cr, t):
    plot_land(cr, 300, 1150, ease(t / 0.3), "₹10 L", GREEN)
    tt = t - 1.4
    if tt > 0: card(cr, 610, 880, 370, 260, COIN, [("Advance", 52, DARK), ("₹10,000", 76, DARK)], ease(tt / 0.2), pop(tt))

def v02(cr, t):
    for i in range(3):
        tt = t - 0.1 - 0.35 * i
        if tt > 0: calendar(cr, 120 + 150 * i, 880 - 20 * i, 240, 250, f"{i + 1}", ease(tt / 0.2), pop(tt))
    tt = t - 2.0
    if tt > 0:
        card(cr, 640, 880, 340, 230, COIN, [("Advance", 48, DARK), ("₹10,000", 66, DARK)], ease(tt / 0.2), pop(tt))
        cross(cr, 810, 1000, 1.6, RED, ease((tt - 0.4) / 0.2) if tt > 0.4 else 0)

def v03(cr, t):
    eq_row(cr, [(380, EYEW, [("Plot ధర", 50, DARK), ("₹10 L", 90, GREEN)]), ("op", "="),
                (380, GREEN, [("Strike", 60, CREAM), ("Price", 60, CREAM)])], t, step=1.0)

def v04(cr, t):
    person(cr, 230, 1060, 0.42, "smile", GREEN, t)
    for i, (v, hl) in enumerate([("25,900 CE", False), ("26,000 CE", True), ("26,100 CE", False)]):
        tt = t - 0.2 - 0.25 * i
        if tt <= 0: continue
        y = 850 + 135 * i
        fill = GREEN if hl else EYEW; tc = CREAM if hl else DARK
        s = pop(tt) * (1 + (0.04 * math.sin(t * 6) if hl and t > 1.2 else 0))
        card(cr, 470, y, 500, 110, fill, [(v, 56, tc)], ease(tt / 0.2), s)
    if t > 1.2: tick(cr, 1010, 905 + 135, 0.6, GREEN, ease((t - 1.2) / 0.2))

def v05(cr, t):
    eq_row(cr, [(380, COIN, [("Advance", 50, DARK), ("₹10,000", 72, DARK)]), ("op", "="),
                (380, GREEN, [("Option", 56, CREAM), ("Premium", 60, CREAM)])], t, step=1.0)

def v06(cr, t):
    eq_row(cr, [(250, COIN, [("Premium", 40, DARK), ("₹100", 70, DARK)]), ("op", "×"),
                (250, EYEW, [("1 Lot", 44, DARK), ("65", 90, DARK)]), ("op", "="),
                (290, GREEN, [("కట్టేది", 42, CREAM), ("₹6,500", 66, CREAM)])], t, step=0.9)

def v07(cr, t):
    calendar(cr, 130, 870, 360, 340, "3 నెలలు", ease(t / 0.3), 1.0, mark="o")
    tt = t - 1.8
    if tt > 0:
        a = ease(tt / 0.2)
        card(cr, 600, 900, 370, 260, EYEW, [("Option", 62, DARK), ("Expiry తర్వాత", 40, DARK)], a * (1 - 0.6 * ease((tt - 0.8) / 0.6)), pop(tt))
        if tt > 0.8: cross(cr, 785, 1030, 1.5, RED, ease((tt - 0.8) / 0.2))

def v08(cr, t):
    days = ["సోమ", "మంగళ", "బుధ", "గురు", "శుక్ర"]
    for i, d in enumerate(days):
        tt = t - 0.1 - 0.15 * i
        if tt <= 0: continue
        hl = i == 1
        x = 85 + 186 * i
        s = pop(tt) * (1 + (0.05 * math.sin(t * 6) if hl and t > 1.3 else 0))
        card(cr, x, 870, 166, 200, GREEN if hl else EYEW, [(d, 46, CREAM if hl else DARK)], ease(tt / 0.2), s)
    tt = t - 1.6
    if tt > 0:
        card(cr, 120, 1110, 400, 130, COIN, [("Weekly: ప్రతి వారం", 40, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 3.0
    if tt > 0:
        card(cr, 560, 1110, 400, 130, RED, [("Monthly: చివరి వారం", 40, CREAM)], ease(tt / 0.2), pop(tt))

def v09(cr, t):
    # premium decays faster near expiry
    pts = [1 - (i / 20) ** 2.2 * 0.95 for i in range(21)]
    chart(cr, pts, RED, ease(t / 2.2), 150, 930, 880, 1220)
    a = ease(t / 0.3)
    draw_text(cr, "Premium", 40, DARK, 230, 860, alpha=a)
    draw_text(cr, "Expiry →", 40, RED, 860, 1262, alpha=a)
    draw_text(cr, "రోజులు", 36, DARK, 400, 1262, alpha=a, wt="SemiBold")

def v10(cr, t):
    nifty_board(cr, "26,000", ease(t / 0.3), 110, 860, 400, 250)
    k = ease((t - 1.0) / 2.5); v = 100 - 40 * k
    rrect(cr, 570, 860, 400, 250, 26); col(cr, COIN, ease(t / 0.3)); cr.fill()
    draw_text(cr, "PREMIUM", 40, DARK, 770, 915, alpha=ease(t / 0.3))
    draw_text(cr, f"₹{v:.0f}", 100, RED if k > 0.05 else DARK, 770, 1020, alpha=ease(t / 0.3))
    draw_text(cr, "→ అక్కడే", 44, DARK, 310, 1160, alpha=ease(t / 0.3))
    arrow(cr, 770, 1185, False, RED, ease((t - 1.0) / 0.3) if t > 1.0 else 0, 0.45)

def v11(cr, t):
    s = pop(t) * (1 + 0.04 * math.sin(t * 7))
    cr.save(); cr.translate(230, 1030); cr.scale(s * 0.8, s * 0.8)
    cr.move_to(0, -190); cr.line_to(190, 140); cr.line_to(-190, 140); cr.close_path(); col(cr, COIN); cr.fill_preserve()
    cr.set_line_width(14); cr.set_line_join(cairo.LINE_JOIN_ROUND); col(cr, DARK); cr.stroke()
    cr.restore()
    draw_text(cr, "!", 160, DARK, 230, 1070)
    tt = t - 1.0
    if tt > 0: card(cr, 450, 850, 540, 180, EYEW, [("Expiry రోజు", 60, RED)], ease(tt / 0.2), pop(tt))
    tt = t - 2.4
    if tt > 0: card(cr, 450, 1060, 540, 180, RED, [("Premium వేగంగా ↓", 52, CREAM)], ease(tt / 0.2), pop(tt))

def v12(cr, t):
    person(cr, 330, 1020, 0.7, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 840, 380, 260, COIN, [("పాఠం 8", 70, DARK), ("Coming next", 44, DARK)], ease(tt / 0.2), pop(tt))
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
    ([T("Premium · Strike", DARK, 110), T("Expiry", RED, 130)], "ఈ మూడూ అంటే ఏంటి?", v00),
    ([T("Plot ఉదాహరణ", DARK, 110), T("₹10 లక్షలు", GREEN, 130)], "కొనే హక్కుకి ₹10,000 advance", v01),
    ([T("గడువు", RED, 120), T("3 నెలలు", DARK, 130)], "లోపే కొనాలి, లేకపోతే advance పోతుంది", v02),
    ([T("Option కూడా", DARK, 110), T("ఇలాగే!", GREEN, 130)], "₹10 లక్షల ధర = Strike price", v03),
    ([T("Strike Price", GREEN, 120), T("26,000 CE", DARK, 120)], "మీరు ఎంచుకునే fixed ధర", v04),
    ([T("Premium", COIN, 130), T("= Advance", DARK, 110)], "Option కొనడానికి కట్టే ధర", v05),
    ([T("1 Lot = 65", DARK, 120), T("₹6,500", GREEN, 140)], "₹100 × 65 = ₹6,500", v06),
    ([T("Expiry", RED, 130), T("= గడువు", DARK, 110)], "ఆ రోజు తర్వాత option ఉండదు", v07),
    ([T("Nifty Expiry", DARK, 110), T("మంగళవారం", GREEN, 130)], "Monthly: నెల చివరి మంగళవారం", v08),
    ([T("Time Value", RED, 120), T("తగ్గుతుంది", DARK, 110)], "Expiry దగ్గర పడే కొద్దీ premium ↓", v09),
    ([T("Nifty అక్కడే", DARK, 110), T("Premium ↓", RED, 120)], "కదలకపోయినా premium తగ్గుతుంది", v10),
    ([T("జాగ్రత్త!", RED, 150)], "Expiry రోజు premium వేగంగా పడొచ్చు", v11),
    ([T("ITM · ATM", DARK, 120), T("OTM", GREEN, 130)], "తర్వాతి పాఠంలో చూద్దాం!", v12),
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
    with wave.open("/tmp/l7_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio[:int(total * sr)].tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/l7_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
    p.stdin.close(); p.wait(); print("video", out, round(total, 1), "s")

if __name__ == "__main__":
    main()
