"""Draw the trophies, the header and the celebration strip in assets. Needs Pillow; the output is deterministic."""
from pathlib import Path
import math
import random
import re

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / 'assets'
# Every image has twice its size in the window. Shapes are drawn larger still and scaled down.
SCALE, OVER = 2, 3
RING_STEPS, FRAMES = 10, 8

# Icons from Lucide (https://lucide.dev, ISC License), 24 x 24 units.
ICONS = {
    'players': ['M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2', 'M5 7a4 4 0 1 0 8 0a4 4 0 1 0-8 0',
                'M22 21v-2a4 4 0 0 0-3-3.87', 'M16 3.13a4 4 0 0 1 0 7.75'],
    'cash': ['M2 8a6 6 0 1 0 12 0a6 6 0 1 0-12 0', 'M18.09 10.37A6 6 0 1 1 10.34 18', 'M7 6h1v4', 'm16.71 13.88.7.71-2.82 2.82'],
    'income': ['M16 7h6v6', 'm22 7-8.5 8.5-5-5L2 17'],
}
CUP = 'M18 2H6v7a6 6 0 0 0 12 0V2Z'
CUP_LINES = ['M6 9H4.5a2.5 2.5 0 0 1 0-5H6', 'M18 9h1.5a2.5 2.5 0 0 0 0-5H18']
# Rim light, rim dark, face light and face dark of the six trophies in a row.
METALS = [
    ((236, 170, 116), (120, 66, 34), (196, 122, 72), (134, 76, 42)),
    ((240, 246, 252), (110, 124, 140), (186, 200, 214), (126, 142, 160)),
    ((255, 236, 150), (168, 104, 16), (250, 190, 58), (204, 134, 24)),
    ((176, 255, 206), (16, 104, 70), (60, 200, 138), (22, 138, 92)),
    ((178, 232, 255), (22, 84, 160), (72, 168, 244), (30, 108, 200)),
    ((255, 206, 246), (118, 30, 132), (222, 104, 214), (152, 48, 168)),
]


def arc(x1, y1, rx, ry, large, sweep, x2, y2):
    """Points of an SVG arc without axis rotation."""
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    size = (dx / rx) ** 2 + (dy / ry) ** 2
    if size > 1:
        rx, ry = rx * math.sqrt(size), ry * math.sqrt(size)
    root = max(0, (rx * ry) ** 2 / ((rx * dy) ** 2 + (ry * dx) ** 2) - 1) ** 0.5 * (-1 if large == sweep else 1)
    cx, cy = root * rx * dy / ry, -root * ry * dx / rx
    start = math.atan2((dy - cy) / ry, (dx - cx) / rx)
    delta = math.atan2((-dy - cy) / ry, (-dx - cx) / rx) - start
    delta += math.tau if sweep and delta < 0 else -math.tau if not sweep and delta > 0 else 0
    cx, cy = cx + (x1 + x2) / 2, cy + (y1 + y2) / 2
    return [(cx + rx * math.cos(start + delta * i / 24), cy + ry * math.sin(start + delta * i / 24)) for i in range(1, 25)]


def points(path):
    """The one line of a path with the commands M, L, H, V, A and Z."""
    line, x, y = [], 0, 0
    for command, text in re.findall(r'([MLHVAZ])([^MLHVAZ]*)', path, re.I):
        numbers = [float(n) for n in re.findall(r'-?(?:\d+\.\d+|\.\d+|\d+)', text)]
        relative, kind = command.islower(), command.upper()
        if kind == 'Z':
            line.append(line[0])
        for i in range(0, len(numbers), {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'A': 7, 'Z': 1}[kind]):
            part = numbers[i:]
            if kind == 'H':
                nx, ny = part[0] + (x if relative else 0), y
            elif kind == 'V':
                nx, ny = x, part[0] + (y if relative else 0)
            else:
                end = part[5:7] if kind == 'A' else part[:2]
                nx, ny = end[0] + (x if relative else 0), end[1] + (y if relative else 0)
            line += arc(x, y, part[0], part[1], part[3], part[4], nx, ny) if kind == 'A' else [(nx, ny)]
            x, y = nx, ny
    return line


