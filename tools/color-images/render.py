# Every visible pixel gets exactly one lamp; fade the other lamps' heads (arms stay: they cross
# each other in the photo, so no split of them looks right); soften once.
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, masks, out = sys.argv[1:4]
names = 'red orange yellow green blue violet'.split()
base = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
H, W = base.shape[:2]
load = lambda f: np.asarray(Image.open(f'{masks}/{f}')) > 0
head = np.stack([load(f'mask-{n}.png') for n in names])
dcore = np.stack([nd.distance_transform_edt(~load(f'core-{n}.png')) for n in names])
# heads: nearest core among the heads whose mask holds the pixel
d = np.where(head, dcore, np.inf)
label = np.where(head.any(0), d.argmin(0), -1)
# arms and anything else outside the heads: nearest head (only so every pixel has a lamp; arms never fade)
vis = base[..., 3] > 0
miss = vis & (label == -1)
if miss.any():
    _, (iy, ix) = nd.distance_transform_edt(label == -1, return_indices=True)
    label[miss] = label[iy[miss], ix[miss]]
print('unlabelled visible px:', int((vis & (label == -1)).sum()))
np.save(f'{masks}/label.npy', label)
armpx = vis & ~head.any(0)      # everything outside the head masks: arms, hinges below the brackets
for pick in names + ['none']:
    k = names.index(pick) if pick in names else -2
    fade = ((label != k) & ~armpx).astype(np.float32)   # background counts as faded so head outlines fade; arms never
    fade = np.asarray(Image.fromarray((fade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    if k >= 0: fade = np.where(label == k, 0, fade)   # the chosen head is never touched
    fade = np.where(armpx, 0, fade)                    # nor any arm
    level = .55 if pick == 'none' else .14
    a = base.copy(); a[..., 3] *= 1 - fade * (1 - level)
    Image.fromarray(a.round().astype(np.uint8), 'RGBA').resize((1200, 735), Image.LANCZOS).save(f'{out}/{pick}.webp', quality=86, method=6)
