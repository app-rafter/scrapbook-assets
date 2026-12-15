"""Draws the first sample washi, paper, frame and doodle with Pillow.

Run: python3 tools/draw_samples.py      (from the repo root, needs Pillow)
Only used once, so every category has one item to test with.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = (46, 36, 32, 255)
SS = 2  # draw at 2x, then shrink for smooth edges


def save(img, rel, size):
    img = img.resize(size, Image.LANCZOS)
    path = os.path.join(ROOT, rel)
    if rel.endswith(".jpg"):
        img.convert("RGB").save(path, quality=88, optimize=True, progressive=True)
    else:
        img.save(path, optimize=True)
    print(rel, size)


def washi_coffee_gingham():
    w, h = 1200 * SS, 160 * SS
    img = Image.new("RGBA", (w, h), (236, 220, 196, 235))
    band = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    step = 32 * SS
    for x in range(0, w, step * 2):
        d.rectangle([x, 0, x + step - 1, h], fill=(160, 112, 76, 70))
    for y in range(0, h, step * 2):
        d.rectangle([0, y, w, y + step - 1], fill=(160, 112, 76, 70))
    img = Image.alpha_composite(img, band)
    save(img, "washi/coffee-gingham.png", (1200, 160))


def paper_cafe_linen():
    w, h = 1200 * SS, 1698 * SS
    rnd = random.Random(7)
    img = Image.new("RGBA", (w, h), (250, 243, 230, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 6 * SS):
        a = rnd.randint(6, 16)
        d.line([(0, y), (w, y)], fill=(176, 150, 118, a), width=SS)
    for x in range(0, w, 6 * SS):
        a = rnd.randint(4, 12)
        d.line([(x, 0), (x, h)], fill=(176, 150, 118, a), width=SS)
    ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    r = ImageDraw.Draw(ring)
    cx, cy, rad = int(w * 0.80), int(h * 0.86), int(w * 0.13)
    r.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(160, 112, 76, 60), width=10 * SS)
    r.ellipse([cx - rad + 14 * SS, cy - rad + 10 * SS, cx + rad - 6 * SS, cy + rad - 12 * SS], outline=(160, 112, 76, 30), width=4 * SS)
    ring = ring.filter(ImageFilter.GaussianBlur(2 * SS))
    img = Image.alpha_composite(img, ring)
    save(img, "papers/cafe-linen.jpg", (1200, 1698))


def frame_scallop_cream():
    w, h = 600 * SS, 720 * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = 24 * SS
    body = [m, m, w - m, h - m]
    # scalloped edge: circles along the border
    r = 22 * SS
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    def scallops(draw, fill, dy=0):
        draw.rectangle([body[0], body[1] + dy, body[2], body[3] + dy], fill=fill)
        x = body[0]
        while x <= body[2]:
            draw.ellipse([x - r, body[1] - r + dy, x + r, body[1] + r + dy], fill=fill)
            draw.ellipse([x - r, body[3] - r + dy, x + r, body[3] + r + dy], fill=fill)
            x += r * 2
        y = body[1]
        while y <= body[3]:
            draw.ellipse([body[0] - r, y - r + dy, body[0] + r, y + r + dy], fill=fill)
            draw.ellipse([body[2] - r, y - r + dy, body[2] + r, y + r + dy], fill=fill)
            y += r * 2
    scallops(sd, (46, 36, 32, 50), dy=6 * SS)
    shadow = shadow.filter(ImageFilter.GaussianBlur(5 * SS))
    img = Image.alpha_composite(img, shadow)
    d = ImageDraw.Draw(img)
    scallops(d, (255, 249, 238, 255))
    # window for the photo (transparent): left, top, right, bottom as fractions
    win = (0.12, 0.10, 0.88, 0.76)
    box = [int(win[0] * w), int(win[1] * h), int(win[2] * w), int(win[3] * h)]
    d.rectangle([box[0] - 4 * SS, box[1] - 4 * SS, box[2] + 4 * SS, box[3] + 4 * SS], fill=(214, 186, 150, 255))
    d.rectangle(box, fill=(0, 0, 0, 0))
    # a little heart on the lip
    hx, hy, s = w // 2, int(h * 0.86), 18 * SS
    d.ellipse([hx - s, hy - s, hx, hy], fill=(184, 50, 46, 255))
    d.ellipse([hx, hy - s, hx + s, hy], fill=(184, 50, 46, 255))
    d.polygon([(hx - s, hy - s // 2), (hx + s, hy - s // 2), (hx, hy + s)], fill=(184, 50, 46, 255))
    save(img, "frames/scallop-cream.png", (600, 720))
    return win


def doodle_coffee_beans():
    w = h = 512 * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    beans = [(140, 160, -25, 0.8), (370, 150, 20, 0.75), (255, 375, 5, 0.85)]
    for bx, by, ang, sc in beans:
        bw, bh = 90 * sc * SS, 130 * sc * SS
        cx, cy = bx * SS, by * SS
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            x, y = bw * math.cos(t), bh * math.sin(t)
            a = math.radians(ang)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        d.line(pts + [pts[0]], fill=INK, width=12 * SS, joint="curve")
        crease = []
        for i in range(21):
            t = -0.8 + i * 0.08
            x, y = 16 * SS * math.sin(t * math.pi), t * bh * 0.95
            a = math.radians(ang)
            crease.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        d.line(crease, fill=INK, width=10 * SS, joint="curve")
    save(img, "doodles/coffee-beans.png", (512, 512))


if __name__ == "__main__":
    washi_coffee_gingham()
    paper_cafe_linen()
    print("frame window:", frame_scallop_cream())
    doodle_coffee_beans()
