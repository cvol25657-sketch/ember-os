#!/usr/bin/env python3
"""Original wallpapers shared by Ember OS and Aqua OS.  usage: art.py ROOTDIR"""
import sys, os, json, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W, H = 1920, 1080

def grad(stops):
    y = np.linspace(0, 1, H)
    p = [s[0] for s in stops]
    a = np.stack([np.interp(y, p, [s[1][c] for s in stops]) for c in range(3)], 1)
    return Image.fromarray(np.repeat(a[:, None, :], W, 1).astype(np.uint8), "RGB")

def glow(im, xy, color, blur, amount=1.0):
    g = Image.new("RGB", im.size)
    ImageDraw.Draw(g).ellipse(xy, fill=tuple(int(c * amount) for c in color))
    return ImageChops.screen(im, g.filter(ImageFilter.GaussianBlur(blur)))

def bubble_sprite(r, tint=(220, 245, 255)):
    s = r * 2 + 4
    y, x = np.mgrid[0:s, 0:s] - s / 2
    d = np.sqrt(x * x + y * y) / r
    a = np.where(d <= 1, 18 + 190 * d ** 5, 0)
    a = a * np.clip((1 - d) * r / 1.5, 0, 1)
    spec = np.exp(-(((x + r * .38) ** 2) / (r * .26) ** 2 + ((y + r * .46) ** 2) / (r * .16) ** 2))
    spec2 = np.exp(-(((x - r * .4) ** 2 + (y - r * .5) ** 2) / (r * .12) ** 2)) * .5
    a = np.clip(a + 255 * (spec + spec2) * (d <= 1), 0, 255)
    rgb = np.zeros((s, s, 3)) + tint
    rgb += (255 - rgb) * np.clip(spec + spec2, 0, 1)[..., None]
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA")

def bubbles(im, n, rmin, rmax, seed):
    rnd = random.Random(seed); im = im.convert("RGBA")
    for _ in range(n):
        r = int(rmin + (rmax - rmin) * rnd.random() ** 2.5)
        im.alpha_composite(bubble_sprite(r), (rnd.randint(0, W - 2 * r - 4), rnd.randint(0, H - 2 * r - 4)))
    return im.convert("RGB")

def ribbons(im, color, n, y0, amp, seed, alpha=60):
    rnd = random.Random(seed); layer = Image.new("RGB", im.size)
    d = ImageDraw.Draw(layer)
    for i in range(n):
        ph, f = rnd.random() * 6.3, 1 + rnd.random() * 1.6
        pts = [(x, y0 + i * 14 + amp * math.sin(x / W * 6.3 * f + ph)) for x in range(0, W + 20, 20)]
        d.line(pts, fill=tuple(int(c * alpha / 100) for c in color), width=rnd.randint(3, 18))
    return ImageChops.screen(im, layer.filter(ImageFilter.GaussianBlur(5)))

def clouds(im, seed):
    rnd = random.Random(seed); g = Image.new("L", im.size); d = ImageDraw.Draw(g)
    for cx, cy in [(330, 260), (1450, 190), (980, 380)]:
        for _ in range(34):
            x, y, r = cx + rnd.gauss(0, 120), cy + rnd.gauss(0, 30), rnd.randint(35, 100)
            d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=205)
    return Image.composite(Image.new("RGB", im.size, (255, 255, 255)), im, g.filter(ImageFilter.GaussianBlur(16)))

def hills(im):
    im = im.convert("RGBA")
    for base, amp, ph, top, bot in [(700, 90, 1.0, (150, 214, 70), (54, 140, 40)), (830, 110, 3.6, (122, 196, 44), (28, 104, 28))]:
        m = Image.new("L", (W, H)); pts = [(x, base + amp * math.sin(x / W * 5 + ph)) for x in range(0, W + 16, 16)]
        ImageDraw.Draw(m).polygon(pts + [(W, H), (0, H)], fill=255)
        fill = grad([(0, top), (base / H, top), (1, bot)]).convert("RGBA")
        im = Image.composite(fill, im, m)
    return im.convert("RGB")