def stroke(mask, paths, box, width):
    draw, (left, top, size) = ImageDraw.Draw(mask), box
    for path in paths:
        line = [(left + x * size / 24, top + y * size / 24) for x, y in points(path)]
        draw.line(line, fill=255, width=round(width), joint='curve')
        for x, y in line:
            draw.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=255)


def gradient(size, light, dark):
    """Light at the top left, dark at the bottom right."""
    ramp = Image.new('L', (64, 64))
    ramp.putdata([round(255 * min(1, (x * 0.35 + y * 0.65) / 63)) for y in range(64) for x in range(64)])
    ramp = ramp.resize(size, Image.BICUBIC)
    return Image.composite(Image.new('RGB', size, dark), Image.new('RGB', size, light), ramp)


def disc(size, radius):
    mask = Image.new('L', (size, size))
    ImageDraw.Draw(mask).ellipse((size / 2 - radius, size / 2 - radius, size / 2 + radius, size / 2 + radius), fill=255)
    return mask


def put(image, color, mask, alpha=1):
    layer = color.convert('RGBA') if isinstance(color, Image.Image) else Image.new('RGBA', image.size, (*color, 255))
    layer.putalpha(mask.point(lambda v: round(v * alpha)))
    image.alpha_composite(layer)


def save(image, name, size):
    image.resize((size[0] * SCALE, size[1] * SCALE), Image.LANCZOS).save(OUT / name, optimize=True)


def trophies():
    shown, size = (60, 60), 60 * SCALE * OVER
    unit = size / 60
    icon_box = (size / 2 - 13 * unit, size / 2 - 13 * unit, 26 * unit)
    ring = ImageChops.subtract(disc(size, 26 * unit), disc(size, 22 * unit))
    for name, paths in ICONS.items():
        icon = Image.new('L', (size, size))
        stroke(icon, paths, icon_box, 2.6 * unit)
        for tier, (rim_light, rim_dark, face_light, face_dark) in enumerate(METALS, 1):
            image = Image.new('RGBA', (size, size))
            put(image, (0, 8, 20), disc(size, 27 * unit).filter(ImageFilter.GaussianBlur(1.6 * unit)), 0.75)
            put(image, gradient((size, size), rim_light, rim_dark), disc(size, 26 * unit))
            put(image, gradient((size, size), rim_dark, rim_light), disc(size, 22.5 * unit))
            put(image, gradient((size, size), face_light, face_dark), disc(size, 21 * unit))
            put(image, rim_dark, ImageChops.offset(icon, 0, round(1.4 * unit)), 0.8)
            put(image, (255, 255, 255), icon)
            # A soft light on the upper part of the face.
            light = ImageChops.subtract(disc(size, 20 * unit), ImageChops.offset(disc(size, 25 * unit), 0, round(16 * unit)))
            put(image, (255, 255, 255), light, 0.24)
            save(image, f'{name}_{tier}.png', shown)
        for state, face, line, mark in (('next', 0.9, 0.35, 0.95), ('later', 0.5, 0.18, 0.28)):
            image = Image.new('RGBA', (size, size))
            put(image, (4, 22, 42), disc(size, 26 * unit), face)
            put(image, (130, 186, 234), ring if state == 'next' else ImageChops.subtract(disc(size, 26 * unit), disc(size, 24.6 * unit)), line)
            put(image, (226, 242, 255), icon, mark)
            save(image, f'{name}_{state}.png', shown)
    for step in range(1, RING_STEPS + 1):
        part = Image.new('L', (size, size))
        ImageDraw.Draw(part).pieslice((0, 0, size, size), -90, -90 + 360 * step / RING_STEPS, fill=255)
        image = Image.new('RGBA', (size, size))
        put(image, gradient((size, size), (255, 224, 122), (246, 160, 40)), ImageChops.multiply(ring, part))
        save(image, f'ring{step:02d}.png', shown)
    image = Image.new('RGBA', (size, size))
    put(image, (255, 246, 206), disc(size, 26 * unit).filter(ImageFilter.GaussianBlur(1.6 * unit)), 0.7)
    save(image, 'shine.png', shown)


