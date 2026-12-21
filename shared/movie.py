#!/usr/bin/env python3
"""Renders the ~2 minute intro movie, with its own synthesized music.  usage: movie.py aqua|ember OUT.mp4"""
import sys, math, random, subprocess, wave, tempfile, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art
W, H, FPS, SCENE, N = 1280, 720, 24, 15, 8
kind = sys.argv[1] if len(sys.argv) > 1 else "aqua"

SCRIPTS = {
 "aqua": [("AeroMeadow", "Aqua OS", "Dive in."), ("OceanGlass", "Clear as water", "Glass panels and see-through windows"),
          ("BubbleSky", "Light or dark", "Change it any time, right from the dock"), ("OceanGlass", "Touch the water", "Big glass buttons that ripple when you click"),
          ("AeroMeadow", "A brighter web", "Firefox, dressed in glass and sky"), ("AuroraGlass", "Your view", "A collection of wallpapers, shared with Ember OS"),
          ("MoonLagoon", "Built on Debian", "Steady underneath, shining on top"), ("BubbleSky", "Welcome", "Aqua OS is yours")],
 "ember": [("EmberSparks", "Ember OS", "A spark is all it takes."), ("EmberSparks", "Warm and dark", "Easy on the eyes, late into the night"),
           ("MoonLagoon", "Plasma desktop", "Everything where you expect it"), ("AuroraGlass", "Your view", "A collection of wallpapers, shared with Aqua OS"),
           ("EmberSparks", "Get things done", "Files, web, music, notes and more"), ("OceanGlass", "Make it yours", "Colors, panels, widgets: you decide"),
           ("AeroMeadow", "Built on Ubuntu", "A long-term base you can lean on"), ("EmberSparks", "Welcome", "Light it up")]}

def font(size, bold=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), size)

def card(title, sub, accent):
    f1, f2 = font(64, True), font(28)
    w = int(max(f1.getlength(title), f2.getlength(sub))) + 110; h = 200
    ss = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(ss)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 44, fill=(10, 30, 55, 120), outline=(255, 255, 255, 190), width=2)
    gl = Image.new("RGBA", (w, h)); ImageDraw.Draw(gl).rounded_rectangle([10, 7, w - 10, h * .46], 34, fill=(255, 255, 255, 46))
    ss.alpha_composite(gl); d = ImageDraw.Draw(ss)
    d.text((w / 2, 74), title, font=f1, fill=(255, 255, 255, 255), anchor="mm")
    d.rounded_rectangle([w / 2 - 70, 120, w / 2 + 70, 126], 3, fill=accent + (255,))
    d.text((w / 2, 158), sub, font=f2, fill=(230, 244, 255, 255), anchor="mm")
    return ss

def smooth(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def init():
    global BG, CARDS, ORBS
    accent = (255, 130, 50) if kind == "ember" else (80, 220, 255)
    BG = {n: art.ALL[n]().resize((1472, 828), Image.LANCZOS) for n in {s[0] for s in SCRIPTS[kind]}}
    CARDS = [card(s[1], s[2], accent) for s in SCRIPTS[kind]]
    ORBS = [art.bubble_sprite(r, (255, 170, 90) if kind == "ember" else (210, 240, 255)) for r in (10, 18, 30, 52)]

def base(i, p):
    z = 1.0 + .13 * (p if i % 2 == 0 else 1 - p)
    cw, ch = 1472 / z, 828 / z
    x = (1472 - cw) * (p if i % 3 else 1 - p); y = (828 - ch) * .5
    return BG[SCRIPTS[kind][i][0]].resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))

