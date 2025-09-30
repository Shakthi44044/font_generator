"""
Generate a small synthetic paired dataset for quick demos.

Creates `templates/` (clean glyphs) and `handwritten/` (noisy, distorted glyphs) PNGs.
Characters: A-Z, 0-9

Usage:
    python generate_demo_data.py
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.dirname(__file__)
TEMPLATES_DIR = os.path.join(ROOT, 'templates')
HAND_DIR = os.path.join(ROOT, 'handwritten')
os.makedirs(TEMPLATES_DIR, exist_ok=True)
os.makedirs(HAND_DIR, exist_ok=True)

CHARS = [chr(c) for c in range(ord('A'), ord('Z')+1)] + [str(i) for i in range(10)]
SIZE = (128, 128)


def load_font(size=100):
    # try common fonts, fall back to default
    candidates = [
        'arial.ttf', 'DejaVuSans.ttf', 'LiberationSans-Regular.ttf'
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def draw_template(ch, path):
    img = Image.new('L', SIZE, 255)
    draw = ImageDraw.Draw(img)
    font = load_font(100)
    bbox = draw.textbbox((0,0), ch, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text(((SIZE[0]-w)/2, (SIZE[1]-h)/2 - 6), ch, font=font, fill=0)
    img.save(path)


def draw_handwritten(ch, path):
    # Start from a white canvas with black text, then apply distortions and noise
    img = Image.new('L', SIZE, 255)
    draw = ImageDraw.Draw(img)
    # simulate thicker pen by drawing text multiple times with slight offsets
    font = load_font(110)
    bbox = draw.textbbox((0,0), ch, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    base_x = (SIZE[0]-w)/2
    base_y = (SIZE[1]-h)/2 - 6
    for dx, dy in [(-1,0),(0,0),(1,0),(0,1)]:
        draw.text((base_x+dx, base_y+dy), ch, font=font, fill=0)

    # apply random affine transform
    angle = random.uniform(-12, 12)
    img = img.rotate(angle, resample=Image.BICUBIC, fillcolor=255)

    # shear via transform
    width, height = img.size
    m = -0.3 + random.random() * 0.6
    xshift = abs(m) * width
    new_width = width + int(round(xshift))
    img = img.transform((new_width, height), Image.AFFINE, (1, m, -xshift if m>0 else 0, 0, 1, 0), resample=Image.BICUBIC, fillcolor=255)
    img = img.resize(SIZE, Image.LANCZOS)

    # blur a little and add speckle noise
    img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.6, 1.6)))
    np_img = ImageOps.invert(img).convert('L')

    # add salt noise
    import random as _r
    px = np_img.load()
    for _ in range(300):
        x = _r.randrange(0, SIZE[0])
        y = _r.randrange(0, SIZE[1])
        px[x,y] = _r.randrange(0, 80)

    # invert back
    final = ImageOps.invert(np_img)
    final.save(path)


def main():
    print('Generating synthetic dataset...')
    # clean dirs
    for d in [TEMPLATES_DIR, HAND_DIR]:
        # leave directories but remove files
        for f in os.listdir(d):
            fp = os.path.join(d, f)
            try:
                os.remove(fp)
            except Exception:
                pass

    for ch in CHARS:
        tpath = os.path.join(TEMPLATES_DIR, f'{ch}.png')
        hpath = os.path.join(HAND_DIR, f'{ch}.png')
        draw_template(ch, tpath)
        draw_handwritten(ch, hpath)

    print('Generated', len(CHARS), 'pairs in', TEMPLATES_DIR, 'and', HAND_DIR)


if __name__ == '__main__':
    main()
