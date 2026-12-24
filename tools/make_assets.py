"""Draw the progress bars and the celebration strip in assets. Needs Pillow; the output is deterministic."""
from pathlib import Path
import math
import random

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / 'assets'
STEPS, FRAMES = 10, 12


def bars():
    width, height, scale = 536, 18, 3
    for step in range(STEPS + 1):
        image = Image.new('RGBA', (width * scale, height * scale), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        gap, cell = 4 * scale, (width * scale - 4 * scale * (STEPS - 1)) / STEPS
        for index in range(STEPS):
            x = index * (cell + gap)
            color = (255, 196, 72, 255) if index < step else (120, 170, 215, 60)
            draw.rounded_rectangle((x, 0, x + cell, height * scale - 1), 4 * scale, fill=color)
        image.resize((width, height), Image.LANCZOS).save(OUT / f'bar{step:02d}.png', optimize=True)


def burst():
    width, height, scale = 266, 225, 2
    dice = random.Random(486860)
    colors = [(255, 214, 96), (255, 244, 200), (110, 205, 255), (255, 150, 90), (150, 235, 150)]
    sparks = [(dice.uniform(0, math.tau), dice.uniform(35, 125), dice.uniform(6, 12), dice.choice(colors)) for _ in range(60)]
    for frame in range(FRAMES):
        part = (frame + 1) / FRAMES
        ease, fade = 1 - (1 - part) ** 3, 1 - part ** 2
        image = Image.new('RGBA', (width * scale, height * scale), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        for angle, reach, size, color in sparks:
            x = width * scale / 2 + math.cos(angle) * reach * ease * scale
            y = height * scale * 0.4 + (math.sin(angle) * reach * ease * 0.7 + 60 * part * part) * scale
            radius, alpha = size * (1 - part * 0.5) * scale / 2, int(255 * fade)
            draw.polygon(((x, y - radius * 1.6), (x + radius, y), (x, y + radius * 1.6), (x - radius, y)), fill=color + (alpha,))
        image.resize((width, height), Image.LANCZOS).save(OUT / f'burst{frame:02d}.png', optimize=True)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    bars()
    burst()
    files = list(OUT.glob('*.png'))
    print(f'{len(files)} images, {sum(f.stat().st_size for f in files)} bytes')
