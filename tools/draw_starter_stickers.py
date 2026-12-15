"""Draws the starter stickers as SVG and renders them to 512px transparent PNGs.

Run: python3 tools/draw_starter_stickers.py .   (needs cairosvg)
Writes source/stickers/<id>.svg and stickers/<id>.png. Only used once, for the first stickers.
"""
import os, sys, math, cairosvg

INK = "#2E2420"
def sticker(sil, art):
    # sil: silhouette shapes (no fill/stroke attrs); art: full-colour drawing
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<g transform="translate(6,8)" fill="#2E2420" stroke="#2E2420" stroke-width="34" stroke-linejoin="round" stroke-linecap="round" opacity="0.16">{sil}</g>
<g fill="#FFFFFF" stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round" stroke-linecap="round">{sil}</g>
<g stroke-linejoin="round" stroke-linecap="round">{art}</g>
</svg>'''

def flower(cx, cy, r, n, petal, centre, rot=0, ink=True):
    s = ""
    for i in range(n):
        a = rot + 360 * i / n
        s += f'<ellipse cx="{cx}" cy="{cy - r*0.55}" rx="{r*0.28}" ry="{r*0.5}" fill="{petal}" stroke="{INK}" stroke-width="{6 if ink else 0}" transform="rotate({a} {cx} {cy})"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r*0.26}" fill="{centre}" stroke="{INK}" stroke-width="6"/>'
    return s

CAFE = {
 "latte": ("Latte",
   '<path d="M120 200 h232 l-22 210 q-4 34 -40 34 h-108 q-36 0 -40 -34 z"/><path d="M352 240 q70 0 70 60 q0 60 -78 60"/><path d="M200 80 q-30 40 0 80 M260 70 q-30 45 0 90 M320 80 q-30 40 0 80"/>',
   f'<path d="M200 80 q-30 40 0 80 M260 70 q-30 45 0 90 M320 80 q-30 40 0 80" fill="none" stroke="#B8A898" stroke-width="10"/>'
   f'<path d="M352 240 q70 0 70 60 q0 60 -78 60" fill="none" stroke="{INK}" stroke-width="26"/><path d="M352 240 q70 0 70 60 q0 60 -78 60" fill="none" stroke="#F6D9D3" stroke-width="12"/>'
   f'<path d="M120 200 h232 l-22 210 q-4 34 -40 34 h-108 q-36 0 -40 -34 z" fill="#F6D9D3" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M132 300 h208" stroke="#B8322E" stroke-width="14"/>'
   f'<ellipse cx="236" cy="200" rx="116" ry="26" fill="#A0704C" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M236 186 q-14 -10 -26 2 q-10 12 26 22 q36 -10 26 -22 q-12 -12 -26 -2z" fill="#F6EEE3"/>'),
 "croissant": ("Croissant",
   '<path d="M70 330 q30 -170 186 -190 q156 20 186 190 q-40 40 -80 10 q-50 -60 -106 -64 q-56 4 -106 64 q-40 30 -80 -10z"/>',
   f'<path d="M70 330 q30 -170 186 -190 q156 20 186 190 q-40 40 -80 10 q-50 -60 -106 -64 q-56 4 -106 64 q-40 30 -80 -10z" fill="#E2A65A" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M176 160 q30 60 24 126 M256 140 q10 70 0 146 M336 160 q-30 60 -24 126" fill="none" stroke="{INK}" stroke-width="6"/>'
   f'<path d="M140 200 q40 20 60 70 M372 200 q-40 20 -60 70" fill="none" stroke="#F3E3B5" stroke-width="8" opacity="0.8"/>'),
 "cake-slice": ("Strawberry cake",
   '<path d="M90 380 l40 -170 l290 60 v110 z"/><circle cx="300" cy="190" r="48"/>',
   f'<path d="M90 380 l40 -170 l290 60 v110 z" fill="#FFFDF9" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M90 380 l290 0 v-110 l-290 0z" fill="#F6D9D3" opacity="0"/>'
   f'<path d="M112 290 l308 40" stroke="#F2A0A6" stroke-width="22"/>'
   f'<path d="M130 210 l290 60 l-30 0 l-260 -54z" fill="#F6D9D3" stroke="{INK}" stroke-width="6"/>'
   f'<path d="M300 150 q-40 10 -40 50 q0 40 40 44 q40 -4 40 -44 q0 -40 -40 -50z" fill="#C8392F" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M286 150 l14 -20 l14 20" fill="#7FA04E" stroke="{INK}" stroke-width="5"/>'
   f'<circle cx="288" cy="186" r="3" fill="#F3E3B5"/><circle cx="312" cy="200" r="3" fill="#F3E3B5"/><circle cx="296" cy="220" r="3" fill="#F3E3B5"/>'),
 "macarons": ("Macarons",
   '<rect x="80" y="170" width="200" height="130" rx="65"/><rect x="230" y="230" width="200" height="130" rx="65"/>',
   ''.join(f'<rect x="{x}" y="{y}" width="200" height="56" rx="28" fill="{c}" stroke="{INK}" stroke-width="7"/>'
           f'<rect x="{x+10}" y="{y+52}" width="180" height="26" fill="#FFFDF9" stroke="{INK}" stroke-width="6"/>'
           f'<rect x="{x}" y="{y+74}" width="200" height="56" rx="28" fill="{c}" stroke="{INK}" stroke-width="7"/>'
           for x, y, c in [(80, 170, "#9EB7C9"), (230, 230, "#F2A0A6")])),
 "teapot": ("Teapot",
   '<ellipse cx="250" cy="300" rx="130" ry="110"/><path d="M380 270 q80 -40 90 -100"/><path d="M130 250 q-80 0 -70 80 q10 50 80 40"/><circle cx="250" cy="170" r="30"/>',
   f'<path d="M380 280 q70 -40 86 -110" fill="none" stroke="{INK}" stroke-width="34"/><path d="M380 280 q70 -40 86 -110" fill="none" stroke="#7FA04E" stroke-width="20"/>'
   f'<path d="M130 250 q-80 0 -70 80 q10 50 80 40" fill="none" stroke="{INK}" stroke-width="26"/><path d="M130 250 q-80 0 -70 80 q10 50 80 40" fill="none" stroke="#7FA04E" stroke-width="12"/>'
   f'<ellipse cx="250" cy="300" rx="130" ry="110" fill="#7FA04E" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M130 290 q120 40 240 0" fill="none" stroke="#FFFDF9" stroke-width="12"/>'
   + flower(250, 340, 50, 5, "#FFFDF9", "#F2C14E") +
   f'<ellipse cx="250" cy="200" rx="80" ry="18" fill="#6E8C42" stroke="{INK}" stroke-width="6"/><circle cx="250" cy="172" r="20" fill="#F2C14E" stroke="{INK}" stroke-width="6"/>'),
 "open-sign": ("Open sign",
   '<path d="M256 60 L120 200 M256 60 L392 200"/><rect x="80" y="190" width="352" height="170" rx="24"/>',
   f'<path d="M256 60 L120 200 M256 60 L392 200" stroke="{INK}" stroke-width="6" fill="none"/><circle cx="256" cy="62" r="12" fill="#F2C14E" stroke="{INK}" stroke-width="6"/>'
   f'<rect x="80" y="190" width="352" height="170" rx="24" fill="#B8322E" stroke="{INK}" stroke-width="7"/>'
   f'<rect x="100" y="210" width="312" height="130" rx="14" fill="none" stroke="#FFFDF9" stroke-width="5" stroke-dasharray="14 10"/>'
   f'<text x="256" y="300" text-anchor="middle" font-family="DejaVu Serif, serif" font-weight="bold" font-size="78" fill="#FFFDF9">OPEN</text>'),
}

FLORA = {
 "daisy": ("Daisy",
   '<circle cx="256" cy="215" r="150"/><path d="M256 330 q-10 80 10 150"/><path d="M262 420 q60 -40 100 -20 q-40 50 -100 20z"/>',
   f'<path d="M256 330 q-10 80 10 150" stroke="{INK}" stroke-width="22" fill="none"/><path d="M256 330 q-10 80 10 150" stroke="#7FA04E" stroke-width="10" fill="none"/>'
   f'<path d="M262 420 q60 -40 100 -20 q-40 50 -100 20z" fill="#7FA04E" stroke="{INK}" stroke-width="6"/>'
   + flower(256, 215, 168, 12, "#FFFDF9", "#F2C14E")),
 "tulip": ("Tulip",
   '<path d="M170 110 q-30 130 86 200 q116 -70 86 -200 q-40 40 -86 0 q-46 40 -86 0z"/><path d="M256 300 v170"/><path d="M256 450 q-90 -40 -110 -150 q90 30 110 150z"/>',
   f'<path d="M256 300 v170" stroke="{INK}" stroke-width="22"/><path d="M256 300 v170" stroke="#7FA04E" stroke-width="10"/>'
   f'<path d="M256 450 q-90 -40 -110 -150 q90 30 110 150z" fill="#7FA04E" stroke="{INK}" stroke-width="6"/>'
   f'<path d="M170 110 q-30 130 86 200 q116 -70 86 -200 q-40 40 -86 0 q-46 40 -86 0z" fill="#F2A0A6" stroke="{INK}" stroke-width="7"/>'
   f'<path d="M256 110 q-30 100 0 196" fill="none" stroke="{INK}" stroke-width="5"/>'),
 "rose": ("Rose",
   '<circle cx="256" cy="230" r="140"/><path d="M180 350 q-80 20 -100 100 q90 10 130 -60z"/><path d="M332 350 q80 20 100 100 q-90 10 -130 -60z"/>',
   f'<path d="M180 350 q-80 20 -100 100 q90 10 130 -60z M332 350 q80 20 100 100 q-90 10 -130 -60z" fill="#7FA04E" stroke="{INK}" stroke-width="6"/>'
   f'<circle cx="256" cy="230" r="140" fill="#C8392F" stroke="{INK}" stroke-width="7"/>'
   + ''.join(f'<path d="M{256-r} 230 a{r} {r} 0 0 1 {2*r} 0" fill="none" stroke="#7E1F1A" stroke-width="7" transform="rotate({a} 256 230)"/>' for r, a in [(110, 20), (84, 150), (60, 260), (38, 40), (18, 190)])),
 "fern": ("Fern sprig", None, None),
 "lavender": ("Lavender",
   ''.join(f'<path d="M{x} 470 L{x+d} 120"/>' for x, d in [(210, -40), (256, 0), (302, 40)]) + '<rect x="200" y="360" width="110" height="50" rx="10"/>',
   ''.join(f'<path d="M{x} 470 L{x+d} 120" stroke="#6E8C42" stroke-width="8"/>' + ''.join(
       f'<ellipse cx="{x+d*(1-t)+ (12 if k%2 else -12)}" cy="{120+350*(1-t)}" rx="13" ry="20" fill="{"#9C83C9" if k%2 else "#B8A2DE"}" stroke="{INK}" stroke-width="4"/>'
       for k, t in enumerate([1-j*0.055 for j in range(10)])) for x, d in [(210, -40), (256, 0), (302, 40)])
   + f'<rect x="200" y="360" width="110" height="50" rx="10" fill="#F3E3B5" stroke="{INK}" stroke-width="6"/><path d="M200 385 h110" stroke="#B8322E" stroke-width="8"/>'),
 "sunflower": ("Sunflower",
   '<circle cx="256" cy="250" r="200"/>',
   flower(256, 250, 205, 16, "#F2C14E", "#6B4A2E", rot=11) + flower(256, 250, 170, 16, "#E8A93A", "#6B4A2E")
   + ''.join(f'<circle cx="{256+r*math.cos(a)}" cy="{250+r*math.sin(a)}" r="4" fill="#F3E3B5"/>' for r in (18, 36, 50) for a in [i*0.9 for i in range(7)])),
}

def _fern():
    # stem: quadratic from (150,470) ctrl (190,270) to (350,50)
    def pt(t):
        x = (1-t)**2*150 + 2*(1-t)*t*190 + t*t*350
        y = (1-t)**2*470 + 2*(1-t)*t*270 + t*t*50
        dx = 2*(1-t)*(40) + 2*t*(160); dy = 2*(1-t)*(-200) + 2*t*(-220)
        return x, y, math.degrees(math.atan2(dy, dx))
    leaves = []
    for i in range(9):
        t = 0.12 + i*0.095
        x, y, ang = pt(t)
        size = 50 - i*3.5
        for side in (-1, 1):
            a = ang + side*55
            cx = x + math.cos(math.radians(a))*size*0.9; cy = y + math.sin(math.radians(a))*size*0.9
            leaves.append((cx, cy, size, a, i))
    stem = '<path d="M150 470 Q190 270 350 50"/>'
    sil = stem + ''.join(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{sz:.1f}" ry="{sz*0.36:.1f}" transform="rotate({a:.1f} {cx:.1f} {cy:.1f})"/>' for cx, cy, sz, a, i in leaves)
    art = (f'<path d="M150 470 Q190 270 350 50" fill="none" stroke="{INK}" stroke-width="16"/><path d="M150 470 Q190 270 350 50" fill="none" stroke="#6E8C42" stroke-width="6"/>'
        + ''.join(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{sz:.1f}" ry="{sz*0.36:.1f}" fill="{"#7FA04E" if i%2 else "#A9C27A"}" stroke="{INK}" stroke-width="5" transform="rotate({a:.1f} {cx:.1f} {cy:.1f})"/>' for cx, cy, sz, a, i in leaves))
    return sil, art
FLORA["fern"] = ("Fern sprig",) + _fern()

PACKS = {"cafe-days": CAFE, "pressed-florals": FLORA}

if __name__ == "__main__":
    out = sys.argv[1]
    src = os.path.join(out, "source", "stickers")
    png = os.path.join(out, "stickers")
    os.makedirs(src, exist_ok=True)
    os.makedirs(png, exist_ok=True)
    for pack, items in PACKS.items():
        for aid, (name, sil, art) in items.items():
            svg = sticker(sil, art)
            open(os.path.join(src, aid + ".svg"), "w").write(svg)
            cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(png, aid + ".png"), output_width=512, output_height=512)
        print(pack, len(items))
