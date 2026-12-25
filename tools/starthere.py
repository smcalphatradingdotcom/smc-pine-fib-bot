"""'Start Here' welcome reel slides in SMC Alpha logo theme."""
import sys
sys.argv = [sys.argv[0]]
from cover import background, font, fit, text_c, W, H, NAVY, TEAL, GOLD, WHITE
from PIL import Image, ImageDraw, ImageFilter

LOGO = "logo.png"

def badge(im, cy, size=220):
    logo = Image.open(LOGO).convert("RGBA"); logo.thumbnail((int(size * .78),) * 2)
    b = Image.new("RGBA", (size, size), (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((0, 0, size - 1, size - 1), fill=WHITE)
    b.alpha_composite(logo, ((size - logo.width) // 2, (size - logo.height) // 2))
    im.alpha_composite(b, (W // 2 - size // 2, cy - size // 2))

def pill(d, txt, cy, bg=GOLD, fg=NAVY, size=54):
    f = font(size); l, t, r, b = d.textbbox((0, 0), txt, font=f); pw = r - l + 90
    d.rounded_rectangle(((W - pw) / 2, cy - 50, (W + pw) / 2, cy + 50), 50, fill=bg)
    d.text(((W - (r - l)) / 2 - l, cy - (b + t) / 2), txt, font=f, fill=fg)

def slide1():
    im = background(); d = ImageDraw.Draw(im)
    badge(im, 470, 300)
    pill(d, "START HERE", 720)
    text_c(d, "SMC Alpha Trading", 880, 110, WHITE)
    text_c(d, "కి స్వాగతం!", 1030, 120, TEAL)
    text_c(d, "Telugu లో Trading నేర్చుకోండి", 1220, 70, WHITE, wt="Bold")
    text_c(d, "Zero నుంచి Pro వరకు — Step by Step", 1310, 54, GOLD, wt="Bold")
    return im

def slide2():
    im = background(); d = ImageDraw.Draw(im)
    badge(im, 330, 170)
    text_c(d, "మన Course Roadmap", 520, 100, WHITE)
    rows = [("Beginner", "Share, Nifty, Options, Candles", TEAL),
            ("Intermediate", "SMC, Order Block, FVG, OI", GOLD),
            ("Advanced", "Risk, Psychology, Trading Plan", WHITE)]
    y = 680
    for i, (lvl, sub, col) in enumerate(rows):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((110, y, 970, y + 230), 36, fill=(255, 255, 255, 34))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        d.rounded_rectangle((110, y, 970, y + 230), 36, outline=col, width=5)
        d.ellipse((150, y + 65, 250, y + 165), fill=col)
        f = font(60); s = str(i + 1); l, t, r, b = d.textbbox((0, 0), s, font=f)
        d.text((200 - (r - l) / 2 - l, y + 115 - (b + t) / 2), s, font=f, fill=NAVY)
        f1, _ = fit(d, lvl, 72, 640); d.text((290, y + 40), lvl, font=f1, fill=col)
        f2, _ = fit(d, sub, 46, 640, "Bold"); d.text((290, y + 135), sub, font=f2, fill=WHITE)
        y += 280
    text_c(d, "ప్రతి రోజు సాయంత్రం కొత్త పాఠం", 1580, 58, WHITE, wt="Bold")
    return im

def slide3():
    im = background(); d = ImageDraw.Draw(im)
    badge(im, 420, 240)
    text_c(d, "Follow చేసి", 680, 110, WHITE)
    text_c(d, "నేర్చుకోవడం మొదలుపెట్టండి!", 830, 84, TEAL)
    pill(d, "Lesson 1 నుంచి చూడండి", 1010, GOLD, NAVY, 58)
    pill(d, "Telegram: Live Market Updates", 1150, WHITE, NAVY, 50)
    text_c(d, "@smcalphatrading", 1330, 80, GOLD)
    text_c(d, "నేర్చుకోవడానికి మాత్రమే. పెట్టుబడి సలహా కాదు.", 1560, 40, WHITE, wt="Bold")
    text_c(d, "We are not SEBI registered analysts.", 1620, 40, WHITE, wt="Bold")
    return im

for i, fn in enumerate((slide1, slide2, slide3), 1):
    fn().convert("RGB").save(f"start-{i}.png")
print("ok")
