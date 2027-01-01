#!/usr/bin/env python3
"""Render original README artwork. Requires Python 3 and Pillow (tested: 12.1.1).

Run: python3 tools/render_readme_assets.py
Optional: GOLDEN_FONT_DIR=/path/to/dejavu (DejaVu Sans regular/bold/mono).
Outputs are repository-local; no network, external images, or font downloads.
"""
from pathlib import Path
import math
import os
from PIL import Image, ImageDraw, ImageFont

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


# Hand-drawn 5 x 7 glyphs keep the wordmark independent of external pixel fonts.
GLYPHS = {
    'G': ['01110','10001','10000','10111','10001','10001','01110'],
    'O': ['01110','10001','10001','10001','10001','10001','01110'],
    'L': ['10000','10000','10000','10000','10000','10000','11111'],
    'D': ['11110','10001','10001','10001','10001','10001','11110'],
    'E': ['11111','10000','10000','11110','10000','10000','11111'],
    'N': ['10001','11001','11001','10101','10011','10011','10001'],
    'B': ['11110','10001','10001','11110','10001','10001','11110'],
}


def pixel_title(draw, xy, text, cell, color):
    x, y = xy
    for char in text:
        for row, bits in enumerate(GLYPHS[char]):
            for col, bit in enumerate(bits):
                if bit == '1':
                    left, top = x + col * cell, y + row * cell
                    draw.rectangle((left, top, left + cell - 1, top + cell - 1), fill=color)
        x += cell * 6


def drop_sprite():
    """A hollow, faceted droplet on a literal pixel grid; shared by GIF and SVG."""
    sprite = Image.new('RGBA', (48, 64))
    mask = Image.new('L', sprite.size)
    d = ImageDraw.Draw(mask)
    d.polygon([(23,2),(27,11),(33,20),(41,31),(45,40),(45,49),
               (41,56),(34,60),(27,62),(19,62),(11,60),(4,56),
               (1,49),(1,40),(5,31),(13,20),(19,11)], fill=255)
    d.polygon([(23,19),(27,27),(32,34),(37,42),(37,48),(34,52),
               (29,55),(18,55),(12,52),(9,48),(9,42),(14,34),(19,27)], fill=0)
    palette = ['#946019','#c98a23','#f0bc42','#ffe8a0','#fff3c4',
               '#e8b13d','#b97a1b','#d89b2a','#f6cb60','#a56b18']
    bands = [0,4,9,14,19,23,27,32,38,43,48]
    for y in range(64):
        for x in range(48):
            if mask.getpixel((x,y)):
                index = next(i for i in range(10) if bands[i] <= x < bands[i+1])
                # Small stepped highlights and shadow facets give the gold depth.
                if y > 56 and x < 27:
                    index = min(index + 1, 4)
                sprite.putpixel((x,y), (*tuple(bytes.fromhex(palette[index][1:])),255))
    return sprite


def hero():
    w, h = 1200, 460
    # Draw all decorative geometry at quarter size, then scale without smoothing.
    art = Image.new('RGB', (w//4,h//4), BG)
    d = ImageDraw.Draw(art)
    cx, cy = 230, 51
    for x in range(164,293,8):
        d.line((x,8,x,95),fill='#201c14')
    for y in range(11,96,8):
        d.line((164,y,292,y),fill='#201c14')
    for radius, color in [(43,'#342b19'),(34,'#46371c')]:
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=color)
    # Pixel corner brackets frame the emblem without filling its open centre.
    for x, y, sx, sy in [(180,8,1,1),(280,8,-1,1),(180,94,1,-1),(280,94,-1,-1)]:
        d.line([(x+5*sx,y),(x,y),(x,y+5*sy)],fill='#725624')
    sprite = drop_sprite()
    art.paste(sprite,(cx-23,cy-29),sprite)
    for x,y in [(186,28),(270,72),(258,14),(193,78)]:
        d.point((x,y),fill='#92703a')
    base = art.resize((w,h),Image.Resampling.NEAREST)
    d = ImageDraw.Draw(base)
    pixel_title(d,(60,104),'GOLDEN',10,TEXT)
    pixel_title(d,(60,196),'BLOOD',10,GOLD)
    # Supporting typography stays readable at GitHub's narrower content width.
    overlay = Image.new('RGBA',(w*S,h*S))
    od = ImageDraw.Draw(overlay)
    rect(od,(60,38,274,68),'#272115','#5c4620',0)
    txt(od,(73,45),'FOUNDATIONS / 01',12,GOLD,mono=True)
    txt(od,(60,295),'Your UI. Our foundation.',25,TEXT)
    txt(od,(60,338),'THE APPLICATION FRAMEWORK FOR BLOOD',12,MUTED,mono=True)
    line(od,[(60,392),(1140,392)],'#493a21')
    txt(od,(60,415),'SIX TARGETS. ONE FOUNDATION.',11,MUTED,mono=True)
    txt(od,(565,411),'macOS   /   Windows   /   Linux   /   Web   /   iOS   /   Android',14,TEXT)
    overlay = overlay.resize((w,h),Image.Resampling.LANCZOS)
    base.paste(overlay,(0,0),overlay)

    def frame(i):
        im = base.copy()
        d = ImageDraw.Draw(im)
        phase = i/72*2*math.pi
        for radius,offset in [(34,0),(43,math.pi)]:
            for j in range(10, -1, -1):
                angle = phase + offset - j*.045
                x = round(cx + radius*math.cos(angle))*4
                y = round(cy + radius*math.sin(angle))*4
                color = ['#fff0b1','#eec45a','#b48832','#715421'][min(j//3,3)]
                d.rectangle((x,y,x+3,y+3),fill=color)
        return im

    frames = [frame(i) for i in range(72)]
    frames[0].save(OUT/'golden-blood-hero.png',optimize=True)
    # Shared palette and fixed text prevent flicker. Only orbital pixels move.
    palette = frames[0].quantize(colors=128)
    frames = [f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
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
    sprite = drop_sprite()
    rows = []
    # Merge adjacent pixels into horizontal runs to keep the SVG compact.
    for y in range(sprite.height):
        x = 0
        while x < sprite.width:
            color = sprite.getpixel((x,y))
            start = x
            while x < sprite.width and sprite.getpixel((x,y)) == color:
                x += 1
            if color[3]:
                fill = '#%02x%02x%02x' % color[:3]
                rows.append(f'<path fill="{fill}" d="M{start} {y}h{x-start}v1H{start}z"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 64" '
           'shape-rendering="crispEdges" role="img" aria-labelledby="title">\n'
           '<title id="title">Golden Blood pixel droplet mark</title>\n'
           + '\n'.join(rows) + '\n</svg>\n')
    (OUT/'golden-mark.svg').write_text(svg)


if __name__=='__main__':
    hero()
    architecture()
    mark()
    for p in sorted(OUT.iterdir()):
        print(f'{p.relative_to(ROOT)}: {p.stat().st_size:,} bytes')