def header():
    shown = (608, 104)
    width, height = (n * SCALE * OVER for n in shown)
    unit = SCALE * OVER
    image = Image.new('RGBA', (width, height))
    frame = Image.new('L', (width, height))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, width - 1, height - 1), 6 * unit, fill=255)
    put(image, gradient((width, height), (12, 58, 104), (4, 24, 50)), frame, 0.95)
    cx, cy = 62 * unit, 52 * unit
    around = lambda r: (cx - r * unit, cy - r * unit, cx + r * unit, cy + r * unit)
    rays = Image.new('L', (width, height))
    for ray in range(14):
        angle = math.tau * ray / 14 + 0.1
        ImageDraw.Draw(rays).polygon([(cx, cy)] + [(cx + math.cos(angle + side) * 190 * unit, cy + math.sin(angle + side) * 190 * unit)
                                                   for side in (-0.1, 0.1)], fill=255)
    fade = Image.new('L', (width, height))
    ImageDraw.Draw(fade).ellipse(around(90), fill=255)
    fade = fade.filter(ImageFilter.GaussianBlur(34 * unit))
    put(image, (255, 200, 90), ImageChops.multiply(ImageChops.multiply(rays, fade), frame), 0.28)
    glow = Image.new('L', (width, height))
    ImageDraw.Draw(glow).ellipse(around(34), fill=255)
    put(image, (255, 190, 80), ImageChops.multiply(glow.filter(ImageFilter.GaussianBlur(14 * unit)), frame), 0.45)
    box = (cx - 36 * unit, cy - 35 * unit, 72 * unit)
    at = lambda x, y: (box[0] + x * box[2] / 24, box[1] + y * box[2] / 24)
    cup = Image.new('L', (width, height))
    stroke(cup, CUP_LINES, box, 5.4 * unit)
    draw = ImageDraw.Draw(cup)
    draw.polygon([at(x, y) for x, y in points(CUP)], fill=255)
    draw.polygon([at(*p) for p in ((10.6, 14.4), (13.4, 14.4), (13.9, 18.6), (10.1, 18.6))], fill=255)
    draw.rounded_rectangle((*at(7, 18.4), *at(17, 21.6)), 1.6 * unit, fill=255)
    put(image, (0, 6, 16), ImageChops.offset(cup, round(1.5 * unit), round(2.5 * unit)).filter(ImageFilter.GaussianBlur(2 * unit)), 0.7)
    left, top, right, bottom = cup.getbbox()
    gold = Image.new('RGB', (width, height))
    gold.paste(gradient((right - left, bottom - top), (255, 240, 160), (214, 132, 22)), (left, top))
    put(image, gold, cup)
    light = Image.new('L', (width, height))
    ImageDraw.Draw(light).polygon([at(*p) for p in ((7.3, 3.2), (9.3, 3.2), (9.5, 11.4), (8.1, 10))], fill=255)
    put(image, (255, 255, 255), light.filter(ImageFilter.GaussianBlur(0.8 * unit)), 0.6)
    save(image, 'header.png', shown)


def burst():
    shown = (608, 300)
    width, height = shown[0] * OVER, shown[1] * OVER
    dice = random.Random(486860)
    colors = [(255, 214, 96), (255, 244, 200), (110, 205, 255), (255, 150, 90), (150, 235, 150), (236, 130, 226)]
    sparks = [(dice.uniform(0, math.tau), dice.uniform(60, 330), dice.uniform(7, 13), dice.choice(colors)) for _ in range(90)]
    for frame in range(FRAMES):
        part = (frame + 1) / FRAMES
        ease, fade = 1 - (1 - part) ** 3, 1 - part ** 2
        image = Image.new('RGBA', (width, height))
        draw = ImageDraw.Draw(image)
        for angle, reach, size, color in sparks:
            x = (62 + abs(math.cos(angle)) * reach * ease * 1.5) * OVER
            y = (52 + math.sin(angle) * reach * ease * 0.5 + 110 * part * part) * OVER
            radius, alpha = size * (1 - part * 0.5) * OVER / 2, int(255 * fade)
            draw.polygon(((x, y - radius * 1.6), (x + radius, y), (x, y + radius * 1.6), (x - radius, y)), fill=color + (alpha,))
        image.resize(shown, Image.LANCZOS).save(OUT / f'burst{frame:02d}.png', optimize=True)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    trophies()
    header()
    burst()
    files = list(OUT.glob('*.png'))
    print(f'{len(files)} images, {sum(f.stat().st_size for f in files)} bytes')
