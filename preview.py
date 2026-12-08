"""Draws every outfit into examples/ so you can see what the cat looks like."""

import os

from PIL import Image

from cat_art import FRAMES, SCALE, W, H, draw_frame, frames_to_gif

CASES = {
    "sunny": ("sun", ["sunglasses"]),
    "cloudy": ("cloudy", []),
    "rain": ("rain", ["umbrella"]),
    "snow": ("snow", ["umbrella", "scarf", "hat"]),
    "cold": ("sun", ["scarf", "hat"]),
    "storm": ("storm", ["umbrella", "scarf"]),
}

os.makedirs("examples", exist_ok=True)

# all outfits in one animated picture (3 x 2), at half size so the file stays small
scale = SCALE // 2
w, h, gap = W * scale, H * scale, 6
sheet_frames = []
for f in range(FRAMES):
    sheet = Image.new("RGB", (w * 3 + gap * 2, h * 2 + gap), (255, 255, 255))
    for i, (group, extras) in enumerate(CASES.values()):
        img = draw_frame(group, extras, f).resize((w, h), Image.NEAREST)
        sheet.paste(img, ((i % 3) * (w + gap), (i // 3) * (h + gap)))
    sheet_frames.append(sheet)

with open("examples/all-cats.gif", "wb") as fh:
    fh.write(frames_to_gif(sheet_frames))
print("saved examples/all-cats.gif")
