import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
acc="255,122,47"
def sec(n,bg,alt):
    return f"""
[Colors:{n}]
BackgroundNormal={bg}
BackgroundAlternate={alt}
ForegroundNormal=238,232,228
ForegroundInactive=160,150,145
ForegroundActive={acc}
ForegroundLink=255,160,90
ForegroundVisited=200,140,200
ForegroundNegative=237,80,80
ForegroundNeutral=240,180,60
ForegroundPositive=90,190,110
DecorationFocus={acc}
DecorationHover={acc}
"""
s="[General]\nName=Ember\nColorScheme=Ember\n"
s+=sec("Window","34,29,31","44,37,39")+sec("View","25,21,23","33,28,30")+sec("Button","48,40,43","60,49,52")+sec("Tooltip","44,37,39","34,29,31")+sec("Complementary","30,25,27","40,33,35")+sec("Header","40,33,35","34,29,31")+sec("Selection","196,82,24","160,66,20")
s+="\n[WM]\nactiveBackground=40,33,35\nactiveForeground=238,232,228\ninactiveBackground=34,29,31\ninactiveForeground=160,150,145\n"
open("overlay/usr/share/color-schemes/Ember.colors","w").write(s)
W,H=2560,1440
g=Image.new("RGB",(1,H))
for y in range(H):
    t=y/H
    g.putpixel((0,y),(int(18+70*t**2),int(14+18*t**2),int(24+4*t)))
im=g.resize((W,H))
random.seed(7)
glow=Image.new("RGB",(W,H))
ImageDraw.Draw(glow).ellipse([W*.30,H*.78,W*.70,H*1.35],fill=(255,100,20))
im=Image.blend(im,ImageChops.screen(im,glow.filter(ImageFilter.GaussianBlur(190))),.85)
sp=Image.new("RGB",(W,H)); d=ImageDraw.Draw(sp)
for _ in range(520):
    y=H-abs(random.gauss(0,H*.33)); x=random.gauss(W/2,W*.17+(H-y)*.35); r=random.uniform(.8,4.2)*(0.4+max(y,0)/H)
    d.ellipse([x-r,y-r,x+r,y+r],fill=random.choice([(255,150,50),(255,110,30),(255,200,110)]))
im=ImageChops.screen(im,sp.filter(ImageFilter.GaussianBlur(7)))
im=ImageChops.screen(im,sp)
im.save("overlay/usr/share/wallpapers/Ember/contents/images/2560x1440.png",optimize=True)
logo=Image.new("RGBA",(256,256),(0,0,0,0)); d=ImageDraw.Draw(logo)
d.polygon([(128,14),(196,110),(212,166),(184,220),(128,242),(72,220),(44,166),(64,108),(96,132),(96,78)],fill=(255,110,35,255))
d.polygon([(130,112),(168,166),(160,208),(128,224),(96,208),(90,170)],fill=(255,200,90,255))
logo.save("overlay/etc/calamares/branding/ember/logo.png")
