import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(w, h, c1, c2):
    g = Image.new("RGB", (w, h)); d = ImageDraw.Draw(g)
    for y in range(h): d.line([(0, y), (w, y)], fill=lerp(c1, c2, y / max(1, h - 1)))
    return g

def bean(S, body=((120, 70, 42), (62, 33, 20)), crease=(236, 206, 160), rot=35):
    K = 3; N = S * K
    L = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    rx, ry = N * .42, N * .30
    box = [N / 2 - rx, N / 2 - ry, N / 2 + rx, N / 2 + ry]
    m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).ellipse(box, fill=255)
    L.paste(vgrad(N, N, *body), (0, 0), m)
    d = ImageDraw.Draw(L)
    pts = [(N / 2 + t * rx * .86, N / 2 + math.sin(t * math.pi) * ry * .26) for t in [i / 40 * 2 - 1 for i in range(41)]]
    d.line([(x, y + ry * .05) for x, y in pts], fill=tuple(int(c * .45) for c in body[1]), width=int(ry * .17), joint="curve")
    d.line(pts, fill=crease, width=int(ry * .12), joint="curve")
    hl = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([N / 2 - rx * .62, N / 2 - ry * .82, N / 2 + rx * .1, N / 2 - ry * .35], fill=(255, 235, 205, 70))
    L.alpha_composite(hl.filter(ImageFilter.GaussianBlur(N * .012)))
    L = L.rotate(rot, resample=Image.BICUBIC)
    return L.resize((S, S), Image.LANCZOS)

def badge(S):
    K = 3; N = S * K
    b = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), fill=255)
    b.paste(vgrad(N, N, (246, 226, 190), (196, 134, 76)), (0, 0), m)
    ImageDraw.Draw(b).rounded_rectangle([N * .02, N * .02, N * .98, N * .98], radius=int(N * .22), outline=(92, 52, 30), width=int(N * .014))
    b = b.resize((S, S), Image.LANCZOS)
    b.alpha_composite(bean(int(S * .86)), (int(S * .07), int(S * .07)))
    return b

badge(512).resize((256, 256), Image.LANCZOS).save("assets/beanara-logo.png")
bean(128, body=((226, 160, 92), (156, 96, 52)), crease=(60, 32, 20)).save("assets/beanara-menu.png")

W, H = 2560, 1440
im = vgrad(W, H, (22, 12, 9), (58, 34, 22))
for (x, y, r, c) in ((.80, .15, 760, (150, 80, 30)), (.10, .90, 820, (110, 60, 26)), (.55, .55, 520, (70, 38, 20))):
    gl = Image.new("RGB", (W, H)); ImageDraw.Draw(gl).ellipse([W * x - r, H * y - r, W * x + r, H * y + r], fill=c)
    im = ImageChops.screen(im, gl.filter(ImageFilter.GaussianBlur(250)))
sw = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(sw)
for i in range(60):
    t = i / 59; c = lerp((250, 220, 170), (200, 130, 70), t); c = tuple(int(v * .42) for v in c)
    pts = []
    for x in range(0, W + 20, 16):
        y = H * .50 + (i - 30) * 11 + 150 * math.sin(x / 640 + i * .045) + 70 * math.sin(x / 260 + i * .09 + 2) - (x / W) * 140
        pts.append((x, y))
    sd.line(pts, fill=c, width=2)
im = ImageChops.screen(im, sw.filter(ImageFilter.GaussianBlur(1.1)))
random.seed(11)
dust = Image.new("RGB", (W, H)); dd = ImageDraw.Draw(dust)
for _ in range(180):
    x = random.uniform(0, W); y = random.uniform(0, H); r = random.uniform(.8, 2.4)
    dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 215, 160))
im = ImageChops.screen(im, dust.filter(ImageFilter.GaussianBlur(1.3)))
im.save("assets/beanara-wallpaper.png", optimize=True)
