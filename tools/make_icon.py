"""Draw the app icon (stagemap/icon.png, 1024 px): a stage outline with figures in spike-tape colours.

    python tools/make_icon.py      (needs Pillow)
"""
import os

from PIL import Image, ImageDraw

S = 4                      # supersample, then shrink for smooth edges
N = 1024 * S
img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def px(v):
    return int(v * S)


# macOS-style rounded square with a margin
m, r = px(100), px(185)
d.rounded_rectangle([m, m, N - m, N - m], r, fill=(23, 25, 29, 255))

# the stage: straight back and sides, curved apron at the front
L, R, T, B = px(230), px(794), px(285), px(640)
floor = (250, 250, 247, 255)
d.rectangle([L, T, R, B], fill=floor)
d.chord([L, B - px(150), R, B + px(150)], 0, 180, fill=floor)
# grid lines
for x in range(L + px(47), R, px(47)):
    d.line([x, T, x, B + px(120)], fill=(222, 225, 230, 255), width=px(3))
for y in range(T + px(47), B + px(140), px(47)):
    d.line([L, y, R, y], fill=(222, 225, 230, 255), width=px(3))
# mask the grid back to the stage shape
mask = Image.new("L", (N, N), 0)
md = ImageDraw.Draw(mask)
md.rectangle([L, T, R, B], fill=255)
md.chord([L, B - px(150), R, B + px(150)], 0, 180, fill=255)
bg = Image.new("RGBA", (N, N), (0, 0, 0, 0))
bgd = ImageDraw.Draw(bg)
bgd.rounded_rectangle([m, m, N - m, N - m], r, fill=(23, 25, 29, 255))
img = Image.composite(img, bg, mask)
d = ImageDraw.Draw(img)
# outline
d.line([L, B, L, T, R, T, R, B], fill=(22, 24, 29, 255), width=px(10), joint="curve")
d.arc([L, B - px(150), R, B + px(150)], 0, 180, fill=(22, 24, 29, 255), width=px(10))

# figures: grand piano (violet), drum kit (blue), vocalists (pink), strings (green)
violet, blue, pink, green = (122, 79, 224, 255), (31, 111, 235, 255), (224, 69, 123, 255), (21, 154, 88, 255)
d.polygon([(px(280), px(360)), (px(400), px(360)), (px(400), px(410)), (px(350), px(470)), (px(300), px(520)),
           (px(280), px(520))], fill=violet)
d.rounded_rectangle([px(432), px(318), px(592), px(470)], px(12), outline=blue, width=px(9))   # drum riser
d.rounded_rectangle([px(494), px(392), px(530), px(446)], px(6), fill=blue)                      # kick
for cx, cy, rr in ((486, 368, 13), (540, 368, 15), (466, 420, 15), (556, 420, 18)):                # toms, snare
    d.ellipse([px(cx - rr), px(cy - rr), px(cx + rr), px(cy + rr)], fill=blue)
for cx, cy, rr in ((458, 352, 22), (568, 352, 24)):                                                 # cymbals
    d.ellipse([px(cx - rr), px(cy - rr), px(cx + rr), px(cy + rr)], outline=blue, width=px(6))
for cx in (432, 512, 592):
    d.ellipse([px(cx - 24), px(560 - 24), px(cx + 24), px(560 + 24)], fill=pink)
for cx, cy in ((690, 420), (740, 420), (690, 480), (740, 480)):
    d.rounded_rectangle([px(cx - 20), px(cy - 20), px(cx + 20), px(cy + 20)], px(6), fill=green)

# the yellow spike mark, front and centre
cx, cy, k = 512, 680, 34
d.polygon([(px(cx), px(cy - k)), (px(cx + k), px(cy)), (px(cx), px(cy + k)), (px(cx - k), px(cy))],
          fill=(255, 212, 0, 255))

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stagemap", "icon.png")
img.resize((1024, 1024), Image.LANCZOS).save(out)
print("wrote", out)
