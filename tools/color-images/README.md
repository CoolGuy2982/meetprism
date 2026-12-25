# Color picker images

`assets/colors/<color>.webp` are the buy page's photos: the bouquet with the chosen lamp's
head at full strength and the other five heads faded back. The black arms always stay
solid: they cross each other in the photo, so fading some of them can't look right. `none.webp` is used for pink,
which has no photo yet. `black.webp` is
the same photo with the yellow head repainted black (`black.py`), since no black lamp is in it. All of them come from `assets/bouquet.webp`.

Rebuild them from the repo root (needs Python with numpy, scipy and Pillow; takes a few minutes):

    python tools/color-images/build.py

Things you might change:

- **A new bouquet photo**: update the per-lamp `boxes` and `hues` in `masks.py`
  (coordinates are in the 1702x1043 photo), then zoom into the faded heads' back edges
  and the hinges to check nothing is left behind.
- **How faint the other lamps are**: `level` in `render.py` (0.14; 0.55 for the pink view).
- **Image size or quality**: the `resize` and `quality` at the end of `render.py`.
