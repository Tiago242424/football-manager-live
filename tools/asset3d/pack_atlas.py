#!/usr/bin/env python3
"""Joins the Z-Image tiles in art/3d/tex/src/ into one atlas per asset family, and makes each tile repeat without a seam.

    python3 tools/asset3d/pack_atlas.py trophy     ->  art/3d/tex/atlas-trophy.jpg   (walnut on the top half, brass plate bottom left)

Layouts match the uv tiles the build scripts use (build_trophy.py: WOOD, PLATE). A tile that has not arrived yet keeps the
procedural placeholder, so the atlas can always be built.
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SRC = os.path.join(ROOT, "art", "3d", "tex", "src")
LAYOUTS = {"trophy": {"size": 1024, "tiles": [("walnut", (0, 0, 1024, 512)), ("brass-plate", (0, 512, 512, 1024))]}}

def seamless(im, band=0.12):
    """Cross-fades each edge into the opposite one so the picture can repeat. Works on the picture's own pixels; adds nothing."""
    a = np.asarray(im.convert("RGB"), float); h, w = a.shape[:2]
    for axis, n in ((1, w), (0, h)):
        k = max(2, int(n * band)); ramp = np.linspace(0.5, 1, k); shape = [1, 1, 1]; shape[axis] = k; ramp = ramp.reshape(shape)
        head = np.take(a, range(k), axis=axis); tail = np.flip(np.take(a, range(n - k, n), axis=axis), axis=axis)
        nh = head * ramp + tail * (1 - ramp); nt = np.flip(tail * ramp + head * (1 - ramp), axis=axis)
        sl = [slice(None)] * 3; sl[axis] = slice(0, k); a[tuple(sl)] = nh; sl[axis] = slice(n - k, n); a[tuple(sl)] = nt
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))

def pack(name):
    from build_trophy import placeholder_atlas
    L = LAYOUTS[name]; S = L["size"]; out = placeholder_atlas(512).resize((S, S), Image.LANCZOS); used = []
    for tile, (x0, y0, x1, y1) in L["tiles"]:
        p = next((os.path.join(SRC, tile + e) for e in (".png", ".webp", ".jpg") if os.path.exists(os.path.join(SRC, tile + e))), None)
        if not p: continue
        im = Image.open(p).convert("RGB"); tw, th = x1 - x0, y1 - y0; s = max(tw / im.width, th / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - tw) // 2, (im.height - th) // 2; out.paste(seamless(im.crop((l, t, l + tw, t + th))), (x0, y0)); used.append(tile)
    dst = os.path.join(ROOT, "art", "3d", "tex", f"atlas-{name}.jpg"); os.makedirs(os.path.dirname(dst), exist_ok=True); out.save(dst, "JPEG", quality=88, optimize=True)
    print(os.path.relpath(dst, ROOT), "tiles from Z-Image:", used or "none yet (placeholder only)"); return dst

if __name__ == "__main__":
    pack(sys.argv[1] if len(sys.argv) > 1 else "trophy")
