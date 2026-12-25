# Black has no lamp in the bouquet photo, so repaint the yellow head (the cleanest one) and fade the rest.
# Paint turns black but keeps its own shading; lens, camera strip and vents are already dark and stay as shot.
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, masks, out = sys.argv[1:4]
base = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
load = lambda n: np.asarray(Image.open(f'{masks}/mask-{n}.png')) > 0
names = 'red orange yellow green blue violet'.split()
label = np.load(f'{masks}/label.npy')
head = load('yellow') & (label == names.index('yellow'))
rgb = base[..., :3] / 255
mx, mn, mid = rgb.max(-1), rgb.min(-1), rgb.mean(-1)
sat = (mx - mn) / np.maximum(mx, 1e-6)
w = np.clip((sat - .10) / .25, 0, 1)
rim = nd.distance_transform_edt(base[..., 3] > 140) < 7      # the outline is always paint: no pale fringe
w = np.where(head, np.where(rim, 1, w), 0)
paint = head & (sat > .4)
t = np.clip(mid / np.percentile(mid[paint], 60), 0, 1.3)
t = np.where(rim, np.minimum(t, 1), t)
v = .03 + .10 * t ** 2.2
# a soft vertical sheen on the body, left of center, as on the real lamp; the front face stays matte
ys, xs = np.nonzero(head); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
Y, X = np.mgrid[:base.shape[0], :base.shape[1]]
u, z = (X - x0) / (x1 - x0), (Y - y0) / (y1 - y0)
face = 1 / (1 + np.exp(-(z - (.47 + .55 * (u - .55) ** 2 - .02)) * 45))
v = v + (1 - face) * t * (.17 * np.exp(-((u - .19) / .075) ** 2) + .05 * np.exp(-((u - .88) / .05) ** 2))
black = np.stack([v, v, v * 1.03], -1)
a = base.copy(); a[..., :3] = np.clip(rgb * (1 - w[..., None]) + black * w[..., None], 0, 1) * 255
arms = (base[..., 3] > 0) & ~np.any([load(n) for n in names], axis=0)
fade = ((label != names.index('yellow')) & ~arms).astype(np.float32)
fade = np.asarray(Image.fromarray((fade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
fade = np.where(head | arms, 0, fade)
a[..., 3] *= 1 - fade * (1 - .14)
Image.fromarray(a.round().astype(np.uint8), 'RGBA').resize((1200, 735), Image.LANCZOS).save(f'{out}/black.webp', quality=86, method=6)
