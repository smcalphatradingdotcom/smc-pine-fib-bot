"""Instagram highlight covers (1080x1920, icon centred) in SMC Alpha logo colours."""
import math, sys
import numpy as np, cairocffi as cairo
from PIL import Image

W, H = 1080, 1920
BLUE, NAVY, TEAL, GOLD = (24/255, 70/255, 226/255), (6/255, 22/255, 92/255), (12/255, 200/255, 204/255), (236/255, 186/255, 74/255)
CX, CY = W / 2, H / 2

def base():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgb(0, *BLUE); g.add_color_stop_rgb(1, *NAVY); cr.set_source(g); cr.paint()
    # gold ring + teal inner ring around the icon area
    cr.set_line_width(22); cr.set_source_rgb(*GOLD); cr.arc(CX, CY, 400, 0, 2 * math.pi); cr.stroke()
    cr.set_line_width(8); cr.set_source_rgba(*TEAL, 0.9); cr.arc(CX, CY, 360, 0, 2 * math.pi); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, cr

def save(s, path):
    s.flush(); a = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0]].copy(); Image.fromarray(a).save(path)

def course(cr):  # graduation cap
    cr.set_source_rgb(1, 1, 1)
    cr.move_to(CX, CY - 170); cr.line_to(CX + 250, CY - 60); cr.line_to(CX, CY + 50); cr.line_to(CX - 250, CY - 60); cr.close_path(); cr.fill()
    cr.move_to(CX - 150, CY - 10); cr.line_to(CX - 150, CY + 110); cr.curve_to(CX - 80, CY + 180, CX + 80, CY + 180, CX + 150, CY + 110); cr.line_to(CX + 150, CY - 10); cr.line_to(CX, CY + 60); cr.close_path(); cr.fill()
    cr.set_source_rgb(*GOLD); cr.set_line_width(16); cr.move_to(CX + 200, CY - 70); cr.line_to(CX + 200, CY + 110); cr.stroke()
    cr.arc(CX + 200, CY + 130, 26, 0, 2 * math.pi); cr.fill()

def chart(cr):  # candles + rising arrow
    data = [(-210, 60, 150, False), (-120, 20, 170, True), (-30, -30, 150, True), (60, 10, 120, False), (150, -110, 180, True)]
    for x, y, h, up in data:
        cr.set_source_rgb(*(TEAL if up else (1, 1, 1)))
        cr.set_line_width(10); cr.move_to(CX + x, CY + y - h / 2 - 40); cr.line_to(CX + x, CY + y + h / 2 + 40); cr.stroke()
        cr.rectangle(CX + x - 32, CY + y - h / 2, 64, h); cr.fill()
    cr.set_source_rgb(*GOLD); cr.set_line_width(22)
    cr.move_to(CX - 260, CY + 170); cr.line_to(CX - 60, CY + 30); cr.line_to(CX + 40, CY + 90); cr.line_to(CX + 230, CY - 120); cr.stroke()
    cr.move_to(CX + 270, CY - 165); cr.line_to(CX + 165, CY - 140); cr.line_to(CX + 245, CY - 60); cr.close_path(); cr.fill()

def telegram(cr):  # paper plane
    cr.set_source_rgb(1, 1, 1)
    cr.move_to(CX - 250, CY - 10); cr.line_to(CX + 250, CY - 200); cr.line_to(CX + 160, CY + 210); cr.line_to(CX - 10, CY + 90); cr.close_path(); cr.fill()
    cr.set_source_rgb(*TEAL); cr.move_to(CX - 10, CY + 90); cr.line_to(CX + 250, CY - 200); cr.line_to(CX - 40, CY + 200); cr.close_path(); cr.fill()
    cr.set_source_rgb(*GOLD); cr.move_to(CX - 40, CY + 200); cr.line_to(CX - 10, CY + 90); cr.line_to(CX + 40, CY + 125); cr.close_path(); cr.fill()

def results(cr):  # trophy
    cr.set_source_rgb(*GOLD)
    cr.move_to(CX - 170, CY - 190); cr.line_to(CX + 170, CY - 190); cr.curve_to(CX + 170, CY + 10, CX + 90, CY + 80, CX, CY + 80); cr.curve_to(CX - 90, CY + 80, CX - 170, CY + 10, CX - 170, CY - 190); cr.fill()
    cr.set_line_width(26)
    for sgn in (-1, 1):
        cr.arc_negative(CX + sgn * 175, CY - 110, 70, -math.pi / 2, math.pi / 2) if sgn < 0 else cr.arc(CX + sgn * 175, CY - 110, 70, -math.pi / 2, math.pi / 2)
        cr.stroke()
    cr.rectangle(CX - 30, CY + 75, 60, 90); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.rectangle(CX - 130, CY + 160, 260, 60); cr.fill()
    cr.set_source_rgb(*TEAL); cr.set_line_width(20); cr.move_to(CX - 70, CY - 70); cr.line_to(CX - 15, CY - 20); cr.line_to(CX + 80, CY - 120); cr.stroke()

def about(cr, logo_path):
    cr.set_source_rgb(1, 1, 1); cr.arc(CX, CY, 300, 0, 2 * math.pi); cr.fill()
    logo = Image.open(logo_path).convert("RGBA"); logo.thumbnail((470, 470))
    a = np.array(logo); bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]]).astype(np.float32)
    bgra[..., :3] *= bgra[..., 3:4] / 255; bgra = bgra.astype(np.uint8)
    h, w = bgra.shape[:2]
    ls = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
    cr.set_source_surface(ls, CX - w / 2, CY - h / 2); cr.paint()

if __name__ == "__main__":
    logo, out = sys.argv[1], sys.argv[2]
    for name, fn in (("course", course), ("nifty-plan", chart), ("telegram", telegram), ("results", results), ("about", None)):
        s, cr = base()
        about(cr, logo) if fn is None else fn(cr)
        save(s, f"{out}/highlight-{name}.png")
