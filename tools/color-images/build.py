"""Rebuild assets/colors/*.webp, the buy page's color picker images, from assets/bouquet.webp.

    python tools/color-images/build.py            (from the repo root)

Steps: masks.py cuts out each lamp head (paint, shadowed back, lens; not the black
arms or silver hinges), render.py gives every pixel one lamp and fades the heads that
aren't the chosen one, black.py repaints the yellow head for the black view. Arms always stay: they cross each other in the photo, so no
split of them looks right. Working masks go to tools/color-images/work/ (git-ignored).
"""
import pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
work = here / 'work'; work.mkdir(exist_ok=True)
src, out = root / 'assets' / 'bouquet.webp', root / 'assets' / 'colors'
for step, args in [('masks.py', [src, work]), ('render.py', [src, work, out]), ('black.py', [src, work, out])]:
    print('>', step); subprocess.run([sys.executable, here / step, *map(str, args)], check=True)
print('done:', out)
