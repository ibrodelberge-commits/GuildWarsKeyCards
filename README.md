# Guild Wars Key Card Maker

Turns an access key from the Guild Wars store into a printable collector's card: the item's artwork and the key on
the front, the redeem steps on the back.

## Use

Download `keycard.html` and open it in a browser. It is a single file that works offline.

- Pick one of the 42 store items, type the key, print, cut along the marks.
- Trading card (63 × 88 mm) or credit card size; fold & glue, double-sided or front only.
- "Add to sheet" puts several cards on one A4 page.
- Optional corner arcs for rounding the corners with scissors, and an SVG cut file for a cutting machine.
- The printing & finishing guide inside the page covers paper, printer settings and cutting.

**Your key stays with you.** The page is blocked from making any network connection and saves nothing; a key is
gone when the tab is closed.

## Build

`keycard.html` is a build output, do not edit it. Change `source/template.html`, `source/products.json` or the
pictures in `source/images/`, then run:

```
python source/build.py
```

`source/images-store/` holds the untouched store pictures; `source/upscale.py` made the enlarged ones in
`source/images/`.

## Not official

A fan-made tool, not an official product. Guild Wars and Guild Wars Reforged are trademarks of NCSOFT Corporation;
the artwork is © ArenaNet.
