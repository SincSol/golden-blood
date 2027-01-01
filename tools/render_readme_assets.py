#!/usr/bin/env python3
"""Render original README artwork. Requires Python 3 and Pillow (tested: 12.1.1).

Run: python3 tools/render_readme_assets.py
Optional: GOLDEN_FONT_DIR=/path/to/dejavu (DejaVu Sans regular/bold/mono).
Outputs are repository-local; no network, external images, or font downloads.
"""
from pathlib import Path
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'assets'
OUT.mkdir(parents=True, exist_ok=True)
FONT = Path(os.environ.get('GOLDEN_FONT_DIR', '/usr/share/fonts/truetype/dejavu'))
S = 2
BG = '#14120e'
GOLD = '#f0bc42'
TEXT = '#f3efe6'
MUTED = '#a59d8c'


def font(size, bold=False, mono=False):
    name = 'DejaVuSansMono.ttf' if mono else ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    return ImageFont.truetype(str(FONT / name), int(size * S))


def txt(draw, xy, text, size=16, fill=TEXT, bold=False, mono=False):
    draw.text(tuple(int(v*S) for v in xy), text, fill=fill, font=font(size, bold, mono))


def line(draw, coords, fill, width=1):
    draw.line([(int(x*S), int(y*S)) for x, y in coords], fill=fill, width=width*S)


def rect(draw, bounds, fill, outline=None, radius=12):
    draw.rounded_rectangle(tuple(int(v*S) for v in bounds), radius=radius*S,
                           fill=fill, outline=outline, width=S)


def down(draw, x, y0, y1):
    line(draw, [(x, y0), (x, y1)], '#7a7362')
    line(draw, [(x-4, y1-6), (x, y1), (x+4, y1-6)], '#7a7362')


def droplet(cx, cy, scale=1):
    segments = [((0,-110),(18,-71),(93,-8),(93,40)),
                ((93,40),(93,92),(50,125),(0,125)),
                ((0,125),(-50,125),(-93,92),(-93,40)),
                ((-93,40),(-93,-8),(-18,-71),(0,-110))]
    pts=[]
    for a,b,c,d in segments:
        for k in range(41):
            t=k/40
            x=(1-t)**3*a[0]+3*(1-t)**2*t*b[0]+3*(1-t)*t*t*c[0]+t**3*d[0]
            y=(1-t)**3*a[1]+3*(1-t)**2*t*b[1]+3*(1-t)*t*t*c[1]+t**3*d[1]
            pts.append((int((cx+x*scale)*S),int((cy+y*scale)*S)))
    return pts


def hero():
    w,h=1200,460
    base=Image.new('RGB',(w*S,h*S),BG)
    d=ImageDraw.Draw(base)
    # Quiet drafting grid behind the orbital symbol.
    for x in range(660,1200,32):
        line(d,[(x,40),(x,384)],'#201c14')
    for y in range(48,384,32):
        line(d,[(660,y),(1168,y)],'#201c14')
    rect(d,(56,38,265,67),'#272115','#4d3c1d',14)
    txt(d,(72,45),'FOUNDATIONS / 01',12,GOLD,mono=True)
    txt(d,(56,99),'Golden',77,TEXT,bold=True)
    txt(d,(56,183),'Blood',77,GOLD,bold=True)
    txt(d,(60,293),'Your UI. Our foundation.',25,TEXT)
    txt(d,(60,337),'THE APPLICATION FRAMEWORK FOR BLOOD',12,MUTED,mono=True)
    cx,cy=923,207
    glow=Image.new('RGB',base.size,0)
    gd=ImageDraw.Draw(glow)
    gd.ellipse(((cx-112)*S,(cy-92)*S,(cx+112)*S,(cy+120)*S),fill='#3b2c0d')
    glow=glow.filter(ImageFilter.GaussianBlur(50*S))
    from PIL import ImageChops
    base=ImageChops.add(base,glow)
    d=ImageDraw.Draw(base)
    for r in [142,179]:
        d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),outline='#4b3b1e',width=S)
    # Original open-centred drop; a metallic gradient is clipped to its silhouette.
    mask=Image.new('L',base.size,0)
    md=ImageDraw.Draw(mask)
    md.polygon(droplet(cx,cy,.88),fill=255)
    md.polygon(droplet(cx,cy+12,.57),fill=0)
    grad=Image.new('RGB',base.size)
    gd=ImageDraw.Draw(grad)
    stops=[(0,(110,64,13)),(.20,(244,184,56)),(.43,(255,235,170)),(.55,(177,111,22)),(.77,(245,194,79)),(1,(118,72,18))]
    for x in range(w*S):
        u=max(0,min(1,(x/S-(cx-94))/188))
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if a<=u<=b:
                v=(u-a)/(b-a)
                color=tuple(round(ca[i]*(1-v)+cb[i]*v) for i in range(3))
                break
        gd.line((x,0,x,h*S),fill=color)
    base.paste(grad,(0,0),mask)
    d=ImageDraw.Draw(base)
    d.line(droplet(cx,cy,.88),fill='#ffe9ac',width=S)
    txt(d,(898,211),'GB',19,GOLD,bold=True)
    line(d,[(56,392),(1144,392)],'#493a21')
    txt(d,(58,416),'SIX TARGETS. ONE FOUNDATION.',11,MUTED,mono=True)
    txt(d,(565,412),'macOS   /   Windows   /   Linux   /   Web   /   iOS   /   Android',14,TEXT)

    def frame(i):
        im=base.copy()
        d=ImageDraw.Draw(im)
        phase=i/72*2*math.pi
        for radius,offset in [(142,0),(179,math.pi)]:
            for j in range(26):
                a=phase+offset-j*.014
                x=cx+radius*math.cos(a)
                y=cy+radius*math.sin(a)
                k=(1-j/26)
                color=tuple(int(v) for v in (75+165*k,58+130*k,30+74*k))
                rr=1.4+1.3*k
                d.ellipse(((x-rr)*S,(y-rr)*S,(x+rr)*S,(y+rr)*S),fill=color)
        return im.resize((w,h),Image.Resampling.LANCZOS)

    frames=[frame(i) for i in range(72)]
    frames[0].save(OUT/'golden-blood-hero.png',optimize=True)
    # Shared palette avoids flicker. The six-second loop has no flashing or text motion.
    palette=frames[0].quantize(colors=128)
    frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT/'golden-blood-hero.gif',save_all=True,append_images=frames[1:],
                   duration=80,loop=0,optimize=True,disposal=1)


