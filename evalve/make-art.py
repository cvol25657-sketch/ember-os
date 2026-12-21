import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

CY, VI = (34, 211, 238), (139, 92, 246)
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def gpoly(img, pts, c1, c2, horizontal=True):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    g = Image.new("RGB", (w, h)); gd = ImageDraw.Draw(g)
    n = w if horizontal else h
    for i in range(n):
        c = lerp(c1, c2, i / max(1, n - 1))
        gd.line([(i, 0), (i, h)] if horizontal else [(0, i), (w, i)], fill=c)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
    img.paste(g, (x0, y0), m)

def emblem(S):
    """Hexagon ring with an 'E' made of three growing bars."""
    K = 3; N = S * K
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    cx = cy = N / 2; R = N * .46
    hexp = lambda r: [(cx + r * math.cos(math.radians(60 * i - 90)), cy + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    outer, inner = hexp(R), hexp(R * .84)
    ring = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    gpoly(ring, outer, CY, VI, horizontal=False)
    hole = Image.new("L", (N, N), 0)
    ImageDraw.Draw(hole).polygon(inner, fill=255)
    ring.paste((0, 0, 0, 0), (0, 0), hole)
    img.alpha_composite(ring)
    # the E: spine + three bars that grow longer toward the bottom, slanted ends
    u = R / 10
    x0 = cx - 2.9 * u
    top, gap, bh = cy - 4.4 * u, 1.0 * u, 2.0 * u
    spine = [(x0, top), (x0 + 2.1 * u, top), (x0 + 2.1 * u, top + 3 * bh + 2 * gap), (x0, top + 3 * bh + 2 * gap)]
    gpoly(img, spine, CY, lerp(CY, VI, .35))
    for i, ln in enumerate((4.4, 5.6, 6.8)):
        y = top + i * (bh + gap)
        bar = [(x0 + 2.1 * u, y), (x0 + ln * u, y), (x0 + (ln - .9) * u, y + bh), (x0 + 2.1 * u, y + bh)]
        gpoly(img, bar, lerp(CY, VI, .3 + i * .25), lerp(CY, VI, .6 + i * .2))
    return img.resize((S, S), Image.LANCZOS)

def badge(S):
    K = 3; N = S * K
    b = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), fill=255)
    g = Image.new("RGB", (N, N)); gd = ImageDraw.Draw(g)
    for y in range(N):
        gd.line([(0, y), (N, y)], fill=lerp((16, 24, 52), (6, 8, 22), y / N))
    glow = Image.new("RGB", (N, N)); ImageDraw.Draw(glow).ellipse([N * .2, N * .2, N * .8, N * .8], fill=(30, 40, 110))
    g = ImageChops.add(g, glow.filter(ImageFilter.GaussianBlur(N * .1)))
    b.paste(g, (0, 0), m)
    ImageDraw.Draw(b).rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), outline=(70, 190, 240), width=int(N * .013))
    b = b.resize((S, S), Image.LANCZOS)
    b.alpha_composite(emblem(int(S * .82)), (int(S * .09), int(S * .09)))
    return b

logo = badge(512).resize((256, 256), Image.LANCZOS)
logo.save("overlay/usr/share/pixmaps/evalve-logo.png")
logo.save("overlay/etc/calamares/branding/evalve/logo.png")

W, H = 2560, 1440
col = Image.new("RGB", (1, H))
for y in range(H):
    col.putpixel((0, y), lerp((4, 7, 20), (18, 10, 42), y / H))
im = col.resize((W, H))
for (x, y, r, c) in ((.15, .95, 800, (10, 110, 150)), (.85, .10, 900, (90, 50, 190)), (.62, .55, 500, (30, 60, 140))):
    gl = Image.new("RGB", (W, H)); ImageDraw.Draw(gl).ellipse([W * x - r, H * y - r, W * x + r, H * y + r], fill=c)
    im = ImageChops.screen(im, gl.filter(ImageFilter.GaussianBlur(260)))
waves = Image.new("RGB", (W, H)); wd = ImageDraw.Draw(waves)
for i in range(46):
    t = i / 45; c = lerp(CY, VI, t); c = tuple(int(v * .55) for v in c)
    pts = []
    for x in range(0, W + 20, 20):
        y = H * .62 + i * 9 - 70 * math.sin(x / 520 + i * .07) - 40 * math.sin(x / 230 + i * .11 + 1) + (x / W) * -260
        pts.append((x, y))
    wd.line(pts, fill=c, width=2)
im = ImageChops.screen(im, waves.filter(ImageFilter.GaussianBlur(1.2)))
em = emblem(760)
halo = Image.new("RGB", (W, H)); ImageDraw.Draw(halo).ellipse([W * .70 - 420, H * .42 - 420, W * .70 + 420, H * .42 + 420], fill=(40, 70, 170))
im = ImageChops.screen(im, halo.filter(ImageFilter.GaussianBlur(160)))
im = im.convert("RGBA"); im.alpha_composite(em, (int(W * .70) - 380, int(H * .42) - 380)); im = im.convert("RGB")
random.seed(5)
sp = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(sp)
for _ in range(220):
    x = random.uniform(0, W); y = random.uniform(0, H * .7); r = random.uniform(.7, 2.4)
    sd.ellipse([x - r, y - r, x + r, y + r], fill=random.choice([(170, 220, 255), (200, 170, 255)]))
im = ImageChops.screen(im, sp.filter(ImageFilter.GaussianBlur(1.2)))
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
    dd = ImageDraw.Draw(im)
    dd.text((170, 330), "EVALVE LINUX", font=f, fill=(150, 225, 250))
    dd.text((176, 460), "Evolve your desktop.", font=f2, fill=(190, 180, 240))
except Exception:
    pass
im.save("overlay/usr/share/backgrounds/evalve/evalve.png", optimize=True)
