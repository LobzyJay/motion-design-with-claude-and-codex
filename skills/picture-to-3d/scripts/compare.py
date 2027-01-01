#!/usr/bin/env python3
"""Put the picture and the render side by side and measure the difference.

  python3 compare.py picture.png render.png sheet.jpg [--white] [--crop x0,y0,x1,y1] [--at name:u,v name:u,v ...]

Sheet: picture | render | the two laid over each other (picture's edges red, render's edges cyan; white where they agree).
--white   the picture stands on white or on nothing: also measures how well the outlines overlap (1.00 is perfect, aim for 0.95)
--crop    look at one part only, in fractions of the picture: .3,.2,.7,.6. Do this for every part before calling it done.
--at      read named surfaces at the picture's pixels: both colours, and what to multiply the material's (linear) colour by to match"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import cv2


def flat(p):
    im = Image.open(p)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        b = Image.new('RGBA', im.size, (255, 255, 255, 255))
        b.alpha_composite(im)
        im = b
    return im.convert('RGB')


def main(a):
    at = []
    if '--at' in a:
        i = a.index('--at')
        while i + 1 < len(a) and ':' in a[i + 1]:
            at.append(a.pop(i + 1))
        a.pop(i)
    opt = [q for q in a if q.startswith('--')]
    crop = a[a.index('--crop') + 1] if '--crop' in a else None
    pos = [q for q in a if not q.startswith('--') and q != crop]
    A, B = flat(pos[0]), flat(pos[1])
    B = B.resize(A.size, Image.LANCZOS)
    w, h = A.size
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    for q in at:
        n, p = q.split(':')
        u, v = (int(float(x)) for x in p.split(','))
        ca, cb = (np.asarray(m)[max(0, v - 5):v + 6, max(0, u - 5):u + 6].reshape(-1, 3).mean(0) for m in (A, B))
        print('%-12s picture #%02x%02x%02x  render #%02x%02x%02x  multiply the material by %s' % (n, *ca.astype(int), *cb.astype(int), (lin(ca / 255) / np.maximum(lin(cb / 255), .002)).round(2).tolist()))
    if '--white' in opt:
        ma, mb = (np.asarray(q).min(2) < 242 for q in (A, B))
        print('outline overlap %.3f' % ((ma & mb).sum() / max(1, (ma | mb).sum())), '| picture only %.1f%%, render only %.1f%%' % (100 * (ma & ~mb).sum() / ma.sum(), 100 * (mb & ~ma).sum() / ma.sum()))
    if crop:
        x0, y0, x1, y1 = (float(q) for q in crop.split(','))
        bx = (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))
        A, B = A.crop(bx), B.crop(bx)
    k = 900 / max(A.size[0], 1)
    A, B = (q.resize((900, max(1, int(q.size[1] * k))), Image.LANCZOS) for q in (A, B))
    a_, b_ = (np.asarray(q).astype(np.float32) for q in (A, B))
    lab = lambda q: cv2.cvtColor((q / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
    d = np.linalg.norm(lab(cv2.GaussianBlur(a_, (0, 0), 9)) - lab(cv2.GaussianBlur(b_, (0, 0), 9)), axis=2)
    ma, mb = a_.mean((0, 1)), b_.mean((0, 1))
    print('colour difference %.1f (under 6 reads the same) | average colour picture %s render %s' % (d.mean(), ma.round().astype(int).tolist(), mb.round().astype(int).tolist()))
    E = [cv2.dilate(cv2.Canny(cv2.GaussianBlur(q.astype(np.uint8), (0, 0), 1.4), 50, 120), np.ones((2, 2), np.uint8)) for q in (a_, b_)]
    over = np.stack([E[0], E[1], E[1]], 2)
    s = Image.new('RGB', (2720, A.size[1] + 34), (20, 20, 20))
    for i, (im, t) in enumerate(((A, 'PICTURE'), (B, 'RENDER'), (Image.fromarray(over), 'EDGES: picture red, render cyan, white = agree'))):
        s.paste(im, (i * 910, 34))
        ImageDraw.Draw(s).text((i * 910 + 8, 10), t, fill=(240, 240, 240))
    s.save(pos[2], quality=92)


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(sys.argv[1:])
