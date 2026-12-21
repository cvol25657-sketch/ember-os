import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../shared"))
import art
from PIL import Image
im = Image.new("RGBA", (256, 256))
im.alpha_composite(art.bubble_sprite(124, (20, 160, 240)), (2, 2))
base = Image.new("RGBA", (256, 256)); from PIL import ImageDraw
ImageDraw.Draw(base).ellipse([6, 6, 249, 249], fill=(20, 140, 220, 210)); base.alpha_composite(im)
for p in ("usr/share/pixmaps/aqua-os.png", "etc/calamares/branding/aqua/logo.png"):
    os.makedirs(os.path.dirname(os.path.join(sys.argv[1], p)), exist_ok=True); base.save(os.path.join(sys.argv[1], p))