def ripple(im, cx, cy, age):
    a = np.asarray(im); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy) + 1e-3
    front = age * 620
    amp = 30 * math.exp(-age * 1.1) * np.exp(-((r - front) / 110) ** 2) * np.sin((r - front) / 17)
    sx = np.clip(xx + dx / r * amp, 0, W - 1).astype(np.int32); sy = np.clip(yy + dy / r * amp, 0, H - 1).astype(np.int32)
    out = a[sy, sx].astype(np.int16) + (amp * 1.6).astype(np.int16)[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def frame(n):
    t = n / FPS; i = min(N - 1, int(t // SCENE)); lt = t - i * SCENE; p = lt / SCENE
    im = base(i, p)
    if i > 0 and lt < 1.4:
        prev = base(i - 1, 1.0)
        im = Image.blend(prev, im, smooth(lt / 1.4))
    im = im.convert("RGBA")
    rnd = random.Random(99)
    for k in range(46):
        o = ORBS[rnd.choice([0, 0, 0, 1, 1, 2, 3])]; speed = rnd.uniform(18, 70); x0 = rnd.uniform(-40, W)
        y = H + 80 - (t * speed + rnd.uniform(0, H + 160)) % (H + 160)
        x = x0 + 28 * math.sin(t * .7 + k)
        im.alpha_composite(o, (int(max(0, x)), int(max(0, y)))) if y >= 0 else None
    c = CARDS[i]; k = smooth((lt - 1.2) / 1.2) * (1 - smooth((lt - 13.2) / 1.2))
    if k > 0:
        cc = c.copy(); cc.putalpha(c.getchannel("A").point(lambda v: int(v * k)))
        y = int(360 - c.height / 2 + 40 * (1 - smooth((lt - 1.2) / 1.6)) + 5 * math.sin(t * 1.3))
        im.alpha_composite(cc, (int(W / 2 - c.width / 2), y))
    im = im.convert("RGB")
    if 1.0 < lt < 4.2:
        im = ripple(im, W / 2 + (-260 if i % 2 else 260), H * .62, lt - 1.0)
    fade = min(smooth(t / 2.5), smooth((N * SCENE - t) / 3))
    if fade < 1:
        im = im.point(lambda v: int(v * fade))
    return im.tobytes()

def music(path):
    sr = 32000; total = N * SCENE; out = np.zeros(total * sr)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 65]] if kind == "aqua" else [[45, 52, 60, 64], [41, 48, 57, 64], [48, 55, 64, 67], [43, 50, 59, 62]]
    def add(at, dur, f, vol, attack, decay):
        a = int(at * sr); n = min(int(dur * sr), len(out) - a)
        if n <= 0: return
        t = np.arange(n) / sr
        env = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / min(dur / 2, 1.0)).clip(0) * np.exp(-t * decay)
        out[a:a + n] += vol * env * (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) + .15 * np.sin(2 * np.pi * f * 1.004 * t))
    rnd = random.Random(5)
    for b in range(total // 5):
        ch = chords[b % 4]
        for m in ch: add(b * 5, 6.0, hz(m), .05, 1.5, .08)
        if b >= 2:
            step = .625 if kind == "aqua" else .5
            for s in range(int(5 / step)):
                add(b * 5 + s * step, 1.4, hz(ch[[1, 2, 3, 2][s % 4]] + 12), .06, .01, 3.2)
        if b >= 5 and b % 2: add(b * 5 + rnd.random() * 3, 3, hz(rnd.choice(ch) + 24), .045, .02, 1.4)
    for i in range(N):
        add(i * SCENE + 1.0, 2.0, hz(84), .07, .005, 2.6); add(i * SCENE + 1.12, 2.0, hz(91), .05, .005, 2.6)
    env = np.minimum(1, np.arange(len(out)) / (sr * 3)) * np.minimum(1, (len(out) - np.arange(len(out))) / (sr * 4))
    out = out * env; out = out / np.abs(out).max() * .8
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    out = sys.argv[2]; wav = tempfile.mktemp(suffix=".wav"); music(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "26", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), init) as pool:
        for f in pool.imap(frame, range(N * SCENE * FPS), chunksize=8):
            ff.stdin.write(f)
    ff.stdin.close(); os.remove(wav); sys.exit(ff.wait())
