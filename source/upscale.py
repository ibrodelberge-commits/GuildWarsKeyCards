"""Enlarges the store pictures with Real-ESRGAN so the cards print sharper.

One-off helper: build.py does not need it, the enlarged pictures are kept in source/images.

Needs:  pip install ncnn numpy pillow
        realesrgan-x4plus.param + .bin (from the "realesrgan-ncnn-vulkan" zip on the Real-ESRGAN releases page)
Run:    python source/upscale.py <model-folder> <folder-with-small-pictures> <output-folder> [name ...]
"""
import os
import pathlib
import sys
import time

import ncnn
import numpy as np
from PIL import Image

TILE = 160      # the picture is enlarged in pieces of this size to keep memory use low
PAD = 12        # overlap between the pieces, so no seams show
PRINT_WIDTH = 750   # px; small store tiles end up at 3x, about 400 dpi on the card
LARGE_FROM = 400    # px; pictures at least this wide (the box art) are enlarged 2x instead
LARGE_MIX = .5      # ... and mixed half-and-half with a plain enlargement, to keep the painted texture
QUALITY = 88


def load(model_dir):
    net = ncnn.Net()
    net.opt.use_vulkan_compute = False
    net.opt.num_threads = os.cpu_count() or 4
    net.load_param(str(model_dir / 'realesrgan-x4plus.param'))
    net.load_model(str(model_dir / 'realesrgan-x4plus.bin'))
    return net


def enlarge4x(net, img):
    a = np.asarray(img.convert('RGB'), dtype=np.float32) / 255
    h, w = a.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    for y in range(0, h, TILE):
        for x in range(0, w, TILE):
            y0, x0 = max(y - PAD, 0), max(x - PAD, 0)
            y1, x1 = min(y + TILE + PAD, h), min(x + TILE + PAD, w)
            # ncnn.Mat only borrows the numpy memory: "piece" has to stay alive until the result is copied out
            piece = np.ascontiguousarray(a[y0:y1, x0:x1].transpose(2, 0, 1))
            ex = net.create_extractor()
            ex.input('data', ncnn.Mat(piece))
            _, res = ex.extract('output')
            res = np.array(res).transpose(1, 2, 0)
            # shrunk back, the result has to look like what went in
            small = res.reshape(y1 - y0, 4, x1 - x0, 4, 3).mean(axis=(1, 3))
            assert np.abs(small - a[y0:y1, x0:x1]).mean() < .08, 'the model returned garbage'
            ty, tx = (y - y0) * 4, (x - x0) * 4
            th, tw = (min(y + TILE, h) - y) * 4, (min(x + TILE, w) - x) * 4
            out[y * 4:y * 4 + th, x * 4:x * 4 + tw] = res[ty:ty + th, tx:tx + tw]
    return Image.fromarray((out.clip(0, 1) * 255 + .5).astype(np.uint8))


def main():
    model_dir, src, dst = (pathlib.Path(p) for p in sys.argv[1:4])
    only = set(sys.argv[4:])
    net = load(model_dir)
    dst.mkdir(exist_ok=True)
    for path in sorted(src.glob('*.jpg')):
        if only and path.stem not in only:
            continue
        t = time.time()
        img = Image.open(path)
        large = img.width >= LARGE_FROM
        width = img.width * 2 if large else PRINT_WIDTH
        size = (width, round(width * img.height / img.width))
        big = enlarge4x(net, img).resize(size, Image.LANCZOS)
        if large:
            big = Image.blend(img.convert('RGB').resize(size, Image.LANCZOS), big, LARGE_MIX)
        big.save(dst / path.name, quality=QUALITY, optimize=True)
        print('%s: %dx%d -> %dx%d, %.0f s' % (path.stem, img.width, img.height, big.width, big.height, time.time() - t),
              flush=True)


if __name__ == '__main__':
    main()
