#!/usr/bin/python3
"""badge.py <big portrait of custodian_guard, 1600 px> : the lobby badge out/cards/faction.png, a plumed helmet in a gold ring"""
import os, sys
from PIL import Image, ImageDraw, ImageEnhance
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = Image.open(sys.argv[1]).convert("RGBA"); b = p.getbbox(); s = (b[3] - b[1]) / 2 / 500
cx, cy, w = b[0] + 362 * s, b[1] + 285 * s, 330 * s; c = p.crop([int(v) for v in (cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2)]).resize((256, 256), Image.LANCZOS); a = c.getchannel("A"); c = ImageEnhance.Brightness(c.convert("RGB")).enhance(1.5); c.putalpha(a)
im = Image.new("RGBA", (256, 256), (52, 10, 14, 255)); im.alpha_composite(c); m = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(m).ellipse((8, 8, 1016, 1016), fill=255); o = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); o.paste(im, (0, 0), m.resize((256, 256), Image.LANCZOS))
r = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); ImageDraw.Draw(r).ellipse((8, 8, 1016, 1016), outline=(206, 166, 84, 255), width=40); o.alpha_composite(r.resize((256, 256), Image.LANCZOS)); o.save(f"{R}/out/cards/faction.png")
