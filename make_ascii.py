"""Turn a background-removed portrait (RGBA PNG) into ascii-art.txt for the profile card.

Usage: python make_ascii.py portrait.png
Transparent pixels become spaces; the subject is mapped onto the same ' .:-=+*#%@' ramp
generate_svg.py reads (space = darkest on the dark card).
"""
import sys
from PIL import Image, ImageOps, ImageFilter

RAMP = ' .:-=+*#%@'
COLS, ROWS = 104, 62          # generate_svg.py zoom-crops this to 100 x 62
CELL = 2.08                   # rendered char height / width on the card

im = Image.open(sys.argv[1]).convert('RGBA')
w, h = im.size
# crop to the panel's aspect (cols / (rows * CELL)), anchored at the top so the head stays in
aspect = COLS / (ROWS * CELL)
box_h = min(h, int(w / aspect))
box_w = int(box_h * aspect)
left = (w - box_w) // 2
im = im.crop((left, 0, left + box_w, box_h)).resize((COLS, ROWS), Image.LANCZOS)

alpha = im.split()[3]
gray = ImageOps.grayscale(im.convert('RGB')).filter(ImageFilter.SHARPEN)
HEAD = int(ROWS * 0.5)  # contrast is tuned on the head so the face, not the clothes, gets the detail
# stretch contrast using subject pixels only
px = [gray.getpixel((x, y)) for y in range(HEAD) for x in range(COLS) if alpha.getpixel((x, y)) > 128]
px.sort()
lo, hi = px[int(len(px) * 0.03)], px[int(len(px) * 0.97)]

lines = []
for y in range(ROWS):
    row = []
    for x in range(COLS):
        a = alpha.getpixel((x, y))
        if a < 100:
            row.append(' ')
            continue
        v = (gray.getpixel((x, y)) - lo) / max(1, hi - lo)
        v = min(1.0, max(0.0, v)) ** 0.9 * (a / 255) * (1 if y < HEAD else 0.7)
        row.append(RAMP[max(1, round(v * 9))])   # never a bare space inside the subject
    lines.append(''.join(row).rstrip().ljust(COLS))
with open('ascii-art.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
print('wrote ascii-art.txt', COLS, 'x', ROWS)
