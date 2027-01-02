"""SMC Alpha Trading reel cover in the logo's colours.
python cover.py <logo.png> <out.png> "<lesson no>" "<title line 1>" "<title line 2>" "<hook>" [level]
Key content stays inside the centre 3:4 area (y 240-1680) so the profile grid crop keeps it."""
import sys, math, pathlib
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FONT = str(pathlib.Path.home() / ".fonts/BalooTammudu2.ttf")
NAVY, BLUE, TEAL, GOLD, WHITE = (6, 22, 92), (27, 77, 230), (12, 200, 204), (236, 186, 74), (255, 255, 255)

def font(size, wt="ExtraBold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name(wt); return f

def fit(draw, txt, size, maxw, wt="ExtraBold"):
    while size > 30:
        f = font(size, wt); l, t, r, b = draw.textbbox((0, 0), txt, font=f)
        if r - l <= maxw: return f, (l, t, r, b)
        size -= 4
    return f, draw.textbbox((0, 0), txt, font=f)

def text_c(draw, txt, cy, size, fill, maxw=960, wt="ExtraBold", shadow=True):
    f, (l, t, r, b) = fit(draw, txt, size, maxw, wt)
    x = (W - (r - l)) / 2 - l; y = cy - (b + t) / 2
    if shadow: draw.text((x + 5, y + 7), txt, font=f, fill=(0, 0, 30, 140))
    draw.text((x, y), txt, font=f, fill=fill)
    return r - l, b - t

def background():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, *(c / 255 for c in (24, 70, 226))); g.add_color_stop_rgb(0.55, *(c / 255 for c in (10, 38, 150)))
    g.add_color_stop_rgb(1, *(c / 255 for c in NAVY)); cr.set_source(g); cr.paint()
    # soft teal glow + rising arrow streak like the logo
    rg = cairo.RadialGradient(900, 420, 0, 900, 420, 700); rg.add_color_stop_rgba(0, 12 / 255, 200 / 255, 204 / 255, 0.35); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(rg); cr.paint()
    cr.set_line_width(2); cr.set_source_rgba(1, 1, 1, 0.06)
    for k in range(12): cr.move_to(0, 260 + k * 130); cr.line_to(W, 260 + k * 130); cr.stroke()
    # candles in the back
    rng = np.random.default_rng(7); y = 1420
    for i in range(14):
        x = 70 + i * 70; up = rng.random() > 0.35; h = rng.uniform(40, 120); y += (-1 if up else 1) * rng.uniform(10, 40)
        cr.set_source_rgba(*((12 / 255, 200 / 255, 204 / 255) if up else (1, 1, 1)), 0.16)
        cr.rectangle(x, y - h, 34, h); cr.fill(); cr.rectangle(x + 15, y - h - 25, 4, h + 50); cr.fill()
    # gold + teal ribbon arrow (bottom-left to top-right)
    for col, off, wdt in ((GOLD, 18, 16), (TEAL, 0, 30)):
        cr.set_source_rgba(*(c / 255 for c in col), 0.9); cr.set_line_width(wdt); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(-40, 1830 + off); cr.curve_to(380, 1790 + off, 720, 1640 + off, 940, 1470 + off); cr.stroke()
    cr.move_to(1000, 1400); cr.line_to(880, 1440); cr.line_to(968, 1530); cr.close_path(); cr.set_source_rgb(*(c / 255 for c in TEAL)); cr.fill()
    s.flush()
    a = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].copy()
    return Image.fromarray(a, "RGBA")

def main():
    logo_p, out, num, t1, t2, hook = sys.argv[1:7]; level = sys.argv[7] if len(sys.argv) > 7 else "Beginner"
    im = background(); d = ImageDraw.Draw(im)
    # logo on a white badge + page name
    logo = Image.open(logo_p).convert("RGBA"); logo.thumbnail((170, 170))
    badge = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(badge).ellipse((0, 0, 219, 219), fill=WHITE)
    badge.alpha_composite(logo, ((220 - logo.width) // 2, (220 - logo.height) // 2))
    sh = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((20, 28, 240, 248), fill=(0, 0, 20, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (W // 2 - 130, 250)); im.alpha_composite(badge, (W // 2 - 110, 262))
    text_c(d, "SMC Alpha Trading", 540, 62, WHITE)
    # lesson pill
    f = font(54); txt = f"Lesson {num} · {level}" if num[:1].isdigit() else num; l, t, r, b = d.textbbox((0, 0), txt, font=f)
    pw = r - l + 90; d.rounded_rectangle(((W - pw) / 2, 610, (W + pw) / 2, 708), 49, fill=GOLD)
    d.text(((W - (r - l)) / 2 - l, 659 - (b + t) / 2), txt, font=f, fill=NAVY)
    # big title (9th arg "date": t1 is the date, shown big in a gold highlight box)
    if len(sys.argv) > 9 and sys.argv[9] == "date":
        f, (l, t, r, b) = fit(d, t1, 200, 900); bw = r - l + 110
        d.rounded_rectangle(((W - bw) / 2 + 8, 770 + 12, (W + bw) / 2 + 8, 1000 + 12), 44, fill=(0, 0, 30, 140))
        d.rounded_rectangle(((W - bw) / 2, 770, (W + bw) / 2, 1000), 44, fill=GOLD)
        d.text(((W - (r - l)) / 2 - l, 885 - (b + t) / 2), t1, font=f, fill=NAVY)
        text_c(d, t2, 1110, 120, WHITE, 980)
    else:
        text_c(d, t1, 880, 190, TEAL, 980)
        text_c(d, t2, 1090, 150, WHITE, 980)
    # hook strip
    f, (l, t, r, b) = fit(d, hook, 64, 860, "Bold"); hw = r - l + 80
    d.rounded_rectangle(((W - hw) / 2, 1250, (W + hw) / 2, 1356), 30, fill=(255, 255, 255, 235))
    d.text(((W - (r - l)) / 2 - l, 1303 - (b + t) / 2), hook, font=f, fill=NAVY)
    text_c(d, sys.argv[8] if len(sys.argv) > 8 else "Telugu లో Trading Course · Beginner to Advanced", 1560, 50, WHITE, 900, "Bold")
    im.convert("RGB").save(out); print(out)

if __name__ == "__main__":
    main()
