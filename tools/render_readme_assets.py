#!/usr/bin/env python3
"""Render the two pixel-art README posters and matching droplet mark.

Run: python3 tools/render_readme_assets.py
Requires Python 3 and Pillow (tested: 12.1.1). No fonts or network needed.
"""
from pathlib import Path
import textwrap
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'assets'
OUT.mkdir(parents=True, exist_ok=True)
BG = '#14120e'
GOLD = '#f0bc42'
TEXT = '#f3efe6'
MUTED = '#a59d8c'


# Original 5 x 7 glyphs shared by both posters. No fonts or smoothing needed.
GLYPHS = {
    'G': ['01110','10001','10000','10111','10001','10001','01110'],
    'O': ['01110','10001','10001','10001','10001','10001','01110'],
    'L': ['10000','10000','10000','10000','10000','10000','11111'],
    'D': ['11110','10001','10001','10001','10001','10001','11110'],
    'E': ['11111','10000','10000','11110','10000','10000','11111'],
    'N': ['10001','11001','11001','10101','10011','10011','10001'],
    'B': ['11110','10001','10001','11110','10001','10001','11110'],
}
GLYPHS.update({
    ',': ['00000','00000','00000','00000','00110','00110','00100'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'C': ['01111', '10000', '10000', '10000', '10000', '10000', '01111'],
    'F': ['11111', '10000', '10000', '11110', '10000', '10000', '10000'],
    'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    'I': ['11111', '00100', '00100', '00100', '00100', '00100', '11111'],
    'J': ['00111', '00010', '00010', '00010', '10010', '10010', '01100'],
    'K': ['10001', '10010', '10100', '11000', '10100', '10010', '10001'],
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    'P': ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    'Q': ['01110', '10001', '10001', '10001', '10101', '10010', '01101'],
    'R': ['11110', '10001', '10001', '11110', '10100', '10010', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
    'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    'V': ['10001', '10001', '10001', '10001', '10001', '01010', '00100'],
    'W': ['10001', '10001', '10001', '10101', '10101', '10101', '01010'],
    'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
    'Z': ['11111', '00001', '00010', '00100', '01000', '10000', '11111'],
    '0': ['01110', '10001', '10011', '10101', '11001', '10001', '01110'],
    '1': ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
    '2': ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
    '/': ['00001', '00001', '00010', '00100', '01000', '10000', '10000'],
    '.': ['00000', '00000', '00000', '00000', '00000', '00110', '00110'],
    '-': ['00000', '00000', '00000', '11111', '00000', '00000', '00000'],
    ':': ['00000', '00110', '00110', '00000', '00110', '00110', '00000'],
    ' ': ['00000', '00000', '00000', '00000', '00000', '00000', '00000'],
})


def pixel_text(draw, xy, text, cell=2, color=TEXT):
    x, y = xy
    for char in text.upper():
        for row, bits in enumerate(GLYPHS[char]):
            for col, bit in enumerate(bits):
                if bit == '1':
                    left, top = x + col * cell, y + row * cell
                    draw.rectangle((left, top, left + cell - 1, top + cell - 1), fill=color)
        x += cell * 6


def drop_sprite():
    """Rounded, symmetric hollow droplet with a restrained gold pixel palette."""
    sprite = Image.new('RGBA', (64, 80))
    mask = Image.new('L', sprite.size)
    d = ImageDraw.Draw(mask)
    # Left and right contours mirror at x=31.5. Wider lower lobes restore the
    # original droplet shape; the centre stays empty, without initials.
    left = [(31,3),(28,10),(24,17),(19,24),(13,32),(7,41),
            (3,49),(2,56),(3,62),(6,68),(12,73),(20,76),(31,77)]
    d.polygon(left + [(63-x,y) for x,y in reversed(left)],fill=255)
    inner = [(31,25),(28,31),(23,38),(18,45),(14,52),
             (13,57),(15,62),(20,66),(26,68),(31,68)]
    d.polygon(inner + [(63-x,y) for x,y in reversed(inner)],fill=0)
    colors = ['#8d5d1c','#b67e22','#dba330','#f0bc42','#ffdd7c',
              '#f8cf61','#d39a2d','#b77c20','#dba63b','#edbd53','#a36e22']
    bands = [0,5,10,16,23,29,34,40,46,52,58,64]
    for y in range(80):
        for x in range(64):
            if mask.getpixel((x,y)):
                index = next(i for i in range(len(colors)) if bands[i] <= x < bands[i+1])
                rgb = tuple(bytes.fromhex(colors[index][1:]))
                # A small bevel follows the upper-left edge, never a white stripe.
                if x < 30 and (x == 0 or not mask.getpixel((x-1,y))):
                    rgb = (255,221,124)
                sprite.putpixel((x,y), (*rgb,255))
    return sprite


def hero():
    w, h = 1200, 460
    base = Image.new('RGB',(w,h),BG)
    d = ImageDraw.Draw(base)
    pixel_text(d,(60,44),'FOUNDATIONS / 01',2,GOLD)
    pixel_text(d,(60,104),'GOLDEN',10,TEXT)
    pixel_text(d,(60,196),'BLOOD',10,GOLD)
    pixel_text(d,(60,302),'YOUR UI. OUR FOUNDATION.',3,TEXT)
    pixel_text(d,(60,346),'THE APPLICATION FRAMEWORK FOR BLOOD',2,MUTED)
    d.rectangle((60,392,1139,393),fill='#493a21')
    pixel_text(d,(60,418),'SIX TARGETS. ONE FOUNDATION.',2,MUTED)
    pixel_text(d,(540,418),'MACOS / WINDOWS / LINUX / WEB / IOS / ANDROID',2,TEXT)
    sprite = drop_sprite()

    def frame(i):
        im = base.copy()
        drop = sprite.copy()
        # A slow, low-contrast sheen is confined to the drop. No rings, grid,
        # corner brackets or floating particles compete with its silhouette.
        sweep = -16 + (i / 72) * 100
        for y in range(drop.height):
            for x in range(drop.width):
                r,g,b,a = drop.getpixel((x,y))
                if a:
                    strength = max(0,1-abs(x + y*.12 - sweep)/5) * .16
                    drop.putpixel((x,y),(round(r+(255-r)*strength),
                                         round(g+(231-g)*strength),
                                         round(b+(164-b)*strength),a))
        drop = drop.resize((256,320),Image.Resampling.NEAREST)
        im.paste(drop,(796,48),drop)
        return im

    frames = [frame(i) for i in range(72)]
    frames[0].save(OUT/'golden-blood-hero.png',optimize=True)
    # Build the palette from representative frames to retain the gentle sheen.
    sample = Image.new('RGB',(w,h*3))
    for n,i in enumerate((0,24,48)):
        sample.paste(frames[i],(0,n*h))
    palette = sample.quantize(colors=128)
    frames = [f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT/'golden-blood-hero.gif',save_all=True,append_images=frames[1:],
                   duration=80,loop=0,optimize=True,disposal=1)


def architecture():
    im = Image.new('RGB',(1200,720),BG)
    d = ImageDraw.Draw(im)
    pixel_text(d,(48,36),'BUILT AROUND YOUR APP',2,GOLD)
    pixel_text(d,(48,76),'ONE FOUNDATION. YOUR CHOICE OF UI.',3,TEXT)
    pixel_text(d,(930,36),'PROPOSED DESIGN',2,MUTED)

    def panel(x,y,w,h,gold=False):
        # Stepped corners and exact integer strokes match the pixel typography.
        edge = '#826527' if gold else '#4b4436'
        fill = '#282115' if gold else '#1e1b16'
        d.polygon([(x+6,y),(x+w-6,y),(x+w-6,y+6),(x+w,y+6),
                   (x+w,y+h-6),(x+w-6,y+h-6),(x+w-6,y+h),
                   (x+6,y+h),(x+6,y+h-6),(x,y+h-6),(x,y+6),(x+6,y+6)],fill=edge)
        d.rectangle((x+4,y+8,x+w-4,y+h-8),fill=fill)
        d.rectangle((x+8,y+4,x+w-8,y+h-4),fill=fill)

    def box(x,y,w,h,title,subtitle,gold=False):
        panel(x,y,w,h,gold)
        pixel_text(d,(x+24,y+20),title,3,GOLD if gold else TEXT)
        for i,row in enumerate(textwrap.wrap(subtitle.upper(),width=(w-48)//12)):
            pixel_text(d,(x+24,y+58+i*22),row,2,MUTED)

    def down(x,y0,y1):
        d.rectangle((x-1,y0,x+1,y1-6),fill='#7a7362')
        for i in range(3):
            d.rectangle((x-7+i*2,y1-10+i*2,x+7-i*2,y1-9+i*2),fill='#7a7362')
        d.rectangle((x-1,y1-4,x+1,y1-2),fill='#7a7362')

    box(48,140,464,116,'SHARED APP LOGIC','State, business rules and window-free tests')
    box(688,140,464,116,'APP PRESENTATION','Your interface and host-specific interactions')
    down(280,256,300);down(920,256,300)
    box(48,300,464,124,'GOLDEN CORE','Lifecycle, configuration and scoped permissions',True)
    box(688,300,464,124,'CHOSEN UI HOST','Widgets, layout, rendering and input')
    d.rectangle((512,358,688,360),fill='#b18b3d')
    panel(532,328,136,68,True)
    pixel_text(d,(550,342),'ADAPTER',2,GOLD)
    pixel_text(d,(550,368),'CONTRACT',2,MUTED)
    down(280,424,468)
    box(48,468,464,112,'SELECTED PROVIDERS','Typed services and native bridges')
    pixel_text(d,(710,480),'UI-INDEPENDENT CORE',2,GOLD)
    pixel_text(d,(710,512),'ONE HOST OWNS ITS EVENT LOOP.',2,MUTED)
    d.line([(1132,424),(1170,424),(1170,594),(920,594)],fill='#7a7362',width=2)
    down(280,580,624);down(920,594,624)
    panel(48,624,1104,60)
    pixel_text(d,(72,648),'OS / BROWSER',2,GOLD)
    pixel_text(d,(360,648),'MACOS / WINDOWS / LINUX / WEB / IOS / ANDROID',2,TEXT)
    im.save(OUT/'architecture.png',optimize=True)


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
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 80" '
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
