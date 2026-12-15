#!/usr/bin/env python3
"""Packs the stadium tiles (art/3d/tex/src/stadium-*.png) into art/3d/tex/stadium-atlas.jpg, 3 x 2 cells of 512 px.
Each tile is cross-faded into its opposite edge so it repeats without a seam. Missing tiles leave a flat grey cell. Needs Pillow."""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SRC = os.path.join(ROOT, "art/3d/tex/src")
ORDER = ["concrete", "seats", "roof-steel", "ad-band", "pitch-wall", "glass"]; C = 512
def seamless(im, b=64):
    im = im.resize((C, C)); out = im.copy()
    for k in range(b):
        a = k / b
        for box, src in (((k, 0, k + 1, C), (C - b + k, 0, C - b + k + 1, C)), ((0, k, C, k + 1), (0, C - b + k, C, C - b + k + 1))):
            out.paste(Image.blend(im.crop(src), out.crop(box), a), box[:2])
    return out
atlas = Image.new("RGB", (3 * C, 2 * C), (150, 154, 158)); n = 0
for i, t in enumerate(ORDER):
    p = os.path.join(SRC, f"stadium-{t}.png")
    if os.path.exists(p): atlas.paste(seamless(Image.open(p).convert("RGB")), ((i % 3) * C, (i // 3) * C)); n += 1
if n: atlas.save(os.path.join(ROOT, "art/3d/tex/stadium-atlas.jpg"), quality=85); print(n, "tiles packed")
else: print("no stadium tiles yet: the kit keeps its flat colours")
