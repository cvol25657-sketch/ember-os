import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def gpoly(img, pts, c1, c2, vertical=True):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    g = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(g)
    n = h if vertical else w
    for i in range(n):
        c = lerp(c1, c2, i / max(1, n - 1))
        gd.line([(0, i), (w, i)] if vertical else [(i, 0), (i, h)], fill=c)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
    img.paste(g, (x0, y0), m)

def petal(cx, cy, a, r0, r1, halfw, swirl):
    pts = []
    steps = 16
    for side in (-1, 1):
        seq = range(steps + 1) if side == -1 else range(steps, -1, -1)
        for k in seq:
            t = k / steps
            r = r0 + (r1 - r0) * t
            ang = a + swirl * t * t + side * halfw * (1 - t) ** 0.85
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts

def lion_head(S):
    """Front-facing lion head, RGBA, size S x S, drawn 3x then reduced."""
    K = 3; N = S * K
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    cx = cy = N / 2; R = N * .48
    layers = [(30, 0.99, 0.50, .075, .30, (176, 70, 14), (240, 120, 24), 0.0),
              (26, 0.84, 0.46, .075, .26, (222, 112, 22), (255, 176, 48), math.pi / 26),
              (22, 0.68, 0.40, .08, .22, (255, 160, 40), (255, 214, 96), 0.0)]
    for cnt, r1, r0, wid, sw, c1, c2, off in layers:
        for i in range(cnt):
            a = i * 2 * math.pi / cnt + off
            pts = petal(cx, cy, a, R * r0, R * r1, math.pi / cnt * 1.35, sw)
            # darker at base, lighter at tip
            gpoly(img, pts, c1, c2)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R * .50, cy - R * .50, cx + R * .50, cy + R * .50], fill=(150, 58, 12))
    # ears
    for s in (-1, 1):
        e = [(cx + s * R * .27, cy - R * .40), (cx + s * R * .52, cy - R * .50), (cx + s * R * .48, cy - R * .24)]
        gpoly(img, e, (255, 205, 100), (240, 150, 50))
        e2 = [(cx + s * R * .31, cy - R * .37), (cx + s * R * .46, cy - R * .44), (cx + s * R * .44, cy - R * .28)]
        gpoly(img, e2, (120, 50, 20), (160, 70, 24))
    # face (angular shield)
    face = [(0, -.40), (.20, -.37), (.38, -.24), (.41, -.02), (.34, .20), (.20, .38), (0, .46),
            (-.20, .38), (-.34, .20), (-.41, -.02), (-.38, -.24), (-.20, -.37)]
    fp = [(cx + x * R, cy + y * R) for x, y in face]
    gpoly(img, fp, (255, 226, 150), (244, 176, 78))
    # cheek shading
    for s in (-1, 1):
        ch = [(cx + s * R * .41, cy - R * .02), (cx + s * R * .34, cy + R * .20), (cx + s * R * .20, cy + R * .38), (cx + s * R * .28, cy + R * .12)]
        gpoly(img, ch, (232, 150, 60), (214, 124, 44))
    # nose bridge highlight
    gpoly(img, [(cx - R * .05, cy - R * .34), (cx + R * .05, cy - R * .34), (cx + R * .08, cy + R * .06), (cx - R * .08, cy + R * .06)], (255, 240, 200), (255, 226, 160))
    # brow + eyes
    for s in (-1, 1):
        brow = [(cx + s * R * .05, cy - R * .20), (cx + s * R * .36, cy - R * .26), (cx + s * R * .34, cy - R * .17), (cx + s * R * .08, cy - R * .11)]
        gpoly(img, brow, (120, 48, 18), (84, 32, 14))
        eye = [(cx + s * R * .08, cy - R * .07), (cx + s * R * .32, cy - R * .13), (cx + s * R * .24, cy - R * .02), (cx + s * R * .10, cy - R * .00)]
        gpoly(img, eye, (255, 210, 70), (255, 150, 20))
        px, py = cx + s * R * .21, cy - R * .075
        d.ellipse([px - R * .028, py - R * .028, px + R * .028, py + R * .03], fill=(40, 20, 12))
    # nose
    nose = [(cx - R * .12, cy + R * .06), (cx + R * .12, cy + R * .06), (cx + R * .07, cy + R * .17), (cx, cy + R * .21), (cx - R * .07, cy + R * .17)]
    gpoly(img, nose, (90, 44, 36), (46, 22, 20))
    gpoly(img, [(cx - R * .07, cy + R * .075), (cx + R * .03, cy + R * .075), (cx + R * .0, cy + R * .105), (cx - R * .06, cy + R * .105)], (150, 96, 84), (120, 70, 60))
    # muzzle
    for s in (-1, 1):
        d.ellipse([cx + s * R * .105 - R * .13, cy + R * .20 - R * .095, cx + s * R * .105 + R * .13, cy + R * .20 + R * .095], fill=(255, 240, 206))
        for k in range(3):
            d.ellipse([cx + s * R * (.13 + .06 * k) - R * .008, cy + R * (.17 + .02 * (k % 2)) - R * .008, cx + s * R * (.13 + .06 * k) + R * .008, cy + R * (.17 + .02 * (k % 2)) + R * .008], fill=(190, 120, 80))
    w = max(3, int(R * .02))
    d.line([(cx, cy + R * .21), (cx, cy + R * .28)], fill=(70, 34, 28), width=w)
    d.arc([cx - R * .17, cy + R * .21, cx, cy + R * .36], 5, 95, fill=(70, 34, 28), width=w)
    d.arc([cx, cy + R * .21, cx + R * .17, cy + R * .36], 85, 175, fill=(70, 34, 28), width=w)
    return img.resize((S, S), Image.LANCZOS)

