import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, out = sys.argv[1], sys.argv[2]
thresh = float(sys.argv[3]) if len(sys.argv) > 3 else 0.13
S = 2
im = Image.open(src).convert('RGB')
im = im.resize((im.width*S, im.height*S), Image.LANCZOS)
a = np.asarray(im, np.float32)
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)

# The backdrops are neutral grey. Light bounced off the bronze warms the
# backdrop near it, but only slightly relative to its brightness, so
# saturation separates them where plain warmth does not.
sat = (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), 1)
sat = nd.gaussian_filter(sat, 1.0)
b = sat > thresh
b = nd.binary_closing(b, iterations=2)
filled = nd.binary_fill_holes(b)
holes, nh = nd.label(filled & ~b)
hole_sat = nd.mean(sat, holes, range(1, nh+1))
hole_size = nd.sum(np.ones_like(sat), holes, range(1, nh+1))
# enclosed gaps between limbs stay backdrop; specular spots on the bronze fill in
b = filled & ~np.isin(holes, 1 + np.flatnonzero((hole_sat < thresh * 0.6) & (hole_size > 150*S*S)))
lab, n = nd.label(b)
sizes = nd.sum(b, lab, range(1, n+1))
b = lab == (1 + sizes.argmax())
b = nd.binary_erosion(b, iterations=1)
alpha = np.clip((nd.gaussian_filter(b.astype(np.float32), 1.3) - 0.5) * 2.2 + 0.5, 0, 1)

lo, hi = np.percentile(lum[b], [1.5, 99.7])
t = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.8
stops = np.array([0, .2, .5, .78, 1])
cols = np.array([[62, 42, 10], [128, 90, 26], [202, 154, 58], [238, 204, 118], [255, 242, 196]], np.float32)
gold = np.stack([np.interp(t, stops, cols[:, c]) for c in range(3)], -1)

H, W = alpha.shape
ys, xs = np.nonzero(alpha > 0.02)
pad = 8*S
box = (max(xs.min()-pad, 0), max(ys.min()-pad, 0), min(xs.max()+pad, W), min(ys.max()+pad, H))
Image.fromarray(np.dstack([gold, alpha*255]).astype(np.uint8), 'RGBA').crop(box).save(out)
