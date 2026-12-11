import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

S = 3
src_path = sys.argv[1] if len(sys.argv) > 1 else 'source.jpg'
out_path = sys.argv[2] if len(sys.argv) > 2 else 'icarus-gold.png'
src = Image.open(src_path).convert('L')
src = src.resize((src.width*S, src.height*S), Image.LANCZOS)
g = np.asarray(src, dtype=np.float32) / 255
bg = np.asarray(src.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(60)), dtype=np.float32) / 255
tone = np.clip(g / np.maximum(bg, 1e-3), 0, 1)
ink = 1 - tone
if src_path == 'source.jpg':
    ink[:18*S, 290*S:470*S] = 0
e = 6*S
ink[:e], ink[-e:], ink[:, :e], ink[:, -e:] = 0, 0, 0, 0

thresh = np.full(ink.shape, 0.16, np.float32)
# the charcoal wash smudged down from the torso is shading on paper, not form
if src_path == 'source.jpg':
    thresh[610*S:760*S, 190*S:472*S] = 0.38

def disk(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]
    return x*x + y*y <= r*r

b = ink > thresh
lab, n = nd.label(b)
sizes = nd.sum(b, lab, range(1, n+1))
b = np.isin(lab, 1 + np.flatnonzero(sizes >= 40*S*S))
b = nd.binary_dilation(b, disk(7))
b = nd.binary_fill_holes(b)
b = nd.binary_erosion(b, disk(5))
lab, n = nd.label(b)
sizes = nd.sum(b, lab, range(1, n+1))
b = np.isin(lab, 1 + np.flatnonzero(sizes >= 900*S*S/9))
a = nd.gaussian_filter(b.astype(np.float32), 1.6)
alpha = np.clip((a - 0.5) * 3 + 0.5, 0, 1)

t = np.clip((tone - 0.3) / 0.7, 0, 1)
H, W = t.shape
yy, xx = np.mgrid[0:H, 0:W]
light = 0.84 + 0.16 * np.clip(1 - ((xx/W - 0.35)**2 + (yy/H - 0.3)**2) * 2.2, 0, 1)
t = np.clip(t * light, 0, 1)
stops = np.array([0, .25, .55, .8, 1])
cols = np.array([[70, 48, 12], [132, 94, 28], [200, 152, 56], [236, 200, 112], [252, 236, 178]], np.float32)
gold = np.stack([np.interp(t, stops, cols[:, c]) for c in range(3)], -1)

ys, xs = np.nonzero(alpha > 0.02)
pad = 10*S
box = (max(xs.min()-pad, 0), max(ys.min()-pad, 0), min(xs.max()+pad, W), min(ys.max()+pad, H))
Image.fromarray(np.dstack([gold, alpha*255]).astype(np.uint8), 'RGBA').crop(box).save(out_path)