def badge(S):
    K = 3; N = S * K
    b = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), fill=255)
    g = Image.new("RGB", (N, N))
    gd = ImageDraw.Draw(g)
    for y in range(N):
        gd.line([(0, y), (N, y)], fill=lerp((28, 40, 70), (10, 14, 28), y / N))
    glow = Image.new("RGB", (N, N)); ImageDraw.Draw(glow).ellipse([N * .15, N * .15, N * .85, N * .85], fill=(120, 60, 10))
    g = ImageChops.add(g, glow.filter(ImageFilter.GaussianBlur(N * .09)))
    b.paste(g, (0, 0), m)
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), outline=(255, 190, 70), width=int(N * .014))
    b = b.resize((S, S), Image.LANCZOS)
    head = lion_head(int(S * .84))
    b.alpha_composite(head, (int(S * .08), int(S * .09)))
    return b

logo = badge(512)
logo.resize((256, 256), Image.LANCZOS).save("overlay/usr/share/pixmaps/lion-logo.png")
logo.resize((256, 256), Image.LANCZOS).save("overlay/etc/calamares/branding/lion/logo.png")

# wallpaper
W, H = 2560, 1440
col = Image.new("RGB", (1, H))
for y in range(H):
    t = y / H
    col.putpixel((0, y), lerp((10, 14, 30), (30, 22, 30), t))
im = col.resize((W, H))
cx, cy = int(W * .68), int(H * .50)
glow = Image.new("RGB", (W, H))
ImageDraw.Draw(glow).ellipse([cx - 650, cy - 650, cx + 650, cy + 650], fill=(230, 110, 20))
im = ImageChops.screen(im, glow.filter(ImageFilter.GaussianBlur(240)))
rays = Image.new("RGB", (W, H)); rd = ImageDraw.Draw(rays)
for i in range(36):
    a = i * 2 * math.pi / 36 + .05; b = a + math.pi / 120
    rd.polygon([(cx, cy), (cx + 3200 * math.cos(a), cy + 3200 * math.sin(a)), (cx + 3200 * math.cos(b), cy + 3200 * math.sin(b))], fill=(26, 16, 6))
im = ImageChops.screen(im, rays.filter(ImageFilter.GaussianBlur(4)))
head = lion_head(980)
im = im.convert("RGBA"); im.alpha_composite(head, (cx - 490, cy - 490)); im = im.convert("RGB")
random.seed(3)
sp = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(sp)
for _ in range(240):
    x = random.uniform(0, W); y = random.uniform(0, H); r = random.uniform(.8, 2.8)
    sd.ellipse([x - r, y - r, x + r, y + r], fill=random.choice([(255, 200, 110), (255, 160, 60)]))
im = ImageChops.screen(im, sp.filter(ImageFilter.GaussianBlur(1.3)))
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
    dd = ImageDraw.Draw(im)
    dd.text((170, H - 330), "LION LINUX", font=f, fill=(255, 196, 80))
    dd.text((176, H - 200), "Rule your desktop.", font=f2, fill=(220, 190, 150))
except Exception:
    pass
im.save("overlay/usr/share/backgrounds/lion/lion.png", optimize=True)
