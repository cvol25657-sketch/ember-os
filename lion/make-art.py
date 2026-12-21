import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

def lion(d, cx, cy, R):
    N = 28
    for i in range(N):
        a = i * 2 * math.pi / N
        h = 1.0 if i % 2 == 0 else 0.86
        col = (255, 190, 60) if i % 2 == 0 else (232, 128, 28)
        tip = (cx + R * h * math.cos(a), cy + R * h * math.sin(a))
        b1 = (cx + R * .6 * math.cos(a - math.pi / N), cy + R * .6 * math.sin(a - math.pi / N))
        b2 = (cx + R * .6 * math.cos(a + math.pi / N), cy + R * .6 * math.sin(a + math.pi / N))
        d.polygon([tip, b1, b2], fill=col)
    d.ellipse([cx - R * .68, cy - R * .68, cx + R * .68, cy + R * .68], fill=(196, 98, 22))
    for s in (-1, 1):
        d.ellipse([cx + s * R * .40 - R * .13, cy - R * .42 - R * .13, cx + s * R * .40 + R * .13, cy - R * .42 + R * .13], fill=(250, 200, 100))
        d.ellipse([cx + s * R * .40 - R * .07, cy - R * .42 - R * .07, cx + s * R * .40 + R * .07, cy - R * .42 + R * .07], fill=(120, 55, 25))
    d.ellipse([cx - R * .43, cy - R * .46, cx + R * .43, cy + R * .52], fill=(250, 205, 112))
    for s in (-1, 1):
        ex = cx + s * R * .18; ey = cy - R * .10
        d.polygon([(ex - s * R * .13, ey + R * .015), (ex, ey - R * .06), (ex + s * R * .13, ey - R * .035), (ex, ey + R * .04)], fill=(34, 22, 18))
        d.ellipse([ex - R * .02, ey - R * .03, ex + R * .015, ey + R * .0], fill=(255, 220, 140))
        d.line([(ex - s * R * .16, ey - R * .09), (ex + s * R * .14, ey - R * .13)], fill=(150, 80, 25), width=max(2, int(R * .03)))
    d.polygon([(cx - R * .02, cy - R * .22), (cx + R * .02, cy - R * .22), (cx + R * .05, cy + R * .06), (cx - R * .05, cy + R * .06)], fill=(232, 170, 80))
    for s in (-1, 1):
        d.ellipse([cx + s * R * .08 - R * .12, cy + R * .15 - R * .1, cx + s * R * .08 + R * .12, cy + R * .15 + R * .1], fill=(255, 236, 196))
    d.polygon([(cx - R * .09, cy + R * .06), (cx + R * .09, cy + R * .06), (cx, cy + R * .16)], fill=(58, 30, 26))
    w = max(2, int(R * .025))
    d.line([(cx, cy + R * .16), (cx, cy + R * .25)], fill=(58, 30, 26), width=w)
    d.arc([cx - R * .14, cy + R * .17, cx, cy + R * .32], 0, 90, fill=(58, 30, 26), width=w)
    d.arc([cx, cy + R * .17, cx + R * .14, cy + R * .32], 90, 180, fill=(58, 30, 26), width=w)

# logo
S = 1024
lg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
lion(ImageDraw.Draw(lg), S / 2, S / 2, S * .47)
lg = lg.resize((256, 256), Image.LANCZOS)
lg.save("overlay/usr/share/pixmaps/lion-logo.png")
lg.save("overlay/etc/calamares/branding/lion/logo.png")

# wallpaper
W, H = 2560, 1440
col = Image.new("RGB", (1, H))
for y in range(H):
    t = y / H
    col.putpixel((0, y), (int(14 + 22 * t), int(20 + 18 * t), int(38 + 16 * t)))
im = col.resize((W, H))
cx, cy = int(W * .70), int(H * .50)
glow = Image.new("RGB", (W, H))
ImageDraw.Draw(glow).ellipse([cx - 700, cy - 700, cx + 700, cy + 700], fill=(255, 140, 30))
im = ImageChops.screen(im, glow.filter(ImageFilter.GaussianBlur(260)))
rays = Image.new("RGB", (W, H)); rd = ImageDraw.Draw(rays)
for i in range(48):
    a = i * 2 * math.pi / 48; b = a + math.pi / 96
    rd.polygon([(cx, cy), (cx + 3000 * math.cos(a), cy + 3000 * math.sin(a)), (cx + 3000 * math.cos(b), cy + 3000 * math.sin(b))], fill=(40, 24, 6))
im = ImageChops.screen(im, rays.filter(ImageFilter.GaussianBlur(3)))
big = Image.new("RGBA", (2 * 1300, 2 * 1300), (0, 0, 0, 0))
lion(ImageDraw.Draw(big), 1300, 1300, 1200)
big = big.resize((780, 780), Image.LANCZOS)
im = im.convert("RGBA"); im.alpha_composite(big, (cx - 390, cy - 390)); im = im.convert("RGB")
random.seed(3)
sp = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(sp)
for _ in range(260):
    x = random.uniform(0, W); y = random.uniform(0, H); r = random.uniform(.8, 3)
    sd.ellipse([x - r, y - r, x + r, y + r], fill=random.choice([(255, 200, 110), (255, 160, 60)]))
im = ImageChops.screen(im, sp.filter(ImageFilter.GaussianBlur(1.5)))
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120)
    ImageDraw.Draw(im).text((150, H - 300), "LION LINUX", font=f, fill=(255, 196, 80))
except Exception:
    pass
im.save("overlay/usr/share/backgrounds/lion/lion.png", optimize=True)
