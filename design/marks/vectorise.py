import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure, feature
from skimage.morphology import remove_small_objects

src, out = sys.argv[1], sys.argv[2]
cut = int(sys.argv[3]) if len(sys.argv) > 3 else 0
canny_sigma = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
min_len = float(sys.argv[5]) if len(sys.argv) > 5 else 70
tol = 2.2
max_lines = int(sys.argv[6]) if len(sys.argv) > 6 else 16

im = np.asarray(Image.open(src).convert('RGBA'), np.float32) / 255
alpha, lum = im[..., 3], im[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
if cut:
    alpha, lum = alpha[:cut], lum[:cut]
H, W = alpha.shape
solid = nd.gaussian_filter((alpha > 0.5).astype(np.float32), 2.5)
solid = np.pad(solid, 2)

def catmull(pts, closed):
    pts = np.asarray(pts)
    n = len(pts)
    if n < 3:
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = p1 + (p2 - p0) / 6
        c2 = p2 - (p3 - p1) / 6
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d + (' Z' if closed else '')

outline = []
for c in measure.find_contours(solid, 0.5):
    if len(c) < 40:
        continue
    poly = measure.approximate_polygon(c, tol)[:-1]
    outline.append(catmull(poly[:, ::-1] - 2, True))

# long edges inside the silhouette become cut lines; short ones are texture
inner = nd.binary_erosion(solid[2:-2, 2:-2] > 0.5, iterations=16)
edges = feature.canny(lum, sigma=canny_sigma, low_threshold=0.04, high_threshold=0.10) & inner
lab, n = nd.label(edges, np.ones((3, 3)))
strokes = []
sizes = nd.sum(edges, lab, range(1, n + 1))
keep = [1 + j for j in np.argsort(sizes)[::-1][:max_lines] if sizes[j] >= min_len]
for i in keep:
    # order pixels along the edge by walking the contour of a thin dilation
    comp = nd.binary_dilation(lab == i, iterations=1)
    cs = measure.find_contours(np.pad(comp, 1).astype(float), 0.5)
    c = max(cs, key=len) - 1
    half = c[: len(c) // 2 + 1]
    poly = measure.approximate_polygon(half, tol * 1.8)
    if len(poly) >= 2:
        strokes.append(catmull(poly[:, ::-1], False))

w = max(2.0, H / 170)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<path fill="currentColor" fill-rule="evenodd" d="{' '.join(outline)}"/>
<g fill="none" stroke="var(--cut, #000)" stroke-width="{w:.1f}" stroke-linecap="round" stroke-linejoin="round">
{''.join(f'<path d="{s}"/>' for s in strokes)}
</g></svg>'''
open(out, 'w').write(svg)
print(len(outline), 'outline paths,', len(strokes), 'cut lines')
