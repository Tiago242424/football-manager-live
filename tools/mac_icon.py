# Makes the Mac app icon:  python3 tools/mac_icon.py steam/build/app-icon.png out.icns
# A square picture with filled corners is put on the usual Mac shape (824 of 1024, round corners); one that already has clear corners is used as it is.
import sys
from PIL import Image, ImageDraw
src, out = sys.argv[1:3]
im = Image.open(src).convert("RGBA")
if im.width != im.height: sys.exit("the icon must be square, this one is %dx%d" % im.size)
if im.width < 512: sys.exit("the icon must be at least 512 pixels wide")
if min(im.getpixel(p)[3] for p in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1))) > 128:
    S = 824; m = Image.new("L", (S * 4, S * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, S * 4 - 1, S * 4 - 1), radius=185 * 4, fill=255)
    art = im.resize((S, S), Image.LANCZOS); art.putalpha(m.resize((S, S), Image.LANCZOS)); full = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); full.paste(art, (100, 100)); im = full
im = im.resize((1024, 1024), Image.LANCZOS)
im.save(out, format="ICNS"); print("icon:", out)
