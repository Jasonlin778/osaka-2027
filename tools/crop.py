"""Make a place photo for img/p/: crop to 16:9 and resize to 800x450 JPEG. Needs Pillow (pip install pillow).

  python tools/crop.py <src> img/p/<slug>.jpg [yfrac] [xfrac] [zoom]

yfrac / xfrac (0..1) move the crop window (0.5 = centre); zoom > 1 crops tighter."""
import sys
from PIL import Image, ImageOps
src, dst = sys.argv[1], sys.argv[2]
yf = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
xf = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
W, H = im.size
if W / H > 16 / 9: ch = H; cw = round(H * 16 / 9)
else: cw = W; ch = round(W * 9 / 16)
cw = round(cw / zoom); ch = round(ch / zoom)
x0 = round((W - cw) * xf); y0 = round((H - ch) * yf)
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((800, 450), Image.LANCZOS)
im.save(dst, 'JPEG', quality=82, progressive=True, optimize=True)
print(dst, im.size)