def meadow():
    im = grad([(0, (22, 110, 214)), (.55, (130, 205, 250)), (1, (220, 245, 255))])
    im = glow(im, [1500, -200, 2100, 400], (255, 250, 200), 120)
    return bubbles(hills(clouds(im, 3)), 26, 12, 90, 5)

def ocean():
    im = grad([(0, (90, 220, 235)), (.35, (12, 130, 190)), (1, (2, 22, 60))])
    rays = Image.new("RGB", (W, H)); d = ImageDraw.Draw(rays); rnd = random.Random(8)
    for i in range(11):
        x = i * 190 + rnd.randint(-60, 60)
        d.polygon([(x, -10), (x + 70, -10), (x - 180, H), (x - 420, H)], fill=(30, 70, 70))
    im = ImageChops.screen(im, rays.filter(ImageFilter.GaussianBlur(28)))
    return bubbles(ribbons(im, (120, 255, 240), 5, 120, 40, 2), 55, 6, 60, 11)

def aurora():
    im = grad([(0, (4, 8, 32)), (1, (8, 40, 66))])
    for c, y, s in [((60, 255, 170), 380, 1), ((70, 180, 255), 500, 4), ((180, 100, 255), 300, 9)]:
        im = ribbons(im, c, 14, y, 150, s, 55)
    return bubbles(im, 14, 20, 100, 21)

def bubblesky():
    im = grad([(0, (120, 200, 255)), (.6, (205, 238, 255)), (1, (255, 255, 255))])
    im = glow(im, [-300, 500, 900, 1500], (60, 230, 200), 160, .6)
    im = ribbons(im, (255, 255, 255), 9, 690, 90, 14, 75)
    return bubbles(im, 48, 14, 140, 31)

def lagoon():
    im = grad([(0, (6, 10, 40)), (.6, (20, 70, 120)), (.62, (12, 90, 110)), (1, (2, 20, 36))])
    im = glow(im, [820, 420, 1100, 700], (255, 220, 170), 80)
    d = ImageDraw.Draw(im); rnd = random.Random(4)
    for _ in range(420):
        x, y = rnd.randint(0, W), rnd.randint(0, 560); d.ellipse([x, y, x + 2, y + 2], fill=(210, 230, 255))
    for i in range(130):
        y = 672 + i * 3.1; w = rnd.randint(20, 180); x = 960 + rnd.gauss(0, 30 + i * 3)
        d.line([(x - w / 2, y), (x + w / 2, y)], fill=(120, 180, 190), width=1)
    return bubbles(im, 16, 10, 70, 41)

def embers():
    im = grad([(0, (18, 14, 24)), (1, (88, 32, 28))])
    im = glow(im, [580, 840, 1340, 1460], (255, 100, 20), 150)
    sp = Image.new("RGB", (W, H)); d = ImageDraw.Draw(sp); rnd = random.Random(7)
    for _ in range(480):
        y = H - abs(rnd.gauss(0, H * .33)); x = rnd.gauss(W / 2, W * .17 + (H - y) * .35); r = rnd.uniform(.6, 3.4) * (.4 + max(y, 0) / H)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 150, 50), (255, 110, 30), (255, 200, 110)]))
    return ImageChops.screen(ImageChops.screen(im, sp.filter(ImageFilter.GaussianBlur(6))), sp)

ALL = {"AeroMeadow": meadow, "OceanGlass": ocean, "AuroraGlass": aurora,
       "BubbleSky": bubblesky, "MoonLagoon": lagoon, "EmberSparks": embers}

if __name__ == "__main__":
    for name, fn in ALL.items():
        d = os.path.join(sys.argv[1], "usr/share/wallpapers", name, "contents/images")
        os.makedirs(d, exist_ok=True)
        fn().save(os.path.join(d, "1920x1080.png"))
        json.dump({"KPlugin": {"Id": name, "Name": name, "License": "CC0-1.0"}}, open(os.path.join(d, "../../metadata.json"), "w"))
