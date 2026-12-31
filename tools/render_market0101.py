"""SMC Alpha Trading - Market analysis reel TEMPLATE with chart logic (weekly close / gap / swing zones).
Sample = Wed 30 Dec 2026 (last session Tue 29 Dec). Needs morning/data/logic.json from tools/nifty_logic.py.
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
LESSON = "Market Analysis · 1 Jan"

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



MK = json.loads((pathlib.Path(__file__).resolve().parent.parent / "morning/data/market.json").read_text())
LG = json.loads((pathlib.Path(__file__).resolve().parent.parent / "morning/data/logic.json").read_text())
def candles(cr, rows, x0, x1, y0, y1, lo, hi, frac=1.0, a=1.0):
    n = len(rows); w = (x1 - x0) / n
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
    for i, r in enumerate(rows[:max(1, int(round(frac * n)))]):
        o, h, l, c = r[1:5]; x = x0 + w * (i + 0.5); up = c >= o
        cr.set_line_width(4); col(cr, GREEN if up else RED, a); cr.move_to(x, Y(h)); cr.line_to(x, Y(l)); cr.stroke()
        top, bot = Y(max(o, c)), Y(min(o, c)); cr.rectangle(x - w * 0.32, top, w * 0.64, max(4, bot - top)); cr.fill()
    return Y

def level(cr, Y, v, x0, x1, c, label, a=1.0, lx=None):
    y = Y(v); cr.set_line_width(5); cr.set_dash([18, 12]); col(cr, c, a); cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke(); cr.set_dash([])
    w = text_surface(label, 38, CREAM)[1]; lx = x1 - w - 30 if lx is None else lx
    rrect(cr, lx - 6, y - 30, w + 24, 60, 30); col(cr, c, a); cr.fill(); draw_text(cr, label, 38, CREAM, lx + w / 2 + 6, y, alpha=a)

def frame_box(cr, a=1.0):
    rrect(cr, 90, 790, 900, 500, 26); col(cr, EYEW, a); cr.fill()
    rrect(cr, 90, 790, 900, 500, 26); cr.set_line_width(5); col(cr, LINE, a); cr.stroke()

def v00(cr, t):
    person(cr, 320, 1010, 0.62, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 830, 380, 320, EYEW, [("Wednesday", 58, DARK), ("30 Dec", 84, RED), ("Market?", 50, GREEN)], ease(tt / 0.2), pop(tt))

def v01(cr, t):
    frame_box(cr)
    Y = candles(cr, ND, 130, 800, 830, 1250, 25100, 26100, ease(t / 1.5))
    if t > 1.5:
        a = ease((t - 1.5) / 0.2); y = Y(ND[-1][4])
        rrect(cr, 790, y - 34, 190, 68, 34); col(cr, RED, a); cr.fill(); draw_text(cr, "25,275", 40, CREAM, 885, y, alpha=a, scale=pop(t - 1.5))

def v02(cr, t):
    frame_box(cr)
    lo = min(r[3] for r in LAST) - 20; hi = max(r[2] for r in LAST) + 20
    Y = candles(cr, LAST, 130, 760, 840, 1240, lo, hi, ease(t / 1.4))
    draw_text(cr, "29 Dec · 15 min", 34, DARK, 300, 822, wt="Bold")
    if t > 1.4:
        a = ease((t - 1.4) / 0.2); lowv = min(r[3] for r in LAST)
        level(cr, Y, max(r[2] for r in LAST), 130, 960, GREEN, "High ~25,430", a)
        level(cr, Y, lowv, 130, 960, RED, "Low ~25,140", a)

def vr(cr, t, part):
    frame_box(cr)
    Y = candles(cr, LAST, 130, 760, 840, 1240, 25100, 25540, 1.0)
    draw_text(cr, "29 Dec · 15 min", 34, DARK, 300, 822, wt="Bold")
    if part == 1:
        level(cr, Y, 25500, 130, 960, RED, "25,500", ease((t - 0.2) / 0.3))
        if t > 2.6:
            a = ease((t - 2.6) / 0.2); hv = max(r[2] for r in LAST); x = 130 + (630 / len(LAST)) * 2.5
            cr.set_line_width(7); col(cr, RED, a); cr.arc(x, Y(hv) - 4, 30, 0, math.tau); cr.stroke()
            draw_text(cr, "High 25,430", 36, RED, x + 150, Y(hv) + 4, alpha=a, wt="Bold")
    else:
        level(cr, Y, 25250, 130, 960, GREEN, "25,250", 0.45 if t > 2.4 else ease((t - 0.2) / 0.3))
        if t > 2.4:
            a = ease((t - 2.4) / 0.2); level(cr, Y, 25150, 130, 960, GREEN, "25,150", a)
            lv = min(r[3] for r in LAST); i = [r[3] for r in LAST].index(lv); x = 130 + (630 / len(LAST)) * (i + 0.5)
            cr.set_line_width(7); col(cr, GREEN, a); cr.arc(x, Y(lv) + 4, 30, 0, math.tau); cr.stroke()
        if t > 4.5: arrow(cr, 815, 1150, True, GREEN, ease((t - 4.5) / 0.2), 0.3)

def zone(cr, Y, lo, hi, x0, x1, c, label=None, a=1.0, lx=None):
    """shaded price zone lo..hi with a label pill on the right"""
    y0, y1 = Y(hi), Y(lo)
    if y1 - y0 < 14: m = (y0 + y1) / 2; y0, y1 = m - 7, m + 7
    cr.rectangle(x0, y0, x1 - x0, y1 - y0); col(cr, c, 0.22 * a); cr.fill()
    cr.set_line_width(3); col(cr, c, 0.8 * a); cr.move_to(x0, y0); cr.line_to(x1, y0); cr.move_to(x0, y1); cr.line_to(x1, y1); cr.stroke()
    if label:
        w = text_surface(label, 36, CREAM)[1]; lx = x1 - w - 30 if lx is None else lx; ym = (y0 + y1) / 2
        rrect(cr, lx - 6, ym - 28, w + 24, 56, 28); col(cr, c, a); cr.fill(); draw_text(cr, label, 36, CREAM, lx + w / 2 + 6, ym, alpha=a)

def circle_at(cr, x, y, c, a=1.0, r=30):
    cr.set_line_width(7); col(cr, c, a); cr.arc(x, y, r, 0, math.tau); cr.stroke()

def cx_of(rows, i, x0, x1): return x0 + (x1 - x0) / len(rows) * (i + 0.5)


ND = LG["daily"][-12:]
WK = LG["weekly"][-9:]                     # Nov 2 week .. this week
WLO, WHI = 24750, 26300                    # clipped weekly price range
LAST = [r for r in MK["n15"] if r[0].startswith("2026-12-31")]  # 31 Dec 15-min (official close 25,309.90 comes from the closing session)
def clip_box(cr): cr.save(); rrect(cr, 92, 792, 896, 496, 24); cr.clip()

LOW_Z = (25000, 25054)                     # 30 + 31 Dec lows zone
OLD_S1, OLD_R, OLD_R2 = (25000, 25050), (25105, 25150), (25250, 25280)   # zones given for 31 Dec
SUP_Z, SUP2_Z, RES_Z, RES2_Z = (25250, 25280), (25105, 25150), (25425, 25500), (25525, 25600)

def v00(cr, t):
    person(cr, 320, 1010, 0.62, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 830, 380, 320, EYEW, [("Friday", 58, DARK), ("1 Jan", 84, RED), ("Market?", 50, GREEN)], ease(tt / 0.2), pop(tt))

def v01(cr, t):
    frame_box(cr)
    Y = candles(cr, ND, 130, 800, 830, 1250, 24950, 26150, ease(t / 1.5))
    if t > 1.5:
        a = ease((t - 1.5) / 0.2); y = Y(ND[-1][4])
        rrect(cr, 790, y - 34, 190, 68, 34); col(cr, GREEN, a); cr.fill(); draw_text(cr, "25,310", 40, CREAM, 885, y, alpha=a, scale=pop(t - 1.5))

def vr(cr, t, part):
    frame_box(cr)
    lo, hi = 24980, 25340
    Y = candles(cr, LAST, 130, 760, 850, 1250, lo, hi, 1.0)
    draw_text(cr, "31 Dec · 15 min", 34, DARK, 300, 822, wt="Bold")
    lv = min(r[3] for r in LAST); il = [r[3] for r in LAST].index(lv)
    if part == 1:
        zone(cr, Y, *OLD_S1, 120, 960, GREEN, "25,000–25,050", ease((t - 0.2) / 0.3))
        if t > 5.0:
            a = ease((t - 5.0) / 0.2); circle_at(cr, cx_of(LAST, il, 130, 760), Y(lv) + 4, GREEN, a, 24)
            draw_text(cr, "Low 25,045", 36, GREEN, 300, Y(lv) - 110, alpha=a, wt="Bold", anchor="l")
    else:
        zone(cr, Y, *OLD_S1, 120, 960, GREEN, None, 0.3)
        zone(cr, Y, *OLD_R, 120, 960, RED, "25,105–25,150", ease((t - 0.2) / 0.3), lx=780)
        if t > 2.0: arrow(cr, 870, 1010, True, GREEN, ease((t - 2.0) / 0.2), 0.25)
        if t > 5.0:
            a = ease((t - 5.0) / 0.2); zone(cr, Y, *OLD_R2, 120, 960, RED, "25,250–25,280", a, lx=780)
        if t > 8.5:
            a = ease((t - 8.5) / 0.2); y = Y(25310)
            rrect(cr, 620, y - 92, 240, 60, 30); col(cr, GREEN, a); cr.fill(); draw_text(cr, "Close 25,310", 34, CREAM, 740, y - 62, alpha=a)

def vlog1(cr, t):
    frame_box(cr); clip_box(cr)
    Y = candles(cr, WK, 130, 820, 860, 1250, WLO, WHI, ease(t / 1.0)); cr.restore()
    draw_text(cr, "Weekly chart · 1 candle = 1 వారం", 34, DARK, 360, 822, wt="Bold")
    if t > 1.2: circle_at(cr, cx_of(WK, len(WK) - 1, 130, 820), Y(WK[-1][3]) + 18, GREEN, ease((t - 1.2) / 0.2))

def vlog2(cr, t):
    frame_box(cr); clip_box(cr)
    Y = candles(cr, WK, 130, 820, 860, 1250, WLO, WHI); cr.restore()
    draw_text(cr, "Weekly chart · 1 candle = 1 వారం", 34, DARK, 360, 822, wt="Bold")
    a = ease((t - 0.3) / 0.3)
    zone(cr, Y, *LOW_Z, 130, 960, GREEN, "Round 25,000", a, lx=440)
    circle_at(cr, cx_of(WK, 0, 130, 820), Y(WK[0][4]), GREEN, a, 24)
    lab = "Nov weekly close 25,030"; w = text_surface(lab, 34, CREAM)[1]; ly = Y(LOW_Z[0]) + 60
    rrect(cr, 440, ly - 26, w + 24, 52, 26); col(cr, GREEN, a); cr.fill(); draw_text(cr, lab, 34, CREAM, 452 + w / 2, ly, alpha=a)
    if t > 4.5:
        a2 = ease((t - 4.5) / 0.2); circle_at(cr, cx_of(WK, len(WK) - 1, 130, 820), Y(WK[-1][3]) + 18, GREEN, a2)
    chips(cr, ["30 Dec low 25,027", "31 Dec low 25,045"], GREEN, t - 5.8)

def vlog3(cr, t):
    frame_box(cr)
    lo, hi = 24980, 25340
    Y = candles(cr, LAST, 130, 760, 850, 1250, lo, hi, ease(t / 1.2))
    draw_text(cr, "31 Dec · 15 min", 34, DARK, 300, 822, wt="Bold")
    flip = t > 5.0
    zone(cr, Y, *OLD_R, 120, 960, GREEN if flip else RED, "Support" if flip else "Resistance", ease((t - 0.3) / 0.3), lx=780)
    k = [r[0][11:16] for r in LAST].index("13:00")
    if t > 2.0: circle_at(cr, cx_of(LAST, k, 130, 760), Y(LAST[k][2]) - 14, GREEN, ease((t - 2.0) / 0.2), 24)
    if t > 2.0: draw_text(cr, "మధ్యాహ్నం break", 34, GREEN, 270, 960, alpha=ease((t - 2.0) / 0.2), wt="Bold")

def vlog4(cr, t):
    items = [("ఒకే zone · 2 సార్లు ఆగితే", COIN), ("= బలమైన Support", COIN), ("Resistance break → Support", COIN)]
    for k, (txt, c) in enumerate(items):
        tt = t - 0.3 - 1.2 * k
        if tt > 0: card(cr, 170, 800 + 125 * k, 740, 105, c, [(txt, 48, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 4.6
    if tt > 0: card(cr, 200, 1185, 680, 120, GREEN, [("Zones నేర్చుకోండి!", 52, CREAM)], ease(tt / 0.2), pop(tt))

def vr1(cr, t): vr(cr, t, 1)
def vr2(cr, t): vr(cr, t, 2)

def v03(cr, t):
    tt = t - 0.1
    if tt > 0: card(cr, 100, 840, 420, 340, EYEW, [("FII", 72, DARK), ("−₹369 Cr", 66, RED), ("అమ్మకం", 44, RED)], ease(tt / 0.2), pop(tt))
    tt = t - 4.3
    if tt > 0: card(cr, 560, 840, 420, 340, EYEW, [("DII", 72, DARK), ("+₹2,479 Cr", 66, GREEN), ("కొనుగోలు", 44, GREEN)], ease(tt / 0.2), pop(tt))

def v04(cr, t):
    for i, (nm, k, d0) in enumerate([("S&P 500", "sp500", 0.3), ("Dow", "dow", 1.0), ("Nikkei", "nikkei", 5.8)]):
        tt = t - d0
        if tt <= 0: continue
        r = MK[k]; c, p = r[-1][4], r[-2][4]; ch = (c / p - 1) * 100; cc = GREEN if ch >= 0 else RED
        card(cr, 60 + 330 * i, 850, 300, 300, EYEW, [(nm, 46, DARK), (f"{c:,.0f}", 56, cc), (f"{ch:+.2f}%", 44, cc)], ease(tt / 0.2), pop(tt))

def barrel(cr, x, y, s, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -90, -120, 180, 240, 30); col(cr, DARK, a); cr.fill()
    cr.set_line_width(10); col(cr, COIN, a)
    for yy in (-60, 60): cr.move_to(-90, yy); cr.line_to(90, yy); cr.stroke()
    cr.restore()

def v05(cr, t):
    barrel(cr, 200, 960, 0.75)
    card(cr, 360, 830, 600, 250, EYEW, [("Brent Crude", 50, DARK), ("~$89 ↑", 90, RED)], 1.0)
    tt = t - 4.5
    if tt > 0: card(cr, 420, 1095, 480, 80, COIN, [("Iran tension · +5%", 40, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 7.5
    if tt > 0: card(cr, 240, 1190, 600, 110, EYEW, [("$1 = ₹93.46", 64, DARK)], ease(tt / 0.2), pop(tt))

def v07(cr, t):
    cx, cy, r = 540, 1170, 300
    cr.set_line_width(60)
    for a0, a1, c in [(math.pi, math.pi * 1.33, GREEN), (math.pi * 1.33, math.pi * 1.66, COIN), (math.pi * 1.66, math.pi * 2, RED)]:
        cr.arc(cx, cy, r, a0, a1); col(cr, c); cr.stroke()
    v = MK["vix"][-1][4]; frac = ease(t / 1.0) * min(1, v / 36)
    ang = math.pi + math.pi * frac
    cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); col(cr, DARK)
    cr.move_to(cx, cy); cr.line_to(cx + (r - 70) * math.cos(ang), cy + (r - 70) * math.sin(ang)); cr.stroke()
    cr.arc(cx, cy, 24, 0, math.tau); cr.fill()
    draw_text(cr, f"VIX {v:.1f}", 64, DARK, cx, cy + 75)
    draw_text(cr, "భయం తక్కువ", 40, GREEN, cx - 300, cy + 140)

def v08(cr, t):
    person(cr, 320, 1020, 0.65, "happy", GREEN, t)
    tt = t - 0.2
    if tt > 0: card(cr, 590, 860, 380, 260, COIN, [("Key", 60, DARK), ("Zones", 80, DARK)], ease(tt / 0.2), pop(tt))

ZND = ND[-8:]; ZLO, ZHI = 24950, 25850
def chips(cr, items, c, t, y=1335):
    ws = [text_surface(x, 34, CREAM)[1] + 36 for x in items]; gap = 16
    x = (W - (sum(ws) + gap * (len(ws) - 1))) / 2
    for k, (txt, w) in enumerate(zip(items, ws)):
        tt = t - 0.6 * k
        if tt > 0:
            a = ease(tt / 0.2); rrect(cr, x, y - 26, w, 52, 26); col(cr, c, a); cr.fill()
            draw_text(cr, txt, 34, CREAM, x + w / 2, y, alpha=a, scale=pop(tt))
        x += w + gap

def zscene(cr):
    frame_box(cr); draw_text(cr, "Daily chart", 34, DARK, 230, 822, wt="Bold")
    return candles(cr, ZND, 130, 640, 840, 1250, ZLO, ZHI)

def v09(cr, t):
    Y = zscene(cr)
    zone(cr, Y, *SUP_Z, 120, 960, GREEN, "25,250–25,280", ease((t - 0.3) / 0.3))
    chips(cr, ["Round 25,250", "22 Dec low", "24 Dec weekly close"], GREEN, t - 5.5)

def v10(cr, t):
    Y = zscene(cr)
    zone(cr, Y, *SUP_Z, 120, 960, GREEN, None, 0.35)
    if t > 0.3: arrow(cr, 760, 1080, False, RED, ease((t - 0.3) / 0.2), 0.22)
    zone(cr, Y, *SUP2_Z, 120, 960, GREEN, "25,105–25,150", ease((t - 4.5) / 0.3))
    chips(cr, ["Nov weekly close", "19 Nov low", "పాత resistance"], GREEN, t - 8.0)

V11_T2 = 10.0
def v11(cr, t):
    Y = zscene(cr)
    zone(cr, Y, *SUP_Z, 120, 960, GREEN, None, 0.3)
    zone(cr, Y, *RES_Z, 120, 960, RED, "25,425–25,500", ease((t - 0.3) / 0.3), lx=680)
    chips(cr, ["24 Dec gap", "Nov swing high", "30 Dec high"], RED, t - 2.8)
    if t > V11_T2:
        a = ease((t - V11_T2) / 0.3) * 0.9; zone(cr, Y, *RES2_Z, 120, 960, RED, None, a)
        lab = "25,525–25,600"; w = text_surface(lab, 36, CREAM)[1]; ym = Y(RES2_Z[1]) - 34
        rrect(cr, 674, ym - 28, w + 24, 56, 28); col(cr, RED, a); cr.fill(); draw_text(cr, lab, 36, CREAM, 686 + w / 2, ym, alpha=a)

def v12(cr, t):
    tt = t - 0.1
    if tt > 0: card(cr, 100, 840, 420, 340, EYEW, [("2027", 66, DARK), ("మొదటి", 60, GREEN), ("session", 56, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 2.4
    if tt > 0: card(cr, 560, 840, 420, 340, RED, [("Stop-loss", 70, CREAM), ("తప్పనిసరి!", 60, CREAM)], ease(tt / 0.2), pop(tt))

def v13(cr, t):
    tt = t - 0.1
    if tt > 0: card(cr, 200, 820, 680, 340, EYEW, [("Education Only", 70, DARK), ("Buy / Sell సలహా కాదు", 56, RED)], ease(tt / 0.2), pop(tt))
    disclaimer(cr)

def v14(cr, t):
    a = ease(t / 0.3)
    rrect(cr, 215, 790, 650, 170, 30); col(cr, GREEN, a); cr.fill()
    draw_text(cr, "SMC Alpha Trading", 66, CREAM, 540, 850, alpha=a); draw_text(cr, "page", 44, COIN, 540, 912, alpha=a)
    person(cr, 540, 1085, 0.55, "happy", RED, t, hands=True)
    for i, (x, y) in enumerate([(220, 1020), (860, 1000), (300, 1180), (800, 1160), (180, 1120), (900, 1100)]):
        heart(cr, x, y - 20 * ((t * 0.8 + i * 0.3) % 1), 1.0 + 0.2 * math.sin(t * 5 + i), 0.85)
    disclaimer(cr)

T = lambda txt, c=DARK, size=110: (txt, c, size)
SCENES = [
    ([T("1 Jan", RED, 150), T("Market Plan", DARK, 120)], "Friday 1 Jan · Market Analysis", v00),
    ([T("Nifty Close", DARK, 120), T("25,310", GREEN, 140)], "Thursday +231 points (+0.92%)", v01),
    ([T("మన Support", DARK, 110), T("నిలబడింది", GREEN, 110)], "Zone 25,000–25,050 · Low 25,045 దగ్గర bounce", vr1),
    ([T("Resistance break", GREEN, 110), T("పైనే Close", GREEN, 110)], "25,105–25,150 · 25,250–25,280 రెండూ దాటింది", vr2),
    ([T("ఎందుకు", DARK, 120), T("25,000 దగ్గర ఆగింది?", RED, 110)], "Weekly chart చూద్దాం", vlog1),
    ([T("Round 25,000", GREEN, 120), T("+ Weekly Close", DARK, 110)], "Nov weekly close 25,030 · 2 సార్లు bounce", vlog2),
    ([T("Resistance", RED, 120), T("→ Support", GREEN, 120)], "25,150 దాటగానే buying వేగం పెరిగింది", vlog3),
    ([T("Rule", DARK, 130), T("గుర్తుపెట్టుకోండి!", GREEN, 110)], "2 సార్లు ఆగితే = బలమైన zone", vlog4),
    ([T("FII అమ్మకం", RED, 110), T("DII కొనుగోలు", GREEN, 110)], "30 Dec · NSE provisional", v03),
    ([T("US ↓", RED, 120), T("Japan ↑", GREEN, 120)], "US: 3 రోజులు పతనం · Fed భయం", v04),
    ([T("Crude ↑", RED, 120), T("Rupee", DARK, 120)], "Brent ~$89 · 1 Dollar ≈ ₹93.46", v05),
    ([T("India VIX", DARK, 120), T("~13.4", GREEN, 140)], "Market లో భయం ఇంకా తక్కువ", v07),
    ([T("ముఖ్యమైన", DARK, 120), T("Zones", GREEN, 140)], "ఇప్పుడు zones చూద్దాం!", v08),
    ([T("Support Zone", GREEN, 120), T("25,250–25,280", DARK, 120)], "3 కారణాలు ఒకే చోట", v09),
    ([T("Zone Fail అయితే?", RED, 110), T("25,105–25,150", DARK, 120)], "కింద close అయితే · తర్వాతి support zone", v10),
    ([T("Resistance Zone", RED, 110), T("25,425–25,500", DARK, 120)], "పైన నిలబడితే · తర్వాతి zone 25,525–25,600", v11),
    ([T("Happy New Year!", GREEN, 120)], "US markets సెలవు · Stop-loss తప్పనిసరి", v12),
    ([T("నేర్చుకోవడానికి", DARK, 110), T("మాత్రమే", RED, 120)], "Buy / Sell సలహా కాదు", v13),
    ([T("Follow అవ్వండి", GREEN, 120)], "page ని Follow అవ్వండి!", v14),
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
    with wave.open("/tmp/mkt_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio[:int(total * sr)].tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/mkt_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
    p.stdin.close(); p.wait(); print("video", out, round(total, 1), "s")

if __name__ == "__main__":
    main()
