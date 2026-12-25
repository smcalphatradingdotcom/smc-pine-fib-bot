"""SMC Alpha Trading - Lesson 2 reel (Nifty ante enti), same look as Lesson 1.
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
LESSON = "పాఠం 2 · Beginner"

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
def v00(cr, t):
    a = ease(t / 0.3)
    rrect(cr, 210, 790, 660, 470, 30); col(cr, EYEW, a); cr.fill()
    rrect(cr, 210, 790, 660, 470, 30); cr.set_line_width(8); col(cr, DARK, a); cr.stroke()
    rrect(cr, 240, 815, 170, 64, 16); col(cr, RED, a); cr.fill(); draw_text(cr, "NEWS", 44, CREAM, 325, 849, alpha=a)
    draw_text(cr, "NIFTY", 40, DARK, 820, 849, alpha=a, anchor="r")
    chart(cr, [0.85, 0.9, 0.7, 0.75, 0.45, 0.5, 0.2], RED, ease((t - 0.2) / 1.6), 260, 820, 920, 1220)
    if t > 1.4: draw_text(cr, "-200 Points", 50, RED, 700, 1140, alpha=ease((t - 1.4) / 0.3), scale=pop(t - 1.4))

def v01(cr, t):
    person(cr, 540, 1000, 1.0, "think", GREEN, t)
    for i, (x, y, s) in enumerate([(820, 820, 110), (900, 690, 80), (230, 760, 90)]):
        tt = t - 0.25 * i
        if tt > 0: draw_text(cr, "?", s, RED, x, y, alpha=ease(tt / 0.2), scale=pop(tt))

def v02(cr, t):
    for i in range(42):
        r, c = divmod(i, 7); tt = t - 0.04 * i
        if tt <= 0: continue
        s = ease(tt / 0.2); w, h = 88, 80 + (i * 37 % 5) * 8
        x = 165 + c * 110 + 48 - w * s / 2; y = 1270 - r * 72 - h * s
        building(cr, x, y, w * s, h * s, [DARK, GREEN, RED, hexc("#8a5a33")][i % 4], 0.92)

def v03(cr, t):
    for i in range(10):
        ang = t * 0.9 + i * math.tau / 10
        building(cr, 540 + 390 * math.cos(ang) - 30, 1030 + 190 * math.sin(ang) - 40, 60, 80, [DARK, GREEN, RED][i % 3], 0.85)
    person(cr, 540, 1000, 0.8, "worry", GREEN, t)

def v04(cr, t):
    basket(cr, 540, 1000, min(50, max(0, (t - 0.3) * 18)), None, 1.0, t)
    draw_text(cr, f"{int(min(50, max(0, (t - 0.3) * 18)))} / 50", 58, DARK, 540, 830)

def v05(cr, t):
    basket(cr, 540, 1000, 50, "NIFTY 50", 1.0, t)
    for i in range(6):
        ang = i * math.tau / 6 + t; r = 330 + 10 * math.sin(t * 4 + i)
        cr.arc(540 + r * math.cos(ang), 1080 + 0.55 * r * math.sin(ang), 9, 0, math.tau); col(cr, COIN, ease(t / 0.3)); cr.fill()

def v06(cr, t):
    names = ["Reliance", "HDFC Bank", "TCS", "Infosys"]
    for i, n in enumerate(names):
        tt = t - 0.55 * i
        if tt <= 0: continue
        x = 120 + (i % 2) * 440; y = 790 + (i // 2) * 200
        card(cr, x, y, 400, 160, EYEW, [(n, 58, DARK)], ease(tt / 0.2), pop(tt))
    tt = t - 2.6
    if tt > 0:
        rrect(cr, 290, 1215, 500, 84, 42); col(cr, GREEN, ease(tt / 0.2)); cr.fill()
        draw_text(cr, "+ ఇంకా 46 companies", 44, CREAM, 540, 1257, alpha=ease(tt / 0.2))

def v07(cr, t):
    vals = [0.55, 0.8, 0.4, 0.7, 0.9, 0.5, 0.65]
    for i, v in enumerate(vals):
        g = ease((t - 0.08 * i) / 0.4); h = 360 * v * g
        rrect(cr, 175 + i * 110, 1240 - h, 80, max(h, 1), 12); col(cr, [GREEN, RED, COIN][i % 3]); cr.fill()
    if t > 0.9:
        a = ease((t - 0.9) / 0.3); yy = 1240 - 360 * np.mean(vals)
        cr.set_dash([22, 14]); cr.set_line_width(7); cr.move_to(150, yy); cr.line_to(940, yy); col(cr, DARK, a); cr.stroke(); cr.set_dash([])
        rrect(cr, 700, yy - 110, 240, 76, 20); col(cr, DARK, a); cr.fill(); draw_text(cr, "Average", 44, CREAM, 820, yy - 72, alpha=a)
    draw_text(cr, "Students", 40, DARK, 540, 1290, wt="Bold")

def v08(cr, t): chart(cr, [0.1, 0.25, 0.2, 0.45, 0.4, 0.65, 0.6, 0.9], GREEN, ease(t / 2.0), face="happy", t=t)
def v09(cr, t): chart(cr, [0.9, 0.75, 0.8, 0.5, 0.55, 0.3, 0.35, 0.1], RED, ease(t / 1.7), face="sad", t=t)

def v10(cr, t):
    person(cr, 330, 1010, 0.7, "happy", GREEN, t)
    a = ease(t / 0.3)
    rrect(cr, 560, 800, 400, 330, 26); col(cr, EYEW, a); cr.fill()
    rrect(cr, 560, 800, 400, 330, 26); cr.set_line_width(6); col(cr, DARK, a); cr.stroke()
    draw_text(cr, "NIFTY 50", 48, DARK, 760, 850, alpha=a)
    chart(cr, [0.3, 0.5, 0.4, 0.7, 0.6, 0.85], GREEN, ease((t - 0.3) / 1.2), 600, 920, 900, 1100)
    tt = t - 1.8
    if tt > 0:
        rrect(cr, 600, 1160, 320, 80, 40); col(cr, GREEN, ease(tt / 0.2)); cr.fill()
        draw_text(cr, "= Market", 48, CREAM, 760, 1200, alpha=ease(tt / 0.2))

def v11(cr, t):
    for i, (ex, idx, top, c) in enumerate([("NSE", "Nifty 50", "Top 50", GREEN), ("BSE", "Sensex", "Top 30", RED)]):
        tt = t - 0.5 * i
        if tt <= 0: continue
        a, s = ease(tt / 0.2), pop(tt); x = 130 + i * 440
        card(cr, x, 820, 380, 400, EYEW, [(ex, 54, DARK), (idx, 70, c), (top + " companies", 40, DARK)], a, s)

def v12(cr, t):
    person(cr, 330, 1020, 0.7, "think", GREEN, t)
    tt = t - 0.3
    if tt > 0: card(cr, 590, 840, 380, 260, COIN, [("పాఠం 3", 70, DARK), ("Coming next", 44, DARK)], ease(tt / 0.2), pop(tt))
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
    ([T("Nifty 200 Points", RED, 120), T("పడింది?!", DARK, 100)], "News లో Nifty 200 points పడింది!", v00),
    ([T("Nifty", RED, 170), T("అంటే ఏంటి?", DARK, 110)], "అసలు Nifty అంటే ఏంటి?", v01),
    ([T("2,000+", RED, 150), T("Companies", DARK, 110)], "Market లో 2,000+ companies", v02),
    ([T("రోజూ చూడటం", DARK, 110), T("కష్టం!", RED, 130)], "అన్నిటినీ రోజూ చూడటం కష్టం", v03),
    ([T("Top 50", RED, 150), T("పెద్ద Companies", DARK, 100)], "Top 50 companies ఒకే basket లో", v04),
    ([T("Nifty 50", GREEN, 170)], "ఆ basket పేరే Nifty 50!", v05),
    ([T("ఇందులో ఉండేవి", DARK, 110)], "Reliance, HDFC Bank, TCS, Infosys...", v06),
    ([T("Class లో", DARK, 110), T("Average Marks", GREEN, 110)], "Class average marks లాంటిది", v07),
    ([T("Rates పెరిగితే", DARK, 100), T("Nifty పెరుగుతుంది", GREEN, 110)], "పెద్ద companies పెరిగితే, Nifty పెరుగుతుంది", v08),
    ([T("Rates పడితే", DARK, 100), T("Nifty పడుతుంది", RED, 110)], "అవి పడితే, Nifty కూడా పడుతుంది", v09),
    ([T("Nifty ఒక్కటి చూస్తే", DARK, 100), T("Market తెలుస్తుంది!", GREEN, 100)], "Nifty చూస్తే Market ఎలా ఉందో తెలుస్తుంది", v10),
    ([T("BSE లో", DARK, 110), T("Sensex", RED, 150)], "BSE top 30 companies basket = Sensex", v11),
    ([T("Nifty లో Trade", DARK, 110), T("ఎలా చేస్తారు?", RED, 110)], "తర్వాతి పాఠంలో చూద్దాం!", v12),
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
    with wave.open("/tmp/l2_audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio[:int(total * sr)].tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/l2_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
    p.stdin.close(); p.wait(); print("video", out, round(total, 1), "s")

if __name__ == "__main__":
    main()