def architecture():
    im=Image.new('RGB',(1200*S,650*S),BG)
    d=ImageDraw.Draw(im)
    txt(d,(48,33),'BUILT AROUND YOUR APP',13,GOLD,mono=True)
    txt(d,(48,63),'One foundation. Your choice of UI.',30,TEXT,bold=True)
    txt(d,(942,43),'PROPOSED DESIGN',12,MUTED,mono=True)

    def box(x,y,w,h,title,subtitle,gold=False):
        rect(d,(x,y,x+w,y+h),'#282115' if gold else '#1e1b16','#826527' if gold else '#4b4436')
        txt(d,(x+23,y+19),title,22,GOLD if gold else TEXT,bold=True)
        txt(d,(x+23,y+55),subtitle,14,MUTED)

    box(48,139,464,100,'Shared app logic','State, business rules and window-free tests')
    box(688,139,464,100,'App presentation','Your interface and host-specific interactions')
    down(d,280,239,283)
    down(d,920,239,283)
    box(48,283,464,113,'Golden core','Lifecycle, configuration and scoped permissions',True)
    box(688,283,464,113,'Chosen UI host','Widgets, layout, rendering and input')
    line(d,[(512,340),(688,340)],'#b18b3d')
    rect(d,(534,306,666,374),'#2e2515','#826527',8)
    txt(d,(550,317),'Adapter',17,GOLD,bold=True)
    txt(d,(550,344),'contract',12,MUTED)
    down(d,280,396,440)
    box(48,440,464,88,'Selected providers','Typed services and native bridges')
    txt(d,(710,452),'UI-INDEPENDENT CORE',12,GOLD,mono=True)
    txt(d,(710,478),'One host owns its event loop.',15,MUTED)
    down(d,280,528,568)
    line(d,[(1132,396),(1170,396),(1170,548),(920,548)],'#7a7362')
    down(d,920,548,568)
    rect(d,(48,568,1152,622),'#1e1b16','#4b4436',10)
    txt(d,(75,584),'OS / BROWSER',13,GOLD,mono=True)
    txt(d,(345,582),'macOS     Windows     Linux     Web     iOS     Android',16,TEXT)
    im.resize((1200,650),Image.Resampling.LANCZOS).save(OUT/'architecture.png',optimize=True)


def mark():
    (OUT/'golden-mark.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 280" role="img" aria-labelledby="title">
<title id="title">Golden Blood droplet mark</title>
<defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffe9ac"/><stop offset=".48" stop-color="#f0bc42"/><stop offset="1" stop-color="#9f6415"/></linearGradient></defs>
<path fill="url(#gold)" fill-rule="evenodd" d="M120 15C138 54 213 117 213 165C213 217 170 250 120 250C70 250 27 217 27 165C27 117 102 54 120 15ZM120 78C108 105 60 145 60 176C60 210 88 231 120 231C152 231 180 210 180 176C180 145 132 105 120 78Z"/>
</svg>\n''')


if __name__=='__main__':
    hero()
    architecture()
    mark()
    for p in sorted(OUT.iterdir()):
        print(f'{p.relative_to(ROOT)}: {p.stat().st_size:,} bytes')
