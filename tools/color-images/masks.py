# Solid mask per lamp head: saturated paint of that hue near the lamp, largest blob, holes filled, edge grown.
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
rgb = im[..., :3]
mx, mn = rgb.max(-1), rgb.min(-1); d = np.maximum(mx - mn, 1e-6)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
hues = {'red': 357, 'orange': 24, 'yellow': 48, 'green': 140, 'blue': 216, 'violet': 265}
boxes = {'red': (60, 290, 360, 620), 'orange': (320, 110, 600, 410), 'yellow': (595, 25, 855, 315),
         'green': (855, 30, 1115, 315), 'blue': (1105, 125, 1385, 420), 'violet': (1340, 295, 1640, 625)}
def dist(x, c): return np.minimum(np.abs(x - c), 360 - np.abs(x - c))
H, W = h.shape
# painted shell (even in deep shadow it stays saturated); black arms and silver brackets are neutral
paint = sat > .22
# hardware: near-black arms, and bright silver brackets with almost no color
hardware = (mx < .3) | ((sat < .1) & (mx > .6))
shell = paint | ~hardware
# the photo's silhouette with thin parts (arms, cables) opened away: what's left is solid heads
solid = nd.binary_opening(im[..., 3] > .16, structure=nd.generate_binary_structure(2, 1), iterations=11)
# near the black arm bars (thin, dark): the mounts live here, so the rim must not reach in
bars = (mx < .3) & (im[..., 3] > .5) & ~solid
near_bars = nd.binary_dilation(bars, iterations=12)
for n, c in hues.items():
    x0, y0, x1, y1 = boxes[n]
    box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
    m = (dist(h, c) < 24) & (sat > .28) & (mx > .12) & box
    strays = nd.binary_dilation(m, iterations=4)   # every bit of this paint near the lamp, hinge flecks too
    lab, k = nd.label(nd.binary_closing(m, iterations=3))
    sizes = nd.sum(m, lab, range(1, k + 1)); m = lab == (1 + int(np.argmax(sizes)))
    m = nd.binary_fill_holes(nd.binary_closing(m, iterations=12))   # lens, vents, camera strip
    # heads are convex: fill out to the hull so the shadowed sides come along
    from scipy.spatial import ConvexHull
    from PIL import ImageDraw
    ys, xs = np.nonzero(m); pts = np.c_[xs, ys]; hull = pts[ConvexHull(pts).vertices]
    hi = Image.new('L', (W, H), 0); ImageDraw.Draw(hi).polygon([tuple(map(int, q)) for q in hull], fill=255)
    m = np.asarray(hi) > 0
    # take in this head's whole silhouette near the outline, shadowed back faces included
    lab, _ = nd.label(solid & nd.binary_dilation(m, iterations=40))
    ids = np.unique(lab[m & (lab > 0)]); m = m | (np.isin(lab, ids[ids > 0]) & shell)
    m = nd.binary_fill_holes(nd.binary_closing(m & shell, iterations=4))   # the shell + what it encloses (lens, vents); not the hardware
    Image.fromarray((m * 255).astype(np.uint8)).save(f'{out}/core-{n}.png')
    m = m | (nd.binary_dilation(m, iterations=2) & paint) | (nd.binary_dilation(m, iterations=3) & solid & ~near_bars) | (nd.binary_dilation(m, iterations=6) & (im[..., 3] < .6))   # rim: paint, solid body, soft edge; never thin hardware
    Image.fromarray((m * 255).astype(np.uint8)).save(f'{out}/mask-{n}.png')
    print(n, int(m.sum()))
